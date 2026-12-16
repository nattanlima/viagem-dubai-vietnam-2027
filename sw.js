/* Service worker do roteiro: abre sem internet depois da primeira visita. */
const VERSION = '39c663c1';
const SHELL = 'trip-shell-' + VERSION;
const ASSETS = 'trip-assets';
const TILES = 'trip-tiles';
const PRECACHE = ["./", "index.html", "manifest.webmanifest", "assets/icon-192.png", "assets/icon-180.png", "assets/p/dxb-t-44f4b838.jpg", "assets/p/han-t-f64a1ba0.jpg", "assets/p/souks-t-3a9a5d6c.jpg", "assets/p/burj-t-1b159c48.jpg", "assets/p/madinat-t-52b16cd3.jpg", "assets/p/marina-t-fbca1b25.jpg", "assets/p/jbr-t-c6d986c6.jpg", "assets/p/garden-t-88f303ae.jpg", "assets/p/global-t-dc238cd0.jpg", "assets/p/military-t-a8a9bf6e.jpg", "assets/p/lotte-t-79c7ca2c.jpg", "assets/p/trangan-t-8fcd1274.jpg", "assets/p/mausoleum-t-25661ae1.jpg", "assets/p/citadel-t-44a156d8.jpg", "assets/p/huutiep-t-b9d6c787.jpg", "assets/p/bridge-t-b92f82ab.jpg", "assets/p/market-t-f9d2dd8b.jpg", "assets/p/lake-t-ae3b7392.jpg", "assets/p/tranquoc-t-528943ae.jpg", "assets/p/hoalo-t-19a84492.jpg", "assets/p/national-t-b9ff6e40.jpg", "assets/p/opera-t-1f94fdc3.jpg", "assets/p/train-t-6dd64f77.jpg", "assets/p/fahidi-t-12f2ba3a.jpg", "assets/p/b52-t-d1316830.jpg", "assets/p/puppet-t-aaebd4a6.jpg", "assets/p/hoalu-t-2cc6fa42.jpg", "assets/p/murals-t-86c2cb3f.jpg", "assets/p/rove-t-c34905f9.jpg", "assets/p/duong-t-b77e2592.jpg", "assets/p/future-t-57f7e843.jpg", "assets/p/gia-t-50a86efc.jpg", "assets/p/caugo-t-33588eef.jpg", "assets/p/spice-t-c7e4901c.jpg", "assets/p/tea-t-c43ce985.jpg", "assets/p/pai-t-c4f28242.jpg", "assets/p/hidden-t-0be051fd.jpg", "assets/p/atelier-t-2d9eee9c.jpg", "assets/p/mall-t-ad7a8752.jpg", "assets/p/frame-t-1c0afc4b.jpg", "assets/p/tamvi-t-f5808e2b.jpg", "assets/p/badiane-t-a5465091.jpg", "assets/p/base-t-34905488.jpg", "assets/p/thiptara-t-3720ec6d.jpg", "assets/p/huonglien-t-9f1f9296.jpg", "assets/p/millemiglia-t-4a408260.jpg", "assets/p/palm-t-140d4fea.jpg", "assets/p/aquarium-t-0c70d33b.jpg", "assets/p/yalayis-t-8854e821.jpg", "assets/p/mbz-t-3e8f7f8e.jpg", "assets/p/mosque-t-87d2e68a.jpg"];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(SHELL).then(cache => cache.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('trip-shell-') && k !== SHELL).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // Página: rede primeiro (pega atualizações), cache se estiver offline.
  if (req.mode === 'navigate') {
    event.respondWith(fetch(req).then(res => {
      const copy = res.clone();
      caches.open(SHELL).then(c => c.put('index.html', copy));
      return res;
    }).catch(() => caches.match('index.html', {ignoreSearch: true})));
    return;
  }

  // Arquivos com hash no nome: cache primeiro, nunca mudam.
  if (url.origin === location.origin && url.pathname.includes('/assets/')) {
    event.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(ASSETS).then(c => c.put(req, copy)); }
      return res;
    })));
    return;
  }

  // Mapa online (OpenFreeMap): guarda o que já foi visto para consultar sem internet.
  if (url.hostname === 'tiles.openfreemap.org') {
    event.respondWith(caches.open(TILES).then(cache => cache.match(req).then(hit => {
      const net = fetch(req).then(res => { if (res.ok) cache.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })));
  }
});
