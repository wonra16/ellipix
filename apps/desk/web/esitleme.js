/* Ellipix desk · #338 OneDrive / two computers. The person's own install only (/api/v2/esitleme answers nothing
   elsewhere). Three things, each said once and plainly:
   - the data folder is in OneDrive / Google Drive / Dropbox / iCloud: that app syncs, Ellipix does not; one computer
     at a time (a note with "Anladım", remembered in this browser);
   - the folder is open on another computer: this one opened read-only before writing anything; the person chooses
     "Salt okunur kal" or "Burada devam et" (the other one turns read-only by itself);
   - the sync app left a conflict copy: both versions with their times, the person picks, the other goes to the
     archive (arsiv/esitleme), never deleted. */
(() => {
  const M = {
    tr:{ app:{onedrive:'OneDrive', google_drive:'Google Drive', dropbox:'Dropbox', icloud:'iCloud Drive'},
         not:a => `Verin ${a} içinde. Dosyaları ${a} eşitler, Ellipix eşitleme yapmaz. Klasörü aynı anda tek bilgisayarda aç: iki yerden birden yazılırsa ${a} çakışan kopya oluşturur ve bir düzeltme kaybolabilir. Açarsan Ellipix seni uyarır, ama eşitleme uygulaması geç kalırsa bunu birkaç dakika fark etmeyebilir: başlamadan önce öbür bilgisayardaki Ellipix'i kapat.`,
         notIs:a => `Bu klasör ${a} içinde. Ellipix onu yalnız okur; dosyaları ${a} eşitler.`,
         klasor:a => `Klasörün ${ek(a, 'de')}: projelerin orada da yedeklenir.`,
         anladim:'Anladım', bas:'İKİ BİLGİSAYAR',
         diger:(ad, z) => `Bu klasör şu an ${ad} adlı bilgisayarda da açık (son işaret ${z}). Burada salt okunur açıldı, hiçbir şey kaydedilmedi. İki yerden birden yazılırsa bir düzeltme kaybolabilir.`,
         salt:'Burada salt okunur açıksın; hiçbir şey kaydedilmiyor.',
         kal:'Salt okunur kal', devral:'Burada devam et',
         devralSor:ad => `Burada devam edilsin mi? ${ad || 'Öteki bilgisayar'} bundan sonra salt okunur olur; orada kaydedilmemiş bir şey varsa önce orada bitir.`,
         cakBas:'İKİ KOPYA',
         cak:(ad, bz, kz) => `${ad} için iki kopya var: bu bilgisayardaki (${bz}) ve öteki bilgisayardan gelen (${kz}). Hangisi kalsın? Öteki arşive taşınır, silinmez.`,
         bizim:'Buradakini tut', kopya:'Kopyayı al', tamam:'Seçtiğin kaldı; öteki arşive taşındı.',
         kurtBas:'KURTARILAN KAYIT',
         kurt:(ad, z) => `'${ad}' kaydı yarıda kaldı (${z}): o sırada başka bir bilgisayar aynı listeye yazdı. Kaybolmadı, burada duruyor.`,
         geriKoy:'Geri koy', geriTamam:'Kayıt geri kondu.',
         kopyaBas:'KOPYA KLASÖR',
         kopyaNot:e => `Bu klasör başka bir klasörün kopyası (${e}). Kopya kendi yerini ve kendi oturum anahtarını aldı; "yalnız bu bilgisayarda" tutulan projeler asıl klasörde kaldı.` },
    en:{ app:{onedrive:'OneDrive', google_drive:'Google Drive', dropbox:'Dropbox', icloud:'iCloud Drive'},
         not:a => `Your data is in ${a}. ${a} syncs the files; Ellipix does no syncing. Open the folder on one computer at a time: if both write at once, ${a} makes conflict copies and an edit can be lost. If you do, Ellipix warns you, but it may not notice for a few minutes while the sync app catches up: close Ellipix on the other computer before you start.`,
         notIs:a => `This folder is in ${a}. Ellipix only reads it; ${a} syncs the files.`,
         klasor:a => `Your folder is in ${a}: your projects are backed up there too.`,
         anladim:'Got it', bas:'TWO COMPUTERS',
         diger:(ad, z) => `This folder is also open on the computer named ${ad} right now (last sign ${z}). It opened read-only here and nothing was saved. If both write at once, an edit can be lost.`,
         salt:'You are read-only here; nothing is being saved.',
         kal:'Stay read-only', devral:'Continue here',
         devralSor:ad => `Continue here? ${ad || 'The other computer'} turns read-only from now on; if something is unsaved there, finish it there first.`,
         cakBas:'TWO COPIES',
         cak:(ad, bz, kz) => `${ad}: there are two copies, the one on this computer (${bz}) and the one from the other computer (${kz}). Which one stays? The other moves to the archive, never deleted.`,
         bizim:'Keep this one', kopya:'Take the copy', tamam:'Your pick stays; the other moved to the archive.',
         kurtBas:'RECOVERED ENTRY',
         kurt:(ad, z) => `'${ad}' was cut short (${z}): another computer wrote to the same list at that moment. It is not lost; it is kept here.`,
         geriKoy:'Put it back', geriTamam:'Put back.',
         kopyaBas:'COPIED FOLDER',
         kopyaNot:e => `This folder is a copy of another folder (${e}). The copy got its own place and its own session key; projects kept on this computer only stayed with the original.` }
  };
  const dil = () => (typeof A !== 'undefined' && A.dil) === 'en' ? 'en' : 'tr';
  const m = () => M[dil()];
  const zaman = z => { try{ return new Date(z).toLocaleString(dil() === 'en' ? 'en-GB' : 'tr-TR', {dateStyle:'short', timeStyle:'short'}); }catch(_){ return z || ''; } };
  const SAKLA = 'rota-esitleme-anladim';
  const anladi = () => { try{ return localStorage.getItem(SAKLA) === '1'; }catch(_){ return false; } };
  /* one sentence for the folder screens (first run, Settings › Your data): data folder or a read-only work folder */
  window.esitlemeNotu = (app, isKlasoru) => { const a = m().app[app]; return a ? (isKlasoru ? m().notIs(a) : m().klasor(a)) : ''; };
  window.esitlemeAd = app => m().app[app] || '';  /* #441: the project's "keep on this computer only" switch names the app */

  let D = null;
  function ciz(){
    let s = document.getElementById('esitleme-serit');
    const sahne = document.querySelector('.sahne');
    if(!D || !sahne){ if(s) s.remove(); return; }
    const t = m(), parca = [];
    if(D.salt_okunur) parca.push(`<div class="es-satir" role="alert"><b>${esc(t.bas)}</b><span>${esc(D.diger ? t.diger(D.diger.ad, zaman(D.diger.zaman)) : t.salt)}</span>
      <span class="es-dug">${D.diger ? `<button class="dug ikinci kucuk" type="button" data-es="kal">${esc(t.kal)}</button>` : ''}<button class="dug ikinci kucuk" type="button" data-es="devral">${esc(t.devral)}</button></span></div>`);
    (D.cakismalar || []).forEach(c => parca.push(`<div class="es-satir" role="alert" data-rota="cakisma-kopyasi"><b>${esc(t.cakBas)}</b><span>${esc(t.cak((c.etiket || [])[dil() === 'en' ? 1 : 0] || c.ad, zaman(c.bizim_zaman), zaman(c.kopya_zaman)))}</span>
      <span class="es-dug"><button class="dug ikinci kucuk" type="button" data-es="bizim" data-ad="${esc(c.ad)}" data-kopya="${esc(c.kopya)}">${esc(t.bizim)}</button><button class="dug ikinci kucuk" type="button" data-es="kopya" data-ad="${esc(c.ad)}" data-kopya="${esc(c.kopya)}">${esc(t.kopya)}</button></span></div>`));
    (D.kurtarilan || []).forEach(k => parca.push(`<div class="es-satir" role="alert" data-rota="kurtarilan"><b>${esc(t.kurtBas)}</b><span>${esc(t.kurt(k.baslik, zaman(k.zaman)))}</span>
      <span class="es-dug"><button class="dug ikinci kucuk" type="button" data-es="geri_koy" data-id="${esc(k.id)}">${esc(t.geriKoy)}</button></span></div>`));
    if(D.kopya) parca.push(`<div class="es-satir" role="alert" data-rota="kopya-klasor"><b>${esc(t.kopyaBas)}</b><span>${esc(t.kopyaNot(D.kopya))}</span>
      <span class="es-dug"><button class="dug ikinci kucuk" type="button" data-es="kopya_tamam">${esc(t.anladim)}</button></span></div>`);
    if(D.saglayici && !anladi()) parca.push(`<div class="es-satir" data-rota="esitleme-not"><span>${esc(m().not(m().app[D.saglayici] || D.saglayici))}</span>
      <span class="es-dug"><button class="dug ikinci kucuk" type="button" data-es="anladim">${esc(t.anladim)}</button></span></div>`);
    if(!parca.length){ if(s) s.remove(); return; }
    if(!s){ s = document.createElement('div'); s.id = 'esitleme-serit'; s.className = 'esitleme-serit'; }
    if(s.parentNode !== sahne) sahne.insertBefore(s, sahne.firstChild);
    s.innerHTML = parca.join('');
  }
  async function yukle(){ try{ const r = await fetch('/api/v2/esitleme'); const j = r.ok ? await r.json() : null; D = j && j.ok !== false ? j : null;  /* a read: GET, never a write */ }catch(_){ D = null; }
    const sag = (D && D.saglayici) || '', yeni = sag !== (window.esitlemeSaglayici || '');
    window.esitlemeSaglayici = sag; ciz();
    if(yeni && sag && typeof tazele === 'function') tazele(true); }  /* the projects screen draws the #441 switch */
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-es]'); if(!b) return;
    const k = b.dataset.es, t = m();
    if(k === 'anladim'){ try{ localStorage.setItem(SAKLA, '1'); }catch(_){} return ciz(); }
    if(k === 'devral' && !confirm(t.devralSor(D && D.diger && D.diger.ad))) return;
    b.disabled = true;
    try{
      const govde = k === 'kal' ? {islem:'salt_okunur'} : k === 'devral' ? {islem:'devral'} : k === 'geri_koy' ? {islem:'geri_koy', id:b.dataset.id} : k === 'kopya_tamam' ? {islem:'kopya_tamam'} : {islem:'sec', ad:b.dataset.ad, kopya:b.dataset.kopya, kazanan:k};
      const j = await post('/api/v2/esitleme', govde);
      if(j && j.ok !== false){ D = j; ciz(); if(k === 'bizim' || k === 'kopya' || k === 'geri_koy'){ if(typeof tost === 'function') tost(k === 'geri_koy' ? t.geriTamam : t.tamam); if(typeof tazele === 'function') tazele(true); } }
      else b.disabled = false;
    }catch(err){ b.disabled = false; if(typeof tost === 'function') tost(err.message || T('hata')); }
  });
  const menu0 = window.menuCiz;  // the scene is redrawn with the menu: put the strip back (same as the copy strip)
  if(typeof menu0 === 'function') window.menuCiz = function(){ const r = menu0.apply(this, arguments); ciz(); return r; };
  yukle(); setInterval(yukle, 60000);  // another computer may take over while this page is open
  const st = document.createElement('style');
  st.textContent = `.esitleme-serit{border-bottom:1px solid var(--cizgi);background:var(--lac2);font-size:var(--t-3);color:var(--kemik)}
  .es-satir{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;padding:8px 16px}
  .es-satir + .es-satir{border-top:1px solid var(--cizgi)}
  .es-satir b{font:600 var(--t-2)/1.4 var(--mono);letter-spacing:.08em;color:var(--an)}
  .es-satir span:not(.es-dug){flex:1 1 320px;min-width:0;overflow-wrap:anywhere}
  .es-dug{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto}`;
  document.head.appendChild(st);
})();
