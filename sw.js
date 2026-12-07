/* 我的簡報室 service worker
 * - 頁面與 presentations.json：先抓網路（新上傳的簡報立刻看得到），離線時用快取。
 * - 圖片、封面等靜態檔：先用快取，背景更新。
 * - 開過的簡報會留在快取中，離線也能再開。
 * 修改快取策略時請把 VERSION 加一，舊快取會自動清除。
 */
const VERSION = 'v1';
const CACHE = `presentation-hub-${VERSION}`;
const CORE = ['./', 'presentations.json', 'manifest.webmanifest',
  'assets/icons/icon-192.png', 'assets/icons/icon-512.png'];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('presentation-hub-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const offlinePage = () => new Response(
  '<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' +
  '<title>目前離線｜我的簡報室</title><body style="font:16px/1.8 system-ui,sans-serif;padding:40px 24px;color:#1c3730;background:#f4f7f5">' +
  '<h1 style="font-size:22px">目前沒有網路連線</h1><p>這一頁還沒有存到這台裝置。連上網路後再開一次，之後離線也能閱讀。</p>' +
  '<p><a href="./" style="color:#187e64">回到簡報室</a></p></body></html>',
  {status: 503, headers: {'Content-Type': 'text/html; charset=utf-8'}});

async function networkFirst(request) {
  const cache = await caches.open(CACHE);
  try {
    const response = await fetch(request);
    if (response.ok) cache.put(request, response.clone());
    return response;
  } catch (error) {
    const cached = await cache.match(request, {ignoreSearch: true});
    if (cached) return cached;
    if (request.mode === 'navigate') return offlinePage();
    throw error;
  }
}

async function staleWhileRevalidate(event) {
  const cache = await caches.open(CACHE);
  const cached = await cache.match(event.request);
  const update = fetch(event.request).then(response => {
    if (response.ok) cache.put(event.request, response.clone());
    return response;
  });
  if (cached) {
    event.waitUntil(update.catch(() => {}));
    return cached;
  }
  return update;
}

self.addEventListener('fetch', event => {
  const {request} = event;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  const path = url.pathname;
  if (request.mode === 'navigate' || /\.(html?|json|md|webmanifest)$/.test(path) || path.endsWith('/')) {
    event.respondWith(networkFirst(request));
  } else {
    event.respondWith(staleWhileRevalidate(event));
  }
});
