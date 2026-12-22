// Rastro Bunker - service worker.
// 1) Permite INSTALAR el sitio como app (no cachea el catalogo a proposito).
// 2) Recibe los avisos de la caja (Web Push): recibos para el telefono del bunker y ventas para el dueño.
const VERSION = 'rb-v4';

self.addEventListener('install', (e) => {
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((ks) => Promise.all(ks.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request).catch(() => caches.match(e.request))
  );
});

self.addEventListener('push', (e) => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (x) { d = { title: 'Rastro Búnker', body: e.data ? e.data.text() : '' }; }
  const opt = {
    body: d.body || '',
    icon: 'icon-192.png',
    badge: 'icon-192.png',
    image: d.image || undefined,
    tag: d.tag || undefined,
    renotify: !!d.tag,
    requireInteraction: !!d.accion,
    vibrate: [200, 100, 200],
    data: { url: d.url || 'caja.html' },
    actions: d.accion ? [{ action: 'abrir', title: d.accion }] : []
  };
  e.waitUntil(self.registration.showNotification(d.title || 'Rastro Búnker', opt));
});

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const url = new URL((e.notification.data && e.notification.data.url) || 'caja.html', self.registration.scope).href;
  e.waitUntil(clients.openWindow(url));
});
