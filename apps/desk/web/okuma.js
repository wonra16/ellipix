/* DESK 2.0 · READING and THEME · loaded after cekirdek.js · Opus · Claude · wonra
   Owner 19 Oct: "day mode and page layout like 01 Stripe; report reading like 10 Josh Comeau (narrow column, contents on the right). And a report identity card."
   In night mode the reading text uses Linear changelog colours (owner: "Linear is nice too"). Measures: referans/okuma/NOTLAR.md. */

/* ================= THEME: day / night (saved: ayarlar_v2.json "tema"; the last value in the browser too, so the first paint does not flash) ================= */
sozlukEkle({ en:{ temaGunduz:'☀ Day', temaGece:'☾ Night' }, tr:{ temaGunduz:'☀ Gündüz', temaGece:'☾ Gece' } });
/* the theme button shows the CURRENT theme; the tooltip says where a click goes (3-ekranlar #22) */
function temaYaz(){ const b = $('#tema'); if(!b) return; const g = A.tema==='gunduz'; b.textContent = g ? T('temaGunduz') : T('temaGece'); b.title = b.ariaLabel = '→ ' + (g ? T('temaGece') : T('temaGunduz')); }
/* Owner request (22 Oct): the first open is always DAY for a new user and in the sample; the owner's saved choice stays.
   A switch is remembered in this browser (localStorage, guarded by yerel); the system colour scheme is not followed. */
const TEMA_SECIM = 'rota-tema-secim';
function temaSecimi(){
  const q = new URLSearchParams(location.search).get('tema'); if(['gece','gunduz'].includes(q)) return q;  // deep link, this tab only
  if(window.ROTA_KIP === 'owner') return A.tema || 'gece';
  const s = yerel.al(TEMA_SECIM); if(s === 'sistem') return matchMedia('(prefers-color-scheme: dark)').matches ? 'gece' : 'gunduz';  // #283: Day / Night / System, first open Day
  return ['gece','gunduz'].includes(s) ? s : 'gunduz';
}
/* the profile menu's three-way choice (#283): Day, Night or follow the system; remembered in this browser */
async function temaSec(v){ if(!['gunduz','gece','sistem'].includes(v)) return; yerel.koy(TEMA_SECIM, v); temaBoya(temaSecimi());
  if(v === 'sistem' || window.ROTA_KIP === 'sample') return; try{ await post('/api/v2/settings', {tema:v}); }catch(_){ tost(T('hata')); } }
try{ matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { if(yerel.al(TEMA_SECIM) === 'sistem') temaBoya(temaSecimi()); }); }catch(_){}
function temaBoya(t){ A.tema = t; document.documentElement.dataset.tema = t; yerel.koy('pano2-tema', t); temaYaz(); }
function temaUygula(){ temaBoya(temaSecimi()); }
$('#tema').onclick = async () => { const t = A.tema==='gunduz' ? 'gece' : 'gunduz'; yerel.koy(TEMA_SECIM, t); temaBoya(t);
  if(window.ROTA_KIP === 'sample') return;  // the shared sample is not rewritten for one visitor's taste
  try{ await post('/api/v2/settings', {tema:t}); }catch(_){ tost(T('hata')); } };

/* ================= CONTENTS + reading time ================= */
sozlukEkle({ en:{ icindekiler:'Contents', okumaSure:n=>`${n} min read` }, tr:{ icindekiler:'İçindekiler', okumaSure:n=>`${n} dk okuma` } });
function okuyucuKur(md, toc){
  if(!md || !toc) return;
  // Z-23: every outside link gets a source number and the list sits at the end ("[2]" jumps to it)
  const dis = [...md.querySelectorAll('a[href^="http"]')].filter(a => !a.closest('.kaynaklar-son')), U = [];
  dis.forEach(a => { let i = U.indexOf(a.href); if(i < 0){ U.push(a.href); i = U.length - 1; } if(!(a.nextElementSibling && a.nextElementSibling.classList.contains('kaynak-no'))) a.insertAdjacentHTML('afterend', `<sup class="kaynak-no"><a href="#kaynak-${i+1}">[${i+1}]</a></sup>`); });
  if(U.length && !md.querySelector('.kaynaklar-son')) md.insertAdjacentHTML('beforeend', `<section class="kaynaklar-son"><div class="etiket">${A.dil==='tr'?'Kaynaklar':'Sources'}</div><ol>${U.map((u,i)=>`<li id="kaynak-${i+1}"><a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(u)}</a></li>`).join('')}</ol></section>`);
  // tables: a short cell on one line ("18,87 Mn" must not break onto two lines), the column headers are one line already
  md.querySelectorAll('td, th').forEach(td => { const tx = td.textContent.trim(); if(tx.length <= (td.tagName==='TH' ? 14 : 16)) td.classList.add('kisa'); if(/\S{21,}/.test(tx)) td.classList.add('uzun'); });
  const H = [...md.querySelectorAll('h2, h3')].filter(h => h.textContent.trim());
  H.forEach((h, i) => { h.id = 'b-' + i; });
  const kelime = (md.innerText.match(/\S+/g) || []).length, dk = Math.max(1, Math.round(kelime / 200));
  toc.innerHTML = (H.length ? `<div class="toc-bas">${T('icindekiler')}</div>` + H.map(h => `<a href="#" data-b-git="${h.id}" class="${h.tagName.toLowerCase()}">${esc(kisalt(h.textContent.trim(), 70))}</a>`).join('') : '') + `<div class="toc-sure">${T('okumaSure', dk)}</div>`;
  toc.onclick = e => { const a = e.target.closest('[data-b-git]'); if(!a) return; e.preventDefault(); const h = document.getElementById(a.dataset.bGit); if(h) md.scrollTo({top: h.offsetTop - 16, behavior:'smooth'}); };
  const isaretle = () => { let son = H[0]; for(const h of H){ if(h.offsetTop - md.scrollTop <= 90) son = h; } toc.querySelectorAll('a').forEach(a => a.classList.toggle('on', !!son && a.dataset.bGit === son.id)); };
  md.onscroll = isaretle; isaretle();
  // without headings the contents column goes (the space goes to the text); the reading time stays under the identity card
  const ok = md.closest('.okuyucu'); if(ok) ok.classList.toggle('toc-yok', !H.length);
  if(ok) odakKur(ok);
  // a table that does not fit: a plain warning on top + "hide the list" (instead of a hidden sideways scroll)
  setTimeout(() => md.querySelectorAll('.tablo').forEach(t => {
    const prev = t.previousElementSibling; if(prev && prev.classList.contains('tablo-not')) prev.remove();
    if(t.scrollWidth - t.clientWidth > 4){
      const n = document.createElement('div'); n.className = 'tablo-not';
      n.innerHTML = `<span>${T('tabloGenis')}</span>` + (ok && !ok.classList.contains('odak') && innerWidth > 900 ? `<button class="cip kucuk">${T('listeGizle')}</button>` : '');
      const b = n.querySelector('button'); if(b) b.onclick = e => { e.stopPropagation(); const d = ok.querySelector('.odak-dug'); if(d) d.click(); okuyucuKur(md, toc); };
      t.before(n);
    }
  }), 30);
}
/* Focus button: fold / unfold the list on the left (the choice is remembered in the browser) */
sozlukEkle({ en:{ listeGizle:'⟨ Hide list', listeAc:'List ⟩', tabloGenis:'This table is wide: scroll sideways →' }, tr:{ listeGizle:'⟨ Listeyi gizle', listeAc:'Liste ⟩', tabloGenis:'Bu tablo geniş: yana kaydır →' } });
function odakKur(ok){
  const L = ok.querySelector('.ok-liste'); if(!L) return;
  const acik = yerel.al('pano2-odak') === '1'; ok.classList.toggle('odak', acik);
  let b = L.querySelector('.odak-dug');
  if(!b){ b = document.createElement('button'); b.className = 'odak-dug'; L.prepend(b);
    b.onclick = e => { e.stopPropagation(); const yeni = !ok.classList.contains('odak'); ok.classList.toggle('odak', yeni); yerel.koy('pano2-odak', yeni ? '1' : '0'); b.textContent = yeni ? T('listeAc') : T('listeGizle'); }; }
  b.textContent = acik ? T('listeAc') : T('listeGizle');
}

/* ================= REPORT IDENTITY CARD: what · who wrote it · when · what happened (owner: "I find it hard to understand who handles some reports and how") ================= */
sozlukEkle({
en:{ rkNe:'What', rkKim:'Written by', rkZaman:'When', rkOldu:'What happened', rkBagli:'Linked to', rkNotVar:'The agent left a note about it', rkOto:'Automatic report, no action needed', rkIslenmedi:'Not tied to any job yet', rkImza:'signature in title',
  rkt_radar:'Radar', rkt_derin:'Deep review', rkt_x:'X scan', rkt_taslak:'X drafts', rkt_arastirma:'Research', rkt_diger:'Other',
  rk_radar:'Night radar scan: new tools and trends from Reddit, GitHub, news and AI sources, scored for us.', rk_derin:'Deep review: the agent reads the top-scored radar finds in full (brain: the first model in your chain, then the next).', rk_x:'X scan: read-only look at X with the owner\'s Chrome — trends, accounts, posts.', rk_taslak:'Content desk drafts for X; you edit and post them yourself.', rk_arastirma:'Team research: research agents answer one question with evidence and links.', rk_diger:'Other: plans, notes, design and system reports.',
  rk_denetim:'Daily audit (23:50, steward): what was done today and what was left undone.', rk_puan:'Radar score check: a second model re-checks the night scores.', rk_gelen:'Brief handed over from another session to the main desk.', rk_gunsonu:'X end of day: today\'s account numbers and posts.',
  hat_radar:'Radar scanner (nightly 07:30) → scoring model', hat_derin:'Deep-read agent', hat_x:'Owner\'s Chrome (read-only) + agent', hat_taslak:'Content desk (12:30)', hat_arastirma:'Research agents (yardımcı ve ana ajan)', hat_diger:'Agent (ana ajan) / system tools'
},
tr:{ rkNe:'Ne', rkKim:'Kim yazdı', rkZaman:'Ne zaman', rkOldu:'Ne oldu', rkBagli:'Bağlı olduğu iş', rkNotVar:'Ajan bu raporla ilgili not düştü', rkOto:'Otomatik rapor, işlem gerekmez', rkIslenmedi:'Henüz bir işe bağlanmadı', rkImza:'başlıktaki imza',
  rkt_radar:'Radar', rkt_derin:'Derin inceleme', rkt_x:'X taraması', rkt_taslak:'X taslakları', rkt_arastirma:'Araştırma', rkt_diger:'Diğer',
  rk_radar:'Gece radar taraması: Reddit, GitHub, haberler ve YZ kaynaklarından yeni araç ve akımlar; bizim için puanlanır.', rk_derin:'Derin inceleme: radarın en yüksek puanlı bulgularını ajan baştan sona okur (beyin: zincirindeki ilk model, sonra sıradaki).', rk_x:'X taraması: sahibinin Chrome\'u ile salt okuma; gündem, hesaplar, gönderiler.', rk_taslak:'İçerik Masası\'nın X taslakları; sen düzeltir, kendi elinle paylaşırsın.', rk_arastirma:'Ekip araştırması: araştırma ajanları tek bir soruyu kaynak ve linkle cevaplar.', rk_diger:'Diğer: plan, not, tasarım ve sistem raporları.',
  rk_denetim:'Günlük denetim (23:50, kâhya): bugün ne yapıldı, ne yapılmadı.', rk_puan:'Radar puan doğrulama: ikinci bir model gece puanlarını yeniden kontrol eder.', rk_gelen:'Başka bir oturumdan ana masaya devredilen brif.', rk_gunsonu:'X gün sonu: günün hesap sayıları ve gönderileri.',
  hat_radar:'Radar tarayıcı (her gece 07:30) → puanlama modeli', hat_derin:'Derin okuma ajanı', hat_x:'Sahibinin Chrome\'u (salt okuma) + ajan', hat_taslak:'İçerik Masası (12:30)', hat_arastirma:'Araştırma ajanları (yardımcı ve ana ajan)', hat_diger:'Ajan (ana ajan) / sistem araçları'
}});
const varsa = (k, yedek) => T(k) !== k ? T(k) : T(yedek);
function raporKarti(ad){
  const r = (V.raporlar||[]).find(x=>x.ad===ad); if(!r) return '';
  const tur = r.tur || 'diger', baslik = String(r.baslik || ad), kok = ad.replace(/\.md$/,'');
  const ozel = /^denetim-/.test(ad) ? 'rk_denetim' : /puan2|puan doğrulama/i.test(ad+' '+baslik) ? 'rk_puan' : /^gelen-/.test(ad) ? 'rk_gelen' : /gunsonu|gün sonu/i.test(ad+' '+baslik) ? 'rk_gunsonu' : 'rk_'+tur;
  const imza = (baslik.match(/\(([^)]*(Hermes|Fable|Kalfa|Opus|Sonnet|Usta|Claude|Chrome|Gemini|model)[^)]*)\)/i) || baslik.match(/·\s*([^·]*(Opus|Claude|Fable|Kalfa|Usta)[^·]*)$/i) || [])[1];
  const projeler = (V.projeler||[]).filter(p => (p.raporlar||[]).some(x => String(x).includes(kok)));
  const oneriler = (V.oneriler||[]).filter(o => (o.kaynaklar||[]).some(x => String(x).includes(kok)));
  const notVar = (V.projeler||[]).some(p => (p.notlar||[]).some(n => n.yazan==='claude' && String(n.metin||'').includes(kok)));
  const oto = /^(denetim-|x-gunsonu-|\d{4}-\d\d-\d\d(-puan2|-elle-\d+)?\.md$)/.test(ad);
  const d = new Date(r.degisti*1000);
  const oldu = projeler.length || oneriler.length
    ? `<span class="rk-ok">✓</span> ${T('rkBagli')}: ${[...projeler.map(p=>`<a href="#" data-projegit="${esc(p.id)}">${esc(kisalt(p.ad,60))}</a>`), ...oneriler.map(o=>`<a href="#" data-git="projeler" data-altgit="oneriler">${esc(kisalt(o.baslik,60))}</a>`)].join(' · ')}`
    : notVar ? `<span class="rk-ok">✓</span> ${T('rkNotVar')}` : oto ? T('rkOto') : `<span class="rk-hayir">● ${T('rkIslenmedi')}</span>`;
  return `<div class="rapor-kart"><div class="rk-ust"><span class="cip kucuk durgun">${esc(varsa('rkt_'+tur, 'rkt_diger'))}</span><span class="etiket" style="text-transform:none;letter-spacing:.02em">${esc(ad)}</span></div>
    <dl><dt>${T('rkNe')}</dt><dd>${varsa(ozel, 'rk_diger')}</dd>
    <dt>${T('rkKim')}</dt><dd>${varsa('hat_'+tur, 'hat_diger')}${imza?` · <span class="soluk">${T('rkImza')}: ${esc(imza.trim())}</span>`:''}</dd>
    <dt>${T('rkZaman')}</dt><dd>${guzelTarih(r.tarih)}${isNaN(d) ? '' : ' · '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}</dd>
    <dt>${T('rkOldu')}</dt><dd>${oldu}</dd></dl>${oto ? '' : `<div data-rkgenel>${raporEylem(ad, baslik)}</div>`}</div>`;
}
/* 20 Oct (owner: "I can do nothing with what comes from the reports; I liked this, I want to try it"): on every report
   "Make content with this" (radar/hizli.py content idea) + "Open this as work / Do it again" (kartIs -> main desk) */
function raporEylem(ad, baslik){
  const tr = A.dil==='tr';
  return `<div style="margin-top:10px"><div class="dugmeler" style="margin:0 0 4px">${icerikDugme({baslik:String(baslik).slice(0,280), url:'', id:('rapor:'+ad).slice(0,40), tur:'rapor'})}</div>
    ${typeof kartIs==='function' ? kartIs('rapor:'+ad, baslik) : ''}</div>`;
}
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-rkicerik]'); if(!b) return;
  e.stopPropagation();
  try{ await post('/api/v2/content-idea', {bulgu:JSON.parse(b.dataset.rkicerik)}); tost(A.dil==='tr'?'Gönderildi: içerik fikri hazırlanıyor, İçerik bölümünde görünecek.':'Sent: content idea is being prepared.'); await tazele(true); }catch(err){ tost(err.message||T('hata')); }
}, true);
/* load the text + (for a report) the identity card + contents; the reader text returns to the top inside itself, the page does not move */
async function okuyucuYukle(md, toc, url, raporAd){
  await mdYukle(md, url);
  if(raporAd) md.insertAdjacentHTML('afterbegin', raporKarti(raporAd));
  if(raporAd) maddeEylem(md, raporAd);
  okuyucuKur(md, toc); md.scrollTop = 0;
}
/* 20 Oct (owner: "one review holds many reviews, which one do I do? a little logic"): the buttons sit under EVERY FIND.
   A find = a "[10] ..." / "d-251 ..." heading or a list item starting with "**[9] ...**". When there is a find the general button on top goes. */
function maddeEylem(md, ad){
  const tr = A.dil==='tr', ISARET = /^\s*(\[\d+\]|d-\d+\b)/;
  const basliklar = [...md.querySelectorAll('h2,h3')].filter(h=>!h.closest('.rapor-kart') && ISARET.test(h.textContent));
  const maddeler = [...md.querySelectorAll('li')].filter(li=>{ const f = li.firstElementChild; return f && f.tagName==='STRONG' && /^\s*(\[\d+\]|@\w)/.test(f.textContent); });  // 21 Oct: + an X scan item (**@account ...**)
  /* 21 Oct: a table-row find (the score check report: the "Find" column); each row with its own topic + link, a full-width row under it */
  const tablolar = [...md.querySelectorAll('table')].map(t=>({t, s:[...t.querySelectorAll('tr:first-child th, thead th')].findIndex(th=>/^(bulgu|finding)$/i.test(th.textContent.trim())), l:[...t.querySelectorAll('tr:first-child th, thead th')].findIndex(th=>/^(link|url|kaynak|source)$/i.test(th.textContent.trim()))})).filter(x=>x.s>=0);
  const URLRE = /https?:\/\/[^\s<>"')\]|]+/;
  const linkBul = el => { const a = (el.querySelectorAll ? [...el.querySelectorAll('a[href^="http"]')] : [])[0]; return a ? a.href : ((el.textContent||'').match(URLRE)||[])[0] || ''; };  // 21 Oct: a plain-text link too (night report "· https://...")
  const bolumLink = h => { let n = h.nextElementSibling; while(n && !/^H[1-3]$/.test(n.tagName)){ const l = n.matches('a[href^="http"]') ? n.href : linkBul(n); if(l) return l; n = n.nextElementSibling; } return ''; };
  const kutu = (i, baslik, url) => { const ref = 'rapor:' + ad + '.' + i, temiz = String(baslik).replace(ISARET,'').replace(/\s+/g,' ').trim().slice(0,280);
    return `<div class="madde-eylem" style="margin:6px 0 14px;padding:8px 10px;border-left:3px solid var(--kir,#e11d48);background:var(--yuzey,transparent)">
      <div class="dugmeler" style="margin:0 0 4px">${typeof derinDugme==='function' ? derinDugme({baslik:temiz, url, id:(ad.slice(0,30)+'.'+i)}) : ''}${icerikDugme({baslik:temiz, url, id:(ad.slice(0,30)+'.'+i), tur:'rapor'})}</div>
      ${typeof kartIs==='function' ? kartIs(ref, temiz) : ''}</div>`; };
  let i = 0;
  basliklar.forEach(h => { i++; h.insertAdjacentHTML('afterend', kutu(i, h.textContent, bolumLink(h))); });
  /* 21 Oct: the md reader flattens sub-items ("- ...", "- YZ X @x · https://..." sibling li); with no link look at the siblings up to the next find */
  const maddeLink = li => { let l = linkBul(li), n = li.nextElementSibling; while(!l && n && !maddeler.includes(n)){ l = linkBul(n); n = n.nextElementSibling; } return l; };
  maddeler.forEach(li => { i++; li.insertAdjacentHTML('beforeend', kutu(i, li.firstElementChild.textContent, maddeLink(li))); });
  tablolar.forEach(({t, s, l}) => [...t.querySelectorAll('tr')].filter(r=>!r.querySelector('th')).forEach(row => { const c = row.children, b = c[s] && c[s].textContent.trim(); if(!b) return;
    i++; row.insertAdjacentHTML('afterend', `<tr class="madde-satir"><td colspan="${c.length}" style="padding:0 8px">${kutu(i, b, (l>=0 && c[l] ? linkBul(c[l]) : '') || linkBul(row))}</td></tr>`); }));
  if(i){ const g = md.querySelector('[data-rkgenel]'); if(g) g.innerHTML = `<div class="etiket" style="margin-top:8px">${tr?`Bu raporda ${i} bulgu var: düğmeler her bulgunun altında.`:`${i} findings: buttons are under each one.`}</div>`; }
}
