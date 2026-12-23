// 探吉 PWA service worker：HTML 與 data JSON 網路優先（永遠先抓最新，失敗才用快取），
// 靜態資產 stale-while-revalidate、推播通知。2026-12-23 修復舊資料問題升 tanji-v7。
const CACHE = 'tanji-v7';
const SHELL = ['/', '/index.html', '/manifest.webmanifest'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(SHELL.map(u =>
    fetch(new Request(u, { cache: 'reload' })).then(r => { if (r.ok) return c.put(u, r); }).catch(() => {})
  ))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname === '/game' || url.pathname.startsWith('/game/')) {
    // 遊戲頁獨立更新：不走主站快取，永遠抓最新版
    return;
  }
  const isData = url.pathname.startsWith('/data/');
  const isHtml = e.request.mode === 'navigate' || url.pathname === '/' || url.pathname.endsWith('.html');
  if (isData || isHtml) {
    // 網路優先＋no-cache revalidate：先抓最新，失敗（離線）才用快取，不先顯示舊資料
    e.respondWith(fetch(new Request(e.request, { cache: 'no-cache' })).then(r => {
      if (r.ok) {
        const copy = r.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
      }
      return r;
    }).catch(() => caches.match(e.request).then(m => m || (isHtml ? caches.match('/index.html') : undefined))));
  } else {
    // 靜態資產（圖示/manifest/圖表）：stale-while-revalidate，背景更新下次生效
    e.respondWith(caches.match(e.request).then(cached => {
      const network = fetch(e.request).then(r => {
        if (r.ok) {
          const copy = r.clone();
          caches.open(CACHE).then(c => c.put(e.request, copy));
        }
        return r;
      }).catch(() => cached);
      return cached || network;
    }));
  }
});
self.addEventListener('push', e => {
  let data = { title: '探吉速報', body: '有新的市場更新', url: '/' };
  try { data = Object.assign(data, e.data.json()); } catch (_) {}
  e.waitUntil(self.registration.showNotification(data.title, {
    body: data.body,
    icon: '/icons/icon-192.png',
    badge: '/icons/icon-192.png',
    data: { url: data.url }
  }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.openWindow(e.notification.data.url || '/'));
});
