/* Ellipix · first tour (RAPOR-E 3.8 "Quick tour", K10): on the real screen, six stops, each one sentence and a real click
   by the person. Skippable, restarted from Settings › Appearance, never forced open again. The tour only reads the page:
   it follows a page change or a reload (its place is remembered). On a screen that is not its own it waits out of sight,
   never jumps, never covers what the person is using there; on its own screen a stop whose button is gone is passed over.
   A new job has nothing delivered yet, so the Delivery stop points and asks only for "Got it". */
sozlukEkle({
tr:{ tu_do:'Bunu sen yap', tu_skip:'Turu atla', tu_step:(n,m)=>`${n} / ${m}`, tu_done:'Tur bitti. İstersen Ayarlar › Görünüm’den yeniden açarsın.', tu_gotIt:'Anladım',
  tu_new:'Her iş buradan başlar. “Yeni iş”e bas.', tu_sentence:'Ne istediğini bir cümleyle yaz ve “Başla”ya bas.',
  tu_approve:'Plan hazır. Bak, beğendiysen “Onayla”ya bas; onay vermeden üretim başlamaz.', tu_approveWait:'Soruları cevapla. Plan hazır olunca burada devam ederiz.',
  tu_canvas:'İş kartların tuvalde durur. Kartları aç.', tu_desk:'Ajanların burada çalışır: kim ne yapıyor, seni ne bekliyor. “Bağlantılar”a bas, ajan masası açılsın.',
  tu_delivery:'İş bitince sonuç “Teslim”e gelir, dışarı çıkanı sen onaylarsın.', tu_project:'Teslim projenin içinde. Projene dön.' },
en:{ tu_do:'Your turn', tu_skip:'Skip the tour', tu_step:(n,m)=>`${n} / ${m}`, tu_done:'That is the tour. Start it again any time from Settings › Appearance.', tu_gotIt:'Got it',
  tu_new:'Every job starts here. Press “New job”.', tu_sentence:'Write what you want in one sentence and press “Start”.',
  tu_approve:'The plan is ready. Look it over and press “Approve” if you like it; nothing is made before that.', tu_approveWait:'Answer the questions. We carry on here when the plan is ready.',
  tu_canvas:'Your job cards live on the canvas. Open the cards.', tu_desk:'Your agents work here: who does what, what waits for you. Press “Connections” to open the agent desk.',
  tu_delivery:'When a job ends the result comes to “Delivery”, and you approve what goes out.', tu_project:'Delivery is inside the project. Go back to your project.' }
});
(() => {
const KEY = 'ellipix-tur';  // {i: stop index} while open, {end: 1} after; absent = never offered
const read = () => { try{ return JSON.parse(yerel.al(KEY) || 'null'); }catch(_){ return null; } };
const shown = el => { if(!el) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.right > 0 && r.left < innerWidth; };
const pick = (...sels) => { for(const s of sels) for(const el of document.querySelectorAll(s)) if(shown(el)) return el; return null; };
// "Connections" may sit behind "More" in Simple, and the rail is a drawer on a phone: the fold is opened for the person,
// the phone's menu button comes first; the click stays theirs
const PHONE_MENU = '.alt-sekme [data-daha], #menu-ac';
const inRail = sel => { const el = document.querySelector('#menu ' + sel); if(!el) return pick(PHONE_MENU); const d = el.closest('details'); if(d && !d.open) d.open = true; return shown(el) ? el : pick(PHONE_MENU); };
const deliveryPill = () => [...document.querySelectorAll('#tvIskelet li')].find(li => shown(li) && li === li.parentElement.children[6]);
const onCanvas = () => sekme === 'tuval' || sekme === 'calisma';
// where a person sets something up: the tour has nothing to say there and steps aside (B5)
const SETUP = ['baglantilar', 'ureticiler', 'ajanlar', 'kurulum'];
const notSetup = () => !SETUP.includes(sekme);
const onNew = () => sekme === 'yeni';
const STOPS = [
  {text:'tu_new', on:notSetup, target:() => pick('#ekle-ac', '.alt-sekme .arti'), pass:onNew},
  {text:'tu_sentence', on:onNew, target:() => pick('.yn-yaz #ekle-cumle-dug'), pass:() => !!(window.yeniCumle || window.yeniPlan), judged:true},
  {text:'tu_approve', on:onNew, target:() => pick('[data-ynonay]'), waitText:'tu_approveWait', waiting:() => !!(window.yeniCumle || window.yeniPlan) && !pick('[data-yntuval]')},
  {text:'tu_canvas', on:onNew, target:() => pick('[data-yntuval]')},
  {text:'tu_desk', on:notSetup, target:() => inRail('[data-b="baglantilar"]'), after:() => window.git('baglantilar', 'masa')},
  {text:() => onCanvas() ? 'tu_delivery' : 'tu_project', on:() => notSetup() || altSecili('baglantilar') === 'masa', target:() => onCanvas() ? deliveryPill() : inRail('[data-agactuval]'), gotIt:() => onCanvas()},
];
// what the card must not sit on: the page's controls and the stop's own button
const CONTROLS = '#icerik button, #icerik a, #icerik input, #icerik textarea, #icerik select, #icerik iframe';
function covers(x, y, w, h, target){
  const hit = r => r.width > 0 && r.left < x + w && r.right > x && r.top < y + h && r.bottom > y;
  let n = target && hit(target.getBoundingClientRect()) ? 1000 : 0;
  for(const el of document.querySelectorAll(CONTROLS)) if(hit(el.getBoundingClientRect())) n++;
  return n;
}
// the first place that covers least; the card stays put unless another place is really better
function place(w, h, target){
  const m = 16, right = innerWidth - w - m, bottom = innerHeight - h - m, L = [];
  if(target){ const r = target.getBoundingClientRect(), left = Math.max(m, Math.min(right, r.left)), side = Math.max(m, Math.min(bottom, r.top));
    if(r.right + 12 + w + m < innerWidth) L.push([r.right + 12, side]);
    if(r.bottom + 12 + h + m < innerHeight) L.push([left, r.bottom + 12]);
    if(r.top - h - 12 > m) L.push([left, r.top - h - 12]); }
  L.push([right, bottom], [right, m], [m, bottom]);
  const score = L.map(([x, y]) => covers(x, y, w, h, target)), best = score.indexOf(Math.min(...score));
  const nowX = parseFloat(card.style.left), nowY = parseFloat(card.style.top);
  return !isNaN(nowX) && card.isConnected && covers(nowX, nowY, w, h, target) <= score[best] ? [nowX, nowY] : L[best];
}
let i = -1, ring = null, card = null, timer = null, missed = 0, current = null;
function hide(){ if(ring) ring.remove(); if(card) card.remove(); ring = card = current = null; }
function close(){ clearInterval(timer); timer = null; document.removeEventListener('click', onClick, true); hide(); i = -1; }
function finish(sayIt){ yerel.koy(KEY, JSON.stringify({end: 1})); close(); if(sayIt) tost(T('tu_done')); }
function next(){ i += 1; missed = 0; current = null; if(i >= STOPS.length) return finish(true); yerel.koy(KEY, JSON.stringify({i})); tick(); }
function onClick(e){
  if(!current || !current.contains(e.target) || (card && card.contains(e.target))) return;
  const s = STOPS[i];
  if(current.matches(PHONE_MENU) || s.judged || s.gotIt) return;  // the drawer only opens; a sentence is judged in tick; "Got it" has its button
  if(s.after) setTimeout(s.after, 0);
  setTimeout(next, 0);
}
function drawCard(s, target){
  if(!card){ card = document.createElement('aside'); card.id = 'ilk-tur'; card.className = 'panel'; card.setAttribute('role', 'status');
    card.style.cssText = 'position:fixed;z-index:96;width:min(320px,calc(100vw - 32px));margin:0;padding:14px 16px;box-shadow:0 12px 40px rgba(0,0,0,.35)';
    card.addEventListener('click', e => { if(e.target.closest('[data-tur-atla]')) return finish(true); if(e.target.closest('[data-tur-tamam]')) next(); });
    document.body.appendChild(card); }
  const key = !target && s.waitText ? s.waitText : typeof s.text === 'function' ? s.text() : s.text, got = s.gotIt && s.gotIt();
  const h = `<div class="etiket">${esc(T('tu_step', i + 1, STOPS.length))}${target && !got ? ' · ' + esc(T('tu_do')) : ''}</div><p style="margin:6px 0 10px" data-tur-metin>${esc(T(key))}</p>
    <div class="dugmeler" style="margin:0">${got ? `<button type="button" class="dug kucuk" data-tur-tamam="1">${esc(T('tu_gotIt'))}</button>` : ''}<button type="button" class="metin-dug" data-tur-atla="1">${esc(T('tu_skip'))}</button></div>`;
  if(card.dataset.h !== h){ card.innerHTML = h; card.dataset.h = h; }
  card.dataset.durak = String(i);
  const [x, y] = place(card.offsetWidth, card.offsetHeight, target);
  card.style.left = x + 'px'; card.style.top = y + 'px';
}
function drawRing(target){
  if(!target){ if(ring) ring.hidden = true; return; }
  if(!ring){ ring = document.createElement('div'); ring.id = 'ilk-tur-halka'; ring.setAttribute('aria-hidden', 'true');
    ring.style.cssText = 'position:fixed;z-index:95;pointer-events:none;border:2px solid var(--vurgu);border-radius:var(--r-2);box-shadow:0 0 0 4px var(--secili)'; document.body.appendChild(ring); }
  ring.hidden = false; const r = target.getBoundingClientRect(), p = 4;
  Object.assign(ring.style, {left: r.left - p + 'px', top: r.top - p + 'px', width: r.width + 2 * p + 'px', height: r.height + 2 * p + 'px'});
}
function tick(){
  if(i < 0 || document.getElementById('kip-tanis') || document.getElementById('ilk')) return;
  const s = STOPS[i];
  if(!s.on()){ missed = 0; return hide(); }  // the person is elsewhere: wait, keep the place
  if(s.pass && s.pass()) return next();
  const t = s.target(), waiting = !!(s.waiting && s.waiting());
  if(!t && !waiting){ if(++missed > 6) next(); return; }  // not on this screen: pass over it, never break
  missed = 0; current = t; drawRing(t); drawCard(s, t);
}
function open(at){ close(); i = at; missed = 0; document.addEventListener('click', onClick, true); timer = setInterval(tick, 300); tick(); }
window.ilkTur = {
  start(){ yerel.koy(KEY, JSON.stringify({i: 0})); open(0); },
  offer(){ if(!read()) this.start(); },  // once: a person who saw or skipped it is never sent back in
};
// a reload in the middle of the tour carries on from the same stop
const base0 = window.baslat;
window.baslat = async function(){ const r = await base0.apply(this, arguments); const st = read(); if(st && typeof st.i === 'number') open(st.i); return r; };
})();
