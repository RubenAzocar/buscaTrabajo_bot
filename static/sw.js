const CACHE_NAME = 'jobbot-v2';
const ASSETS = [
  '/',
  '/static/icon.png',
  '/static/manifest.json'
];

// Instalar el Service Worker
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(ASSETS))
      .then(self.skipWaiting())
  );
});

// Activar
self.addEventListener('activate', event => {
  event.waitUntil(self.clients.claim());
});

// Estrategia: Network first, fallback to cache for offline basic display
self.addEventListener('fetch', event => {
  event.respondWith(
    fetch(event.request)
      .catch(() => caches.match(event.request))
  );
});
