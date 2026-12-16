'use strict';
/* Roteiro de bolso · Dubai e Hanói, fevereiro de 2027. Sem dependências no carregamento inicial. */
const TRIP = JSON.parse(document.getElementById('trip-data').textContent);
const DATA = TRIP.data, ITEMS = DATA.items, DAYS = DATA.days, LEGS = TRIP.legs, PHOTOS = TRIP.photos, MEDIA = TRIP.media;
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ext = (url, label, cls = '') => `<a class="${cls}" href="${esc(url)}" target="_blank" rel="noopener">${esc(label)} ↗</a>`;
const mapsSearch = p => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(p.query);
const mapsDir = (p, mode = 'driving') => 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(p.query) + '&travelmode=' + mode;
const legUrl = l => 'https://www.google.com/maps/dir/?api=1&origin=' + encodeURIComponent(ITEMS[l.a].query) + '&destination=' + encodeURIComponent(ITEMS[l.b].query) + '&travelmode=' + (l.profile === 'foot' ? 'walking' : l.profile === 'train' ? 'transit' : 'driving');
const cleanName = n => n.replace(/ (—|·) hotel (sugerido|escolhido)$/, '');
const KIND_ICON = {Passeio: '🏛', Restaurante: '🍽', Café: '☕', Hotel: '🏨', Voo: '✈', Trem: '🚆'};
const TZ = {Dubai: 'Asia/Dubai', 'Hanói': 'Asia/Ho_Chi_Minh', 'Em trânsito': 'America/Sao_Paulo'};
const TZ_LABEL = {Dubai: 'UTC+4', 'Hanói': 'UTC+7', 'Em trânsito': 'Rio'};
const cityClass = c => 'c-' + String(c).split(' ')[0];
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }
};
const FLIGHTS = [
  ['11 fev · 03:45', 'GIG T2', '12 fev · 00:35', 'DXB T3', 'EK248', '2027-02-11T03:45:00-03:00'],
  ['15 fev · 03:40', 'DXB T3', '15 fev · 12:55', 'HAN T2', 'EK394', '2027-02-15T03:40:00+04:00'],
  ['21 fev · 00:35', 'HAN T2', '21 fev · 05:00', 'DXB T3', 'EK395', '2027-02-21T00:35:00+07:00'],
  ['25 fev · 08:05', 'DXB T3', '25 fev · 15:55', 'GIG T2', 'EK247', '2027-02-25T08:05:00+04:00']
];
const TRIP_START = Date.parse('2027-02-11T03:45:00-03:00');

/* ---------- Tempo ---------- */
function nowDate() {
  const q = new URLSearchParams(location.search).get('agora');
  if (q) { const t = Date.parse(q); if (!isNaN(t)) return new Date(t); }
  return new Date();
}
function localParts(date, tz) {
  const f = new Intl.DateTimeFormat('en-CA', {timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'});
  const p = Object.fromEntries(f.formatToParts(date).map(x => [x.type, x.value]));
  return {y: +p.year, m: +p.month, d: +p.day, min: (+p.hour) * 60 + (+p.minute), hm: p.hour + ':' + p.minute};
}
/* Dia da viagem em andamento, no fuso da cidade daquele dia. */
function tripNow() {
  const date = nowDate();
  for (const day of DAYS) {
    const p = localParts(date, TZ[day.city]);
    if (p.y === 2027 && p.m === 2 && p.d === day.n) return {phase: 'during', day, min: p.min, hm: p.hm};
  }
  return {phase: date.getTime() < TRIP_START ? 'before' : 'after', date};
}
const startMin = t => { const m = String(t).match(/(\d{1,2}):(\d{2})/); return m ? (+m[1]) * 60 + (+m[2]) : null; };
const shortTime = t => { const m = String(t).match(/\d{1,2}:\d{2}/g); return m ? m.join('–') : t; };
const fmtMin = s => { const m = Math.max(1, Math.round(s / 60)); return m >= 60 ? `${Math.floor(m / 60)}h${String(m % 60).padStart(2, '0')}` : `${m} min`; };
const fmtKm = d => (d / 1000).toLocaleString('pt-BR', {maximumFractionDigits: 1}) + ' km';
const MODE = {car: 'carro', foot: 'a pé', train: 'trem'};

/* ---------- Reservas ---------- */
const RES_KEY = 'trip2027-reservas-v1';
let resState = store.get(RES_KEY, {});
const dateFrom = (dd, mm, yy) => new Date(Date.UTC(yy ? (+yy < 100 ? 2000 + +yy : +yy) : (+mm >= 10 ? 2026 : 2027), +mm - 1, +dd));
function bookingWindow(p) {
  const txt = p.status + ' ' + p.book;
  const m = [...txt.matchAll(/(\d{1,2})\/(\d{2})(?:\/(\d{2,4}))?/g)];
  if (!m.length) return null;
  const from = m.find(x => x.index >= 0);
  if (/a partir de/i.test(p.status) || /a partir de/i.test(p.alerts?.map(a => a.title).join(' ') || '')) return {from: dateFrom(from[1], from[2], from[3]), to: null};
  if (!/^Reservar \d/.test(p.status)) return null;
  const sm = [...p.status.matchAll(/(\d{1,2})\/(\d{2})/g)];
  return {from: dateFrom(sm[0][1], sm[0][2]), to: sm[1] ? dateFrom(sm[1][1], sm[1][2]) : null};
}
const visitsOf = id => DAYS.flatMap(d => { const e = d.events.find(x => x.id === id); return e ? [{day: d, e}] : []; });
function buildReservations() {
  const groups = {prazo: [], mesa: [], hotel: [], outros: [], livre: []};
  for (const [id, p] of Object.entries(ITEMS)) {
    const visits = visitsOf(id);
    if (!visits.length) continue;
    const book = p.book || '', st = p.status || '';
    let g = null;
    const win = bookingWindow({...p, alerts: p.alerts});
    if (p.kind === 'Hotel') g = 'hotel';
    else if (win) g = 'prazo';
    else if (/Mesa não reservada/.test(st)) g = 'mesa';
    else if (/pendente|Condicional|reservar/i.test(st) || /Obrigatório pré-agendar/.test(book)) g = 'outros';
    else if (/^(Não precisa reservar|Sem reserva|Nenhuma reserva|Não requer)/.test(book)) g = 'livre';
    if (!g || (p.kind === 'Voo')) continue;
    groups[g].push({id, p, visits, win});
  }
  groups.prazo.sort((a, b) => a.win.from - b.win.from);
  return groups;
}
const RES = buildReservations();
const fmtDM = d => d.toLocaleDateString('pt-BR', {day: '2-digit', month: '2-digit', timeZone: 'UTC'});
function resUrgency(r) {
  if (!r.win || resState[r.id]?.s) return null;
  const today = nowDate(); const t = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate());
  if (r.win.to && t > r.win.to.getTime()) return 'late';
  if (t >= r.win.from.getTime()) return 'open';
  if (r.win.from.getTime() - t <= 7 * 864e5) return 'soon';
  return null;
}
const pendingUrgent = () => RES.prazo.filter(r => ['late', 'open', 'soon'].includes(resUrgency(r)));

/* Níveis de atenção: vermelho (agir agora), âmbar (confirmar antes), cinza (informativo). */
function levelOf(id) {
  const p = ITEMS[id];
  if (p.kind === 'Voo') return 'red';
  const r = RES.prazo.find(x => x.id === id);
  if (r && ['late', 'open'].includes(resUrgency(r))) return 'red';
  if (p.alerts?.length) return 'amber';
  return 'grey';
}
function chipFor(id) {
  const p = ITEMS[id], lvl = levelOf(id), st = resState[id]?.s;
  if (st === 'done') return '<span class="chip done">✓ Reservado</span>';
  if (lvl === 'red') return `<span class="chip red">⚠ ${esc(p.alerts?.[0]?.title || p.status)}</span>`;
  if (lvl === 'amber') return `<span class="chip amber">${esc(p.alerts[0].title)}</span>`;
  return p.status ? `<span class="chip grey">${esc(p.status)}</span>` : '';
}

/* ---------- Imagens ---------- */
const thumb = id => PHOTOS[id]?.thumb || '';
const imgTag = (id, cls = '', alt) => PHOTOS[id] ? `<img class="${cls}" loading="lazy" decoding="async" src="${esc(thumb(id))}" alt="${esc(alt ?? PHOTOS[id].caption)}">` : '';
function openPhoto(id, media) {
  const ph = media ? MEDIA[id] : PHOTOS[id]; if (!ph) return;
  $('#photo-img').src = ph.full; $('#photo-img').alt = ph.caption || ph.title || '';
  $('#photo-cap').innerHTML = `${esc(ph.caption || ph.title || '')}<br>${esc(ph.credit)} · ${esc(ph.license)} · ${ext(ph.source || ph.url, 'Fonte')}`;
  $('#photo').showModal();
}

/* ---------- Navegação ---------- */
let tab = 'hoje', selected = null, morePage = null;
function setTab(t, opts = {}) {
  tab = t;
  $$('.view').forEach(v => v.hidden = v.id !== 'v-' + t);
  $$('.tabbar button').forEach(b => { if (b.dataset.tab === t) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
  if (t === 'hoje') renderHoje();
  if (t === 'roteiro') renderRoteiro();
  if (t === 'mapa') renderMapa();
  if (t === 'reservas') renderReservas();
  if (t === 'mais') renderMais(opts.page ?? null);
  if (t !== 'mapa') disposeMap();
  const hash = t === 'roteiro' || t === 'mapa' ? `#${t}/${selected}` : t === 'mais' && morePage ? `#mais/${morePage}` : '#' + t;
  if (location.hash !== hash && !/importar=/.test(location.hash)) history.replaceState(null, '', hash);
  if (!opts.keepScroll) window.scrollTo(0, 0);
}
$$('.tabbar button').forEach(b => b.addEventListener('click', () => setTab(b.dataset.tab)));
function defaultDay() { const n = tripNow(); return n.phase === 'during' ? n.day.n : n.phase === 'after' ? 25 : 12; }
const dayByN = n => DAYS.find(d => d.n === +n);

/* ---------- Hoje ---------- */
function flightRow(f) {
  const past = Date.parse(f[5]) < nowDate().getTime() - 6 * 3600e3;
  return `<div class="flight-row tnum" ${past ? 'style="opacity:.5"' : ''}><div><span class="when">${f[0]}</span><strong>${f[1]}</strong></div><div class="mid">${f[4]}<br>→</div><div class="r"><span class="when">${f[2]}</span><strong>${f[3]}</strong></div></div>`;
}
const flightsHTML = () => FLIGHTS.map(flightRow).join('');
function nextFlight() { const now = nowDate().getTime(); return FLIGHTS.find(f => Date.parse(f[5]) > now); }
function urgentListHTML(max = 3) {
  const list = RES.prazo.filter(r => !resState[r.id]?.s).slice(0, max);
  if (!list.length) return '<p class="small">Nenhuma reserva com prazo pendente. ✓</p>';
  return list.map(r => resRowCompact(r)).join('');
}
function resRowCompact(r) {
  const u = resUrgency(r);
  const label = r.win.to ? `${fmtDM(r.win.from)} a ${fmtDM(r.win.to)}` : `a partir de ${fmtDM(r.win.from)}`;
  const chip = u === 'late' ? '<span class="chip red">prazo passou</span>' : u === 'open' ? '<span class="chip red">reservar já</span>' : u === 'soon' ? '<span class="chip amber">abre em breve</span>' : '';
  return `<button class="stop-card" data-open="${r.id}" data-day="${r.visits[0].day.n}">${imgTag(r.id)}<span class="txt"><strong>${esc(cleanName(r.p.name))}</strong><span class="meta">Reservar ${label} · visita ${r.visits.map(v => v.day.n + '/02').join(', ')}</span><span class="chips">${chip}</span></span></button>`;
}
function renderHoje() {
  const n = tripNow(), box = $('#hoje-box');
  if (n.phase === 'during') return renderHojeDuring(n, box);
  const heroSrc = MEDIA.dubai.full;
  const days = Math.ceil((TRIP_START - nowDate().getTime()) / 864e5);
  const urgent = pendingUrgent().length;
  if (n.phase === 'after') {
    box.innerHTML = `<div class="hero" style="background-image:url('${esc(MEDIA.hanoi.full)}')"><div class="hero-in"><h2>Bem-vindos de volta</h2><p>O roteiro completo continua aqui para relembrar.</p></div></div><div class="actions"><button class="btn primary" data-go="roteiro">Ver o roteiro</button><button class="btn" data-go="mais">Fotos e créditos</button></div>`;
    return;
  }
  box.innerHTML = `
  <div class="hero" style="background-image:url('${esc(heroSrc)}')"><div class="hero-in"><div class="eyebrow" style="color:#fff">11 — 25 fevereiro · dois viajantes</div><h2>Duas culturas. Uma viagem para lembrar.</h2><p>Dubai em dois momentos; Hanói como base para história, cafés e bons jantares.</p></div></div>
  <div class="count tnum"><div><b>${days}</b><span>dias para embarcar</span></div><div><b>15</b><span>dias de viagem</span></div><div><b>${RES.prazo.filter(r => !resState[r.id]?.s).length}</b><span>reservas com prazo</span></div></div>
  <div class="section-title"><h3>Próximos prazos de reserva</h3><button data-go="reservas">Ver todas</button></div>
  <div class="stack">${urgentListHTML(3)}</div>
  ${urgent ? `<div class="box red"><b>${urgent} reserva(s) com prazo aberto ou perto de abrir.</b>Abra a aba Reservas para ver o que comprar agora.</div>` : ''}
  <div class="section-title"><h3>Os voos que guiam tudo</h3><button data-go="mais/voos">Detalhes</button></div>
  <div class="card">${flightsHTML()}</div>
  <div class="section-title"><h3>A viagem em três partes</h3></div>
  <div class="stack">${phaseCards()}</div>
  <p class="small mt">Programação proposta; hotéis, mesas e ingressos não estão reservados até que vocês marquem em Reservas. Roteiro atualizado em ${esc(fmtUpdated())}.</p>`;
}
function fmtUpdated() { const u = DATA.updatedAt || ''; const m = u.match(/(\d{4})-(\d{2})-(\d{2})/); return m ? `${m[3]}/${m[2]}/${m[1]}` : u; }
function phaseCards() {
  const parts = [['Dubai', 12, 14], ['Hanói', 15, 20], ['Dubai', 21, 24]];
  return parts.map(([city, a, b]) => {
    const d = dayByN(a);
    return `<button class="stop-card ${cityClass(city)}" data-go="roteiro/${a}" style="border-left:5px solid var(--city)"><span class="txt"><span class="meta" style="color:var(--city);font-weight:700;text-transform:uppercase;letter-spacing:.08em">${a} — ${b} fev · ${city}</span><strong>${DAYS.filter(x => x.n >= a && x.n <= b).map(x => esc(x.title)).join(' · ')}</strong></span></button>`;
  }).join('');
}
function currentIndex(day, min) {
  let cur = -1;
  day.events.forEach((e, i) => { const s = startMin(e.time); if (s !== null && s <= min) cur = i; });
  return cur;
}
function renderHojeDuring(n, box) {
  const d = n.day, cur = currentIndex(d, n.min), next = d.events[cur + 1];
  const c = cityClass(d.city);
  const ev = d.events[cur];
  const flight = nextFlight();
  const legTo = idx => { const l = legsBetween(d, idx); return l ? `${l.profile === 'foot' ? '🚶' : l.profile === 'train' ? '🚆' : '🚕'} ${fmtMin(l.duration)} ${MODE[l.profile] || ''}` : ''; };
  const redToday = [...new Set(d.events.map(e => e.id))].filter(id => levelOf(id) === 'red');
  box.innerHTML = `<div class="${c}">
  <div class="eyebrow" style="color:var(--city)">${esc(d.weekday)} · ${d.n} de fevereiro · ${esc(d.city)}</div>
  <h2 style="margin:4px 0 2px">${esc(d.title)}</h2>
  <p class="small">Agora: ${n.hm} (${TZ_LABEL[d.city]})</p>
  ${ev ? `<div class="section-title"><h3>Agora</h3></div>
  <article class="card now">${PHOTOS[ev.id] ? `<img src="${esc(thumb(ev.id))}" alt="">` : ''}<div class="in"><div class="label">${esc(shortTime(ev.time))} · ${esc(ev.duration)}</div><h3>${esc(cleanName(ITEMS[ev.id].name))}</h3>${ev.note ? `<p class="small">${esc(ev.note)}</p>` : ''}
  <div class="actions"><a class="btn primary" href="${esc(mapsDir(ITEMS[ev.id]))}" target="_blank" rel="noopener">Como chegar</a><button class="btn" data-show="${ev.id}">Mostrar endereço</button></div><button class="btn sm" data-open="${ev.id}" data-ev="${cur}" data-day="${d.n}">Detalhes</button></div></article>`
  : `<div class="card mt"><p>O dia começa às <b>${esc(shortTime(d.events[0]?.time || ''))}</b>.</p></div>`}
  ${next ? `<div class="section-title"><h3>Próximo</h3></div><button class="card next" style="width:100%;text-align:left" data-open="${next.id}" data-ev="${cur + 1}" data-day="${d.n}">${imgTag(next.id)}<span><b class="tnum">${esc(shortTime(next.time))}</b> · ${esc(cleanName(ITEMS[next.id].name))}<span class="go">${legTo(cur + 1)}</span></span></button>` : ''}
  ${d.warning || redToday.length ? `<div class="section-title"><h3>Atenção hoje</h3></div>${d.warning ? `<div class="box amber">${esc(d.warning)}</div>` : ''}${redToday.slice(0, 2).map(id => `<div class="box red"><b>${esc(cleanName(ITEMS[id].name))}</b>${esc(ITEMS[id].alerts?.[0]?.text || ITEMS[id].status)}</div>`).join('')}` : ''}
  ${flight ? `<div class="section-title"><h3>Próximo voo</h3></div><div class="card">${flightRow(flight)}</div>` : ''}
  <div class="section-title"><h3>O dia todo</h3><button data-go="roteiro/${d.n}">Abrir roteiro</button></div>
  <ul class="mini-day tnum">${d.events.map((e, i) => `<li class="${i < cur ? 'past' : i === cur ? 'cur' : ''}"><time>${esc((e.time.match(/\d{1,2}:\d{2}/) || [''])[0])}</time><span>${esc(cleanName(ITEMS[e.id].name))}</span></li>`).join('')}</ul>
  </div>`;
}

/* ---------- Roteiro ---------- */
function legsBetween(day, idx) {
  /* Trecho que chega ao evento idx, seguindo a ordem da rota do dia. */
  const legs = LEGS[String(day.n)] || [];
  if (idx <= 0) return null;
  let p = 0;
  if (day.route[0]?.id !== day.events[0].id) { const j0 = legs.findIndex(l => l.b === day.events[0].id); if (j0 >= 0) p = j0 + 1; }
  for (let i = 1; i <= idx; i++) {
    const target = day.events[i].id;
    if (day.events[i - 1].id === target) { if (i === idx) return null; continue; }
    let j = p; while (j < legs.length && legs[j].b !== target) j++;
    if (j >= legs.length) { if (i === idx) return null; continue; }
    if (i === idx) {
      const seg = legs.slice(p, j + 1);
      return seg.length === 1 ? seg[0] : {...seg.at(-1), a: seg[0].a, duration: seg.reduce((s, l) => s + l.duration, 0), distance: seg.reduce((s, l) => s + l.distance, 0), profile: seg.at(-1).profile};
    }
    p = j + 1;
  }
  return null;
}
function renderDays() {
  const today = tripNow();
  $('#days').innerHTML = DAYS.map(d => `<button role="tab" class="${cityClass(d.city)} ${today.phase === 'during' && today.day.n === d.n ? 'today' : ''}" data-day="${d.n}" aria-selected="${d.n === selected}" aria-label="${d.weekday} ${d.n} de fevereiro, ${d.city}: ${esc(d.title)}"><span>${d.weekday}</span><b>${d.n}</b><span>${d.city === 'Em trânsito' ? 'voo' : d.city}</span></button>`).join('');
  const cur = $('#days [aria-selected=true]');
  if (cur && cur.scrollIntoView) try { cur.scrollIntoView({block: 'nearest', inline: 'center'}); } catch {}
}
$('#days').addEventListener('click', e => { const b = e.target.closest('[data-day]'); if (!b) return; selected = +b.dataset.day; renderRoteiro(); history.replaceState(null, '', '#roteiro/' + selected); });
function stopHTML(d, e, i, cur) {
  const p = ITEMS[e.id], slim = p.kind === 'Hotel' && i > 0 && i < d.events.length - 1 || (p.kind === 'Hotel' && d.events.length > 2 && i === d.events.length - 1);
  const lvl = levelOf(e.id);
  const leg = legsBetween(d, i);
  const legHTML = leg ? `<li class="leg ${leg.profile}"><a href="${esc(legUrl(leg))}" target="_blank" rel="noopener"><span class="mode"></span><b>${fmtMin(leg.duration)}</b> ${MODE[leg.profile] || ''}${leg.ferries ? ' + travessia' : ''} · ${fmtKm(leg.distance)} <span aria-hidden="true">↗</span></a></li>` : '';
  if (slim) return legHTML + `<li class="stop slim ${i === cur ? 'now-stop' : ''}"><span class="dot" aria-hidden="true">${KIND_ICON.Hotel}</span><button class="stop-card" data-open="${e.id}" data-ev="${i}" data-day="${d.n}"><span class="txt"><span class="t tnum">${esc(shortTime(e.time))}</span><strong>${esc(cleanName(p.name))} · ${esc(e.duration)}</strong>${e.note ? `<span class="note">${esc(e.note)}</span>` : ''}</span></button></li>`;
  return legHTML + `<li class="stop ${lvl} ${i === cur ? 'now-stop' : ''}"><span class="dot" aria-hidden="true">${KIND_ICON[p.kind] || '•'}</span><div class="t tnum">${esc(e.time)}</div><button class="stop-card" data-open="${e.id}" data-ev="${i}" data-day="${d.n}">${imgTag(e.id)}<span class="txt"><strong>${esc(cleanName(p.name))}</strong><span class="meta">${esc(p.kind)} · ${esc(e.duration)}</span>${e.note ? `<span class="note">${esc(e.note)}</span>` : ''}<span class="chips">${chipFor(e.id)}</span></span></button></li>`;
}
function renderRoteiro() {
  if (!selected) selected = defaultDay();
  renderDays();
  const d = dayByN(selected), legs = LEGS[String(d.n)] || [];
  const now = tripNow(), cur = now.phase === 'during' && now.day.n === d.n ? currentIndex(d, now.min) : -1;
  const km = legs.reduce((s, l) => s + l.distance, 0);
  const attention = [...new Set(d.events.map(e => e.id))].filter(id => levelOf(id) !== 'grey').length;
  const stops = new Set(d.events.filter(e => ITEMS[e.id].kind !== 'Hotel').map(e => e.id)).size;
  $('#day').className = 'day ' + cityClass(d.city);
  $('#day').innerHTML = `<div class="day-head"><div class="eyebrow">${esc(d.weekday)} · ${d.n} de fevereiro de 2027 · ${esc(d.city)}</div><h2>${esc(d.title)}</h2><p>${esc(d.intro)}</p>
    <div class="day-sum">${stops ? `<span class="chip grey">${stops} paradas</span>` : ''}${km ? `<span class="chip grey">${fmtKm(km)} de trajetos</span>` : ''}${attention ? `<span class="chip amber">${attention} a confirmar</span>` : ''}</div></div>
    ${d.warning ? `<div class="box amber">${esc(d.warning)}</div>` : ''}
    ${legs.length ? `<div class="day-tools"><button class="btn sm" data-go="mapa/${d.n}">⌖ Ver no mapa</button></div>` : ''}
    ${d.events.length ? `<ol class="timeline">${d.events.map((e, i) => stopHTML(d, e, i, cur)).join('')}</ol>` : `<div class="card empty"><h3>✈ Dia de voo</h3><p>EK248 · GIG 03h45 → DXB 00h35 do dia seguinte. A programação terrestre começa em 12/02.</p></div>`}
    ${d.tips?.length ? `<details class="tips" open><summary>Para o dia funcionar bem</summary><ul>${d.tips.map(t => '<li>' + esc(t) + '</li>').join('')}</ul></details>` : ''}
    <div class="day-tools mt"><button class="btn" data-step="-1" ${d.n === DAYS[0].n ? 'disabled' : ''}>‹ Dia anterior</button><button class="btn" data-step="1" ${d.n === DAYS.at(-1).n ? 'disabled' : ''}>Próximo dia ›</button></div>`;
}
function stepDay(v) { const i = DAYS.findIndex(d => d.n === selected); const n = DAYS[Math.max(0, Math.min(DAYS.length - 1, i + v))].n; if (n === selected) return; selected = n; if (tab === 'mapa') { renderMapa(); history.replaceState(null, '', '#mapa/' + n); } else { renderRoteiro(); history.replaceState(null, '', '#roteiro/' + n); window.scrollTo(0, 0); } }
/* Deslizar para trocar de dia no roteiro */
(() => { let x0 = null, y0 = 0; const el = $('#day');
  el.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, {passive: true});
  el.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null; if (Math.abs(dx) > 70 && Math.abs(dx) > 2 * Math.abs(dy)) stepDay(dx < 0 ? 1 : -1); }, {passive: true});
})();

/* ---------- Folha de detalhe ---------- */
function openSheet(id, dayN, evIdx) {
  const p = ITEMS[id]; if (!p) return;
  const d = dayN ? dayByN(dayN) : null, e = d && evIdx != null ? d.events[evIdx] : null;
  const visits = visitsOf(id);
  const hours = /Reconfirmar/i.test(p.hours) ? p.hours : p.hours + ' Reconfirmar para fevereiro de 2027.';
  $('#sheet-body').innerHTML = `${PHOTOS[id] ? `<div class="sheet-photo"><img src="${esc(PHOTOS[id].full)}" alt="${esc(PHOTOS[id].caption)}"><button data-photo="${id}">Ampliar · créditos</button></div>` : ''}
  <div class="sheet-in"><span class="chip grey">${KIND_ICON[p.kind] || ''} ${esc(p.kind)}</span><h2 id="sheet-title">${esc(cleanName(p.name))}</h2>
  <p class="when tnum">${e ? `${esc(d.weekday)} ${d.n}/02 · ${esc(e.time)} · ${esc(e.duration)}` : visits.map(v => `${v.day.n}/02 ${esc(shortTime(v.e.time))}`).join(' · ')}</p>
  ${e?.note ? `<p class="small" style="margin-top:6px">${esc(e.note)}</p>` : ''}
  <div class="actions"><a class="btn primary" href="${esc(mapsDir(p))}" target="_blank" rel="noopener">Como chegar</a><a class="btn" href="${esc(p.source)}" target="_blank" rel="noopener">${/Restaurante|Café/.test(p.kind) ? 'Site / mesa' : p.kind === 'Hotel' ? 'Hotel' : 'Site / ingressos'} ↗</a><button class="btn" data-show="${id}">Mostrar endereço</button><a class="btn" href="${esc(mapsSearch(p))}" target="_blank" rel="noopener">Google Maps ↗</a></div>
  ${(p.alerts || []).map(a => `<div class="box ${levelOf(id) === 'red' ? 'red' : 'amber'}"><b>⚠ ${esc(a.title)}</b>${esc(a.text)}</div>`).join('')}
  <dl class="facts"><dt>Por que ir</dt><dd>${esc(p.why)}</dd><dt>Funcionamento</dt><dd>${esc(hours)}</dd><dt>Valores de referência</dt><dd>${esc(p.price)}</dd><dt>Reserva / antecedência</dt><dd>${esc(p.book)}</dd><dt>Dica prática</dt><dd>${esc(p.tip)}</dd></dl>
  <details class="more"><summary>Saiba mais e fontes</summary>${p.geoNote ? `<p class="small">Ponto no mapa: ${esc(p.geoNote)}</p>` : ''}<p class="small">Status: ${esc(p.status)}${p.checked ? ` · conferido em ${esc(p.checked)}` : ''}</p><div class="links">${ext(p.source, 'Fonte / reservas')}${p.extraSource ? ext(p.extraSource, 'Conferência adicional') : ''}${p.geo ? ext(p.geo, 'Ponto no OpenStreetMap') : ''}</div></details></div>`;
  const dlg = $('#sheet'); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0;
}
function openShow(id) {
  const p = ITEMS[id];
  $('#show-body').innerHTML = `<div class="show-in"><p class="small">Mostre esta tela ao motorista</p><div class="big">${esc(cleanName(p.name))}</div><div class="addr">${esc(p.query)}</div><a class="btn primary" href="${esc(mapsDir(p))}" target="_blank" rel="noopener">Abrir rota no Google Maps</a></div>`;
  $('#show').showModal();
}
$('#sheet-close').onclick = () => $('#sheet').close();
$('#show-close').onclick = () => $('#show').close();
$('#photo-close').onclick = () => $('#photo').close();
['sheet', 'show', 'photo'].forEach(id => $('#' + id).addEventListener('click', e => { if (e.target.id === id) e.target.close(); }));

/* Cliques delegados */
document.addEventListener('click', e => {
  const t = e.target.closest('[data-open],[data-show],[data-photo],[data-go],[data-step],[data-media]');
  if (!t) return;
  if (t.dataset.open) { e.preventDefault(); openSheet(t.dataset.open, t.dataset.day, t.dataset.ev != null ? +t.dataset.ev : null); }
  else if (t.dataset.show) openShow(t.dataset.show);
  else if (t.dataset.photo) openPhoto(t.dataset.photo);
  else if (t.dataset.media) openPhoto(t.dataset.media, true);
  else if (t.dataset.step) stepDay(+t.dataset.step);
  else if (t.dataset.go) { const [v, arg] = t.dataset.go.split('/'); if (['roteiro', 'mapa'].includes(v) && arg) selected = +arg; if ($('#sheet').open) $('#sheet').close(); setTab(v, {page: v === 'mais' ? (arg || null) : undefined}); }
});

/* ---------- Mapa ---------- */
let liveMap = null, mapToken = 0, legIndex = 0, fullRoutes = null, mapsGeo = null, mapTimer = null;
function loadScript(src) { return new Promise((ok, fail) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = fail; document.head.appendChild(s); }); }
function loadCss(href) { if ($(`link[href="${href}"]`)) return; const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = href; document.head.appendChild(l); }
async function getRoutes() { if (!fullRoutes) fullRoutes = await fetch(TRIP.assets.routes).then(r => r.json()); return fullRoutes; }
function disposeMap() { mapToken++; clearTimeout(mapTimer); if (liveMap) { liveMap.remove(); liveMap = null; } }
function renderMapa() {
  if (!selected) selected = defaultDay();
  disposeMap(); legIndex = 0;
  const d = dayByN(selected), legs = LEGS[String(d.n)] || [];
  $('#map-day').innerHTML = `${esc(d.weekday)} ${d.n} fev · ${esc(d.city)}<span>${esc(d.title)}</span>`;
  $('#map-prev').disabled = d.n === DAYS[0].n; $('#map-next').disabled = d.n === DAYS.at(-1).n;
  $('#legs').innerHTML = legs.map((l, i) => `<button class="${l.profile}" data-leg="${i}" aria-pressed="${i === 0}"><b>${i + 1}. ${esc(cleanName(ITEMS[l.a].name))} → ${esc(cleanName(ITEMS[l.b].name))}</b><span>${l.ferries ? 'a pé + travessia' : MODE[l.profile] || ''} · ${fmtMin(l.duration)} · ${fmtKm(l.distance)}</span></button>`).join('');
  if (!legs.length) { $('#map').innerHTML = '<div class="empty"><h3>✈ Hoje o trajeto é aéreo</h3><p>Sem percurso terrestre programado.</p></div>'; $('#map-status').textContent = ''; return; }
  $('#map').innerHTML = ''; $('#map-status').textContent = 'Carregando mapa…';
  drawMap();
}
$('#map-prev').onclick = () => stepDay(-1); $('#map-next').onclick = () => stepDay(1);
$('#legs').addEventListener('click', e => { const b = e.target.closest('[data-leg]'); if (!b) return; if (+b.dataset.leg === legIndex) { window.open(legUrl((LEGS[String(selected)])[legIndex]), '_blank', 'noopener'); return; } legIndex = +b.dataset.leg; highlightLeg(); });
function highlightLeg() {
  $$('#legs button').forEach((b, i) => b.setAttribute('aria-pressed', i === legIndex));
  const b = $(`#legs [data-leg="${legIndex}"]`); if (b?.scrollIntoView) try { b.scrollIntoView({block: 'nearest', inline: 'start', behavior: 'smooth'}); } catch {}
  $('#map-status').innerHTML = `Trecho ${legIndex + 1} selecionado · toque de novo para navegar no Google Maps. ${ext(legUrl(LEGS[String(selected)][legIndex]), 'Navegar')}`;
  if (liveMap?.getSource('trip-route')) { liveMap.getSource('trip-route').setData(featureCollection()); fitLeg(); }
  else drawFallback();
}
let curLegs = [];
function featureCollection() { return {type: 'FeatureCollection', features: curLegs.map((l, i) => ({type: 'Feature', properties: {profile: l.profile, active: i === legIndex ? 1 : 0}, geometry: {type: 'LineString', coordinates: l.coordinates}}))}; }
function fitLeg(all) {
  const coords = all ? curLegs.flatMap(l => l.coordinates) : curLegs[legIndex]?.coordinates; if (!coords?.length || !liveMap) return;
  const b = new maplibregl.LngLatBounds(coords[0], coords[0]); coords.forEach(c => b.extend(c));
  liveMap.fitBounds(b, {padding: 50, maxZoom: 16, duration: 300});
}
function points(d) { return d.route.map((r, i) => ({...ITEMS[r.id], ...r, n: i + 1, xy: i === 0 ? curLegs[0]?.coordinates[0] : curLegs[i - 1]?.coordinates.at(-1)})); }
async function drawMap() {
  const token = ++mapToken, d = dayByN(selected);
  try { const all = await getRoutes(); if (token !== mapToken) return; curLegs = all[String(d.n)] || []; }
  catch { $('#map-status').innerHTML = 'Sem internet e trajetos ainda não salvos no aparelho. Use os trechos abaixo para abrir o Google Maps.'; return; }
  if (!navigator.onLine) return drawFallback();
  try {
    if (typeof maplibregl === 'undefined') { loadCss(TRIP.assets.maplibreCss); await loadScript(TRIP.assets.maplibre); }
    if (token !== mapToken) return;
    const map = liveMap = new maplibregl.Map({container: $('#map'), style: 'https://tiles.openfreemap.org/styles/liberty', center: curLegs[0].coordinates[0], zoom: 12, attributionControl: {compact: true}, cooperativeGestures: false});
    map.addControl(new maplibregl.NavigationControl({showCompass: false}), 'top-right');
    map.addControl(new maplibregl.GeolocateControl({positionOptions: {enableHighAccuracy: true}, trackUserLocation: true}), 'top-right');
    map.addControl(new maplibregl.ScaleControl({unit: 'metric'}), 'bottom-left');
    map.on('load', () => {
      if (token !== mapToken) return; clearTimeout(mapTimer);
      map.addSource('trip-route', {type: 'geojson', data: featureCollection()});
      map.addLayer({id: 'route-outline', type: 'line', source: 'trip-route', paint: {'line-color': '#ffffff', 'line-width': 8, 'line-opacity': .9}});
      map.addLayer({id: 'route-lines', type: 'line', source: 'trip-route', layout: {'line-join': 'round', 'line-cap': 'round'}, paint: {'line-color': ['match', ['get', 'profile'], 'foot', '#187657', 'train', '#7a4fa0', '#2169a8'], 'line-width': ['case', ['==', ['get', 'active'], 1], 7, 4], 'line-opacity': ['case', ['==', ['get', 'active'], 1], 1, .55]}});
      const seen = new Set(), pts = points(d);
      pts.forEach(p => {
        if (!p.xy) return; const key = p.id + '|' + p.xy.map(v => v.toFixed(4)).join(','); if (seen.has(key)) return; seen.add(key);
        const nums = pts.filter(q => q.id === p.id).map(q => q.n).join('/');
        const el = document.createElement('button'); el.type = 'button'; el.className = 'map-pin' + (levelOf(p.id) === 'red' ? ' red' : ''); el.textContent = nums; el.setAttribute('aria-label', nums + ' · ' + p.name);
        const pop = new maplibregl.Popup({offset: 20}).setHTML(`<b>${esc(cleanName(p.name))}</b><br><a href="#" data-open="${p.id}">Detalhes</a> · ${ext(mapsDir(p), 'Como chegar')}`);
        new maplibregl.Marker({element: el}).setLngLat(p.xy).setPopup(pop).addTo(map);
      });
      fitLeg(true);
      $('#map-status').textContent = `${curLegs.length} trechos · ${fmtKm(curLegs.reduce((s, l) => s + l.distance, 0))} no dia · toque num trecho para destacar`;
    });
    map.on('error', () => { if (token === mapToken) $('#map-status').textContent = 'Parte do mapa não carregou. Os trechos abaixo abrem o Google Maps.'; });
    mapTimer = setTimeout(() => { if (token === mapToken && !map.isStyleLoaded()) { map.remove(); liveMap = null; drawFallback(); } }, 15000);
  } catch { if (liveMap) { liveMap.remove(); liveMap = null; } drawFallback(); }
}
async function drawFallback() {
  const box = $('#map'); if (!box || !curLegs.length) return;
  const token = mapToken;
  try {
    if (typeof d3 === 'undefined') await loadScript(TRIP.assets.d3);
    if (!mapsGeo) mapsGeo = await fetch(TRIP.assets.maps).then(r => r.json());
  } catch { $('#map-status').textContent = 'Mapa indisponível sem internet. Os trechos abaixo abrem o Google Maps.'; return; }
  if (token !== mapToken) return;
  const w = box.clientWidth || 360, h = box.clientHeight || 360, d = dayByN(selected);
  const coords = curLegs.flatMap(l => l.coordinates);
  const proj = d3.geoMercator().fitExtent([[24, 24], [w - 24, h - 24]], {type: 'MultiPoint', coordinates: coords});
  const path = d3.geoPath(proj), region = d.city === 'Dubai' ? 'dubai' : 'hanoi';
  const feats = [...(mapsGeo[region]?.features || []), ...(d.n === 17 ? mapsGeo.ninhbinh?.features || [] : [])];
  let s = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Mapa simplificado com os trajetos do dia"><rect width="${w}" height="${h}" fill="var(--soft)"/><path d="${feats.map(f => path(f)).join('')}" fill="none" stroke="var(--line)" stroke-width="1"/>`;
  curLegs.forEach((l, i) => { s += `<path d="${path({type: 'LineString', coordinates: l.coordinates})}" fill="none" stroke="${l.profile === 'foot' ? 'var(--foot)' : l.profile === 'train' ? 'var(--train)' : 'var(--car)'}" stroke-width="${i === legIndex ? 6 : 3}" stroke-opacity="${i === legIndex ? 1 : .55}" stroke-linecap="round"/>`; });
  points(d).forEach(p => { if (!p.xy) return; const [x, y] = proj(p.xy); s += `<circle cx="${x}" cy="${y}" r="13" fill="var(--card)" stroke="var(--green)" stroke-width="2"/><text x="${x}" y="${y + 4}" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">${p.n}</text>`; });
  box.innerHTML = s + '</svg>';
  $('#map-status').textContent = 'Mapa simplificado (sem internet ou mapa online indisponível). Os trechos abaixo abrem o Google Maps.';
}
window.addEventListener('resize', () => liveMap?.resize());

/* ---------- Reservas ---------- */
function saveRes() { store.set(RES_KEY, resState); updateBadge(); }
const STATES = [['', 'A fazer'], ['done', '✓ Reservado'], ['skip', 'Não vamos']];
function resRow(r, withState = true) {
  const st = resState[r.id]?.s || '', u = resUrgency(r);
  const when = r.win ? (r.win.to ? `Reservar entre ${fmtDM(r.win.from)} e ${fmtDM(r.win.to)}` : `Reservar a partir de ${fmtDM(r.win.from)}`) : esc(r.p.status);
  const chip = st ? '' : u === 'late' ? '<span class="chip red">prazo passou</span>' : u === 'open' ? '<span class="chip red">reservar já</span>' : u === 'soon' ? '<span class="chip amber">abre em até 7 dias</span>' : '';
  return `<div class="res ${st ? 'is-' + st : ''}" data-res="${r.id}"><div class="txt"><strong>${esc(cleanName(r.p.name))}</strong><div class="when tnum">${when} · visita ${r.visits.map(v => v.day.n + '/02 ' + esc(shortTime(v.e.time))).join(', ')}</div><div class="row">${chip}${ext(r.p.source, /Restaurante|Café/.test(r.p.kind) ? 'Reservar mesa' : 'Site oficial')}<a href="#" data-open="${r.id}">Detalhes</a></div>${st === 'done' ? `<input type="text" inputmode="text" autocomplete="off" placeholder="Nº da reserva (fica só neste celular)" value="${esc(resState[r.id]?.code || '')}" data-code="${r.id}" aria-label="Número da reserva de ${esc(r.p.name)}">` : ''}</div>${withState ? `<button class="state ${st}" data-state="${r.id}" aria-label="Status de ${esc(r.p.name)}: ${STATES.find(x => x[0] === st)[1]}. Toque para mudar">${STATES.find(x => x[0] === st)[1]}</button>` : ''}</div>`;
}
function renderReservas() {
  const g = RES, done = Object.values(resState).filter(v => v.s === 'done').length;
  const imp = importPending();
  $('#res-box').innerHTML = `${imp ? `<div class="box amber import"><b>Importar marcações recebidas?</b>${imp.n} itens vindos de um link compartilhado. Isso substitui as marcações deste celular (os números de reserva ficam).<div class="actions"><button class="btn primary" id="imp-yes">Importar</button><button class="btn" id="imp-no">Ignorar</button></div></div>` : ''}
  <h2>Reservas</h2><p class="small res-intro">Toque no status para marcar <b>A fazer → Reservado → Não vamos</b>. ${done} marcado(s) como reservado. Os prazos são recomendações para garantir bons horários, não exigências oficiais; conferir disponibilidade e cancelamento antes de comprar.</p>
  <section class="res-group"><h3>Ingressos com prazo <span class="small">${g.prazo.length}</span></h3>${g.prazo.map(r => resRow(r)).join('')}</section>
  <section class="res-group"><h3>Outros pendentes <span class="small">${g.outros.length}</span></h3>${g.outros.map(r => resRow(r)).join('')}</section>
  <section class="res-group"><h3>Mesas de restaurante <span class="small">${g.mesa.length}</span></h3>${g.mesa.map(r => resRow(r)).join('')}</section>
  <section class="res-group"><h3>Hotéis <span class="small">${g.hotel.length}</span></h3>${g.hotel.map(r => resRow(r)).join('')}</section>
  <section class="res-group"><h3>Grátis ou sem reserva <span class="small">${g.livre.length}</span></h3><p class="small" style="margin-bottom:8px">Não precisa comprar nada antes.</p>${g.livre.map(r => resRow(r, false)).join('')}</section>
  <div class="card share-box"><h3>Compartilhar com quem viaja junto</h3><p class="small" style="margin-top:6px">Gera um link com as marcações (sem os números de reserva). Quem abrir o link pode importá-las.</p><div class="actions"><button class="btn primary" id="share-res">Compartilhar marcações</button><button class="btn" data-go="mais/decisoes">Lista de decisões</button></div></div>`;
  $('#imp-yes')?.addEventListener('click', () => applyImport(true));
  $('#imp-no')?.addEventListener('click', () => applyImport(false));
  $('#share-res').onclick = shareRes;
}
$('#res-box').addEventListener('click', e => {
  const b = e.target.closest('[data-state]'); if (!b) return;
  const id = b.dataset.state, cur = resState[id]?.s || '', next = STATES[(STATES.findIndex(x => x[0] === cur) + 1) % STATES.length][0];
  resState[id] = {...(resState[id] || {}), s: next}; if (!next) delete resState[id].s; if (!Object.keys(resState[id]).length) delete resState[id];
  saveRes(); const y = window.scrollY; renderReservas(); window.scrollTo(0, y);
});
$('#res-box').addEventListener('change', e => { const i = e.target.closest('[data-code]'); if (!i) return; resState[i.dataset.code] = {...(resState[i.dataset.code] || {}), code: i.value.trim()}; saveRes(); });
const b64 = s => btoa(unescape(encodeURIComponent(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64 = s => decodeURIComponent(escape(atob(s.replace(/-/g, '+').replace(/_/g, '/'))));
function shareRes() {
  const payload = {r: Object.fromEntries(Object.entries(resState).filter(([, v]) => v.s).map(([k, v]) => [k, v.s])), c: store.get('trip2027checks-v2', {})};
  const url = location.origin + location.pathname + '#reservas?importar=' + b64(JSON.stringify(payload));
  if (navigator.share) navigator.share({title: 'Reservas · Dubai & Hanói', text: 'Marcações das reservas da viagem', url}).catch(() => {});
  else if (navigator.clipboard) navigator.clipboard.writeText(url).then(() => toast('Link copiado. Envie para quem viaja junto.'), () => toast(url));
  else toast(url);
}
function importPending() {
  const m = location.hash.match(/importar=([\w-]+)/); if (!m) return null;
  try { const data = JSON.parse(unb64(m[1])); return {data, n: Object.keys(data.r || {}).length}; } catch { return null; }
}
function applyImport(ok) {
  const imp = importPending();
  if (ok && imp) {
    const next = {}; for (const [k, v] of Object.entries(resState)) if (v.code) next[k] = {code: v.code};
    for (const [k, s] of Object.entries(imp.data.r || {})) if (ITEMS[k]) next[k] = {...(next[k] || {}), s};
    resState = next; saveRes(); if (imp.data.c) store.set('trip2027checks-v2', imp.data.c);
    toast('Marcações importadas.');
  }
  history.replaceState(null, '', '#reservas'); renderReservas();
}
function updateBadge() { const n = pendingUrgent().length; $('#res-badge').hidden = !n; $('#res-badge').textContent = n; }

/* ---------- Mais ---------- */
const MORE = [
  ['voos', '✈', 'Voos', 'Horários, terminais e os três cuidados'],
  ['hoteis', '🏨', 'Hotéis & valores', 'Rove Downtown, Acoustic e referências de preço'],
  ['ramada', '🌙', 'Ramadã', 'O que muda em cada dia em Dubai'],
  ['decisoes', '🗂', 'Decisões & fontes', 'Lista do casal, alternativas e fontes'],
  ['resumo', '🧭', 'Resumo da viagem', 'As três partes e observações gerais'],
  ['creditos', '📷', 'Créditos', 'Fotos, mapas e licenças'],
  ['sobre', '⇩', 'Offline e atualização', 'Usar sem internet e instalar na tela inicial']
];
function renderMais(page) {
  morePage = page;
  $('#mais-menu').hidden = !!page; $('#mais-page').hidden = !page;
  if (!page) { $('#mais-menu').innerHTML = MORE.map(m => `<button data-go="mais/${m[0]}"><span aria-hidden="true">${m[1]}</span><span><b>${m[2]}</b><small>${m[3]}</small></span></button>`).join(''); return; }
  $$('#mais-page [data-page]').forEach(p => p.hidden = p.dataset.page !== page);
  if (page === 'sobre') renderSobre();
}
function fillStatic() {
  $$('.legacy h2 br').forEach(b => b.replaceWith(' '));
  $('#flights').innerHTML = `<div class="card">${flightsHTML()}</div>`;
  $('#notes').innerHTML = '<h3>Observações gerais</h3><ul>' + (DATA.notes || []).map(n => `<li>${esc(n)}</li>`).join('') + '</ul>';
  const tasks = TRIP.tasks; let checks = store.get('trip2027checks-v2', {});
  const todos = $('#todos');
  if (todos) {
    todos.innerHTML = tasks.map((t, i) => `<label><input type="checkbox" data-check="${i}" ${checks[i] ? 'checked' : ''}><span>${esc(t)}</span></label>`).join('');
    todos.addEventListener('change', e => { checks = store.get('trip2027checks-v2', {}); checks[e.target.dataset.check] = e.target.checked; store.set('trip2027checks-v2', checks); });
  }
  const src = $('#sources'); if (src) src.innerHTML = Object.values(ITEMS).map(p => `<p>${ext(p.source, p.name)}${p.geo ? ' · ' + ext(p.geo, 'Ponto de referência') : ''}${p.extraSource ? ' · ' + ext(p.extraSource, 'Conferência adicional') : ''}</p>`).join('') + `<p>${TRIP.sourcesNote}</p>`;
  const alt = $('[data-page=decisoes] .card>details');
  if (alt && PHOTOS.train) alt.insertAdjacentHTML('beforeend', `<p><button class="btn sm" data-open="train">Ver Train Street (acesso restrito)</button></p>`);
  $('#credits').innerHTML = Object.values(PHOTOS).map(m => `<p>${esc(m.caption)} · ${esc(m.credit)} · ${esc(m.license)} · ${ext(m.source, 'Fonte da foto')}${m.licenseUrl ? ' · ' + ext(m.licenseUrl, 'Licença') : ''}</p>`).join('') + Object.values(MEDIA).map(m => `<p>Foto de abertura: ${esc(m.title)} · ${esc(m.credit)} · ${esc(m.license)} · ${ext(m.url, 'Fonte')}</p>`).join('') + '<p>Mapas © OpenStreetMap contributors / OpenMapTiles / OpenFreeMap. Rotas OSRM, serviço FOSSGIS. MapLibre GL JS (BSD-3-Clause), D3 (ISC). Rotas calculadas pelas vias, sem trânsito ao vivo.</p>';
}

/* ---------- Offline (PWA) ---------- */
function renderSobre() {
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  $('#sobre').innerHTML = `<div class="card"><h3>Usar sem internet</h3><p class="small" style="margin-top:6px">Depois da primeira visita, o roteiro, as miniaturas e os detalhes abrem sem internet. Toque abaixo para salvar também as fotos grandes, os trajetos e o mapa simplificado (cerca de 12 MB, melhor no Wi‑Fi).</p><div class="actions"><button class="btn primary" id="save-all">Salvar tudo no celular</button><button class="btn" id="refresh">Buscar atualização</button></div><p id="save-status" class="small" role="status"></p></div>
  <div class="card mt"><h3>Instalar na tela inicial</h3>${standalone ? '<p class="small" style="margin-top:6px">Já está instalado. ✓</p>' : '<p class="small" style="margin-top:6px"><b>iPhone (Safari):</b> botão Compartilhar → “Adicionar à Tela de Início”.<br><b>Android (Chrome):</b> menu ⋮ → “Instalar app” ou “Adicionar à tela inicial”.</p>'}</div>
  <div class="card mt"><h3>Compartilhar o roteiro</h3><div class="actions"><button class="btn" id="share-link">Enviar link</button></div><p class="small">Versão do conteúdo: ${esc(TRIP.version)} · roteiro atualizado em ${esc(fmtUpdated())}.</p></div>`;
  $('#save-all').onclick = saveAll;
  $('#refresh').onclick = async () => { const r = await navigator.serviceWorker?.getRegistration(); if (r) { await r.update(); toast('Procurando atualização…'); setTimeout(() => location.reload(), 1200); } else location.reload(); };
  $('#share-link').onclick = () => { const url = location.origin + location.pathname; if (navigator.share) navigator.share({title: document.title, url}).catch(() => {}); else navigator.clipboard?.writeText(url).then(() => toast('Link copiado.')); };
}
async function saveAll() {
  const st = $('#save-status');
  if (!('caches' in window)) { st.textContent = 'Este navegador não permite salvar offline.'; return; }
  const urls = [...Object.values(PHOTOS).map(p => p.full), ...Object.values(MEDIA).map(m => m.full), TRIP.assets.routes, TRIP.assets.maps, TRIP.assets.d3, TRIP.assets.maplibre, TRIP.assets.maplibreCss];
  const cache = await caches.open('trip-assets'); let done = 0;
  for (const u of urls) { try { if (!(await cache.match(u))) await cache.add(u); } catch {} st.textContent = `Salvando… ${++done} de ${urls.length}`; }
  st.textContent = 'Pronto: tudo salvo neste celular. ✓'; updateNet();
}
function updateNet() { const off = !navigator.onLine; $('#net').textContent = off ? '● offline' : ''; $('#net').classList.toggle('off', off); }
window.addEventListener('online', updateNet); window.addEventListener('offline', updateNet);
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});

function toast(msg) { const t = $('#toast'); t.textContent = msg; t.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => t.hidden = true, 4000); }
function updateAppbar() {
  const n = tripNow();
  $('#appbar-title').innerHTML = n.phase === 'during' ? `${esc(n.day.city === 'Em trânsito' ? 'Em trânsito' : n.day.city)} <span>· ${esc(n.day.weekday)} ${n.day.n} fev · ${n.hm} (${TZ_LABEL[n.day.city]})</span>` : 'Dubai &amp; Hanói <span>· 11–25 fev 2027</span>';
}

/* ---------- Início ---------- */
function route() {
  $$('dialog[open]').forEach(d => d.close());
  const h = location.hash.slice(1).split('?')[0];
  const [v, arg] = h.split('/');
  const legacy = {overview: 'hoje', itinerary: 'roteiro', ramadan: ['mais', 'ramada'], hotels: ['mais', 'hoteis'], review: ['mais', 'decisoes']};
  if (legacy[v]) { const l = legacy[v]; return Array.isArray(l) ? setTab(l[0], {page: l[1]}) : setTab(l); }
  if (['roteiro', 'mapa'].includes(v)) { selected = dayByN(arg) ? +arg : defaultDay(); return setTab(v); }
  if (v === 'mais') return setTab('mais', {page: MORE.some(m => m[0] === arg) ? arg : null});
  setTab(['hoje', 'reservas'].includes(v) ? v : 'hoje');
}
fillStatic(); updateNet(); updateAppbar(); updateBadge(); route();
window.addEventListener('hashchange', route);
setInterval(() => { updateAppbar(); if (tab === 'hoje' && !$('#sheet').open) renderHoje(); }, 60000);
