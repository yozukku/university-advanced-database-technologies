export async function start(ctx) {
const api = ctx.api;
const D = document, R = D.documentElement;
const $ = (s, r = D) => r.querySelector(s);
const $$ = (s, r = D) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const NB = ' ';
const MIN = 60000, HOUR = 3600000, DAY = 86400000;
const MQ_DROP = window.matchMedia('(min-width: 960px)');
const MQ_WIDE = MQ_DROP;
const MQ_OVER = window.matchMedia('(min-width: 1200px)');
const MQ_FINE = window.matchMedia('(pointer: fine)');
const MQ_CALM = window.matchMedia('(prefers-reduced-motion: reduce)');

const ICON = {
  check: '<path d="M20 6 9 17l-5-5"/>',
  chev: '<path d="m6 9 6 6 6-6"/>',
  arrow: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
  back: '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
  x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
  pin: '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
  clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  copy: '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
  swap: '<path d="m21 16-4 4-4-4"/><path d="M17 20V4"/><path d="m3 8 4-4 4 4"/><path d="M7 4v16"/>',
  alert: '<circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
  rail: '<path d="M8 3.1V7a4 4 0 0 0 8 0V3.1"/><path d="m9 15-1-1"/><path d="m15 15 1-1"/><path d="M9 19c-2.8 0-5-2.2-5-5v-4a8 8 0 0 1 16 0v4c0 2.8-2.2 5-5 5Z"/><path d="m8 19-2 3"/><path d="m16 19 2 3"/>',
  air: '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
  mall: '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
  bus: '<path d="M8 6v6"/><path d="M16 6v6"/><path d="M4 12h16"/><rect x="4" y="3" width="16" height="15" rx="3"/><path d="M7 18v2.5"/><path d="M17 18v2.5"/><path d="M7.5 15h.01"/><path d="M16.5 15h.01"/>',
  nav: '<polygon points="3 11 22 2 13 21 11 13 3 11"/>',
  plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
  lock: '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
  user: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  truck: '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
  sms: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  locate: '<line x1="2" x2="5" y1="12" y2="12"/><line x1="19" x2="22" y1="12" y2="12"/><line x1="12" x2="12" y1="2" y2="5"/><line x1="12" x2="12" y1="19" y2="22"/><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="3"/>',
  minus: '<path d="M5 12h14"/>',
  chevR: '<path d="m9 18 6-6-6-6"/>',
  bag: '<path d="M6 20a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2"/><path d="M8 18V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v14"/><path d="M10 20h4"/><circle cx="16" cy="20" r="2"/><circle cx="8" cy="20" r="2"/>',
  box: '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
  inbox: '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
  door: '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 9.9-1"/>',
  card: '<rect width="20" height="14" x="2" y="5" rx="2"/><line x1="2" x2="22" y1="10" y2="10"/>',
  phone: '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
  redo: '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
  ext: '<path d="M12 6v6l3.644 1.822"/><path d="M16 19h6"/><path d="M19 16v6"/><path d="M21.92 13.267a10 10 0 1 0-8.653 8.653"/>',
  moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
  mapoff: '<path d="M14.106 5.553a2 2 0 0 0 1.788 0l3.659-1.83A1 1 0 0 1 21 4.619v12.764a1 1 0 0 1-.553.894l-4.553 2.277a2 2 0 0 1-1.788 0l-4.212-2.106a2 2 0 0 0-1.788 0l-3.659 1.83A1 1 0 0 1 3 19.381V6.618a1 1 0 0 1 .553-.894l4.553-2.277a2 2 0 0 1 1.788 0z"/><path d="M15 5.764v15"/><path d="M9 3.236v15"/>'
};
const ico = (n, c = '') => `<svg class="i${c ? ' ' + c : ''}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${ICON[n]}</svg>`;

const hourOfText = v => { const [h, m] = v.split(':'); return +h + +m / 60; };
function toLoc(a) {
  const parts = a.address.split(', '), city = parts.length > 1 ? parts[0] : '', addr = parts.length > 1 ? parts.slice(1).join(', ') : a.address;
  const type = /Lotnisko/.test(a.name) ? 'air' : /(Główny|Centralna)$/.test(a.name) && a.name.startsWith(city) ? 'rail' : 'pin', h = a.hours && a.hours.length ? a.hours[0] : null;
  const loc = { id: String(a.id), dbId: a.id, city, name: a.name, type, addr, hours: h ? [hourOfText(h.opensAt), hourOfText(h.closesAt)] : null, freeBy: { rez: {}, wys: {} }, lat: a.lat, lon: a.lng, top: type === 'rail' ? 1 : 0 };
  Object.defineProperty(loc, 'free', { get: () => loc.freeBy[state.route === 'wys' ? 'wys' : 'rez'] });
  return loc;
}
const LOCS = ctx.lockers.map(toLoc);
const L = Object.fromEntries(LOCS.map(l => [l.id, l]));
const HOME = (LOCS.find(l => l.top && l.city === 'Kraków') || LOCS.find(l => l.top) || LOCS[0]).id;
const norm = s => s.toLowerCase().replace(/ł/g, 'l').normalize('NFD').replace(/[̀-ͯ]/g, '');
const TYPE_WORDS = { pin: 'centrum rynek plac stare miasto', rail: 'dworzec kolejowy pkp stacja pociag', air: 'lotnisko port lotniczy samolot airport', mall: 'galeria centrum handlowe sklepy', bus: 'dworzec autobusowy pks autobus' };
LOCS.forEach(l => { l.hay = norm(`${l.name} ${l.city} ${l.addr} ${TYPE_WORDS[l.type]}`); });
const CITIES = [...new Set(LOCS.map(l => l.city))].sort(new Intl.Collator('pl').compare);
const hoursText = l => l.hours ? `${hmM(Math.round(l.hours[0] * 60))}–${hmM(Math.round(l.hours[1] * 60))}` : 'całą dobę';

const SIZES = {
  S: { name: 'Mała', dim: '35 × 30 × 60 cm', fit: 'plecak, torba', long: 'Zmieści plecak albo torbę podręczną.', kg: 5, sendFit: 'do 5 kg', sendLong: 'Buty, książki, mały plecak.' },
  M: { name: 'Średnia', dim: '35 × 60 × 60 cm', fit: 'mała walizka', long: 'Zmieści walizkę kabinową i mały plecak.', kg: 15, sendFit: 'do 15 kg', sendLong: 'Walizka kabinowa albo spory karton.' },
  L: { name: 'Duża', dim: '50 × 90 × 60 cm', fit: 'duża walizka', long: 'Zmieści dużą walizkę albo dwie kabinowe.', kg: 25, sendFit: 'do 25 kg', sendLong: 'Duża walizka, narty w pokrowcu do 85 cm.' }
};
const TARIFF = Object.fromEntries(ctx.tariffs.map(t => [t.size, t]));
const RATE = size => Number(TARIFF[size].storagePricePerDay);
const SEND = Object.fromEntries(ctx.tariffs.map(t => [t.size, Number(t.shipmentPrice)]));
const MAX_DAYS = 14;

const PIC = {
  S: '<rect class="door" x="11.4" y="44.4" width="25.2" height="21.6" rx="2"/><g class="bag"><rect x="17" y="50.5" width="14" height="13.5" rx="4"/><path d="M21 50.5V49a3 3 0 0 1 6 0v1.5"/><path d="M20.5 58h7"/></g>',
  M: '<rect class="door" x="11.4" y="22.8" width="25.2" height="43.2" rx="2"/><g class="bag"><rect x="16.5" y="38" width="15" height="24" rx="2.5"/><path d="M20.5 38v-8h7v8"/><path d="M21.5 43v14"/><path d="M26.5 43v14"/><circle cx="19.5" cy="63.6" r="1.2"/><circle cx="28.5" cy="63.6" r="1.2"/></g>',
  L: '<rect class="door" x="6" y="1.2" width="36" height="64.8" rx="2"/><g class="bag"><rect x="12" y="20" width="24" height="41" rx="3"/><path d="M19 20V9h10v11"/><path d="M19 26v29"/><path d="M24 26v29"/><path d="M29 26v29"/><circle cx="15.5" cy="63.2" r="1.5"/><circle cx="32.5" cy="63.2" r="1.5"/></g>'
};
const pic = k => `<svg viewBox="0 0 48 68" aria-hidden="true" focusable="false">${PIC[k]}<path class="floor" d="M2 67h44"/></svg>`;

const WD = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
const MON = ['sty', 'lut', 'mar', 'kwi', 'maj', 'cze', 'lip', 'sie', 'wrz', 'paź', 'lis', 'gru'];
const now = () => Math.floor(Date.now() / MIN) * MIN;
const startOfDay = t => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };
const dayDiff = (t, ref = now()) => Math.round((startOfDay(t) - startOfDay(ref)) / DAY);
const atDay = (offset, minutes) => { const d = new Date(startOfDay(now())); d.setDate(d.getDate() + offset); d.setHours(0, minutes, 0, 0); return d.getTime(); };
const mod = t => { const d = new Date(t); return d.getHours() * 60 + d.getMinutes(); };
const p2 = n => String(n).padStart(2, '0');
const hm = t => { const d = new Date(t); return `${p2(d.getHours())}:${p2(d.getMinutes())}`; };
const hmM = m => `${p2(Math.floor(m / 60))}:${p2(m % 60)}`;
const dateShort = t => { const d = new Date(t); return `${WD[d.getDay()]} ${d.getDate()}${NB}${MON[d.getMonth()]}`; };
const dayName = t => { const n = dayDiff(t); return n === 0 ? 'dziś' : n === 1 ? 'jutro' : n === -1 ? 'wczoraj' : dateShort(t); };
const when = t => `${dayName(t)}, ${hm(t)}`;
const plural = (n, one, few, many) => { const a = n % 10, b = n % 100; return n === 1 ? one : (a >= 2 && a <= 4 && !(b >= 12 && b <= 14)) ? few : many; };
const durText = min => {
  const d = Math.floor(min / 1440), h = Math.floor((min % 1440) / 60), m = min % 60, out = [];
  if (d) out.push(`${d}${NB}${plural(d, 'doba', 'doby', 'dób')}`);
  if (h) out.push(`${h}${NB}godz.`);
  if (m) out.push(`${m}${NB}min`);
  return out.join(' ') || `0${NB}min`;
};
const fmt = n => `${n.toFixed(2).replace('.', ',')}${NB}zł`;
const fmtS = n => `${Number.isInteger(n) ? n : n.toFixed(2).replace('.', ',')}${NB}zł`;
const rnd = n => { const a = new Uint32Array(1); (window.crypto || window.msCrypto).getRandomValues(a); return a[0] % n; };
const digits = n => Array.from({ length: n }, () => rnd(10)).join('');
const say = msg => { const el = $('#live'); el.textContent = ''; setTimeout(() => { el.textContent = msg; }, 40); };
const km = (a, b) => {
  const r = Math.PI / 180, dLat = (b.lat - a.lat) * r, dLon = (b.lon - a.lon) * r;
  const x = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLon / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(x));
};
const distText = k => (k < 0.95 ? `${Math.max(10, Math.round(k * 100) * 10)}${NB}m` : k < 10 ? `${k.toFixed(1).replace('.', ',')}${NB}km` : `${Math.round(k)}${NB}km`);
const phoneFmt = d => d.replace(/(\d{3})(?=\d)/g, '$1 ');
const phoneDigits = v => { let d = v.replace(/\D/g, ''); if (d.length > 9 && d.startsWith('0048')) d = d.slice(4); if (d.length > 9 && d.startsWith('48')) d = d.slice(2); return d.slice(0, 9); };
const phoneError = (d, who) => {
  if (!d.length) return `Wpisz numer telefonu${who}.`;
  if (d.length < 9) return `Numer ma 9 cyfr, brakuje ${9 - d.length}.`;
  if (!/^[4-8]/.test(d)) return 'To nie wygląda na numer komórkowy. Podaj numer, na który dojdzie SMS.';
  return '';
};
function regroup(input, clean, group) {
  const before = clean(input.value.slice(0, input.selectionStart ?? input.value.length)).length;
  const d = clean(input.value), out = group(d);
  if (out === input.value) return d;
  input.value = out;
  let pos = 0, seen = 0;
  while (pos < out.length && seen < before) { if (/\d/.test(out[pos])) seen++; pos++; }
  try { input.setSelectionRange(pos, pos); } catch (e) {}
  return d;
}
function setErr(slot, msg, fixes) {
  if (!slot) return;
  const key = msg ? msg + '|' + (fixes || []).map(f => f.label).join('|') : '';
  if (slot.__k === key) return;
  slot.__k = key; slot.__fixes = fixes || [];
  slot.innerHTML = msg ? `<p class="err">${ico('alert')}<span>${msg}</span></p>${fixes && fixes.length ? `<div class="err-fixes">${fixes.map((f, i) => `<button type="button" class="btn-fix" data-fix="${i}">${f.label}</button>`).join('')}</div>` : ''}` : '';
}
function bind(root, key, val, html) {
  for (const el of root.querySelectorAll(`[data-b="${key}"]`)) {
    if (el.__v === val) continue;
    const first = el.__v === undefined;
    el.__v = val;
    if (html) el.innerHTML = val; else el.textContent = val;
    if (!first && el.hasAttribute('data-tick')) { el.classList.remove('tick'); void el.offsetWidth; el.classList.add('tick'); if (!el.__te) { el.__te = true; el.addEventListener('animationend', () => el.classList.remove('tick')); } }
  }
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch (e) {}
  try {
    const ta = D.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    D.body.appendChild(ta); ta.select(); const ok = D.execCommand('copy'); ta.remove(); return ok;
  } catch (e) { return false; }
}
function sqPath(w, h, r, o = 0) {
  const a = Math.min(r * 1.8, (Math.min(w, h) - 2 * o) / 2), n = 12, f = v => +v.toFixed(2), pts = [];
  [[w - o - a, o + a], [w - o - a, h - o - a], [o + a, h - o - a], [o + a, o + a]].forEach(([cx, cy], q) => {
    for (let i = 0; i <= n; i++) {
      const t = (i / n) * Math.PI / 2, s = Math.sqrt(Math.sin(t)) * a, c = Math.sqrt(Math.cos(t)) * a;
      pts.push(q === 0 ? `${f(cx + s)} ${f(cy - c)}` : q === 1 ? `${f(cx + c)} ${f(cy + s)}` : q === 2 ? `${f(cx - s)} ${f(cy + c)}` : `${f(cx - c)} ${f(cy - s)}`);
    }
  });
  return `M${pts.join('L')}Z`;
}
function qrSVG(text) {
  if (typeof window.qrcode !== 'function') return '';
  try {
    const q = window.qrcode(0, 'M'); q.addData(text); q.make();
    const n = q.getModuleCount(); let d = '';
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (q.isDark(r, c)) d += `M${c} ${r}h1v1h-1z`;
    return `<svg viewBox="0 0 96 96" aria-hidden="true" focusable="false"><path class="qr-bg" d="${sqPath(96, 96, 8)}"/><g transform="translate(8 8) scale(${(80 / n).toFixed(4)})" shape-rendering="crispEdges"><path fill="var(--qr-fg)" d="${d}"/></g></svg>`;
  } catch (e) { return ''; }
}
function fillQR() {
  $$('.qr[data-qr]').forEach(el => { if (el.firstChild) return; const svg = qrSVG(el.dataset.qr); if (svg) { el.innerHTML = svg; el.closest('.stub-qr').hidden = false; } });
}
window.__qrReady = fillQR;

const USER = { name: ctx.me.name || ctx.me.email || '', email: ctx.me.email || '', phone: (ctx.me.phone || '').replace(/^\+48/, ''), card: 'Visa\u00a0••••\u00a04242' };
const state = {
  route: 'rez', itemId: null,
  rez: { phase: 'form', loc: HOME, size: 'M', start: null, mode: 'dur', dur: 180, end: null, custom: false, method: 'saved', busy: false, snap: null },
  wys: { phase: 'form', from: HOME, to: null, size: 'S', name: '', phone: '', method: 'saved', busy: false, snap: null, tried: false, armed: 'to' }
};
const ui = { ext: null, auto: {}, extOpts: {} };
const flowEl = f => $(`#flow-${f}`);
const pane = (f, p) => $(`.pane[data-pane="${p}"]`, flowEl(f));

function rezWindow() {
  const s = state.rez, start = s.start ?? now();
  const end = s.mode === 'dur' ? start + s.dur * MIN : s.end;
  return { start, end, min: Math.round((end - start) / MIN), isNow: s.start == null };
}
function rezPrice(size, min) {
  const r = RATE(size), days = Math.max(1, Math.ceil(min / 1440));
  return { total: days * r, lines: [{ label: `Skrytka ${size}, ${days}${NB}${plural(days, 'doba', 'doby', 'dób')} × ${fmtS(r)}`, amt: days * r }], paidMin: days * 1440 };
}
const hourOf = t => { const d = new Date(t); return d.getHours() + d.getMinutes() / 60; };
const isOpen = (loc, t, inclusiveEnd) => { if (!loc.hours) return true; const h = hourOf(t); return h >= loc.hours[0] && (inclusiveEnd ? h <= loc.hours[1] : h < loc.hours[1]); };
const nextOpen = (loc, t) => { const d = new Date(t); if (hourOf(t) >= loc.hours[0]) d.setDate(d.getDate() + 1); d.setHours(loc.hours[0], 0, 0, 0); return d.getTime(); };
const prevClose = (loc, t) => { const d = new Date(t); if (hourOf(t) < loc.hours[1]) d.setDate(d.getDate() - 1); d.setHours(loc.hours[1], 0, 0, 0); return d.getTime(); };
function rezIssues() {
  const s = state.rez, loc = L[s.loc], w = rezWindow(), out = {};
  if (loc.free[s.size] === 0) out.size = { msg: `${esc(loc.name)}: brak wolnej skrytki ${s.size}. Wybierz inny rozmiar albo inną lokalizację.` };
  if (w.min > MAX_DAYS * 1440) out.time = { msg: `Skrytkę zarezerwujesz najwyżej na ${MAX_DAYS} dni. Skróć termin.` };
  else if (w.min < 30) out.time = { msg: 'Odbiór musi być co najmniej 30 minut po rozpoczęciu.' };
  else if (loc.hours && !isOpen(loc, w.start, false)) {
    const t = nextOpen(loc, w.start);
    out.time = { msg: `${esc(loc.name)} jest czynna ${hoursText(loc)}. O ${hm(w.start)} nie zostawisz tam bagażu.`, fixes: [
      { label: `Zacznij ${when(t)}`, run: () => { const dur = w.min; s.start = t; if (s.mode === 'end') s.end = t + dur * MIN; s.custom = true; } },
      { label: 'Zmień lokalizację', run: () => { setTimeout(() => pickers['rez-loc'].open(), 0); } }
    ] };
  } else if (loc.hours && !isOpen(loc, w.end, true)) {
    const a = prevClose(loc, w.end), b = nextOpen(loc, w.end), fixes = [];
    if (a - w.start >= 30 * MIN) fixes.push({ label: `Odbiór ${when(a)}`, run: () => { s.mode = 'end'; s.end = a; s.custom = true; } });
    if (b - w.start <= MAX_DAYS * DAY) fixes.push({ label: `Odbiór ${when(b)}`, run: () => { s.mode = 'end'; s.end = b; s.custom = true; } });
    out.time = { msg: `${esc(loc.name)} jest czynna ${hoursText(loc)}. O ${hm(w.end)} nie odbierzesz bagażu.`, fixes };
  }
  return out;
}

function eta(from, to) {
  const t = now(), d = km(from, to), late = new Date(t).getHours() >= 16;
  const dropBy = atDay(late ? 1 : 0, 16 * 60);
  const tier = d < 40 ? 0 : d <= 320 ? 1 : 2;
  const at = tier === 0 ? atDay(late ? 1 : 0, 21 * 60) : atDay((late ? 1 : 0) + 1, tier === 1 ? 12 * 60 : 18 * 60);
  return { dropBy, at, text: `${dayName(at)} do ${hm(at)}`, dropText: `${dayName(dropBy)} do ${hm(dropBy)}` };
}
function wysErrors() {
  const s = state.wys, e = {};
  if (!s.from) e.route = 'Wybierz skrytkę, w której nadasz paczkę.';
  else if (!s.to) e.route = 'Wybierz skrytkę docelową. Tam odbiorca wyjmie paczkę.';
  const n = s.name.trim().replace(/\s+/g, ' ');
  if (n.replace(/[^\p{L}]/gu, '').length < 2) e.name = 'Wpisz imię i nazwisko odbiorcy.';
  const pe = phoneError(s.phone, ' odbiorcy'); if (pe) e.phone = pe;
  return e;
}

const PRESETS = [180, 360, 720, 1440];
const STEP_NAMES = { rez: ['Wybór', 'Płatność', 'Kod'], wys: ['Paczka', 'Płatność', 'Nadanie'] };
const DLG = { 'rez-loc': ['Gdzie zostawiasz bagaż?', ''], 'wys-from': ['Skąd wysyłasz?', 'Skąd'], 'wys-to': ['Dokąd wysyłasz?', 'Dokąd'] };

function pickerHTML(id) {
  const [title, label] = DLG[id];
  return `<div class="loc" data-picker="${id}">
  <button type="button" class="loc-btn" id="${id}-btn" aria-haspopup="dialog" aria-expanded="false" aria-controls="${id}-pop">
    <span class="loc-ico" data-p="ico"></span>
    <span class="loc-txt">${label ? `<span class="loc-lbl">${label}</span>` : ''}<span class="loc-name" data-p="name"></span><span class="loc-meta" data-p="meta"></span></span>
    ${ico('chev', 'loc-chev')}
  </button>
  <div class="loc-pop" id="${id}-pop" role="dialog" aria-label="${title}" tabindex="-1" hidden>
    <div class="loc-head"><h2>${title}</h2><button type="button" class="icon-btn" data-p="close" aria-label="Zamknij bez zmian">${ico('x')}</button></div>
    <div class="loc-search">${ico('search')}<input type="text" data-p="q" role="combobox" aria-expanded="true" aria-controls="${id}-list" aria-autocomplete="list" aria-label="Szukaj: miasto, dworzec, lotnisko" placeholder="Miasto, dworzec, lotnisko" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="search"></div>
    <div class="loc-tools"><button type="button" class="near" data-near aria-pressed="false">${ico('locate')}<span>Blisko mnie</span></button><p class="near-msg" data-nearmsg role="status"></p></div>
    <div class="loc-map" data-p="map"></div>
    <ul class="loc-list" id="${id}-list" role="listbox" aria-label="Lokalizacje skrytek"></ul>
    <p class="loc-empty" role="status" hidden></p>
  </div>
</div>`;
}
function sizesHTML(flow) {
  return Object.keys(SIZES).map(k => `<label class="size" data-size="${k}">
    <input class="sr-only" type="radio" name="${flow}-size" value="${k}">
    <span class="size-top"><span class="size-letter" aria-hidden="true">${k}</span><span class="size-price" data-b="price-${k}" data-tick></span></span>
    <span class="size-pic">${pic(k)}</span>
    <span class="size-text"><span class="size-name">${SIZES[k].name}<span class="sr-only"> (${k})</span></span>
    <span class="size-fit">${flow === 'rez' ? SIZES[k].fit : SIZES[k].sendFit}</span>
    <span class="size-stock" data-b="stock-${k}"></span></span>
  </label>`).join('');
}
function actionsHTML(label, pay) {
  return `<div class="actions">
  <div class="sum"><span class="sum-label" data-b="sumLabel">Do zapłaty</span><span class="sum-total"><span data-b="total" data-tick></span></span><span class="sum-meta" data-b="meta"></span></div>
  <button class="btn btn-primary" type="submit"${pay ? ' data-pay' : ''}><span data-b="${pay ? 'payLabel' : 'nextLabel'}">${label}</span>${pay ? '' : ico('arrow')}</button>
</div>`;
}
function ticketHTML(flow, inline) {
  const rows = flow === 'rez'
    ? [['loc', 'Gdzie'], ['size', 'Skrytka'], ['time', 'Termin']]
    : [['from', 'Skąd'], ['to', 'Dokąd'], ['size', 'Paczka'], ['rcp', 'Odbiorca'], ['eta', 'Doręczenie']];
  const editName = { loc: 'lokalizację', size: 'rozmiar', time: 'termin', from: 'skrytkę nadawczą', to: 'skrytkę docelową', rcp: 'odbiorcę' };
  return `<section class="ticket${inline ? ' ticket--inline' : ''}" aria-label="${flow === 'rez' ? 'Podsumowanie rezerwacji' : 'Podsumowanie wysyłki'}">
  <div class="t-top"><div class="t-head"><h2 class="t-title">${flow === 'rez' ? 'Twoja rezerwacja' : 'Twoja wysyłka'}</h2><span class="pill" data-b="status"></span></div>
  <dl class="t-rows">${rows.map(([k, l]) => `<div class="t-row"><dt>${l}</dt><dd data-b="row-${k}"></dd>${editName[k] ? `<button type="button" class="t-edit" data-edit="${k}">Zmień<span class="sr-only"> ${editName[k]}</span></button>` : '<span></span>'}</div>`).join('')}</dl></div>
  <div class="t-bot"><div class="t-lines" data-b="lines"></div>
  <div class="t-total"><span data-b="sumLabel">Do zapłaty</span><strong><span data-b="total" data-tick></span></strong></div>
  <p class="t-note" data-b="tnote"></p></div>
</section>`;
}
function payHTML(f) {
  return `<button type="button" class="link back" data-act="back">${ico('back')}Wróć do wyboru</button>
<h1 tabindex="-1">Sprawdź i zapłać</h1>
${ticketHTML(f, true)}
<fieldset class="group"><legend>Metoda płatności</legend>
  <div class="methods">
    <label class="method"><input class="sr-only" type="radio" name="${f}-method" value="saved" checked><span class="radio"></span><span class="method-t">${USER.card}<small>zapisana karta</small></span></label>
    <label class="method"><input class="sr-only" type="radio" name="${f}-method" value="blik"><span class="radio"></span><span class="method-t">BLIK<small>kod z aplikacji banku</small></span></label>
    <label class="method"><input class="sr-only" type="radio" name="${f}-method" value="card"><span class="radio"></span><span class="method-t">Inna karta<small>Visa, Mastercard</small></span></label>
  </div>
</fieldset>
<div class="mpanel" data-m="saved"><p class="saved">${ico('check')}<span>Obciążymy zapisaną kartę. Nie musisz nic wpisywać.</span></p></div>
<div class="mpanel" data-m="blik" hidden>
  <div class="field"><label for="${f}-blik">Kod BLIK</label>
    <input class="input blik" id="${f}-blik" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="7" placeholder="000 000" aria-describedby="${f}-blik-hint ${f}-blik-err">
    <p class="hint" id="${f}-blik-hint">6 cyfr z aplikacji banku. W wersji demo zadziała dowolny kod, a 000 000 pokaże odmowę banku.</p>
    <div data-err="blik" id="${f}-blik-err"></div>
  </div>
</div>
<div class="mpanel" data-m="card" hidden>
  <div class="fields">
    <div class="field"><label for="${f}-cc">Numer karty</label>
      <input class="input" id="${f}-cc" type="text" inputmode="numeric" autocomplete="cc-number" maxlength="23" placeholder="0000 0000 0000 0000" aria-describedby="${f}-cc-hint ${f}-cc-err">
      <p class="hint" id="${f}-cc-hint">W wersji demo użyj 4242 4242 4242 4242, dowolnej przyszłej daty i dowolnego CVC.</p>
      <div data-err="cc" id="${f}-cc-err"></div></div>
    <div class="card-row">
      <div class="field"><label for="${f}-exp">Ważna do</label>
        <input class="input" id="${f}-exp" type="text" inputmode="numeric" autocomplete="cc-exp" maxlength="5" placeholder="MM/RR" aria-describedby="${f}-exp-err">
        <div data-err="exp" id="${f}-exp-err"></div></div>
      <div class="field"><label for="${f}-cvc">CVC</label>
        <input class="input" id="${f}-cvc" type="text" inputmode="numeric" autocomplete="cc-csc" maxlength="4" placeholder="3 cyfry" aria-describedby="${f}-cvc-err">
        <div data-err="cvc" id="${f}-cvc-err"></div></div>
    </div>
  </div>
</div>
<div class="alert" data-alert role="alert" hidden></div>
<p class="secure">${ico('lock')}<span>Wersja demonstracyjna: żadna płatność nie zostanie pobrana.</span></p>
${actionsHTML('Zapłać', true)}`;
}
function howtoHTML(items) {
  return `<div class="howto"><p class="howto-t">Jak to działa</p><ol>${items.map(t => `<li><span>${t}</span></li>`).join('')}</ol><p>Coś nie działa? Pomoc całą dobę: <a href="tel:+48221234567">22 123 45 67</a></p></div>`;
}
function rezFormHTML() {
  return `<h1 id="rez-h1" tabindex="-1">Przechowaj bagaż</h1>
<p class="lede">Płacisz i od razu dostajesz kod do skrytki.</p>
<fieldset class="group"><legend>Gdzie</legend>${pickerHTML('rez-loc')}</fieldset>
<fieldset class="group" aria-describedby="rez-size-err"><legend>Rozmiar skrytki</legend>
  <div class="sizes">${sizesHTML('rez')}</div>
  <p class="note" data-b="sizeNote"></p>
  <div data-err="size" id="rez-size-err" aria-live="polite"></div>
</fieldset>
<fieldset class="group" aria-describedby="rez-time-err"><legend>Na jak długo</legend>
  <div class="presets">${PRESETS.map(m => `<label class="chip"><input class="sr-only" type="radio" name="rez-dur" value="${m}"><span class="chip-t">${m / 60}${NB}godz.</span><span class="chip-p" data-b="dur-${m}" data-tick></span></label>`).join('')}</div>
  <div class="window"><p class="window-text" data-b="window"></p><button type="button" class="link" data-act="custom" aria-expanded="false" aria-controls="rez-custom"><span data-b="customLabel">Zmień termin</span></button></div>
  <div class="custom" id="rez-custom" hidden>
    <div class="when"><span class="label" id="rez-s-l">Początek</span>
      <div class="select"><select data-w="sd" aria-labelledby="rez-s-l" aria-label="Początek: dzień"></select></div>
      <div class="select"><select data-w="st" aria-label="Początek: godzina"></select></div></div>
    <div class="when"><span class="label" id="rez-e-l">Odbiór do</span>
      <div class="select"><select data-w="ed" aria-label="Odbiór: dzień"></select></div>
      <div class="select"><select data-w="et" aria-label="Odbiór: godzina"></select></div></div>
  </div>
  <p class="note" data-b="spare" hidden></p>
  <div data-err="time" id="rez-time-err" aria-live="polite"></div>
</fieldset>
${actionsHTML('Do płatności')}
${howtoHTML(['Płacisz i od razu dostajesz 6-cyfrowy kod.', 'Kodem albo skanem QR otwierasz skrytkę i zostawiasz bagaż.', 'Drugim kodem z zakładki Moje odbierasz bagaż. Potrzebujesz więcej czasu? Przedłużysz w aplikacji.'])}`;
}
function wysFormHTML() {
  return `<h1 id="wys-h1" tabindex="-1">Wyślij paczkę</h1>
<p class="lede">Nadajesz w jednej skrytce, odbiorca wyjmuje paczkę z drugiej.</p>
<fieldset class="group" aria-describedby="wys-route-err"><legend>Trasa</legend>
  <div class="route">
    ${pickerHTML('wys-from')}
    <div class="route-sep" aria-hidden="true"></div>
    <button type="button" class="swap" data-act="swap" aria-label="Zamień skrytkę nadawczą z docelową">${ico('swap')}</button>
    ${pickerHTML('wys-to')}
  </div>
  <p class="eta" data-b="eta"></p>
  <div data-err="route" id="wys-route-err"></div>
</fieldset>
<fieldset class="group"><legend>Rozmiar paczki</legend>
  <div class="sizes">${sizesHTML('wys')}</div>
  <p class="note" data-b="sizeNote"></p>
</fieldset>
<fieldset class="group"><legend>Odbiorca</legend>
  <div class="fields fields--2">
    <div class="field"><label for="wys-name">Imię i nazwisko</label>
      <input class="input" id="wys-name" type="text" autocomplete="off" autocapitalize="words" spellcheck="false" maxlength="60" enterkeyhint="next" aria-describedby="wys-name-err">
      <div data-err="name" id="wys-name-err"></div></div>
    <div class="field"><label for="wys-phone">Telefon komórkowy</label>
      <div class="affix"><span class="affix-pre" aria-hidden="true">+48</span><input id="wys-phone" type="tel" inputmode="numeric" autocomplete="off" maxlength="15" placeholder="000 000 000" enterkeyhint="done" aria-describedby="wys-phone-hint wys-phone-err"></div>
      <div data-err="phone" id="wys-phone-err"></div></div>
  </div>
  <p class="hint" id="wys-phone-hint">Na ten numer wyślemy SMS z kodem odbioru, gdy paczka dotrze.</p>
</fieldset>
${actionsHTML('Do płatności')}
${howtoHTML(['Płacisz i dostajesz kod nadania.', 'Wkładasz paczkę do skrytki nadawczej.', 'Odbiorca dostaje SMS z kodem odbioru, gdy paczka dotrze.'])}`;
}
function flowHTML(f) {
  return `<div class="main">
  <ol class="steps" aria-label="Kroki"></ol>
  <form class="pane" data-pane="form" novalidate>${f === 'rez' ? rezFormHTML() : wysFormHTML()}</form>
  <form class="pane" data-pane="pay" novalidate hidden>${payHTML(f)}</form>
  <div class="pane" data-pane="done" hidden></div>
</div>
<aside class="side">${ticketHTML(f, false)}</aside>`;
}

const pickers = {};
const openPicker = () => Object.values(pickers).find(p => p.isOpen()) || null;
function makePicker(id, o) {
  const root = $(`[data-picker="${id}"]`), btn = $('.loc-btn', root), pop = $('.loc-pop', root);
  const q = $('[data-p="q"]', pop), list = $('.loc-list', pop), empty = $('.loc-empty', pop), closeBtn = $('[data-p="close"]', pop), slot = $('[data-p="map"]', pop);
  let items = [], active = -1, open = false;
  const sheet = () => !MQ_DROP.matches;
  function draw() {
    const nq = norm(q.value.trim()), val = o.get(), ex = o.exclude ? o.exclude() : null, sz = o.size ? o.size() : null, me = geo.pos;
    items = []; let html = '';
    pop.classList.toggle('is-searching', !!nq);
    const grp = t => `<li class="loc-grp" role="presentation">${t}</li>`;
    const row = (l, popular) => {
      const i = items.length, dis = l.id === ex, sel = l.id === val; items.push({ id: l.id, dis });
      const tag = dis ? `<span class="loc-tag">${o.excludeTag}</span>` : (sz && l.free[sz] === 0) ? `<span class="loc-tag is-warn">brak ${sz}</span>` : sel ? ico('check', 'loc-sel') : '';
      const meta = `${me ? `${distText(km(me, l))} · ` : ''}${popular ? l.city : l.addr} · ${hoursText(l)}`;
      return `<li class="loc-opt" role="option" id="${id}-o${i}" data-i="${i}" aria-selected="${sel}"${dis ? ' aria-disabled="true"' : ''}><span class="loc-ico">${ico(l.type)}</span><span class="loc-txt"><span class="loc-name">${esc(l.name)}</span><span class="loc-meta">${esc(meta)}</span></span>${tag}</li>`;
    };
    if (!nq) {
      html += me ? grp('Najbliżej Ciebie') + nearest(3).map(l => row(l, true)).join('') : grp('Najczęściej wybierane') + LOCS.filter(l => l.top).map(l => row(l, true)).join('');
      for (const c of CITIES) html += grp(c) + LOCS.filter(l => l.city === c).map(l => row(l, false)).join('');
    } else {
      const hits = LOCS.filter(l => l.hay.includes(nq));
      for (const c of CITIES) { const hs = hits.filter(l => l.city === c); if (hs.length) html += grp(c) + hs.map(l => row(l, false)).join(''); }
    }
    list.innerHTML = html; list.hidden = !items.length; empty.hidden = items.length > 0;
    if (!items.length) empty.innerHTML = `Nie mamy skrytek pasujących do <b>„${esc(q.value.trim())}”</b>. Sprawdź pisownię albo wpisz jedno z miast: ${CITIES.join(', ')}.`;
  }
  function setActive(i, scroll, quiet) {
    const prev = $('.is-active', list); if (prev) prev.classList.remove('is-active');
    active = i;
    const el = i >= 0 ? $(`#${id}-o${i}`, list) : null;
    if (el) { el.classList.add('is-active'); q.setAttribute('aria-activedescendant', el.id); if (scroll) el.scrollIntoView({ block: 'nearest' }); }
    else q.removeAttribute('aria-activedescendant');
    if (!quiet) mapHot(i >= 0 ? items[i].id : null);
  }
  function step(dir, from) {
    if (!items.length) return;
    let i = from;
    for (let n = 0; n < items.length; n++) { i = (i + dir + items.length) % items.length; if (!items[i].dis) { setActive(i, true); return; } }
  }
  function firstEnabled() { const i = items.findIndex(x => !x.dis); setActive(i, false); list.scrollTop = 0; }
  function openIt() {
    if (open) return;
    Object.values(pickers).forEach(p => p !== api && p.close(false));
    open = true; pop.hidden = false; btn.setAttribute('aria-expanded', 'true');
    if (sheet()) pop.setAttribute('aria-modal', 'true'); else pop.removeAttribute('aria-modal');
    pop.classList.remove('enter'); void pop.offsetWidth; pop.classList.add('enter');
    if (o.arm) o.arm();
    q.value = ''; draw();
    const sel = items.findIndex(x => x.id === o.get() && !x.dis);
    if (sheet()) setActive(-1, false); else if (sel >= 0) setActive(sel, false); else firstEnabled();
    list.scrollTop = 0;
    if (sheet()) { R.classList.add('is-locked'); mapPlace(o.get()); pop.focus({ preventScroll: true }); }
    else { q.focus({ preventScroll: true }); mapRefresh(); }
  }
  function close(refocus) {
    if (!open) return;
    open = false; pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); R.classList.remove('is-locked');
    mapHot(null); mapCard(null); mapPlace();
    if (refocus) btn.focus({ preventScroll: true });
  }
  function choose(i) {
    const it = items[i]; if (!it || it.dis) return;
    o.set(it.id); close(true); o.after && o.after(it.id);
  }
  btn.addEventListener('click', () => (open ? close(true) : openIt()));
  btn.addEventListener('keydown', e => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); openIt(); } });
  closeBtn.addEventListener('click', () => close(true));
  q.addEventListener('input', () => { draw(); firstEnabled(); });
  list.addEventListener('click', e => { const li = e.target.closest('.loc-opt'); if (li) choose(+li.dataset.i); });
  list.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const li = e.target.closest('.loc-opt'); if (li && +li.dataset.i !== active && !items[+li.dataset.i].dis) setActive(+li.dataset.i, false); });
  pop.addEventListener('keydown', e => {
    const inMap = !!e.target.closest('.map'), onBtn = !!e.target.closest('button');
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(true); }
    else if (e.key === 'Tab') {
      if (sheet()) {
        const f = $$('button,input,canvas[tabindex="0"]', pop).filter(el => !el.disabled && el.tabIndex >= 0 && el.getClientRects().length), i = f.indexOf(D.activeElement);
        e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
      } else if ((D.activeElement === q && e.shiftKey) || (D.activeElement !== q && !e.shiftKey)) { close(false); btn.focus({ preventScroll: true }); }
    }
    else if (inMap) return;
    else if (e.key === 'ArrowDown') { e.preventDefault(); step(1, active); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); step(-1, active < 0 ? 0 : active); }
    else if (e.key === 'Home' && e.target !== q) { e.preventDefault(); step(1, -1); }
    else if (e.key === 'End' && e.target !== q) { e.preventDefault(); step(-1, 0); }
    else if (e.key === 'Enter' && !onBtn) { e.preventDefault(); if (active >= 0) choose(active); }
  });
  D.addEventListener('pointerdown', e => { if (open && !root.contains(e.target)) close(false); });
  const api = {
    id, slot, open: openIt, close, root, btn,
    isOpen: () => open,
    pick(v, refocus) { o.set(v); close(!!refocus); o.after && o.after(v); },
    activate(v) { if (!open) return; const i = items.findIndex(x => x.id === v && !x.dis); if (i >= 0 && i !== active) setActive(i, true, true); },
    redraw() { if (!open) return; draw(); if (sheet()) setActive(-1, false, true); else firstEnabled(); list.scrollTop = 0; },
    sync() {
      const l = o.get() ? L[o.get()] : null;
      btn.classList.toggle('is-empty', !l);
      const name = l ? l.name : o.placeholder, meta = l ? `${l.addr} · ${hoursText(l)}` : o.placeholderMeta;
      const icoEl = $('[data-p="ico"]', btn), nameEl = $('[data-p="name"]', btn), metaEl = $('[data-p="meta"]', btn);
      const key = l ? l.type : 'pin';
      if (icoEl.__k !== key) { icoEl.__k = key; icoEl.innerHTML = ico(key); }
      if (nameEl.textContent !== name) nameEl.textContent = name;
      if (metaEl.textContent !== meta) metaEl.textContent = meta;
    }
  };
  pickers[id] = api;
  return api;
}

function renderSteps(f) {
  const st = state[f], idx = { form: 0, pay: 1, done: 2 }[st.phase];
  $('.steps', flowEl(f)).innerHTML = STEP_NAMES[f].map((n, i) => {
    const done = i < idx || st.phase === 'done', cur = i === idx && !done;
    const inner = `<span class="n">${done ? ico('check') : i + 1}</span><span>${n}</span>`;
    return `<li class="${done ? 'is-done' : cur ? 'is-current' : ''}"${cur ? ' aria-current="step"' : ''}>${st.phase === 'pay' && i === 0 ? `<button type="button" class="st" data-act="back">${inner}<span class="sr-only">: wróć do tego kroku</span></button>` : `<span class="st">${inner}${done ? '<span class="sr-only"> (gotowe)</span>' : ''}</span>`}</li>`;
  }).join('');
}

function rezVM() {
  const s = state.rez, loc = L[s.loc], w = rezWindow(), pr = rezPrice(s.size, w.min);
  return { loc, size: s.size, w, pr, total: pr.total, paidUntil: w.end };
}
let ticking = false;
function setSelect(sel, html, value) {
  if (ticking && D.activeElement === sel) return;
  if (sel.__h !== html) { sel.__h = html; sel.innerHTML = html; }
  if (sel.value !== String(value)) sel.value = String(value);
}
function syncCustom(f, w) {
  const s = state.rez, box = $('#rez-custom', f), t0 = now();
  const sd = $('[data-w="sd"]', box), st = $('[data-w="st"]', box), ed = $('[data-w="ed"]', box), et = $('[data-w="et"]', box);
  const dayLabel = i => { const t = atDay(i, 0); return i === 0 ? `dziś, ${dateShort(t)}` : i === 1 ? `jutro, ${dateShort(t)}` : dateShort(t); };
  const sDay = dayDiff(w.start, t0), eDay = dayDiff(w.end, t0);
  let h = ''; for (let i = 0; i < MAX_DAYS; i++) h += `<option value="${i}">${dayLabel(i)}</option>`;
  setSelect(sd, h, sDay);
  h = sDay === 0 ? '<option value="now">teraz</option>' : '';
  for (let m = 0; m < 1440; m += 30) if (atDay(sDay, m) > t0) h += `<option value="${m}">${hmM(m)}</option>`;
  setSelect(st, h, w.isNow ? 'now' : mod(w.start));
  h = ''; for (let i = sDay; i <= sDay + MAX_DAYS; i++) h += `<option value="${i}">${dayLabel(i)}</option>`;
  setSelect(ed, h, eDay);
  const slots = []; for (let m = 0; m < 1440; m += 30) if (atDay(eDay, m) >= w.start + 30 * MIN) slots.push(m);
  const em = mod(w.end); if (!slots.includes(em)) { slots.push(em); slots.sort((a, b) => a - b); }
  setSelect(et, slots.map(m => `<option value="${m}">${hmM(m)}</option>`).join(''), em);
  box.hidden = !s.custom;
  $('[data-act="custom"]', f).setAttribute('aria-expanded', String(s.custom));
  bind(f, 'customLabel', s.custom ? 'Zwiń' : 'Zmień termin');
}
function syncRez() {
  const f = flowEl('rez'), s = state.rez, v = s.snap || rezVM(), done = !!s.snap;
  const { loc, w, pr } = v;
  if (!done) {
    pickers['rez-loc'].sync();
    for (const k of Object.keys(SIZES)) {
      const card = $(`.size[data-size="${k}"]`, f), inp = $('input', card), free = loc.free[k];
      bind(f, `price-${k}`, fmtS(rezPrice(k, w.min).total));
      card.classList.toggle('is-out', free === 0); card.classList.toggle('is-low', free > 0 && free <= 2);
      bind(f, `stock-${k}`, free === 0 ? 'brak wolnych' : free === 1 ? 'została 1' : free <= 2 ? `zostały ${free}` : '');
      inp.checked = s.size === k; inp.disabled = free === 0 && s.size !== k;
    }
    bind(f, 'sizeNote', `<b>${SIZES[s.size].name}:</b> ${SIZES[s.size].dim}. ${SIZES[s.size].long}`, true);
    for (const m of PRESETS) {
      bind(f, `dur-${m}`, fmtS(rezPrice(s.size, m).total));
      $(`input[name="rez-dur"][value="${m}"]`, f).checked = w.min === m;
    }
    bind(f, 'window', `Od <b>${w.isNow ? 'teraz' : when(w.start)}</b> do <b>${when(w.end)}</b>`, true);
    syncCustom(f, w);
    const iss = rezIssues();
    const spare = iss.time ? 0 : v.paidUntil - w.end, spareEl = $('[data-b="spare"]', f);
    spareEl.hidden = spare < 15 * MIN;
    bind(f, 'spare', spare >= 15 * MIN ? `W tej cenie możesz odebrać bagaż aż do <b>${when(v.paidUntil)}</b>.` : '', true);
    setErr($('[data-err="size"]', f), iss.size && iss.size.msg);
    setErr($('[data-err="time"]', f), iss.time && iss.time.msg, iss.time && iss.time.fixes);
  }
  const sameDay = dayDiff(w.start, w.start) === dayDiff(w.end, w.start);
  bind(f, 'row-loc', `<b>${esc(loc.name)}</b><span>${esc(loc.addr)}</span>`, true);
  bind(f, 'row-size', `<b>${SIZES[v.size].name} (${v.size})</b><span>${SIZES[v.size].dim}</span>`, true);
  bind(f, 'row-time', `<b>${sameDay ? `${dayName(w.start)}, ${hm(w.start)}–${hm(w.end)}` : `${when(w.start)} – ${when(w.end)}`}</b><span>${durText(w.min)}${w.isNow && !done ? ' · od teraz' : ''}</span>`, true);
  bind(f, 'lines', pr.lines.map(l => `<div class="t-line"><span>${l.label}</span><i></i><span class="amt">${fmt(l.amt)}</span></div>`).join(''), true);
  bind(f, 'total', fmt(v.total));
  bind(f, 'meta', `${v.size} · do ${when(w.end)}`);
  bind(f, 'payLabel', `Zapłać ${fmt(v.total)}`);
  bind(f, 'status', done ? `${ico('check')}opłacono` : 'do zapłaty', true);
  $$('.pill', f).forEach(p => p.classList.toggle('is-paid', done));
  bind(f, 'sumLabel', done ? 'Zapłacono' : 'Do zapłaty');
  bind(f, 'tnote', done ? `${v.payText} · ${when(v.paidAt)} · nr ${v.no}` : 'Cena zawiera VAT. Płacisz za każdą rozpoczętą dobę.');
}

function wysVM() {
  const s = state.wys, from = s.from ? L[s.from] : null, to = s.to ? L[s.to] : null;
  return { from, to, size: s.size, name: s.name.trim().replace(/\s+/g, ' '), phone: s.phone, total: SEND[s.size], eta: from && to ? eta(from, to) : null };
}
function syncWys() {
  const f = flowEl('wys'), s = state.wys, v = s.snap || wysVM(), done = !!s.snap;
  const { from, to } = v, sz = SIZES[v.size];
  if (!done) {
    pickers['wys-from'].sync(); pickers['wys-to'].sync();
    for (const k of Object.keys(SIZES)) {
      bind(f, `price-${k}`, fmtS(SEND[k]));
      $(`.size[data-size="${k}"] input`, f).checked = s.size === k;
    }
    bind(f, 'sizeNote', `<b>${sz.name}:</b> ${sz.dim}, ${sz.sendFit}. ${sz.sendLong}`, true);
    bind(f, 'eta', v.eta ? `${ico('truck')}<span>Doręczenie <b>${v.eta.text}</b>, jeśli nadasz paczkę ${v.eta.dropText}.</span>` : `${ico('truck')}<span>Wybierz skrytkę docelową, a pokażemy termin doręczenia.</span>`, true);
    if (s.tried) showWysErrors(false); else $('.eta', f).hidden = false;
  }
  const miss = t => `<b>${t}</b>`;
  bind(f, 'row-from', from ? `<b>${esc(from.name)}</b><span>${esc(from.addr)}</span>` : miss('wybierz skrytkę'), true);
  bind(f, 'row-to', to ? `<b>${esc(to.name)}</b><span>${esc(to.addr)}</span>` : miss('wybierz skrytkę'), true);
  bind(f, 'row-size', `<b>${sz.name} (${v.size})</b><span>${sz.dim}, ${sz.sendFit}</span>`, true);
  const ph = v.phone.length === 9 ? `+48 ${phoneFmt(v.phone)}` : '';
  bind(f, 'row-rcp', v.name || ph ? `<b>${esc(v.name || 'podaj imię i nazwisko')}</b><span>${ph || 'podaj telefon'}</span>` : miss('podaj dane odbiorcy'), true);
  bind(f, 'row-eta', v.eta ? `<b>${v.eta.text}</b><span>${done ? `nadanie ${v.eta.dropText}` : `jeśli nadasz ${v.eta.dropText}`}</span>` : miss('po wybraniu trasy'), true);
  $$('[data-b="row-from"]', f).forEach(el => el.classList.toggle('is-missing', !from));
  $$('[data-b="row-to"]', f).forEach(el => el.classList.toggle('is-missing', !to));
  $$('[data-b="row-rcp"]', f).forEach(el => el.classList.toggle('is-missing', !(v.name || ph)));
  $$('[data-b="row-eta"]', f).forEach(el => el.classList.toggle('is-missing', !v.eta));
  bind(f, 'lines', `<div class="t-line"><span>Wysyłka ${v.size}, skrytka–skrytka</span><i></i><span class="amt">${fmt(v.total)}</span></div>`, true);
  bind(f, 'total', fmt(v.total));
  bind(f, 'meta', from && to ? `${v.size} · ${from.city} → ${to.city}` : 'Wybierz skrytkę docelową');
  bind(f, 'payLabel', `Zapłać ${fmt(v.total)}`);
  bind(f, 'status', done ? `${ico('check')}opłacono` : 'do zapłaty', true);
  $$('.pill', f).forEach(p => p.classList.toggle('is-paid', done));
  bind(f, 'sumLabel', done ? 'Zapłacono' : 'Do zapłaty');
  bind(f, 'tnote', done ? `${v.payText} · ${when(v.paidAt)} · nr ${v.no}` : 'Cena zawiera VAT i ubezpieczenie do 500 zł. Jedna cena w całej Polsce.');
}
function fieldErr(f, key, input, msg) {
  setErr($(`[data-err="${key}"]`, f), msg);
  if (input) { if (msg) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid'); }
}
function showWysErrors(focus) {
  const f = flowEl('wys'), s = state.wys, e = wysErrors();
  setErr($('[data-err="route"]', f), e.route);
  $('.eta', f).hidden = !!e.route;
  const fb = pickers['wys-from'].btn, tb = pickers['wys-to'].btn;
  !s.from && e.route ? fb.setAttribute('aria-invalid', 'true') : fb.removeAttribute('aria-invalid');
  s.from && !s.to && e.route ? tb.setAttribute('aria-invalid', 'true') : tb.removeAttribute('aria-invalid');
  fieldErr(f, 'name', $('#wys-name'), e.name);
  fieldErr(f, 'phone', $('#wys-phone'), e.phone);
  if (focus) {
    const first = e.route ? (!s.from ? fb : tb) : e.name ? $('#wys-name') : e.phone ? $('#wys-phone') : null;
    if (first) { first.focus({ preventScroll: true }); first.scrollIntoView({ block: 'center', behavior: 'auto' }); say(e.route || e.name || e.phone); }
  }
  return e;
}
const freeSig = { rez: '', wys: '' }, freeTimer = {};
function refreshFree(f) {
  let from, to;
  if (f === 'rez') { const w = rezWindow(); from = w.start; to = w.end; if (!(to > from)) return; }
  else { from = now(); to = from + 3 * DAY; }
  const sig = `${from}|${to}`;
  if (freeSig[f] === sig) return;
  freeSig[f] = sig;
  clearTimeout(freeTimer[f]);
  freeTimer[f] = setTimeout(async () => {
    let rows;
    try { rows = await api.lockermats(from, to); } catch (e) { return; }
    if (freeSig[f] !== sig) return;
    for (const r of rows) { const l = L[r.id]; if (!l) continue; const m = { S: 0, M: 0, L: 0 }; for (const x of r.sizes) m[x.size] = x.free; l.freeBy[f] = m; }
    if (state[f].phase === 'form') sync(f);
  }, 150);
}
const sync = f => { refreshFree(f); if (f === 'rez') syncRez(); else syncWys(); if (state.route === f) mapRefresh(); };

function goPhase(f, phase, focus) {
  const st = state[f], el = flowEl(f);
  Object.values(pickers).forEach(p => p.close(false));
  if (phase === 'form' && st.order) { const o = st.order; st.order = null; api.cancel(f === 'rez' ? o.id : o.orderId).catch(() => {}); }
  st.phase = phase; el.dataset.phase = phase;
  R.toggleAttribute('data-focus', phase === 'pay');
  $$('.pane', el).forEach(p => {
    const on = p.dataset.pane === phase; p.hidden = !on;
    if (on) { p.classList.remove('enter'); void p.offsetWidth; p.classList.add('enter'); }
  });
  renderSteps(f); sync(f);
  window.scrollTo(0, 0);
  if (focus) focus(); else { const h = $('h1', pane(f, phase)); if (h) h.focus({ preventScroll: true }); }
}
let histOK = true, afterPop = null;
function pushPhase(f, phase, replace) {
  if (!histOK) return;
  try { if (replace) history.replaceState({ kwit: f, phase }, ''); else history.pushState({ kwit: f, phase }, ''); } catch (e) { histOK = false; }
}
function leavePay(f, then) {
  let hs = null; try { hs = history.state; } catch (e) {}
  if (histOK && hs && hs.kwit === f && hs.phase === 'pay') { afterPop = then || null; history.back(); }
  else goPhase(f, 'form', then);
}
const canPay = f => (f === 'rez' ? !Object.keys(rezIssues()).length : !Object.keys(wysErrors()).length);
window.addEventListener('popstate', e => {
  const st = e.state, f = FLOWS[(location.hash.match(/^#\/([a-z]+)$/) || [])[1]], then = afterPop;
  afterPop = null;
  if (!f) return;
  const cur = state[f];
  if (st && st.kwit === f && st.phase === 'pay') { if (cur.phase === 'form' && canPay(f)) goPhase(f, 'pay'); }
  else if (cur.phase === 'pay' && !cur.busy) goPhase(f, 'form', then);
  else if (then) then();
});
function editFrom(f, key) {
  const st = state[f];
  if (st.phase === 'done') return;
  const act = () => {
    const el = flowEl(f);
    if (key === 'loc') pickers['rez-loc'].open();
    else if (key === 'from') pickers['wys-from'].open();
    else if (key === 'to') pickers['wys-to'].open();
    else if (key === 'size') $(`input[name="${f}-size"]:checked`, el).focus();
    else if (key === 'time') { const c = $('input[name="rez-dur"]:checked', el); (c || $('[data-act="custom"]', el)).focus(); }
    else if (key === 'rcp') $('#wys-name').focus();
  };
  if (st.phase === 'pay') leavePay(f, act); else act();
}

function luhn(d) { let s = 0, alt = false; for (let i = d.length - 1; i >= 0; i--) { let n = +d[i]; if (alt) { n *= 2; if (n > 9) n -= 9; } s += n; alt = !alt; } return s % 10 === 0; }
function payErrors(f) {
  const p = pane(f, 'pay'), st = state[f], e = {};
  if (st.method === 'saved') return e;
  if (st.method === 'blik') {
    const d = $(`#${f}-blik`, p).value.replace(/\D/g, '');
    if (!d.length) e.blik = 'Wpisz 6-cyfrowy kod BLIK z aplikacji banku.';
    else if (d.length < 6) e.blik = `Kod BLIK ma 6 cyfr, brakuje ${6 - d.length}.`;
  } else {
    const cc = $(`#${f}-cc`, p).value.replace(/\D/g, ''), exp = $(`#${f}-exp`, p).value, cvc = $(`#${f}-cvc`, p).value.replace(/\D/g, '');
    if (!cc.length) e.cc = 'Wpisz numer karty.';
    else if (cc.length < 13) e.cc = 'Numer karty jest za krótki. Zwykle ma 16 cyfr.';
    else if (!luhn(cc)) e.cc = 'Sprawdź numer karty, jedna z cyfr się nie zgadza.';
    const m = /^(\d{2})\/(\d{2})$/.exec(exp);
    if (!exp.length) e.exp = 'Wpisz datę ważności.';
    else if (!m || +m[1] < 1 || +m[1] > 12) e.exp = 'Podaj datę jako MM/RR, np. 08/29.';
    else { const d = new Date(); if (2000 + +m[2] < d.getFullYear() || (2000 + +m[2] === d.getFullYear() && +m[1] < d.getMonth() + 1)) e.exp = 'Ta karta straciła ważność.'; }
    if (cvc.length < 3) e.cvc = 'CVC to 3 cyfry z tyłu karty.';
  }
  return e;
}
function showPayErrors(f, focus) {
  const p = pane(f, 'pay'), e = payErrors(f);
  for (const k of ['blik', 'cc', 'exp', 'cvc']) fieldErr(p, k, $(`#${f}-${k}`, p), e[k]);
  if (focus) { const k = ['blik', 'cc', 'exp', 'cvc'].find(x => e[x]); if (k) { $(`#${f}-${k}`, p).focus(); say(e[k]); } }
  return e;
}
function setBusy(f, on) {
  const st = state[f], btn = $('[data-pay]', pane(f, 'pay'));
  st.busy = on; btn.setAttribute('aria-busy', String(on));
  const lab = $('[data-b="payLabel"]', btn);
  if (on) { lab.__v = undefined; lab.innerHTML = `<span class="spin" aria-hidden="true"></span>`; btn.insertAdjacentHTML('beforeend', '<span data-busy>Łączymy z bankiem…</span>'); lab.style.display = 'inline-flex'; }
  else { const b = $('[data-busy]', btn); if (b) b.remove(); lab.style.display = ''; lab.__v = undefined; sync(f); }
}
async function pay(f) {
  const st = state[f], p = pane(f, 'pay'), alert = $('[data-alert]', p);
  if (st.busy) return;
  alert.hidden = true;
  const e = showPayErrors(f, true);
  if (Object.keys(e).length) return;
  setBusy(f, true); say('Łączymy z bankiem.');
  const blik = $(`#${f}-blik`, p), declined = st.method === 'blik' && blik.value.replace(/\D/g, '') === '000000';
  const payText = st.method === 'saved' ? USER.card : st.method === 'blik' ? 'BLIK' : `Karta •••• ${$(`#${f}-cc`, p).value.replace(/\D/g, '').slice(-4)}`;
  const base = f === 'rez' ? rezVM() : wysVM();
  let oid;
  try {
    if (!st.order) {
      st.order = f === 'rez'
        ? await api.book(base.loc.dbId, base.size, base.w.start, base.w.end)
        : await api.send(base.from.dbId, base.to.dbId, base.size, base.name, `+48${base.phone}`);
    }
    oid = f === 'rez' ? st.order.id : st.order.orderId;
    const paid = await api.pay(oid, declined ? 'FAILURE' : 'SUCCESS');
    if (paid.status !== 'COMPLETED') {
      setBusy(f, false);
      alert.innerHTML = `${ico('alert')}<span><b>Bank odrzucił płatność.</b> Kod mógł wygasnąć. Wygeneruj nowy kod BLIK i spróbuj jeszcze raz. Nic nie pobraliśmy.</span>`;
      alert.hidden = false; blik.focus(); blik.select();
      return;
    }
    st.order = null;
    rememberPay(oid, payText);
    await loadItems();
  } catch (err) {
    setBusy(f, false);
    alert.innerHTML = `${ico('alert')}<span>${esc(err.message || 'Coś poszło nie tak. Spróbuj ponownie.')}</span>`;
    alert.hidden = false;
    return;
  }
  const it = item(`${f === 'rez' ? 'R' : 'W'}-${oid}`) || {};
  st.snap = Object.assign(base, { paidAt: (f === 'rez' ? it.paidAt : it.t && it.t.paid) || now(), payText, code: it.code || '', no: it.no || '', id: it.id || '', locker: it.locker, trk: it.trk || '', dropBy: it.dropBy || now() + DAY });
  if (f === 'rez') st.snap.w = Object.assign({}, st.snap.w, { isNow: false });
  setBusy(f, false);
  pane(f, 'done').innerHTML = f === 'rez' ? rezDoneHTML(st.snap) : wysDoneHTML(st.snap, it);
  fillQR(); updateBadge();
  goPhase(f, 'done');
  { let hs = null; try { hs = history.state; } catch (e) {} if (hs && hs.kwit === f && hs.phase === 'pay') pushPhase(f, 'done', true); }
  say(f === 'rez' ? `Opłacono. Kod dostępu: ${st.snap.code.split('').join(' ')}.` : `Opłacono. Kod nadania: ${st.snap.code.split('').join(' ')}.`);
}

const codeFmt = c => `<span>${c.slice(0, 3)}</span><span>${c.slice(3)}</span>`;
const mapsUrl = l => `https://www.google.com/maps/search/?api=1&query=${l.lat},${l.lon}`;
function stubHTML(label, code, qr, qrLabel) {
  return `<div class="stub">
  <div class="stub-main"><span class="stub-label">${label}</span>
    <strong class="code"><span aria-hidden="true">${codeFmt(code)}</span><span class="sr-only">${code.split('').join(' ')}</span></strong>
    <button type="button" class="btn btn-secondary btn-sm" data-act="copy" data-copy="${code}" data-done="Skopiowano">${ico('copy')}<span>Kopiuj kod</span></button></div>
  <div class="stub-qr" hidden><div class="qr" role="img" aria-label="${qrLabel}" data-qr="${qr}"></div><span class="qr-cap">skan przy automacie</span></div>
</div>`;
}
async function doCopy(a) {
  const ok = await copyText(a.dataset.copy), lab = $('span', a), old = a.dataset.label || lab.textContent;
  a.dataset.label = old; lab.textContent = ok ? a.dataset.done : 'Zaznacz i skopiuj ręcznie'; say(ok ? 'Skopiowano do schowka.' : 'Nie udało się skopiować.');
  clearTimeout(a.__t); a.__t = setTimeout(() => { lab.textContent = old; }, 2200);
}
function rezDoneHTML(v) {
  return `<div class="ok">${ico('check')}</div>
<h1 tabindex="-1">Skrytka czeka na Ciebie</h1>
<p class="lede">Wpisz kod na ekranie automatu albo zeskanuj QR. Kod odbioru znajdziesz w zakładce Moje.</p>
${stubHTML('Kod dostępu', v.code, `KWIT:R:${v.code}:${v.loc.id}:${v.locker}`, 'Kod QR do otwarcia skrytki')}
<ul class="facts">
  <li class="fact">${ico('pin')}<div><b>${esc(v.loc.name)}, skrytka nr ${v.locker} (${v.size})</b><span>${esc(v.loc.addr)}</span></div></li>
  <li class="fact">${ico('clock')}<div><b>Opłacona do: ${when(v.paidUntil)}</b><span>Potrzebujesz więcej czasu? Przedłużysz w zakładce Moje.</span></div></li>
  <li class="fact">${ico('sms')}<div><b>Kod jest też w zakładce Moje</b><span>W Moje otworzysz skrytkę zdalnie i przedłużysz termin.</span></div></li>
</ul>
<div class="done-actions">
  <a class="btn btn-primary" href="${mapsUrl(v.loc)}" target="_blank" rel="noopener">${ico('nav')}Pokaż drogę<span class="sr-only"> (otwiera Mapy Google)</span></a>
  <a class="btn btn-secondary" href="#/moje/${v.id}">${ico('arrow')}Zobacz w Moje</a>
  <button type="button" class="link" data-act="new">${ico('plus')}Nowa rezerwacja</button>
</div>`;
}
function wysDoneHTML(v, it) {
  return `<div class="ok">${ico('check')}</div>
<h1 tabindex="-1">Opłacone. Teraz nadaj paczkę</h1>
<p class="lede">Otwórz skrytkę nadawczą tym kodem albo skanem QR i włóż paczkę. Resztą zajmiemy się my.</p>
${stubHTML('Kod nadania', v.code, `KWIT:W:${v.code}:${v.from.id}:${esc(v.trk)}`, 'Kod QR do nadania paczki')}
<ul class="facts">
  <li class="fact">${ico('pin')}<div><b>Nadajesz: ${esc(v.from.name)}</b><span>${esc(v.from.addr)}</span></div></li>
  <li class="fact">${ico('clock')}<div><b>Nadaj do ${when(v.dropBy)}</b><span>Do tego czasu działa kod nadania. Paczka dotrze ${v.eta.text}.</span></div></li>
  <li class="fact">${ico('user')}<div><b>${esc(v.name)} dostanie SMS z kodem odbioru</b><span>+48 ${phoneFmt(v.phone)} · odbiór: ${esc(v.to.name)}</span></div></li>
</ul>
<div class="block"><h2 class="block-t">Śledzenie przesyłki</h2>
  <div class="trk"><span class="trk-no"><span class="sr-only">Numer przesyłki: </span>${esc(v.trk)}</span><button type="button" class="btn btn-secondary btn-sm" data-act="copy" data-copy="${esc(v.trk)}" data-done="Skopiowano">${ico('copy')}<span>Kopiuj numer</span></button></div>
  <div class="block-gap">${trackHTML(it)}</div>
</div>
<div class="done-actions">
  <a class="btn btn-primary" href="${mapsUrl(v.from)}" target="_blank" rel="noopener">${ico('nav')}Pokaż drogę<span class="sr-only"> do skrytki nadawczej (otwiera Mapy Google)</span></a>
  <a class="btn btn-secondary" href="#/moje/${v.id}">${ico('arrow')}Śledź w Moje</a>
  <button type="button" class="link" data-act="new">${ico('plus')}Nadaj kolejną paczkę</button>
</div>`;
}
function resetFlow(f, keep) {
  const st = state[f], p = pane(f, 'pay');
  st.snap = null; st.busy = false;
  $$('input[type="text"],input[type="tel"]', p).forEach(i => { i.value = ''; i.removeAttribute('aria-invalid'); });
  $$('[data-err]', p).forEach(x => setErr(x, ''));
  $('[data-alert]', p).hidden = true;
  if (f === 'rez') Object.assign(st, { start: null, mode: 'dur', dur: 180, end: null, custom: false });
  else {
    if (!keep) Object.assign(st, { to: null, name: '', phone: '', armed: 'to' });
    st.tried = false; $('#wys-name').value = st.name; $('#wys-phone').value = phoneFmt(st.phone);
    $$('[data-err]', pane(f, 'form')).forEach(x => setErr(x, '')); $$('[aria-invalid]', pane(f, 'form')).forEach(i => i.removeAttribute('aria-invalid'));
  }
  goPhase(f, 'form');
}

function wire(f) {
  const el = flowEl(f), st = state[f], form = pane(f, 'form'), payP = pane(f, 'pay');

  el.addEventListener('click', e => {
    const fix = e.target.closest('[data-fix]');
    if (fix) { const slot = fix.closest('[data-err]'); const fx = slot.__fixes[+fix.dataset.fix]; if (fx) { fx.run(); sync(f); const c = $('[data-act="custom"]', el); if (c && D.activeElement === D.body) c.focus(); say('Termin poprawiony.'); } return; }
    const ed = e.target.closest('[data-edit]');
    if (ed) { editFrom(f, ed.dataset.edit); return; }
    const a = e.target.closest('[data-act]'); if (!a) return;
    const act = a.dataset.act;
    if (act === 'back') leavePay(f);
    else if (act === 'new') resetFlow(f);
    else if (act === 'custom') { st.custom = !st.custom; sync(f); if (st.custom) $('[data-w="sd"]', el).focus(); }
    else if (act === 'swap') { [st.from, st.to] = [st.to, st.from]; st.armed = st.from && !st.to ? 'to' : !st.from ? 'from' : st.armed; a.classList.toggle('is-flipped'); sync(f); say(`Zamieniono. Skąd: ${st.from ? L[st.from].name : 'nie wybrano'}. Dokąd: ${st.to ? L[st.to].name : 'nie wybrano'}.`); }
    else if (act === 'copy') doCopy(a);
  });

  form.addEventListener('change', e => {
    const t = e.target;
    if (t.name === `${f}-size`) { st.size = t.value; sync(f); say(`Rozmiar ${t.value}. Do zapłaty ${fmt((st.snap || (f === 'rez' ? rezVM() : wysVM())).total)}.`); }
    else if (t.name === 'rez-dur') { st.mode = 'dur'; st.dur = +t.value; sync(f); say(`Do ${when(rezWindow().end)}. Do zapłaty ${fmt(rezVM().total)}.`); }
    else if (t.dataset.w) {
      const w = rezWindow(), box = $('#rez-custom'), val = k => $(`[data-w="${k}"]`, box).value;
      if (t.dataset.w === 'sd' || t.dataset.w === 'st') {
        const day = +val('sd'), tv = val('st');
        let start;
        if (t.dataset.w === 'sd' && day > 0 && tv === 'now') start = atDay(day, Math.ceil(mod(now()) / 30) * 30 % 1440);
        else if (tv === 'now') start = day === 0 ? null : atDay(day, Math.ceil(mod(now()) / 30) * 30 % 1440);
        else start = atDay(day, +tv);
        if (start !== null && start <= now()) start = null;
        st.start = start;
        if (st.mode === 'end') st.end = (start ?? now()) + w.min * MIN;
      } else {
        const start = w.start; let end = atDay(+val('ed'), +val('et'));
        if (end < start + 30 * MIN) end = start + Math.ceil((30 + (mod(start) % 30 ? 30 - mod(start) % 30 : 0)) / 30) * 30 * MIN;
        st.mode = 'end'; st.end = end;
      }
      sync(f); say(`Od ${rezWindow().isNow ? 'teraz' : when(rezWindow().start)} do ${when(rezWindow().end)}. Do zapłaty ${fmt(rezVM().total)}.`);
    }
  });

  form.addEventListener('submit', e => {
    e.preventDefault();
    if (f === 'rez') {
      const iss = rezIssues();
      if (iss.size) { $(`input[name="rez-size"]:checked`, form).focus(); say(iss.size.msg); return; }
      if (iss.time) { const c = $('.btn-fix', form) || $('[data-act="custom"]', form); c.focus(); c.scrollIntoView({ block: 'center' }); say(iss.time.msg); return; }
    } else {
      st.tried = true;
      if (Object.keys(showWysErrors(true)).length) return;
    }
    goPhase(f, 'pay', () => { const fine = MQ_WIDE.matches && MQ_FINE.matches; (fine && st.method === 'blik' ? $(`#${f}-blik`) : fine && st.method === 'saved' ? $('[data-pay]', payP) : $('h1', payP)).focus({ preventScroll: true }); });
    pushPhase(f, 'pay');
  });

  if (f === 'wys') {
    const name = $('#wys-name'), phone = $('#wys-phone');
    name.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); phone.focus(); } });
    name.addEventListener('input', () => { st.name = name.value; if (name.hasAttribute('aria-invalid') || st.tried) fieldErr(form, 'name', name, wysErrors().name); syncWys(); });
    name.addEventListener('blur', () => { name.value = st.name = name.value.trim().replace(/\s+/g, ' '); if (st.name || st.tried) fieldErr(form, 'name', name, wysErrors().name); syncWys(); });
    phone.addEventListener('input', () => { st.phone = regroup(phone, phoneDigits, phoneFmt); if (phone.hasAttribute('aria-invalid') || st.tried) fieldErr(form, 'phone', phone, wysErrors().phone); syncWys(); });
    phone.addEventListener('blur', () => { if (st.phone || st.tried) fieldErr(form, 'phone', phone, wysErrors().phone); });
  }

  payP.addEventListener('change', e => {
    if (e.target.name !== `${f}-method`) return;
    st.method = e.target.value;
    $$('.mpanel', payP).forEach(m => { m.hidden = m.dataset.m !== st.method; });
    $('[data-alert]', payP).hidden = true;
  });
  payP.addEventListener('input', e => {
    const t = e.target, id = t.id.replace(`${f}-`, '');
    if (id === 'blik') regroup(t, v => v.replace(/\D/g, '').slice(0, 6), d => d.replace(/(\d{3})(?=\d)/, '$1 '));
    else if (id === 'cc') regroup(t, v => v.replace(/\D/g, '').slice(0, 19), d => d.replace(/(\d{4})(?=\d)/g, '$1 '));
    else if (id === 'exp') { const back = e.inputType && e.inputType.startsWith('delete'); regroup(t, v => v.replace(/\D/g, '').slice(0, 4), d => (d.length > 2 || (d.length === 2 && !back) ? `${d.slice(0, 2)}/${d.slice(2)}` : d)); }
    else if (id === 'cvc') t.value = t.value.replace(/\D/g, '').slice(0, 4);
    else return;
    if (t.hasAttribute('aria-invalid')) fieldErr(payP, id, t, payErrors(f)[id]);
    $('[data-alert]', payP).hidden = true;
  });
  payP.addEventListener('submit', e => { e.preventDefault(); pay(f); });

}

const OFM = 'https://tiles.openfreemap.org';
const POLAND = [[14.05, 48.95], [24.2, 54.95]];
const PL_AREA = { type: 'Polygon', coordinates: [[[14.1, 53.95], [14.3, 52.9], [14.6, 52.55], [14.7, 51.6], [15.0, 51.05], [16.4, 50.6], [16.9, 50.3], [17.7, 50.05], [18.6, 49.85], [19.5, 49.4], [22.6, 49.05], [22.9, 49.6], [24.1, 50.6], [23.6, 51.6], [23.2, 52.25], [23.9, 52.7], [23.5, 54.2], [22.8, 54.4], [19.6, 54.45], [18.6, 54.8], [16.2, 54.6], [14.1, 53.95]]] };
const MAP_HEX = {
  light: { land: '#eff0f2', water: '#dadee3', road: '#fdfdfe', roadFar: '#fafafb', rail: '#acaeb0', border: '#c6c7ca', label: '#7c7d80', label2: '#9d9ea1', halo: '#eff0f2', route: '#1d1f23', routeCase: '#fdfdfe' },
  dark: { land: '#0e0f11', water: '#050709', road: '#212224', roadFar: '#1d1e20', rail: '#3c3d3f', border: '#2d2e30', label: '#858689', label2: '#5a5b5d', halo: '#0e0f11', route: '#e6e8eb', routeCase: '#0d0e10' }
};
const geo = { state: 'idle', pos: null, msg: '', near: null };
const pinMk = {};
const mapParked = D.createElement('div');
let mapMarkBoxes = [], mapLabelHide = '', map = null, mapEl = null, mapHost = null, mapSig = '', mapHotId = null, mapPrev = null, mapTiles = false, mapLibTimer = 0, mapRaf = 0, meMk = null, clSig = null, clMk = [], mapSpread = null;
const nearest = n => (geo.pos ? (geo.near ? geo.near.map(id => L[id]).filter(Boolean) : LOCS.slice().sort((a, b) => km(geo.pos, a) - km(geo.pos, b))).slice(0, n) : []);

function mapColors() {
  const cs = getComputedStyle(R), fb = MAP_HEX[R.dataset.theme === 'dark' ? 'dark' : 'light'], out = {};
  let cx = null;
  try { const cv = D.createElement('canvas'); cv.width = cv.height = 1; cx = cv.getContext('2d', { willReadFrequently: true }); } catch (e) {}
  for (const k of Object.keys(fb)) {
    const v = cs.getPropertyValue(`--map-${k.replace(/[A-Z0-9]/g, m => `-${m.toLowerCase()}`)}`).trim();
    let rgb = '';
    if (cx && v) {
      cx.fillStyle = '#010203'; cx.fillStyle = v;
      if (cx.fillStyle !== '#010203') { cx.clearRect(0, 0, 1, 1); cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; if (d[3] === 255) rgb = `rgb(${d[0]},${d[1]},${d[2]})`; }
    }
    out[k] = rgb || fb[k];
  }
  return out;
}
function mapCtx() {
  const f = state.route === 'wys' ? 'wys' : 'rez', s = state[f], v = s.snap, ro = s.phase !== 'form';
  if (f === 'rez') return { f, ro, size: v ? v.size : s.size, armed: 'loc', ends: [{ k: 'loc', id: v ? v.loc.id : s.loc, tag: '' }] };
  return { f, ro, size: v ? v.size : s.size, armed: s.armed, ends: [{ k: 'from', id: v ? v.from.id : s.from, tag: 'Skąd' }, { k: 'to', id: v ? v.to.id : s.to, tag: 'Dokąd' }] };
}
const mapSigOf = c => [c.f, ...c.ends.map(e => e.id || '-')].join('|');
function routeGeo() {
  const c = mapCtx(), a = c.f === 'wys' && c.ends[0].id ? L[c.ends[0].id] : null, b = a && c.ends[1].id ? L[c.ends[1].id] : null, lib = window.maplibregl;
  if (!b || !lib) return { geo: { type: 'FeatureCollection', features: [] }, mid: null };
  const M = lib.MercatorCoordinate, p = M.fromLngLat([a.lon, a.lat]), q = M.fromLngLat([b.lon, b.lat]);
  const dx = q.x - p.x, dy = q.y - p.y, sg = dx >= 0 ? 1 : -1, cx = (p.x + q.x) / 2 + dy * 0.18 * sg, cy = (p.y + q.y) / 2 - dx * 0.18 * sg, pts = [];
  let mid = null;
  for (let i = 0; i <= 48; i++) {
    const t = i / 48, u = 1 - t, ll = new M(u * u * p.x + 2 * u * t * cx + t * t * q.x, u * u * p.y + 2 * u * t * cy + t * t * q.y, 0).toLngLat();
    pts.push([ll.lng, ll.lat]); if (i === 24) mid = [ll.lng, ll.lat];
  }
  return { geo: { type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: pts } }, mid, a, b };
}
function mapStyle() {
  const c = mapColors();
  const zl = (...a) => ['interpolate', ['linear'], ['zoom'], ...a];
  const zw = st => ['interpolate', ['exponential', 1.5], ['zoom'], ...st];
  const cls = (...n) => ['match', ['get', 'class'], n, true, false];
  const isLine = ['match', ['geometry-type'], ['LineString', 'MultiLineString'], true, false];
  const isPoly = ['match', ['geometry-type'], ['Polygon', 'MultiPolygon'], true, false];
  const noTun = ['!=', ['get', 'brunnel'], 'tunnel'];
  const name = ['coalesce', ['get', 'name:pl'], ['get', 'name']];
  const round = { 'line-cap': 'round', 'line-join': 'round' };
  const lay = (id, type, sl, o) => Object.assign({ id, type, source: 'omt', 'source-layer': sl }, o);
  const txt = (id, sl, o, layout, paint) => lay(id, 'symbol', sl, Object.assign({
    layout: Object.assign({ 'text-field': name, 'text-font': ['Noto Sans Regular'], 'text-size': 12, 'text-max-width': 8, 'text-padding': 12 }, layout),
    paint: Object.assign({ 'text-color': c.label, 'text-halo-color': c.halo, 'text-halo-width': 1.2 }, paint)
  }, o));
  const road = (id, cl, mz, w) => lay(id, 'line', 'transportation', { filter: ['all', isLine, cls(...cl), noTun], minzoom: mz, layout: round, paint: { 'line-color': zl(9, c.roadFar, 11.5, c.road), 'line-width': zw(w) } });
  return {
    version: 8,
    glyphs: `${OFM}/fonts/{fontstack}/{range}.pbf`,
    sources: { omt: { type: 'vector', url: `${OFM}/planet` }, route: { type: 'geojson', data: routeGeo().geo } },
    layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': c.land } },
      lay('water', 'fill', 'water', { filter: ['all', isPoly, noTun, ['!', cls('pond', 'swimming_pool')]], paint: { 'fill-color': c.water } }),
      lay('runway', 'line', 'aeroway', { filter: ['all', isLine, cls('runway', 'taxiway')], minzoom: 11, layout: round, paint: { 'line-color': c.road, 'line-width': zw([11, 1, 14, 4, 16, 12]) } }),
      lay('river', 'line', 'waterway', { filter: ['all', isLine, cls('river'), noTun], minzoom: 9, layout: round, paint: { 'line-color': c.water, 'line-width': zw([9, 0.6, 13, 2, 16, 5]) } }),
      road('road-1', ['primary'], 12, [12, 1, 14, 1.5, 16, 2]),
      road('road-0', ['motorway', 'trunk'], 5, [5, 0.75, 9, 1, 12, 1.5, 16, 2.5]),
      lay('rail', 'line', 'transportation', { filter: ['all', isLine, cls('rail'), ['!', ['has', 'service']], noTun], minzoom: 6, paint: { 'line-color': c.rail, 'line-width': zw([6, 0.75, 11, 1, 16, 1.25]), 'line-opacity': zl(12.5, 1, 15, 0.5) } }),
      lay('border', 'line', 'boundary', { filter: ['all', ['==', ['get', 'admin_level'], 2], ['!=', ['get', 'maritime'], 1]], paint: { 'line-color': c.border, 'line-width': zw([3, 0.6, 8, 1]) } }),
      { id: 'route-case', type: 'line', source: 'route', layout: round, paint: { 'line-color': c.routeCase, 'line-width': 6, 'line-opacity': 0.9 } },
      { id: 'route', type: 'line', source: 'route', layout: round, paint: { 'line-color': c.route, 'line-width': 2 } },
      txt('city-far', 'place', { filter: ['all', cls('city'), ['within', PL_AREA], ['!', ['in', ['get', 'name'], ['literal', CITIES]]]], minzoom: 4, maxzoom: 10 }, { 'text-size': 11, 'symbol-sort-key': ['get', 'rank'] }, {}),
      txt('city', 'place', { filter: ['all', cls('city'), ['within', PL_AREA]], minzoom: 10, maxzoom: 13.5 }, { 'text-size': zl(10, 11, 13, 12), 'text-anchor': 'top', 'text-offset': [0, 1.6] }, {})
    ]
  };
}

function mapBuild() {
  if (mapEl) return;
  mapEl = D.createElement('div'); mapEl.className = 'map'; mapEl.id = 'map';
  mapEl.setAttribute('role', 'group'); mapEl.setAttribute('aria-label', 'Mapa skrytek. Te same skrytki wybierzesz z listy.');
  mapEl.innerHTML = `<div class="map-gl"></div>
<div class="map-fallback" data-m="fallback" hidden></div>
<div class="map-ends" data-m="ends" role="group" aria-label="Kliknięcie w skrytkę na mapie ustawia" hidden><button type="button" data-end="from">Skąd</button><button type="button" data-end="to">Dokąd</button></div>
<p class="map-note" data-m="note" role="status" hidden></p>
<div class="map-card" data-m="card" hidden></div>
<div class="map-ctl"><button type="button" class="map-btn" data-near aria-pressed="false" aria-label="Blisko mnie: pokaż najbliższe skrytki">${ico('locate')}</button><div class="map-zoom"><button type="button" class="map-btn" data-map="in" aria-label="Przybliż mapę">${ico('plus')}</button><button type="button" class="map-btn" data-map="out" aria-label="Oddal mapę">${ico('minus')}</button></div></div>
<p class="map-attr"><a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">© OpenMapTiles</a> Dane: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a></p>`;
  mapEl.addEventListener('click', e => {
    const b = e.target.closest('[data-map],[data-end]'); if (!b) return;
    if (b.dataset.end) { state.wys.armed = b.dataset.end; mapRefresh(); say(`Kliknięcie w skrytkę na mapie ustawi: ${b.dataset.end === 'from' ? 'skąd' : 'dokąd'}.`); return; }
    const a = b.dataset.map;
    if (a === 'in') { if (map) map.zoomIn(); }
    else if (a === 'out') { if (map) map.zoomOut(); }
    else if (a === 'retry') mapRetry();
    else if (a === 'choose') mapPick(mapPrev, true);
  });
}
function mapFallback(kind) {
  const el = $('[data-m="fallback"]', mapEl);
  mapEl.classList.toggle('is-off', !!kind);
  el.hidden = !kind;
  el.innerHTML = !kind ? '' : kind === 'wait' ? '<span class="spin" aria-hidden="true"></span><p>Wczytujemy mapę…</p>'
    : `${ico('mapoff')}<b>${kind === 'nogl' ? 'Ta przeglądarka nie wyświetli mapy' : 'Mapa się nie wczytała'}</b><p>Skrytkę wybierzesz z listy. Rezerwacja i wysyłka działają bez mapy.</p>${kind === 'fail' ? '<button type="button" class="btn btn-secondary btn-sm" data-map="retry">Spróbuj ponownie</button>' : ''}`;
}
function mapRetry() {
  mapFallback('wait'); mapLibReady();
}
function mapLibReady() { if (mapEl && !map) mapInit(); }
function mapInit() {
  if (map || !mapEl) return;
  const lib = window.maplibregl;
  clearTimeout(mapLibTimer);
  if (!lib) {
    if (window.__mapLib === 'fail') { mapFallback('fail'); return; }
    mapFallback('wait');
    mapLibTimer = setTimeout(() => { if (!map && !window.maplibregl) mapFallback('fail'); }, 12000);
    return;
  }
  try {
    map = new lib.Map({ container: $('.map-gl', mapEl), style: mapStyle(), bounds: POLAND, minZoom: 4, maxZoom: 17, maxBounds: [[3, 43], [35, 60]], attributionControl: false, dragRotate: false, pitchWithRotate: false, touchPitch: false, fadeDuration: 120 });
  } catch (e) { map = null; mapFallback('nogl'); return; }
  mapFallback(null);
  mapEl.kwitProject = (lon, lat) => map.project([lon, lat]);
  mapEl.kwitLabels = () => mapLabels();
  map.touchZoomRotate.disableRotation(); map.keyboard.disableRotation();
  map.getCanvas().setAttribute('aria-label', 'Mapa skrytek. Strzałki przesuwają mapę, plus i minus zmieniają powiększenie.');
  for (const l of LOCS) {
    const el = D.createElement('div'); el.className = 'mk';
    el.innerHTML = `<div class="pin" data-id="${l.id}"><i class="pin-dot"></i><b class="pin-g"></b></div>`;
    el.dataset.lon = l.lon; el.dataset.lat = l.lat;
    const m = pinMk[l.id] = { l, el, pin: el.firstChild, g: '', keep: false, x: 0, y: 0 };
    m.mk = new lib.Marker({ element: el }).setLngLat([l.lon, l.lat]).addTo(map);
    mapInert(el); pinEvents(m.pin, l.id);
  }
  map.on('click', () => { if (mapPrev) mapCard(null); mapNote(''); });
  map.on('movestart', e => { if (mapSpread && e && e.originalEvent) { mapSpread = null; recluster(); } });
  map.on('move', () => { if (!mapRaf) mapRaf = requestAnimationFrame(() => { mapRaf = 0; recluster(); }); });
  map.on('moveend', () => { delete mapEl.dataset.moving; recluster(); mapDeclutter(); });
  map.on('idle', mapDeclutter);
  map.on('movestart', () => { mapEl.dataset.moving = '1'; });
  map.on('load', mapRoute);
  const noTiles = () => { if (map && !mapTiles) mapNote('Podkład mapy się nie wczytał. Skrytki są na swoich miejscach, a lista działa jak zwykle.', 'tiles'); };
  let tileErr = 0;
  map.on('error', e => { if (e && (e.sourceId === 'omt' || e.tile) && ++tileErr === 2) noTiles(); });
  map.on('data', e => { if (!mapTiles && e.dataType === 'source' && e.sourceId === 'omt' && e.tile) { mapTiles = true; const n = $('[data-m="note"]', mapEl); if (n.dataset.kind === 'tiles') mapNote(''); } });
  setTimeout(noTiles, 7000);
  if (window.ResizeObserver) new ResizeObserver(() => { if (mapHost) { map.resize(); recluster(); } }).observe($('.map-gl', mapEl));
  new MutationObserver(() => { mapLabelHide = ''; map.setStyle(mapStyle()); }).observe(R, { attributes: true, attributeFilter: ['data-theme'] });
  mapSetPad(); mapSig = ''; mapRefresh(); mapMe();
}
function mapInert(el) { el.setAttribute('aria-hidden', 'true'); el.removeAttribute('role'); el.removeAttribute('aria-label'); el.removeAttribute('tabindex'); }
function pinEvents(pin, id) {
  let down = null;
  pin.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  pin.addEventListener('click', e => {
    e.stopPropagation();
    if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    mapPinClick(id);
  });
  pin.addEventListener('pointerenter', e => { if (e.pointerType !== 'mouse' || mapCtx().ro) return; mapHot(id); mapPeek(id); const pk = openPicker(); if (pk) pk.activate(id); });
  pin.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && mapHotId === id) { mapHot(null); mapPeek(null); } });
}
function mapSetPad() {
  if (!map) return;
  map.setPadding(mapEl.classList.contains('map--sheet') ? { top: 40, bottom: 24, left: 0, right: 0 } : { top: 16, bottom: 40, left: 48, right: MQ_OVER.matches ? 392 : 0 });
}
function mapPlace(focusId) {
  const pk = openPicker(), flow = state.route === 'rez' || state.route === 'wys';
  const host = pk && !MQ_DROP.matches ? pk.slot : MQ_WIDE.matches && flow ? $('#map-col') : null;
  if (host === mapHost) return;
  mapHost = host;
  if (!host) { if (mapEl) mapParked.appendChild(mapEl); return; }
  mapBuild();
  mapEl.classList.toggle('map--sheet', host.id !== 'map-col');
  host.appendChild(mapEl);
  if (!map) { mapInit(); if (!map) return; }
  map.resize(); mapSetPad(); mapCard(null); mapNote('');
  const fc = mapCtx(), both = fc.f === 'wys' && fc.ends.every(e => e.id);
  if (focusId && !both) { map.jumpTo({ center: [L[focusId].lon, L[focusId].lat], zoom: 14.6 }); mapSig = mapSigOf(fc); } else mapSig = '';
  mapRefresh();
}
function mapPins() {
  const c = mapCtx(), by = {};
  c.ends.forEach(e => { if (e.id) by[e.id] = e; });
  for (const l of LOCS) {
    const m = pinMk[l.id], e = by[l.id], n = l.free[c.size], on = !!e, prev = mapPrev === l.id, hot = mapHotId === l.id;
    const end = c.f === 'wys' && e ? (e.k === 'from' ? 'a' : 'b') : '';
    m.pin.className = `pin${n === 0 ? ' is-out' : ''}${on ? ' is-sel' : ''}${end ? ` is-end is-${end}` : ''}${prev ? ' is-prev' : ''}${hot ? ' is-hot' : ''}${c.ro && !on ? ' is-dim' : ''}`;
    const g = end.toUpperCase();
    if (m.g !== g) { m.g = g; m.pin.lastChild.textContent = g; }
    m.el.style.zIndex = prev ? 6 : on ? 5 : hot ? 4 : 1;
    const route = c.f === 'wys' && c.ends.every(x => x.id);
    m.on = on; m.hot = hot; m.keep = prev || (!!end && route); m.rank = prev ? 3 : end && route ? 2 : 0; m.end = !!end && route;
  }
  return c;
}
function mapRoute() {
  if (!map) return;
  const src = map.getSource('route');
  if (src) src.setData(routeGeo().geo);
}
function mapCamera(c, animate) {
  const ids = c.ends.map(e => e.id).filter(Boolean);
  if (c.f === 'wys' && ids.length === 2) {
    const a = L[ids[0]], b = L[ids[1]];
    map.fitBounds([[Math.min(a.lon, b.lon), Math.min(a.lat, b.lat)], [Math.max(a.lon, b.lon), Math.max(a.lat, b.lat)]], { padding: { top: 88, bottom: 88, left: 72, right: 72 }, maxZoom: 14.5, animate, duration: 800 });
  } else if (c.f === 'rez' && ids.length) {
    const l = L[ids[0]], z = map.getZoom(), ct = map.getCenter(), far = km({ lat: ct.lat, lon: ct.lng }, l) > 6;
    const q = map.project([l.lon, l.lat]);
    if (animate && z >= 11 && q.x > 40 && q.y > 40 && q.x < mapEl.clientWidth - 40 && q.y < mapEl.clientHeight - 40 && !mapBlocks().some(b => q.x > b.l && q.x < b.r && q.y > b.t && q.y < b.b)) return;
    map[!animate ? 'jumpTo' : far ? 'flyTo' : 'easeTo']({ center: [l.lon, l.lat], zoom: z >= 13.5 && z <= 16.5 ? z : 15, duration: far ? 900 : 450 });
  } else map.fitBounds(POLAND, { padding: { top: 56, bottom: 32, left: 40, right: 32 }, animate, duration: 800 });
}
function mapBlocks() {
  const mr = mapEl.getBoundingClientRect(), out = [];
  const add = r => { if (r && r.width && r.height && r.right > mr.left && r.left < mr.right && r.bottom > mr.top && r.top < mr.bottom) out.push({ l: r.left - mr.left - 8, t: r.top - mr.top - 8, r: r.right - mr.left + 8, b: r.bottom - mr.top + 8 }); };
  for (const el of mapEl.querySelectorAll('.map-ctl,.map-ends,.map-attr,.map-note,.map-card')) if (!el.hidden && el.offsetParent) add(el.getBoundingClientRect());
  if (!mapEl.classList.contains('map--sheet')) { const t = $('.side .ticket'); if (t && t.offsetParent && getComputedStyle(t.closest('.side')).position === 'fixed') add(t.getBoundingClientRect()); }
  return out;
}
function clusterOpen(ids) {
  const ls = ids.map(id => L[id]), b = [[Math.min(...ls.map(l => l.lon)), Math.min(...ls.map(l => l.lat))], [Math.max(...ls.map(l => l.lon)), Math.max(...ls.map(l => l.lat))]];
  const pad = { top: 72, bottom: 72, left: 72, right: 72 }, dur = MQ_CALM.matches ? 0 : 650, max = map.getMaxZoom();
  const cam = map.cameraForBounds(b, { padding: pad, maxZoom: max });
  if (!cam || (cam.zoom >= max - 0.05 && map.getZoom() >= max - 0.5)) {
    mapSpread = { ids: new Set(ids), c: [ls.reduce((s, l) => s + l.lon, 0) / ls.length, ls.reduce((s, l) => s + l.lat, 0) / ls.length] };
    map.easeTo({ center: mapSpread.c, zoom: max, duration: dur });
    recluster();
    return;
  }
  mapSpread = null;
  map.fitBounds(b, { padding: pad, maxZoom: max, duration: dur });
}
function mapRefresh() {
  if (!map || !mapHost) return;
  const c = mapPins(), ends = $('[data-m="ends"]', mapEl);
  mapEl.classList.toggle('is-ro', c.ro);
  ends.hidden = c.f !== 'wys' || c.ro;
  $$('[data-end]', ends).forEach(b => { b.setAttribute('aria-pressed', String(b.dataset.end === c.armed)); });
  mapRoute();
  const sig = mapSigOf(c);
  if (sig !== mapSig) { const first = !mapSig; mapSig = sig; mapCamera(c, !first); }
  recluster();
}
function recluster() {
  if (!map || !mapHost) return;
  const W = mapEl.clientWidth, H = mapEl.clientHeight, blocks = mapBlocks(), GAP = 8, EDGE = 4;
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const hit = (ax, ay, ar, bx, by, br) => Math.abs(ax - bx) < ar + br + GAP && Math.abs(ay - by) < ar + br + GAP;
  const reach = (ang, need) => need / Math.max(Math.abs(Math.cos(ang)), Math.abs(Math.sin(ang)));
  const rad = n => (n < 2 ? 10 : n < 10 ? 16 : n < 50 ? 20 : 24);
  const under = (x, y, r) => blocks.find(b => x + r > b.l && x - r < b.r && y + r > b.t && y - r < b.b);
  const inside = (x, y, r) => x - r >= EDGE && y - r >= EDGE && x + r <= W - EDGE && y + r <= H - EDGE;
  const free = (x, y, r) => inside(x, y, r) && !under(x, y, r);
  const clamp = (q, r) => { q.x = Math.min(W - r - EDGE, Math.max(r + EDGE, q.x)); q.y = Math.min(H - r - EDGE, Math.max(r + EDGE, q.y)); return q; };
  const pushOut = (q, r) => {
    for (let k = 0; k < 4; k++) {
      const b = under(q.x, q.y, r); if (!b) return q;
      const opts = [[b.l - r - 1 - q.x, 0], [b.r + r + 1 - q.x, 0], [0, b.t - r - 1 - q.y], [0, b.b + r + 1 - q.y]].filter(([dx, dy]) => inside(q.x + dx, q.y + dy, r)).sort((u, v) => Math.hypot(...u) - Math.hypot(...v));
      if (!opts.length || Math.hypot(...opts[0]) > 64) return null;
      q.x += opts[0][0]; q.y += opts[0][1];
    }
    return under(q.x, q.y, r) ? null : q;
  };
  const kept = [], pts = [], hiddenIds = [];
  let inView = 0;
  for (const l of LOCS) {
    const m = pinMk[l.id], p = map.project([l.lon, l.lat]);
    m.x = p.x; m.y = p.y; m.show = false; m.dx = 0; m.dy = 0;
    const iv = p.x >= 0 && p.y >= 0 && p.x <= W && p.y <= H;
    if (iv) inView++;
    if (mapSpread && mapSpread.ids.has(l.id)) { m.spread = true; continue; }
    m.spread = false;
    if (!iv) continue;
    if (m.keep) kept.push({ m, x: p.x, y: p.y, r: 12, rank: m.rank, end: m.end });
    else {
      const q = clamp({ x: p.x, y: p.y }, 10), ok = pushOut(q, 10);
      if (ok) pts.push({ ms: [m], x: ok.x, y: ok.y }); else hiddenIds.push(l.id);
    }
  }
  if (mapSpread) {
    const ms = LOCS.map(l => pinMk[l.id]).filter(m => m.spread), c = map.project(mapSpread.c), r = 24 + ms.length * 4;
    ms.forEach((m, i) => { const a2 = -Math.PI / 2 + i * 2 * Math.PI / ms.length; kept.push({ m, x: c.x + r * Math.cos(a2), y: c.y + r * Math.sin(a2), r: 10, rank: 0.5 }); });
  }
  if (geo.pos && meMk) { const q = map.project([geo.pos.lon, geo.pos.lat]); if (q.x >= 0 && q.y >= 0 && q.x <= W && q.y <= H) kept.push({ me: q, x: q.x, y: q.y, r: 12, rank: -1 }); }
  const ends = kept.filter(k => k.end);
  let lineOff = false;
  if (ends.length === 2 && hit(ends[0].x, ends[0].y, 12, ends[1].x, ends[1].y, 12)) {
    lineOff = true;
    for (const k of ends) { kept.splice(kept.indexOf(k), 1); const q = clamp({ x: k.x, y: k.y }, 10), ok = pushOut(q, 10); if (ok) pts.push({ ms: [k.m], x: ok.x, y: ok.y }); else hiddenIds.push(k.m.l.id); }
  }
  for (const id of ['route', 'route-case']) if (map.getLayer(id) && (map.getLayoutProperty(id, 'visibility') === 'none') !== lineOff) map.setLayoutProperty(id, 'visibility', lineOff ? 'none' : 'visible');
  kept.sort((a2, b2) => b2.rank - a2.rank);
  for (const k of kept) { const q = clamp({ x: k.x, y: k.y }, k.r), ok = pushOut(q, k.r); if (ok) { k.x = ok.x; k.y = ok.y; } }
  for (let i = 1; i < kept.length; i++) for (let j = 0; j < i; j++) {
    const k = kept[i], o = kept[j];
    if (hit(k.x, k.y, k.r, o.x, o.y, o.r)) { const ang = k.x === o.x && k.y === o.y ? -Math.PI / 4 : Math.atan2(k.y - o.y, k.x - o.x), d = reach(ang, k.r + o.r + GAP + 1); k.x = o.x + Math.cos(ang) * d; k.y = o.y + Math.sin(ang) * d; }
  }
  pts.sort((u, v) => (v.ms[0].l.top || 0) - (u.ms[0].l.top || 0));
  const join = jr => {
    const out = [], used = new Set();
    for (const a2 of pts) {
      if (used.has(a2)) continue;
      used.add(a2); const g = [a2];
      for (const b2 of pts) if (!used.has(b2) && dist(a2, b2) < jr) { used.add(b2); g.push(b2); }
      out.push({ ms: g.flatMap(x => x.ms), cx: g.reduce((t, x) => t + x.x, 0) / g.length, cy: g.reduce((t, x) => t + x.y, 0) / g.length, sat: null });
    }
    return out;
  };
  let gs = join(2 * rad(2) + GAP);
  for (let k = 0; k < 3; k++) { const jr = 2 * Math.max(rad(2), ...gs.map(g => rad(g.ms.length))) + GAP; const next = join(jr); if (next.length === gs.length) break; gs = next; }
  const place = g => {
    const r = rad(g.ms.length);
    if (g.sat) {
      const k = g.sat, d = Math.hypot(g.cx - k.x, g.cy - k.y), base = d ? Math.atan2(g.cy - k.y, g.cx - k.x) : -Math.PI / 4, need0 = r + k.r + GAP + 1;
      for (let t = 0; t < 12; t++) {
        const ang = base + (t % 2 ? 1 : -1) * Math.ceil(t / 2) * Math.PI / 6, need = reach(ang, need0), x = k.x + Math.cos(ang) * need, y = k.y + Math.sin(ang) * need;
        if (free(x, y, r) && !kept.some(o => o !== k && hit(o.x, o.y, o.r, x, y, r))) { g.x = x; g.y = y; return true; }
      }
      const need = reach(base, need0); g.x = k.x + Math.cos(base) * need; g.y = k.y + Math.sin(base) * need; return free(g.x, g.y, r);
    }
    const q = clamp({ x: g.cx, y: g.cy }, r), ok = pushOut(q, r);
    if (!ok) { g.x = q.x; g.y = q.y; return false; }
    g.x = ok.x; g.y = ok.y; return true;
  };
  const merge = (g, h) => {
    const n = g.ms.length + h.ms.length;
    g.cx = (g.cx * g.ms.length + h.cx * h.ms.length) / n; g.cy = (g.cy * g.ms.length + h.cy * h.ms.length) / n;
    g.ms = g.ms.concat(h.ms); g.sat = g.sat || h.sat;
  };
  gs.forEach(place);
  for (let guard = 0, changed = true; changed && guard < 80; guard++) {
    changed = false;
    scan: for (let i = 0; i < gs.length; i++) {
      const g = gs[i], r = rad(g.ms.length);
      for (let j = i + 1; j < gs.length; j++) {
        const h = gs[j];
        if (hit(g.x, g.y, r, h.x, h.y, rad(h.ms.length))) { merge(g, h); gs.splice(j, 1); place(g); changed = true; break scan; }
      }
      for (const k of kept) {
        if (hit(g.x, g.y, r, k.x, k.y, k.r) && g.sat !== k) { g.sat = k; place(g); changed = true; break scan; }
      }
    }
  }
  gs = gs.filter(g => { if (free(g.x, g.y, rad(g.ms.length))) return true; g.ms.forEach(m => hiddenIds.push(m.l.id)); return false; });
  for (const k of kept) { if (k.me) { meMk.setOffset([k.x - k.me.x, k.y - k.me.y]); continue; } k.m.show = true; k.m.dx = k.x - k.m.x; k.m.dy = k.y - k.m.y; }
  for (const g of gs) if (g.ms.length === 1) { const m = g.ms[0]; m.show = true; m.dx = g.x - m.x; m.dy = g.y - m.y; }
  for (const l of LOCS) { const m = pinMk[l.id]; m.el.hidden = !m.show; m.mk.setOffset([m.show ? m.dx : 0, m.show ? m.dy : 0]); }
  const cls = gs.filter(g => g.ms.length > 1);
  while (clMk.length > cls.length) clMk.pop().remove();
  cls.forEach((g, i) => {
    let mk = clMk[i];
    if (!mk) {
      const el = D.createElement('div'); el.className = 'mk'; el.style.zIndex = 2; el.innerHTML = '<div class="cl"><b></b></div>';
      let down = null;
      el.firstChild.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
      el.firstChild.addEventListener('click', e => { e.stopPropagation(); if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; mapCard(null); mapPeek(null); clusterOpen(el.firstChild.dataset.ids.split(' ')); });
      mapInert(el);
      mk = clMk[i] = new window.maplibregl.Marker({ element: el }).setLngLat([0, 0]).addTo(map);
    }
    const n = g.ms.length, d = 2 * rad(n), c = mk.getElement().firstChild, ids = g.ms.map(m => m.l.id).sort().join(' ');
    if (c.dataset.ids !== ids) { c.dataset.ids = ids; c.firstChild.textContent = n; }
    c.className = `cl cl--${d}${g.ms.some(m => m.on) ? ' has-sel' : ''}${g.ms.some(m => m.hot) ? ' is-hot' : ''}`;
    mk.setLngLat(map.unproject([g.x, g.y]));
  });
  mapMarkBoxes = kept.map(k => [k.x, k.y, k.r]).concat(gs.map(g => [g.x, g.y, rad(g.ms.length)]));
  mapEl.dataset.inview = inView; mapEl.dataset.overlay = hiddenIds.sort().join(' '); mapEl.dataset.zoomNow = map.getZoom().toFixed(1);
}
function labelBox(n, c, z) {
  const p = map.project(c), big = z >= 10, sz = big ? Math.min(12, Math.max(11, 11 + (z - 10) / 3)) : 11, w = n.length * sz * 0.6 + 4, h = sz * 1.3;
  return { n, l: p.x - w / 2, r: p.x + w / 2, t: big ? p.y + sz * 1.6 : p.y - h / 2, b: big ? p.y + sz * 1.6 + h : p.y + h / 2 };
}
function mapLabels(extra) {
  if (!map || !map.isStyleLoaded()) return [];
  const z = map.getZoom(), out = [], seen = new Set();
  const add = f => { const n = f.properties['name:pl'] || f.properties.name; if (!n || seen.has(n) || f.geometry.type !== 'Point') return; seen.add(n); out.push(labelBox(n, f.geometry.coordinates, z)); };
  map.queryRenderedFeatures({ layers: ['city-far', 'city'].filter(id => map.getLayer(id)) }).forEach(add);
  if (extra && extra.length) map.querySourceFeatures('omt', { sourceLayer: 'place', filter: ['any', ['in', ['get', 'name'], ['literal', extra]], ['in', ['get', 'name:pl'], ['literal', extra]]] }).forEach(add);
  return out;
}
function mapDeclutter() {
  if (!map || !mapHost || !map.isStyleLoaded()) return;
  const prev = mapLabelHide ? mapLabelHide.split('|') : [], hide = new Set();
  for (const lb of mapLabels(prev)) if (mapMarkBoxes.some(([x, y, r]) => x + r + 4 > lb.l && x - r - 4 < lb.r && y + r + 4 > lb.t && y - r - 4 < lb.b)) hide.add(lb.n);
  const key = [...hide].sort().join('|');
  if (key === mapLabelHide) return;
  mapLabelHide = key;
  mapEl.dataset.settling = '1'; map.once('idle', () => { delete mapEl.dataset.settling; });
  const not = ['!', ['in', ['coalesce', ['get', 'name:pl'], ['get', 'name']], ['literal', [...hide]]]];
  for (const id of ['city-far', 'city']) {
    if (!map.getLayer(id)) continue;
    let f = map.getFilter(id);
    if (f && f[0] === 'all' && JSON.stringify(f[f.length - 1]).startsWith('["!",["in",["coalesce"')) f = f.slice(0, -1);
    map.setFilter(id, f ? [...(f[0] === 'all' ? f : ['all', f]), not] : not);
  }
}
function mapHot(id) {
  if (mapHotId === id) return;
  mapHotId = id;
  if (map && mapHost) { mapPins(); recluster(); }
}
function mapNote(msg, kind) {
  if (!mapEl) return;
  const el = $('[data-m="note"]', mapEl);
  el.hidden = !msg; el.textContent = msg || ''; el.dataset.kind = kind || '';
}
function mapCard(id, kick, stay) {
  mapPrev = id || null;
  if (!mapEl) return;
  const el = $('[data-m="card"]', mapEl), was = !el.hidden;
  delete el.dataset.peek; el.classList.remove('is-top');
  mapEl.classList.toggle('has-card', !!id);
  if (!id) { if (was) { el.hidden = true; el.innerHTML = ''; if (map && mapHost) { mapPins(); recluster(); } } return; }
  const l = L[id], c = mapCtx(), n = l.free[c.size], other = c.ends.find(x => x.k !== c.armed && x.id === id);
  const line = other ? (other.k === 'from' ? 'stąd nadajesz tę paczkę' : 'tu wysyłasz tę paczkę') : n === 0 ? `brak wolnych skrytek ${c.size}` : `${n} ${plural(n, 'wolna skrytka', 'wolne skrytki', 'wolnych skrytek')} ${c.size}`;
  el.innerHTML = `<div class="mc-txt">${kick ? `<span class="mc-k">${kick}</span>` : ''}<b>${esc(l.name)}</b><span>${esc(l.addr)} · ${hoursText(l)}</span><span>${line}</span></div>${other ? '' : `<button type="button" class="btn btn-primary btn-sm" data-map="choose">Wybierz<span class="sr-only">: ${esc(l.name)}</span></button>`}`;
  el.hidden = false;
  if (map && mapHost) {
    mapPins(); recluster();
    const p = map.project([l.lon, l.lat]), w = mapEl.clientWidth, mr = mapEl.getBoundingClientRect(), cr = el.getBoundingClientRect(), top = cr.top - mr.top - 24;
    const dy = p.y > top || p.y < 40 ? p.y - Math.max(48, top / 2) : 0, dx = p.x < 40 || p.x > w - 40 ? p.x - w / 2 : 0;
    if (!stay && (dx || dy)) map.panBy([dx, dy], { duration: MQ_CALM.matches ? 0 : 350 });
  }
}
function mapPeek(id) {
  if (!mapEl || !map || mapEl.classList.contains('map--sheet') || mapPrev) return;
  const el = $('[data-m="card"]', mapEl);
  if (!id) { if (el.dataset.peek) { el.hidden = true; el.innerHTML = ''; delete el.dataset.peek; el.classList.remove('is-top'); recluster(); } return; }
  const l = L[id], c = mapCtx(), n = l.free[c.size], q = map.project([l.lon, l.lat]);
  el.dataset.peek = id;
  el.classList.toggle('is-top', q.y > mapEl.clientHeight / 2);
  el.innerHTML = `<div class="mc-txt"><b>${esc(l.name)}</b><span>${esc(l.addr)} · ${hoursText(l)}</span><span>${n === 0 ? `brak wolnych skrytek ${c.size}` : `${n} ${plural(n, 'wolna skrytka', 'wolne skrytki', 'wolnych skrytek')} ${c.size}`}</span></div>`;
  el.hidden = false; recluster();
}
function mapPinClick(id) {
  if (mapCtx().ro) return;
  mapPeek(null);
  mapNote('');
  if (mapEl.classList.contains('map--sheet')) { mapCard(id, ''); const pk = openPicker(); if (pk) pk.activate(id); say(`${L[id].name}. Przycisk Wybierz zatwierdza.`); }
  else mapPick(id, false);
}
function mapPick(id, refocus) {
  const c = mapCtx();
  if (c.ro || !id) return;
  const other = c.ends.find(x => x.k !== c.armed && x.id === id);
  if (other) { mapNote(`${L[id].name} to już ${other.k === 'from' ? 'skrytka nadawcza' : 'skrytka docelowa'} tej paczki. Wybierz inną albo zamień kierunek.`); return; }
  mapCard(null);
  pickers[c.f === 'rez' ? 'rez-loc' : `wys-${c.armed}`].pick(id, refocus);
}
function mapMe() {
  if (!map) return;
  if (!geo.pos) { if (meMk) { meMk.remove(); meMk = null; } return; }
  if (!meMk) { const el = D.createElement('div'); el.className = 'mk'; el.style.zIndex = 3; el.innerHTML = `<div class="me">${ico('locate')}</div>`; meMk = new window.maplibregl.Marker({ element: el }); }
  meMk.setLngLat([geo.pos.lon, geo.pos.lat]).addTo(map); mapInert(meMk.getElement());
}
function geoRender() {
  const busy = geo.state === 'busy', on = geo.state === 'ok', bad = geo.state === 'denied' || geo.state === 'error';
  $$('[data-near]').forEach(b => { b.setAttribute('aria-pressed', String(on)); if (busy) b.setAttribute('aria-busy', 'true'); else b.removeAttribute('aria-busy'); });
  $$('[data-nearmsg]').forEach(p => { p.textContent = geo.msg; p.classList.toggle('is-bad', bad); });
}
function locPad() {
  const h = mapEl.clientHeight, w = mapEl.clientWidth, sheet = mapEl.classList.contains('map--sheet'), side = Math.min(70, w * 0.16);
  return { top: Math.min(sheet ? 56 : 90, h * 0.2), bottom: Math.min(sheet ? 132 : 170, h * 0.46), left: side, right: side };
}
function locate() {
  if (geo.state === 'busy') return;
  const pk = () => openPicker();
  if (geo.state === 'ok') {
    Object.assign(geo, { state: 'idle', pos: null, msg: '', near: null });
    geoRender(); mapMe(); mapCard(null); if (pk()) pk().redraw();
    say('Wyłączono sortowanie według odległości.');
    return;
  }
  const fail = code => {
    geo.state = code === 1 ? 'denied' : 'error'; geo.pos = null;
    geo.msg = code === 1 ? 'Brak zgody na lokalizację. Wpisz miasto albo wybierz skrytkę z listy.' : 'Nie udało się ustalić lokalizacji. Wpisz miasto albo wybierz skrytkę z listy.';
    geoRender();
    if (mapHost && !pk()) mapNote(geo.msg); else say(geo.msg);
  };
  if (!navigator.geolocation) { fail(2); return; }
  geo.state = 'busy'; geo.msg = 'Szukamy Twojej lokalizacji…'; geoRender();
  try {
    navigator.geolocation.getCurrentPosition(async p => {
      geo.pos = { lat: p.coords.latitude, lon: p.coords.longitude };
      try { geo.near = (await api.lockermats(now(), now() + 3 * HOUR, geo.pos)).map(r => String(r.id)); } catch (e) { geo.near = null; }
      geo.state = 'ok';
      const near = nearest(3), d = km(geo.pos, near[0]);
      geo.msg = `Najbliżej: ${near[0].name}, ${distText(d)}.`;
      geoRender(); say(geo.msg);
      if (pk()) pk().redraw();
      mapMe();
      if (map && mapHost) {
        const pts = [geo.pos, ...near.filter((l, i) => i === 0 || km(geo.pos, l) < Math.max(2, d * 3))];
        mapNote('');
        if (!mapCtx().ro) mapCard(near[0].id, `Najbliżej Ciebie · ${distText(d)}`, true);
        const card = $('[data-m="card"]', mapEl), sheet = mapEl.classList.contains('map--sheet'), mp = map.getPadding(), b = [[Math.min(...pts.map(x => x.lon)), Math.min(...pts.map(x => x.lat))], [Math.max(...pts.map(x => x.lon)), Math.max(...pts.map(x => x.lat))]];
        const under = card && !card.hidden ? mapEl.getBoundingClientRect().bottom - card.getBoundingClientRect().top + 32 - (mp.bottom || 0) : 0;
        let pad = locPad();
        if (sheet) pad = { top: 16 - Math.min(16, mp.top || 0), bottom: Math.max(16, under), left: 32, right: 32 };
        else if (under) pad.bottom = Math.max(pad.bottom, under);
        const cam = map.cameraForBounds(b, { padding: pad, maxZoom: 15.2 });
        if (cam) { if (sheet || MQ_CALM.matches) map.jumpTo(cam); else map.easeTo(Object.assign(cam, { duration: 800 })); }
      }
    }, e => fail(e && e.code), { enableHighAccuracy: false, timeout: 8000, maximumAge: 300000 });
  } catch (e) { fail(2); }
}

const items = [];
const item = id => items.find(i => i.id === id) || null;
const PSTEPS = [['paid', 'Opłacona'], ['posted', 'Nadana'], ['transit', 'W drodze'], ['ready', 'W automacie'], ['picked', 'Odebrana']];
const payMethods = (() => { try { return JSON.parse(localStorage.getItem('kwit.pay') || '{}'); } catch (e) { return {}; } })();
const rememberPay = (oid, text) => { payMethods[oid] = text; try { localStorage.setItem('kwit.pay', JSON.stringify(payMethods)); } catch (e) {} };
const ms = v => (v ? Date.parse(v) : null);
const pinOf = (codes, purpose) => { const c = codes.find(x => x.purpose === purpose); return c ? c.pin : ''; };
const etaAt = (from, to, base) => { const a = L[from], b = L[to], d = a && b ? km(a, b) : 100; return (base || now()) + (d < 40 ? 6 : d <= 320 ? 20 : 26) * HOUR; };
const hasCode = i => (i.kind === 'store' && (i.status === 'reserved' || i.status === 'active')) || (i.dir === 'out' && i.status === 'paid') || (i.dir === 'in' && i.status === 'ready');
function storeItem(o) {
  const status = o.status === 'PAID' ? (o.reservationStatus === 'OCCUPIED' ? 'active' : 'reserved') : o.status === 'COMPLETED' ? 'done' : 'cancelled';
  return { id: `R-${o.id}`, oid: o.id, rid: o.reservationId, no: o.number, kind: 'store', loc: String(o.lockermatId), size: o.size, locker: o.cellNumber, code: '', start: ms(o.from), paidUntil: ms(o.to), price: Number(status === 'cancelled' ? o.price : (o.paid ?? o.price)), status, paidAt: ms(o.paidAt), depAt: ms(o.depositedAt), endAt: ms(o.collectedAt) || ms(o.closedAt), pay: payMethods[o.id] || USER.card };
}
function outItem(s) {
  const from = String(s.originLockermatId), to = String(s.destinationLockermatId);
  const status = s.status === 'CANCELLED' ? 'cancelled' : s.status === 'COMPLETED' ? 'picked' : s.readyAt ? 'ready' : s.transitAt ? 'transit' : s.postedAt ? 'posted' : 'paid';
  return { id: `W-${s.orderId}`, oid: s.orderId, rid: s.originReservationId, no: s.number, kind: 'parcel', dir: 'out', from, to, size: s.size, code: '', trk: s.number, who: { name: s.recipientName, phone: (s.recipientPhone || '').replace(/^\+48/, '') }, price: Number(s.price), status, t: { paid: ms(s.paidAt), posted: ms(s.postedAt), transit: ms(s.transitAt), ready: ms(s.readyAt), picked: ms(s.pickedAt) }, dropBy: ms(s.dropOffBy), pickupBy: s.readyAt ? ms(s.pickUpBy) : null, eta: ms(s.readyAt) || etaAt(from, to, ms(s.transitAt) || ms(s.postedAt) || ms(s.paidAt)), endAt: ms(s.closedAt), pay: payMethods[s.orderId] || USER.card };
}
function inItem(s) {
  const from = String(s.originLockermatId), to = String(s.lockermatId);
  return { id: `O-${s.orderId}`, oid: s.orderId, rid: s.reservationId, no: s.number, kind: 'parcel', dir: 'in', from, to, size: s.size, locker: s.cellNumber, code: '', trk: s.number, who: { name: L[from] ? L[from].name : '' }, status: s.status === 'COMPLETED' ? 'picked' : 'ready', t: { ready: ms(s.depositedAt), picked: ms(s.collectedAt) }, pickupBy: ms(s.to), eta: ms(s.depositedAt) };
}
async function loadItems() {
  const [orders, out, inc] = await Promise.all([api.orders(), api.outgoing(), api.incoming()]);
  const next = [
    ...orders.filter(o => (o.status === 'PAID' || o.status === 'COMPLETED' || (o.status === 'CANCELLED' && o.paidAt)) && L[o.lockermatId]).map(storeItem),
    ...out.filter(s => (s.status === 'PAID' || s.status === 'COMPLETED' || (s.status === 'CANCELLED' && s.paidAt)) && L[s.originLockermatId] && L[s.destinationLockermatId]).map(outItem),
    ...inc.filter(s => L[s.lockermatId] && L[s.originLockermatId]).map(inItem)
  ];
  await Promise.all(next.filter(hasCode).map(async i => {
    const codes = await (i.dir === 'in' ? api.recipientCodes(i.oid) : api.codes(i.oid)).catch(() => []);
    i.code = pinOf(codes, i.status === 'active' || i.dir === 'in' ? 'PICK_UP' : 'DROP_OFF');
  }));
  items.length = 0;
  items.push(...next);
}
const leftText = ms => { const m = Math.max(0, Math.round(ms / MIN)); return durText(m >= 2880 ? Math.round(m / 60) * 60 : m); };
const isLate = it => it.kind === 'store' && it.status === 'active' && now() > it.paidUntil;
const canOpen = it => (it.status === 'reserved' ? now() >= it.start : !isLate(it));
function iv(it) {
  const t = now();
  if (it.kind === 'store') {
    const l = L[it.loc], b = { icon: 'bag', title: l.name, sub: `Skrytka ${it.size} · nr ${it.locker} · ${l.city}` };
    if (it.status === 'reserved') return Object.assign(b, { live: true, pill: ['zarezerwowana', ''], line: it.start > t ? `od ${when(it.start)}` : `czeka na bagaż do ${when(it.paidUntil)}`, key: it.start });
    if (it.status === 'active') return Object.assign(b, { live: true, pill: isLate(it) ? ['po czasie', 'is-late'] : ['bagaż w skrytce', 'is-go'], line: isLate(it) ? `opłacona była do ${when(it.paidUntil)}` : `zostało <span data-left="${it.id}">${leftText(it.paidUntil - t)}</span>`, key: it.paidUntil });
    return Object.assign(b, { live: false, pill: [it.status === 'done' ? 'zakończona' : 'anulowana', 'is-off'], line: `${dateShort(it.start)} · ${fmt(it.price)}${it.status === 'cancelled' ? ' zwrócone' : ''}`, key: it.endAt || it.start });
  }
  const from = L[it.from], to = L[it.to], etaT = `${dayName(it.eta)} do ${hm(it.eta)}`;
  if (it.dir === 'in') {
    const b = { icon: 'inbox', title: `Od: ${it.who.name}`, sub: `${to.name}${it.locker ? ` · skrytka nr ${it.locker}` : ''}` };
    if (it.status === 'ready') return Object.assign(b, { live: true, pill: ['gotowa do odbioru', 'is-go'], line: `zostało <span data-left="${it.id}">${leftText(it.pickupBy - t)}</span>`, key: it.pickupBy });
    if (it.status === 'picked') return Object.assign(b, { live: false, pill: ['odebrana', 'is-off'], line: when(it.t.picked), key: it.t.picked });
    return Object.assign(b, { live: true, pill: [it.status === 'transit' ? 'w drodze' : 'nadana', ''], line: `będzie ${etaT}`, key: it.eta });
  }
  const b = { icon: 'box', title: `Do: ${it.who.name}`, sub: `${from.city} → ${to.name}` };
  if (it.status === 'paid') return Object.assign(b, { live: true, pill: ['do nadania', 'is-wait'], line: `nadaj ${dayName(it.dropBy)} do ${hm(it.dropBy)}`, key: it.dropBy });
  if (it.status === 'posted') return Object.assign(b, { live: true, pill: ['nadana', ''], line: `doręczenie ${etaT}`, key: it.eta });
  if (it.status === 'transit') return Object.assign(b, { live: true, pill: ['w drodze', ''], line: `doręczenie ${etaT}`, key: it.eta });
  if (it.status === 'ready') return Object.assign(b, { live: true, pill: ['w automacie', 'is-go'], line: `odbiorca ma czas do ${when(it.pickupBy)}`, key: it.pickupBy });
  return Object.assign(b, { live: false, pill: [it.status === 'picked' ? 'odebrana' : 'anulowana', 'is-off'], line: `${dateShort(it.t.paid)} · ${fmt(it.price)}${it.status === 'cancelled' ? ' zwrócone' : ''}`, key: it.t.picked || it.endAt || it.t.paid });
}
function trackHTML(it) {
  const idx = PSTEPS.findIndex(s => s[0] === it.status), from = L[it.from], to = L[it.to], all = it.status === 'picked';
  return `<ol class="track">${PSTEPS.map(([k, label], i) => {
    const done = i < idx || all, cur = i === idx && !all, at = it.t[k];
    let sub = '';
    if (k === 'paid') sub = at ? when(at) : '';
    else if (k === 'posted') sub = at ? `${when(at)} · ${from.name}` : it.dropBy ? `nadaj ${dayName(it.dropBy)} do ${hm(it.dropBy)} · ${from.name}` : from.name;
    else if (k === 'transit') sub = at ? `${when(at)} · ${from.city} → ${to.city}` : `${from.city} → ${to.city}`;
    else if (k === 'ready') sub = at ? `${when(at)} · ${to.name}${it.locker ? `, skrytka nr ${it.locker}` : ''}` : `planowo ${dayName(it.eta)} do ${hm(it.eta)} · ${to.name}`;
    else sub = at ? when(at) : it.pickupBy ? `do ${when(it.pickupBy)}` : '48 godzin na odbiór od doręczenia';
    return `<li class="${done ? 'is-done' : cur ? 'is-now' : 'is-todo'}"${cur ? ' aria-current="step"' : ''}><div><b>${label}${cur ? '<span class="now-tag">teraz</span>' : ''}</b><span>${esc(sub)}</span></div></li>`;
  }).join('')}</ol>`;
}
function extOptions(it) {
  return (ui.extOpts[it.id] || []).map(o => ({ days: o.days, until: ms(o.to), add: o.days * 1440, price: Number(o.price), available: o.available, reason: o.reason || '' }));
}
function placeFacts(l, lead) {
  return `<li class="fact">${ico('pin')}<div><b>${lead ? `${lead}: ` : ''}${esc(l.name)}</b><span>${esc(l.addr)} · ${hoursText(l)}</span></div></li>`;
}
function receiptHTML(it, label) {
  return `<div class="block"><h3 class="block-t">Płatność</h3><div class="receipt">
  <div class="t-line"><span>${label}</span><i></i><span class="amt">${fmt(it.price)}</span></div>
  <div class="t-line is-sum"><span>${it.status === 'cancelled' ? 'Zwrócono' : 'Zapłacono'}</span><i></i><span class="amt">${fmt(it.price)}</span></div></div>
  <p class="receipt-note">${esc(it.pay)} · ${when(it.kind === 'store' ? it.paidAt : it.t.paid)} · nr ${esc(it.no)}</p></div>`;
}
function storeDetailHTML(it, H) {
  const l = L[it.loc], v = iv(it), t = now(), sz = SIZES[it.size], late = isLate(it);
  let h = `<div class="dt-head"><${H} class="dt-t" tabindex="-1">${esc(l.name)}</${H}><span class="pill ${v.pill[1]}">${v.pill[0]}</span></div>
<p class="dt-sub">Skrytka nr ${it.locker} · ${sz.name} (${it.size}) · ${sz.dim}</p>`;
  if (it.status === 'active') {
    const p = Math.min(1, Math.max(0, (t - it.start) / (it.paidUntil - it.start)));
    h += late
      ? `<div class="dt-time"><span class="dt-k">Po czasie o</span><strong class="dt-big is-late">${leftText(t - it.paidUntil)}</strong><p class="dt-until">Opłacona była do <b>${when(it.paidUntil)}</b>. Przedłuż przechowanie, a kod znowu otworzy skrytkę.</p><div class="meter is-late" aria-hidden="true"><i style="--p:1"></i></div></div>`
      : `<div class="dt-time"><span class="dt-k">Zostało</span><strong class="dt-big" data-left="${it.id}">${leftText(it.paidUntil - t)}</strong><p class="dt-until">Opłacona do <b>${when(it.paidUntil)}</b>. Bagaż leży od ${when(it.depAt)}.</p><div class="meter" aria-hidden="true"><i data-meter="${it.id}" style="--p:${p.toFixed(3)}"></i></div></div>`;
  } else if (it.status === 'reserved') {
    h += `<div class="dt-time"><span class="dt-k">${it.start > t ? 'Zaczyna się' : 'Czeka na bagaż'}</span><strong class="dt-big">${it.start > t ? when(it.start) : `do ${when(it.paidUntil)}`}</strong><p class="dt-until">${it.start > t ? `Opłacona do <b>${when(it.paidUntil)}</b>. ` : ''}Dopóki nie włożysz bagażu, rezerwację anulujesz bez opłat.</p></div>`;
  } else {
    h += `<p class="dt-until is-solo">${it.status === 'done' ? `Bagaż odebrany <b>${when(it.endAt)}</b>. Przechowywany od ${when(it.depAt)}.` : `Rezerwacja na ${when(it.start)} anulowana <b>${when(it.endAt)}</b>. Pieniądze wróciły na: ${esc(it.pay)}.`}</p>`;
  }
  if (v.live) {
    h += stubHTML('Kod dostępu', it.code, `KWIT:R:${it.code}:${it.loc}:${it.locker}`, 'Kod QR do otwarcia skrytki');
    h += `<div class="dt-actions">${canOpen(it) ? `<button type="button" class="btn btn-primary" data-act="open" data-id="${it.id}">${ico('door')}Otwórz skrytkę</button>` : ''}
  <button type="button" class="btn btn-secondary" data-act="ext" data-id="${it.id}" aria-expanded="${ui.ext === it.id}" aria-controls="ext-${it.id}">${ico('ext')}${late ? 'Dopłać i przedłuż' : 'Przedłuż'}</button>
  <a class="btn btn-secondary" href="${mapsUrl(l)}" target="_blank" rel="noopener">${ico('nav')}Pokaż drogę<span class="sr-only"> (otwiera Mapy Google)</span></a>
  ${it.status === 'reserved' ? `<button type="button" class="btn btn-quiet" data-act="cancel" data-id="${it.id}">Anuluj rezerwację</button>` : ''}</div>`;
    if (it.status === 'reserved' && !canOpen(it)) h += `<p class="note">Skrytkę otworzysz zdalnie od ${when(it.start)}.</p>`;
    if (ui.ext === it.id) {
      const opts = extOptions(it), first = opts.findIndex(o => o.available);
      h += `<form class="ext" id="ext-${it.id}" data-ext="${it.id}" novalidate><fieldset><legend>Przedłuż, opłacona będzie do</legend>
  <div class="presets presets--3">${opts.map((o, i) => `<label class="chip"><input class="sr-only" type="radio" name="ext" value="${i}"${i === first ? ' checked' : ''}${o.available ? '' : ' disabled'}><span class="chip-t">${when(o.until)}</span><span class="chip-s">${o.available ? `+${durText(o.add)}` : 'niedostępne'}</span><span class="chip-p">${fmt(o.price)}</span></label>`).join('')}</div></fieldset>
  ${first < 0 && opts.length ? `<p class="note">${esc(opts[0].reason)}</p>` : ''}
  <p class="hint">Obciążymy zapisaną kartę ${USER.card}. Kod do skrytki zostaje ten sam.</p>
  <div class="dt-actions">${first >= 0 ? `<button type="submit" class="btn btn-primary" data-ext-go>Przedłuż i zapłać ${fmt(opts[first].price)}</button>` : ''}<button type="button" class="btn btn-secondary" data-act="ext" data-id="${it.id}">Nie teraz</button></div></form>`;
    }
  } else {
    h += `<div class="dt-actions"><button type="button" class="btn btn-secondary" data-act="again" data-id="${it.id}">${ico('redo')}Zarezerwuj ponownie</button></div>`;
  }
  h += `<ul class="facts">${placeFacts(l, '')}</ul>${receiptHTML(it, `Skrytka ${it.size}, do ${when(it.paidUntil)}`)}`;
  return h;
}
function parcelDetailHTML(it, H) {
  const from = L[it.from], to = L[it.to], v = iv(it), t = now(), sz = SIZES[it.size], inn = it.dir === 'in', etaT = `${dayName(it.eta)} do ${hm(it.eta)}`;
  let h = `<div class="dt-head"><${H} class="dt-t" tabindex="-1">${esc(v.title)}</${H}><span class="pill ${v.pill[1]}">${v.pill[0]}</span></div>
<p class="dt-sub">${esc(from.name)} → ${esc(to.name)} · paczka ${sz.name.toLowerCase()} (${it.size})</p>`;
  const big = (k, b, p) => `<div class="dt-time"><span class="dt-k">${k}</span><strong class="dt-big">${b}</strong><p class="dt-until">${p}</p></div>`;
  if (inn) {
    if (it.status === 'ready') {
      h += `<div class="dt-time"><span class="dt-k">Na odbiór zostało</span><strong class="dt-big" data-left="${it.id}">${leftText(it.pickupBy - t)}</strong><p class="dt-until">Paczka czeka do <b>${when(it.pickupBy)}</b>. Potem wraca do nadawcy.</p></div>`;
      h += stubHTML('Kod odbioru', it.code, `KWIT:O:${it.code}:${it.to}:${it.locker}`, 'Kod QR do odbioru paczki');
      h += `<div class="dt-actions"><button type="button" class="btn btn-primary" data-act="open" data-id="${it.id}">${ico('door')}Otwórz skrytkę nr ${it.locker}</button><a class="btn btn-secondary" href="${mapsUrl(to)}" target="_blank" rel="noopener">${ico('nav')}Pokaż drogę<span class="sr-only"> (otwiera Mapy Google)</span></a></div>`;
    } else if (it.status === 'picked') h += `<p class="dt-until is-solo">Odebrana <b>${when(it.t.picked)}</b>.</p>`;
    else h += big('Będzie do odbioru', etaT, 'Gdy paczka dotrze, wyślemy SMS z kodem odbioru. Kod pojawi się też tutaj.');
    h += `<ul class="facts">${placeFacts(to, 'Odbierasz')}${placeFacts(from, 'Nadano')}</ul>`;
  } else {
    if (it.status === 'paid') {
      h += big('Nadaj paczkę', `${dayName(it.dropBy)} do ${hm(it.dropBy)}`, `Wtedy dotrze <b>${etaT}</b>. Dopóki jej nie nadasz, wysyłkę anulujesz bez opłat.`);
      h += stubHTML('Kod nadania', it.code, `KWIT:W:${it.code}:${it.from}:${esc(it.trk)}`, 'Kod QR do nadania paczki');
      h += `<div class="dt-actions"><button type="button" class="btn btn-primary" data-act="open" data-id="${it.id}">${ico('door')}Otwórz skrytkę nadawczą</button><a class="btn btn-secondary" href="${mapsUrl(from)}" target="_blank" rel="noopener">${ico('nav')}Pokaż drogę<span class="sr-only"> (otwiera Mapy Google)</span></a><button type="button" class="btn btn-quiet" data-act="cancel" data-id="${it.id}">Anuluj wysyłkę</button></div>`;
    } else if (it.status === 'posted') h += big('Doręczenie', etaT, 'Paczka leży w skrytce nadawczej i czeka na kuriera.');
    else if (it.status === 'transit') h += big('Doręczenie', etaT, `Kurier wiezie paczkę do: ${esc(to.name)}.`);
    else if (it.status === 'ready') h += big('Czeka na odbiorcę', `do ${when(it.pickupBy)}`, `${esc(it.who.name)} ma kod odbioru w SMS-ie.`);
    else if (it.status === 'picked') h += `<p class="dt-until is-solo">Odebrana przez odbiorcę <b>${when(it.t.picked)}</b>.</p>`;
    else h += `<p class="dt-until is-solo">Wysyłka anulowana <b>${when(it.endAt)}</b>. Pieniądze wróciły na: ${esc(it.pay)}.</p>`;
    if (!v.live) h += `<div class="dt-actions"><button type="button" class="btn btn-secondary" data-act="again" data-id="${it.id}">${ico('redo')}Wyślij ponownie</button></div>`;
    h += `<ul class="facts"><li class="fact">${ico('user')}<div><b>Odbiorca: ${esc(it.who.name)}</b><span>+48 ${phoneFmt(it.who.phone)} · dostaje SMS z kodem odbioru</span></div></li>${placeFacts(to, 'Odbiór')}</ul>`;
  }
  if (it.status !== 'cancelled') {
    h += `<div class="block"><h3 class="block-t">Śledzenie przesyłki</h3>
  <div class="trk"><span class="trk-no"><span class="sr-only">Numer przesyłki: </span>${esc(it.trk)}</span><button type="button" class="btn btn-secondary btn-sm" data-act="copy" data-copy="${esc(it.trk)}" data-done="Skopiowano">${ico('copy')}<span>Kopiuj numer</span></button></div>
  <div class="block-gap">${trackHTML(it)}</div></div>`;
    if (!inn && (it.status === 'posted' || it.status === 'transit')) h += `<p class="demo"><span>Demo: kuriera nie ma.</span><button type="button" class="link" data-act="demo" data-id="${it.id}">Przesuń status dalej</button></p>`;
  }
  if (!inn) h += receiptHTML(it, `Wysyłka ${it.size}, skrytka–skrytka`);
  return h;
}
function rowHTML(view, it, cur) {
  const v = iv(it);
  return `<a class="row${v.live ? '' : ' is-past'}" href="#/${view}/${it.id}"${cur ? ' aria-current="true"' : ''}><span class="row-ico">${ico(v.icon)}</span><span class="row-txt"><span class="row-t">${esc(v.title)}</span><span class="row-s">${esc(v.sub)}</span><span class="row-st"><span class="pill ${v.pill[1]}">${v.pill[0]}</span><span>${v.line}</span></span></span>${ico('chevR', 'row-end')}</a>`;
}
function viewGroups(view) {
  const mine = items.filter(i => (i.dir === 'in') === (view === 'odbior'));
  const live = mine.filter(i => iv(i).live).sort((a, b) => iv(a).key - iv(b).key), past = mine.filter(i => !iv(i).live).sort((a, b) => iv(b).key - iv(a).key);
  if (view === 'moje') return [['Aktywne', live], ['Historia', past]];
  return [['Czeka na Ciebie', live.filter(i => i.status === 'ready')], ['W drodze do Ciebie', live.filter(i => i.status !== 'ready')], ['Odebrane', past]];
}
function renderView(focus) {
  const view = state.route;
  if (view !== 'moje' && view !== 'odbior') return;
  const el = $(`#view-${view}`), wide = MQ_WIDE.matches, groups = viewGroups(view), all = groups.flatMap(g => g[1]);
  const open = state.itemId ? item(state.itemId) : null, kept = wide && !open && ui.auto[view] ? all.find(i => i.id === ui.auto[view]) : null, it = open || (wide ? kept || all[0] : null) || null;
  ui.auto[view] = wide && it ? it.id : null;
  const H = wide ? 'h2' : 'h1', anyLive = all.some(i => iv(i).live);
  let list = `<h1 tabindex="-1">${view === 'moje' ? 'Moje skrytki i paczki' : 'Do odbioru'}</h1><p class="lede">${view === 'moje' ? 'Kod, zdalne otwarcie i przedłużenie masz zawsze pod ręką.' : 'Paczki, które ktoś wysłał do Ciebie.'}</p>`;
  if (!anyLive) {
    list += view === 'moje'
      ? `<div class="empty"><b>Nic teraz nie przechowujesz ani nie wysyłasz</b>Gdy zarezerwujesz skrytkę albo nadasz paczkę, kod i status znajdziesz tutaj.<div class="dt-actions"><a class="btn btn-secondary" href="#/rezerwacja">${ico('bag')}Przechowaj bagaż</a><a class="btn btn-secondary" href="#/wysylka">${ico('box')}Wyślij paczkę</a></div></div>`
      : '<div class="empty"><b>Nic na Ciebie nie czeka</b>Gdy ktoś wyśle Ci paczkę do skrytki, zobaczysz ją tutaj i dostaniesz SMS z kodem odbioru.</div>';
  }
  const demo = view === 'odbior' ? '<p class="demo"><span>Demo: nikt nic nie wysłał?</span><button type="button" class="link" data-act="simulate">Zasymuluj paczkę do mnie</button></p>' : '';
  for (const [title, arr] of groups) {
    if (!arr.length) continue;
    list += `<h2 class="sec-t">${title} <span>${arr.length}</span></h2><ul class="rows">${arr.map(i => {
      const row = rowHTML(view, i, !!it && wide && it.id === i.id);
      if (wide || view !== 'odbior' || i.status !== 'ready') return `<li>${row}</li>`;
      return `<li class="ready">${row}${stubHTML('Kod odbioru', i.code, `KWIT:O:${i.code}:${i.to}:${i.locker}`, 'Kod QR do odbioru paczki')}<div class="dt-actions"><button type="button" class="btn btn-primary" data-act="open" data-id="${i.id}">${ico('door')}Otwórz skrytkę nr ${i.locker}</button></div></li>`;
    }).join('')}</ul>`;
  }
  const back = `<a class="link dt-back" href="#/${view}">${ico('back')}${view === 'moje' ? 'Moje' : 'Do odbioru'}</a>`;
  const detail = it ? `${back}${it.kind === 'store' ? storeDetailHTML(it, H) : parcelDetailHTML(it, H)}` : '';
  el.innerHTML = `<div class="md"${open ? ' data-open' : ''}><div class="md-list">${list}${demo}</div><div class="md-detail">${detail}</div></div>`;
  fillQR();
  if (focus) { const h = open ? $('.dt-t', el) : $('h1', el); if (h) h.focus({ preventScroll: true }); }
}
function refreshViews(keep) {
  const a = D.activeElement, key = keep && a && a.dataset ? [a.dataset.act, a.dataset.id] : null;
  renderView(false); updateBadge();
  if (!key) return;
  const el = $(`#view-${state.route}`), again = key[0] && $(`[data-act="${key[0]}"][data-id="${key[1]}"]`, el);
  (again || $('.dt-t', el) || $('h1', el)).focus({ preventScroll: true });
}
function updateBadge() {
  const n = items.filter(i => i.dir === 'in' && i.status === 'ready').length, b = $('[data-badge]');
  b.hidden = !n; b.innerHTML = n ? `${n}<span class="sr-only"> ${plural(n, 'paczka czeka', 'paczki czekają', 'paczek czeka')}</span>` : '';
}
function tickItems() {
  const t = now();
  $$('[data-left]').forEach(el => { const it = item(el.dataset.left); if (!it) return; const txt = leftText((it.kind === 'store' ? it.paidUntil : it.pickupBy) - t); if (el.textContent !== txt) el.textContent = txt; });
  $$('[data-meter]').forEach(el => { const it = item(el.dataset.meter); if (it) el.style.setProperty('--p', Math.min(1, Math.max(0, (t - it.start) / (it.paidUntil - it.start))).toFixed(3)); });
}

let dlgDone = null;
function ask(o) {
  const dlg = $('#dlg');
  dlg.innerHTML = `<h2 id="dlg-t" tabindex="-1">${o.title}</h2><p>${o.body}</p><form method="dialog" class="dlg-actions">${o.actions.map(([val, label, kind]) => `<button class="btn ${kind === 'primary' ? 'btn-primary' : kind === 'quiet' ? 'btn-quiet' : 'btn-secondary'}" value="${val}">${label}</button>`).join('')}</form>`;
  dlg.returnValue = '';
  return new Promise(res => {
    dlgDone = res;
    if (typeof dlg.showModal === 'function') { dlg.showModal(); $('button', dlg).focus(); }
    else { dlgDone = null; res(window.confirm(`${o.title}\n\n${dlg.querySelector('p').textContent}`) ? o.actions[0][0] : ''); }
  });
}
let toastT = 0, toastUndo = null, toastSec = '';
function toast(msg, undo) {
  const el = $('#toast');
  clearTimeout(toastT); toastUndo = undo || null; toastSec = (location.hash.split('/')[1] || '');
  el.innerHTML = `<span>${msg}</span>${undo ? '<button type="button" data-toast="undo">Cofnij</button>' : ''}<button type="button" class="icon-btn" data-toast="x" aria-label="Zamknij komunikat">${ico('x')}</button>`;
  el.hidden = false; el.style.animation = 'none'; void el.offsetWidth; el.style.animation = '';
  toastT = setTimeout(hideToast, undo ? 9000 : 6000);
}
function hideToast() { const el = $('#toast'); clearTimeout(toastT); el.hidden = true; el.innerHTML = ''; toastUndo = null; }

async function openLocker(it) {
  let intent = 'HANDOVER', done;
  if (it.kind === 'store') {
    const l = L[it.loc], where = `Bądź przy automacie: <b>${esc(l.name)}</b>, ${esc(l.addr)}.`;
    if (it.status === 'reserved') {
      const r = await ask({ title: `Otworzyć skrytkę nr ${it.locker}?`, body: `Drzwi odskoczą od razu. ${where}`, actions: [['open', 'Otwórz skrytkę', 'primary'], ['', 'Jeszcze nie', 'secondary']] });
      if (r !== 'open') return;
      done = `Skrytka nr ${it.locker} otwarta. Włóż bagaż i domknij drzwi.`;
    } else {
      const r = await ask({ title: `Otworzyć skrytkę nr ${it.locker}?`, body: `Drzwi odskoczą od razu. ${where}`, actions: [['end', 'Odbieram bagaż, zakończ przechowywanie', 'primary'], ['peek', 'Tylko coś wyjmuję, bagaż zostaje', 'secondary'], ['', 'Nie otwieraj', 'quiet']] });
      if (r === 'end') done = `Skrytka nr ${it.locker} otwarta. Przechowywanie zakończone.`;
      else if (r === 'peek') { intent = 'ACCESS'; done = `Skrytka nr ${it.locker} otwarta. Domknij drzwi, kod działa dalej.`; }
      else return;
    }
  } else if (it.dir === 'in') {
    const l = L[it.to];
    const r = await ask({ title: `Otworzyć skrytkę nr ${it.locker}?`, body: `Drzwi odskoczą od razu. Bądź przy automacie: <b>${esc(l.name)}</b>, ${esc(l.addr)}. Po otwarciu oznaczymy paczkę jako odebraną.`, actions: [['open', 'Otwórz i odbierz paczkę', 'primary'], ['', 'Jeszcze nie', 'secondary']] });
    if (r !== 'open') return;
    done = `Skrytka nr ${it.locker} otwarta. Paczka odebrana.`;
  } else {
    const l = L[it.from];
    const r = await ask({ title: 'Otworzyć skrytkę nadawczą?', body: `Bądź przy automacie: <b>${esc(l.name)}</b>, ${esc(l.addr)}. Gdy zamkniesz drzwi, paczka rusza do odbiorcy i wysyłki nie da się już anulować.`, actions: [['open', 'Otwórz i nadaj paczkę', 'primary'], ['', 'Jeszcze nie', 'secondary']] });
    if (r !== 'open') return;
    done = `Skrytka otwarta. Włóż paczkę i domknij drzwi. ${esc(it.who.name)} dostanie SMS, gdy paczka dotrze.`;
  }
  let res;
  try { res = await api.open(it.rid, intent); await loadItems(); }
  catch (err) { toast(esc(err.message)); return; }
  ui.ext = null;
  refreshViews(true);
  if (res.result === 'OPENED') { toast(done); say('Skrytka otwarta.'); }
  else if (res.result === 'DOOR_FAILED') toast('Drzwi się nie otworzyły. Spróbuj jeszcze raz albo zadzwoń: 22 123 45 67.');
  else toast('Czekamy na potwierdzenie z automatu.');
}
async function cancelItem(it) {
  const store = it.kind === 'store';
  const r = await ask({ title: store ? 'Anulować rezerwację?' : 'Anulować wysyłkę?', body: `Zwrócimy ${fmt(it.price)} na: ${esc(it.pay)}.`, actions: [['yes', store ? 'Anuluj rezerwację' : 'Anuluj wysyłkę', 'primary'], ['', 'Nie anuluj', 'secondary']] });
  if (r !== 'yes') return;
  let res;
  try { res = await api.cancel(it.oid); await loadItems(); }
  catch (err) { toast(esc(err.message)); return; }
  ui.ext = null;
  refreshViews(true);
  toast(`${store ? 'Rezerwacja anulowana' : 'Wysyłka anulowana'}. ${fmt(Number(res.refund))} wraca na: ${esc(it.pay)}.`);
  say('Anulowano.');
}
async function demoNext(it) {
  let step;
  try { step = await api.advance(it.oid); await loadItems(); }
  catch (err) { toast(esc(err.message)); return; }
  refreshViews(true);
  say(step === 'IN_TRANSIT' ? 'Status: w drodze.' : 'Status: w automacie.');
}
async function simulate() {
  try { await api.simulate(); await loadItems(); }
  catch (err) { toast(esc(err.message)); return; }
  refreshViews(false);
  toast('Paczka do Ciebie czeka w automacie.');
}
function again(it) {
  if (it.kind === 'store') { Object.assign(state.rez, { loc: it.loc, size: it.size }); if (state.rez.phase !== 'form') resetFlow('rez'); location.hash = '#/rezerwacja'; }
  else { Object.assign(state.wys, { from: it.from, to: it.to, size: it.size, name: it.who.name, phone: it.who.phone, armed: 'to' }); resetFlow('wys', true); location.hash = '#/wysylka'; }
}
function wireViews() {
  const main = $('#tresc');
  main.addEventListener('click', async e => {
    const a = e.target.closest('.view [data-act]'); if (!a) return;
    const act = a.dataset.act, it = a.dataset.id ? item(a.dataset.id) : null;
    if (act === 'copy') doCopy(a);
    else if (act === 'simulate') simulate();
    else if (!it) return;
    else if (act === 'open') openLocker(it);
    else if (act === 'cancel') cancelItem(it);
    else if (act === 'demo') demoNext(it);
    else if (act === 'again') again(it);
    else if (act === 'ext') {
      if (ui.ext !== it.id) { try { ui.extOpts[it.id] = await api.extensions(it.oid); } catch (err) { toast(esc(err.message)); return; } }
      ui.ext = ui.ext === it.id ? null : it.id;
      renderView(false);
      const el = $(`#view-${state.route}`);
      (ui.ext ? $('input[name="ext"]:checked', el) : $(`[data-act="ext"][data-id="${it.id}"]`, el)).focus({ preventScroll: !!ui.ext });
      if (ui.ext) $('form.ext', el).scrollIntoView({ block: 'nearest', behavior: MQ_CALM.matches ? 'auto' : 'smooth' });
    }
  });
  main.addEventListener('change', e => {
    if (e.target.name !== 'ext') return;
    const f = e.target.closest('[data-ext]'), it = item(f.dataset.ext), o = extOptions(it)[+e.target.value], go = $('[data-ext-go]', f);
    if (go) go.textContent = `Przedłuż i zapłać ${fmt(o.price)}`;
  });
  main.addEventListener('submit', async e => {
    const f = e.target.closest('[data-ext]'); if (!f) return;
    e.preventDefault();
    const it = item(f.dataset.ext), checked = $('input[name="ext"]:checked', f), go = $('[data-ext-go]', f);
    if (!checked || !go || go.disabled) return;
    const o = extOptions(it)[+checked.value];
    go.disabled = true;
    try { await api.extend(it.oid, o.days); await loadItems(); }
    catch (err) { go.disabled = false; toast(esc(err.message)); return; }
    ui.ext = null;
    renderView(false); updateBadge();
    const b = $(`[data-act="ext"][data-id="${it.id}"]`); if (b) b.focus({ preventScroll: true });
    toast(`Przedłużono do ${when(o.until)}. Pobraliśmy ${fmt(o.price)} z karty ${USER.card}.`);
    say(`Przedłużono do ${when(o.until)}.`);
  });
  $('#dlg').addEventListener('keydown', e => {
    if (e.key !== 'Tab') return;
    const b = $$('button', e.currentTarget), i = b.indexOf(D.activeElement);
    e.preventDefault(); b[i < 0 ? 0 : (i + (e.shiftKey ? b.length - 1 : 1)) % b.length].focus();
  });
  $('#dlg').addEventListener('close', e => { const r = dlgDone; dlgDone = null; if (r) r(e.target.returnValue); });
  $('#dlg').addEventListener('click', e => { const d = e.currentTarget, r = d.getBoundingClientRect(); if (e.target === d && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) d.close(''); });
  $('#toast').addEventListener('click', e => {
    const b = e.target.closest('[data-toast]'); if (!b) return;
    const u = toastUndo; hideToast();
    if (b.dataset.toast === 'undo' && u) u();
  });
}

const FLOWS = { rezerwacja: 'rez', wysylka: 'wys' };
const NAV = { rezerwacja: 'rez', wysylka: 'wys', odbior: 'odbior', moje: 'moje' };
const TITLES = { rez: 'Rezerwacja skrytki · Kwit', wys: 'Wysyłka · Kwit', odbior: 'Do odbioru · Kwit', moje: 'Moje · Kwit' };
const SCREEN = { rez: 'rezerwacja skrytki', wys: 'wysyłka', odbior: 'do odbioru', moje: 'moje skrytki i paczki' };
let firstRoute = true;
function applyRoute() {
  const m = /^#\/([a-z]+)(?:\/([A-Z]-\d+))?$/.exec(location.hash), key = m && NAV[m[1]] ? m[1] : null;
  if (!key) { location.hash = '#/rezerwacja'; return; }
  const view = NAV[key], id = m[2] || null, flow = !!FLOWS[key], it = id ? item(id) : null;
  if (id && (flow || !it || (it.dir === 'in') !== (view === 'odbior'))) { location.hash = `#/${key}`; return; }
  const changed = state.route !== view, idChanged = state.itemId !== id, move = !firstRoute && (changed || idChanged);
  state.route = view; state.itemId = id;
  Object.values(pickers).forEach(p => p.close(false));
  acctMenu(false);
  if (changed || idChanged) ui.ext = null;
  if (changed) ui.auto = {};
  $('#stage').hidden = !flow;
  for (const k of ['rez', 'wys']) flowEl(k).hidden = k !== view;
  for (const k of ['moje', 'odbior']) $(`#view-${k}`).hidden = k !== view;
  const tabs = $('.tabs');
  tabs.dataset.route = key;
  $$('a', tabs).forEach(a => { if (a.dataset.tab === key) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  D.title = TITLES[view];
  R.toggleAttribute('data-focus', flow && state[view].phase === 'pay');
  mapPlace();
  if (flow) sync(view); else { renderView(move); loadItems().then(() => { if (state.route === view && !ui.ext) { renderView(false); updateBadge(); } }).catch(() => {}); }
  if (move) { window.scrollTo(0, 0); if (changed) say(`Ekran: ${SCREEN[view]}.`); }
  firstRoute = false;
}
function acctMenu(open) {
  const btn = $('#acct-btn'), menu = $('#acct-menu');
  if (menu.hidden === !open) return;
  menu.hidden = !open; btn.setAttribute('aria-expanded', String(open));
}

try { await loadItems(); } catch (e) {}
for (const f of ['rez', 'wys']) flowEl(f).innerHTML = flowHTML(f);
makePicker('rez-loc', { get: () => state.rez.loc, set: id => { state.rez.loc = id; }, size: () => state.rez.size, after: id => { sync('rez'); say(`${L[id].name}. Do zapłaty ${fmt(rezVM().total)}.`); } });
makePicker('wys-from', { get: () => state.wys.from, set: id => { state.wys.from = id; }, exclude: () => state.wys.to, excludeTag: 'tu wysyłasz', size: () => state.wys.size, placeholder: 'Wybierz skrytkę nadawczą', placeholderMeta: 'miasto, dworzec, lotnisko', arm: () => { state.wys.armed = 'from'; }, after: id => { if (!state.wys.to) state.wys.armed = 'to'; sync('wys'); say(`Skąd: ${L[id].name}.`); } });
makePicker('wys-to', { get: () => state.wys.to, set: id => { state.wys.to = id; }, exclude: () => state.wys.from, excludeTag: 'stąd nadajesz', placeholder: 'Wybierz skrytkę docelową', placeholderMeta: 'miasto, dworzec, lotnisko', arm: () => { state.wys.armed = 'to'; }, after: () => { sync('wys'); const v = wysVM(); if (v.eta) say(`${v.to.name}. Doręczenie ${v.eta.text}.`); } });
for (const f of ['rez', 'wys']) { wire(f); renderSteps(f); }
syncRez(); syncWys();
wireViews();
updateBadge();
$('.avatar').textContent = USER.name.split(/\s+/).map(w => w[0] || '').join('').slice(0, 2).toUpperCase();
$('#acct-btn .sr-only').textContent = `Konto: ${USER.name}`;
$('#acct-menu').innerHTML = `<div class="acct-who"><b>${esc(USER.name)}</b><span>${USER.phone ? `+48 ${phoneFmt(USER.phone)}` : esc(USER.email)}</span></div>
<ul>
  <li><a class="acct-item" href="#/moje">${ico('bag')}Moje skrytki i paczki</a></li>
  <li><div class="acct-item is-static">${ico('card')}Karta do płatności<small>${USER.card}</small></div></li>
  <li><div class="acct-item is-static">${ico('moon')}Motyw<span class="acct-seg" role="radiogroup" aria-label="Motyw">${[['system', 'Auto'], ['light', 'Jasny'], ['dark', 'Ciemny']].map(([v, label]) => `<label><input class="sr-only" type="radio" name="acct-theme" value="${v}"${(window.kwitTheme ? window.kwitTheme() : 'system') === v ? ' checked' : ''}>${label}</label>`).join('')}</span></div></li>
  <li><a class="acct-item" href="tel:+48221234567">${ico('phone')}Pomoc 24/7<small>22 123 45 67</small></a></li>
  <li><button type="button" class="acct-item" data-acct="reset">${ico('redo')}Przywróć dane demo</button></li>
  <li><button type="button" class="acct-item" data-acct="logout">${ico('back')}Wyloguj się</button></li>
</ul>`;
$('#acct-btn').addEventListener('click', () => acctMenu($('#acct-menu').hidden));
$('.acct').addEventListener('keydown', e => { if (e.key === 'Escape' && !$('#acct-menu').hidden) { acctMenu(false); $('#acct-btn').focus(); } });
$('#acct-menu').addEventListener('change', e => { if (e.target.name === 'acct-theme' && window.kwitTheme) window.kwitTheme(e.target.value); });
$('#acct-menu').addEventListener('click', async e => {
  if (e.target.closest('[data-acct="logout"]')) { ctx.logout(); return; }
  if (!e.target.closest('[data-acct="reset"]')) return;
  acctMenu(false);
  try { await ctx.api.reset(); await loadItems(); } catch (err) { toast(esc(err.message)); return; }
  updateBadge();
  if (state.itemId && !item(state.itemId)) location.hash = `#/${state.route === 'odbior' ? 'odbior' : 'moje'}`; else renderView(false);
  toast('Przywrócono dane demonstracyjne.');
});
D.addEventListener('pointerdown', e => { if (!e.target.closest('.acct')) acctMenu(false); });

D.addEventListener('click', e => {
  if (e.target.closest('[data-near]')) { locate(); return; }
  const a = e.target.closest('a[href^="#/"]');
  if (a) { e.preventDefault(); acctMenu(false); const h = a.getAttribute('href'); if (location.hash !== h) location.hash = h; return; }
  if (e.target.closest('[data-skip]')) { e.preventDefault(); $('#tresc').focus(); }
});
MQ_WIDE.addEventListener('change', () => { Object.values(pickers).forEach(p => p.close(false)); mapPlace(); renderView(false); });
MQ_OVER.addEventListener('change', () => { if (map && mapHost) { mapSetPad(); mapSig = ''; mapRefresh(); } });
window.addEventListener('hashchange', applyRoute);
window.addEventListener('hashchange', () => { if (toastUndo === null && !$('#toast').hidden && (location.hash.split('/')[1] || '') !== toastSec) hideToast(); });
applyRoute();
setInterval(() => {
  if (D.hidden) return;
  const f = state.route;
  if (state[f] && state[f].phase !== 'done') { if (state.rez.start !== null && state.rez.start <= now()) state.rez.start = null; ticking = true; try { sync(f); } finally { ticking = false; } }
  tickItems();
  if ((state.route === 'moje' || state.route === 'odbior') && !ui.ext) loadItems().then(() => { if (!ui.ext) { renderView(false); updateBadge(); } }).catch(() => {});
}, 20000);
D.addEventListener('visibilitychange', () => { if (!D.hidden && (state.route === 'moje' || state.route === 'odbior') && !ui.ext) loadItems().then(() => { renderView(false); updateBadge(); }).catch(() => {}); });
}
