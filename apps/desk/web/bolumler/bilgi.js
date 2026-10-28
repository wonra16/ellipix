/* Ellipix · BİLGİ bölümü (ikinci beyin) · eski Ellipix "Bilgi Merkezi" aynen: Kaynaklar (ara, kategori/durum süzgeci, not, deneme 3 gün,
   projeye bağla, yeni kaynak ekle, hızlı yakala, ortak projeye ekle) · Raporlar (okuyucu + tür süzgeci + "yeni" işareti) ·
   Kararlar·Dersler (ADR + ders okuyucu) · Temizlik (doktor + onay/ret; silme yok, arşiv). */
sozlukEkle({
en:{ b_bilgi:'Knowledge', n_bilgi:'<b>Your second brain.</b> Every tool, model and method found, tried or decided on — with why it matters. Look here first before any job.',
  bl_kaynaklar:'Sources', bl_raporlar:'Reports', bl_kd:'Decisions and lessons', bl_temizlik:'Cleanup',
  kaynakAra:'Search sources: sound, video, free, 3D…', tumKat:'All categories', tumDurum:'All statuses', kaynakN:n=>`${n} sources`,
  dd_deneniyor:'Trying', dd_denenecek:'To try', dd_incelenmedi:'Not reviewed', dd_aday:'Candidate', dd_inceleniyor:'Reviewing', dd_incelendi:'Reviewed', dd_kurulu:'Installed', dd_denendi:'Tried', dd_beklemede:'On hold', dd_kaynak:'Source (account/site)', dd_uyuyor:'Sleeping', dd_elendi:'Dropped', dd_arsiv:'Archive',
  denemeGun:g=>`trial day ${g} / 3`, baslangicYok:'no start date', not:'✎ Note', notPh:'Note about this source…', deneyelim:'Let\'s try', devam3:'Continue (3 days)', bitir:'Finish', projeyeEkle:'Add to project…', yer:'Location on disk',
  yeniKaynak:'+ Add a source to the brain', kAd:'Tool / source name', kLink:'Link', kNe:'What is it for?', kKat:'Category (e.g. Sound)', ekle:'Add', eklendi:'Added.',
  denemeBasladi:'Trial started: tried within 3 days, then you are asked.', sureUzadi:'Timer restarted from today (3 days).', denemeBitti:'Trial finished; card is "reviewed".', projeyeEklendi:'Added to project.',
  rt_hepsi:'All', rt_radar:'Radar', rt_arastirma:'Research', rt_derin:'Deep review', rt_x:'X scan', rt_taslak:'X drafts', rt_diger:'Other', yeni:'NEW',
  kararlar:'Decisions (why we chose this)', dersler:'Lessons (from projects)', solSec:'Pick one from the left.', kdYok:'No decisions or lessons yet.',
  doktor:'Doctor report', doktorYok:'has not run yet', onemli:'Important', dikkat:'Attention',
  temizOneri:n=>`Cleanup suggestions (${n})`, temizAlt:'Nothing is deleted: what you approve goes to the archive. Rule-type suggestions only become a job for the agent. Close the ones you don\'t want with "Reject".',
  hepsiniSec:'Select all', secOnayla:'Approve selected', secReddet:'Reject selected', temizYok:'No suggestions waiting. The system is clean.', gecmis:n=>`History (${n})`,
  tt_hafiza:'Memory', tt_rapor:'Report', tt_kart:'Knowledge card', tt_proje:'Project', td_onaylandi:'Approved', td_yapildi:'Done', td_reddedildi:'Rejected', td_claude_bekliyor:'Agent will do',
  onceSec:'Select at least one first.', temizlendi:'Done (moved to archive).', reddedildi:'Rejected.',
  kd_duzenle:'✎ Edit', kd_kaydet:'Save', kd_arsiv:'Archive', kd_birlestir:'Merge into…', kd_birlestirPh:'target card id (e.g. d-061)', kd_etiket:'tags, comma separated', kd_tamam:'Saved (goes to the agent with Apply).', kd_arsivSor:'Move this card to the archive? (nothing is deleted)',
  bl_bolumler:'Sections', bo_alt:'Every source sits in exactly one section, with tags. Each section starts with what we learned, with evidence.', bo_kart:n=>`${n} cards`, bo_ders:'What we learned', bo_yanlis:'What we are doing wrong', bo_kaynak:'Evidence (reports)', bo_geri:'← All sections', bo_kartlar:'Cards in this section', bo_tahmin:'auto-sorted', tumBolum:'All sections',
  dk_alan:'Area', dk_ne:'What we do', dk_kalite:'Where quality rises', dk_yanlis:'What we do wrong now', dk_deneme:'1 short trial', dk_karar:'Waiting for your decision (also in "Your turn")'
},
tr:{ b_bilgi:'Bilgi', n_bilgi:'Projelerin dayandığı her şey burada.',
  bl_kaynaklar:'Kaynaklar', bl_raporlar:'Raporlar', bl_kd:'Kararlar ve dersler', bl_temizlik:'Temizlik',
  kaynakAra:'Kaynaklarda ara: ses, video, ücretsiz, 3D…', tumKat:'Tüm kategoriler', tumDurum:'Tüm durumlar', kaynakN:n=>`${n} kaynak`,
  dd_deneniyor:'Deneniyor', dd_denenecek:'Denenecek', dd_incelenmedi:'İncelenmedi', dd_aday:'Aday', dd_inceleniyor:'İnceleniyor', dd_incelendi:'İncelendi', dd_kurulu:'Kurulu', dd_denendi:'Denendi', dd_beklemede:'Beklemede', dd_kaynak:'Kaynak (hesap/site)', dd_uyuyor:'Uyuyor', dd_elendi:'Elendi', dd_arsiv:'Arşiv',
  denemeGun:g=>`deneme ${g}. gün / 3`, baslangicYok:'başlangıç tarihi yok', not:'✎ Not', notPh:'Bu kaynakla ilgili not…', deneyelim:'Deneyelim', devam3:'Devam (3 gün)', bitir:'Bitir', projeyeEkle:'Projeye ekle…', yer:'Bilgisayardaki yeri',
  yeniKaynak:'+ Beyne kaynak ekle', kAd:'Araç / kaynak adı', kLink:'Link', kNe:'Ne için kullanılır?', kKat:'Kategori (ör. Ses)', ekle:'Ekle', eklendi:'Eklendi.',
  denemeBasladi:'Deneme başladı: 3 gün içinde denenir, sonra sana sorulur.', sureUzadi:'Süre bugünden yeniden başladı (3 gün).', denemeBitti:'Deneme bitti, kart "incelendi".', projeyeEklendi:'Projeye eklendi.',
  rt_hepsi:'Hepsi', rt_radar:'Radar', rt_arastirma:'Araştırma', rt_derin:'Derin inceleme', rt_x:'X taraması', rt_taslak:'X taslakları', rt_diger:'Diğer', yeni:'YENİ',
  kararlar:'Kararlar (neden bunu seçtik)', dersler:'Dersler (projelerden çıkanlar)', solSec:'Soldan birini seç.', kdYok:'Henüz karar ya da ders yok.',
  doktor:'Sistem kontrolü', doktorYok:'henüz çalışmadı', onemli:'Önemli', dikkat:'Dikkat',
  temizOneri:n=>`Temizlik önerileri (${n})`, temizAlt:'Hiçbir şey silinmez: onayladıkların arşive kalkar. Kural ekleme gibi öneriler yalnız ajana iş olarak düşer. İstemediklerini "Reddet" ile kapat.',
  hepsiniSec:'Hepsini seç', secOnayla:'Seçilenleri onayla', secReddet:'Seçilenleri reddet', temizYok:'Bekleyen öneri yok. Sistem temiz.', gecmis:n=>`Geçmiş (${n})`,
  tt_hafiza:'Hafıza', tt_rapor:'Rapor', tt_kart:'Bilgi kartı', tt_proje:'Proje', td_onaylandi:'Onaylandı', td_yapildi:'Yapıldı', td_reddedildi:'Reddedildi', td_claude_bekliyor:'Ajan yapacak',
  onceSec:'Önce en az bir öneri işaretle.', temizlendi:'Temizlendi (arşive kalktı).', reddedildi:'Reddedildi.',
  kd_duzenle:'✎ Düzenle', kd_kaydet:'Kaydet', kd_arsiv:'Arşive kaldır', kd_birlestir:'Şununla birleştir…', kd_birlestirPh:'hedef kart kimliği (ör. d-061)', kd_etiket:'etiketler, virgülle', kd_tamam:'Kaydedildi (Uygula ile ajana gider).', kd_arsivSor:'Bu kart arşive kalksın mı? (hiçbir şey silinmez)',
  bl_bolumler:'Bölümler', bo_alt:'Her kaynak tek bir bölümde durur, yanında etiketleri olur. Her bölüm "bundan ne ders çıkardık" özetiyle başlar (kaynaklı).', bo_kart:n=>`${n} kart`, bo_ders:'Bu bölümden ne ders çıkardık', bo_yanlis:'Şu an neyi yanlış yapıyoruz', bo_kaynak:'Kaynak (raporlar)', bo_geri:'← Bütün bölümler', bo_kartlar:'Bu bölümün kartları', bo_tahmin:'otomatik yerleşti', tumBolum:'Tüm bölümler',
  dk_alan:'Alan', dk_ne:'Ne yaparız', dk_kalite:'Kalite nereye çıkar', dk_yanlis:'Neyi yanlış yapıyoruz', dk_deneme:'1 kısa deneme', dk_karar:'Senin kararını bekliyor ("Sıra sende"de de var)'
}});
(() => {
const DURUMLAR = ['deneniyor','denenecek','incelenmedi','aday','inceleniyor','incelendi','kurulu','denendi','beklemede','kaynak','uyuyor','elendi','arsiv'];
let kat = 'hepsi', durum = 'hepsi', ara = '', ekleAcik = false;
const kartNot = new Set(), temizSec = new Set(), kartDuz = new Set();
function duzenForm(d){
  const B = BOLUMLER(), id = esc(d.id);
  return `<form data-kartform="${id}" style="margin-top:8px;display:grid;gap:6px">
    <input name="ad" value="${esc(d.ad||'')}" aria-label="ad"><input name="link" value="${esc(d.link||'')}" placeholder="link" aria-label="link">
    <textarea name="ne_icin" rows="3" aria-label="ne için">${esc(d.ne_icin||'')}</textarea>
    <select name="bolum" aria-label="bölüm">${B.map(b=>`<option value="${esc(b.id)}" ${b.id===d.bolum?'selected':''}>${esc(b.ad)}</option>`).join('')}</select>
    <input name="etiketler" value="${esc((d.etiketler||[]).join(', '))}" placeholder="${esc(T('kd_etiket'))}">
    <select name="durum" aria-label="durum">${DURUMLAR.filter(x=>x!=='arsiv').map(x=>`<option value="${x}" ${x===d.durum?'selected':''}>${esc(dd(x))}</option>`).join('')}</select>
    <div class="dugmeler" style="margin:0"><button class="dug kucuk">${T('kd_kaydet')}</button><button type="button" class="cip kucuk" data-kartarsiv="${id}">${T('kd_arsiv')}</button></div>
    <div class="mini-form" style="margin:0"><input id="kb-${id}" placeholder="${esc(T('kd_birlestirPh'))}"><button type="button" class="cip kucuk" data-kartbirles="${id}">${T('kd_birlestir')}</button></div></form>`;
}
const okunan = new Set((() => { try{ return JSON.parse(yerel.al('pano2-okunan')||'[]'); }catch(_){ return []; } })());
let raporTur = 'hepsi';
const dd = d => T('dd_'+d) !== 'dd_'+d ? T('dd_'+d) : d;

function suz(){
  const q = kucult(ara.trim());  // accent-free: "ucretsiz" finds "ücretsiz" (D3-13)
  return (V.depo||[]).filter(d => d.durum!=='arsiv' || durum==='arsiv').filter(d => (kat==='hepsi'||d.bolum===kat) && (durum==='hepsi'||d.durum===durum)
    && (!q || kucult([d.ad,d.ne_icin,d.kategori,d.link,d.yer,d.proje,(d.etiketler||[]).join(' ')].join(' ')).includes(q)))
    .sort((a,b)=>(b.durum==='deneniyor')-(a.durum==='deneniyor') || String(b.tarih||'').localeCompare(String(a.tarih||'')));
}
function denemeCip(d){
  if(d.durum!=='deneniyor') return '';
  const g = d.deneme_baslangic ? -gunFark(d.deneme_baslangic) : null;
  return `<span class="cip kucuk durgun ${g==null||g>3?'kir-c':g>=2?'sari-c':'an-c'}">${g==null?T('baslangicYok'):T('denemeGun', g)}</span>`;
}
function izgara(){
  const l = suz(), P = (V.projeler||[]).filter(p=>p.durum!=='arsiv'), pAd = id => (P.find(p=>p.id===id)||{}).ad || id;
  return `<div class="etiket" style="margin-bottom:10px">${T('kaynakN', l.length)}</div><div class="izgara">${l.slice(0,150).map(d=>`<article class="kart">
    <div class="ust-sira"><span class="etiket">${esc(bolumAd(d.bolum)||d.kategori||'')}${d.bolum_tahmin?` · <span class="soluk">${T('bo_tahmin')}</span>`:''}</span><span class="cip kucuk durgun ${d.durum==='kurulu'?'an-c':d.durum==='deneniyor'?'kir-c':['inceleniyor','denenecek'].includes(d.durum)?'sari-c':''}">${esc(dd(d.durum))}</span></div>
    <h3 style="font-size:var(--t-6)">${esc(kisalt(d.ad,80))}</h3>${denemeCip(d)}${(d.etiketler||[]).length?`<div>${d.etiketler.map(e=>`<span class="cip kucuk durgun" style="margin:0 4px 4px 0">#${esc(e)}</span>`).join('')}</div>`:''}
    ${String(d.proje||'').split(',').filter(Boolean).map(id=>`<span class="etiket an">◆ ${esc(kisalt(pAd(id),40))}</span>`).join('')}
    <p>${esc(kisalt(d.ne_icin,240))}</p>${d.yer?`<div class="etiket" title="${T('yer')}" style="text-transform:none;overflow-wrap:anywhere">${esc(d.yer)}</div>`:''}
    ${kartDuz.has(d.id)?duzenForm(d):''}
    ${kartNot.has(d.id)?`${balonlar(d.notlar)}<div class="mini-form"><input id="kn-${esc(d.id)}" placeholder="${esc(T('notPh'))}"><button class="dug kucuk" data-kartnotyaz="${esc(d.id)}">${T('kaydet')}</button></div>`:''}
    <div class="alt-sira">${d.link?`<a class="cip kucuk" href="${esc(d.link)}" target="_blank" rel="noopener noreferrer">${T('ac')} ↗</a>`:''}
      <button class="cip kucuk" data-kartnot="${esc(d.id)}">${T('not')}${(d.notlar||[]).length?' '+d.notlar.length:''}</button>
      <button class="cip kucuk" data-kartduz="${esc(d.id)}">${T('kd_duzenle')}</button>
      ${['incelenmedi','aday','incelendi','denenecek'].includes(d.durum)?`<button class="cip kucuk" data-depodurum="${esc(d.id)}" data-deger="deneniyor">${T('deneyelim')}</button>`:''}
      ${d.durum==='deneniyor'?`<button class="cip kucuk" data-depodurum="${esc(d.id)}" data-deger="uzat">${T('devam3')}</button><button class="cip kucuk" data-depodurum="${esc(d.id)}" data-deger="incelendi">${T('bitir')}</button>`:''}
      ${P.length?`<select data-baglasec="${esc(d.id)}" aria-label="project" style="font-size:var(--t-2);padding:5px 8px"><option value="">${T('projeyeEkle')}</option>${P.map(p=>`<option value="${esc(p.id)}">${esc(kisalt(p.ad,50))}</option>`).join('')}</select>`:''}</div>
  </article>`).join('') || `<div class="bos">—</div>`}</div>`;
}
function kaynaklar(){
  if(window.depoAra){ ara = window.depoAra; kat = 'hepsi'; durum = 'hepsi'; window.depoAra = null; }
  const D = V.depo||[], katlar = BOLUMLER().map(b=>b.id).filter(id=>D.some(d=>d.bolum===id));
  const durumlar = DURUMLAR.filter(k=>D.some(d=>d.durum===k));
  return `<div class="mini-form" style="margin:0 0 14px"><input id="depo-ara" placeholder="${esc(T('kaynakAra'))}" value="${esc(ara)}" autocomplete="off" aria-label="search"><button class="dug ikinci kucuk" data-ekleac="1">${T('yeniKaynak')}</button></div>
    ${ekleAcik?`<form class="panel ekle-form" data-ekleform="depo" style="margin-bottom:14px"><input name="ad" placeholder="${esc(T('kAd'))}" required><input name="link" placeholder="${esc(T('kLink'))}"><input name="ne_icin" placeholder="${esc(T('kNe'))}"><input name="kategori" placeholder="${esc(T('kKat'))}"><button class="dug kucuk">${T('ekle')}</button></form>`:''}
    <div class="filtre"><button class="cip kucuk ${kat==='hepsi'?'on':''}" data-bkat="hepsi">${T('tumBolum')}</button>${katlar.map(k=>`<button class="cip kucuk ${kat===k?'on':''}" data-bkat="${esc(k)}">${esc(bolumAd(k))} · ${D.filter(d=>d.bolum===k).length}</button>`).join('')}</div>
    <div class="filtre"><button class="cip kucuk ${durum==='hepsi'?'on':''}" data-bdurum="hepsi">${T('tumDurum')}</button>${durumlar.map(k=>`<button class="cip kucuk ${durum===k?'on':''}" data-bdurum="${k}">${esc(dd(k))} · ${D.filter(d=>d.durum===k).length}</button>`).join('')}</div>
    <div id="depo-izgara">${izgara()}</div>`;
}
/* 20 Eki · BÖLÜMLER (sahibi 14 bölümü onayladı): veri V.bilgi_bolumleri (pano/veri/bilgi_bolumleri.json) + depo.json "bolum" */
let bolumSec = null;
const BOLUMLER = () => ((V.bilgi_bolumleri||{}).bolumler||[]).slice().sort((a,b)=>a.sira-b.sira);
const bolumAd = id => (BOLUMLER().find(b=>b.id===id)||{}).ad || '';
const raporAdi = y => { const m = String(y||'').replace(/\\/g,'/').match(/radar\/raporlar\/([^/]+\.md)$/); return m && (V.raporlar||[]).some(r=>r.ad===m[1]) ? m[1] : ''; };
function kaynakDug(y){ const r = raporAdi(y); return r ? `<button class="cip kucuk" data-raporgit="${esc(r)}">📄 ${esc(r)}</button>` : `<span class="cip kucuk durgun" title="${esc(y)}">${esc(String(y).split(/[\\/]/).pop())}</span>`; }
function dersKarti(k){
  return `<div class="panel" style="border-left:3px solid var(--kir, #ff4655)"><div class="b-orta">${esc(k.baslik)}</div>
    <ol style="margin:12px 0 0 18px;line-height:1.55">${(k.maddeler||[]).map(m=>`<li style="margin-bottom:6px">${esc(m)}</li>`).join('')}</ol>
    <div class="tablo ders-tablo" style="margin-top:14px"><table><thead><tr><th>${T('dk_alan')}</th><th>${T('dk_ne')}</th><th>${T('dk_kalite')}</th><th>${T('dk_yanlis')}</th><th>${T('dk_deneme')}</th></tr></thead>
      <tbody>${(k.tablo||[]).map(r=>`<tr><td><b>${esc(r.alan)}</b></td><td data-b="${esc(T('dk_ne'))}">${esc(r.ne)}</td><td data-b="${esc(T('dk_kalite'))}">${esc(r.kalite)}</td><td data-b="${esc(T('dk_yanlis'))}">${esc(r.yanlis)}</td><td data-b="${esc(T('dk_deneme'))}">${esc(r.deneme)}</td></tr>`).join('')}</tbody></table></div>
    ${(k.bekleyen_kararlar||[]).length?`<div class="sol-cizgi sari-c" style="margin-top:12px"><b>${T('dk_karar')}:</b><ul style="margin:6px 0 0 18px">${k.bekleyen_kararlar.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`:''}
    <div class="dugmeler" style="margin-top:10px">${(k.kaynak||[]).map(kaynakDug).join('')}${k.link?`<a class="cip kucuk" href="${esc(k.link)}" target="_blank" rel="noopener noreferrer">${T('ac')} ↗</a>`:''}</div></div>`;
}
function bolumler(){
  const B = BOLUMLER(), D = V.depo||[];
  if(bolumSec && !B.some(b=>b.id===bolumSec)) bolumSec = null;
  if(!bolumSec) return `<div class="soluk" style="margin:0 0 14px;font-size:var(--t-4)">${T('bo_alt')}</div><div class="izgara">${B.map(b=>`<article class="kart" data-bolumac="${esc(b.id)}" data-tikla="1" style="cursor:pointer">
      <div class="ust-sira"><span class="etiket">${String(b.sira).padStart(2,'0')}</span><span class="cip kucuk durgun">${T('bo_kart', D.filter(d=>d.bolum===b.id).length)}</span></div>
      <h3 style="font-size:var(--t-6)">${esc(b.ad)}</h3><p class="soluk" style="font-size:var(--t-3)">${esc(b.aciklama||'')}</p>
      <p style="font-size:var(--t-4)">${esc(kisalt((b.ders||[])[0]||'', 170))}</p>
      ${(b.ders_kartlari||[]).length?`<span class="cip kucuk durgun an-c">★ ${esc(kisalt(b.ders_kartlari[0].baslik, 60))}</span>`:''}
      <div class="alt-sira"><button class="cip kucuk" data-bolumac="${esc(b.id)}">${T('ac')} →</button></div></article>`).join('')}</div>`;
  const b = B.find(x=>x.id===bolumSec), sayi = D.filter(d=>d.bolum===b.id).length;
  kat = b.id;
  return `<div class="dugmeler" style="margin:0 0 12px"><button class="cip kucuk" data-bolumac="">${T('bo_geri')}</button></div>
    <div class="panel"><div class="etiket">${String(b.sira).padStart(2,'0')} · ${T('bo_kart', sayi)}</div><div class="b-orta" style="margin-top:4px">${esc(b.ad)}</div><div class="soluk" style="font-size:var(--t-3)">${esc(b.aciklama||'')}</div>
      <div class="b-kucuk" style="margin-top:14px">${T('bo_ders')}</div><ul style="margin:8px 0 0 18px;line-height:1.55">${(b.ders||[]).map(m=>`<li style="margin-bottom:6px">${esc(m)}</li>`).join('')}</ul>
      ${b.yanlis?`<div class="sol-cizgi kir-c" style="margin-top:10px;font-size:var(--t-4)"><b>${T('bo_yanlis')}:</b> ${esc(b.yanlis)}</div>`:''}
      <div class="dugmeler" style="margin-top:10px"><span class="etiket" style="align-self:center">${T('bo_kaynak')}</span>${(b.kaynaklar||[]).map(kaynakDug).join('')}</div></div>
    ${(b.ders_kartlari||[]).map(dersKarti).join('')}
    <div class="b-kucuk" style="margin:18px 0 10px">${T('bo_kartlar')}</div><div id="depo-izgara">${izgara()}</div>`;
}
function raporlar(){
  const R = V.raporlar||[], turler = ['hepsi', ...new Set(R.map(r=>r.tur))];
  const l = R.filter(r => raporTur==='hepsi' || r.tur===raporTur);
  if(!window.raporSecili || !R.some(r=>r.ad===window.raporSecili)) window.raporSecili = (l[0]||{}).ad;
  const rt = t => T('rt_'+t) !== 'rt_'+t ? T('rt_'+t) : t;
  return `<div class="filtre">${turler.map(t=>`<button class="cip kucuk ${raporTur===t?'on':''}" data-rtur="${esc(t)}">${esc(rt(t))}</button>`).join('')}</div>
    <div class="okuyucu uc"><div class="ok-liste">${l.map(r=>`<button class="${r.ad===window.raporSecili?'on':''}" data-rapor-ac="${esc(r.ad)}"><span class="l-ad">${esc(r.baslik||rt(r.tur))}${!okunan.has(r.ad)&&(Date.now()/1000-r.degisti)<86400*2?`<span class="yeni">${T('yeni')}</span>`:''}</span><span class="etiket">${esc(rt(r.tur))} · ${guzelTarih(r.tarih)}</span></button>`).join('') || `<div class="bos">—</div>`}</div>
    <article class="md" id="bilgi-md"></article><nav class="toc" id="bilgi-toc" aria-label="contents"></nav></div>`;
}
function kd(){
  const L = [...(V.kararlar||[]).map(k=>({...k, tur:'karar'})), ...(V.dersler||[]).map(k=>({...k, tur:'ders'}))];
  if(!window.kdSecili && L.length) window.kdSecili = L[0].tur+'|'+L[0].ad;
  const dug = k => `<button class="${window.kdSecili===k.tur+'|'+k.ad?'on':''}" data-kd="${esc(k.tur+'|'+k.ad)}"><span class="l-ad">${esc(k.baslik||k.ad)}</span>${k.durum?`<span class="etiket">${esc(k.durum)}</span>`:''}</button>`;
  return L.length ? `<div class="okuyucu uc"><div class="ok-liste"><div class="etiket grup-bas">${T('kararlar')}</div>${L.filter(k=>k.tur==='karar').map(dug).join('')}<div class="etiket grup-bas">${T('dersler')}</div>${L.filter(k=>k.tur==='ders').map(dug).join('')}</div><article class="md" id="bilgi-md"><div class="bos">${T('solSec')}</div></article><nav class="toc" id="bilgi-toc" aria-label="contents"></nav></div>` : `<div class="bos">${T('kdYok')}</div>`;
}
function temizlik(){
  const TT = V.temizlik||[], bek = TT.filter(t=>t.durum==='oneri'), diger = TT.filter(t=>t.durum!=='oneri').reverse(), dk = V.doktor||{};
  const tt = x => T('tt_'+x) !== 'tt_'+x ? T('tt_'+x) : x, td = x => T('td_'+x) !== 'td_'+x ? T('td_'+x) : x;
  return `<div class="panel"><div class="b-kucuk">${T('doktor')}</div><div class="etiket" style="margin-top:4px">${dk.tarih?saatTarih(dk.tarih):T('doktorYok')}</div><div style="margin-top:8px;color:var(--kemik2)">${esc(dk.ozet||'')}</div>
      ${(dk.bulgular||[]).filter(b=>b.seviye!=='dusuk').map(b=>`<div class="sol-cizgi ${b.seviye==='yuksek'?'kir-c':'sari-c'}" style="font-size:var(--t-4)"><b>${b.seviye==='yuksek'?T('onemli'):T('dikkat')} · ${esc(b.konu)}:</b> ${esc(b.metin)}</div>`).join('')}</div>
    <div class="panel"><div class="b-kucuk">${T('temizOneri', bek.length)}</div><div class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('temizAlt')}</div>
      ${bek.length ? bek.map(t=>`<label class="secim"><input type="checkbox" data-tsec="${esc(t.id)}" ${temizSec.has(t.id)?'checked':''}><div><b>${esc(tt(t.tur))} · ${esc(t.hedef)}</b><div class="soluk" style="font-size:var(--t-3)">${esc(t.neden)}</div><div style="font-size:var(--t-3)">→ ${esc(t.aciklama)}</div></div></label>`).join('')
        + `<div class="dugmeler"><button class="cip kucuk" data-tumsec="1">${T('hepsiniSec')}</button><button class="dug kucuk" data-temizle="onayla">${T('secOnayla')}</button><button class="dug ikinci kucuk" data-temizle="reddet">${T('secReddet')}</button></div>`
        : `<div class="bos" style="margin-top:10px">${T('temizYok')}</div>`}
      ${diger.length?`<details style="margin-top:14px"><summary class="etiket">${T('gecmis', diger.length)}</summary>${diger.slice(0,80).map(t=>`<div class="sol-cizgi" style="font-size:var(--t-3)"><span class="cip kucuk durgun">${esc(td(t.durum))}</span> ${esc(t.hedef)} · ${esc(t.aciklama)}</div>`).join('')}</details>`:''}</div>`;
}
/* Okuyucuda seçim: sayfayı yeniden çizmeden yalnız sağdaki metni değiştir (19 Eki: tıklayınca en üste atıyordu, YENİ sönmüyordu) */
async function okuyucuAc(btn, url, okunduAd){
  btn.closest('.ok-liste').querySelectorAll('button.on').forEach(b=>b.classList.remove('on')); btn.classList.add('on');
  const y = btn.querySelector('.yeni'); if(y) y.remove();
  if(okunduAd && !okunan.has(okunduAd)){ okunan.add(okunduAd); yerel.koy('pano2-okunan', JSON.stringify([...okunan])); const rz = document.querySelector('[data-altsekme="raporlar"] .rz'); const n = BOLUM.bilgi.sayac('raporlar'); if(rz){ n ? rz.textContent = n : rz.remove(); } }
  const md = $('#bilgi-md'); await okuyucuYukle(md, $('#bilgi-toc'), url, okunduAd);
  if(innerWidth <= 900) md.scrollIntoView({behavior:'smooth', block:'start'});
}
BOLUM.bilgi = {
  alt: [['bolumler','bl_bolumler'],['kaynaklar','bl_kaynaklar'],['raporlar','bl_raporlar'],['kd','bl_kd'],['temizlik','bl_temizlik']],
  rozet: () => (V.temizlik||[]).filter(t=>t.durum==='oneri').length,
  sayac: k => k==='kaynaklar' ? (V.depo||[]).length : k==='temizlik' ?  /* METIN.md: the count sits on its tab */ (V.temizlik||[]).filter(t=>t.durum==='oneri').length : k==='raporlar' ? (V.raporlar||[]).filter(r=>!okunan.has(r.ad) && (Date.now()/1000-r.degisti)<86400*2).length : 0,
  ciz(a){ return bolumBas('bilgi') + ({bolumler, kaynaklar, raporlar, kd, temizlik}[a] || bolumler)(); },
  async sonra(kok, a){
    if(a==='raporlar' && window.raporSecili){ await okuyucuYukle($('#bilgi-md'), $('#bilgi-toc'), '/api/rapor?ad='+encodeURIComponent(window.raporSecili), window.raporSecili); if(!okunan.has(window.raporSecili)){ okunan.add(window.raporSecili); yerel.koy('pano2-okunan', JSON.stringify([...okunan])); } }
    if(a==='kd' && window.kdSecili){ const [tur, ad] = window.kdSecili.split('|'); await okuyucuYukle($('#bilgi-md'), $('#bilgi-toc'), (tur==='karar'?'/api/karar':'/api/ders')+'?ad='+encodeURIComponent(ad)); }
  },
  async tikla(e, t){
    const d = t.dataset;
    try{
      if(d.bolumac !== undefined && t.closest('[data-bolumac]')){ bolumSec = t.closest('[data-bolumac]').dataset.bolumac || null; if(!bolumSec) kat = 'hepsi'; await ciz(); window.scrollTo({top:0}); return; }
      if(d.raporgit){ window.raporSecili = d.raporgit; raporTur = 'hepsi'; alt.bilgi = 'raporlar'; return ciz(); }
      if(d.bkat){ kat = d.bkat; return ciz(); }
      if(d.bdurum){ durum = d.bdurum; return ciz(); }
      if(d.ekleac){ ekleAcik = !ekleAcik; await ciz(); const i = document.querySelector('[data-ekleform] input'); if(i) i.focus(); return; }
      if(d.kartduz){ kartDuz.has(d.kartduz) ? kartDuz.delete(d.kartduz) : kartDuz.add(d.kartduz); $('#depo-izgara').innerHTML = izgara(); return; }
      if(d.kartarsiv){ const n = prompt(T('kd_arsivSor') + '\n' + (A.dil==='tr'?'Neden? (kısa yaz; ajan bundan öğrenir)':'Why? (short; the agent learns from it)')); if(!n || n.trim().length<3) return; await post('/api/v2/duzen/kart', {id:d.kartarsiv, islem:'arsiv', neden:n}); kartDuz.delete(d.kartarsiv); tost(T('kd_tamam')); return tazele(true); }
      if(d.kartbirles){ const h = ((document.getElementById('kb-'+d.kartbirles)||{}).value||'').trim(); if(!h) return; await post('/api/v2/duzen/kart', {id:d.kartbirles, islem:'birlestir', hedef:h}); kartDuz.delete(d.kartbirles); tost(T('kd_tamam')); return tazele(true); }
      if(d.kartnot){ kartNot.has(d.kartnot) ? kartNot.delete(d.kartnot) : kartNot.add(d.kartnot); $('#depo-izgara').innerHTML = izgara(); const i = document.getElementById('kn-'+d.kartnot); if(i) i.focus(); return; }
      if(d.kartnotyaz){ const m = ((document.getElementById('kn-'+d.kartnotyaz)||{}).value||'').trim(); if(!m) return; await post('/api/kartnot', {id:d.kartnotyaz, metin:m}); tost(T('kaydedildi')); return tazele(true); }
      if(d.depodurum){
        const id = d.depodurum, v = d.deger, x = (V.depo||[]).find(z=>z.id===id)||{};
        const alan = v==='uzat' ? {deneme_baslangic: bugunStr()} : v==='incelendi' ? {durum:'incelendi', not:(x.not||'') + ` | ${bugunStr()} sahibi: denemeyi bitirdi`} : {durum:v};  // sunucu deneme_baslangic + deneme_kim:'sahibi' yazar
        if(await kaydet('depo', id, alan)){ tost(T(v==='deneniyor'?'denemeBasladi':v==='uzat'?'sureUzadi':'denemeBitti')); return tazele(true); } return;
      }
      if(d.rtur){ raporTur = d.rtur; window.raporSecili = null; return ciz(); }
      if(d.raporAc){ window.raporSecili = d.raporAc; return okuyucuAc(t, '/api/rapor?ad='+encodeURIComponent(d.raporAc), d.raporAc); }
      if(d.kd){ window.kdSecili = d.kd; const [tur, ad] = d.kd.split('|'); return okuyucuAc(t, (tur==='karar'?'/api/karar':'/api/ders')+'?ad='+encodeURIComponent(ad)); }
      if(d.tumsec){ (V.temizlik||[]).filter(x=>x.durum==='oneri').forEach(x=>temizSec.add(x.id)); return ciz(); }
      if(d.temizle){
        if(!temizSec.size) return tost(T('onceSec'));
        await post('/api/temizlik', {ids:[...temizSec], karar:d.temizle}); temizSec.clear(); tost(T(d.temizle==='onayla'?'temizlendi':'reddedildi')); return tazele(true);
      }
    }catch(_){ tost(T('hata')); }
  },
  async degisti(e){
    const k = e.target.closest('[data-tsec]'); if(k){ k.checked ? temizSec.add(k.dataset.tsec) : temizSec.delete(k.dataset.tsec); return; }
    const s = e.target.closest('[data-baglasec]'); if(!s || !s.value) return;
    try{ await post('/api/bagla', {proje:s.value, depo:s.dataset.baglasec}); tost(T('projeyeEklendi')); await tazele(true); }catch(_){ tost(T('hata')); }
  },
  girdi(e){ if(e.target.id==='depo-ara'){ ara = e.target.value; $('#depo-izgara').innerHTML = izgara(); } },
  async gonder(e){
    const kf = e.target.closest('[data-kartform]');
    if(kf){ try{ await post('/api/v2/duzen/kart', {id:kf.dataset.kartform, islem:'duzenle', alanlar:Object.fromEntries(new FormData(kf).entries())}); kartDuz.delete(kf.dataset.kartform); tost(T('kd_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    const f = e.target.closest('[data-ekleform]'); if(!f) return;
    try{ await post('/api/ekle', {liste:'depo', alanlar:Object.fromEntries(new FormData(f).entries())}); ekleAcik = false; tost(T('eklendi')); await tazele(true); }catch(_){ tost(T('hata')); }
  }
};
})();
