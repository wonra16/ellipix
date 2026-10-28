/* Ellipix service worker: installable app, offline shell, Web Push, share target.
   Data (/api/*) is never cached: the workspace is always read fresh from the server. */
const SHELL = 'ellipix-shell-v1';
const SHELL_FILES = ['/giris', '/v2/ortak.css', '/icon.svg', '/manifest.webmanifest'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(SHELL_FILES)).catch(() => {}).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== SHELL).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin || url.pathname.startsWith('/api/')) return;
  // network first; the cached shell only when offline
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request).then(r => r || caches.match('/giris'))));
});

self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (_) { d = {body: e.data ? e.data.text() : ''}; }
  e.waitUntil(self.registration.showNotification(d.title || 'Ellipix', {
    body: d.body || '', icon: '/icon.svg', badge: '/icon.svg', data: {url: d.url || '/v2'}, tag: d.tag || undefined
  }));
});

self.addEventListener('notificationclick', e => {
  e.notification.close();
  const target = new URL((e.notification.data && e.notification.data.url) || '/v2', location.origin);
  if (target.origin !== location.origin) return;  // a notification only opens our own pages
  e.waitUntil(self.clients.matchAll({type: 'window', includeUncontrolled: true}).then(list => {
    for (const c of list) if (new URL(c.url).origin === location.origin && 'focus' in c) { c.navigate(target.href); return c.focus(); }
    return self.clients.openWindow(target.href);
  }));
});
