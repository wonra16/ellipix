/* Ellipix · PROJECT FOLDER HISTORY (Tur 16 d2): every agent turn's file changes in the project folder, with Undo and
   Redo for the whole turn or one file. The rows come from pano_core/dosya_gecmisi.py (GET /api/v2/dosya-gecmisi);
   an undo is a turn of its own, so it can be undone too (that is Redo). A later edit to the same file is never
   overwritten silently: the desk names it and the person chooses. What is not kept (large files, ignored paths,
   links) is said on the panel. */
sozlukEkle({
en:{ dg_bas:'Change history', dg_ac:'Change history',
  dg_alt:'Every time an agent changes files in this project folder, the change is kept here. You can undo a whole turn or a single file, and redo it.',
  dg_yukleniyor:'Loading…', dg_hata:'The change history could not be loaded.', dg_yok:'This project has no folder on this computer yet.',
  dg_bos:'No changes yet. The first time a connected agent works on this project, its file changes appear here.',
  dg_politika:(mb, n) => `Not kept: what the folder's .gitignore ignores; names starting with "." or "_" and tool folders (node_modules and the like); links (never followed); files over ${mb} MB (their change is listed, their content is not kept, so they cannot be put back); more than ${n} files.`,
  dg_saklama:'Keep changes for', dg_gun:g => `${g} days`, dg_alan:b => `Space used: ${b}`, dg_kaydedildi:g => `Saved: changes are kept for ${g} days.`,
  dg_sonHata:'The last snapshot could not be taken; the next agent turn tries again.',
  dg_atlanan:n => `${n} path(s) left out of the last snapshot`,
  dg_kaynak:{ajan:'agent turn', mcp:'agent call', mcp_oncesi:'found before its call (most likely its own edit)', dis:'changed outside an agent turn', geri_al:'undo', yeniden:'redo'},
  dg_bilinmiyor:'Unknown', dg_dosya:n => `${n} file${n===1?'':'s'}`, dg_ayrinti:'Files', dg_gizle:'Hide files',
  dg_geriAl:'Undo', dg_yeniden:'Redo', dg_dosyaGeri:'Undo this file', dg_dosyaYeniden:'Redo this file', dg_fark:'Show diff', dg_farkGizle:'Hide diff',
  dg_durum:{eklendi:'added', silindi:'removed', degisti:'changed'}, dg_geriAlindi:'undone', dg_ikili:'binary', dg_buyukDosya:'large file, not kept',
  dg_farkIkili:'No text diff for this file (binary or over 256 KB).', dg_farkKesildi:'Diff cut at 2,000 lines.',
  dg_tamamGeri:n => `Undone: ${n} file(s). You can redo it from the new row.`, dg_tamamYeniden:n => `Redone: ${n} file(s).`,
  dg_catisma:'These files changed after that turn. Undoing would overwrite the later change:', dg_zorla:'Overwrite and undo', dg_vazgec:'Cancel',
  dg_calisiyor:a => `${a || 'An agent'} is working in this folder now. Try again when it is done.`, dg_buyuk:'Large files are not kept, so they cannot be put back.' },
tr:{ dg_bas:'Değişiklik geçmişi', dg_ac:'Değişiklik geçmişi',
  dg_alt:'Bir ajan bu proje klasöründe dosya değiştirdiğinde değişiklik burada tutulur. Bütün turu ya da tek bir dosyayı geri alabilir, sonra yeniden uygulayabilirsin.',
  dg_yukleniyor:'Yükleniyor…', dg_hata:'Değişiklik geçmişi yüklenemedi.', dg_yok:'Bu projenin bu bilgisayarda henüz klasörü yok.',
  dg_bos:'Henüz değişiklik yok. Bağlı bir ajan bu projede ilk kez çalıştığında dosya değişiklikleri burada görünür.',
  dg_politika:(mb, n) => `Tutulmayanlar: klasörün .gitignore dosyasının saydığı yollar; "." ya da "_" ile başlayan adlar ve araç klasörleri (node_modules gibi); bağlantılar (hiç izlenmez); ${mb} MB'tan büyük dosyalar (değiştiği listede görünür ama içeriği tutulmaz, bu yüzden geri getirilemez); ${n} dosyanın ötesi.`,
  dg_saklama:'Değişiklikleri tut', dg_gun:g => `${g} gün`, dg_alan:b => `Kullanılan alan: ${b}`, dg_kaydedildi:g => `Kaydedildi: değişiklikler ${g} gün tutulur.`,
  dg_sonHata:'Son anlık görüntü alınamadı; bir sonraki ajan turunda yeniden denenir.',
  dg_atlanan:n => `Son anlık görüntüde ${n} yol dışarıda kaldı`,
  dg_kaynak:{ajan:'ajan turu', mcp:'ajan çağrısı', mcp_oncesi:'çağrısından önce bulundu (büyük ihtimalle kendi düzenlemesi)', dis:'ajan turu dışında değişti', geri_al:'geri alma', yeniden:'yeniden uygulama'},
  dg_bilinmiyor:'Bilinmiyor', dg_dosya:n => `${n} dosya`, dg_ayrinti:'Dosyalar', dg_gizle:'Dosyaları gizle',
  dg_geriAl:'Geri al', dg_yeniden:'Yeniden uygula', dg_dosyaGeri:'Bu dosyayı geri al', dg_dosyaYeniden:'Bu dosyayı yeniden uygula', dg_fark:'Farkı göster', dg_farkGizle:'Farkı gizle',
  dg_durum:{eklendi:'eklendi', silindi:'kaldırıldı', degisti:'değişti'}, dg_geriAlindi:'geri alındı', dg_ikili:'ikili dosya', dg_buyukDosya:'büyük dosya, tutulmadı',
  dg_farkIkili:'Bu dosya için metin farkı yok (ikili ya da 256 KB üstü).', dg_farkKesildi:'Fark 2.000 satırda kesildi.',
  dg_tamamGeri:n => `Geri alındı: ${n} dosya. Yeni satırdan yeniden uygulayabilirsin.`, dg_tamamYeniden:n => `Yeniden uygulandı: ${n} dosya.`,
  dg_catisma:'Bu dosyalar o turdan sonra değişti. Geri almak sonraki değişikliğin üstüne yazar:', dg_zorla:'Üstüne yaz ve geri al', dg_vazgec:'Vazgeç',
  dg_calisiyor:a => `${a || 'Bir ajan'} şu an bu klasörde çalışıyor. Bitince yeniden dene.`, dg_buyuk:'Büyük dosyalar tutulmaz, bu yüzden geri getirilemez.' }
});
(function(){
  const boyut = b => b >= 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB';
  async function al(yol){
    const r = await fetch(yol, {headers: {'X-Rota-Dil': A.dil}}); const j = await r.json().catch(() => ({}));
    if(!r.ok || !j.ok) throw new Error((j.error || {}).message || r.status); return j.data;
  }
  const kim = t => t.insan ? esc(window.gecmis ? gecmis.benAdi() : '') : esc(t.kim || T('dg_bilinmiyor'));
  const sayi = c => c.buyuk ? `<span class="soluk">${T('dg_buyukDosya')}</span>` : c.arti == null ? `<span class="soluk">${T('dg_ikili')}</span>`
    : `<span class="dg-arti">+${c.arti}</span> <span class="dg-eksi">−${c.eksi}</span>`;
  const farkHtml = f => f.ikili ? `<p class="soluk">${T(f.buyuk ? 'dg_buyuk' : 'dg_farkIkili')}</p>`
    : `<pre class="dg-fark">${(f.satirlar || []).map(s => `<span class="${s.startsWith('+') && !s.startsWith('+++') ? 'dg-arti' : s.startsWith('-') && !s.startsWith('---') ? 'dg-eksi' : s.startsWith('@@') ? 'soluk' : ''}">${esc(s)}</span>`).join('\n')}</pre>${f.kesildi ? `<p class="soluk">${T('dg_farkKesildi')}</p>` : ''}`;

  /** Render the folder history of project `pid` into `kok`. */
  async function ac(kok, pid){
    if(!kok) return;
    const st = {D: null, acik: new Set(), fark: {}, catisma: null};
    kok.dataset.dosyaGecmisi = pid; kok.setAttribute('role', 'region'); kok.setAttribute('aria-label', T('dg_bas'));
    const yukle = async () => {
      try{ st.D = await al('/api/v2/dosya-gecmisi?proje=' + encodeURIComponent(pid)); }
      catch(_){ kok.innerHTML = `<p class="soluk">${T('dg_hata')}</p>`; return false; } return true; };
    const ciz = () => {
      const D = st.D, P = D.politika || {};
      const secim = `<label class="dg-saklama etiket">${T('dg_saklama')} <select data-dgsaklama="1">${(P.secenekler || []).map(g => `<option value="${g}" ${g === P.saklama_gun ? 'selected' : ''}>${esc(T('dg_gun', g))}</option>`).join('')}</select></label>`;
      const cat = st.catisma ? `<div class="uyari-kutu dg-catisma" role="alert"><p>${T('dg_catisma')}</p><ul>${st.catisma.dosyalar.map(p => `<li><code>${esc(p)}</code></li>`).join('')}</ul>
        <div class="dugmeler"><button type="button" class="cip kir-c" data-dgzorla="1">${T('dg_zorla')}</button><button type="button" class="cip" data-dgvazgec="1">${T('dg_vazgec')}</button></div></div>` : '';
      const turlar = D.turlar || [];
      const satir = t => {
        const ac_ = st.acik.has(t.id), geri = t.degisen.some(c => c.geri_alindi), ileri = t.degisen.some(c => !c.geri_alindi && !c.buyuk);
        const dosyalar = ac_ ? `<ul class="dg-dosyalar">${t.degisen.map(c => { const k = t.id + '|' + c.yol, f = st.fark[k];
          return `<li class="dg-dosya"><div class="dg-dosya-ust"><code>${esc(c.yol)}</code> <span class="etiket">${esc(T('dg_durum')[c.durum] || c.durum)}</span> ${sayi(c)}${c.geri_alindi ? ` <b class="cip kucuk durgun">${T('dg_geriAlindi')}</b>` : ''}
            <span class="dugmeler"><button type="button" class="metin-dug" data-dgfark="${esc(k)}" aria-expanded="${!!f}">${T(f ? 'dg_farkGizle' : 'dg_fark')}</button>${c.buyuk ? '' : c.geri_alindi
              ? `<button type="button" class="metin-dug" data-dgyeniden="${esc(t.id)}" data-dgyol="${esc(c.yol)}">${T('dg_dosyaYeniden')}</button>`
              : `<button type="button" class="metin-dug" data-dggeri="${esc(t.id)}" data-dgyol="${esc(c.yol)}">${T('dg_dosyaGeri')}</button>`}</span></div>${f ? farkHtml(f) : ''}</li>`; }).join('')}</ul>` : '';
        return `<li class="gc-sat sol-cizgi ${t.insan ? 'sari-c' : 'an-c'}" data-dgtur="${esc(t.id)}"><span class="etiket">${esc(saatTarih(t.bitis))}</span> <span class="kim ${t.insan ? 'sen' : 'ajan'}">${kim(t)}</span> <span class="soluk">· ${esc((T('dg_kaynak') || {})[t.kaynak] || t.kaynak || '')}</span>
          <div class="gc-ne">${esc(T('dg_dosya', t.degisen.length))} · ${sayi({arti: t.degisen.reduce((a, c) => a + (c.arti || 0), 0), eksi: t.degisen.reduce((a, c) => a + (c.eksi || 0), 0)})}</div>
          <div class="dugmeler dg-dugmeler"><button type="button" class="cip kucuk" data-dgac="${esc(t.id)}" aria-expanded="${ac_}">${T(ac_ ? 'dg_gizle' : 'dg_ayrinti')}</button>${ileri ? `<button type="button" class="cip kucuk" data-dggeri="${esc(t.id)}">${T('dg_geriAl')}</button>` : ''}${geri ? `<button type="button" class="cip kucuk" data-dgyeniden="${esc(t.id)}">${T('dg_yeniden')}</button>` : ''}</div>${dosyalar}</li>`;
      };
      kok.innerHTML = `<div class="gc-bas"><h2 class="b-kucuk" tabindex="-1">${T('dg_bas')}</h2>${secim}</div>
        <p class="soluk gc-alt">${T('dg_alt')}</p>
        <p class="soluk dg-politika">${esc(T('dg_politika', P.sinir_mb, P.max_dosya))}${D.boyut_bayt ? ' ' + esc(T('dg_alan', boyut(D.boyut_bayt))) : ''}${(D.atlanan || []).length ? ' · ' + esc(T('dg_atlanan', D.atlanan.length)) : ''}</p>
        ${D.son_hata ? `<p class="kir">${T('dg_sonHata')}</p>` : ''}${cat}
        ${!D.var ? `<p class="bos-sonuc soluk">${T('dg_yok')}</p>` : turlar.length ? `<ol class="gc-liste dg-liste">${turlar.map(satir).join('')}</ol>` : `<p class="bos-sonuc soluk">${T('dg_bos')}</p>`}`;
    };
    const islem = async (tur, yol, yeniden, zorla) => {
      try{
        const j = await post('/api/v2/dosya-gecmisi/' + (yeniden ? 'yeniden' : 'geri-al'), {proje: pid, tur, ...(yol ? {yol} : {}), ...(zorla ? {zorla: true} : {})});
        st.catisma = null; tost(T(yeniden ? 'dg_tamamYeniden' : 'dg_tamamGeri', ((j.data || {}).yollar || []).length));
      }catch(err){
        const v = (err && err.veri) || {}, d = v.data || {};
        if((d.catisma || []).length) st.catisma = {tur, yol, yeniden, dosyalar: d.catisma};
        else tost(d.calisan ? T('dg_calisiyor', d.calisan[0]) : d.buyuk ? T('dg_buyuk') : (v.error || {}).message || T('dg_hata'));
      }
      if(await yukle()) ciz();
    };
    kok.onclick = async e => {
      const b = e.target.closest('button'); if(!b || !kok.contains(b)) return; const d = b.dataset;
      if(Object.keys(d).some(k => k.startsWith('dg'))) e.stopPropagation();  // the page's own click handler never sees these
      if(d.dgac){ st.acik.has(d.dgac) ? st.acik.delete(d.dgac) : st.acik.add(d.dgac); ciz(); kok.querySelector(`[data-dgac="${d.dgac}"]`)?.focus(); return; }
      if(d.dgfark){ const [tur, ...r] = d.dgfark.split('|'), yol = r.join('|');
        if(st.fark[d.dgfark]) delete st.fark[d.dgfark];
        else{ try{ st.fark[d.dgfark] = await al(`/api/v2/dosya-gecmisi/fark?proje=${encodeURIComponent(pid)}&tur=${encodeURIComponent(tur)}&yol=${encodeURIComponent(yol)}`); }catch(_){ return tost(T('dg_hata')); } }
        ciz(); return; }
      if(d.dggeri) return islem(d.dggeri, d.dgyol, false, false);
      if(d.dgyeniden) return islem(d.dgyeniden, d.dgyol, true, false);
      if(d.dgzorla && st.catisma){ const c = st.catisma; return islem(c.tur, c.yol, c.yeniden, true); }
      if(d.dgvazgec){ st.catisma = null; ciz(); }
    };
    kok.onchange = async e => {
      const s = e.target.closest('[data-dgsaklama]'); if(!s) return;
      try{ await post('/api/v2/dosya-gecmisi/saklama', {gun: +s.value}); tost(T('dg_kaydedildi', +s.value)); }catch(_){ tost(T('dg_hata')); }
      if(await yukle()) ciz();
    };
    kok.innerHTML = `<p class="soluk">${T('dg_yukleniyor')}</p>`;
    if(await yukle()) ciz();
  }
  window.dosyaGecmisi = {ac};
})();
