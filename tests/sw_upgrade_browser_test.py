"""Upgrade of the website in a browser that already has the previous version (with its offline copy and saved kundlis).
Served from a local address, as on GitHub Pages: the previous version is opened, kundlis and settings are saved (including
the remedy setting that 2.1.1 wrote over the language), then the files are replaced with this version and the page is
opened again. Checks: the new version shows at once (no stale offline copy), every kundli and setting is still there, the
language comes back right, the offline copy is the new version, and it opens without internet.
Run:  OLD_REF=<git commit of the previous release> python tests/sw_upgrade_browser_test.py   (default: v2.2.0's commit)
"""
import asyncio, functools, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading
from playwright.async_api import async_playwright

ROOT = os.environ.get('KUNDLI_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get('KUNDLI_REPO') or ROOT
OLD_REF = os.environ.get('OLD_REF', 'fb3aec7')   # v2.2.0 (the release before this one)
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'version.json', 'privacy.html', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'favicon-32.png']
fails = []
def check(ok, msg):
    print(('ok   ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def log_message(self, *a): pass

def put_old(dst):
    for f in FILES:
        data = subprocess.run(['git', '-C', REPO, 'show', f'{OLD_REF}:{f}'], capture_output=True, check=True).stdout
        open(os.path.join(dst, f), 'wb').write(data)
def put_new(dst):
    for f in FILES + ['app-login.html']: shutil.copyfile(os.path.join(ROOT, f), os.path.join(dst, f))
def ver(f): return json.load(open(f))['version']

async def main():
    serve = tempfile.mkdtemp(prefix='kundli-sw-'); put_old(serve)
    old_v, new_v = ver(os.path.join(serve, 'version.json')), ver(os.path.join(ROOT, 'version.json'))
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=serve)); port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f'http://localhost:{port}/'   # the app registers its offline worker on https or localhost only
    profiles = [dict(id=f'p{i}', name=f'Person {i}', gender='female' if i % 2 else 'male', date=f'198{i % 10}-0{1 + i % 9}-1{i % 9}', time='07:3' + str(i % 10),
                     place='Delhi', lat=28.61, lon=77.21, tz=5.5, zone='Asia/Kolkata', node='mean', ayan='lahiri', rise='visible',
                     events=[{'id': f'e{i}', 'd': '2010-05-05', 'k': 'job', 't': 'first job'}]) for i in range(12)]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1200, 'height': 900})
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(url); await pg.wait_for_timeout(800)
        await pg.evaluate("() => Promise.race([navigator.serviceWorker.ready.then(() => true), new Promise((_, r) => setTimeout(() => r(new Error('no service worker')), 15000))])")
        # what 2.1.1 left after a remedy focus was chosen in Hindi: the language overwritten by an object
        await pg.evaluate("p => localStorage.setItem('kundli-maker-v1', JSON.stringify({ profiles: p, curId: 'p3', ui: { 0: 'h', 1: 'i', upFocus: 'career', upTrad: 'par' }, chartStyle: 'south' }))", profiles)
        await pg.reload(); await pg.wait_for_timeout(1000)
        foot = await pg.evaluate("() => document.querySelector('.foot').textContent")
        check(('v' + old_v) in foot and await pg.evaluate("() => !!navigator.serviceWorker.controller"), f'previous version {old_v} open, its offline copy in charge')
        put_new(serve)
        await pg.reload(); await pg.wait_for_timeout(1500)
        foot = await pg.evaluate("() => document.querySelector('.foot').textContent")
        check(('v' + new_v) in foot, f'the new version {new_v} shows on the first visit after the update ({foot.strip()[-12:]})')
        st = await pg.evaluate("() => JSON.parse(localStorage.getItem('kundli-maker-v1'))")
        names = [x['name'] for x in st['profiles']]
        check(len(names) == 12 and names == [x['name'] for x in profiles] and all(len(x.get('events') or []) == 1 for x in st['profiles']), f'all 12 kundlis with their events kept ({len(names)})')
        check(st.get('curId') == 'p3' and st.get('chartStyle') == 'south', 'the open kundli and chart style kept')
        check(await pg.input_value('#uiSel') == 'hi' and st.get('ui') == 'hi', f'the language overwritten by 2.1.1 comes back as Hindi ({st.get("ui")!r})')
        check((st.get('upPrefs') or {}).get('upFocus') == 'career', f'the remedy setting moved to its own place ({st.get("upPrefs")})')
        name = await pg.evaluate("() => document.querySelector('#homeName, .home h2, h2') ? document.body.innerText.includes('Person 3') : false")
        check(name, 'the kundli that was open opens again')
        # wait for the new offline copy, then open without internet
        for _ in range(40):
            keys = await pg.evaluate("() => caches.keys()")
            if any(new_v in k for k in keys) and not any(old_v in k for k in keys): break
            await pg.wait_for_timeout(250)
        check(any(new_v in k for k in keys) and not any(old_v in k for k in keys), f'offline copy replaced: {keys}')
        await ctx.set_offline(True); await pg.reload(); await pg.wait_for_timeout(1200)
        foot = await pg.evaluate("() => document.querySelector('.foot') ? document.querySelector('.foot').textContent : ''")
        check(('v' + new_v) in foot, 'without internet the new version opens from the offline copy')
        check(not errs, f'no page errors {errs[:3]}')
        await b.close()
    httpd.shutdown()
    print('SW upgrade test:', 'passed' if not fails else f'{len(fails)} failed'); sys.exit(1 if fails else 0)

asyncio.run(main())
