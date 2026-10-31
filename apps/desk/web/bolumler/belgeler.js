/* Ellipix · FILES · plans and rules (the server.py BELGELER list) in the reader.
   Paragraph comments (Tur 8): a "Comment" button beside every paragraph; @name mentions an agent or a member. Endpoint: /api/v2/document/comment.
   When a paragraph changes the comment says "moved" (iz = the first 12 digits of the sha-256 of the paragraph text). A comment is never deleted, it is resolved. */
sozlukEkle({
en:{ dsy_proje:'Project files', dsy_klasorAc:'Open folder', dsy_ac:'Open in a new tab', dsy_hicYok:'Nothing here yet. Files an agent or you deliver for this job show up here.', dsy_hicProje:'No project yet. When a job has files, they show up here.', dsy_klasorYer:'Choose where your work is kept', dsy_sec:'Pick a file on the left to read it here.', dsy_kapali:'Could not open the folder.',
  b_belgeler:'Files', n_belgeler:'<b>Plans and rules in one place.</b> The studio\'s constitution, plans and working rules — read-only here, edited by the agent.', dsy_bos:'Connect a folder and your files show up here.', dsy_klasor:'Choose folder',
  yrm:'Comment', yrmYer:'Write a comment. @name mentions an agent or a member.', yrmGonder:'Send', yrmCoz:'Resolve', yrmCozuldu:'resolved', yrmTasindi:'paragraph changed', yrmAjan:'agent', yrmYok:'No comments on this paragraph yet.' },
tr:{ dsy_proje:'Proje dosyaları', dsy_klasorAc:'Klasörü aç', dsy_ac:'Yeni sekmede aç', dsy_hicYok:'Burada henüz dosya yok. Bu iş için sen ya da ajan bir şey teslim edince burada görünür.', dsy_hicProje:'Henüz proje yok. Bir işin dosyası olunca burada görünür.', dsy_klasorYer:'İşlerinin duracağı klasörü seç', dsy_sec:'Soldan bir dosya seç, burada okursun.', dsy_kapali:'Klasör açılamadı.',
  b_belgeler:'Dosyalar', n_belgeler:'<b>Planlar ve kurallar tek yerde.</b> Stüdyonun anayasası, planları ve çalışma kuralları; burada okunur, ajan düzenler.', dsy_bos:'Bir klasör bağla, dosyaların burada görünsün.', dsy_klasor:'Klasör seç',
  yrm:'Yorum', yrmYer:'Yorumunu yaz. @ad ile bir ajanı ya da üyeyi anarsın.', yrmGonder:'Gönder', yrmCoz:'Çözüldü say', yrmCozuldu:'çözüldü', yrmTasindi:'paragraf değişti', yrmAjan:'ajan', yrmYok:'Bu paragrafta henüz yorum yok.' }
});
(() => {
let secili = null, yorumlar = [], PF = null, dosyaSec = null;
const dosyaUrl = p => '/api/v2/dosya?k=projeler&p=' + encodeURIComponent(p);
/* G32: the Files tab reads the project folders (a delivered file opens here), not only the imported plan documents */
function projeDosyalari(){
  if(!PF) return `<div class="bos" data-dosyayukle>${T('yukleniyor')}</div>`;
  if(!PF.length) return `<div class="bos">${T('dsy_hicProje')} <button data-git="baglantilar" data-altgit="dosyalar">${T('dsy_klasorYer')}</button></div>`;  // bosEylem gives it its look and "How does it work?"
  const pr = PF.map(r => `<div data-dosyaproje="${esc(r.id)}" style="margin-bottom:12px"><div class="ust-sira" style="gap:8px"><b>${esc(r.ad)}</b><button class="cip kucuk" data-dosyaklasor="${esc(r.key)}">${T('dsy_klasorAc')}</button></div>
    ${r.dosyalar.length ? r.dosyalar.map(f => `<button class="${f.p===dosyaSec?'on':''}" data-dosyaac="${esc(f.p)}" data-dosyatur="${esc(f.t)}" style="display:block;width:100%;text-align:left"><span class="l-ad">${esc(f.ad)}</span></button>`).join('') : `<p class="soluk" style="font-size:var(--t-3)">${T('dsy_hicYok')}</p>`}</div>`).join('');
  return `<div class="okuyucu"><div class="ok-liste">${pr}<div class="dugmeler"><button class="cip kucuk" data-git="baglantilar" data-altgit="dosyalar">${T('dsy_klasorYer')}</button></div></div><article class="md" id="dosya-md"><p class="soluk">${T('dsy_sec')}</p></article></div>`;
}
async function dosyaGoster(p, tur){
  const k = $('#dosya-md'); if(!k) return; const u = dosyaUrl(p), ac = `<div class="dugmeler" style="margin:0 0 10px"><a class="cip kucuk" href="${esc(u)}" target="_blank" rel="noopener">${T('dsy_ac')} ↗</a></div>`;
  if(tur === 'kare') k.innerHTML = ac + `<img src="${esc(u)}" alt="" style="max-width:100%">`;
  else if(tur === 'video') k.innerHTML = ac + `<video src="${esc(u)}" controls style="max-width:100%"></video>`;
  else if(tur === 'ses' || tur === 'muzik') k.innerHTML = ac + `<audio src="${esc(u)}" controls></audio>`;
  else if(/\.(md|txt|json)$/i.test(p)){ k.innerHTML = ac + '<div id="dosya-metin"></div>'; await mdYukle($('#dosya-metin'), u); }
  else k.innerHTML = ac;
}
const BLOK = ':scope > p, :scope > ul > li, :scope > ol > li, :scope > blockquote, :scope > h2, :scope > h3';
const blokMetni = el => [...el.childNodes].filter(n => !(n.classList && n.classList.contains('p-yorum'))).map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
async function iz(s){ try{ const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('').slice(0,12); }catch(_){ return ''; } }
async function yv(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(()=>({}));
  if(!j.ok) throw new Error((j.error||{}).message || T('hata'));
  return j.data;
}
async function yorumKur(){
  const md = $('#belge-md'); if(!md || !secili) return;
  try{ yorumlar = (await yv('/api/v2/document/comment?belge=' + encodeURIComponent(secili))).yorumlar || []; }catch(_){ yorumlar = []; }
  md.querySelectorAll('.p-yorum, .p-yorumlar').forEach(x=>x.remove());
  [...md.querySelectorAll(BLOK)].forEach((el, i) => {
    el.dataset.pi = i;
    const n = yorumlar.filter(y=>y.paragraf===i && y.durum!=='cozuldu').length;
    el.insertAdjacentHTML('beforeend', ` <button class="cip kucuk p-yorum" data-pyorum="${i}" aria-label="${esc(T('yrm'))}">${n ? n + ' · ' : ''}${T('yrm')}</button>`);
  });
}
async function panelAc(i){
  const md = $('#belge-md'), el = md && md.querySelector(`[data-pi="${i}"]`); if(!el) return;
  const acik = md.querySelector(`.p-yorumlar[data-pi-panel="${i}"]`); if(acik){ acik.remove(); return; }
  const simdi = await iz(blokMetni(el));
  const L = yorumlar.filter(y=>y.paragraf===i);
  const satir = y => `<div class="satir tek"><div class="alt">${esc(y.kimden||'')}${y.insan?'':' · '+T('yrmAjan')} · ${saatTarih(y.tarih)}${y.iz && simdi && y.iz!==simdi ? ' · '+T('yrmTasindi') : ''}${y.durum==='cozuldu' ? ' · '+T('yrmCozuldu') : ''}</div>
    <div class="baslik" style="white-space:pre-wrap">${esc(y.metin ?? y.untrusted_text ?? '')}</div>${y.durum!=='cozuldu' ? `<button class="cip kucuk" data-pcoz="${esc(y.id)}">${T('yrmCoz')}</button>` : ''}</div>`;
  const kutu = `<div class="p-yorumlar panel" data-pi-panel="${i}" style="margin:6px 0 14px">${L.length ? `<div class="liste">${L.map(satir).join('')}</div>` : `<p class="soluk" style="font-size:var(--t-3)">${T('yrmYok')}</p>`}
    <label class="etiket" for="p-yorum-${i}" style="display:block;margin:10px 0 6px">${T('yrm')}</label><textarea id="p-yorum-${i}" rows="2" maxlength="2000" placeholder="${esc(T('yrmYer'))}" style="width:100%;box-sizing:border-box"></textarea>
    <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" data-pgonder="${i}">${T('yrmGonder')}</button></div></div>`;
  el.insertAdjacentHTML('afterend', kutu);
}
async function belgeYukle(){ await okuyucuYukle($('#belge-md'), $('#belge-toc'), '/api/belge?k='+encodeURIComponent(secili)); await yorumKur(); }
BOLUM.belgeler = {  // K28: its body is also the Files tab of Knowledge; its old address opens that tab
  ciz(){ return bolumBas('belgeler') + this.govde(); },
  govde(){ const L = (V.belgeler||[]).filter(b=>b.var); if(!secili || !L.some(b=>b.k===secili)) secili = (L[0]||{}).k;
    if(!L.length) return projeDosyalari();
    return `${projeDosyalari()}<div class="okuyucu uc" style="margin-top:18px"><div class="ok-liste">${L.map(b=>`<button class="${b.k===secili?'on':''}" data-belge="${esc(b.k)}"><span class="l-ad">${esc(b.ad)}</span></button>`).join('') || '<div class="bos">—</div>'}</div><article class="md" id="belge-md"></article><nav class="toc" id="belge-toc" aria-label="contents"></nav></div>`; },
  async sonra(){ if(!PF){ try{ PF = (await (await fetch('/api/v2/project-files')).json()).projeler || []; }catch(_){ PF = []; } const y = $('[data-dosyayukle]'); if(y) y.outerHTML = projeDosyalari(); }
    if(dosyaSec){ const b = document.querySelector(`[data-dosyaac="${CSS.escape(dosyaSec)}"]`); if(b) await dosyaGoster(dosyaSec, b.dataset.dosyatur); }
    if(secili && $('#belge-md')) await belgeYukle(); },
  async tikla(e, t){
    if(t.dataset.dosyaac){ dosyaSec = t.dataset.dosyaac; t.closest('.ok-liste').querySelectorAll('button.on').forEach(b=>b.classList.remove('on')); t.classList.add('on'); return dosyaGoster(dosyaSec, t.dataset.dosyatur); }
    if(t.dataset.dosyaklasor){ try{ await post('/api/v2/folder-open', {k:'projeler', p:t.dataset.dosyaklasor}); }catch(_){ tost(T('dsy_kapali')); } return; }
    if(t.dataset.belge){ secili = t.dataset.belge; t.closest('.ok-liste').querySelectorAll('button.on').forEach(b=>b.classList.remove('on')); t.classList.add('on'); await belgeYukle(); return; }
    if(t.dataset.pyorum !== undefined){ await panelAc(+t.dataset.pyorum); return; }
    if(t.dataset.pgonder !== undefined){
      const i = +t.dataset.pgonder, ta = $('#p-yorum-'+i), el = $('#belge-md').querySelector(`[data-pi="${i}"]`);
      if(!ta || !ta.value.trim()) return;
      try{ await yv('/api/v2/document/comment', {belge: secili, paragraf: i, iz: await iz(blokMetni(el)), metin: ta.value.trim()}); }catch(err){ tost(err.message); return; }
      await yorumKur(); await panelAc(i); return;
    }
    if(t.dataset.pcoz){ const p = t.closest('.p-yorumlar'), i = p ? +p.dataset.piPanel : -1;
      try{ await yv('/api/v2/document/comment/resolve', {id: t.dataset.pcoz}); }catch(err){ tost(err.message); return; }
      await yorumKur(); if(i >= 0) await panelAc(i); }
  }
};
})();
