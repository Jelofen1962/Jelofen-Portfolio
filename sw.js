/* clean up the old v7 font cache. newer versions don't register this */
self.addEventListener('install', event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const key of await caches.keys()) {
    if (key.startsWith('portfolio-font-cache-')) await caches.delete(key);
  }
  await self.registration.unregister();
  await self.clients.claim();
})()));
