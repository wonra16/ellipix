/* Ellipix · CHANGE AND STATUS HISTORY (#413 item 7, owner 13 Oct; #108 live work log) + meaningful-change notice (#129).
   One renderer for the project page and the canvas log panel, per project and per card: what changed, what was moved
   earlier, what was paused or stopped, what finished, what is half done; who did it (your profile name, or the agent)
   and when. The rows come from the records the desk already keeps (GET /api/v2/tuval/gunluk, pano_core/gecmis.py).
   The notice: V.onemli_degisiklik holds only the changes that matter (direction changed or you are needed, someone
   else did it); a project shows how many are new since you last opened its history, and those rows are marked.
   The direction stays yours: this screen only shows; every change is made where it was made. */
sozlukEkle({
en:{ gc_bas:'History', gc_basKart:t=>`History · ${t}`, gc_alt:'What changed, what moved up, what stopped, what is half done: who and when.',
  gc_f:{hepsi:'All', degisti:'Changed', one_alindi:'Moved up', durdu:'Paused or stopped', bitti:'Finished', karar:'Decisions', yarim:'Half done'},
  gc_bos:'Nothing here yet.', gc_bosF:'Nothing of this kind.', gc_yeni:'new', gc_neden:'Why', gc_kapat:'Close', gc_yukleniyor:'Loading…', gc_hata:'History could not be loaded.',
  gc_onemli:n=>`${n} change${n===1?'':'s'} that matter${n===1?'s':''}`, gc_onemliA:'Since you last looked. Only changes that move the work or need you are counted.',
  hp_bas:'Sensitive project (private work)', hp_alt:'Only models on this computer work on it: nothing of it goes to a cloud model, and no delivery page is made from it.', hp_kayit:'Saved: sensitive project.', hp_kalkti:'Saved: no longer sensitive.', yb_bas:'Keep on this computer only', yb_alt:a=>`This project does not go to ${a}; if the computer breaks, its backup is only on this computer.`, yb_kayit:'Saved: this project stays on this computer only.', yb_kalkti:'Saved: the project is back in your folder.', yb_eski:a=>`From now on this project's cards, notes, attachments and folder stay on this computer; ${a} keeps only a placeholder without its name. Text you copy from it into another project by hand goes with that project. Copies that synced before may still be in ${a}'s own recycle bin and version history; you can clear them there.`, yb_tasiniyor:a=>a ? `Moving; a file is open: ${a}. Close it and the move goes on by itself.` : 'Moving…',
  gc_ac:'Open history', gc_sen:'You', gc_kimin:'Whose job', gc_tum:'Whole project',
  gc_ne:{durum:(a,b)=>`Status: ${a||'—'} → ${b}`, sira:(a,b)=>`Order: ${a||'—'} → ${b}`, oncelik:(a,b)=>`Priority: ${a||'—'} → ${b||'—'}`,
    adim_ekle:'Step added', adim_bitti:'Step done', adim_geri:'Step reopened', karar:'Decision', not:'Note added', alan:'Details edited', eklendi:'Created',
    tuval:'Canvas edited', onay:'Approval card', ders_al:'Lesson taken in', ders_gec:'Lesson skipped', geri:'Undone',
    work_create:'Job opened', work_claim:'Took the job', work_submit:'Delivered', work_handoff:'Handed over', work_release:'Let the job go', kabul:'Accept or return',
    devral:'You took it over', loop:'Stuck twice at the same place', takildi_karar:'Stuck: decision', ata:'Assigned', human_ask:'Asked you', note_add:'Note added',
    canvas_apply:'Canvas changes applied', canvas_undo:'Canvas changes undone', bagla:'Linked', plan_onay:'Plan approved', kare_onay:'Frame approved',
    yarim_proje:x=>`Half done: ${x} steps done`, yarim_adim:'Taken, not finished', yarim_kart:'Started, not finished'},
  gc_durum:{fikir:'Idea', sirada:'Queued', yapiliyor:'In progress', durduruldu:'Paused', sonuc_bekleniyor:'Awaiting result', tuttu:'Worked', tutmadi:"Didn't work", arsiv:'Archived', calisiyor:'Working', takildi:'Stuck', kabul_bekliyor:'Waiting for you', review_pending:'In review', devredildi:'Handed over'} },
tr:{ gc_bas:'Geçmiş', gc_basKart:t=>`Geçmiş · ${t}`, gc_alt:'Ne değişti, ne öne alındı, ne durdu, ne yarım: kim, ne zaman.',
  gc_f:{hepsi:'Hepsi', degisti:'Değişen', one_alindi:'Öne alınan', durdu:'Duran ya da durdurulan', bitti:'Biten', karar:'Kararlar', yarim:'Yarım kalan'},
  gc_bos:'Henüz kayıt yok.', gc_bosF:'Bu türde kayıt yok.', gc_yeni:'yeni', gc_neden:'Neden', gc_kapat:'Kapat', gc_yukleniyor:'Yükleniyor…', gc_hata:'Geçmiş yüklenemedi.',
  gc_onemli:n=>`${n} önemli değişiklik`, gc_onemliA:'Son baktığından beri. Yalnız işin yönünü değiştiren ya da seni bekleyen değişiklikler sayılır.',
  hp_bas:'Hassas proje (gizli iş)', hp_alt:'Bu projede yalnız bu bilgisayardaki modeller çalışır: hiçbir parçası bulut modele gitmez, ondan teslim sayfası da oluşmaz.', hp_kayit:'Kaydedildi: hassas proje.', hp_kalkti:'Kaydedildi: artık hassas değil.', yb_bas:'Yalnız bu bilgisayarda tut', yb_alt:a=>`Bu proje ${ek(a, 'e')} gitmez; bilgisayar bozulursa yedeği yalnız bu bilgisayardadır.`, yb_kayit:'Kaydedildi: bu proje artık yalnız bu bilgisayarda.', yb_kalkti:'Kaydedildi: proje yeniden klasöründe.', yb_eski:a=>`Bundan sonra bu projenin kartları, notları, ekleri ve klasörü bu bilgisayarda kalır; ${a} yalnız adı olmayan bir yer tutucu görür. Buradan başka bir projeye elle kopyaladığın metin o projeyle gider. Daha önce eşitlenmiş kopyalar ${ek(a, 'in')} kendi çöp kutusunda ve sürüm geçmişinde kalabilir; istersen oradan temizleyebilirsin.`, yb_tasiniyor:a=>a ? `Taşınıyor, bir dosya açık: ${a}. Dosyayı kapatınca taşıma kendiliğinden sürer.` : 'Taşınıyor…',
  gc_ac:'Geçmişi aç', gc_sen:'Sen', gc_kimin:'Kimin işi', gc_tum:'Bütün proje',
  gc_ne:{durum:(a,b)=>`Durum: ${a||'—'} → ${b}`, sira:(a,b)=>`Sıra: ${a||'—'} → ${b}`, oncelik:(a,b)=>`Öncelik: ${a||'—'} → ${b||'—'}`,
    adim_ekle:'Adım eklendi', adim_bitti:'Adım bitti', adim_geri:'Adım yeniden açıldı', karar:'Karar', not:'Not eklendi', alan:'Bilgiler düzenlendi', eklendi:'Oluşturuldu',
    tuval:'Tuval düzenlendi', onay:'Onay kartı', ders_al:'Ders bu işe alındı', ders_gec:'Ders geçildi', geri:'Geri alındı',
    work_create:'İş açıldı', work_claim:'İşi aldı', work_submit:'Teslim etti', work_handoff:'Devretti', work_release:'İşi bıraktı', kabul:'Kabul ya da iade',
    devral:'Sen devraldın', loop:'Aynı yerde iki kez takıldı', takildi_karar:'Takıldı: karar', ata:'Atandı', human_ask:'Sana sordu', note_add:'Not eklendi',
    canvas_apply:'Tuval değişiklikleri uygulandı', canvas_undo:'Tuval değişiklikleri geri alındı', bagla:'Bağlandı', plan_onay:'Plan onaylandı', kare_onay:'Kare onaylandı',
    yarim_proje:x=>`Yarım: ${x} adım bitti`, yarim_adim:'Alındı, bitmedi', yarim_kart:'Başladı, bitmedi'},
  gc_durum:{fikir:'Fikir', sirada:'Sırada', yapiliyor:'Yapılıyor', durduruldu:'Durduruldu', sonuc_bekleniyor:'Sonuç bekleniyor', tuttu:'Tuttu', tutmadi:'Tutmadı', arsiv:'Arşivde', calisiyor:'Çalışıyor', takildi:'Takıldı', kabul_bekliyor:'Seni bekliyor', review_pending:'İncelemede', devredildi:'Devredildi'} }
});
/* #142/#383 lessons hand-over: lessons of a similar, closed job are offered at this job's start (GET /api/v2/ders-devri) */
sozlukEkle({
en:{ dd_bas:'Lessons from similar jobs', dd_alt:'These jobs are closed; what they taught can help this one. Take one in and it becomes a note your agent reads.',
  dd_al:'Use in this job', dd_gec:'Not needed', dd_alindi:'Lesson added to this job as a note.', dd_gecildi:'Skipped; it will not be offered here again.', dd_ortak:'Shared words' },
tr:{ dd_bas:'Benzer işlerden dersler', dd_alt:'Bu işler kapandı; öğrettikleri bu işe yarayabilir. Alırsan, ajanının okuduğu bir not olur.',
  dd_al:'Bu işte kullan', dd_gec:'Gerek yok', dd_alindi:'Ders bu işe not olarak eklendi.', dd_gecildi:'Geçildi; bu işte bir daha önerilmez.', dd_ortak:'Ortak kelimeler' }
});
(function(){
  const ANAHTAR = 'rota-gecmis-bakis', TURLER = ['hepsi','degisti','one_alindi','durdu','bitti','karar','yarim'];
  const bakis = () => { try{ return JSON.parse(yerel.al(ANAHTAR) || '{}') || {}; }catch(_){ return {}; } };
  // the last look is the newest row time seen, in the ledger's own clock format (local, no zone): comparing it with a UTC
  // ISO stamp would shift every row by the time zone
  const baktim = (pid, L) => { const b = bakis(), m = (L || []).reduce((a, r) => String(r.zaman || '') > a ? String(r.zaman) : a, b[pid] || '');
    if(m){ b[pid] = m; yerel.koy(ANAHTAR, JSON.stringify(b)); } };
  const benAdi = () => (typeof benAd === 'function' ? benAd() : T('gc_sen'));
  const durumAd = x => (T('gc_durum') || {})[x] || x;
  // ledger codes -> words (the desk's own lines and the work engine's events)
  const KOD = {'ad\u0131m eklendi':'adim_ekle', 'ad\u0131m yap\u0131ld\u0131':'adim_bitti', 'ad\u0131m geri al\u0131nd\u0131':'adim_geri', 'onay kart\u0131':'onay', 'onay karti':'onay', 'ders al\u0131nd\u0131':'ders_al', 'ders ge\u00e7ildi':'ders_gec', 'geri al\u0131nd\u0131':'geri'};
  function cumle(r){
    const N = T('gc_ne') || {}, ne = String(r.ne || ''), k = KOD[ne] || ne.replace(/^canvas_propose .*/, 'canvas_apply');
    if(['durum','alan'].includes(ne) && r.yeni) return N.durum(durumAd(r.eski), durumAd(r.yeni));
    if(ne === 'sira' || ne === 'oncelik') return N[ne](r.eski, r.yeni);
    if(k === 'yarim_proje') return N.yarim_proje(r.ayrinti);
    const v = N[k]; return typeof v === 'string' ? v : ne.replace(/_/g, ' ');
  }
  const kimHtml = r => r.insan ? `<span class="kim sen">${esc(benAdi())}</span>` : `<span class="kim ajan">${esc(r.kim_ad || (typeof AD === 'function' ? AD() : 'Agent'))}</span>`;
  const ayrinti = r => { const ne = String(r.ne || ''); if(['durum','sira','oncelik'].includes(ne) || ne === 'yarim_proje') return ''; const a = ne.startsWith('yarim_kart') && r.yeni ? `${r.ayrinti} (${durumAd(r.yeni)})` : r.ayrinti; return a ? `<span class="soluk"> · ${esc(kisalt(String(a), 120))}</span>` : ''; };
  const RENK = {durdu:'kir-c', one_alindi:'sari-c', bitti:'an-c', yarim:'kir-c'};

  /** Count of meaningful changes in a project since the person last opened its history (#129). */
  function yeniSay(pid){ const s = bakis()[pid] || ''; return ((typeof V !== 'undefined' && V && V.onemli_degisiklik) || []).filter(r => r.proje === pid && String(r.zaman) > s).length; }

  /** Render the history of project `pid` into element `kok`; opt.kart keeps one work card, opt.anahtar a card title
   *  (canvas-only cards have no work card: their rows are matched by title), opt.baslik names the card. */
  async function ac(kok, pid, opt = {}){
    if(!kok) return;
    const st = {f: 'hepsi', L: null}, onceki = bakis()[pid] || '';
    kok.dataset.gecmis = pid; kok.setAttribute('role', 'region'); kok.setAttribute('aria-label', T('gc_bas'));
    kok.innerHTML = `<p class="soluk">${T('gc_yukleniyor')}</p>`;
    try{
      const q = '/api/v2/tuval/gunluk?proje=' + encodeURIComponent(pid) + (opt.kart ? '&kart=' + encodeURIComponent(opt.kart) : '');
      const r = await fetch(q, {headers: {'X-Rota-Dil': A.dil}}); if(!r.ok) throw new Error(r.status);
      let L = (await r.json()).gunluk || [];
      if(opt.anahtar && !opt.kart){ const a = String(opt.anahtar).toLocaleLowerCase('tr').slice(0, 24); L = L.filter(x => String(x.ayrinti || '').toLocaleLowerCase('tr').includes(a)); }
      st.L = L;
    }catch(_){ kok.innerHTML = `<p class="soluk">${T('gc_hata')}</p>`; return; }
    const ciz = () => {
      const sec = st.L.filter(r => st.f === 'hepsi' || r.tur === st.f), say = t => t === 'hepsi' ? st.L.length : st.L.filter(r => r.tur === t).length;
      kok.innerHTML = `<div class="gc-bas"><h2 class="b-kucuk" tabindex="-1">${esc(opt.baslik ? T('gc_basKart', kisalt(opt.baslik, 40)) : T('gc_bas'))}</h2>${opt.kapat ? `<button type="button" class="metin-dug" data-gckapat="1" aria-label="${esc(T('gc_kapat'))}">✕</button>` : ''}</div>
        <p class="soluk gc-alt">${T('gc_alt')}</p>
        <div class="filtre gc-filtre" role="group" aria-label="${esc(T('gc_bas'))}">${TURLER.filter(t => t === 'hepsi' || say(t)).map(t => `<button type="button" class="cip kucuk ${st.f === t ? 'on' : ''}" aria-pressed="${st.f === t}" data-gcf="${t}">${esc(T('gc_f')[t])} · ${say(t)}</button>`).join('')}</div>
        ${sec.length ? `<ol class="gc-liste">${sec.map(r => { const yeni = r.onemli && String(r.zaman) > onceki;  // never looked = every meaningful change is new
          return `<li class="gc-sat sol-cizgi ${RENK[r.tur] || ''}" data-tur="${esc(r.tur)}"${yeni ? ' data-yeni="1"' : ''}><span class="etiket">${esc(saatTarih(r.zaman))}</span> ${kimHtml(r)}${yeni ? ` <b class="gc-yeni">${T('gc_yeni')}</b>` : ''}
            <div class="gc-ne">${esc(cumle(r))}${ayrinti(r)}</div>${r.neden && !['acil','durdur','devam','basla','yukari','asagi'].includes(r.neden) ? `<div class="alt">${T('gc_neden')}: ${esc(kisalt(r.neden, 180))}</div>` : ''}</li>`; }).join('')}</ol>`
          : `<p class="bos-sonuc soluk">${T(st.L.length ? 'gc_bosF' : 'gc_bos')}</p>`}`;
    };
    kok.onclick = e => { const b = e.target.closest('[data-gcf]'); if(b){ st.f = b.dataset.gcf; ciz(); kok.querySelector(`[data-gcf="${st.f}"]`)?.focus(); return; }
      if(e.target.closest('[data-gckapat]') && opt.kapat) opt.kapat(); };
    ciz(); if(!opt.kart && !opt.anahtar) baktim(pid, [...(st.L || []), ...((typeof V !== 'undefined' && V && V.onemli_degisiklik) || []).filter(r => r.proje === pid)]);
  }
  window.gecmis = {ac, yeniSay, benAdi};
})();
