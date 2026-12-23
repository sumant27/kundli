// Kundli Report Maker for iPhone and iPad: the web app's own files inside a WebKit view.
// The page is served from the app bundle under a private address (kundli-app://app/), so it works offline and keeps
// its saved kundlis inside this app. Word reports and backup files open the share sheet (Save to Files, WhatsApp,
// Mail ...), printing uses the iOS print screen, and links to other sites open in Safari.
import UIKit
import WebKit

let appScheme = "kundli-app"
let appHost = "app"
let loginScheme = "io.github.sumant27.kundli"   // the AI login, done in Safari, opens the app again with this address
let barColor = UIColor(red: 0x6e / 255.0, green: 0x14 / 255.0, blue: 0x23 / 255.0, alpha: 1)

// serves the files in the bundle's www folder; nothing outside that folder can be read
final class BundleFiles: NSObject, WKURLSchemeHandler {
    let root: URL
    init(root: URL) { self.root = root.standardizedFileURL }

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url else { task.didFailWithError(URLError(.badURL)); return }
        var path = url.path
        if path.isEmpty || path == "/" { path = "/index.html" }
        let file = root.appendingPathComponent(String(path.dropFirst())).standardizedFileURL
        let inside = file.path.hasPrefix(root.path + "/")
        guard inside, let data = try? Data(contentsOf: file) else {
            let r = HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: ["Content-Type": "text/plain"])!
            task.didReceive(r)
            task.didReceive(Data())
            task.didFinish()
            return
        }
        let headers = ["Content-Type": mime(file.pathExtension), "Cache-Control": "no-cache", "Content-Length": String(data.count)]
        let r = HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!
        task.didReceive(r)
        task.didReceive(data)
        task.didFinish()
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}

    func mime(_ ext: String) -> String {
        switch ext.lowercased() {
        case "html": return "text/html; charset=utf-8"
        case "js": return "text/javascript; charset=utf-8"
        case "json", "webmanifest": return "application/json"
        case "png": return "image/png"
        case "svg": return "image/svg+xml"
        case "css": return "text/css; charset=utf-8"
        case "txt": return "text/plain; charset=utf-8"
        default: return "application/octet-stream"
        }
    }
}

// runs before the page: marks the app, sends downloads made from blob or data links and window.print to the app
let pageShim = """
(function(){
  if (window.__kiShim) return; window.__kiShim = 1;
  window.KundliIOS = 1; window.__IOS_APP__ = 1;
  var urls = {}, oc = URL.createObjectURL;
  URL.createObjectURL = function(b){ var u = oc.call(URL, b); try { urls[u] = b; } catch (e) {} return u; };
  function send(b, n){ var r = new FileReader(); r.onload = function(){ var s = String(r.result);
    window.webkit.messageHandlers.save.postMessage({ name: n || 'download', data: s.slice(s.indexOf(',') + 1), mime: b.type || 'application/octet-stream' }); }; r.readAsDataURL(b); }
  function grab(a){ var h = a.href || ''; if (!a.hasAttribute('download') || !(h.indexOf('blob:') === 0 || h.indexOf('data:') === 0)) return false;
    var n = a.getAttribute('download') || 'download'; if (urls[h]) { send(urls[h], n); return true; }
    fetch(h).then(function(r){ return r.blob(); }).then(function(b){ send(b, n); }); return true; }
  var ck = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function(){ if (grab(this)) return; return ck.call(this); };
  document.addEventListener('click', function(e){ var a = e.target && e.target.closest && e.target.closest('a[download]'); if (a && grab(a)) e.preventDefault(); }, true);
  window.print = function(){ try { window.dispatchEvent(new Event('beforeprint')); } catch (e) {} setTimeout(function(){ window.webkit.messageHandlers.kprint.postMessage(1); }, 120); };
})();
"""

final class WebController: UIViewController, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    var web: WKWebView!
    var told = false
    var ready = false          // the page has loaded and can be called
    var loginCall: String?     // an AI login that came back before the page was ready

    // Safari hands the one-time code of the AI login back: only plain code characters are let through to the page, and the page
    // itself takes it only if it started this login (it checks the state and holds the secret)
    func loginBack(_ url: URL) {
        guard url.scheme?.lowercased() == loginScheme, url.host == "login",
              let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems,
              let code = items.first(where: { $0.name == "code" })?.value, let st = items.first(where: { $0.name == "state" })?.value,
              code.range(of: "^[A-Za-z0-9_.~-]{4,300}$", options: .regularExpression) != nil,
              st.range(of: "^[A-Za-z0-9_.~-]{8,80}$", options: .regularExpression) != nil else { return }
        print("KUNDLI_LOGIN back")
        fflush(stdout)
        let js = "window.__loginBack ? (window.__loginBack('\(code)','\(st)'), 1) : 0"
        if ready { callPage(js) } else { loginCall = js }
    }

    func callPage(_ js: String) {
        web.evaluateJavaScript(js) { value, _ in
            print("KUNDLI_LOGIN page=\((value as? Int) ?? 0)")
            fflush(stdout)
        }
    }

    override var preferredStatusBarStyle: UIStatusBarStyle { return .lightContent }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = barColor
        let cfg = WKWebViewConfiguration()
        cfg.websiteDataStore = WKWebsiteDataStore.default()
        if let www = Bundle.main.url(forResource: "www", withExtension: nil) {
            cfg.setURLSchemeHandler(BundleFiles(root: www), forURLScheme: appScheme)
        }
        cfg.userContentController.addUserScript(WKUserScript(source: pageShim, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        cfg.userContentController.add(self, name: "save")
        cfg.userContentController.add(self, name: "kprint")
        cfg.allowsInlineMediaPlayback = true
        web = WKWebView(frame: .zero, configuration: cfg)
        web.navigationDelegate = self
        web.uiDelegate = self
        web.allowsBackForwardNavigationGestures = false
        web.isOpaque = false
        web.backgroundColor = .white
        web.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(web)
        // the page stays inside the safe area: below the status bar and notch, above the home bar
        let g = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            web.topAnchor.constraint(equalTo: g.topAnchor),
            web.bottomAnchor.constraint(equalTo: g.bottomAnchor),
            web.leadingAnchor.constraint(equalTo: g.leadingAnchor),
            web.trailingAnchor.constraint(equalTo: g.trailingAnchor)
        ])
        if let start = URL(string: "\(appScheme)://\(appHost)/index.html") { web.load(URLRequest(url: start)) }
    }

    // one line on standard output once the app has started inside the page (read by the simulator test)
    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        ready = true
        if let js = loginCall { loginCall = nil; callPage(js) }
        if told { return }
        // the count of screens, how many texts the app's own script has filled in (0 if the script did not run), and whether
        // the page has the browser's own encryption (the app lock needs it; WebKit gives it only to a secure page)
        let probe = "(function(){var t=document.querySelectorAll('[data-t]'),f=0;for(var i=0;i<t.length;i++)if(t[i].textContent.replace(/\\s/g,'').length)f++;return document.querySelectorAll('section.screen').length+' filled='+f+' secure='+(window.isSecureContext?1:0)+' subtle='+((window.crypto&&crypto.subtle)?1:0);})()"
        webView.evaluateJavaScript(probe) { [weak self] value, _ in
            guard let s = self, !s.told else { return }
            s.told = true
            print("KUNDLI_READY screens=\((value as? String) ?? "-1")")
            fflush(stdout)
        }
    }

    // the app's own pages stay inside; other sites open in Safari
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url, let scheme = url.scheme?.lowercased() else { decisionHandler(.cancel); return }
        if scheme == appScheme || scheme == "about" || scheme == "blob" || scheme == "data" { decisionHandler(.allow); return }
        if ["http", "https", "mailto", "tel", "sms", "whatsapp"].contains(scheme) { UIApplication.shared.open(url) }
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url, let scheme = url.scheme?.lowercased(), ["http", "https", "mailto", "tel"].contains(scheme) { UIApplication.shared.open(url) }
        return nil
    }

    // a page that has stopped (memory pressure) comes back by itself
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }

    // the page's alert, confirm and prompt boxes as normal iOS dialogs
    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in completionHandler(false) })
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
        let a = UIAlertController(title: nil, message: prompt, preferredStyle: .alert)
        a.addTextField { f in f.text = defaultText }
        a.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in completionHandler(nil) })
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(a.textFields?.first?.text) })
        present(a, animated: true)
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        if message.name == "kprint" { printPage(); return }
        guard message.name == "save", let d = message.body as? [String: Any],
              let b64 = d["data"] as? String, let data = Data(base64Encoded: b64) else { return }
        let raw = (d["name"] as? String) ?? "download"
        // the file name comes from the page, so only its last part is used and odd characters are dropped
        var name = (raw as NSString).lastPathComponent.replacingOccurrences(of: ":", with: "-")
        if name.isEmpty || name == "." || name == ".." { name = "download" }
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent("share", isDirectory: true)
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        let file = dir.appendingPathComponent(name)
        do { try data.write(to: file, options: .atomic) } catch { return }
        let sheet = UIActivityViewController(activityItems: [file], applicationActivities: nil)
        if let pop = sheet.popoverPresentationController {
            pop.sourceView = view
            pop.sourceRect = CGRect(x: view.bounds.midX, y: view.bounds.midY, width: 1, height: 1)
            pop.permittedArrowDirections = []
        }
        present(sheet, animated: true)
    }

    func printPage() {
        let pc = UIPrintInteractionController.shared
        let info = UIPrintInfo(dictionary: nil)
        info.outputType = .general
        info.jobName = web.title ?? "Kundli"
        pc.printInfo = info
        pc.printFormatter = web.viewPrintFormatter()
        pc.present(animated: true) { [weak self] _, _, _ in
            self?.web.evaluateJavaScript("try { window.dispatchEvent(new Event('afterprint')); } catch (e) {}", completionHandler: nil)
        }
    }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        let w = UIWindow(frame: UIScreen.main.bounds)
        w.backgroundColor = barColor
        w.rootViewController = WebController()
        w.makeKeyAndVisible()
        window = w
        #if targetEnvironment(simulator)
        // the simulator test hands the login address in here: a script cannot press "Open" in the question iOS asks first
        if let t = ProcessInfo.processInfo.environment["KUNDLI_TEST_URL"], let u = URL(string: t) { _ = self.application(application, open: u) }
        #endif
        return true
    }

    func application(_ app: UIApplication, open url: URL, options: [UIApplication.OpenURLOptionsKey: Any] = [:]) -> Bool {
        guard url.scheme?.lowercased() == loginScheme, let c = window?.rootViewController as? WebController else { return false }
        c.loadViewIfNeeded()
        c.loginBack(url)
        return true
    }
}
