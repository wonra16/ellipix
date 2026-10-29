/* Tur 22 fix 8: clean start and bringing earlier work back, item by item (hesap/temiz.py, /api/v2/account/start).
   1. Asked once, when this install's work was copied from an earlier one: start clean / bring all / let me pick.
   2. Settings › Your data: start clean any time; every dated backup lists its projects to bring back one by one.
   Nothing moves before the person's yes, nothing is deleted (a dated backup in the data folder keeps it all). */
sozlukEkle({
tr:{ bs_bas:'Burada önceki işlerin var', bs_p:n => `Önceki bir kurulumdan ${n} proje geldi. Temiz başlayabilir ya da istediklerini getirebilirsin. Hiçbir şey silinmez: taşınanlar bu bilgisayarda, veri klasöründe tarihli bir yedekte durur.`,
  bs_hepsi:'Hepsini getir', bs_sec:'Seçeyim', bs_temiz:'Temiz başla (hiçbirini getirme)', bs_temizKisa:'Temiz başla',
  bs_secBas:'Hangileri gelsin?', bs_secP:'İşaretlediklerin, kartları, planları ve dosyalarıyla gelir. Ötekiler yedekte kalır; istediğin zaman Ayarlar › Verin’den getirirsin.',
  bs_getir:n => `Seçilenleri getir (${n})`, bs_geri:'Geri', bs_kayit:n => `${n} kayıt`, bs_tarihYok:'tarih yok',
  bs_temizSor:'İşlerin tarihli bir yedeğe taşınır ve masa boş açılır. Ayarların ve bağlı ajanların kalır. Devam edilsin mi?',
  bs_tamamTemiz:'Temiz başladın. Eski işler yedekte.', bs_tamamHepsi:'Önceki işlerin burada.', bs_tamamGeri:n => `${n} proje geri geldi.`,
  bs_ayarBas:'Temiz başlangıç', bs_ayarP:'İşlerini tarihli bir yedeğe taşır, masa boş açılır; istediğini tek tek geri getirirsin. Ayarların ve ajanların kalır.',
  bs_yedekler:'Yedekler', bs_yedekYok:'Henüz temiz başlangıç yedeği yok.', bs_getirAc:'Geri getir…', bs_hepsiGeri:'Hepsini geri getir', bs_projeYok:'Bu yedekte proje yok.', bs_burada:'zaten burada' },
en:{ bs_bas:'Your earlier work is here', bs_p:n => `${n} projects came from an earlier install. You can start clean or bring the ones you want. Nothing is deleted: what moves stays on this computer, in a dated backup in the data folder.`,
  bs_hepsi:'Bring all', bs_sec:'Let me pick', bs_temiz:'Start clean (bring none)', bs_temizKisa:'Start clean',
  bs_secBas:'Which ones come?', bs_secP:'The ones you tick come with their cards, plans and files. The rest stay in the backup; bring them any time from Settings › Your data.',
  bs_getir:n => `Bring the chosen (${n})`, bs_geri:'Back', bs_kayit:n => `${n} records`, bs_tarihYok:'no date',
  bs_temizSor:'Your work moves into a dated backup and the desk opens empty. Your settings and connected agents stay. Go on?',
  bs_tamamTemiz:'You started clean. The earlier work is in the backup.', bs_tamamHepsi:'Your earlier work is here.', bs_tamamGeri:n => `${n} projects came back.`,
  bs_ayarBas:'Clean start', bs_ayarP:'Moves your work into a dated backup and the desk opens empty; bring back what you want one by one. Your settings and agents stay.',
  bs_yedekler:'Backups', bs_yedekYok:'No clean-start backup yet.', bs_getirAc:'Bring back…', bs_hepsiGeri:'Bring all back', bs_projeYok:'No projects in this backup.', bs_burada:'already here' }
});
(() => {
const YOL = '/api/v2/account/start';
const boyut = b => b >= 1048576 ? (b / 1048576).toFixed(1) + ' MB' : b >= 1024 ? Math.round(b / 1024) + ' KB' : b ? b + ' B' : '';
// the checklist: title, last date, size; nothing is ticked until the person ticks
const liste = (L, ad, burada = new Set()) => `<div class="liste" data-rota="${ad}">${L.map(p => `<label class="satir tek" style="display:flex;gap:10px;align-items:center">
  <input type="checkbox" data-bsproje="${esc(p.id)}"${burada.has(p.id) ? ' disabled' : ''}><span style="flex:1;min-width:0"><span class="baslik">${esc(p.ad)}</span>
  <span class="alt">${esc(p.tarih || T('bs_tarihYok'))} · ${T('bs_kayit', p.kayit)}${p.bayt ? ' · ' + boyut(p.bayt) : ''}${burada.has(p.id) ? ' · ' + T('bs_burada') : ''}</span></span></label>`).join('')}</div>`;
const secilen = kok => [...kok.querySelectorAll('[data-bsproje]:checked')].map(x => x.dataset.bsproje);
async function bitti(mesaj){ tost(mesaj); if(typeof tazele === 'function') await tazele(true); if(typeof ciz === 'function') ciz(); }

/* 1. asked once */
let D = null, kutu = null;
function soruCiz(adim){
  if(!kutu){ kutu = document.createElement('section'); kutu.id = 'baslangic'; kutu.className = 'panel'; kutu.dataset.rota = 'baslangic';
    kutu.setAttribute('role', 'dialog'); kutu.setAttribute('aria-modal', 'true'); kutu.setAttribute('aria-labelledby', 'bs-bas');
    kutu.style.cssText = 'position:fixed;left:50%;top:12vh;transform:translateX(-50%);width:min(560px,calc(100vw - 32px));max-height:76vh;overflow:auto;z-index:97;box-shadow:0 18px 60px rgba(0,0,0,.35)';
    document.body.appendChild(kutu); kutu.addEventListener('click', soruTik); kutu.addEventListener('change', () => soruSay()); }
  const n = D.projeler.length;
  kutu.innerHTML = adim === 'sec'
    ? `<h2 class="b-orta" id="bs-bas">${T('bs_secBas')}</h2><p class="soluk">${T('bs_secP')}</p>${liste(D.projeler, 'bs-liste')}
      <div class="dugmeler"><button class="dug kucuk" data-bs="getir" disabled>${T('bs_getir', 0)}</button><button class="dug ikinci kucuk" data-bs="geri">${T('bs_geri')}</button></div>`
    : `<h2 class="b-orta" id="bs-bas">${T('bs_bas')}</h2><p>${T('bs_p', n)}</p>
      <div class="dugmeler"><button class="dug ikinci kucuk" data-bs="hepsi">${T('bs_hepsi')}</button><button class="dug ikinci kucuk" data-bs="sec">${T('bs_sec')}</button><button class="dug kucuk" data-bs="temiz">${T('bs_temiz')}</button></div>`;
  (kutu.querySelector('button') || kutu).focus();
}
function soruSay(){ const b = kutu.querySelector('[data-bs="getir"]'); if(!b) return; const n = secilen(kutu).length; b.disabled = !n; b.textContent = T('bs_getir', n); }
async function soruTik(e){
  const b = e.target.closest('[data-bs]'); if(!b) return;
  const k = b.dataset.bs;
  if(k === 'sec' || k === 'geri') return soruCiz(k === 'sec' ? 'sec' : '');
  const govde = k === 'getir' ? {secim:'sec', projeler:secilen(kutu)} : {secim:k};
  b.disabled = true;
  try{ const r = await post(YOL, govde); kutu.remove(); kutu = null;
    await bitti(k === 'hepsi' ? T('bs_tamamHepsi') : k === 'getir' ? T('bs_tamamGeri', ((r.geri || {}).projeler || []).length) : T('bs_tamamTemiz')); }
  catch(err){ b.disabled = false; tost(err.message || T('hata')); }
}
async function bak(){
  try{ const r = await fetch(YOL); if(!r.ok) return; D = await r.json(); }catch(_){ return; }
  for(let i = 0; V === null && i < 100; i++) await new Promise(r => setTimeout(r, 100));  // the desk's language is known once the first load is in
  if(D && D.sor && !document.getElementById('ilk')) soruCiz('');
}
setTimeout(bak, 0);

/* 2. Settings › Your data */
let acik = null;  // the backup whose checklist is open: {id, projeler}
async function doldur(){
  const yer = document.querySelector('#ayar-pen [data-rota="ay-baslangic"]'); if(!yer) return;
  let d = null; try{ d = await (await fetch(YOL)).json(); }catch(_){ }
  if(!d || !d.ok){ yer.hidden = true; return; }  // not this copy (cloud, sample): no section
  const yedek = y => `<div class="satir tek" data-bsyedek="${esc(y.id)}"><div style="display:flex;gap:8px 12px;align-items:center;justify-content:space-between;flex-wrap:wrap"><span class="baslik">${esc((y.tarih || y.id).replace('T', ' '))}</span>
    <span class="dugmeler" style="margin:0"><button class="cip kucuk" data-bsgetirac="${esc(y.id)}">${T('bs_getirAc')}</button><button class="cip kucuk" data-bshepsigeri="${esc(y.id)}">${T('bs_hepsiGeri')}</button></span></div>
    ${acik && acik.id === y.id ? (acik.projeler.length ? liste(acik.projeler, 'bs-geri-liste', new Set((((typeof V !== 'undefined' && V) || {}).projeler || []).map(p => p.id))) + `<div class="dugmeler"><button class="dug kucuk" data-bsgerial="${esc(y.id)}" disabled>${T('bs_getir', 0)}</button></div>` : `<p class="soluk">${T('bs_projeYok')}</p>`) : ''}</div>`;
  yer.innerHTML = `<h3 class="b-kucuk oz-ara">${T('bs_ayarBas')}</h3><p class="soluk">${T('bs_ayarP')}</p>
    <div class="dugmeler"><button class="dug ikinci kucuk" data-bstemiz="1">${T('bs_temizKisa')}</button></div>
    <div class="etiket" style="margin-top:8px">${T('bs_yedekler')}</div>${d.yedekler.length ? `<div class="liste">${d.yedekler.map(yedek).join('')}</div>` : `<p class="soluk">${T('bs_yedekYok')}</p>`}`;
}
window.baslangicDoldur = doldur;
document.addEventListener('change', e => { const y = e.target.closest('[data-rota="ay-baslangic"] [data-bsyedek]'); if(!y) return;
  const b = y.querySelector('[data-bsgerial]'); if(b){ const n = secilen(y).length; b.disabled = !n; b.textContent = T('bs_getir', n); } });
document.addEventListener('click', async e => {
  const t = e.target.closest('[data-rota="ay-baslangic"] button'); if(!t) return;
  const d = t.dataset;
  try{
    if(d.bstemiz){ if(!confirm(T('bs_temizSor'))) return; t.disabled = true; await post(YOL, {secim:'temiz'}); acik = null; await bitti(T('bs_tamamTemiz')); return doldur(); }
    if(d.bsgetirac){ if(acik && acik.id === d.bsgetirac){ acik = null; return doldur(); }
      const r = await (await fetch(YOL + '/liste?yedek=' + encodeURIComponent(d.bsgetirac))).json(); acik = {id:d.bsgetirac, projeler:r.projeler || []}; return doldur(); }
    if(d.bshepsigeri){ t.disabled = true; const r = await post(YOL + '/geri', {yedek:d.bshepsigeri, hepsi:true}); acik = null; await bitti(T('bs_tamamGeri', r.projeler.length)); return doldur(); }
    if(d.bsgerial){ const ids = secilen(t.closest('[data-bsyedek]')); t.disabled = true; const r = await post(YOL + '/geri', {yedek:d.bsgerial, projeler:ids}); acik = null; await bitti(T('bs_tamamGeri', r.projeler.length)); return doldur(); }
  }catch(err){ t.disabled = false; tost(err.message || T('hata')); }
});
})();
