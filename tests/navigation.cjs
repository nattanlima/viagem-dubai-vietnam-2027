/* Teste de integração do app no DOM (linkedom): abas, dias, folha de detalhe, reservas e compartilhamento. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { parseHTML } = require('linkedom');

const folder = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(folder, 'index.html'), 'utf8');
assert(!/__CSS__|__TRIP__|__APP__|__HOTELS__|__RAMADAN__|__REVIEW__|__FASES__|__CUIDADOS__/.test(html));

function boot(hash = '', search = '') {
  const { document, window } = parseHTML(html);
  const storage = new Map();
  const loc = { hash, search, origin: 'https://example.test', pathname: '/viagem/', protocol: 'https:' };
  const history = { replaceState(_s, _t, url) { const [, h = ''] = String(url).split('#'); loc.hash = h ? '#' + h : ''; } };
  for (const d of document.querySelectorAll('dialog')) { d.showModal = () => d.setAttribute('open', ''); d.close = () => d.removeAttribute('open'); Object.defineProperty(d, 'open', { get: () => d.hasAttribute('open') }); }
  let shared = null;
  const context = vm.createContext({
    document, window, console, URLSearchParams, Intl, Date, JSON, Math, Promise, Set, Map, Object, String, Number, Array, RegExp, isNaN,
    btoa: s => Buffer.from(s, 'binary').toString('base64'), atob: s => Buffer.from(s, 'base64').toString('binary'),
    escape, unescape, encodeURIComponent, decodeURIComponent,
    location: loc, history, scrollTo() {}, scrollY: 0, setInterval: () => 1, setTimeout: () => 1, clearTimeout() {},
    localStorage: { getItem: k => storage.get(k) ?? null, setItem: (k, v) => storage.set(k, v) },
    navigator: { onLine: true, share: d => { shared = d; return Promise.resolve(); } },
    matchMedia: () => ({ matches: false }), fetch: () => Promise.reject(new Error('offline')),
    addEventListener: window.addEventListener.bind(window), open() {}
  });
  context.window = context;
  vm.runInContext(document.querySelector('#travel-app').textContent, context, { timeout: 10000 });
  const $ = s => { const el = document.querySelector(s); assert(el, s); return el; };
  return { document, context, $, loc, storage, getShared: () => shared, click: s => $(s).click() };
}

const TRIP = JSON.parse(html.match(/<script id="trip-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const days = TRIP.data.days.map(d => d.n);

/* Antes da viagem: abre em Hoje com contagem e prazos. */
let app = boot('', '?agora=2027-01-05T10:00:00-03:00');
assert(!app.$('#v-hoje').hidden);
assert(app.$('#hoje-box').textContent.includes('dias para embarcar'));
assert(app.$('#hoje-box').textContent.includes('Burj Khalifa'));
assert.equal(app.document.querySelectorAll('.tabbar button[aria-current=page]').length, 1);

/* Todas as abas. */
for (const tab of ['roteiro', 'mapa', 'reservas', 'mais', 'hoje']) {
  app.click(`[data-tab="${tab}"]`);
  assert.equal(app.document.querySelectorAll('main>.view:not([hidden])').length, 1);
  assert(!app.$(`#v-${tab}`).hidden, tab);
  assert.equal(app.$(`[data-tab="${tab}"]`).getAttribute('aria-current'), 'page');
}

/* Roteiro: os 15 dias, fotos, trechos e folha de detalhe. */
app.click('[data-tab="roteiro"]');
for (const n of days) {
  app.click(`#days [data-day="${n}"]`);
  assert.equal(app.$('#days [aria-selected=true]').dataset.day, String(n));
  const text = app.$('#day').textContent;
  assert(text.includes(`${n} de fevereiro`));
  assert(!/undefined|NaN/.test(app.$('#day').innerHTML), `dia ${n}`);
  const day = TRIP.data.days.find(d => d.n === n);
  assert.equal(app.document.querySelectorAll('#day .stop').length, day.events.length, `paradas do dia ${n}`);
  for (const e of day.events) assert(text.includes(TRIP.data.items[e.id].name.replace(/ (—|·) hotel (sugerido|escolhido)$/, '')), `${n}: ${e.id}`);
  for (const img of app.document.querySelectorAll('#day img')) assert(/^assets\/p\/.+\.jpg$/.test(img.getAttribute('src')));
  if (day.events.length) {
    const legs = app.document.querySelectorAll('#day .leg');
    assert(legs.length >= 1, `trechos no dia ${n}`);
    app.click('#day .stop-card');
    assert(app.$('#sheet').open);
    assert(app.$('#sheet-body').textContent.includes('Como chegar'));
    assert(!/undefined|NaN/.test(app.$('#sheet-body').innerHTML));
    app.click('#sheet-close'); assert(!app.$('#sheet').open);
  }
}
assert(app.$('#day').textContent.includes('Dubai → Rio') || app.$('#day').textContent.includes('25 de fevereiro'));
app.click('[data-step="-1"]'); assert.equal(app.$('#days [aria-selected=true]').dataset.day, '24');
assert.equal(app.loc.hash, '#roteiro/24');
/* Mostrar endereço */
app.click('[data-day="24"]'); app.click('#day .stop-card'); app.click('#sheet-body [data-show]');
assert(app.$('#show').open && app.$('#show-body').textContent.includes('Mostre esta tela'));

/* Durante a viagem: Hoje mostra a atividade em curso no fuso de Dubai. */
const during = boot('#hoje', '?agora=2027-02-22T16:10:00%2B04:00');
const hoje = during.$('#hoje-box').textContent;
assert(hoje.includes('Agora') && hoje.includes('Miracle Garden') && hoje.includes('Global Village'), hoje.slice(0, 300));
assert(during.$('#appbar-title').textContent.includes('22 fev'));
during.click('[data-tab="roteiro"]'); assert.equal(during.$('#days [aria-selected=true]').dataset.day, '22');
const hanoi = boot('#hoje', '?agora=2027-02-18T09:00:00%2B07:00');
assert(hanoi.$('#hoje-box').textContent.includes('Mausoléu') || hanoi.$('#hoje-box').textContent.includes('18 de fevereiro'));

/* Reservas: muda status, guarda e compartilha por link. */
app.click('[data-tab="reservas"]');
const groups = app.document.querySelectorAll('#res-box .res-group');
assert.equal(groups.length, 5);
for (const id of ['burj', 'palm', 'aquarium', 'frame', 'garden']) assert(app.$(`#res-box [data-res="${id}"]`));
app.click('#res-box [data-state="burj"]');
assert.equal(JSON.parse(app.storage.get('trip2027-reservas-v1')).burj.s, 'done');
assert(app.$('#res-box [data-res="burj"]').textContent.includes('Reservado'));
app.click('#share-res');
const url = app.getShared().url; assert(url.includes('#reservas?importar='));
const other = boot('#' + url.split('#')[1]);
assert(other.$('#res-box').textContent.includes('Importar marcações'));
other.click('#imp-yes');
assert.equal(JSON.parse(other.storage.get('trip2027-reservas-v1')).burj.s, 'done');

/* Mais: páginas com o conteúdo original e lista de decisões. */
app.click('[data-tab="mais"]');
for (const page of ['voos', 'hoteis', 'ramada', 'decisoes', 'resumo', 'creditos', 'sobre']) {
  app.click(`#mais-menu [data-go="mais/${page}"]`);
  assert(!app.$(`[data-page="${page}"]`).hidden, page);
  assert(app.$(`[data-page="${page}"]`).textContent.trim().length > 40, page);
  app.click('#mais-page .back');
}
app.click('[data-go="mais/decisoes"]');
const check = app.$('[data-check="0"]'); check.checked = true;
check.dispatchEvent(new app.document.defaultView.Event('change', { bubbles: true }));
assert.equal(JSON.parse(app.storage.get('trip2027checks-v2'))[0], true);
assert(app.$('[data-page="hoteis"]').textContent.includes('Acoustic'));
assert(app.$('[data-page="ramada"]').textContent.includes('Ramadã'));
assert(app.$('#credits').textContent.includes('OpenStreetMap'));

/* Endereços antigos continuam funcionando. */
for (const [hash, view] of [['#itinerary', 'roteiro'], ['#hotels', 'mais'], ['#review', 'mais'], ['#overview', 'hoje'], ['#invalido', 'hoje']]) {
  assert(!boot(hash).$(`#v-${view}`).hidden, hash);
}
console.log(`PASS: 5 abas; ${days.length} dias com paradas, trechos e folha de detalhe; Hoje antes e durante a viagem (Dubai e Hanói); reservas com status, link e importação; páginas de Mais; endereços antigos.`);
console.log('Integração de DOM apenas: renderização e mapa real são conferidos no navegador.');
