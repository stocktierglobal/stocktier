/* StockTier Global — service worker (PWA install + offline fallback).
 *
 * Network-first for HTML pages and JSON data so live stock data is never stale;
 * static assets (icons, manifest) use stale-while-revalidate for instant loads.
 * /api/* (votes, comments, visitor stats) is never intercepted or cached.
 */
const CACHE = 'stocktier-v3';
const CORE = [
  '/',
  '/index.html',
  '/manifest.webmanifest?v=2',
  '/favicon.ico?v=2',
  '/favicon-96x96.png?v=2',
  '/favicon-48x48.png?v=2',
  '/favicon-32x32.png?v=2',
  '/logo.png',
  '/favicon-192x192.png?v=2',
  '/favicon-512x512.png?v=2',
  '/icon-maskable-512.png?v=2',
  '/apple-touch-icon.png?v=2'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => Promise.all(CORE.map((u) => cache.add(new Request(u, { cache: 'reload' })).catch(() => null))))
      .catch(() => null)
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/')) return;

  const accept = req.headers.get('accept') || '';
  const isDoc = req.mode === 'navigate' || accept.indexOf('text/html') >= 0;
  const isData = /\.json$/i.test(url.pathname) || /\.webmanifest$/i.test(url.pathname);

  if (isDoc || isData) {
    /* Network-first: always try the live HTML / stock data; fall back to cache only when offline. */
    event.respondWith(
      fetch(req, { cache: 'no-store' })
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((cache) => cache.put(req, copy)).catch(() => {});
          }
          return res;
        })
        .catch(() =>
          caches.match(req).then((cached) => {
            if (cached) return cached;
            if (isDoc) return caches.match('/index.html').then((idx) => idx || offline());
            return offline();
          })
        )
    );
    return;
  }

  /* Static assets: stale-while-revalidate. */
  event.respondWith(
    caches.match(req).then((cached) => {
      const network = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((cache) => cache.put(req, copy)).catch(() => {});
          }
          return res;
        })
        .catch(() => null);
      return cached || network.then((res) => res || new Response('', { status: 504, statusText: 'offline' }));
    })
  );
});

function offline() {
  return new Response('Offline — reconnect to load the latest data.', {
    status: 503,
    statusText: 'offline',
    headers: { 'Content-Type': 'text/plain; charset=utf-8' }
  });
}
