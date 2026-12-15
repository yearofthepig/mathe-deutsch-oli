// Site-wide offline cache: the landing page and every app, stored on the first visit.
const CACHE = 'site-cd99a2b364';
const FILES = [
  "./",
  "./index.html",
  "./math/",
  "./math/index.html",
  "./math/manifest.webmanifest",
  "./math/icon-192.png",
  "./math/icon-512.png",
  "./german/",
  "./german/index.html",
  "./german/manifest.webmanifest",
  "./german/icon-192.png",
  "./german/icon-512.png",
  "./geo/",
  "./geo/index.html",
  "./geo/manifest.webmanifest",
  "./geo/icon-192.png",
  "./geo/icon-512.png",
  "./science/",
  "./science/index.html",
  "./science/manifest.webmanifest",
  "./science/icon-192.png",
  "./science/icon-512.png",
  "./french/",
  "./french/index.html",
  "./french/manifest.webmanifest",
  "./french/icon-192.png",
  "./french/icon-512.png",
  "./space/",
  "./space/index.html",
  "./space/manifest.webmanifest",
  "./space/icon-192.png",
  "./space/icon-512.png",
  "./optics/",
  "./optics/index.html",
  "./optics/manifest.webmanifest",
  "./optics/icon-192.png",
  "./optics/icon-512.png"
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.indexOf('site-') === 0 && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.open(CACHE).then(c => c.match(e.request, { ignoreSearch: true }))
      .then(hit => hit || fetch(e.request).catch(() => (e.request.mode === 'navigate' ? caches.match('./index.html') : undefined)))
  );
});
