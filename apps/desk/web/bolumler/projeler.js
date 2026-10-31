/* Ellipix · PROJECTS section · the old desk's "Projects" (12-13 Oct rules as they were): project list + filter, project page
   (10 stages + owner gates, to do/done, step tick/note/decision, new step, start now/stop/continue/order, quick note,
   result Worked/Did not work, end the work, share folder, project file, sources and reports) + Work proposals (approve/reject).
   OWNERSHIP: this file was handed to the "desk slice 2" session (asset list, approval card with preview, stage->output flow are added here).
   Opus · Claude · wonra */
sozlukEkle({
en:{ tuvaldeAc:'Open on canvas', ayrinti:'Details', sb_bas:'Start from a template', sb_benim:'mine', sb_yap:'Make template', sb_yapildi:'Template saved; it is under “Start from a template”.', sb_acildi:'Project opened from the template.', sb_neden:'Why you are asked', sb_sonuc:'What your answer changes', sb_not:'Your last note here', sb_kaynak:'Came from', sb_k:{onay:'an approval card', oneri:'a job proposal', sen:'you', plan:'a plan'},
  ak_akis:'Flow', pj_akis:'Flow', ak_ne:'<b>One list, top to bottom:</b> what waits for you, what is really in the queue, what got stuck. Everything else (projects) is one line at the bottom.',
  ak_sende:'Waiting for you', ak_sendeBos:'Nothing waits for you.', ak_yaptim:'✓ Done', ak_beklet:'Hold', ak_arsivle:'Archive', ak_geriAl:'Bring back',
  ak_sefte:x=>`In the queue`, ak_sefteAlt:(a,n)=>`Only work that is really queued or picked up shows here (a decision of yours, or "${a} do it"). Pressing Apply / Notify ${a} processes it.`,
  ak_ustaBos:a=>`Nothing queued and no one is working right now. Steps no one has picked up are under "Waiting over 48 h".`, ak_alindi:t=>`PICKED UP ${t}`, ak_sirada:t=>`QUEUED ${t}`,
  ak_sonKararlar:n=>`Your last decisions and what they changed (${n})`, ak_takilan:'Waiting over 48 h',
  ak_takilanAlt:(g,b,a)=>`${a} steps no one has picked up for more than ${g*24} hours: queued, not being worked on. One click each. If you leave one, it drops to "On hold" on day ${b} by itself (nothing is deleted).`,
  ak_takilanBos:'Nothing is stuck.', ak_kimseAlmadi:'no one picked it up', ak_ustaYapsin:a=>`${a} do it`, ak_hepsi:n=>`Show all (${n})`, ak_daha_az:'Show less',
  ak_bekletilen:n=>`On hold (${n})`, ak_duranKapanan:(a,b)=>`Paused / queued (${a}) · Closed (${b})`, ak_bekletmede:'on hold', ak_kartaGit:'Open the card',
  ak_nSende:n=>`${n} for you`, ak_nOnay:n=>`${n} approval`, ak_nSef:(n,a)=>`${n} ${a}`, ak_nTakilan:n=>`${n} stuck`,
  ak_tost_usta:a=>`Queued for ${a}. Processed when you press Apply.`, ak_tost_beklet:()=>'On hold.', ak_tost_devam:()=>'Back in the flow.',
  ak_raporlar:n=>`Routine reports (${n})`, ak_tasi:'Move to project', ak_tasindi:'Moved to its project.',
  b_projeler:'Projects', n_projeler:'<b>Every piece of work as a clear flow:</b> stage → next step → who does it. Gates marked "your approval" wait for you.',
  pj_projeler:'Projects', pj_oneriler:'Work proposals',
  pf_aktif:'Active', pf_sirada:'Queued', pf_sonuc_bekleniyor:'Awaiting result', pf_tuttu:'Worked', pf_tutmadi:'Didn\'t work', pf_durduruldu:'Paused', pf_arsiv:'Archive (closed)', pf_hepsi:'All',
  pd_fikir:'Idea', pd_sirada:'Queued', pd_yapiliyor:'In progress', pd_sonuc_bekleniyor:'Awaiting result', pd_tuttu:'Worked', pd_tutmadi:'Didn\'t work', pd_arsiv:'Archived', pd_durduruldu:'Paused',
  asamalar:['Idea','Research','Decision','Plan','First sample','Production','Review','Sharing','Result','Lesson'], seninOnayin:'your approval',
  kapi_1:'I approve the idea →', kapi_3:'I approve the decision →', kapi_4:'I approve the plan →', kapi_5:'I like the first sample, go on →', kapi_8:'I shared it →',
  yapilacak:'To do', yapilan:'Done', hepsiYapildi:'All done.', yeniAdim:'Add a new step…', ben:'Me', ekle:'Add', tamam:n=>`${n}% done`,
  kunye:'Details', sonOlanlar:'Recently done', pBaslangic:'Started', basarOlcut:'Success criterion', kaynaklar:'Sources used', raporlar:'Reports',
  kz_bas:'What this job saved you', kz_alt:'The work delivered, the time it took, and what having it done outside would roughly cost.', kz_is:'Work', kz_tur:'Outside it is', kz_aralik:'Outside price range', kz_toplam:'Done outside, roughly', kz_sure:'Time it took', kz_fiyatsiz:n=>`${n} job(s) have no guide price yet`, kz_bilinmiyor:'not known', kz_kaynak:(a,t)=>`Source: ${a}, ${t}.`, kz_tl:(a,b)=>`${a} – ${b} ₺`, kz_pazar:{tr:'Turkey',global:'Abroad'}, kz_aylik:'Monthly service', kz_ay:'month', kz_armut:'Armut',
  ad_bas:'How the tools are doing', ad_alt:'Every tool used in this project: how often, how often it worked, what it cost and took on average.', ad_arac:'Tool', ad_kullanim:'Uses', ad_yaradi:'Worked', ad_tl:'Average cost', ad_sure:'Average time', ad_bilinmiyor:'not known', ad_dk:n=>`${n} min`, ad_tlDeger:n=>`${n} ₺`, ad_sn:n=>`${n} s`, ad_nedenler:'Why these tools', projeDosya:'Project file', ajanMasasi:'Agent desk', paylasimKlasor:'📂 Open sharing folder',
  hemenBasla:'▶ Start now', durdur:'⏸ Pause', devam:'▶ Continue', notYaz:'✎ Note (keep going)', oneAl:'▲ Earlier', geriAl:'▼ Later', siradaN:(i,n)=>`Queue ${i}/${n}`,
  durdurNeden:'Why are you pausing? (required, short)', hizliNotPh:'Note to the agent: keep going, but take this into account…', notuKaydet:'Save note',
  durduruldu:'Paused', calismaz:'the agent will not work on this', takili:(s,k)=>`⚠ no movement for ${s} h · ${k}`, notBekliyor:n=>`${n} of your notes await the agent`,
  sonucBek:'Result awaited.', olcut:'Criterion', sonucPh:'What happened? Views, players, comments, your feeling…', tuttu:'Worked', tutmadi:'Didn\'t work', yenidenAc:'Reopen',
  sonlandir:'Close this job', sonlandirAlt:'Nothing is deleted; the project goes to the archive and can be reopened.', nedenSec:'Why? (pick any)',
  sebepler:['Didn\'t work / no interest','No time','Priorities changed','Don\'t want it anymore','There is a better job','Doesn\'t earn','Technically hard'],
  sonNotPh:'Note: what we learned, what we did wrong, when we would come back…', arsiveKaldir:'Move to archive', sonlandirildi:'Closed', arsivde:'In archive: hidden from search, the agent won\'t suggest it.',
  notlar:n=>`Notes (${n})`, notlariKapat:'Close notes', projeNotPh:'Anything about this project: idea, objection, decision. The agent reads and replies.',
  kararPh:'or write your own answer…', pj_cevabin:'Your answer', okudu:'agent read', okuyacak:'agent will read', degistir:'Change', adimNotPh:'Note, problem or idea about this step…',
  skel_what:['Write in one sentence what you want; the plan comes from it.', "Answer the plan's questions.", 'Read the plan; approve it if it fits.', 'The cards are ready: start the first one with your agent.', 'The cards are moving; when it is your turn, it says so here.', 'Open the check card: read the result, then Accept or Fix.', 'Open your file; if you like it, share it.', 'Did it work? Write the result.', 'This job is done.'],
  skel_button:['Open on canvas', 'Open on canvas', 'Open on canvas', 'Open on canvas', 'Open on canvas', 'Open on canvas', 'Open your file', 'Write the result'],
  pj_folderOpen:'Open folder', pj_outsideIncoming:x=>`Files left outside the incoming folder: ${x}`,
  cardYours:'Your turn', cardRunning:a=>`${a} is on it`, cardQueued:a=>`Next (${a}, not started yet)`, cardDone:'Every card is done. Open your file; if you like it, share it.',
  simdiNe:'What should you do now?', nasilKullan:'How to use this page', geri:'← Projects', bosFiltre:'No project in this filter.',
  oneriBas:'From reports to work', oneriAlt:'Jobs that came out of reports and bookmarks, ready to produce. "Approve" opens a project and the agent starts. "Reject" archives it and it won\'t be suggested again.',
  oneriYok:'No proposals waiting.', gecmis:n=>`History (${n})`, nedenSimdi:'Why now', neCikacak:'What comes out', kanit:'Who did it, how (evidence)', icerigeNasil:'How it turns into content', gerekenler:'Needs', riskler:'Risks / weak side', kimActi:'Opened by',
  onayla:'Approve the job', reddet:'Reject', notPh:'Optional note: how it should be, why you rejected…', onaylandiDurum:'Approved → project opened', reddedildiDurum:'Rejected · archived',
  onaylandiTost:'Approved: the project is open. The agent starts when notified.', reddedildiTost:'Rejected and archived.', adimlar:n=>`Steps (${n})`, kaynakK:'Source',
  bitti:'Done', kapiTost:'Gate approved; moved to the next stage.', notKaydedildi:'Note saved.', basladiTost:'Started: marked urgent, the agent is told.', durduTost:'Paused. The agent won\'t work on it until "Continue".', devamTost:'Continues where it left off.'
},
tr:{ tuvaldeAc:'Tuvalde aç', ayrinti:'Ayrıntı', sb_bas:'Şablondan başla', sb_benim:'benim', sb_yap:'Şablon yap', sb_yapildi:'Şablon kaydedildi; “Şablondan başla” altında.', sb_acildi:'Proje şablondan açıldı.', sb_neden:'Neden soruluyor', sb_sonuc:'Cevabınla ne değişir', sb_not:'Bu projedeki son notun', sb_kaynak:'Nereden geldi', sb_k:{onay:'bir onay kartından', oneri:'bir iş önerisinden', sen:'senin eklediğin', plan:'bir plandan'},
  ak_akis:'Akış', pj_akis:'Akış', ak_ne:'<b>Tek liste, yukarıdan aşağı:</b> seni bekleyen, gerçekten sırada olan, takılan. Geri kalan her şey (projeler) en altta tek satır.',
  ak_sende:'Sende', ak_sendeBos:'Seni bekleyen bir şey yok.', ak_yaptim:'✓ Yaptım', ak_beklet:'Beklet', ak_arsivle:'Arşivle', ak_geriAl:'Akışa geri al',
  ak_sefte:x=>`Sırada · ${x}`, ak_sefteAlt:(a,n)=>`Burada yalnız gerçekten sıraya girmiş ya da alınmış işler görünür (senin kararın ya da "${a} yapsın"). “Uygula” ya da “${ek(a,'e')} bildir” düğmesine basınca işlenir.`,
  ak_ustaBos:a=>`Sırada iş yok, şu an çalışan da yok. Kimsenin almadığı adımlar "Bekleyen"de.`, ak_alindi:t=>`ALINDI ${t}`, ak_sirada:t=>`SIRADA ${t}`,
  ak_sonKararlar:n=>`Son kararların ve neyi değiştirdikleri (${n})`, ak_takilan:'Bekleyen (48 saati geçti)',
  ak_takilanAlt:(g,b,a)=>`${g*24} saatten uzun süredir kimsenin almadığı ${a} adımları: sırada duruyor, üzerinde çalışan yok. Her birine tek tıkla karar ver. Dokunmazsan ${b}. günde kendiliğinden "Bekletilen"e iner (silinmez).`,
  ak_takilanBos:'Takılan iş yok.', ak_kimseAlmadi:'kimse almadı', ak_ustaYapsin:a=>`${a} yapsın`, ak_hepsi:n=>`Hepsini göster (${n})`, ak_daha_az:'Daha az göster',
  ak_bekletilen:n=>`Bekletilen (${n})`, ak_duranKapanan:(a,b)=>`Duran / sırada (${a}) · Kapanan (${b})`, ak_bekletmede:'bekletmede', ak_kartaGit:'Karta git',
  ak_nSende:n=>`${n} sende`, ak_nOnay:n=>`${n} onay`, ak_nSef:(n,a)=>`${n} ${a}`, ak_nTakilan:n=>`${n} takılan`,
  ak_tost_usta:a=>`${a} sırasına girdi. Uygula'ya basınca işlenir.`, ak_tost_beklet:()=>'Bekletildi.', ak_tost_devam:()=>'Akışa geri döndü.',
  ak_raporlar:n=>`Rutin raporları (${n})`, ak_tasi:'Projesine taşı', ak_tasindi:'Projesine taşındı.',
  b_projeler:'Projeler', n_projeler:'<b>Her iş net bir akış:</b> aşama → sıradaki adım → kim yapacak. "Senin onayın" yazan kapılarda seni bekler.',
  pj_projeler:'Projeler', pj_oneriler:'İş önerileri',
  pf_aktif:'Aktif', pf_sirada:'Sırada', pf_sonuc_bekleniyor:'Sonuç bekleniyor', pf_tuttu:'Tuttu', pf_tutmadi:'Tutmadı', pf_durduruldu:'Durduruldu', pf_arsiv:'Arşiv (sonlandırılanlar)', pf_hepsi:'Hepsi',
  pd_fikir:'Fikir', pd_sirada:'Sırada', pd_yapiliyor:'Yapılıyor', pd_sonuc_bekleniyor:'Sonuç bekleniyor', pd_tuttu:'Tuttu', pd_tutmadi:'Tutmadı', pd_arsiv:'Arşivde', pd_durduruldu:'Durduruldu',
  asamalar:['Fikir','Araştırma','Karar','Plan','İlk örnek','Üretim','Kontrol','Paylaşım','Sonuç','Ders'], seninOnayin:'senin onayın',
  kapi_1:'Planı onayla', kapi_3:'Kararı onaylıyorum →', kapi_4:'Planı onaylıyorum →', kapi_5:'İlk örneği beğendim, devam →', kapi_8:'Paylaştım →',
  yapilacak:'Yapılacaklar', yapilan:'Yapılanlar', hepsiYapildi:'Hepsi yapıldı.', yeniAdim:'Yeni adım ekle…', ben:'Ben', ekle:'Ekle', tamam:n=>`%${n} tamam`,
  kunye:'Künye', sonOlanlar:'Son yapılanlar', pBaslangic:'Başlangıç', basarOlcut:'Başarı ölçütü', kaynaklar:'Kullanılan kaynaklar', raporlar:'Raporlar',
  kz_bas:'Bu iş sana ne kazandırdı', kz_alt:'Teslim edilen iş, ne kadar sürdüğü ve dışarıda yaptırsan yaklaşık ne tutacağı.', kz_is:'İş', kz_tur:'Dışarıda karşılığı', kz_aralik:'Dışarıda fiyat aralığı', kz_toplam:'Dışarıda yaptırsan yaklaşık', kz_sure:'Ne kadar sürdü', kz_fiyatsiz:n=>`${n} işin henüz rehber fiyatı yok`, kz_bilinmiyor:'bilinmiyor', kz_kaynak:(a,t)=>`Kaynak: ${a}, ${t}.`, kz_tl:(a,b)=>`${a} – ${b} ₺`, kz_pazar:{tr:'Türkiye',global:'Yurt dışı'}, kz_aylik:'Aylık hizmet', kz_ay:'ay', kz_armut:'Armut',
  ad_bas:'Araçlar nasıl gidiyor', ad_alt:'Bu projede kullanılan her araç: kaç kez kullanıldı, kaçında işe yaradı, ortalama ne tuttu ve ne kadar sürdü.', ad_arac:'Araç', ad_kullanim:'Kullanım', ad_yaradi:'İşe yaradı', ad_tl:'Ortalama tutar', ad_sure:'Ortalama süre', ad_bilinmiyor:'bilinmiyor', ad_dk:n=>`${n} dk`, ad_tlDeger:n=>`${n} ₺`, ad_sn:n=>`${n} sn`, ad_nedenler:'Neden bu araçlar', projeDosya:'Proje dosyası', ajanMasasi:'Ajan masası', paylasimKlasor:'📂 Paylaşım klasörünü aç',
  hemenBasla:'▶ Hemen başla', durdur:'⏸ Duraklat', devam:'▶ Devam et', notYaz:'✎ Not ekle', oneAl:'▲ Öne al', geriAl:'▼ Geriye al', siradaN:(i,n)=>`Sırada ${i}/${n}`,
  durdurNeden:'Neden durduruyorsun? (zorunlu, kısa)', hizliNotPh:'Ajana not: iş sürsün, ama bunu dikkate alsın…', notuKaydet:'Notu kaydet',
  durduruldu:'Durduruldu', calismaz:'ajan bu işte çalışmaz', takili:(s,k)=>`⚠ ${s} saattir hareket yok · ${k}`, notBekliyor:n=>`${n} notun ajanı bekliyor`,
  sonucBek:'Sonuç bekleniyor.', olcut:'Ölçüt', sonucPh:'Ne oldu? İzlenme, oyuncu, yorumlar, senin hissin…', tuttu:'Tuttu', tutmadi:'Tutmadı', yenidenAc:'Yeniden aç',
  sonlandir:'İşi sonlandır', sonlandirAlt:'Hiçbir şey silinmez; proje arşive kalkar, istersen sonra yeniden açarsın.', nedenSec:'Neden? (birden çok seçebilirsin)',
  sebepler:['Tutmadı / ilgi gelmedi','Vaktim yok','Öncelik değişti','Artık istemiyorum','Daha iyi bir iş var','Para getirmiyor','Teknik olarak zor'],
  sonNotPh:'Not: ne öğrendik, neyi yanlış yaptık, ileride ne olursa geri döneriz…', arsiveKaldir:'Arşive kaldır', sonlandirildi:'Sonlandırıldı', arsivde:'Arşivde: aramada çıkmaz, ajan önermez.',
  notlar:n=>`Not yaz / notlar (${n})`, notlariKapat:'Notları kapat', projeNotPh:'Bu projeyle ilgili ne istersen yaz: fikir, itiraz, karar. Ajan okuyup cevaplar.',
  kararPh:'ya da kendi cevabını yaz…', pj_cevabin:'Cevabın', okudu:'ajan okudu', okuyacak:'ajan okuyacak', degistir:'Değiştir', adimNotPh:'Bu adımla ilgili not, sorun ya da fikir…',
  simdiNe:'Sıradaki adım', nasilKullan:'Bu sayfa nasıl kullanılır?', geri:'← Projeler', bosFiltre:'Bu süzgeçte proje yok.',
  oneriBas:'Raporlardan işe', oneriAlt:'Raporlardan ve yer imlerinden çıkan, hemen üretilebilecek işler. "İşi onayla" → proje açılır, ajan başlar. "Reddet" → arşive kalkar, bir daha önerilmez.',
  oneriYok:'Bekleyen öneri yok.', gecmis:n=>`Geçmiş (${n})`, nedenSimdi:'Neden şimdi', neCikacak:'Ne çıkacak', kanit:'Kimler nasıl yapmış (kaynaklı)', icerigeNasil:'Nasıl içeriğe dönüşür', gerekenler:'Gerekenler', riskler:'Riskler / zayıf yan', kimActi:'Kim açtı',
  onayla:'İşi onayla', reddet:'Reddet', notPh:'İstersen not: nasıl olsun, neden reddettin…', onaylandiDurum:'Onaylandı → proje açıldı', reddedildiDurum:'Reddedildi · arşivde',
  onaylandiTost:'Onaylandı: proje açıldı. Ajana bildirince başlar.', reddedildiTost:'Reddedildi, arşive kalktı.', adimlar:n=>`Adımlar (${n})`, kaynakK:'Kaynak',
  bitti:'Bitti', kapiTost:'Kapı onaylandı, sonraki aşamaya geçtik.', notKaydedildi:'Not kaydedildi.', basladiTost:'Başladı: acil işaretlendi, ajana haber gitti.', durduTost:'Durduruldu. "Devam et" deyince sürer.', devamTost:'Kaldığı yerden sürüyor.'
}});

(() => {
/* Project work room (owner decision 21 Oct): a project card opens the project on the full-screen canvas.
   The canvas (WS-3) provides window.tuvalAc(id); until it lands, the canvas page opens full screen in this tab. */
const tuvalAc = id => typeof window.tuvalAc === "function" ? window.tuvalAc(id)
  : location.assign("/v2/tuval.html?tema=" + (document.documentElement.dataset.tema === "gunduz" ? "gunduz" : "gece") + "&proje=" + encodeURIComponent(id));
/* 20 Oct: the owner chose Flow -> Flow is the default tab once (then the owner's last choice is remembered) */
if(!yerel.al('pano2-akis-v1')){ yerel.koy('pano2-akis-v1', '1'); if(alt.projeler && alt.projeler!=='akis'){ alt.projeler = 'akis'; yerel.koy('pano2-alt', JSON.stringify(alt)); } }
const SAHIBI_KAPI = new Set([1,3,4,5,8]);
let filtre = yerel.al('pano2-pfiltre') || 'aktif';
const acik = {durdur:new Set(), hnot:new Set(), adimNot:new Set(), karar:new Set(), pnot:new Set(), son:new Set(), gecmis:new Set(), dgecmis:new Set()};
const yeniAdimTaslak = {};
const aktifMi = p => ['fikir','yapiliyor','sonuc_bekleniyor'].includes(p.durum);
const uyar = (p,k) => k==='hepsi' ? p.durum!=='arsiv' : k==='aktif' ? aktifMi(p) : p.durum===k;
const pd = d => T('pd_'+d) !== 'pd_'+d ? T('pd_'+d) : d;
const acikA_ = a => !a.yapildi && !['atlandi','bekletildi','iptal'].includes(a.durum);  // 20 Oct: a skipped/parked step does not count as 'next'
const okunmamisSen = p => (p.notlar||[]).filter(n=>n.yazan==='sen' && !n.okundu).length + (p.adimlar||[]).filter(a=>a.cevap && !a.claude_okudu).length;

function liste(){
  const L = V.projeler||[];
  const l = L.filter(p=>uyar(p,filtre)).sort((a,b)=>((b.oncelik==='acil'&&b.durum==='yapiliyor')?1:0)-((a.oncelik==='acil'&&a.durum==='yapiliyor')?1:0));
  return `${sablonSerit()}<div class="filtre">${['aktif','sirada','sonuc_bekleniyor','tuttu','tutmadi','durduruldu','arsiv','hepsi'].map(k=>`<button class="cip ${filtre===k?'on':''}" data-pfiltre="${k}">${T('pf_'+k)} · ${L.filter(p=>uyar(p,k)).length}</button>`).join('')}</div>
    ${l.length ? `<div class="izgara">${l.map(kart).join('')}</div>` : `<div class="bos">${T('bosFiltre')}</div>`}`;
}
/* Z-16: 5 templates + "make template" in 2 clicks (card › Make template). Data: /api/v2/templates (pano_core/ayarlar.py). */
let SB = null;
async function sbAl(){ try{ const r = await fetch('/api/v2/templates'); SB = r.ok ? await r.json() : null; }catch(_){ SB = null; } }
function sablonSerit(){
  if(!SB) return '';
  const h = (SB.hazir||[]).map(t => [t.id, (t[A.dil]||t.tr||{}).ad]), b = (SB.benim||[]).map(t => [t.id, t.ad + ' · ' + T('sb_benim')]);
  return `<div class="sablon-serit"><span class="etiket">${T('sb_bas')}</span>${[...h, ...b].map(([id, ad]) => `<button class="cip kucuk" data-sbac="${esc(id)}">${esc(ad)}</button>`).join('')}</div>`;
}
function kart(p){
  const ad = p.adimlar||[], oz = p.kart_ozet, bit = oz ? oz.bitti : ad.filter(a=>a.yapildi).length, say = oz ? oz.toplam : ad.length, sir = ad.find(acikA_) || (oz && oz.sira ? {kim: oz.sira.kim, metin: oz.sira.baslik} : null), as = Math.min(7, window.iskelet8(p, oz)) + 1, n = okunmamisSen(p);  // the 8 steps of the strip; a planned job counts its cards
  return `<article class="kart tik" data-tuvalac="${esc(p.id)}" data-tikla="1">
    <div class="ust-sira"><span class="cip kucuk durgun ${p.durum==='durduruldu'?'kir-c':p.durum==='yapiliyor'||oz?'an-c':''}">${esc(pd(oz&&p.durum==='fikir'?'yapiliyor':p.durum))} · ${esc(T('isk_adlar')[as-1]||'')}</span><span class="etiket" data-ilerleme>${bit}/${say}</span></div>
    <div class="asamalar">${Array.from({length:8},(_,i)=>`<i class="${i+1<as?'dolu':i+1===as?'simdi':''}"></i>`).join('')}</div>
    <h3>${esc(kisalt(p.ad,80))}</h3>${p.amac && p.amac !== p.ad ? `<p>${esc(kisalt(p.amac,160))}</p>` : ''}
    ${p.durum==='durduruldu' ? `<div class="sol-cizgi kir-c" style="font-size:var(--t-3)">⏸ ${esc((p.durdurma||{}).neden||'')}</div>` : sir?`<div class="sol-cizgi ${sir.kim==='sen'?'kir-c':''}"><div class="etiket">${kimEt(sir.kim==='sen'?'sen':'ajan')}</div><div style="font-size:var(--t-4);margin-top:4px">${esc(kisalt(soruMetni(sir.metin),130))}</div></div>`:''}
    <div class="alt-sira">${p.oncelik==='acil'&&p.durum==='yapiliyor'?`<span class="cip kucuk durgun kir-c">${T('acilEt')}</span>`:''}${p.paket?'<span class="cip kucuk durgun an-c">📂</span>':''}${n?`<span class="etiket kir">${T('notBekliyor', n)}</span>`:''}${window.gecmis&&gecmis.yeniSay(p.id)?`<button class="cip kucuk durgun sari-c" data-pac="${esc(p.id)}" data-gecmisgit="1" title="${esc(T('gc_onemliA'))}">● ${T('gc_onemli', gecmis.yeniSay(p.id))}</button>`:''}${window.pj2&&pj2.rozet(p.id)?`<span class="cip kucuk durgun kir-c">⧗ ${T('p2_onayRozet', pj2.rozet(p.id))}</span>`:''}</div>
    <div class="kart-dug"><button class="dug ikinci kucuk" data-tuvalac="${esc(p.id)}">${T('tuvaldeAc')}</button><button class="dug ikinci kucuk" data-pac="${esc(p.id)}">${T('ayrinti')}</button><button class="cip kucuk" data-sbyap="${esc(p.id)}">${T('sb_yap')}</button></div>
  </article>`;
}
function kontrol(p){
  const d = p.durum; if(['arsiv','tuttu','tutmadi'].includes(d)) return '';
  const b = [];
  if(['fikir','sirada'].includes(d)) b.push(`<button class="dug yesil kucuk" data-pislem="basla" data-id="${esc(p.id)}">${T('hemenBasla')}</button>`);
  if(d==='sirada'){
    const S = (V.projeler||[]).filter(x=>x.durum==='sirada').sort((a,b)=>((a.sira??999)-(b.sira??999))||String(a.baslangic||'').localeCompare(String(b.baslangic||'')));
    const i = S.findIndex(x=>x.id===p.id);
    b.push(`<span class="cip kucuk durgun">${T('siradaN', i+1, S.length)}</span>`);
    if(i>0) b.push(`<button class="cip kucuk" data-pislem="yukari" data-id="${esc(p.id)}">${T('oneAl')}</button>`);
    if(i<S.length-1) b.push(`<button class="cip kucuk" data-pislem="asagi" data-id="${esc(p.id)}">${T('geriAl')}</button>`);
  }
  if(d==='durduruldu') b.push(`<button class="dug yesil kucuk" data-pislem="devam" data-id="${esc(p.id)}">${T('devam')}</button>`);
  else b.push(`<button class="dug ikinci kucuk" data-pac2="durdur" data-id="${esc(p.id)}">${T('durdur')}</button>`);
  b.push(`<button class="dug ikinci kucuk" data-pac2="hnot" data-id="${esc(p.id)}">${T('notYaz')}</button>`);
  const tk = (V.takili||[]).find(x=>x.id===p.id); if(tk) b.push(`<span class="cip kucuk durgun kir-c">${T('takili', tk.saat, tk.kim==='sen'?benAd():AD())}</span>`);
  const n = okunmamisSen(p); if(n) b.push(`<span class="cip kucuk durgun sari-c">${T('notBekliyor', n)}</span>`);
  let f = '';
  if(acik.durdur.has(p.id)) f += `<div class="mini-form"><input id="pd-${esc(p.id)}" maxlength="300" placeholder="${esc(T('durdurNeden'))}"><button class="dug kucuk" data-pislem="durdur" data-id="${esc(p.id)}">${T('durdur')}</button></div>`;
  if(acik.hnot.has(p.id)) f += `<div class="mini-form"><input id="ph-${esc(p.id)}" maxlength="2000" placeholder="${esc(T('hizliNotPh'))}"><button class="dug kucuk" data-pislem="not" data-id="${esc(p.id)}">${T('notuKaydet')}</button></div>`;
  return `<div class="dugmeler">${b.join('')}</div>${f}`;
}
function rehber(p, as){
  const ilk = (p.adimlar||[]).find(acikA_), tr = A.dil==='tr', K = window.pj2 ? pj2.kartlar() : [];
  let s;
  if(['tuttu','tutmadi','arsiv'].includes(p.durum)) s = tr?'Bu iş kapandı. İstersen "Yeniden aç".':'This job is closed. "Reopen" if you want.';
  else if(p.durum==='durduruldu') s = tr?`<b>Durduruldu.</b> ${esc(AD())} bu işte çalışmıyor. Sürmesini istersen "▶ Devam et".`:`<b>Paused.</b> ${esc(AD())} is not working on it. "▶ Continue" to resume.`;
  else if(p.durum==='sonuc_bekleniyor') s = tr?'Sonucu gir: aşağıda "Tuttu" ya da "Tutmadı" de.':'Enter the result below: "Worked" or "Didn\'t work".';
  else if(K.length){  // a plan's work is in its cards, not in the old step list (owner 28 Oct: "all steps done" at step 1-2)
    const sira = K.filter(k=>!k.olcum && k.durum!=='bitti').sort((a,b)=>(a.sutun??3)-(b.sutun??3))[0];
    s = !sira ? esc(T('cardDone')) : `<b>${esc(sira.kim==='sahip' || ['kabul_bekliyor','review_pending'].includes(sira.durum) ? T('cardYours') : sira.durum==='calisiyor' ? T('cardRunning', AD()) : T('cardQueued', AD()))}:</b> ${esc(kisalt(soruMetni(sira.baslik),160))}`;
  }
  else if(ilk && ilk.kim==='sen') s = `<b>${tr?'Sıra sende':'Your turn'}:</b> ${esc(soruMetni(ilk.metin))}`;
  else if(ilk && (ilk.usta||{}).durum==='alindi') s = `<b>${esc(AD())} ${tr?'çalışıyor':'is on it'}:</b> ${esc(soruMetni(ilk.metin))}`;
  else if(ilk) s = `<b>${tr?'Sıradaki':'Next'} (${esc(AD())}, ${tr?'henüz alınmadı':'not picked up yet'}):</b> ${esc(soruMetni(ilk.metin))}`;  // 20 Oct: "the assistant is working" only when it really took it
  else s = tr?'Bütün adımlar bitti. Sonuç kısmına geç.':'All steps done. Go to the result.';
  return `<div class="b-kucuk">${T('simdiNe')}</div><div style="font-size:var(--t-4);margin-top:6px">${s}</div>
    ${SAHIBI_KAPI.has(as)?`<div class="soluk" style="font-size:var(--t-3);margin-top:8px"><b>${esc(T('asamalar')[as-1])}</b> · ${T('seninOnayin')}</div>`:''}`;  // Tur 3: a card in the right panel
}
/* 20 Oct (owner): the help box of every step that asks something of you: where/how, what comes out, file place, likely difficulty, time */
function rehberKutu(r, acik){
  if(!r || !(r.nasil||[]).length) return '';
  const tr = A.dil==='tr';
  return `<details class="rehber" ${acik?'open':''} style="margin-top:8px;border:1px solid var(--cizgi);border-radius:6px;padding:6px 10px;background:var(--yuzey,transparent)">
    <summary style="cursor:pointer;font-weight:600">${tr?'Nasıl yaparım?':'How do I do this?'}</summary>
    <ol style="margin:6px 0 6px 18px;padding:0">${r.nasil.map(x=>`<li style="margin:2px 0">${esc(x)}</li>`).join('')}</ol>
    <div style="font-size:var(--t-3)"><b>${tr?'Ne çıkacak':'Result'}:</b> ${esc(r.cikti||'')}</div>
    ${r.yer && r.yer!=='-' ? `<div style="font-size:var(--t-3)"><b>${tr?'Dosya / yer':'File / place'}:</b> <code>${esc(r.yer)}</code></div>` : ''}
    <div style="font-size:var(--t-3)"><b>${tr?'Takılırsan':'If stuck'}:</b> ${esc(r.zorluk||'')}</div></details>`;
}
const adimDuz = new Set();  // 20 Oct: edit step (text, who, order, archive) · POST /api/v2/layout/step
function adimSatir(p, a){
  const kararMi = (a.secenekler&&a.secenekler.length) || /^KARAR/i.test(a.metin), pid = esc(p.id), aid = esc(a.id);
  const kararKutu = `<div style="margin-top:8px">${(a.secenekler||[]).map(o=>`<button class="cip" style="margin:0 6px 6px 0" data-kararsec="${pid}|${aid}" data-deger="${esc(o)}">${esc(o)}</button>`).join('')}
    <div class="mini-form"><input id="kc-${aid}" placeholder="${esc((a.secenekler||[]).length?T('kararPh'):T('pj_cevabin')+'…')}"><button class="dug kucuk" data-kararyaz="${pid}|${aid}">${T('kaydet')}</button></div></div>`;
  return `<div class="satir" style="padding:12px 0;border-bottom:1px solid var(--cizgi)">
    ${kararMi && !a.yapildi && a.kim==='sen' ? '<span class="cip kucuk durgun kir-c">?</span>' : `<button class="tik-yuvarlak ${a.yapildi?'on':''}" data-adim="${aid}" data-proje="${pid}" data-yap="${a.yapildi?0:1}" aria-label="done"><svg viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg></button>`}
    <div><div class="baslik" style="font-weight:500;${a.yapildi?'color:var(--gri2)':''}">${esc(soruMetni(a.metin))} ${kimEt(a.kim==='sen'?'sen':'ajan')}${a.yapildi&&a.tarih?` <span class="etiket">· ${guzelTarih(a.tarih)}</span>`:''}${kanitMuhru(a)}</div>
      ${a.cevap?`<div class="not-kutu" style="margin-top:6px"><b>${T('pj_cevabin')}:</b> ${esc(a.cevap)} <span class="etiket">${a.claude_okudu?T('okudu'):T('okuyacak')}</span> <button class="cip kucuk" data-kararac="${aid}">${T('degistir')}</button></div>`:''}
      ${a.kim==='sen' && !a.yapildi ? rehberKutu(a.rehber) : ''}
      ${kararMi && a.kim==='sen' && (!a.yapildi || acik.karar.has(a.id)) ? kararKutu : ''}
      ${(a.notlar||[]).length?balonlar(a.notlar):''}
      ${acik.adimNot.has(a.id)?`<div class="mini-form"><input id="an-${aid}" placeholder="${esc(T('adimNotPh'))}"><button class="dug kucuk" data-adimnotyaz="${pid}|${aid}">${T('kaydet')}</button></div>`:''}</div>
    <span style="display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end"><button class="cip kucuk" data-adimnotac="${aid}" aria-label="note">✎${(a.notlar||[]).length?' '+a.notlar.length:''}</button><button class="cip kucuk" data-adimduzac="${aid}" aria-label="edit">⋯</button></span></div>
    ${adimDuz.has(a.id)?`<form data-adimform="${pid}|${aid}" class="mini-form" style="margin:6px 0 10px 36px;flex-wrap:wrap"><input name="metin" value="${esc(soruMetni(a.metin))}" style="flex:1 1 260px" aria-label="metin">
      <select name="kim" aria-label="kim"><option value="claude" ${a.kim!=='sen'?'selected':''}>${esc(AD())}</option><option value="sen" ${a.kim==='sen'?'selected':''}>${esc(benAd())}</option></select>
      <button class="dug kucuk">${T('kaydet')}</button><button type="button" class="cip kucuk" data-adimis="${pid}|${aid}" data-deger="yukari">↑</button><button type="button" class="cip kucuk" data-adimis="${pid}|${aid}" data-deger="asagi">↓</button><button type="button" class="cip kucuk" data-adimis="${pid}|${aid}" data-deger="arsiv">${A.dil==='tr'?'Arşive kaldır':'Archive'}</button></form>`:''}`;
}
function sayfa(p){
  const ad = p.adimlar||[], acikA = ad.filter(a=>!a.yapildi), bitA = ad.filter(a=>a.yapildi), oran = ad.length ? Math.round(bitA.length/ad.length*100) : 0, as = +p.asama||1, pid = esc(p.id);
  const kapi = SAHIBI_KAPI.has(as) && !['tuttu','tutmadi','sonuc_bekleniyor','arsiv'].includes(p.durum) ? `<button class="dug" data-kapi="${pid}" data-asama="${Math.min(10,as+1)}">${T('kapi_'+as)}</button>` : '';
  const sonuc = p.durum==='sonuc_bekleniyor' ? `<div class="panel"><div class="b-kucuk">${T('sonucBek')}</div><div class="soluk" style="font-size:var(--t-3)">${T('olcut')}: ${esc(p.olcut||'—')}</div>
      <textarea id="sn-${pid}" rows="3" placeholder="${esc(T('sonucPh'))}" style="margin-top:10px"></textarea>
      <div class="dugmeler"><button class="dug yesil kucuk" data-sonuc="${pid}" data-deger="tuttu">${T('tuttu')}</button><button class="dug ikinci kucuk" data-sonuc="${pid}" data-deger="tutmadi">${T('tutmadi')}</button></div></div>`
    : ['tuttu','tutmadi'].includes(p.durum) ? `<div class="panel"><div class="b-kucuk ${p.durum==='tuttu'?'an':'kir'}">${T(p.durum)}</div><span class="etiket">${guzelTarih(p.sonuc_tarih)}</span><div style="margin-top:6px">${esc(p.sonuc_notu||'')}</div><div class="dugmeler"><button class="cip kucuk" data-pdurum="${pid}" data-deger="yapiliyor">${T('yenidenAc')}</button></div></div>` : '';
  const son = p.durum==='arsiv' ? `<div class="panel"><div class="b-kucuk">${T('sonlandirildi')} <span class="etiket">${guzelTarih((p.sonlandirma||{}).tarih||p.sonuc_tarih||'')}</span></div>${((p.sonlandirma||{}).sebepler||[]).map(x=>`<span class="cip kucuk durgun" style="margin:6px 6px 0 0">${esc(x)}</span>`).join('')}${(p.sonlandirma||{}).not?`<div style="margin-top:6px">${esc(p.sonlandirma.not)}</div>`:''}<div class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('arsivde')}</div><div class="dugmeler"><button class="cip kucuk" data-pdurum="${pid}" data-deger="yapiliyor">${T('yenidenAc')}</button></div></div>`
    : acik.son.has(p.id) ? `<div class="panel"><div class="b-kucuk">${T('sonlandir')}</div><div class="soluk" style="font-size:var(--t-3)">${T('sonlandirAlt')}</div><div class="etiket" style="margin-top:10px">${T('nedenSec')}</div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px">${T('sebepler').map(x=>`<label class="cip kucuk" style="cursor:pointer"><input type="checkbox" class="ss-${pid}" value="${esc(x)}" style="margin-right:5px;accent-color:var(--kir)">${esc(x)}</label>`).join('')}</div>
        <textarea id="sn-not-${pid}" rows="3" placeholder="${esc(T('sonNotPh'))}" style="margin-top:10px"></textarea>
        <div class="dugmeler"><button class="dug kucuk" data-sonlandir="${pid}">${T('arsiveKaldir')}</button><button class="cip kucuk" data-son-ac="${pid}">${T('vazgec')}</button></div></div>` : '';
  return `<div class="bolum-bas sayfa-bas" style="padding-top:0"><div>
      <div class="dugmeler" style="margin:0 0 10px"><span class="cip kucuk durgun ${p.durum==='yapiliyor'?'an-c':p.durum==='durduruldu'?'kir-c':''}">${esc(pd(p.durum))}</span>${p.oncelik==='acil'&&p.durum==='yapiliyor'?`<span class="cip kucuk durgun kir-c">${T('acilEt')}</span>`:''}${p.his?`<span class="cip kucuk durgun">♥ ${esc(p.his)}</span>`:''}${p.baslangic?`<span class="etiket">${guzelTarih(p.baslangic)}</span>`:''}</div>
      <h1 class="b-sayfa">${esc(p.ad)}</h1><p class="neden">${esc(p.amac||'')}</p>${window.icKaynakSatir ? window.icKaynakSatir(p) : ''}
      ${p.durum==='durduruldu'?`<div class="uyari-kutu" style="margin-top:10px">⏸ <b>${T('durduruldu')}:</b> ${esc((p.durdurma||{}).neden||'')} <span class="etiket">· ${saatTarih((p.durdurma||{}).tarih)} · ${T('calismaz')}</span></div>`:''}
      ${kontrol(p)}</div>
    <div class="bolum-sag" style="display:flex;flex-direction:column;gap:8px;align-items:flex-end">${kapi}${p.paket?`<button class="dug yesil kucuk" data-klasorac="${pid}">${T('paylasimKlasor')}</button>`:''}${window.pj2 ? pj2.klasor() : ''}<button class="cip kucuk" data-projemd="${pid}">${T('projeDosya')}</button><button class="cip kucuk" data-git="baglantilar" data-altgit="masa" data-masaproje="${pid}">${T('ajanMasasi')}</button></div></div>` + sayfaGovde(`
  <div class="asama-kap">${window.iskeletSerit(p, summaryOf())}</div>${skelWhat(p)}
  ${window.pj2 ? pj2.ust() : ''}
  ${window.planRaporu ? planRaporu(p.id, p) : ''}
  <div class="iki" style="align-items:start">
    <div class="panel"><div class="b-kucuk">${T('yapilacak')} <span class="kir">${acikA.length}</span></div>${acikA.map(a=>adimSatir(p,a)).join('')||`<div class="soluk" style="margin-top:8px">${T('hepsiYapildi')}</div>`}
      <div class="mini-form"><input id="ya-${pid}" placeholder="${esc(T('yeniAdim'))}" value="${esc(yeniAdimTaslak[p.id]||'')}"><select id="yk-${pid}"><option value="claude">${esc(AD())}</option><option value="sen">${T('ben')}</option></select><button class="dug kucuk" data-adimekle="${pid}">${T('ekle')}</button></div></div>
    <div class="panel"><div class="b-kucuk">${T('yapilan')} <span class="an">${bitA.length}</span></div><div class="cubuk" style="margin:10px 0 4px"><i style="width:${oran}%"></i></div><div class="etiket">${T('tamam', oran)}</div>
      <details ${bitA.length<=6?'open':''} style="margin-top:8px"><summary class="etiket">${bitA.length}</summary>${bitA.map(a=>adimSatir(p,a)).join('')}</details></div>
  </div>
  ${window.pj2 ? pj2.alt() : ''}
  ${(p.depo||[]).length?`<div class="panel" style="margin-top:16px"><div class="b-kucuk">${T('kaynaklar')}</div><div class="dugmeler">${p.depo.map(n=>`<button class="cip kucuk" data-git="bilgi" data-altgit="kaynaklar" data-depoara="${esc(n)}">${esc(n)}</button>`).join('')}</div></div>`:''}
  ${(p.raporlar||[]).length?`<div class="panel" style="margin-top:16px"><div class="b-kucuk">${T('raporlar')}</div><div class="dugmeler">${p.raporlar.map(r=>`<button class="cip kucuk" data-git="bilgi" data-altgit="raporlar" data-rapor="${esc(r)}">${esc(String(r).replace(/\.md$/,''))}</button>`).join('')}</div></div>`:''}
  <div style="margin-top:16px;display:flex;flex-direction:column;gap:16px">${sonuc}${son}</div>
  <div class="dugmeler" style="margin-top:16px">${p.durum!=='arsiv'&&!acik.son.has(p.id)?`<button class="cip" data-son-ac="${pid}">${T('sonlandir')}</button>`:''}<button class="cip" data-pnot-ac="${pid}">${acik.pnot.has(p.id)?T('notlariKapat'):T('notlar', (p.notlar||[]).length)}</button><button class="cip" data-gecmis-ac="${pid}" aria-expanded="${acik.gecmis.has(p.id)}" aria-controls="gc-${pid}">${T('gc_bas')}${window.gecmis&&gecmis.yeniSay(p.id)?` · <b class="gc-yeni">${T('gc_onemli', gecmis.yeniSay(p.id))}</b>`:''}</button>${window.dosyaGecmisi?`<button class="cip" data-dgecmis-ac="${pid}" aria-expanded="${acik.dgecmis.has(p.id)}" aria-controls="dg-${pid}">${T('dg_ac')}</button>`:''}</div>
  <section class="panel gc-kutu" id="gc-${pid}" ${acik.gecmis.has(p.id)?'':'hidden'} style="margin-top:12px"></section>
  <section class="panel gc-kutu" id="dg-${pid}" ${acik.dgecmis.has(p.id)?'':'hidden'} style="margin-top:12px" data-test="dosya-gecmisi"></section>
  <section class="panel ders-devri" id="dd-${pid}" hidden style="margin-top:12px"></section>
  <section class="panel kazanc" id="kz-${pid}" hidden style="margin-top:12px" data-test="kazanc"></section>
  <section class="panel arac-durum" id="ad-${pid}" hidden style="margin-top:12px" data-test="arac-durum"></section>
  <section class="panel teslim-kutu" id="ts-${pid}" hidden style="margin-top:12px"></section>
  ${acik.pnot.has(p.id)?`<div class="panel" style="margin-top:12px">${balonlar((p.notlar||[]).filter(n=>n.tur!=='rapor'))}${(p.notlar||[]).some(n=>n.tur==='rapor')?`<details style="margin-top:10px"><summary class="etiket">${T('ak_raporlar', p.notlar.filter(n=>n.tur==='rapor').length)}</summary>${balonlar(p.notlar.filter(n=>n.tur==='rapor'))}</details>`:''}<textarea id="pn-${pid}" rows="3" placeholder="${esc(T('projeNotPh'))}" style="margin-top:12px"></textarea><div class="dugmeler"><button class="dug kucuk" data-pnot="${pid}">${T('notuKaydet')}</button></div></div>`:''}
  <article class="md panel gizli" id="proje-md" style="margin-top:16px"></article>`, [rehber(p, as), kunye(p, as), sonYapilan(bitA)]);
}
/* Tur 3 right panel (B) on a project: its details and the last three steps done */
/* the 8-step strip on this page: where the plan's cards stand, one sentence of what to do now and one button (owner 28 Oct) */
const summaryOf = () => { const K = window.pj2 ? pj2.kartlar() : []; return K.length ? {kartlar: K} : undefined; };
function skelWhat(p){
  const n = window.iskelet8(p, summaryOf()), dug = T('skel_button')[n], pid = esc(p.id);
  const at = n === 6 && window.pj2 && pj2.kartlar().length ? 'data-klasor2=""' : n === 7 ? `data-odak="sn-${pid}"` : `data-tuvalac="${pid}"`;
  return `<div class="isk-ne" data-iskne="${n}" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 0"><span>${esc(T('skel_what')[n])}</span>${dug ? `<button class="dug kucuk" ${at}>${esc(dug)}</button>` : ''}</div>`;
}
function kunye(p, as){
  const n8 = Math.min(7, window.iskelet8(p, summaryOf()));  // the same 8 steps the strip shows (owner 28 Oct: "1/10" next to 8 steps)
  return `<div class="b-kucuk">${T('kunye')}</div><dl class="kunye">${p.olcut ? `<dt>${T('basarOlcut')}</dt><dd>${esc(p.olcut)}</dd>` : ''}<dt>${T('p2_asama')}</dt><dd>${n8 + 1}/8 · ${esc((T('isk_adlar')||[])[n8] || '')}</dd>${p.baslangic ? `<dt>${T('pBaslangic')}</dt><dd>${guzelTarih(p.baslangic)}</dd>` : ''}</dl>`
    // T17 care: this project's own level, or the account's ('' = follow it)
    + `<label class="oz-satir"><b>${T('oz_proje')}</b><select data-ozenproje="${esc(p.id)}"><option value="">${T('oz_hesabaUy')}</option>${['hizli','dengeli','en_iyisi'].map(s => `<option value="${s}"${p.ozen === s ? ' selected' : ''}>${T('oz_' + s)}</option>`).join('')}</select></label>`
    + `<label class="hassas-anahtar" style="display:flex;gap:8px;align-items:flex-start;margin-top:10px;font-size:var(--t-4)"><input type="checkbox" data-hassas="${esc(p.id)}" ${p.hassas?'checked':''} style="margin-top:3px"><span><b>${T('hp_bas')}</b><br><span class="soluk">${T('hp_alt')}</span></span></label>`
    + (window.esitlemeSaglayici && !p.uzak ? `<label class="hassas-anahtar" style="display:flex;gap:8px;align-items:flex-start;margin-top:10px;font-size:var(--t-4)"><input type="checkbox" data-yalniz="${esc(p.id)}" ${p.yalniz_burada?'checked':''} style="margin-top:3px"><span><b>${T('yb_bas')}</b><br><span class="soluk">${esc(T('yb_alt', window.esitlemeAd(window.esitlemeSaglayici)))}</span>${p.yalniz_burada ? `<br><span class="soluk" data-yb-eski="1">${esc(T('yb_eski', window.esitlemeAd(window.esitlemeSaglayici)))}</span>` : ''}${p.tasima ? `<br><span class="soluk" role="status" data-yb-tasima="1">${esc(T('yb_tasiniyor', p.tasima.acik))}</span>` : ''}</span></label>` : '');
}
function sonYapilan(bitA){
  const L = [...bitA].sort((a, b) => String(b.yapildi_tarih || b.tarih || '').localeCompare(String(a.yapildi_tarih || a.tarih || ''))).slice(0, 3); if(!L.length) return '';
  return `<div class="b-kucuk">${T('sonOlanlar')}</div><ul class="yan-liste">${L.map(a => `<li>${esc(kisalt(a.metin, 70))}</li>`).join('')}</ul>`;
}
/* WORK PROPOSALS */
function oneriKart(o){
  const bek = o.durum==='bekliyor', oid = esc(o.id);
  return `<div class="panel">
    <div class="dugmeler" style="margin:0 0 8px">${o.tur?`<span class="cip kucuk durgun">${esc(o.tur)}</span>`:''}${o.maliyet?`<span class="cip kucuk durgun">${esc(o.maliyet)}</span>`:''}${!bek?`<span class="cip kucuk durgun ${o.durum==='onaylandi'?'an-c':''}">${o.durum==='onaylandi'?T('onaylandiDurum'):T('reddedildiDurum')}</span>`:''}</div>
    <h3 class="b-orta" style="font-size:var(--t-7)">${esc(o.baslik)}</h3>
    <div style="max-width:860px;margin-top:8px">${esc(o.ne_yapacagiz||'')}</div>
    ${o.neden?`<div class="soluk" style="font-size:var(--t-4);margin-top:8px"><b>${T('nedenSimdi')}:</b> ${esc(o.neden)}</div>`:''}
    ${o.cikti?`<div class="soluk" style="font-size:var(--t-4);margin-top:4px"><b>${T('neCikacak')}:</b> ${esc(o.cikti)}</div>`:''}
    ${(o.ornekler||[]).length?`<div style="margin-top:10px"><div class="etiket">${T('kanit')}</div>${o.ornekler.map(x=>`<div class="sol-cizgi" style="font-size:var(--t-4)">${esc(x.ne)}${x.sayi?` <span class="cip kucuk durgun">${esc(x.sayi)}</span>`:''}${x.link?` <a href="${esc(x.link)}" target="_blank" rel="noopener">↗</a>`:''}</div>`).join('')}</div>`:''}
    ${o.nasil_icerik?`<div style="font-size:var(--t-4);margin-top:8px"><b>${T('icerigeNasil')}:</b> ${esc(o.nasil_icerik)}</div>`:''}
    ${(o.gerekenler||[]).length?`<div style="font-size:var(--t-4);margin-top:6px"><b>${T('gerekenler')}:</b> ${o.gerekenler.map(esc).join(' · ')}</div>`:''}
    ${o.riskler?`<div class="soluk" style="font-size:var(--t-4);margin-top:6px"><b>${T('riskler')}:</b> ${esc(o.riskler)}</div>`:''}
    <div class="etiket" style="margin-top:8px">${T('kimActi')}: ${o.acan?`${esc(o.acan.kim)} · ${saatTarih(o.acan.zaman)}`:saatTarih(o.tarih)}</div>
    ${(o.adimlar||[]).length?`<details style="margin-top:8px"><summary class="etiket">${T('adimlar', o.adimlar.length)}</summary>${o.adimlar.map(a=>`<div class="sol-cizgi" style="font-size:var(--t-3)">${esc(soruMetni(a.metin))} ${kimEt(a.kim==='sen'?'sen':'ajan')}</div>`).join('')}</details>`:''}
    ${(o.kaynaklar||[]).length?`<div class="dugmeler"><span class="etiket">${T('kaynakK')}:</span>${o.kaynaklar.map(k=>/^https?:/.test(k)?`<a class="cip kucuk" href="${esc(k)}" target="_blank" rel="noopener">${esc(kisalt(k.replace(/^https?:\/\/(www\.)?/,''),40))} ↗</a>`:`<button class="cip kucuk" data-git="bilgi" data-altgit="raporlar" data-rapor="${esc(k)}">${esc(String(k).replace(/\.md$/,''))}</button>`).join('')}</div>`:''}
    ${bek?`<div class="mini-form" style="margin-top:14px"><input id="on-${oid}" placeholder="${esc(T('notPh'))}"><button class="dug yesil kucuk" data-oneri="${oid}" data-karar="onayla">${T('onayla')}</button><button class="dug ikinci kucuk" data-oneri="${oid}" data-karar="reddet">${T('reddet')}</button></div>`
      : o.karar_notu?`<div class="soluk" style="font-size:var(--t-3);margin-top:8px">${esc(o.karar_notu)}</div>`:''}
  </div>`;
}
function oneriler(){
  const L = V.oneriler||[], bek = L.filter(o=>o.durum==='bekliyor'), eski = L.filter(o=>o.durum!=='bekliyor').reverse();
  return `<div class="not-kutu" style="margin-bottom:20px"><b>${T('oneriBas')}.</b> ${T('oneriAlt')}</div>
    <div style="display:flex;flex-direction:column;gap:16px">${bek.map(oneriKart).join('') || `<div class="bos">${T('oneriYok')}</div>`}</div>
    ${eski.length?`<details style="margin-top:20px"><summary class="b-kucuk">${T('gecmis', eski.length)}</summary><div style="display:flex;flex-direction:column;gap:12px;margin-top:12px">${eski.map(oneriKart).join('')}</div></details>`:''}`;
}

/* ===================== PROJECTS · FLOW (20 Oct 2026, the owner chose: A "One flow") =====================
   Owner: "in projects much work lands in the wrong place; the assistant writes but nothing gets done; decisions do not take effect at once; I cannot focus".
   One list, top to bottom: 1 Yours (decision + work + approval card) · 2 The assistant's (only work really queued/taken) · 3 Stuck (nobody took it for 2+ days;
   one click: let the assistant do it / Park / Archive; on day 7 it moves to Parked by itself) · Your latest decisions (their effect written at once) · 4 Projects on one line.
   Data: GET /api/v2/flow (STUDYO/araclar/akis.py). Writes: /api/adim (answer, tick), /api/v2/layout/step (usta|beklet|devam|tasi|arsiv). The old tabs stay as they were.
   Opus · Claude · wonra */
let AK = null;
const akAcik = new Set();
const yasEt = y => y==null ? (A.dil==='tr'?'tarihsiz':'no date') : y < 1 ? (A.dil==='tr'?'bugün':'today') : Math.floor(y) + (A.dil==='tr'?' gün':' d');
function akSende(r){
  const id = esc(r.p)+'|'+esc(r.id), sec = (r.secenekler||[]);
  const karar = r.karar ? `<div style="margin-top:8px">${sec.map(o=>`<button class="cip" style="margin:0 6px 6px 0" data-akkarar="${id}" data-deger="${esc(o)}">${esc(o)}</button>`).join('')}
      <div class="mini-form"><input id="akc-${esc(r.id)}" placeholder="${esc(sec.length?T('kararPh'):T('pj_cevabin')+'…')}"><button class="dug kucuk" data-akkarar="${id}">${T('kaydet')}</button></div></div>`
    : `<div class="dugmeler" style="margin-top:8px"><button class="dug yesil kucuk" data-akyap="${id}">${T('ak_yaptim')}</button><button class="cip kucuk" data-akis="${id}" data-deger="beklet">${T('ak_beklet')}</button></div>`;
  return `<div class="sol-cizgi kir-c" style="padding:10px 0 10px 14px">${akTasi(r)}<div style="display:flex;gap:10px;flex-wrap:wrap;align-items:baseline"><b style="font-weight:600">${esc(r.karar?insanDili(r.metin):r.metin)}</b></div>
    <div class="etiket" style="margin-top:4px"><button class="cip kucuk" data-pac="${esc(r.p)}">${esc(kisalt(r.pad,46))} →</button> · ${yasEt(r.yas)}</div>${r.karar?soruBaglam(r):''}${rehberKutu(r.rehber)}${karar}</div>`;
}
/* Owner's complaint (S-H1, 21 Oct): questions arrived without context ("According to the owner's note..."). Every question card now says,
   in plain words: which project (link above), why it is asked, what the answer changes, the person's last note, where it came from. */
const insanDili = m => A.dil!=='tr' ? soruMetni(m) : soruMetni(m)
  .replace(/Sahibinin/g,'Senin').replace(/sahibinin/g,'senin').replace(/sahibine/g,'sana').replace(/sahibi(?=\s)/gi,'sen');
function soruBaglam(r){
  const p = (V.projeler||[]).find(x=>x.id===r.p) || {}, a = (p.adimlar||[]).find(x=>x.id===r.id) || {}, rh = r.rehber || a.rehber || {};
  const notlar = (p.notlar||[]).filter(n=>n.yazan==='sen').slice(-1);
  const kay = String(a.kaynak||r.kaynak||'').split(':')[0], kk = (T('sb_k')||{})[kay];
  const sat = (k, v) => v ? `<div><b>${T(k)}:</b> ${v}</div>` : '';
  const ic = sat('sb_neden', esc(a.neden||'')) + sat('sb_sonuc', esc(rh.cikti||'')) + sat('sb_not', notlar[0] ? `“${esc(kisalt(notlar[0].metin,160))}” <span class="soluk">· ${saatTarih(notlar[0].tarih)}</span>` : '') + sat('sb_kaynak', kk ? esc(kk) : '');
  return ic ? `<div class="soru-baglam">${ic}</div>` : '';
}
/* work in the Inbox: move it to the right project in one click (POST /api/v2/layout/step islem:tasi; logged, never deleted) */
function akTasi(r){
  if(r.p!=='p-gelen' || !AK) return '';
  const L = (AK.projeler||[]).filter(x=>!x.gelen && !['arsiv','tuttu','tutmadi'].includes(x.durum));
  return `<div class="mini-form" style="margin:0 0 6px"><select id="akt-${esc(r.id)}" aria-label="${esc(T('ak_tasi'))}">${L.map(x=>`<option value="${esc(x.id)}">${esc(kisalt(x.ad,48))}</option>`).join('')}</select><button class="cip kucuk" data-aktasi="${esc(r.p)}|${esc(r.id)}">${T('ak_tasi')} →</button></div>`;
}
function akUsta(r){
  const al = (r.usta||{}).durum==='alindi';
  return `<div class="sol-cizgi an-c" style="padding:8px 0 8px 14px"><span class="cip kucuk durgun ${al?'an-c':'sari-c'}">${al?T('ak_alindi', saatTarih(r.usta.alindi)):T('ak_sirada', saatTarih(r.usta.tarih))}</span>
    <div style="margin-top:6px">${esc(soruMetni(r.metin))}${r.cevap?` <span class="soluk">· ${T('pj_cevabin')}: ${esc(kisalt(r.cevap,80))}</span>`:''}</div>
    <div class="etiket" style="margin-top:4px"><button class="cip kucuk" data-pac="${esc(r.p)}">${esc(kisalt(r.pad,46))} →</button></div></div>`;
}
function akTakilan(r){
  const id = esc(r.p)+'|'+esc(r.id);
  return `<div class="satir" style="padding:10px 0"><span class="cip kucuk durgun sari-c">${yasEt(r.yas)}</span>
    <div>${akTasi(r)}<div>${esc(soruMetni(r.metin))}</div><div class="etiket" style="margin-top:4px"><button class="cip kucuk" data-pac="${esc(r.p)}">${esc(kisalt(r.pad,46))} →</button> · ${T('ak_kimseAlmadi')}</div></div>
    <span class="dugmeler" style="margin:0;justify-content:flex-end"><button class="dug kucuk" data-akis="${id}" data-deger="usta">${T('ak_ustaYapsin', AD())}</button><button class="cip kucuk" data-akis="${id}" data-deger="beklet">${T('ak_beklet')}</button><button class="cip kucuk" data-adimis="${id}" data-deger="arsiv">${T('ak_arsivle')}</button></span></div>`;
}
function akProje(x){
  const kapali = ['arsiv','tuttu','tutmadi'].includes(x.durum), durgun = ['durduruldu','sirada','fikir'].includes(x.durum) || x.bekletme;
  const sag = kapali || durgun ? `<span class="etiket" style="white-space:normal">${esc(pd(x.durum))}${x.bekletme&&x.durum!=='durduruldu'?' · '+T('ak_bekletmede'):''}${x.neden?' · '+esc(kisalt(x.neden,70)):''}</span>`
    : `<span class="etiket" style="white-space:normal;text-align:right">${x.sen?`<b class="kir">${T('ak_nSende', x.sen)}</b> · `:''}${x.onay?`<b class="kir">${T('ak_nOnay', x.onay)}</b> · `:''}${T('ak_nSef', x.usta, AD())}${x.takilan?` · <b style="color:var(--nefes)">${T('ak_nTakilan', x.takilan)}</b>`:''}</span>`;
  const yn = window.gecmis ? gecmis.yeniSay(x.id) : 0;  // #129: changes that matter since the last look open the history
  return `<button class="satir" data-pac="${esc(x.id)}"${yn?' data-gecmisgit="1"':''} style="width:100%;text-align:left;padding:12px 4px;grid-template-columns:minmax(45%,1fr) minmax(0,auto)">${x.gelen?'📥 ':''}<b style="font-weight:600">${esc(x.ad)}${yn?` <span class="cip kucuk durgun sari-c" title="${esc(T('gc_onemliA'))}">● ${T('gc_onemli', yn)}</span>`:''}</b>${sag}</button>`;
}
function akisSayfa(){
  if(!AK) return `<div class="bos">${'…'}</div>`;
  const P = AK.projeler||[], aktif = P.filter(x=>!['arsiv','tuttu','tutmadi','durduruldu','sirada','fikir'].includes(x.durum) && !x.bekletme);
  const duran = P.filter(x=>['durduruldu','sirada','fikir'].includes(x.durum) || (x.bekletme && !['arsiv','tuttu','tutmadi'].includes(x.durum))), kapali = P.filter(x=>['arsiv','tuttu','tutmadi'].includes(x.durum));
  const gelen = P.find(x=>x.gelen), tk = AK.takilan||[], gost = akAcik.has('takilan') ? tk : tk.slice(0,6), k = AK.kural||{};
  const baslik = (n, ad, say, alt='') => `<div class="b-kucuk" style="margin:26px 0 8px;display:flex;gap:10px;align-items:center">${n} · ${ad}${say!=null?` <span class="cip kucuk durgun">${say}</span>`:''}</div>${alt?`<div class="soluk" style="font-size:var(--t-3);margin-bottom:6px">${alt}</div>`:''}`;
  return `<div class="not-kutu" style="margin-bottom:6px">${T('ak_ne', AD())}</div>
    ${baslik(1, T('ak_sende'), (AK.sende||[]).length + (AK.onay||[]).length + (AK.plan_sende||[]).length)}
    ${(AK.plan_sende||[]).map(r=>`<div class="sol-cizgi sari-c" style="padding:10px 0 10px 14px"><span class="cip kucuk durgun sari-c">${r.tur==='soru'?'?':'▶'}</span> <b style="font-weight:600">${esc(soruMetni(r.metin))}</b>
      <div class="etiket" style="margin-top:4px"><button class="cip kucuk" data-git="icerik" data-altgit="plan">${A.dil==='tr'?'Plan masasında aç':'Open plan desk'} →</button></div>${rehberKutu(r.rehber, false)}</div>`).join('')}  <!-- 20 Eki Plan masası (plan_masasi.sende) -->
    ${(AK.onay||[]).map(o=>`<div class="sol-cizgi kir-c" style="padding:10px 0 10px 14px"><span class="cip kucuk durgun kir-c">⧗ ${T('p2_oEtiket')}</span> <b style="font-weight:600">${esc(o.baslik)}</b><div class="etiket" style="margin-top:4px"><button class="cip kucuk" data-pac="${esc(o.p)}">${T('ak_kartaGit')} →</button></div></div>`).join('')}
    ${(AK.sende||[]).map(akSende).join('') || ((AK.onay||[]).length||(AK.plan_sende||[]).length?'':`<div class="bos">${T('ak_sendeBos')}</div>`)}
    ${baslik(2, T('ak_sefte', ek(AD(),'de')), (AK.usta||[]).length, T('ak_sefteAlt', AD(), k.usta_en_cok||3))}
    ${(AK.usta||[]).map(akUsta).join('') || `<div class="bos">${T('ak_ustaBos', AD())}</div>`}
    ${(AK.son_kararlar||[]).length?`<details style="margin-top:10px" ${akAcik.has('kararlar')?'open':''} data-akdet="kararlar"><summary class="etiket">${T('ak_sonKararlar', AK.son_kararlar.length)}</summary>${AK.son_kararlar.map(r=>`<div class="sol-cizgi" style="font-size:var(--t-3)"><b>${esc(kisalt(soruMetni(r.metin),90))}</b> → ${esc(r.cevap)}<div class="soluk">${esc((r.etki||{}).metin||'')}</div></div>`).join('')}</details>`:''}
    ${baslik(3, T('ak_takilan'), tk.length, T('ak_takilanAlt', k.takilan_gun||2, k.beklet_gun||7, AD()))}
    ${gost.map(akTakilan).join('') || `<div class="bos">${T('ak_takilanBos')}</div>`}
    ${tk.length>6?`<button class="cip kucuk" style="margin-top:8px" data-akac="takilan">${akAcik.has('takilan')?T('ak_daha_az'):T('ak_hepsi', tk.length)}</button>`:''}
    ${(AK.bekletilen||[]).length?`<details style="margin-top:12px" ${akAcik.has('bekletilen')?'open':''} data-akdet="bekletilen"><summary class="etiket">${T('ak_bekletilen', AK.bekletilen.length)}</summary>${AK.bekletilen.map(r=>`<div class="satir" style="padding:8px 0;grid-template-columns:minmax(0,1fr) auto"><div style="font-size:var(--t-4)">${esc(soruMetni(r.metin))}<div class="etiket">${esc(kisalt(r.pad,40))} · ${esc(r.neden||'')}</div></div><span class="dugmeler" style="margin:0"><button class="cip kucuk" data-akis="${esc(r.p)}|${esc(r.id)}" data-deger="${r.bekletme?'devam':'usta'}">${r.bekletme?T('ak_geriAl'):T('ak_ustaYapsin', AD())}</button></span></div>`).join('')}</details>`:''}
    ${baslik(4, T('pj_projeler'), aktif.length)}
    ${gelen && !aktif.includes(gelen) ? '' : ''}
    <div>${aktif.map(akProje).join('')}</div>
    ${duran.length+kapali.length?`<details style="margin-top:12px"><summary class="etiket">${T('ak_duranKapanan', duran.length, kapali.length)}</summary>${duran.concat(kapali).map(akProje).join('')}</details>`:''}`;
}
async function akisYukle(){ try{ AK = await fetch('/api/v2/flow').then(r=>r.ok?r.json():null); }catch(_){ AK = null; } }
async function akisTikla(t){
  const d = t.dataset;
  if(d.akac){ akAcik.has(d.akac) ? akAcik.delete(d.akac) : akAcik.add(d.akac); await ciz(); return true; }
  if(d.akkarar){
    const [pid, aid] = d.akkarar.split('|'), ekm = ((document.getElementById('akc-'+aid)||{}).value||'').trim();
    const cevap = d.deger ? d.deger + (ekm ? ' — ' + ekm : '') : ekm; if(!cevap) return true;
    const j = await post('/api/adim', {id:pid, adim:aid, cevap}); tost(j.etki || T('kaydedildi')); akAcik.add('kararlar'); await tazele(true); return true;
  }
  if(d.akyap){ const [pid, aid] = d.akyap.split('|'); await post('/api/adim', {id:pid, adim:aid, yapildi:true}); tost(T('kaydedildi')); await tazele(true); return true; }
  if(d.aktasi){ const [pid, aid] = d.aktasi.split('|'), h = (document.getElementById('akt-'+aid)||{}).value; if(!h) return true; await post('/api/v2/layout/step', {proje:pid, adim:aid, islem:'tasi', hedef:h}); tost(T('ak_tasindi')); await tazele(true); return true; }
  if(d.akis){ const [pid, aid] = d.akis.split('|'); await post('/api/v2/layout/step', {proje:pid, adim:aid, islem:d.deger}); tost(T('ak_tost_'+d.deger, AD())); await tazele(true); return true; }
  return false;
}

async function dersDevri(p){
  const k = document.getElementById('dd-'+p.id); if(!k) return;
  let L = []; try{ const r = await fetch('/api/v2/lesson-handoff?proje='+encodeURIComponent(p.id)); L = r.ok ? (await r.json()).dersler || [] : []; }catch(_){ L = []; }
  if(!L.length){ k.hidden = true; return; }
  k.hidden = false; k.setAttribute('aria-label', T('dd_bas'));
  k.innerHTML = `<h2 class="b-kucuk">${T('dd_bas')}</h2><p class="soluk" style="margin:4px 0 8px">${T('dd_alt')}</p>${L.map(d=>`<div class="sol-cizgi an-c" style="margin-top:10px"><b>${esc(d.baslik)}</b>
    <ul style="margin:6px 0 0 18px;padding:0">${d.maddeler.slice(0,6).map(m=>`<li style="font-size:var(--t-4)">${esc(kisalt(m,200))}</li>`).join('')}</ul>
    <div class="etiket" style="margin-top:4px">${T('dd_ortak')}: ${esc((d.ortak||[]).join(', '))}</div>
    <div class="dugmeler"><button class="dug ikinci kucuk" data-dd-karar="${esc(d.ad)}" data-dd-proje="${esc(p.id)}" data-deger="al">${T('dd_al')}</button><button class="cip kucuk" data-dd-karar="${esc(d.ad)}" data-dd-proje="${esc(p.id)}" data-deger="gec">${T('dd_gec')}</button></div></div>`).join('')}`;
}
/* #480: what this job saved you (GET /api/v2/kazanc): done work, time, sourced outside price range; never tokens */
const kzTL = n => Number(n).toLocaleString(document.documentElement.lang==='en'?'en-US':'tr-TR');
const kzSecim = {};  // the market the person picked for this project; first look follows the screen language (owner 29 Oct)
async function kazanc(p){
  const k = document.getElementById('kz-'+p.id); if(!k) return;
  const pazar = kzSecim[p.id] || (document.documentElement.lang==='en' ? 'global' : 'tr');
  let d = null; try{ const r = await fetch('/api/v2/kazanc?proje='+encodeURIComponent(p.id)+'&pazar='+pazar); d = r.ok ? (await r.json()).data : null; }catch(_){ d = null; }
  if(!d || !d.isler.length){ k.hidden = true; return; }
  const en = document.documentElement.lang==='en';
  k.hidden = false; k.setAttribute('aria-labelledby', 'kz-bas-'+p.id);
  const aralik = (a, b) => d.para === 'USD' ? `$${kzTL(a)} – $${kzTL(b)}` : T('kz_tl', kzTL(a), kzTL(b));
  k.innerHTML = `<h2 class="b-kucuk" id="kz-bas-${esc(p.id)}">${T('kz_bas')}</h2><p class="soluk" style="margin:4px 0 8px">${T('kz_alt')}</p>
    <div class="dugmeler" style="margin:0 0 8px" role="group" aria-label="${T('kz_tur')}">${['tr','global'].map(m=>`<button type="button" class="cip kucuk${m===pazar?' an-c':''}" aria-pressed="${m===pazar}" data-kzpazar="${m}">${T('kz_pazar')[m]}</button>`).join('')}</div>
    <div class="dugmeler" style="gap:24px;margin-bottom:8px"><div><div class="etiket">${T('kz_toplam')}</div><b style="font-size:var(--t-2)">${d.toplam_min==null?T('kz_bilinmiyor'):esc(aralik(d.toplam_min, d.toplam_max))}</b></div>${d.aylik_min==null?'':`<div><div class="etiket">${T('kz_aylik')}</div><b style="font-size:var(--t-2)">${esc(aralik(d.aylik_min, d.aylik_max))} / ${T('kz_ay')}</b></div>`}
    <div><div class="etiket">${T('kz_sure')}</div><b style="font-size:var(--t-2)">${adSure(d.sure_sn)}</b></div></div>
    <div class="tablo"><table><thead><tr><th scope="col">${T('kz_is')}</th><th scope="col">${T('kz_aralik')}</th></tr></thead>
    <tbody>${d.isler.map(x=>`<tr><th scope="row" style="font-weight:normal">${esc(x.baslik)}<div class="etiket">${T('kz_tur')}: ${x.tur?esc(en?x.ad_en:x.ad_tr):T('kz_bilinmiyor')}</div></th><td style="white-space:nowrap">${x.tur?`<a href="${esc(x.kaynak)}" target="_blank" rel="noopener">${esc(aralik(x.min, x.max))}${x.birim==='job'?'':' / '+T('kz_ay')}</a>${x.armut?`<div class="etiket">${T('kz_armut')}: ${esc(T('kz_tl', kzTL(x.armut[0]), kzTL(x.armut[1])))}</div>`:''}`:T('kz_bilinmiyor')}</td></tr>`).join('')}</tbody></table></div>
    <p class="etiket" style="margin-top:8px">${d.fiyatsiz?esc(T('kz_fiyatsiz', d.fiyatsiz))+' · ':''}${esc(en?d.not_en:d.not_tr)} ${esc(T('kz_kaynak', d.kaynak_ad, d.tarih))}</p>`;
  k.querySelectorAll('[data-kzpazar]').forEach(b => { b.onclick = () => { kzSecim[p.id] = b.dataset.kzpazar; kazanc(p); }; });
}
/* Pillar 2: per tool used in this project (GET /api/v2/run, numbers computed by the desk) */
function adSure(sn){ return sn==null ? T('ad_bilinmiyor') : sn>=60 ? T('ad_dk', Math.round(sn/60)) : T('ad_sn', Math.round(sn)); }
async function aracDurum(p){
  const k = document.getElementById('ad-'+p.id); if(!k) return;
  let L = []; try{ const r = await fetch('/api/v2/run?proje='+encodeURIComponent(p.id)); L = r.ok ? ((await r.json()).data||{}).araclar || [] : []; }catch(_){ L = []; }
  if(!L.length){ k.hidden = true; return; }
  k.hidden = false; k.setAttribute('aria-labelledby', 'ad-bas-'+p.id);
  k.innerHTML = `<h2 class="b-kucuk" id="ad-bas-${esc(p.id)}">${T('ad_bas')}</h2><p class="soluk" style="margin:4px 0 8px">${T('ad_alt')}</p>
    <div class="tablo"><table><thead><tr><th scope="col">${T('ad_arac')}</th><th scope="col">${T('ad_kullanim')}</th><th scope="col">${T('ad_yaradi')}</th><th scope="col">${T('ad_tl')}</th><th scope="col">${T('ad_sure')}</th></tr></thead>
    <tbody>${L.map(a=>`<tr><th scope="row">${esc(a.ad)}</th><td>${a.kullanim}</td><td>%${a.yuzde}</td><td>${a.ort_tl==null?T('ad_bilinmiyor'):esc(T('ad_tlDeger', a.ort_tl))}</td><td>${adSure(a.ort_sure_sn)}</td></tr>`).join('')}</tbody></table></div>
    <details style="margin-top:8px"><summary class="etiket">${T('ad_nedenler')}</summary><ul style="margin:6px 0 0 18px;padding:0">${L.map(a=>`<li style="font-size:var(--t-4)">${esc(a.neden)}</li>`).join('')}</ul></details>`;
}
const islemTost = {basla:'basladiTost', durdur:'durduTost', devam:'devamTost', not:'notKaydedildi'};
BOLUM.projeler = {
  alt: [['akis','pj_akis'],['projeler','pj_projeler'],['oneriler','pj_oneriler']],  // 20 Oct: Flow first (the owner chose A); the old tabs as they were
  rozet: () => (V.oneriler||[]).filter(o=>o.durum==='bekliyor').length,
  sayac: k => k==='oneriler' ? (V.oneriler||[]).filter(o=>o.durum==='bekliyor').length : 0,
  async ciz(a){
    if(a==='oneriler') return bolumBas('projeler') + oneriler();
    if(a==='projeler' && !SB) await sbAl();
    const p = window.projeOdak && (V.projeler||[]).find(x=>x.id===window.projeOdak);
    if(window.pj2) await pj2.hazirla(p ? p.id : '');  // slice 2: project page data or the approval badges in the list
    if(a==='akis' && !p){ await akisYukle(); return bolumBas('projeler') + akisSayfa(); }
    if(p && window.gecmis && gecmis.yeniSay(p.id)) acik.gecmis.add(p.id);  // #129: a change that matters opens the history once
    return p ? sayfa(p) : bolumBas('projeler') + liste();  // Tur 3 §3.3: a project page has one header (its name); the way back is the path bar
  },
  sonra(){ if(window.pj2) pj2.sonra(); if(window.yolCiz) yolCiz();  // the path bar follows the open project (in and out)
    const p = window.projeOdak && (V.projeler||[]).find(x=>x.id===window.projeOdak); if(!p) return;
    const g = document.getElementById('gc-'+p.id); if(g && !g.hidden && window.gecmis) gecmis.ac(g, p.id);
    const dg = document.getElementById('dg-'+p.id); if(dg && !dg.hidden && window.dosyaGecmisi) dosyaGecmisi.ac(dg, p.id);
    dersDevri(p); kazanc(p); aracDurum(p); if(window.teslimMasa) teslimMasa(p); },
  async degisti(e){ const oz = e.target.dataset && e.target.dataset.ozenproje;  // T17: the project's care level
    if(oz !== undefined){ try{ await post('/api/v2/care', {proje: oz, ozen: e.target.value}); tost(T('oz_kaydedildi', T(e.target.value ? 'oz_' + e.target.value : 'oz_hesabaUy'))); await tazele(true); }catch(err){ tost(err.message || T('hata')); } return; }
    const yb = e.target.dataset && e.target.dataset.yalniz;  // #441: optional, off by default
    if(yb){ if(await kaydet('projeler', yb, {yalniz_burada: e.target.checked})){ tost(e.target.checked ? T('yb_kayit') + ' ' + T('yb_eski', window.esitlemeAd(window.esitlemeSaglayici)) : T('yb_kalkti')); await tazele(true); } return; }
    const id = e.target.dataset && e.target.dataset.hassas; if(!id) return;  // #372 B24: one "sensitive" switch per project
    if(await kaydet('projeler', id, {hassas: e.target.checked})){ tost(T(e.target.checked ? 'hp_kayit' : 'hp_kalkti')); await tazele(true); } },
  async gonder(e){
    const af = e.target.closest('[data-adimform]');
    if(af){ const [pr, ad] = af.dataset.adimform.split('|'); try{ await post('/api/v2/layout/step', {proje:pr, adim:ad, islem:'duzenle', ...Object.fromEntries(new FormData(af).entries())}); adimDuz.delete(ad); tost(T('kaydedildi')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
  },
  async tikla(e, t){
    if(t.dataset.adimduzac){ adimDuz.has(t.dataset.adimduzac) ? adimDuz.delete(t.dataset.adimduzac) : adimDuz.add(t.dataset.adimduzac); return ciz(); }
    if(t.dataset.adimis){ const [pr, ad] = t.dataset.adimis.split('|'); let neden_ = ''; if(t.dataset.deger==='arsiv'){ neden_ = prompt((A.dil==='tr'?'Bu adım arşive kalksın mı? (silinmez)':'Archive this step? (not deleted)') + '\n' + (A.dil==='tr'?'Neden? (kısa yaz; ajan bundan öğrenir)':'Why? (short; the agent learns from it)')); if(!neden_ || neden_.trim().length<3) return; }
      try{ await post('/api/v2/layout/step', {proje:pr, adim:ad, islem:t.dataset.deger, neden:neden_}); if(t.dataset.deger==='arsiv') adimDuz.delete(ad); tost(T('kaydedildi')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    const d = t.dataset, tazeleCiz = async m => { if(m) tost(T(m)); await tazele(true); };
    try{
      if(window.pj2 && await pj2.tikla(e, t)) return;  // slice 2: approval card, work choice, asset, viewer
      if(await akisTikla(t)) return;  // 20 Oct: Flow tab (decision, I did it, let the assistant do it, park, undo)
      if(d.tuvalac) return tuvalAc(d.tuvalac);
      if(d.odak){ const el = document.getElementById(d.odak); if(el){ el.scrollIntoView({block:'center'}); el.focus(); } return; }
      if(d.sbyap){ await post('/api/v2/templates', {islem:'yap', proje:d.sbyap}); await sbAl(); tost(T('sb_yapildi')); return ciz(); }
      if(d.sbac){ const r = await post('/api/v2/templates', {islem:'ac', id:d.sbac, dil:A.dil}); await tazele(true); window.projeOdak = r.proje; tost(T('sb_acildi')); return ciz(); }
      if(d.pac){ window.projeOdak = d.pac; if(d.gecmisgit) acik.gecmis.add(d.pac); ciz(); return scrollTo({top:0}); }
      if(d.dgecmisAc){ const s_ = acik.dgecmis; s_.has(d.dgecmisAc) ? s_.delete(d.dgecmisAc) : s_.add(d.dgecmisAc); await ciz(); const g = document.getElementById('dg-'+d.dgecmisAc); if(g && !g.hidden) g.querySelector('h2')?.focus(); return; }
      if(d.gecmisAc){ const s_ = acik.gecmis; s_.has(d.gecmisAc) ? s_.delete(d.gecmisAc) : s_.add(d.gecmisAc); await ciz(); const g = document.getElementById('gc-'+d.gecmisAc); if(g && !g.hidden) g.querySelector('h2')?.focus(); return; }
      if(d.ddKarar){ await post('/api/v2/lesson-handoff', {proje:d.ddProje, ders:d.ddKarar, karar:d.deger}); tost(T(d.deger==='al'?'dd_alindi':'dd_gecildi')); return tazeleCiz(); }
      if(d.pgeri){ window.projeOdak = null; return ciz(); }
      if(d.pfiltre){ filtre = d.pfiltre; yerel.koy('pano2-pfiltre', filtre); return ciz(); }
      if(d.pac2){ const s = acik[d.pac2]; s.has(d.id) ? s.delete(d.id) : s.add(d.id); await ciz(); const i = document.getElementById((d.pac2==='durdur'?'pd-':'ph-')+d.id); if(i) i.focus(); return; }
      if(d.pislem){
        const metin = d.pislem==='durdur' ? ((document.getElementById('pd-'+d.id)||{}).value||'').trim() : d.pislem==='not' ? ((document.getElementById('ph-'+d.id)||{}).value||'').trim() : '';
        if((d.pislem==='durdur' && metin.length<3) || (d.pislem==='not' && !metin)) return tost(T('durdurNeden'));
        await post('/api/proje-durum', {id:d.id, islem:d.pislem, metin}); acik.durdur.delete(d.id); acik.hnot.delete(d.id);
        return tazeleCiz(islemTost[d.pislem]);
      }
      if(d.adim){ await post('/api/adim', {id:d.proje, adim:d.adim, yapildi:d.yap==='1'}); return tazeleCiz(); }
      if(d.adimnotac){ const s = acik.adimNot; s.has(d.adimnotac) ? s.delete(d.adimnotac) : s.add(d.adimnotac); await ciz(); const i = document.getElementById('an-'+d.adimnotac); if(i) i.focus(); return; }
      if(d.adimnotyaz){ const [pid, aid] = d.adimnotyaz.split('|'), m = ((document.getElementById('an-'+aid)||{}).value||'').trim(); if(!m) return; await post('/api/adim', {id:pid, adim:aid, not:m}); acik.adimNot.delete(aid); return tazeleCiz('notKaydedildi'); }
      if(d.kararac){ acik.karar.add(d.kararac); return ciz(); }
      if(d.kararsec || d.kararyaz){
        const [pid, aid] = (d.kararsec || d.kararyaz).split('|'), ekm = ((document.getElementById('kc-'+aid)||{}).value||'').trim();
        const cevap = d.kararsec ? d.deger + (ekm ? ' — ' + ekm : '') : ekm; if(!cevap) return;
        await post('/api/adim', {id:pid, adim:aid, cevap}); acik.karar.delete(aid); return tazeleCiz('kaydedildi');
      }
      if(d.adimekle){ const m = ((document.getElementById('ya-'+d.adimekle)||{}).value||'').trim(); if(!m) return; await post('/api/adim', {id:d.adimekle, yeni:m, kim:document.getElementById('yk-'+d.adimekle).value}); delete yeniAdimTaslak[d.adimekle]; return tazeleCiz('kaydedildi'); }
      if(d.kapi){ if(await kaydet('projeler', d.kapi, {asama:+d.asama, durum:'yapiliyor'})) return tazeleCiz('kapiTost'); return; }
      if(d.sonuc){ const nt = ((document.getElementById('sn-'+d.sonuc)||{}).value||'').trim(); if(await kaydet('projeler', d.sonuc, {durum:d.deger, sonuc:d.deger, sonuc_notu:nt, sonuc_tarih:bugunStr(), asama:9})) return tazeleCiz('kaydedildi'); return; }
      if(d.pdurum){ if(await kaydet('projeler', d.pdurum, {durum:d.deger})) return tazeleCiz(); return; }
      if(d.sonAc){ const s = acik.son; s.has(d.sonAc) ? s.delete(d.sonAc) : s.add(d.sonAc); return ciz(); }
      if(d.sonlandir){
        const id = d.sonlandir, seb = [...document.querySelectorAll('.ss-'+CSS.escape(id))].filter(x=>x.checked).map(x=>x.value), nt = ((document.getElementById('sn-not-'+id)||{}).value||'').trim();
        if(!seb.length && !nt) return tost(T('nedenSec'));
        if(!(await kaydet('projeler', id, {durum:'arsiv', sonlandirma:{tarih:new Date().toISOString().slice(0,16), sebepler:seb, not:nt}}))) return;
        await post('/api/not', {liste:'projeler', id, metin:'İŞİ SONLANDIRDIM (arşive kaldırdım). Nedenler: '+(seb.join(', ')||'-')+(nt?'. Not: '+nt:'')+'. Bu projeyi bir daha önerme; dersleri kaydet.'});
        acik.son.delete(id); return tazeleCiz('kaydedildi');
      }
      if(d.pnotAc){ const s = acik.pnot; s.has(d.pnotAc) ? s.delete(d.pnotAc) : s.add(d.pnotAc); return ciz(); }
      if(d.pnot){ const m = ((document.getElementById('pn-'+d.pnot)||{}).value||'').trim(); if(!m) return; await post('/api/not', {liste:'projeler', id:d.pnot, metin:m, ekler:[]}); return tazeleCiz('notKaydedildi'); }
      if(d.klasorac){ await post('/api/klasor-ac', {id:d.klasorac}); return tost(T('kaydedildi')); }
      if(d.projemd){ const el = $('#proje-md'); el.classList.toggle('gizli'); if(!el.classList.contains('gizli')){ await mdYukle(el, '/api/proje-md?k='+encodeURIComponent(d.projemd.replace(/^p-/,''))); el.scrollIntoView({behavior:'smooth'}); } return; }
      if(d.oneri){ const nt = ((document.getElementById('on-'+d.oneri)||{}).value||'').trim(); await post('/api/oneri', {id:d.oneri, karar:d.karar, not:nt}); return tazeleCiz(d.karar==='onayla'?'onaylandiTost':'reddedildiTost'); }
    }catch(err){ tost(err && err.message && err.message.length < 80 && !/^\d+$/.test(err.message) ? err.message : T('hata')); }
  },
  girdi(e){ if(e.target.id && e.target.id.startsWith('ya-')) yeniAdimTaslak[e.target.id.slice(3)] = e.target.value; }
};
})();

/* ===================== DESK 2.0 · SLICE 2 (19 Oct) · Opus · Claude · wonra =====================
   Brief requests 1-3, ON TOP of the old features (none was removed):
   (1) approval card with preview: what (embedded video/image/text) · why · what happens if you approve / reject · who does it. No card without a preview (the server refuses).
   (2) flow per work: stage -> output file -> who -> state; a stage is "done" only when its output is attached.
   (3) asset list: frame / clip / sound / music / text, play, "show in folder" / "open folder".
   Data: /api/v2/project, /api/v2/asset, /api/v2/approvals (server: v2/proje_v2.py; work: veri/akis_v2.json; cards: veri/onaylar_v2.json, opened by: v2/onay.py).
   Style: v2/bolumler/proje.css (this file loads it; nothing is written to ortak.css). Dictionary keys carry the p2_ prefix (so they never clash with the core). */
sozlukEkle({
en:{ p2_asama:'Stage', p2_hata:'Something went wrong. Nothing was lost.', p2_ne:'<b>What this page is for:</b> everything about one project in one place. What waits for your approval (with the thing itself to watch), each piece of work as a flow — stage → output file → who → status — every step, and every file the project produced.',
  p2_oBas:'Waiting for your approval', p2_oAlt:'Each card shows what you are approving. Watch it, read why, see what happens either way — then decide.',
  p2_oYok:'Nothing in this project needs your approval.', p2_oEtiket:'Needs your approval', p2_neden:'Why', p2_evet:'If you approve →', p2_hayir:'If you reject →', p2_kim:'Who does it',
  p2_acilir:'Opens step:', p2_not:'Your note (required if you reject)', p2_onayla:'Approve', p2_reddet:'Reject', p2_gecmis:'Past decisions', p2_tamBelge:'Full document',
  p2_onaylandi:'Approved', p2_reddedildi:'Rejected', p2_nedenYaz:'Write briefly why you reject.', p2_kaydedildi:n=>`Decision saved. ${n} will see it.`, p2_onayRozet:n=>`${n} approval${n>1?'s':''} waiting`,
  p2_iBas:'Works', p2_iAlt:'Each film or piece of work has its own flow. A stage counts as done only when its output file is linked.',
  p2_aAsama:'Stage', p2_aCikti:'Output file', p2_aKim:'Who', p2_aDurum:'Status', p2_bitti:'Done · output linked', p2_ciktiYok:'Passed · no output linked', p2_simdi:'Now', p2_sonra:'Later', p2_daha:n=>`+${n} more`,
  p2_vBas:'Assets', p2_vAlt:'Frames, clips, voice, music and text files of this project. Click to play; open the folder in one click.',
  p2_v_hepsi:'All', p2_v_kare:'Frames', p2_v_klip:'Clips', p2_v_ses:'Voice', p2_v_muzik:'Music', p2_v_metin:'Text', p2_tumIs:'All works', p2_klasorAc:'Open folder', p2_vDaha:'Show more', p2_vBos:'No files of this type.',
  p2_dosya:'files', p2_gKlasor:'Show in folder', p2_gYeni:'Open file', p2_gKapat:'Close', p2_acildi:'Opened in Explorer.', p2_yukleniyor:'Loading…', p2_veriYok:'Project page data could not be loaded (server needs a restart?).' },
tr:{ p2_asama:'Aşama', p2_hata:'Bir şey ters gitti. Hiçbir veri kaybolmadı.', p2_ne:'<b>Bu sayfa ne işe yarar:</b> bir projenin her şeyi tek yerde. Onayını bekleyenler (onaylanacak şeyin kendisiyle birlikte), her iş net bir akış olarak (aşama → çıktı dosyası → kim → durum), bütün adımlar ve projenin ürettiği bütün dosyalar.',
  p2_oBas:'Onayını bekleyenler', p2_oAlt:'Her kart neyi onayladığını gösterir. İzle, nedenini oku, iki durumda ne olacağını gör, sonra karar ver.',
  p2_oYok:'Bu projede onayını bekleyen bir şey yok.', p2_oEtiket:'Onayın gerekiyor', p2_neden:'Neden', p2_evet:'Onaylarsan →', p2_hayir:'Reddedersen →', p2_kim:'Kim yapar',
  p2_acilir:'Açılacak adım:', p2_not:'Notun (reddedersen zorunlu)', p2_onayla:'Onayla', p2_reddet:'Reddet', p2_gecmis:'Geçmiş kararlar', p2_tamBelge:'Tam belge',
  p2_onaylandi:'Onaylandı', p2_reddedildi:'Reddedildi', p2_nedenYaz:'Neden reddettiğini kısaca yaz.', p2_kaydedildi:n=>`Karar kaydedildi. ${n} görecek.`, p2_onayRozet:n=>`${n} onay bekliyor`,
  p2_iBas:'İşler', p2_iAlt:'Her film ya da iş kendi akışında ilerler. Bir aşama ancak çıktı dosyası bağlıysa bitmiş sayılır.',
  p2_aAsama:'Aşama', p2_aCikti:'Çıktı dosyası', p2_aKim:'Kim', p2_aDurum:'Durum', p2_bitti:'Bitti · çıktı bağlı', p2_ciktiYok:'Geçildi · çıktı bağlı değil', p2_simdi:'Şimdi', p2_sonra:'Sonra', p2_daha:n=>`+${n} daha`,
  p2_vBas:'Varlıklar', p2_vAlt:'Projenin kareleri, klipleri, sesleri, müzikleri ve metin dosyaları. Tıkla oynat; klasörü tek tıkla aç.',
  p2_v_hepsi:'Hepsi', p2_v_kare:'Kare', p2_v_klip:'Klip', p2_v_ses:'Ses', p2_v_muzik:'Müzik', p2_v_metin:'Metin', p2_tumIs:'Bütün işler', p2_klasorAc:'Klasörü aç', p2_vDaha:'Daha fazla', p2_vBos:'Bu türde dosya yok.',
  p2_dosya:'dosya', p2_gKlasor:'Klasörde göster', p2_gYeni:'Dosyayı aç', p2_gKapat:'Kapat', p2_acildi:'Gezgin\'de açıldı.', p2_yukleniyor:'Yükleniyor…', p2_veriYok:'Proje sayfası verisi alınamadı (sunucu yeniden başlatılmalı mı?).' }
});

(() => {
const lk = document.createElement('link'); lk.rel = 'stylesheet'; lk.href = '/v2/bolumler/proje.css' + (window.vSurum ? vSurum() : ''); document.head.append(lk);
let D = null, VR = null, secIs = '', varT = 'hepsi', varN = 48, kapsam = 'is', ONAY = [];
const secOnizle = {};  // card id -> selected preview tab (so it survives the 30 s refresh)
const IK = {kare:'▣', klip:'▶', ses:'♪', muzik:'♫', metin:'¶', rapor:'¶'};
const GORSEL = {klip:0, kare:1, muzik:2, ses:2, metin:3};
const url = (p, k='projeler') => '/api/v2/file?k=' + k + '&p=' + encodeURIComponent(p);
const kucuk = (p, k='projeler') => '/api/v2/small?k=' + k + '&p=' + encodeURIComponent(p);
const tam = rel => D.klasor + '/' + rel;
const adi = p => String(p).split('/').pop();
const boyut = b => b > 1e9 ? (b/1e9).toFixed(1)+' GB' : b > 1e6 ? (b/1e6).toFixed(1)+' MB' : Math.max(1, Math.round(b/1e3))+' KB';
const tarihZ = z => new Date(z*1000).toISOString().slice(0,10);
const asmAd = n => (T('asamalar')||[])[n-1] || n;
const kimR = k => kimEt(k==='sen' ? 'sen' : 'ajan');

async function yukle(id){
  try{
    const [d, v] = await Promise.all([fetch('/api/v2/project?id='+encodeURIComponent(id)).then(r=>{ if(!r.ok) throw 0; return r.json(); }),
                                      fetch('/api/v2/asset?id='+encodeURIComponent(id)).then(r=>{ if(!r.ok) throw 0; return r.json(); })]);
    D = d; VR = v;
    if(!D.isler.some(i=>i.id===secIs)) secIs = (D.isler.find(i=>i.asamalar.length && i.durum!=='tamam') || D.isler[0] || {}).id || '';
  }catch(_){ D = null; VR = null; }
}
async function onaylarYukle(){ try{ ONAY = await fetch('/api/v2/approvals').then(r=>r.ok?r.json():[]); }catch(_){ ONAY = []; } }

/* ---------- preview ---------- */
function medya(x, k='projeler'){
  const t = x.tur || x.t;
  if(t==='video' || t==='klip') return `<video controls playsinline preload="metadata" poster="${kucuk(x.p,k)}" src="${url(x.p,k)}"></video>`;
  if(t==='gorsel' || t==='kare') return `<img src="${url(x.p,k)}" alt="">`;
  if(['ses','muzik'].includes(t)) return `<audio controls preload="metadata" src="${url(x.p,k)}"></audio>`;
  return '';
}
function onaySahne(o, i){ const x = o.onizleme[i] || o.onizleme[0]; return x.tur==='metin' ? `<div class="onay-metin">${esc(soruMetni(x.metin))}</div>` : medya(x, x.kok||'projeler'); }
function onayKart(o){
  const is_ = D.isler.find(i=>i.id===o.is), bitti = o.durum !== 'bekliyor', sec = secOnizle[o.id] || 0;
  const kus = o.onizleme.length > 1 ? `<div class="onay-kus">${o.onizleme.map((x,i)=>`<button class="${i===sec?'on':''}" data-onizle="${i}" data-kart="${esc(o.id)}">${x.tur==='gorsel'||x.tur==='video' ? `<img src="${kucuk(x.p, x.kok||'projeler')}" alt="">` : `<span class="ik">${x.tur==='metin'?'¶':'♪'}</span>`}<span class="ad">${esc(x.etiket || adi(x.p||''))}</span></button>`).join('')}</div>` : '';
  const adimlar = L => (L||[]).map(a=>`<div class="onay-adim">${T('p2_acilir')} ${esc(soruMetni(a.metin))} ${kimR(a.kim)}</div>`).join('');
  const belge = o.onizleme.find(x=>x.tur==='metin' && x.p);
  return `<article class="onay ${bitti?'verildi':''}" id="onay-${esc(o.id)}">
    <div class="onay-on"><div class="onay-sahne" data-sahne="${esc(o.id)}">${onaySahne(o, sec)}</div>${kus}</div>
    <div class="onay-sag">
      <div class="etiket kir">${T('p2_oEtiket')}${is_?' · '+esc(is_.ad):''}</div>
      <h3>${esc(o.baslik)}</h3>
      <div><div class="etiket">${T('p2_neden')}</div><p style="margin-top:6px">${esc(o.neden)}</p></div>
      <div class="onay-iki"><div class="evet"><div class="etiket">${T('p2_evet')}</div><p>${esc(o.onaylarsa)}</p>${adimlar(o.sonra?.onay)}</div>
        <div class="hayir"><div class="etiket">${T('p2_hayir')}</div><p>${esc(o.reddederse)}</p>${adimlar(o.sonra?.red)}</div></div>
      <div class="onay-kim"><span class="etiket">${T('p2_kim')}</span><span>${esc(o.kim)}</span>${belge?`<button class="cip kucuk" data-gor="${esc(belge.p)}" data-gork="${esc(belge.kok||'projeler')}" data-gort="metin">¶ ${T('p2_tamBelge')}</button>`:''}</div>
      ${bitti ? `<div class="onay-sonuc"><span class="cip durgun ${o.durum==='onaylandi'?'an-c':'kir-c'}">${T(o.durum==='onaylandi'?'p2_onaylandi':'p2_reddedildi')}</span><span class="soluk">${saatTarih(o.karar_tarih)}</span>${o.karar_notu?`<span>${esc(o.karar_notu)}</span>`:''}</div>`
        : `<textarea data-onaynot="${esc(o.id)}" rows="2" placeholder="${esc(T('p2_not'))}"></textarea>
      <div class="dugmeler" style="margin-top:0"><button class="dug yesil" data-onay2="${esc(o.id)}" data-karar="onayla">✓ ${T('p2_onayla')}</button><button class="dug ikinci" data-onay2="${esc(o.id)}" data-karar="reddet">✕ ${T('p2_reddet')}</button></div>`}
    </div></article>`;
}

/* ---------- flow: stage -> output -> who -> state ---------- */
function ciktiCip(c){
  if(c.t==='sonuc') return `<div class="cikti-sonuc">${esc(c.metin)}</div>`;
  if(c.t==='link') return `<a class="cikti" href="${esc(c.url)}" target="_blank" rel="noopener"><span class="ik">↗</span><span>${esc(kisalt(c.url.replace(/^https?:\/\/(www\.)?/,''),34))}</span></a>`;
  if(c.t==='rapor') return `<a class="cikti" href="/api/rapor?ad=${encodeURIComponent(c.rapor)}" target="_blank" rel="noopener"><span class="ik">¶</span><span>${esc(c.rapor)}</span></a>`;
  const res = (c.t==='kare'||c.t==='klip') ? `<img loading="lazy" src="${kucuk(tam(c.p))}" alt="">` : `<span class="ik">${IK[c.t]||'·'}</span>`;
  return `<button class="cikti" data-gor="${esc(tam(c.p))}" data-gort="${c.t}" title="${esc(c.p)}">${res}<span>${esc(adi(c.p))}</span></button>`;
}
function akisCiz(is_){
  if(!is_ || !is_.asamalar.length) return '';
  const dc = a => a.durum==='bitti' ? `<span class="cip kucuk durgun an-c">✓ ${T('p2_bitti')}</span>` : a.durum==='cikti_yok' ? `<span class="cip kucuk durgun sari-c">! ${T('p2_ciktiYok')}</span>` : a.durum==='simdi' ? `<span class="cip kucuk durgun kir-c">● ${T('p2_simdi')}</span>` : `<span class="cip kucuk durgun">${T('p2_sonra')}</span>`;
  return `<div class="akis" role="table"><div class="akis-bas etiket" role="row"><span>${T('p2_aAsama')}</span><span>${T('p2_aCikti')}</span><span>${T('p2_aKim')}</span><span>${T('p2_aDurum')}</span></div>
    ${is_.asamalar.map(a=>`<div class="akis-sat ${a.durum}" role="row">
      <div class="akis-ad"><span class="no">${String(a.n).padStart(2,'0')}</span><div><b>${esc(asmAd(a.n))}</b>${a.kapi?`<span class="kapi">${T('seninOnayin')}</span>`:''}</div></div>
      <div class="ciktilar">${a.cikti.length ? a.cikti.map(ciktiCip).join('') + (a.cikti_say>a.cikti.length?`<button class="cip kucuk" data-varlikis="${esc(is_.id)}">${T('p2_daha', a.cikti_say-a.cikti.length)}</button>`:'') : '<span class="akis-bos">—</span>'}</div>
      <div class="akis-kim">${kimR(a.kim)}</div><div class="akis-durum">${dc(a)}</div></div>`).join('')}</div>`;
}

/* ---------- assets ---------- */
function kapsamCip(){ const is_ = D.isler.find(i=>i.id===secIs); return `<button class="cip ${kapsam==='is'?'on':''}" data-kapsam="is">${esc(is_?is_.ad:'—')}</button><button class="cip ${kapsam==='hepsi'?'on':''}" data-kapsam="hepsi">${T('p2_tumIs')}</button>`; }
function varlikCiz(){
  let L = VR.varliklar; if(kapsam==='is' && secIs) L = L.filter(x=>x.i===secIs);
  const say = t => t==='hepsi' ? L.length : L.filter(x=>x.t===t).length;
  const G = varT==='hepsi' ? L.slice().sort((x,y)=>(GORSEL[x.t]??3)-(GORSEL[y.t]??3) || y.z-x.z) : L.filter(x=>x.t===varT);
  const is_ = D.isler.find(i=>i.id===secIs), klasor = kapsam==='is' && is_ && is_.klasor ? is_.klasor : '';
  return `<div class="varlik-ust"><div class="filtre" style="margin:0">${['hepsi','kare','klip','ses','muzik','metin'].map(t=>`<button class="cip ${t===varT?'on':''}" data-vart="${t}">${T('p2_v_'+t)} · ${say(t)}</button>`).join('')}</div>
      <div class="filtre" style="margin:0">${kapsamCip()}<button class="dug ikinci kucuk" data-klasor2="${esc(klasor)}">📂 ${T('p2_klasorAc')}</button></div></div>
    ${G.length ? `<div class="varliklar">${G.slice(0,varN).map(x=>`<button class="varlik" data-gor="${esc(tam(x.p))}" data-gort="${x.t}" title="${esc(x.p)}">
        <div class="res">${x.t==='kare'||x.t==='klip' ? `<img loading="lazy" src="${kucuk(tam(x.p))}" alt="" onerror="this.remove()">` : `<span class="ik">${IK[x.t]}</span>`}${x.t==='klip'?'<span class="oynat">▶</span>':''}</div>
        <div class="bilgi"><b>${esc(adi(x.p))}</b><span>${T('p2_v_'+x.t)} · ${boyut(x.b)} · ${tarihZ(x.z)}</span></div></button>`).join('')}</div>
      ${G.length>varN?`<div style="text-align:center;margin-top:14px"><button class="dug ikinci kucuk" data-vardaha="1">${T('p2_vDaha')} · ${G.length-varN}</button></div>`:''}` : `<div class="bos">${T('p2_vBos')}</div>`}`;
}

/* ---------- page parts (on top of the old page) ---------- */
function ust(){
  if(!D) return `<div class="uyari-kutu" style="margin:16px 0">${T('p2_veriYok')}</div>`;
  const bek = D.onaylar.filter(o=>o.durum==='bekliyor'), gec = D.onaylar.filter(o=>o.durum!=='bekliyor'), is_ = D.isler.find(i=>i.id===secIs),
    // a plan project's road is its cards and the 8-step strip; the old 10-stage job flow only where one was defined
    akisli = D.flow_defined || !(D.kartlar||[]).length ? D.isler.filter(i=>i.asamalar.length) : [];
  return `<div class="not-kutu pj-ne" style="margin:14px 0 30px">${T('p2_ne')}</div>
  <section class="pj-blok" id="pj-onay"><div class="blok-bas"><div><h2 class="b-orta">${T('p2_oBas')}</h2><p>${T('p2_oAlt')}</p></div><span class="etiket">${bek.length}</span></div>
    ${bek.length ? bek.map(onayKart).join('') : `<div class="bos">${T('p2_oYok')}</div>`}
    ${gec.length ? `<div class="etiket" style="margin:22px 0 10px">${T('p2_gecmis')}</div><div class="gecmis-onay">${gec.slice().reverse().map(o=>`<div><span class="cip kucuk durgun ${o.durum==='onaylandi'?'an-c':'kir-c'}">${T(o.durum==='onaylandi'?'p2_onaylandi':'p2_reddedildi')}</span><span>${esc(o.baslik)}${o.karar_notu?` <span class="soluk">· ${esc(o.karar_notu)}</span>`:''}</span><span class="etiket">${esc(kisalt(String(o.karar_tarih||''),10))}</span></div>`).join('')}</div>` : ''}
  </section>
  ${akisli.length ? `<section class="pj-blok" id="pj-isler"><div class="blok-bas"><div><h2 class="b-orta">${T('p2_iBas')}</h2><p>${T('p2_iAlt')}</p></div><span class="etiket">${akisli.length}</span></div>
    <div class="pj-isler">${D.isler.map(i=>`<button class="pj-is ${i.id===secIs?'on':''}" data-is="${esc(i.id)}">
      ${i.asamalar.length?`<span class="etiket">${T('p2_asama')} ${i.asama}/10 · ${esc(asmAd(i.asama))}</span>`:`<span class="etiket">${i.varlik_say} ${T('p2_dosya')}</span>`}
      <h3>${esc(i.ad)}</h3>${i.alt?`<p>${esc(i.alt)}</p>`:''}
      ${i.asamalar.length?`<div class="pj-serit">${i.asamalar.map(a=>`<i class="${a.durum}" title="${esc(asmAd(a.n))}"></i>`).join('')}</div>`:''}</button>`).join('')}</div>
    ${akisCiz(is_)}</section>` : ''}`;
}
function altParca(){
  if(!D || !VR) return '';
  return `<section class="pj-blok" id="pj-varlik" style="margin-top:30px"><div class="blok-bas"><div><h2 class="b-orta">${T('p2_vBas')}</h2><p>${T('p2_vAlt')}</p></div><span class="etiket">${VR.varliklar.length}</span></div><div id="pj-varlik-kok">${varlikCiz()}</div></section>`;
}

/* ---------- viewer ---------- */
const gor = document.createElement('div'); gor.className = 'gorucu'; gor.id = 'gorucu'; document.body.append(gor);
async function gorucuAc(p, t, k='projeler'){
  const x = (VR?.varliklar||[]).find(v=>D && tam(v.p)===p) || {};
  gor.innerHTML = `<div class="kutu"><div class="sahne">${t==='metin' ? `<pre>${T('p2_yukleniyor')}</pre>` : medya({p, t}, k)}</div>
    <div class="yan"><div class="etiket kir">${T('p2_v_'+t)}</div><h3>${esc(adi(p))}</h3><div class="yol">${esc(p)}</div>${x.b?`<div class="etiket">${boyut(x.b)} · ${tarihZ(x.z)}</div>`:''}
      <div class="dugmeler" style="flex-direction:column;align-items:stretch"><button class="dug kucuk" data-gk="${esc(p)}" data-gkk="${esc(k)}">📂 ${T('p2_gKlasor')}</button><a class="dug ikinci kucuk" href="${url(p,k)}" target="_blank" rel="noopener">↗ ${T('p2_gYeni')}</a><button class="dug ikinci kucuk" data-gkapat="1">✕ ${T('p2_gKapat')}</button></div></div></div>`;
  gor.classList.add('acik');
  if(t==='metin'){ try{ const m = await fetch(url(p,k)).then(r=>r.text()); const pre = gor.querySelector('pre'); if(pre) pre.textContent = m; }catch(_){} }
}
function gorucuKapat(){ gor.querySelectorAll('video,audio').forEach(m=>m.pause()); gor.classList.remove('acik'); gor.innerHTML = ''; }
kapanir(gor, gorucuKapat);
gor.addEventListener('click', e => { if(e.target.closest('[data-gkapat]')) return gorucuKapat(); const b = e.target.closest('[data-gk]'); if(b) klasorAc(b.dataset.gk, b.dataset.gkk); });
async function klasorAc(p, k='projeler'){ try{ await post('/api/v2/folder-open', {k, p}); tost(T('p2_acildi')); }catch(_){ tost(T('p2_hata')); } }
const yenile = (id, f) => { const el = document.getElementById(id); if(el) el.innerHTML = f(); };

/* the 30 s live refresh redraws the page: a playing preview carries on from the second it was at */
let oynuyor = [];
function oynayaniAl(){ oynuyor = [...document.querySelectorAll('#icerik .onay-sahne video, #icerik .onay-sahne audio')].map(m=>({kart:m.closest('[data-sahne]').dataset.sahne, t:m.currentTime, calsin:!m.paused})).filter(x=>x.t>0); }
function oynayaniSurdur(){ for(const x of oynuyor){ const m = document.querySelector(`[data-sahne="${CSS.escape(x.kart)}"] video, [data-sahne="${CSS.escape(x.kart)}"] audio`); if(!m) continue; const git_ = () => { m.currentTime = x.t; if(x.calsin) m.play().catch(()=>{}); }; m.readyState>=1 ? git_() : m.addEventListener('loadedmetadata', git_, {once:true}); } oynuyor = []; }

window.pj2 = {
  async hazirla(id){ oynayaniAl(); if(id) await yukle(id); else await onaylarYukle(); },
  ust, alt: altParca, sonra: oynayaniSurdur,
  rozet: id => ONAY.filter(o=>o.proje===id).length,
  kartlar: () => (D && D.kartlar) || [],  // the plan's cards: stage strip and "next step" follow them
  // "Open folder" on every project page (the incoming folder, where the person's files go) and files left outside it
  klasor: () => !D ? '' : `<div data-pjklasor style="display:flex;flex-direction:column;align-items:flex-end;gap:4px"><button class="cip kucuk" data-klasor2="teslim/gelen">${T('pj_folderOpen')}</button>${(D.outside_incoming||[]).length ? `<span class="soluk" data-gelendisi style="font-size:var(--t-3);max-width:320px;overflow-wrap:anywhere;text-align:right">${esc(T('pj_outsideIncoming', D.outside_incoming.join(', ')))}</span>` : ''}</div>`,
  async tikla(e, t){
    const d = t.dataset;
    if(d.is){ secIs = d.is; kapsam = 'is'; varN = 48; await ciz(); return true; }
    if(d.kapsam){ kapsam = d.kapsam; varN = 48; yenile('pj-varlik-kok', varlikCiz); return true; }
    if(d.vart){ varT = d.vart; varN = 48; yenile('pj-varlik-kok', varlikCiz); return true; }
    if(d.vardaha){ varN += 96; yenile('pj-varlik-kok', varlikCiz); return true; }
    if(d.varlikis){ secIs = d.varlikis; kapsam = 'is'; varT = 'hepsi'; yenile('pj-varlik-kok', varlikCiz); document.getElementById('pj-varlik').scrollIntoView({behavior:'smooth'}); return true; }
    if(d.klasor2 !== undefined){ await klasorAc(d.klasor2 ? D.klasor + '/' + d.klasor2 : D.klasor); return true; }
    if(d.gor){ await gorucuAc(d.gor, d.gort, d.gork || 'projeler'); return true; }
    if(d.onizle !== undefined && d.kart){
      const o = D.onaylar.find(x=>x.id===d.kart), s = document.querySelector(`[data-sahne="${CSS.escape(d.kart)}"]`);
      secOnizle[d.kart] = +d.onizle; s.querySelectorAll('video,audio').forEach(m=>m.pause()); s.innerHTML = onaySahne(o, +d.onizle);
      t.parentElement.querySelectorAll('button').forEach(b=>b.classList.toggle('on', b===t)); return true;
    }
    if(d.onay2){
      const kutu = document.querySelector(`[data-onaynot="${CSS.escape(d.onay2)}"]`), not = (kutu?.value || '').trim();
      if(d.karar==='reddet' && not.length < 3){ tost(T('p2_nedenYaz')); kutu?.focus(); return true; }
      t.disabled = true;
      try{ await post('/api/v2/approval', {id:d.onay2, karar:d.karar, not}); tost(T('p2_kaydedildi', AD())); await tazele(true); }
      catch(err){ t.disabled = false; tost(err && err.message && err.message.length > 3 && !/^\d+$/.test(err.message) ? err.message : T('p2_hata')); }
      return true;
    }
    return false;
  }
};
})();
