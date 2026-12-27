// Service worker for XZ Dance Room — makes the site installable and lets it open offline.
// NETWORK-FIRST: online visitors always get the latest page and JSON (the page's own "new version" check
// keeps working); the cached copy is only used when the network fails. Practice videos and posters come
// from R2 (another origin) and are never cached here, so offline you get the page and lists, not the video.
// JSON is fetched with ?v=<time>, so copies are stored and looked up WITHOUT the query (one copy per file).
// Bump CACHE when the pre-cached list changes.
const CACHE = 'xz-dance-room-v2';
const ASSETS = [
  './',
  './mvs/index.json',
  './concerts/index.json',
  './workout/index.json',
  './workout/curtain.jpg',
  './workout/cover.jpg',
  './fonts/big-shoulders-display-800.woff2',
  './manifest.json',
  './favicon.ico',
  './icons/favicon-32.png',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;   // videos, posters, Douyin, analytics: straight to the network
  const key = req.mode === 'navigate' ? './' : url.origin + url.pathname;

  e.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(key, copy));
        }
        return res;
      })
      .catch(() => caches.match(key, { ignoreSearch: true }))
  );
});
