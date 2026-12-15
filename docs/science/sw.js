// Caches the whole app on first visit so it keeps working with no internet.
const CACHE = 'sciencequest-v6-659d9339';
const OLD = []; // caches of retired apps that used this address
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => (k.indexOf('sciencequest-') === 0 || OLD.indexOf(k.split('-')[0]) !== -1) && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  // Own cache first, then the network, then any other cache (for example the site-wide one)
  e.respondWith(
    caches.open(CACHE).then(c => c.match(e.request, { ignoreSearch: true }))
      .then(hit => hit || fetch(e.request).catch(() => caches.match(e.request, { ignoreSearch: true })))
  );
});
