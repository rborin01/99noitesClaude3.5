// Service worker configuration
import { precacheAndRoute } from 'workbox-precaching';
import { registerRoute } from 'workbox-routing';
import { CacheFirst, NetworkFirst } from 'workbox-strategies';
import { ExpirationPlugin } from 'workbox-expiration';
import { CacheableResponsePlugin } from 'workbox-cacheable-response';

// Precache static assets
precacheAndRoute(self.__WB_MANIFEST);

// Cache page navigations
registerRoute(
  // Check if the request is a navigation request
  ({ request }) => request.mode === 'navigate',
  // Use a Network First caching strategy
  new NetworkFirst({
    // Put all cached files in a cache named 'pages-cache'
    cacheName: 'pages-cache',
    plugins: [
      // Only cache responses with these statuses
      new CacheableResponsePlugin({
        statuses: [200],
      }),
    ],
  })
);

// Cache static assets (images, styles, scripts)
registerRoute(
  // Check if the request is for an image, style, or script
  ({ request }) =>
    request.destination === 'image' ||
    request.destination === 'style' ||
    request.destination === 'script',
  // Use a Cache First caching strategy
  new CacheFirst({
    // Put all cached files in a cache named 'assets-cache'
    cacheName: 'assets-cache',
    plugins: [
      // Only cache responses with these statuses
      new CacheableResponsePlugin({
        statuses: [200],
      }),
      // Cache up to 50 items, delete items after 30 days
      new ExpirationPlugin({
        maxEntries: 50,
        maxAgeSeconds: 30 * 24 * 60 * 60,
      }),
    ],
  })
);

// Offline fallback
self.addEventListener('fetch', (event) => {
  if (event.request.mode === 'navigate') {
    event.respondWith(
      (async () => {
        try {
          // Try to get the response from the network
          return await fetch(event.request);
        } catch (error) {
          // If network request fails, return the offline page
          const cache = await caches.open('pages-cache');
          const cachedResponse = await cache.match('/offline.html');
          return cachedResponse;
        }
      })()
    );
  }
});