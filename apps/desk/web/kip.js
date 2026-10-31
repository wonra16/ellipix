/* Ellipix · view mode (K10, K18; RAPOR-E 3.2, 3.8, 5 #6): Simple or Full, picked by the person, remembered on this device.
   Full is the screen as it always was: nothing here moves anything unless the mode is Simple, and the only additions are
   the switch itself and its Settings rows. Simple keeps every function: rarely used controls fold behind "More", every
   address still opens, the canvas is left alone (owner: its use never changes). A brand new person is asked once; the
   answer recommends, the person picks. Folding is DOM-only and redone after each draw, so switching just redraws. */
sozlukEkle({
tr:{ kp_simple:'Sade', kp_full:'Tam', kp_switch:'Görünüm kipi', kp_modeNote:'Sade: aynı işler, daha az düğme; az kullanılanlar “Daha fazla”nın arkasında. Tam: her şey ekranda. Seçimin bu cihazda kalır.',
  kp_more:'Daha fazla', kp_less:'Daha az', kp_tech:'Ajanın teknik satırları', kp_techOnly:'Yalnız gerekirse göster', kp_techNote:'Ajan takılınca ya da sen masasını açınca görünür; okuma, yazma, komut sayıları ve adım listesi başka zaman yer kaplamaz.',
  kp_tour:'İlk tur', kp_tourAgain:'Turu yeniden başlat',
  kp_askHead:'Seni biraz tanıyayım', kp_askP:'Cevabına göre bir görünüm öneririm, seçim senin.',
  kp_askNew:['İlk kez kullanıyorum, kod bilmiyorum','Bana yol göster'], kp_askUsed:['Bu tür araçları kullandım','Her şey ekranda olsun'],
  kp_offerHead:'Sana Sade görünümü öneriyorum', kp_offerP:'Aynı işleri yaparsın, ekranda daha az düğme olur. Az kullanılanlar “Daha fazla”nın arkasında durur. İstediğin an üstten Tam’a geçersin.',
  kp_offerYes:'Sade ile başla', kp_offerNo:'Tam kalsın', kp_cardsHead:'Ne yapmak istiyorsun?', kp_ownAnswer:'Ya da kendi cevabını yaz', kp_addToSentence:'Cümleme ekle', kp_optional:'isteğe bağlı', kp_clear:'Seçimi kaldır',
  kp_focus:[{id:'reels',pack:'video',baslik:'Kısa video (Reels, TikTok)',ozet:'İşletmen ya da ürünün için dikey kısa video',cumle:"İşletmem için Reels ve TikTok'a kısa dikey video"},
    {id:'tanitim',pack:'video',baslik:'Tanıtım filmi',ozet:'İşini anlatan 30 saniyelik film',cumle:'İşletmemi anlatan 30 saniyelik tanıtım filmi'},
    {id:'kurgu',pack:'video',baslik:'Video kurgu',ozet:'Çektiklerini kes, müzik ve yazı ekle',cumle:'Elimdeki videoları kurgula: kes, müzik ve yazı ekle'},
    {id:'marka',pack:'tasarim',baslik:'Logo, marka, görsel',ozet:'Logo, renkler, afiş ve görseller',cumle:'İşletmem için logo ve marka kimliği'},
    {id:'sosyal',pack:'icerik-uretimi',baslik:'Sosyal medya içeriği',ozet:'Ne paylaşacağın ve gönderilerin',cumle:'Hesabım için sosyal medya içeriği'}] },
en:{ kp_simple:'Simple', kp_full:'Full', kp_switch:'View mode', kp_modeNote:'Simple: the same work with fewer buttons; rarely used ones sit behind “More”. Full: everything on the screen. Your choice stays on this device.',
  kp_more:'More', kp_less:'Less', kp_tech:'The agent’s technical lines', kp_techOnly:'Show only when needed', kp_techNote:'They appear when an agent is stuck or when you open its desk; read, write and command counts and the step list take no room otherwise.',
  kp_tour:'First tour', kp_tourAgain:'Start the tour again',
  kp_askHead:'Let me get to know you', kp_askP:'Your answer suggests a view; the choice is yours.',
  kp_askNew:['This is my first time, I do not code','Show me the way'], kp_askUsed:['I have used tools like this','Keep everything on the screen'],
  kp_offerHead:'I suggest the Simple view', kp_offerP:'You do the same work with fewer buttons on the screen. Rarely used ones sit behind “More”. Switch to Full from the top any time.',
  kp_offerYes:'Start with Simple', kp_offerNo:'Keep Full', kp_cardsHead:'What do you want to make?', kp_ownAnswer:'Or write your own answer', kp_addToSentence:'Add to my sentence', kp_optional:'optional', kp_clear:'Clear the choice',
  kp_focus:(() => { const vid = {soru:'Who is the video for, and what should they feel?', secenekler:['People nearby: "I will drop by"','New people: "what is this"','Regulars: "I will buy again"']};
    return [{id:'reels',pack:'video',baslik:'Short video (Reels, TikTok)',ozet:'A short vertical video for your shop or product',cumle:'A short vertical video for Reels and TikTok for my business',...vid},
    {id:'tanitim',pack:'video',baslik:'Promo film',ozet:'A 30-second film about what you do',cumle:'A 30-second promo video about my business',...vid},
    {id:'kurgu',pack:'video',baslik:'Video editing',ozet:'Cut your clips, add music and text',cumle:'Edit my videos: cut them, add music and text',...vid},
    {id:'marka',pack:'tasarim',baslik:'Logo, brand, visuals',ozet:'A logo, colours, posters and images',cumle:'A logo and brand kit for my business',soru:'How should this brand feel?',secenekler:['Warm and close','Serious and trusted','Lively and young']},
    {id:'sosyal',pack:'icerik-uretimi',baslik:'Social media content',ozet:'What to share, and the posts themselves',cumle:'Social media content for my account',soru:'Which channel?',secenekler:['Instagram','LinkedIn','X','Short video']}]; })() }
});
(() => {
const MODE = 'ellipix-kip', ONLY_NEEDED = 'ellipix-yalniz-gerekirse', IS_NEW = 'ellipix-kip-yeni', ASKED = 'ellipix-kip-soruldu', OPEN_FOLDS = 'ellipix-kip-acik';
const root = document.documentElement;
const simple = () => root.dataset.kip === 'sade';
function apply(){
  const m = yerel.al(MODE), n = yerel.al(ONLY_NEEDED);
  if(m === 'sade') root.dataset.kip = 'sade'; else delete root.dataset.kip;
  root.toggleAttribute('data-yalniz', n ? n === '1' : m === 'sade');  // unset follows the mode; Full stays as it was
}
apply();
// existing tokens only (#507): no new colour, font or size
const css = document.createElement('style');
css.textContent = `
html[data-kip] [data-kiphide]{display:none!important}
html[data-kip] #fikir-ac{display:none}
html[data-kip] .yn-yaz-alt{justify-content:flex-end}
.kip-sec{margin-right:8px;flex:none}
@media (max-width:600px){.kip-sec{display:none}}
.kip-daha{margin:6px 0}
.kip-daha>summary{cursor:pointer}
#menu .kip-daha{margin:0}
#menu .kip-daha>summary{list-style:none}
#menu .kip-daha>summary::-webkit-details-marker{display:none}
#menu .kip-daha>summary::before{content:"\\25B8";display:inline-block;width:18px;text-align:center}
#menu .kip-daha[open]>summary::before{content:"\\25BE"}
.yn-ornek[aria-pressed="true"]{border-color:var(--vurgu);background:var(--secili)}
.kip-kartlar{margin:0 0 14px}
.kip-kartlar .yn-ornekler{grid-template-columns:repeat(auto-fill,minmax(200px,1fr))}
.kip-kart-soru{margin-top:10px;padding:12px 14px}
.kip-kart-soru input{width:100%;margin-top:8px}
html[data-yalniz] .adim-liste,html[data-yalniz] .ap-masa:not(.g-stuck):not(.g-needs_you):not(.secili) .ap-alt,html[data-yalniz] .ap-masa:not(.g-stuck):not(.g-needs_you):not(.secili) .ap-dosyalar{display:none}
.kip-tanis{position:fixed;left:50%;top:14vh;transform:translateX(-50%);width:min(520px,calc(100vw - 32px));max-height:76vh;overflow:auto;z-index:97;box-shadow:0 18px 60px rgba(0,0,0,.35)}
.kip-tanis .secenekler{grid-template-columns:1fr}`;
document.head.appendChild(css);

/* folding, simple mode only */
const openFolds = () => { try{ return JSON.parse(sessionStorage.getItem(OPEN_FOLDS) || '{}'); }catch(_){ return {}; } };
function remember(key, on){ const o = openFolds(); o[key] = on; try{ sessionStorage.setItem(OPEN_FOLDS, JSON.stringify(o)); }catch(_){ } }
// moves items into one "More" <details> at the place of `at` (default: the first item); their click wiring stays intact
function foldInto(items, key, {at, summaryClass = 'etiket', forceOpen = false} = {}){
  const L = items.filter(x => x && !x.closest('.kip-daha'));
  if(!L.length) return;
  const d = document.createElement('details'); d.className = 'kip-daha'; d.dataset.kipfold = key;
  d.open = forceOpen || !!openFolds()[key];
  d.innerHTML = `<summary class="${summaryClass}"><span class="ad">${esc(T('kp_more'))}</span></summary>`;
  (at || L[0]).before(d); d.append(...L);
  d.addEventListener('toggle', () => remember(key, d.open));
}
// a row of choices: the first ones and the current one stay, the rest wait behind a More button; each keeps its address
function foldRow(row, items, keep, key){
  if(items.filter(b => !keep(b)).length < 2) return;
  const on = !!openFolds()[key];
  items.forEach(b => { const hide = !on && !keep(b); if(b.hasAttribute('data-kiphide') !== hide) b.toggleAttribute('data-kiphide', hide); });
  let m = row.querySelector(':scope > [data-kipmore]');
  if(!m){ m = document.createElement('button'); m.type = 'button'; m.className = 'cip kucuk'; m.dataset.kipmore = key; row.append(m); }
  if(m.textContent !== T(on ? 'kp_less' : 'kp_more')) m.textContent = T(on ? 'kp_less' : 'kp_more');
}
const isCurrent = b => b.classList.contains('on') || b.getAttribute('aria-pressed') === 'true' || b.getAttribute('aria-selected') === 'true';
const SETTINGS_MAIN = ['genel', 'gorunum', 'ajan', 'baglantilar', 'hesap'];
function foldRail(){
  const m = document.getElementById('menu'); if(!m) return;
  const L = ['radar', 'bilgi', 'arsiv', 'baglantilar'].map(b => m.querySelector(`:scope > [data-b="${b}"]`));
  foldInto(L, 'ray', {at: m.querySelector(':scope > .ray-bosluk'), summaryClass: 'ana-oge', forceOpen: L.some(b => b && b.classList.contains('on'))});
}
function foldPage(){
  const k = document.getElementById('icerik'); if(!k) return;
  const yaz = k.querySelector('.yn-yaz');
  if(yaz) foldInto(['[data-rota="yn-yol"]', '[data-rota="yn-baslangic"]', ':scope > details', '.yn-yaz-alt .yn-turler'].map(s => yaz.querySelector(s)), 'yeni-yaz');
  foldInto([k.querySelector('.yn-sag .yn-hazir')], 'yeni-hazir');
  const rows = new Map();
  k.querySelectorAll('[data-altsekme]').forEach(b => rows.set(b.parentElement, [...(rows.get(b.parentElement) || []), b]));
  rows.forEach((L, row) => foldRow(row, L, b => L.indexOf(b) < 4 || isCurrent(b), 'sekme-' + sekme));
  const sol = k.querySelector('#ayar-pen .ay-sol');
  if(sol){ const L = [...sol.querySelectorAll(':scope > [data-aybolum], :scope > [data-ayargit]')];
    foldRow(sol, L, b => SETTINGS_MAIN.includes(b.dataset.aybolum || b.dataset.ayargit) || isCurrent(b), 'ayar-menu'); }
}

/* the switch in the top bar (the canvas has its own bar: it never shows there; a phone has no room: Settings only) and in Settings › Appearance */
const segButtons = () => ['sade', 'tam'].map(m => { const on = simple() === (m === 'sade');
  return `<button type="button" data-kipset="${m}" class="${on ? 'on' : ''}" aria-pressed="${on}">${esc(T(m === 'sade' ? 'kp_simple' : 'kp_full'))}</button>`; }).join('');
function drawSwitch(){
  const anchor = document.getElementById('bildir'); if(!anchor) return;
  let s = document.getElementById('kip-sec');
  if(!s){ s = document.createElement('span'); s.id = 'kip-sec'; s.className = 'dil kip-sec'; s.setAttribute('role', 'group'); anchor.before(s); }
  s.setAttribute('aria-label', T('kp_switch'));
  const h = segButtons(); if(s.dataset.h !== h){ s.innerHTML = h; s.dataset.h = h; }
}
function drawSettings(){
  const pane = document.querySelector('#ayar-pen .ay-ic'), on = document.querySelector('#ayar-pen .ay-sol [data-aybolum="gorunum"][aria-selected="true"]');
  if(!pane || !on || !pane.querySelector('h2') || pane.querySelector('#kip-ayar')) return;
  pane.insertAdjacentHTML('beforeend', `<div id="kip-ayar" data-rota="kip-ayar"><div class="ay-sat"><span>${esc(T('kp_switch'))}</span><span class="dil">${segButtons()}</span></div><p class="soluk">${esc(T('kp_modeNote'))}</p>
    <div class="ay-sat"><span>${esc(T('kp_tech'))}</span><span><label class="anahtar"><input type="checkbox" id="kip-yalniz"${root.hasAttribute('data-yalniz') ? ' checked' : ''}><span>${esc(T('kp_techOnly'))}</span></label></span></div><p class="soluk">${esc(T('kp_techNote'))}</p>
    <div class="ay-sat"><span>${esc(T('kp_tour'))}</span><span><button type="button" class="dug ikinci kucuk" data-kiptur="1">${esc(T('kp_tourAgain'))}</button></span></div></div>`);
}
/* starter cards on the empty New job page (RAPOR-E 3.2): video, editing and design first (#508), every other pack behind
   More, one short question, "add to my sentence". The person sees the text and edits it before anything starts. */
let packs = null, picked = null, answer = '';
// a focus card: the person's words on top of its pack (its question, its choices); a desk without that pack still has the card
window.kipFocusCards = L => T('kp_focus').map(f => ({...(L.find(x => x.ad === f.pack) || {soru:'', secenekler:[]}), ...f, ad:'odak-' + f.id}));
const LAST = ['akademik', 'hukuk', 'muhasebe'];  // the trades close the list
const allCards = () => { const F = window.kipFocusCards(packs), on = new Set(F.map(f => f.pack));
  return {focus:F, rest:packs.filter(p => !on.has(p.ad)).sort((a, b) => LAST.includes(a.ad) - LAST.includes(b.ad))}; };
function drawCards(){
  const slot = document.querySelector('[data-rota="yn-paket-kartlar"]'); if(!slot) return;
  if(!packs){ packs = []; fetch('/api/v2/plan/starters').then(r => r.json()).then(j => { packs = (j.data || {}).paketler || []; run(); }, () => {}); return; }
  const stamp = `${packs.length}|${picked}|${answer}`; if(slot.dataset.h === stamp) return;
  slot.dataset.h = stamp;
  const card = p => `<button type="button" class="yn-ornek" data-kippack="${esc(p.ad)}" aria-pressed="${picked === p.ad}"><b>${esc(p.baslik)}</b><span>${esc(kisalt(p.ozet, 70))}</span></button>`;
  const {focus, rest} = allCards(), all = [...focus, ...rest], p = all.find(x => x.ad === picked), first = innerWidth < 600 ? 3 : focus.length;  // a phone keeps the sentence box in reach
  slot.className = 'kip-kartlar';
  slot.innerHTML = `<div class="etiket">${esc(T('kp_cardsHead'))}</div><div class="yn-ornekler">${all.slice(0, first).map(card).join('')}</div>
    ${all.length > first ? `<details class="kip-daha" data-kipfold="yeni-kart"${openFolds()['yeni-kart'] ? ' open' : ''}><summary class="etiket">${esc(T('kp_more'))}</summary><div class="yn-ornekler">${all.slice(first).map(card).join('')}</div></details>` : ''}
    ${p ? `<div class="panel kip-kart-soru" data-rota="yn-paket-soru">${p.soru ? `<label class="b-kucuk" for="kip-cevap">${esc(p.soru)} <span class="soluk">(${esc(T('kp_optional'))})</span></label>` : ''}
      <div class="dugmeler" style="margin:8px 0 0">${p.secenekler.map(s => `<button type="button" class="cip kucuk${s === answer ? ' on' : ''}" aria-pressed="${s === answer}" data-kipanswer="${esc(s)}">${esc(s)}</button>`).join('')}</div>
      <input id="kip-cevap" value="${esc(answer)}" placeholder="${esc(T('kp_ownAnswer'))}">
      <div class="dugmeler" style="margin:8px 0 0"><button type="button" class="dug ikinci kucuk" data-kipadd="1">${esc(T('kp_addToSentence'))}</button><button type="button" class="metin-dug" data-kipkaldir="1">${esc(T('kp_clear'))}</button></div></div>` : ''}`;
}
function run(){
  drawSettings();
  if(!simple()) return;
  foldPage(); drawCards();
}
async function setMode(m){
  const box = document.getElementById('ekle-cumle'), kept = box && box.value;
  yerel.koy(MODE, m === 'sade' ? 'sade' : 'tam'); apply();
  window.menuCiz(); await window.ciz();  // a fresh draw is the unfolded screen
  const b = document.getElementById('ekle-cumle'); if(b && kept) b.value = kept;
}
window.kipSec = setMode; window.kipSade = simple;
document.addEventListener('click', e => {
  const set = e.target.closest('[data-kipset]'); if(set) return setMode(set.dataset.kipset);
  const more = e.target.closest('[data-kipmore]'); if(more){ remember(more.dataset.kipmore, !openFolds()[more.dataset.kipmore]); return run(); }
  if(e.target.closest('[data-kiptur]')) return window.ilkTur && window.ilkTur.start();
  const pack = e.target.closest('[data-kippack]'); if(pack){ picked = picked === pack.dataset.kippack ? null : pack.dataset.kippack; answer = ''; return drawCards(); }
  if(e.target.closest('[data-kipkaldir]')){ picked = null; answer = ''; return drawCards(); }
  const ans = e.target.closest('[data-kipanswer]'); if(ans){ answer = answer === ans.dataset.kipanswer ? '' : ans.dataset.kipanswer; return drawCards(); }
  if(e.target.closest('[data-kipadd]')){ const c = allCards(), p = [...c.focus, ...c.rest].find(x => x.ad === picked), i = document.getElementById('ekle-cumle'); if(!p || !i) return;
    const a = (document.getElementById('kip-cevap').value || '').trim(), s = a ? `${p.cumle}: ${a}.` : `${p.cumle}.`;
    i.value = i.value.trim() ? `${i.value.trim()} ${s}` : s; picked = null; answer = ''; drawCards(); i.focus(); }
});
document.addEventListener('change', e => { if(e.target.id === 'kip-yalniz'){ yerel.koy(ONLY_NEEDED, e.target.checked ? '1' : '0'); apply(); } });

/* a brand new person, once: the answer recommends, the person picks; an existing desk never sees this */
const NOVICE = /kod bilm|ilk kez|yeni ba[sş]l|acemi|never coded|do not code|first time/i;
async function cardSaysNovice(){  // a person card filled by the "get to know me" chat answers the question already
  try{ const k = await (await fetch('/api/v2/person-card')).json(); return ((k.kart || {}).satirlar || []).some(x => NOVICE.test(x.value || '')); }catch(_){ return false; }
}
function meetDraw(step){
  let d = document.getElementById('kip-tanis');
  if(!d){ d = document.createElement('section'); d.id = 'kip-tanis'; d.className = 'panel kip-tanis'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); d.setAttribute('aria-labelledby', 'kip-tanis-bas'); document.body.appendChild(d);
    d.addEventListener('click', e => { const b = e.target.closest('[data-kipmeet]'); if(!b) return; const k = b.dataset.kipmeet;
      if(k === 'new') return meetDraw('offer');
      meetDone(k === 'simple' ? 'sade' : 'tam'); }); }
  const opt = (k, L) => `<button type="button" class="secenek" data-kipmeet="${k}"><b>${esc(L[0])}</b><span>${esc(L[1])}</span></button>`;
  d.innerHTML = step === 'offer'
    ? `<h2 class="b-orta" id="kip-tanis-bas">${esc(T('kp_offerHead'))}</h2><p>${esc(T('kp_offerP'))}</p><div class="dugmeler"><button type="button" class="dug kucuk" data-kipmeet="simple">${esc(T('kp_offerYes'))}</button><button type="button" class="dug ikinci kucuk" data-kipmeet="full">${esc(T('kp_offerNo'))}</button></div>`
    : `<h2 class="b-orta" id="kip-tanis-bas">${esc(T('kp_askHead'))}</h2><p class="soluk">${esc(T('kp_askP'))}</p><div class="secenekler">${opt('new', T('kp_askNew'))}${opt('used', T('kp_askUsed'))}</div>`;
  (d.querySelector('button') || d).focus();
}
async function meetDone(m){
  yerel.koy(ASKED, '1'); const d = document.getElementById('kip-tanis'); if(d) d.remove();
  await setMode(m);
  if(window.ilkTur) window.ilkTur.offer();
}
async function meet(){
  try{ const r = await fetch('/api/v2/first-run'); if(r.ok && (await r.json()).yeni) yerel.koy(IS_NEW, '1'); }catch(_){ }
  if(yerel.al(IS_NEW) !== '1' || yerel.al(ASKED)) return;
  // after the first-run steps and any other first question: one layer at a time
  const wait = setInterval(async () => { if(document.getElementById('ilk') || document.querySelector('#sihirbaz.acik') || document.getElementById('baslangic')) return;
    clearInterval(wait); meetDraw(await cardSaysNovice() ? 'offer' : 'ask'); }, 400);
}

const menu0 = window.menuCiz;
window.menuCiz = function(){ const r = menu0.apply(this, arguments); if(simple()) foldRail(); drawSwitch(); return r; };
const base0 = window.baslat;
window.baslat = async function(){ const r = await base0.apply(this, arguments);
  new MutationObserver(run).observe(document.getElementById('icerik'), {childList:true, subtree:true});
  window.menuCiz(); run(); meet(); return r; };
})();
