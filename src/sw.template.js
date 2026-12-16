/* Service worker do roteiro: abre sem internet depois da primeira visita. */
const VERSION = '__VERSION__';
const SHELL = 'trip-shell-' + VERSION;
const ASSETS = 'trip-assets';
const TILES = 'trip-tiles';
const PRECACHE = __PRECACHE__;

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
