// Rastro Bunker - service worker.
// 1) Permite INSTALAR el sitio como app (no cachea el catalogo a proposito).
// 2) Recibe los avisos de la caja (Web Push): recibos para el telefono del bunker y ventas para el dueño.
const VERSION = 'rb-v6';
const AVISO = 'https://pumdulcvvnxsdagnysur.supabase.co/functions/v1/aviso', ANON = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1bWR1bGN2dm54c2RhZ255c3VyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTUyNTY3NDYsImV4cCI6MjExMDgzMjc0Nn0.uL6KZifTwgOy1nc7VBvgjyiyXjFqWJZIsfWUPKR-wcQ';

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
  // confirma que el telefono lo recibio y si lo pudo mostrar (sirve para avisos-prueba.html)
  e.waitUntil((async () => {
    let error = '';
    try { await self.registration.showNotification(d.title || 'Rastro Búnker', opt); } catch (x) { error = String(x); }
    try { const c = new BroadcastChannel('rb-push'); c.postMessage({ tag: d.tag || '', error }); c.close(); } catch (x) {}
    try { const s = await self.registration.pushManager.getSubscription(); if (s) await fetch(AVISO, { method: 'POST', headers: { Authorization: 'Bearer ' + ANON, apikey: ANON, 'Content-Type': 'application/json' }, body: JSON.stringify({ accion: 'recibido', endpoint: s.endpoint }) }); } catch (x) {}
  })());
});

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const url = new URL((e.notification.data && e.notification.data.url) || 'caja.html', self.registration.scope).href;
  e.waitUntil(clients.openWindow(url));
});

/* 26-dic: si el navegador cambia o vence el registro, se vuelve a registrar solo, sin abrir la caja */
self.addEventListener('pushsubscriptionchange', (e) => {
  e.waitUntil((async () => {
    const k = 'BMxsrBZH1PoJ9UF8k9iRYwJUI8yxKempdr9I1xLpAfNHrztr4wPnkRnS8nu9wWMUlgoYl5MJvsBymtY_ECAxlC0'.replace(/-/g, '+').replace(/_/g, '/') + '=';
    const s = e.newSubscription || await self.registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: Uint8Array.from(atob(k), (c) => c.charCodeAt(0)) });
    await fetch(AVISO, { method: 'POST', headers: { Authorization: 'Bearer ' + ANON, apikey: ANON, 'Content-Type': 'application/json' }, body: JSON.stringify({ accion: 'sub', canal: 'avisos', sub: s.toJSON(), quien: 'renovado solo' }) });
  })());
});
