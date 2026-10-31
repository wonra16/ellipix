/* Ellipix · Connections › Agent desk: the office view (RAPOR-E #5, #15; K5, K12). Rooms are the job's stages, each agent
   stands in the room of the card it is on and walks when that changes; the person sits here too, with what waits for
   them. Everything comes from /api/v2/agent-panel through ajan-panel.js, which owns the words and the polling.
   The figures keep one DOM node across polls, so a hover or a click is never lost to a redraw. */
(() => {
const ODALAR = ['you', 'research', 'plan', 'script', 'visual', 'make', 'edit', 'check', 'delivery', 'result', 'free'], DURAN = ['research', 'script', 'visual', 'edit', 'check', 'delivery'];  // a video job's stages stay on the floor; the others open when someone is in them
const BITEN_SN = 60, YURU_MS = 900, KAPALI = ['bitti', 'iptal', 'arsiv'];
const FIG = new Map(), SON = new Map();  // session -> {el, oda}; agent name -> the room it was last in, so a new run walks from there
const MASA = '<svg class="of-masa" viewBox="0 0 104 30" aria-hidden="true" focusable="false"><rect x="2" y="20" width="100" height="3" fill="currentColor"/><rect x="10" y="23" width="3" height="7" fill="currentColor"/><rect x="91" y="23" width="3" height="7" fill="currentColor"/><rect class="of-ekran" x="60" y="4" width="28" height="13" stroke-width="2"/><rect x="72" y="17" width="4" height="3" fill="currentColor"/></svg>';
const yaz = (el, h) => { if(el._h !== h){ el._h = h; el.innerHTML = h; } };
const dur = (el, k, v) => { if(v){ if(el.dataset[k] !== v) el.dataset[k] = v; } else delete el.dataset[k]; };
/* who stands in the office: anyone at work, a stuck run whose card is still open (newest per card), a run that just ended */
function ofistekiler(d){
  const kart = new Set(), calisan = new Set(), out = [];
  for(const a of d.agents){
    const biten = ['done', 'stopped'].includes(a.group), takili = a.group === 'stuck' && !a.live;
    if(!biten && !takili){ out.push(a); calisan.add(a.name); if(a.card) kart.add(a.card); continue; }
    if(biten && a.ended_ago != null && a.ended_ago < BITEN_SN && !calisan.has(a.name)) out.push(a);
    if(takili && a.card && !kart.has(a.card) && !KAPALI.includes(a.card_state)){ kart.add(a.card); out.push(a); }
  }
  return out;
}
const odaOf = a => ['stuck', 'needs_you'].includes(a.group) ? 'you' : a.room || 'free';  // who needs the person walks to the person's desk
function kabuk(k, P){
  if(k.firstChild) return;
  k.innerHTML = `<p class="of-bos" hidden><span></span> <span class="of-bosdug"></span></p><div class="of-harita">${ODALAR.map(o => `${o === 'research' ? '<div class="of-odalar">' : ''}<section class="of-oda" data-oda="${o}" aria-label="${esc(P('of_oda')[o])}"><div class="etiket">${esc(P('of_oda')[o])}</div><div class="of-kisiler"></div><div class="of-sira soluk"></div>${o === 'you' ? '<div class="of-sende"></div>' : MASA.replace('class="of-masa"', 'class="of-masa of-bosmasa"')}</section>`).join('')}</div></div>`;
}
function figur(a){
  let f = FIG.get(a.id);
  if(!f){
    const el = document.createElement('div');
    el.className = 'of-kisi'; el.dataset.ofajan = a.id;
    el.innerHTML = `<button type="button" class="of-ana"><span class="of-balon" aria-hidden="true"></span><span class="of-soz" aria-hidden="true"></span><span class="of-sahne"><span class="of-yuz"></span>${MASA}<span class="of-isaret" aria-hidden="true"></span></span><span class="of-ad"></span><span class="of-simdi soluk"></span><span class="of-durum"></span></button><span class="of-dugmeler"></span>`;
    f = {el, oda:''}; FIG.set(a.id, f);
  }
  return f;
}
function doldur(f, a, H){
  const el = f.el, ana = el.querySelector('.of-ana'), g = H.grup(a), soz = H.soz(a), acik = a.project && a.card;
  dur(el, 'durum', g);
  ana.setAttribute('aria-label', soz);
  yaz(el.querySelector('.of-balon'), esc(soz));
  yaz(el.querySelector('.of-soz'), esc(H.kisaSoz(a)));
  yaz(el.querySelector('.of-yuz'), H.yuz(a, 44));
  yaz(el.querySelector('.of-ad'), esc(a.name));
  yaz(el.querySelector('.of-simdi'), esc(a.title || H.sonSatir(a)));
  yaz(el.querySelector('.of-durum'), `<span class="cip kucuk durgun ${H.cipRenk[g] || ''}">${esc(H.P('ap_g')[g] || '')}</span>`);
  yaz(el.querySelector('.of-isaret'), g === 'working' ? '<i></i><i></i><i></i>' : g === 'silent' ? '…' : ['stuck', 'needs_you'].includes(g) ? '!' : '');
  dur(ana, 'projegit', acik ? a.project : ''); dur(ana, 'kart', acik ? a.card : ''); dur(ana, 'apsec', acik ? '' : a.id);
  yaz(el.querySelector('.of-dugmeler'), (acik ? `<button type="button" class="metin-dug" data-apsec="${esc(a.id)}">${esc(H.P('of_ayrinti'))}</button>` : '') + (a.live && !a.outside && g !== 'stopped' ? `<button type="button" class="metin-dug" data-apdurdur="${esc(a.id)}">${esc(H.P('ap_durdur'))}</button>` : ''));
}
/* FLIP: from where it was on screen to where the layout now puts it; prefers-reduced-motion goes there at once */
function yuru(el, once, odaDegisti){
  if(!once || !once.width || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  const r = el.getBoundingClientRect(), dx = once.left - r.left, dy = once.top - r.top;
  if(!r.width || (Math.abs(dx) < 1 && Math.abs(dy) < 1)) return;
  const yol = el.animate([{transform:`translate(${dx}px,${dy}px)`}, {transform:'none'}], {duration:YURU_MS, easing:'cubic-bezier(.4,0,.2,1)'});
  if(!odaDegisti) return;
  el.classList.add('yuruyor');
  const adim = el.querySelector('.of-yuz').animate([{transform:'none'}, {transform:'translateY(-5px)'}, {transform:'none'}], {duration:280, iterations:Infinity});
  yol.onfinish = yol.oncancel = () => { adim.cancel(); el.classList.remove('yuruyor'); };
}
function benim(k, d, H){
  const p = d.person, P = H.P, ben = k.querySelector('[data-oda=you] .of-kisiler');
  let e = ben.querySelector('[data-ofben]');
  if(!e){ e = document.createElement('div'); e.className = 'of-kisi'; e.dataset.ofben = ''; ben.prepend(e); }
  const prof = window.profilAl ? window.profilAl() : {}, ad_ = typeof benAd === 'function' ? benAd() : P('ap_ben');
  yaz(e, `<div class="of-ana"><span class="of-sahne"><span class="of-yuz">${window.avatar ? window.avatar({...prof, ad:ad_}, 44) : ''}</span>${MASA}</span><span class="of-ad">${esc(ad_)}</span><span class="of-simdi soluk">${esc(H.bekleyen ? P('ap_benVar', H.bekleyen) : P('ap_benBos'))}</span></div>`);
  const T_ = (d.teammates || []).map(t => t.id + t.name).join();
  [...ben.querySelectorAll('[data-ofarkadas]')].forEach(x => { if(x.dataset.ofarkadas !== T_) x.remove(); });
  if(T_ && !ben.querySelector('[data-ofarkadas]')) (d.teammates || []).forEach(t => { const x = document.createElement('div'); x.className = 'of-kisi'; x.dataset.ofarkadas = T_; x.innerHTML = `<div class="of-ana"><span class="of-sahne"><span class="of-yuz">${window.avatar ? window.avatar({ad:t.name}, 44) : ''}</span>${MASA}</span><span class="of-ad">${esc(t.name)}</span><span class="of-simdi soluk">${esc(P('ap_arkadas'))}</span></div>`; e.after(x); });
  // who asks stands here with the job it asks for; only what belongs to no figure stays a general line
  const soran = d.agents.filter(a => a.group === 'needs_you'), sahipsiz = p.approvals - soran.reduce((n, a) => n + (a.approvals || []).length, 0);
  yaz(k.querySelector('.of-sende'), [
    ...soran.map(a => `<button type="button" class="dug kucuk ikinci of-is" ${a.project && a.card ? `data-projegit="${esc(a.project)}" data-kart="${esc(a.card)}"` : `data-apsec="${esc(a.id)}"`}>${esc(P('of_izin', a.name, a.title))}</button>`),
    sahipsiz > 0 ? `<button type="button" class="dug kucuk ikinci of-is" data-git="bugun">${esc(P('of_onay', sahipsiz))}</button>` : '',
    p.conflicts ? `<span class="of-is">${esc(P('of_cak', p.conflicts))}</span>` : '',
    ...(p.own_cards || []).map(c => `<button type="button" class="dug kucuk ikinci of-is" data-projegit="${esc(c.project)}" data-kart="${esc(c.id)}">${esc(P(c.recipe ? 'of_tarif' : 'of_isin', c.title))}</button>`),
  ].join(''));
}
/* nobody at work: one warm line and the one next thing, never an empty floor; outlined, since this strip sits on every
   screen and the screen's own main button keeps the one fill (cekirdek.js tekAna) */
function bosSoz(bos, d, H){
  const P = H.P, kendi = (d.person.own_cards || [])[0], dug = (a, s) => `<button type="button" class="dug kucuk ikinci" ${a}>${esc(P(s))}</button>`;
  const [soz, btn] = !d.helper_ready ? [P('of_bosBagla'), dug('data-git="baglantilar" data-altgit="ajanlar"', 'of_bagla')]
    : H.bekleyen ? [P('of_bosBekle', H.bekleyen), dug('data-git="bugun"', 'of_bosBak')]
    : kendi ? [P('of_bosKendi', kendi.title), dug(`data-projegit="${esc(kendi.project)}" data-kart="${esc(kendi.id)}"`, 'of_bosAc')]
    : [P('of_bosHazir'), typeof BOLUM !== 'undefined' && BOLUM.yeni ? dug('data-git="yeni"', 'of_bosYeni') : ''];
  yaz(bos.firstElementChild, esc(soz)); yaz(bos.querySelector('.of-bosdug'), btn);
}
window.ofisCiz = (k, d, H) => {
  kabuk(k, H.P);
  const L = ofistekiler(d), oda = o => k.querySelector(`[data-oda="${o}"]`), kisi = o => oda(o).querySelector('.of-kisiler');
  const once = new Map([...FIG].map(([id, f]) => [id, f.el.getBoundingClientRect()]));
  const var_ = new Set(L.map(a => a.id));
  for(const [id, f] of FIG) if(!var_.has(id)){ f.el.remove(); FIG.delete(id); }
  const degisti = new Set();
  for(const a of L){
    const f = figur(a), hedef = odaOf(a);
    if(f.oda !== hedef){
      const nereden = f.oda || SON.get(a.name);
      if(!f.oda && nereden && nereden !== hedef) once.set(a.id, oda(nereden).getBoundingClientRect());
      if(nereden && nereden !== hedef) degisti.add(a.id);
      kisi(hedef).appendChild(f.el); f.oda = hedef; SON.set(a.name, hedef);
    }
    doldur(f, a, H);
  }
  const hic = !L.length, bos = k.querySelector('.of-bos');
  bos.hidden = !hic;
  if(hic) bosSoz(bos, d, H);
  k.querySelector('.of-harita').hidden = hic;
  for(const o of ODALAR){
    oda(o).hidden = o !== 'you' && !DURAN.includes(o) && !kisi(o).children.length;
    const n = (d.rooms || {})[o] || 0; yaz(oda(o).querySelector('.of-sira'), n ? esc(H.P('of_sira', n)) : '');
  }
  benim(k, d, H);
  for(const [id, f] of FIG) yuru(f.el, once.get(id), degisti.has(id));
};
})();
