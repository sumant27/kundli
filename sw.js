// keeps the app working offline once opened; the page itself is fetched fresh when online so updates arrive.
// Only this app's own caches are touched: other sites on the same address keep theirs.
const PREFIX = 'kundli-report-maker-', C = PREFIX + '3.1.1-20261224a';
const OLD = /^kundli-20\d{6}[a-z]?$/; // names used by earlier versions of this app
const CORE = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable.png', './apple-touch-icon.png', './favicon-32.png'];
// the desktop app's own local addresses (sign-in hand-off and health checks) are never cached
const SKIP = new Set(['/oauth-cb', '/oauth-code', '/__alive', '/__kundli']);
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C && (k.startsWith(PREFIX) || OLD.test(k))).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request, u = new URL(req.url);
  if (req.method !== 'GET' || u.hostname === 'open-meteo.com' || u.hostname.endsWith('.open-meteo.com')) return;
  if (u.origin === self.location.origin) {
    // an address that carries a one-time login code is never kept (nor the small page that leads back to the phone app)
    if (SKIP.has(u.pathname) || u.pathname.endsWith('/app-login.html') || u.searchParams.has('code')) return;
    e.respondWith(fetch(req).then(async r => {
      if (r.ok) { const cp = r.clone(); caches.open(C).then(c => c.put(req, cp)).catch(() => {}); return r; }
      // the server answered with an error (the site was moved or taken down): opening the app still shows the saved copy
      if (req.mode === 'navigate') { const c = await caches.open(C), hit = (await c.match(req)) || (await c.match('./index.html')); if (hit) return hit; }
      return r;
    })
      .catch(async () => {
        const c = await caches.open(C), hit = await c.match(req);
        if (hit) return hit;
        // only a page load falls back to the saved app; a missing picture or file stays missing
        if (req.mode === 'navigate') { const shell = await c.match('./index.html'); if (shell) return shell; }
        return Response.error();
      }));
    return;
  }
  if (u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open(C).then(async c => {
      const hit = await c.match(req);
      const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()).catch(() => {}); return r; }).catch(() => hit || Response.error());
      return hit || net;
    }));
  }
});
