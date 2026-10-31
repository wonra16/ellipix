/* Ellipix · TODAY section · everything of the old desk's "Today" tab is here (13-17 Oct rules as they were):
   Your turn (the SAME rules as pano_bekci.sira_sende), What happened / did not happen today, What changed, The assistant now, System health, Quick capture, Watch.
   */
sozlukEkle({
en:{ gz_ac:n=>`Review them all (${n})`, gz_bas:n=>`Deliveries waiting for you (${n})`, gz_alt:'Each card went on without waiting for you. Read them here and accept once; send back what is wrong from its card.',
  gz_sorunlu:n=>`Deliveries with a problem (${n}): look at each and tick it`, gz_temiz:n=>`Looking fine (${n})`, gz_bilerek:'I accept this one on purpose', gz_secili:n=>`Accept the selected (${n})`, gz_kabul:'Accept', gz_hepsi:n=>`Accept all (${n})`, gz_kart:'Open card', gz_kapat:'Close', gz_yok:'No delivery is waiting.', gz_suruyor:'The check is still running', gz_gerekce:'Some of these have no independent check or an open problem. Write in a sentence why you accept them.',
  gz_gerekceYer:'Why you accept', gz_gerekceLazim:'Write why you accept first.', gz_sonuc:(a,b)=>b ? `${a} accepted, ${b} still waiting.` : `${a} accepted.`, gz_karsilanmadi:'Not met:', gz_uygulanmaz:'Does not apply:', soruDevam:o=>`Going on with "${o}" for now; your answer changes it.` },
tr:{ gz_ac:n=>`Hepsini gözden geçir (${n})`, gz_bas:n=>`Seni bekleyen teslimler (${n})`, gz_alt:'Kartlar seni beklemeden ilerledi. Burada oku, bir kerede kabul et; yanlış olanı kartından geri gönder.',
  gz_sorunlu:n=>`Sorunlu teslimler (${n}): her birini bakarak işaretle`, gz_temiz:n=>`Sorunsuz görünenler (${n})`, gz_bilerek:'Bunu bilerek kabul ediyorum', gz_secili:n=>`Seçilenleri kabul et (${n})`, gz_kabul:'Kabul et', gz_hepsi:n=>`Hepsini kabul et (${n})`, gz_kart:'Kartı aç', gz_kapat:'Kapat', gz_yok:'Bekleyen teslim yok.', gz_suruyor:'Kontrol sürüyor', gz_gerekce:'Bazılarında bağımsız kontrol yok ya da açık bir sorun var. Neden kabul ettiğini bir cümleyle yaz.',
  gz_gerekceYer:'Neden kabul ediyorsun', gz_gerekceLazim:'Önce neden kabul ettiğini yaz.', gz_sonuc:(a,b)=>b ? `${a} kabul edildi, ${b} bekliyor.` : `${a} kabul edildi.`, gz_karsilanmadi:'Karşılanmadı:', gz_uygulanmaz:'Bu işte geçerli değil:', soruDevam:o=>`Şimdilik "${o}" ile sürüyor; cevabın bunu değiştirir.` }
});
sozlukEkle({
en:{ b_bugun:'Today', n_bugun:'<b>What needs you right now</b>, what your agent did, and where everything stands — in one look.',
  mk_bas:'Day-end receipt', mk_adim:n=>`${n} steps finished`, mk_kanit:n=>`${n} with proof`, mk_karar:n=>`${n} decisions by you`, mk_not:n=>`${n} notes by you`, mk_kart:n=>`${n} cards accepted`, mk_bos:'Nothing closed yet today. When the first step is done it shows up here.',
  bg_ozet:'Overview', gk_on:'What happened, what changed, system state:', gk_ad:'Day log', gk_daha:n=>`More: project wrap-ups, instant jobs, news from ${n}, system health, quick capture, active projects`, bg_gun:'What happened', bg_degisti:'What changed', bg_sistem:'Agent & system',
  k_ust:'Your studio, one shared memory', k_bas:'Find. Keep. Plan. Make.',
  k_p:n=>`Radar scans the web for you, the Brain keeps what matters, ${n} plans the work, Workbench edits the video. You decide; nothing runs blind.`,
  siraSende:'Your turn', siraSendeAlt:'short jobs and blockers first · circle = "done"', siraYok:'Nothing is waiting for you. Good.',
  tur_kisi:'YOUR CARD', tur_onay:'APPROVAL', tur_adim:'PROJECT', tur_sonuc:'RESULT', tur_oneri:'PROPOSAL', tur_temizlik:'CLEANUP', tur_icerik:'SHARE', tur_deneme:'TRIAL', tur_soru:'QUESTION', tur_sistem:'SYSTEM',
  tk_devral:'Take over', tk_yeniden_ata:'Reassign', tk_beklet:'Wait',
  kararVer:'Decide', ac:'Open', durduruyor:'blocks the work', tahmini:'estimated', ekAdim:n=>`+${n} more of your steps`,
  ajanSon:n=>`Latest from ${n}`, ajanYok:'No replies yet.', aktifProjeler:'Active projects', tumu:'All', radarFikir:'An idea from Radar',
  siradaki:'Next step', asama:'Stage', adim:'steps',
  gunBas:'What happened today, what didn\'t', gunAlt:'Incoming reports, what the system did, proposals, content and lessons · evidence from files',
  yapilmadi:'Not done', kirmiziYok:'No red; every report was tied to a job.', denetim:'Audit', denetimYok:'today\'s audit is written at 23:50',
  raporGelen:'Reports (24 h)', yeniOneri:'New proposals', icerikB:'Content', iyilestirme:'Improvements the system applied', projeNot:'Notes on projects', loncaYeni:'Rules & lessons: new sources',
  routineError:a=>`Routine failed: ${a}`, bugunYok:'none today', rutinNot:n=>`Routine closing notes (${n})`, raporIslenmedi:'Report not processed:', otomatik:'automatic', notVar:'agent note exists', islenmedi:'not processed', dunden:'from yesterday',
  degisti:'What changed', degistiAlt:n=>`last 30 days · ${n} records · who, what, why`, df_hepsi:'All', df_onemli:'Important', df_sen:'Your decisions', df_claude:'Agent / routines', filtredeYok:'No records in this filter.',
  yeniOneriK:'New proposal', yeniProje:'New project', siraK:'order', oncelikK:'priority', asamaK:'stage', adAmac:'Name/goal changed', neden:'why',
  simdi:n=>`${n} right now`, sonDurum:n=>`${n}: last known status`, eskiDurum:'not confirmed as running now', bosta:n=>`${n} isn't working on anything right now.`, projeyeGit:'go to project', yarimKalan:n=>`${n} unfinished:`, saat:'h', siraSende2:'your turn', siraAjanda:n=>`${n}'s turn`,
  nabizIyi:'Pulse: every routine ran on time.', nabizKotu:n=>`Pulse: ${n} parts late`, calisan:n=>`Running jobs (${n})`, sirada:n=>`queued ${n}`, takildik:n=>`where we are stuck (${n})`, ajanYapacak:n=>`${n}'s to-dos`,
  siradaIs:'Queued (starts by itself when one finishes):', yok:'None', hatirlatmaYok:'No pending reminders.', takildigimiz:'Where we are stuck', olmayanlar:n=>`Tried but didn't work (${n})`, bekciSorun:n=>`Problems the watcher found (${n})`, panoOneri:n=>`Ideas to improve Ellipix (${n})`,
  koordinator:'Queue manager', sonBakis:'last look', uyandirma:'wake-ups today', bekci:'watcher',
  saglik:'System health', doktorYok:'The doctor has not run yet', temizligeBak:'See cleanup suggestions →',
  yakala:'Quick capture', yakalaAlt:'Paste a link or an idea. Every morning the librarian turns it into a card.', yakalaSira:n=>`${n} items queued.`, yakalaDug:'Capture', yakalaPh:'https://… or "let\'s look at this tool: …"', yakalandi:'Captured. It becomes a card in the morning routine.',
  nobetci:'Watchman', nobetciAlt:'a rule table makes the decision at the door, not AI', bugunKarar:n=>`${n} decisions today`, bilinmeyen:'unknown',
  kalkan:'Quota shield', kalkanAcik:'ON', kalkanKapali:'off', kapaliKip:'CLOSED MODE (only urgent wakes the lead)', kalkanAc:'Turn quota shield on', kalkanKapat:'Turn quota shield off',
  kalkanAlt:'When on, the lead agent only wakes for your decisions; questions go to a free model, small jobs to the helper. Turns on by itself at 80% weekly.',
  kuralTablo:'Rule table', kuralAlt:'event type → action · applies at once, logged in "What changed"', olayTur:'Event type', neDemek:'Meaning', eylem:'Action', kalkanAcikken:'With shield on', uyanamazsa:'If lead can\'t wake', tavan:'cap',
  kararIzi:'Decision log', kararIziAlt:'last 50 decisions · why it woke, what it cost', izYok:'No decisions yet.', saatK:'Time', model:'Model', sonucK:'Result',
  e_usta_uyandir:'Wake the lead agent', e_ucuz_cevap:'Short answer with free model', e_kalfa_kutu:'Task card to helper', e_sadece_kaydet:'Just save (lead sees later)', e_yok_say:'Ignore',
  kuralDegisti:'Rule changed', hemenEt:'immediate', kalkanEt:'shield', yapildiTost:'Marked done.', gunler:['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],
  olay:{sahip_karar:'Your decision', sahip_not:'Your note', telegram_soru:'Question from phone', telegram_is:'Job request from phone', kritik_ariza:'Critical failure', icerik_hazir:'Content ready', radar_bulgu_yuksek:'Radar: high-score find', kalfa_danisma:'Helper agent asks', kalfa_oneri:'Helper agent suggests', test:'Test record', bilinmeyen:'Unknown event', sahip_uygula:'Apply button', sahip_mesaj:'Message to the agent', sahip_bildir:'Batch notify'},
  tarifBek:t=>`Only you can make this: ${t}`, tarifPlan:(n,t)=>`shot ${n}, ${t}`, cakBek:f=>`Two agents wrote to ${f}: which one stays?`, tur_tarif:'Recipe', tur_cakisma:'File choice', kararBas:n=>`${n} thing${n===1?'':'s'} waiting for you`, kararAlt:'The most urgent one comes first. Approve right here, or open it to fix.', kararSifir:'No decisions waiting', adimBas:n=>`${n} step${n===1?'':'s'} waiting for you`, kabulBek:a=>`A delivery waits for your decision: ${a}`, tur_kabul:'Delivery', soruyor:n=>`${n} asks`, kararDaha:n=>`${n} more decisions`,
  onayla:'Approve', onerisiz:'Approve without suggestions', duzelt:'Fix', sonraDug:'Later', sonraTost:'Moved down for today.', onaylandiTost:'Approved. The agent will see it.', onaylandiProje:n=>`Approved: project "${n}" is open.`, onaylandiYalin:'Approved.', projeyiAc:'Open', ertelendi:'later',
  digerBek:n=>`Also waiting: steps and notices (${n})`, bosKarar:n=>`Nothing is waiting for you.${n?` Radar has ${n} new card${n>1?'s':''}.`:''}`, radaraGit:'Go to Radar',
  selam:h=>h<6?'Good night':h<12?'Good morning':h<18?'Good afternoon':'Good evening'
},
tr:{ b_bugun:'Bugün', n_bugun:'<b>Şu an seni bekleyenler</b>, ajanının yaptıkları ve her şeyin durumu: tek bakışta.',
  mk_bas:'Bugün bitenler', mk_adim:n=>`${n} adım bitti`, mk_kanit:n=>`${n} tanesinin sonucu ekli`, mk_karar:n=>`${n} karar verdin`, mk_not:n=>`${n} not yazdın`, mk_kart:n=>`${n} kart kabul edildi`, mk_bos:'Bugün henüz biten iş yok.',
  bg_ozet:'Özet', gk_on:'Ne oldu, ne değişti, sistem durumu:', gk_ad:'Bugün olanlar', gk_daha:n=>`Daha: proje kapanışları, anında işler, ${ek(n,'den')} haberler, sistem sağlığı, hızlı yakala, aktif projeler`, bg_gun:'Bugün ne oldu', bg_degisti:'Ne değişti', bg_sistem:'Ajan ve sistem',
  k_ust:'Stüdyon, ortak hafıza', k_bas:'Bul. Sakla. Planla. Yap.',
  k_p:n=>`Radar senin için tarar, Beyin önemli olanı saklar, ${n} işi planlar, Tuval videoyu editler. Karar senin; hiçbir şey kör çalışmaz.`,
  siraSende:'Sıra sende', siraSendeAlt:'kısa işler ve işi durduranlar önce · yuvarlak = "yaptım"', siraYok:'Senden beklenen bir şey yok.',
  tur_kisi:'SENİN KARTIN', tur_onay:'ONAY', tur_adim:'PROJE', tur_sonuc:'SONUÇ', tur_oneri:'ÖNERİ', tur_temizlik:'TEMİZLİK', tur_icerik:'PAYLAŞ', tur_deneme:'DENEME', tur_soru:'SORU', tur_sistem:'SİSTEM',
  tk_devral:'Devral', tk_yeniden_ata:'Yeniden ata', tk_beklet:'Beklet',
  kararVer:'Karar ver', ac:'Aç', durduruyor:'işi durduruyor', tahmini:'tahmini', ekAdim:n=>`+${n} SEN adımı daha`,
  ajanSon:n=>`${ek(n,'den')} son haberler`, ajanYok:'Henüz cevap yok.', aktifProjeler:'Aktif projeler', tumu:'Hepsi', radarFikir:'Radar’dan bir fikir',
  siradaki:'Sıradaki adım', asama:'Aşama', adim:'adım',
  gunBas:'Bugün ne oldu, ne olmadı', gunAlt:'Gelen raporlar, sistemin yaptıkları, iş önerileri, içerik ve öğrenilenler · kaynak dosyalardan',
  yapilmadi:'Yapılmadı', kirmiziYok:'Kırmızı yok; her rapor bir işe bağlandı.', denetim:'Denetim', denetimYok:'bugünün denetimi 23:50\'de yazılır',
  raporGelen:'Gelen raporlar (24 sa)', yeniOneri:'Yeni iş önerileri', icerikB:'İçerik', iyilestirme:'Sistemin uyguladığı iyileştirmeler', projeNot:'Projelere düşen notlar', loncaYeni:'Kurallar ve dersler: yeni kaynaklar',
  routineError:a=>`Rutin hata verdi: ${a}`, bugunYok:'bugün yok', rutinNot:n=>`Rutin kapanış notları (${n})`, raporIslenmedi:'Rapor işlenmedi:', otomatik:'otomatik', notVar:'ajan notu var', islenmedi:'işlenmedi', dunden:'dünden',
  degisti:'Ne değişti', degistiAlt:n=>`son 30 gün · ${n} kayıt · kim, ne, neden`, df_hepsi:'Hepsi', df_onemli:'Önemliler', df_sen:'Senin kararların', df_claude:'Ajan / rutinler', filtredeYok:'Bu filtrede kayıt yok.',
  yeniOneriK:'Yeni iş önerisi', yeniProje:'Yeni proje', siraK:'sıra', oncelikK:'öncelik', asamaK:'aşama', adAmac:'Ad/amaç değişti', neden:'neden',
  simdi:n=>`${n} şu an`, sonDurum:n=>`${n}: son bilinen durum`, eskiDurum:'şu an çalıştığı doğrulanmadı', bosta:n=>`${n} şu an bir iş üzerinde değil.`, projeyeGit:'projeye git', yarimKalan:n=>`Yarım kalan ${n} iş:`, saat:'sa', siraSende2:'sıra sende', siraAjanda:n=>`sıra ${ek(n,'de')}`,
  nabizIyi:'Nabız: bütün rutinler zamanında çalıştı.', nabizKotu:n=>`Nabız: ${n} parça gecikti`, calisan:n=>`Çalışan işler (${n})`, sirada:n=>`sırada ${n}`, takildik:n=>`takıldığımız yerler (${n})`, ajanYapacak:n=>`${ek(n,'in')} yapacakları`,
  siradaIs:'Sırada (biri bitince kendiliğinden başlar):', yok:'Yok', hatirlatmaYok:'Bekleyen hatırlatma yok.', takildigimiz:'Takıldığımız yerler', olmayanlar:n=>`Denediğimiz ama olmayanlar (${n})`, bekciSorun:n=>`Takipçinin bulduğu sorunlar (${n})`, panoOneri:n=>`Ellipix'i iyileştirme önerileri (${n})`,
  koordinator:'Sıra yöneticisi', sonBakis:'son bakış', uyandirma:'bugün uyandırma', bekci:'takipçi',
  saglik:'Sistem sağlığı', doktorYok:'Doktor henüz çalışmadı', temizligeBak:'Temizlik önerilerine bak →',
  yakala:'Hızlı yakala', yakalaAlt:'Bir link ya da fikir yapıştır. Her sabah düzen saatinde karta çevrilir.', yakalaSira:n=>`${n} öğe sırada.`, yakalaDug:'Yakala', yakalaPh:'https://… ya da "şu araca bakalım: …"', yakalandi:'Yakalandı. Sabah düzeninde karta çevrilecek.',
  nobetci:'Kapı takipçisi', nobetciAlt:'kapıdaki kararı yapay zekâ değil bu tablo verir', bugunKarar:n=>`bugün ${n} karar`, bilinmeyen:'bilinmeyen',
  kalkan:'Kota kalkanı', kalkanAcik:'AÇIK', kalkanKapali:'kapalı', kapaliKip:'KAPALI KİP (yalnız acil ana ajan)', kalkanAc:'Kota kalkanını aç', kalkanKapat:'Kota kalkanını kapat',
  kalkanAlt:'Açıkken ana ajan yalnız senin kararın için uyanır; sorulara ücretsiz model, küçük işlere yardımcı ajan bakar. Haftalık %80\'de kendiliğinden açılır.',
  kuralTablo:'Kural tablosu', kuralAlt:'olay türü → eylem · değiştirince hemen geçerli, "Ne değişti"ye yazılır', olayTur:'Olay türü', neDemek:'Ne demek', eylem:'Eylem', kalkanAcikken:'Kalkan açıkken', uyanamazsa:'Ana ajan uyanamazsa', tavan:'tavan',
  kararIzi:'Karar izi', kararIziAlt:'son 50 karar · neden uyandı, kaça mal oldu', izYok:'Henüz karar yok.', saatK:'Saat', model:'Model', sonucK:'Sonuç',
  e_usta_uyandir:'Ana ajanı uyandır (güçlü model)', e_ucuz_cevap:'Ücretsiz modelle kısa cevap', e_kalfa_kutu:'Yardımcı ajana görev kartı', e_sadece_kaydet:'Sadece kaydet (ana ajan sonra görür)', e_yok_say:'Yok say',
  kuralDegisti:'Kural değişti', hemenEt:'hemen', kalkanEt:'kalkan', yapildiTost:'Yapıldı olarak işaretlendi.', gunler:['Pazar','Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi'],
  olay:{sahip_karar:'Senin kararın', sahip_not:'Senin notun', telegram_soru:'Telefondan soru', telegram_is:'Telefondan iş isteği', kritik_ariza:'Kritik arıza', icerik_hazir:'İçerik hazır', radar_bulgu_yuksek:'Radar: yüksek puanlı bulgu', kalfa_danisma:'Yardımcı ajan soruyor', kalfa_oneri:'Yardımcı ajan öneriyor', test:'Deneme kaydı', bilinmeyen:'Bilinmeyen olay', sahip_uygula:'Uygula düğmesi', sahip_mesaj:'Ajana mesaj', sahip_bildir:'Toplu bildirim'},
  tarifBek:t=>`Bunu yalnız sen üretebilirsin: ${t}`, tarifPlan:(n,t)=>`plan ${n}, ${t}`, cakBek:f=>`İki ajan ${f} dosyasına yazdı: hangisi kalsın?`, tur_tarif:'Tarif', tur_cakisma:'Dosya kararı', kararBas:n=>`Seni bekleyen ${n} şey`, kararAlt:'En acili en üstte. Buradan onayla ya da açıp düzelt.', kararSifir:'Bekleyen karar yok', adimBas:n=>`${n} adım seni bekliyor`, kabulBek:a=>`Teslim kararını bekliyor: ${a}`, tur_kabul:'Teslim', soruyor:n=>`${n} soruyor`, kararDaha:n=>`${n} tane daha göster`,
  onayla:'Onayla', onerisiz:'Önerisiz onayla', duzelt:'Değiştir', sonraDug:'Sonra', sonraTost:'Bugünlük aşağı alındı.', onaylandiTost:'Onaylandı. Ajan görecek.', onaylandiProje:n=>`Onaylandı: "${n}" projesi açıldı.`, onaylandiYalin:'Onaylandı.', projeyiAc:'Aç', ertelendi:'sonra',
  digerBek:n=>`Bekleyen adımlar ve bilgiler (${n})`, bosKarar:n=>`Senden bekleyen bir şey yok.${n?` Radar'da ${n} yeni kart var.`:''}`, radaraGit:"Radar'a git",
  selam:h=>h<6?'İyi geceler':h<12?'Günaydın':h<18?'İyi günler':'İyi akşamlar'
}});

(() => {
const SURE_SIRA = {'15 dk':1, '1 saat':2, 'gün':3, '?':2.5};
function sureTahmin(a){
  if(a.sure) return [a.sure, false];
  const m = (a.metin||'').toLocaleLowerCase('tr');
  if(/^karar|onayla|seç|paylaş|link|yapıştır|bak:|izle|dinle|tıkla/.test(m) || (a.secenekler||[]).length) return ['15 dk', true];
  if(/kör test|ölç|kayıt|çek|yaz|dene/.test(m)) return ['1 saat', true];
  return ['?', true];
}
/* YOUR TURN: the SAME rules as araclar/pano_bekci.py sira_sende() (testler.py compares the count) */
function siraSende(){
  const L = [], P = V.projeler||[];
  P.filter(p=>['fikir','yapiliyor'].includes(p.durum)).forEach(p => {
    const acik = (p.adimlar||[]).filter(a=>!a.yapildi), sen = acik.filter(a=>a.kim==='sen');
    const gelen = p.id === 'p-gelen';  // 23 Eki (38): the inbox is a tray, not a job: empty it asks nothing, it never "blocks the work"
    if(p.durum==='yapiliyor' && !acik.length && !p.kart_ozet){ if(gelen) return; L.push({tur:'sonuc', metin:A.dil==='tr'?'Bütün adımlar bitti: sonucu gir (Tuttu / Tutmadı)':'All steps done: enter the result (worked / didn\'t)', alt:p.ad, proje:p.id, sure:'15 dk', durdurur:true}); return; }
    if(!sen.length) return;
    /* 20 Oct (owner: "pending approvals and unanswered questions in one list"): ALL decision steps of the project + the first normal step show.
       Before, only the first step showed and the decisions behind it were hidden. The SAME rule as pano_bekci.sira_sende. */
    const kararMi = a => !!((a.secenekler||[]).length || /^KARAR/i.test(a.metin));
    const ilkNormal = sen.find(a=>!kararMi(a)), gor = sen.filter(a=>kararMi(a) || a===ilkNormal);
    gor.forEach(a => { const [s, tahmin] = sureTahmin(a);
      L.push({tur:'adim', metin:a.metin, alt:p.ad, proje:p.id, adim:a.id, karar:kararMi(a), sure:s, tahmin, durdurur:!gelen && acik[0]===a, ek:a===ilkNormal ? sen.length-gor.length : 0}); });
  });
  P.filter(p=>p.durum==='sonuc_bekleniyor').forEach(p => L.push({tur:'sonuc', metin:A.dil==='tr'?'Sonucu gir: Tuttu mu, tutmadı mı?':'Enter the result: did it work?', alt:p.ad, proje:p.id, sure:'15 dk', durdurur:true}));
  // approval cards with previews (slice 2): open the card -> the project's approval page (#proje/<id>)
  (V.onaylar_v2||[]).filter(o=>o.durum==='bekliyor' && !o.test).forEach(o => L.push({tur:'onay', onay:o.id, takildi:o.eylem==='takildi', correction:o.eylem==='correction', eski:!!(o.yuk||{}).eski, oneri_var:o.eylem==='plan' && ((o.yuk||{}).baglantilar||[]).some(r=>r.suggested), deneme:o.eylem==='plan' ? (o.yuk||{}).work_id : '', metin:o.baslik, alt:o.neden||'', proje:o.proje, karar:true, sure:'15 dk', durdurur:true}));
  (V.oneriler||[]).filter(o=>o.durum==='bekliyor').forEach(o => L.push({tur:'oneri', oneri:o.id, karar:true, metin:o.baslik, alt:A.dil==='tr'?'Onayla ya da reddet':'Approve or reject', git:'projeler', altgit:'oneriler', sure:'15 dk', durdurur:false}));
  const tm = (V.temizlik||[]).filter(t=>t.durum==='oneri').length;
  if(tm) L.push({tur:'temizlik', metin:A.dil==='tr'?`Temizlik: ${tm} öneri onayını bekliyor`:`Cleanup: ${tm} suggestions await approval`, alt:T('b_bilgi'), git:'bilgi', altgit:'temizlik', sure:'15 dk', durdurur:false});
  (V.icerik||[]).filter(x=>x.durum==='hazir' && !['yanit','takip'].includes(x.tur)).forEach(x => L.push({tur:'icerik', metin:`${(x.metin||'').split('\n')[0].slice(0,70)}`, alt:T('b_icerik'), git:'icerik', altgit:'masa', sure:'15 dk', durdurur:false}));
  (V.depo||[]).filter(d=>d.durum==='deneniyor' && d.deneme_baslangic && gunFark(d.deneme_baslangic) < -3).forEach(d => L.push({tur:'deneme', metin:(A.dil==='tr'?`Deneme ${-gunFark(d.deneme_baslangic)} gündür sürüyor: "${d.ad}" devam mı, bitsin mi?`:`Trial running for ${-gunFark(d.deneme_baslangic)} days: "${d.ad}" continue or finish?`), alt:T('b_bilgi'), git:'bilgi', altgit:'kaynaklar', depo:d.ad, sure:'15 dk', durdurur:false}));
  // own desk routines (yerel/routines.py): a run that failed today is a line here until it runs well again
  (V.rutinler||[]).filter(r=>r.last_status==='hata' && String(r.son_kosu||'').startsWith(bugunStr())).forEach(r => L.push({tur:'rutin', metin:T('routineError', r.ad), alt:String(r.son_not||''), git:'rutinler', durdurur:false}));
  (V.sorular||[]).filter(s=>s.durum!=='cevaplandi').forEach(s => L.push({tur:'soru', ilk:!!s.kart, soru:s.id, secenekler:s.secenekler, metin:s.soru, alt:(s.devam_secenek ? T('soruDevam', s.devam_secenek) + ' · ' : '') + (s.proje_ad||''), proje:s.proje, kart:s.kart, git:'arsiv', altgit:'sorular', durdurur:!!s.engelliyor}));
  // one list (31 Oct): what the strip and the office count waits here too: what only the person can make, and file choices
  const pAd_ = id => (P.find(p=>p.id===id)||{}).ad || '';
  (V.bekleyen_tarif||[]).forEach(r => L.push({tur:'tarif', ilk:true, karar:true, metin:T('tarifBek', r.shot != null ? T('tarifPlan', r.shot, r.title) : r.title), alt:pAd_(r.project), proje:r.project, kart:r.id, git:'projeler'}));
  (V.dosya_kararlari||[]).forEach(c => L.push({tur:'cakisma', karar:true, metin:T('cakBek', c.file), alt:'', git:'baglantilar', altgit:'masa', durdurur:true}));
  P.forEach(p => (((p.kart_ozet||{}).kabul)||[]).forEach(k => L.push({tur:'kabul', ilk:true, karar:true, metin:T('kabulBek', k.baslik), alt:p.ad, proje:p.id, kart:k.id})));
  // Y8: a finished job holds up nothing, and its person cards are no longer asked for
  const acikIs = id => { const p = P.find(x=>x.id===id), o = p && p.kart_ozet; return !!p && ['fikir','sirada','yapiliyor'].includes(p.durum) && !(o && o.bitti >= o.toplam); };
  P.filter(p=>acikIs(p.id)).forEach(p => (((p.kart_ozet||{}).kisi)||[]).forEach(k => {
    // a recipe card or its shots are already in the list (bekleyen_tarif): the same card is not asked for twice
    const tarif = L.filter(x => x.tur === 'tarif' && x.kart === k.id);
    if(tarif.length) tarif.forEach(x => { x.durdurur = x.durdurur || !!k.durdurur; });
    else L.push({tur:'kisi', ilk:true, karar:true, metin:k.baslik, alt:p.ad, proje:p.id, kart:k.id, durdurur:!!k.durdurur}); }));
  L.forEach(x => { if(x.durdurur && 'proje' in x && !acikIs(x.proje)) x.durdurur = false; });
  ((V.bekci||{}).hatirlatmalar||[]).filter(h=>h.kim==='sen' && h.tur==='sistem').forEach(h => L.push({tur:'sistem', metin:h.metin, alt:A.dil==='tr'?'Bekçi':'Watcher', proje:h.proje||'', sure:h.sure||'15 dk', durdurur:false}));
  const agir = x => x.durdurur ? 2 : x.ilk ? 1 : 0, sonIs = id => (((P.find(p=>p.id===id)||{}).kart_ozet||{}).son)||'';
  return L.sort((a,b)=>agir(b)-agir(a) || sonIs(b.proje).localeCompare(sonIs(a.proje)) || (SURE_SIRA[a.sure]||2.5)-(SURE_SIRA[b.sure]||2.5) || (b.durdurur?1:0)-(a.durdurur?1:0));
}
const hedefAttr = x => x.proje ? `data-projegit="${esc(x.proje)}"${x.kart?` data-kart="${esc(x.kart)}"`:''}` : `data-git="${x.git}"${x.altgit?` data-altgit="${x.altgit}"`:''}${x.depo?` data-depoara="${esc(x.depo)}"`:''}`;
/* 21 Oct design eye: on top "N DECISIONS WAIT FOR YOU"; on an approval row, in-line Approve · Fix · Later.
   Approve = the SAME endpoints used when the card is opened (/api/v2/approval, /api/oneri). Fix = the card's own page (note/reject there). Later = moves it down for today in this browser only.
   One red per screen: only the main button of the top decision is filled. */
const kararTur = x => !!x.karar || ['sonuc','deneme','soru','temizlik','icerik'].includes(x.tur);
const sonraAnahtar = x => x.onay ? 'o:'+x.onay : x.oneri ? 'n:'+x.oneri : x.adim ? 'a:'+x.adim : 'm:'+x.tur+':'+String(x.metin).slice(0,60);
const sonraListe = () => { try{ const d = JSON.parse(yerel.al('pano2-sonra')||'{}'); return d.gun===bugunStr() ? d.L||[] : []; }catch(_){ return []; } };
const ILK_KARAR = 3;  // simple desk: the three most urgent on screen, the rest one click away
/* Tur 1 (#351 "numbers from one source"): the number in Today's title and the menu badge come from the SAME selector.
   With decisions, the decision count ("N DECISIONS WAIT FOR YOU"), else the waiting step count; with neither, 0. */
function bugunSayi(L = siraSende()){ const k = L.filter(kararTur).length; return k || L.length - k; }
window.bugunSayi = bugunSayi;
/* 31 Oct, chain: agent cards go on when delivered; the person accepts once, here, over the list they just read.
   The same acceptance as the card's: what needs a written reason still needs one, what is being checked still waits. */
let GOZDEN = null;
async function gozdenYukle(){ const r = await fetch('/api/v2/card/review-all'); const j = (await r.json()) || {}; if(!r.ok || !j.data){ tost(T('hata')); return; } GOZDEN = j.data; }
const gozdenTik = () => (GOZDEN.tik = GOZDEN.tik || new Set());  // Y10: kept across a redraw of the page; a tick is on one row
const gozdenSecili = () => (GOZDEN.items || []).filter(x => !x.running && (!x.problem || gozdenTik().has(x.work_id)));
const gozdenDugme = () => { const n = gozdenSecili().length; return T(n === (GOZDEN.items || []).filter(x => !x.running).length ? 'gz_hepsi' : 'gz_secili', n); };
function gozdenHtml(){
  const L = GOZDEN.items || [], dl = x => (x && x[A.dil]) || '', hazir = L.filter(x => !x.running), neden = hazir.some(x => x.needs_reason), tik = gozdenTik();
  const sorunlu = L.filter(x => x.problem), temiz = L.filter(x => !x.problem);
  const satir = x => `<div class="satir" data-gozden-satir="${esc(x.work_id)}" style="display:block">
    <div class="baslik">${esc(kisalt(x.title, 160))}</div>
    <div class="alt">${esc([x.project_title, x.by].filter(Boolean).join(' · '))}</div>
    ${x.summary ? `<div style="margin-top:4px">${esc(kisalt(x.summary, 240))}</div>` : ''}
    ${(x.reds||[]).map(o => `<div class="uyari" data-gozden-kirmizi style="margin-top:6px">${esc(dl(o))}</div>`).join('')}
    ${(x.not_met||[]).map(o => `<div class="uyari" data-gozden-karsilanmadi style="margin-top:6px">${esc(T('gz_karsilanmadi'))} ${esc(o.metin)}: ${esc(o.neden)}</div>`).join('')}
    ${(x.not_applicable||[]).map(o => `<div class="soluk" data-gozden-uygulanmaz style="margin-top:6px">${esc(T('gz_uygulanmaz'))} ${esc(o.neden)}</div>`).join('')}
    ${x.review && x.review.yapilamadi ? `<div class="uyari" data-gozden-kontrol style="margin-top:6px"><b>${esc(dl(x.review.yapilamadi))}</b> ${esc(dl(x.review.satir))}</div>` : ''}
    ${x.review && x.review.durum === 'gecti' && x.review.satir ? `<div class="uyari" data-gozden-kanitsiz style="margin-top:6px">${esc(dl(x.review.satir))}</div>` : ''}
    ${x.upstream_warning ? `<div class="uyari" style="margin-top:6px">${esc(dl(x.upstream_warning))}</div>` : ''}
    <div class="dugmeler" style="margin-top:8px">${x.running ? `<span class="soluk">${esc(T('gz_suruyor'))}</span>` : x.problem ? `<label><input type="checkbox" data-gozden-tik="${esc(x.work_id)}"${tik.has(x.work_id) ? ' checked' : ''}> ${esc(T('gz_bilerek'))}</label>` : `<button class="dug ikinci kucuk" data-gozden-tek="${esc(x.work_id)}"${x.needs_reason ? ' data-gerekceli="1"' : ''}>${esc(T('gz_kabul'))}</button>`}
      ${x.project ? `<button class="metin-dug" data-projegit="${esc(x.project)}" data-kart="${esc(x.work_id)}">${esc(T('gz_kart'))}</button>` : ''}</div></div>`;
  return `<section class="panel" data-gozden style="margin-bottom:16px"><div class="etiket">${esc(T('gz_bas', L.length))}</div>
    <p class="soluk" style="margin:6px 0 10px">${esc(T('gz_alt'))}</p>
    ${sorunlu.length ? `<div data-gozden-sorunlu><div class="etiket" style="margin-bottom:6px">${esc(T('gz_sorunlu', sorunlu.length))}</div><div class="liste">${sorunlu.map(satir).join('')}</div></div>` : ''}
    ${temiz.length ? `<div data-gozden-temiz${sorunlu.length ? ' style="margin-top:16px"' : ''}>${sorunlu.length ? `<div class="etiket" style="margin-bottom:6px">${esc(T('gz_temiz', temiz.length))}</div>` : ''}<div class="liste">${temiz.map(satir).join('')}</div></div>` : ''}
    ${L.length ? '' : `<div class="bos">${esc(T('gz_yok'))}</div>`}
    ${neden ? `<label class="etiket" for="gz-gerekce" style="display:block;margin-top:12px">${esc(T('gz_gerekce'))}</label><textarea id="gz-gerekce" rows="2" maxlength="500" placeholder="${esc(T('gz_gerekceYer'))}" style="width:100%;margin-top:6px"></textarea>` : ''}
    <div class="dugmeler" style="margin-top:10px">${hazir.length ? `<button class="dug kucuk" data-gozden-hepsi="1"${gozdenSecili().length ? '' : ' disabled'}>${esc(gozdenDugme())}</button>` : ''}<button class="dug ikinci kucuk" data-gozden-kapat="1">${esc(T('gz_kapat'))}</button></div></section>`;
}
document.addEventListener('change', e => { const id = e.target.dataset && e.target.dataset.gozdenTik; if(!id || !GOZDEN) return;
  gozdenTik()[e.target.checked ? 'add' : 'delete'](id);
  const b = document.querySelector('[data-gozden-hepsi]'); if(b){ b.textContent = gozdenDugme(); b.disabled = !gozdenSecili().length; } });
async function gozdenKabul(ids, gerekliMi){
  const g = ((document.getElementById('gz-gerekce')||{}).value||'').trim();
  if(gerekliMi && g.length < 5){ const a = document.getElementById('gz-gerekce'); if(a) a.focus(); return tost(T('gz_gerekceLazim')); }
  const r = await post('/api/v2/card/accept-all', {work_ids:ids, gerekce:g, ticked:[...gozdenTik()]});
  const d = (r && r.data) || r || {};
  const atlanan = (GOZDEN.items||[]).filter(x => x.problem && !ids.includes(x.work_id)).length;  // Y10: a problem left unticked waits, and the sum says so
  tost(T('gz_sonuc', (d.accepted||[]).length, (d.held||[]).length + atlanan));
  const tik = GOZDEN && GOZDEN.tik;
  await gozdenYukle(); if(GOZDEN && tik) GOZDEN.tik = tik; if(!(GOZDEN.items||[]).length) GOZDEN = null; await tazele(true);
}
function siraSendeKart(){
  const tum = siraSende(), b = (V.bekci||{}).sayilar||{}, ert = sonraListe();
  const sirala = L => [...L.filter(x=>!ert.includes(sonraAnahtar(x))), ...L.filter(x=>ert.includes(sonraAnahtar(x)))];
  const K = sirala(tum.filter(kararTur)), D = sirala(tum.filter(x=>!kararTur(x)));
  const satir = (x, ilk) => { const sonra_ = ert.includes(sonraAnahtar(x)), hizli = x.onay || x.oneri;
    const ana = ilk && !sonra_ ? 'dug kucuk' : 'dug ikinci kucuk';
    // Tur 7 watchdog card: three answers, each its own button (kart/takildi), no "Approve" that would do nothing
    // 29 Oct: corrected after delivery: accept (the evidence takes the new files) or go back (card/correction)
    const dug = x.correction ? ['kabul', ...(x.eski ? ['eski'] : [])].map((c, i) => `<button class="${i === 0 ? ana : 'dug ikinci kucuk'}" data-correction="${esc(x.onay)}" data-secim="${c}">${T(c === 'eski' ? 'corr_back' : 'corr_accept')}</button>`).join('')
      : x.takildi ? ['devral','yeniden_ata','beklet'].map((c, i) => `<button class="${i === 0 ? ana : 'dug ikinci kucuk'}" data-takildi="${esc(x.onay)}" data-secim="${c}">${T('tk_' + c)}</button>`).join('')
      : hizli
      ? `<button class="${ana}" data-hizlionay="${esc(x.onay||x.oneri)}" data-hizlitur="${x.onay?'onay':'oneri'}">${T('onayla')}</button>${x.oneri_var?`<button class="metin-dug" data-hizlionay="${esc(x.onay)}" data-hizlitur="onay" data-cikar="oneri">${T('onerisiz')}</button>`:''}${x.deneme ? `<button class="metin-dug" data-dryrun="${esc(x.deneme)}">${esc(T('dr_button'))}</button>` : ''}<button class="metin-dug" ${hedefAttr(x)}>${T('duzelt')}</button>${sonra_?'':`<button class="metin-dug gri-c" data-sonra="${esc(sonraAnahtar(x))}">${T('sonraDug')}</button>`}`
      : `${(x.tur==='soru' ? x.secenekler||[] : []).map(o=>`<button class="dug ikinci kucuk" data-sorusec="${esc(x.soru)}" data-secenek="${esc(o)}">${esc(o)}</button>`).join('')}<button class="${ilk && !sonra_ ? 'dug kucuk' : 'dug ikinci kucuk'}" ${hedefAttr(x)}>${ilk && !sonra_ && x.karar ? T('kararVer') : T('ac')}</button>${kararTur(x)&&!sonra_?`<button class="metin-dug gri-c" data-sonra="${esc(sonraAnahtar(x))}">${T('sonraDug')}</button>`:''}`;
    const rol = x.tur === 'onay' || x.tur === 'oneri' || !window.rolBul ? 'asistan' : window.rolBul([x.metin, x.alt, x.kim].join(' '));
    const kimAd = rol === 'asistan' ? AD() : window.rolAd(rol, A.dil);
    return `<div class="satir karar-kart${ilk && !sonra_ ? ' ilk' : ''}${sonra_?' ertelendi':''}" style="--rc:var(--k-${rol})">
    <span class="kr-kutu" aria-hidden="true">${window.karakter ? window.karakter(rol, 26) : ''}</span>
    ${x.tur==='adim' && !x.karar ? `<button class="tik-yuvarlak" data-adimtik="${esc(x.adim)}" data-proje="${esc(x.proje)}" title="✓" aria-label="done"><svg viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg></button>` : ''}
    <div><div class="baslik">${esc(kisalt(soruMetni(x.metin),160))}</div>
      <div class="alt">${x.tur==='adim' && !x.karar ? '' : esc(T('soruyor', kimAd)) + ' · '}${esc(kisalt(x.alt,90))} ${x.takildi || x.tur==='rutin' ? placeButton(x.alt) : ''}${x.durdurur?` · <span class="risk"><i class="durum-nokta bekliyor" aria-hidden="true"></i>${T('durduruyor')}</span>`:''}${x.ek>0?' · '+T('ekAdim', x.ek):''}${sonra_?' · '+T('ertelendi'):''}<span class="gizli-baslik"> · ${T('tur_'+x.tur)}</span></div></div>
    <div class="sag"><div class="satir-karar">${dug}</div></div></div>`; };
  let radarYeni = 0; try{ radarYeni = BOLUM.radar && BOLUM.radar.rozet ? BOLUM.radar.rozet() : 0; }catch(_){}
  const bekciNot = b.sira_sende!=null&&b.sira_sende!==tum.length ? ' · '+T('bekci')+' '+b.sira_sende : '';
  const g = new Date();
  // Tur 3 §3.3: the decisions stay the page title in the shared header; the Assistant and the greeting sit on its top line
  siraSendeKart.bas = sayfaBas({kas:`<span class="kr-kutu" aria-hidden="true">${window.karakter ? window.karakter('asistan', 26) : ''}</span><span class="etiket">${esc(T('selam', g.getHours()))} · ${esc((T('gunler')||[])[g.getDay()] || '')}</span>`,
      baslik: K.length ? esc(T('kararBas', bugunSayi(tum))) : D.length ? esc(T('adimBas', bugunSayi(tum))) : esc(T('kararSifir')), h1:` data-sayi="${bugunSayi(tum)}"`,
      neden: `${K.length ? T('kararAlt') : ''}<span class="ic">${bekciNot}</span>`});
  if(window.liveLoad) setTimeout(window.liveLoad);
  const gzSay = tum.filter(x => x.tur === 'kabul').length;
  return `<div data-stopyer></div>${GOZDEN ? gozdenHtml() : gzSay ? `<div class="dugmeler" style="margin-bottom:12px"><button class="dug ikinci kucuk" data-gozden-ac="1">${esc(T('gz_ac', gzSay))}</button></div>` : ''}<section class="blok karar-blok">
    ${K.length ? `<div class="liste karar-liste">${K.slice(0, ILK_KARAR).map((x,i)=>satir(x, i===0)).join('')}</div>${K.length > ILK_KARAR && D.length ? '' : K.length > ILK_KARAR ? `<details class="sakin-liste karar-daha"><summary class="etiket">${T('kararDaha', K.length - ILK_KARAR)}</summary><div class="liste karar-liste">${K.slice(ILK_KARAR).map(x=>satir(x, false)).join('')}</div></details>` : ''}`
      : D.length ? '' : `<div class="bos">${esc(T('bosKarar', radarYeni))}${radarYeni?` <button class="cip kucuk" data-git="radar">${T('radaraGit')} →</button>`:''}</div>`}
    ${D.length ? `<details class="sakin-liste karar-daha"${K.length?'':' open'}><summary class="etiket">${K.length > ILK_KARAR ? T('kararDaha', K.length - ILK_KARAR) + ' · ' : ''}${T('digerBek', D.length)}</summary>${K.length > ILK_KARAR ? `<div class="liste karar-liste">${K.slice(ILK_KARAR).map(x=>satir(x, false)).join('')}</div>` : ''}<p class="soluk" style="font-size:var(--t-3);margin:10px 2px 6px">${T('siraSendeAlt')}</p><div class="liste">${D.map(x=>satir(x, false)).join('')}</div></details>` : ''}</section>`;  // one fold: more decisions + waiting steps
}
function ajanCevaplari(){
  const L = [];
  (V.mesajlar||[]).forEach(m => (m.yanitlar||[]).forEach(y => { if(y.yazan!=='sen') L.push(y); }));
  return L.sort((a,b)=>String(b.tarih).localeCompare(a.tarih));
}
function projeKucuk(p){
  const ad = p.adimlar||[], oz = p.kart_ozet, bit = oz ? oz.bitti : ad.filter(a=>a.yapildi).length, say = oz ? oz.toplam : ad.length, sir = ad.find(a=>!a.yapildi) || (oz && oz.sira ? {kim: oz.sira.kim, metin: oz.sira.baslik} : null), as = Math.min(7, window.iskelet8(p, oz)) + 1;  // the 8 steps of the strip; a planned job counts its cards
  return `<article class="kart tik" data-projegit="${esc(p.id)}" data-tikla="1">
    <div class="ust-sira"><span class="etiket">${T('asama')} ${as}/8</span><span class="etiket">${bit}/${say} ${T('adim')}</span></div>
    <div class="asamalar">${Array.from({length:8},(_,i)=>`<i class="${i+1<as?'dolu':i+1===as?'simdi':''}"></i>`).join('')}</div>
    <h3>${esc(kisalt(p.ad,70))}</h3><p>${esc(kisalt(p.amac,150))}</p>
    ${sir?`<div class="sol-cizgi ${sir.kim==='sen'?'kir-c':''}"><div class="etiket">${T('siradaki')} ${kimEt(sir.kim==='sen'?'sen':'ajan')}</div><div style="font-size:var(--t-4);margin-top:4px">${esc(kisalt(soruMetni(sir.metin),130))}</div></div>`:''}
  </article>`;
}
/* Day-end receipt (TASARIM-GOZU 3.1): what closed today, how much of it is proven, what you decided, what was spent. */
function makbuz(){
  const g = bugunStr(), bu = t => String(t||'').slice(0,10) === g, A_ = (V.projeler||[]).flatMap(p => p.adimlar||[]);
  const bitti = A_.filter(a => a.yapildi && bu(a.yapildi_tarih || a.tarih)), kanit = bitti.filter(a => a.kanit).length;
  const karar = A_.filter(a => a.cevap && bu(a.cevap_tarih)).length, notlar = (V.projeler||[]).flatMap(p => p.notlar||[]).filter(n => n.yazan==='sen' && bu(n.tarih)).length;
  const kartlar = (V.projeler||[]).flatMap(p => (p.kart_ozet||{}).kabul_tarih||[]).filter(bu).length;  // Y16: an accepted card is what closed today too
  const ic = bitti.length || karar || notlar || kartlar
    ? `<ul class="makbuz-liste">${kartlar?`<li>${T('mk_kart', kartlar)}</li>`:''}<li>${T('mk_adim', bitti.length)}${bitti.length?` · ${T('mk_kanit', kanit)}`:''}</li><li>${T('mk_karar', karar)}</li><li>${T('mk_not', notlar)}</li></ul>`
    : `<p class="soluk" style="margin:6px 0 0">${T('mk_bos')}</p>`;
  return `<div class="makbuz-ic" aria-label="${esc(T('mk_bas'))}"><div class="blok-bas"><span class="b-kucuk">${T('mk_bas')}</span><span class="etiket">${guzelTarih(g)}</span></div>${ic}</div>`;
}
/* Tur 3 right panel (B): the strongest Radar find not yet acted on. The team is the left menu strip; active projects stay in the fold */
function radarFikir(){
  const x = ((V.radar_onemli||{}).liste||[]).find(r => !r.akibet); if(!x) return '';
  return `<div class="b-kucuk">${T('radarFikir')}</div><p style="margin:6px 0 0">${esc(kisalt(x.baslik, 90))}</p>${x.neden ? `<p class="soluk" style="margin:4px 0 0">${esc(kisalt(x.neden, 120))}</p>` : ''}<div class="dugmeler"><button class="metin-dug" data-git="radar">${T('radaraGit')} →</button></div>`;
}
function gunKaydi(){ return `<p class="gun-kaydi soluk">${T('gk_on')} <button class="metin-dug alti-cizili" data-altsekme="gun">${T('gk_ad')}</button></p>`; }
function ozet(){
  const cev = ajanCevaplari().slice(0,5), ak = (V.projeler||[]).filter(p=>['yapiliyor','sirada'].includes(p.durum)).slice(0,6), d = new Date();
  const karar = siraSendeKart();  // the shared header first, then the main column and the right panel (Tur 3 §3.4)
  return siraSendeKart.bas + sayfaGovde(`
  ${karar}
  ${gunKaydi()}
  <details class="sakin-liste bugun-daha"><summary class="etiket">${T('gk_daha', AD())}</summary>
  ${typeof kapanisKart==='function' ? kapanisKart() : ''}
  ${typeof anlikKart==='function' ? anlikKart() : ''}
  <div class="iki">
    <section class="blok"><div class="blok-bas"><h2 class="b-orta">${esc(T('ajanSon', AD()))}</h2><button class="cip" data-ac="sef">${esc(T('yaz', AD()))}</button></div>
      ${cev.length ? `<div class="liste">${cev.map(y=>`<div class="satir tek"><div><div class="etiket">${saatTarih(y.tarih)}</div><div class="alt" style="color:var(--kemik2);font-size:var(--t-4);margin-top:6px">${esc(kisalt(y.metin,240))}</div></div></div>`).join('')}</div>` : `<div class="bos">${T('ajanYok')}</div>`}
    </section>
    <section class="blok">${saglikKart()}${yakalaKart()}</section>
  </div>
  <section class="harita uc-kolon">
    ${[['h_radar','h_radar_p','radar'],['h_beyin','h_beyin_p','bilgi'],['h_ajan','h_ajan_p','']].map(([a,p])=>`<div><div class="b-kucuk">${esc(T(a, AD()))}</div><p>${T(p)}</p></div>`).join('')}
  </section>
  <section class="blok"><div class="blok-bas"><h2 class="b-orta">${T('aktifProjeler')}</h2><button class="cip" data-git="projeler">${T('tumu')} →</button></div>
    <div class="izgara">${ak.map(projeKucuk).join('')}</div></section></details>`, [makbuz(), radarFikir(), window.xMasaBugun ? xMasaBugun() : ''].filter(Boolean));
}
/* WHAT HAPPENED / DID NOT HAPPEN TODAY (Fable #5, the same measure as gunluk_denetim.py) */
function gun(){
  const t = bugunStr(), bugunMu_ = x => String(x||'').startsWith(t), P = V.projeler||[];
  const projeAd = ad => { const p = P.find(p=>(p.raporlar||[]).some(r=>String(r).includes(ad))); return p ? p.ad.slice(0,40) : ''; };
  const rap = (V.raporlar||[]).filter(r => (Date.now()/1000 - r.degisti) < 86400);
  const oneri = (V.oneriler||[]).filter(o => bugunMu_(o.tarih));
  const ic = (V.icerik||[]).filter(x => bugunMu_(x.tarih) && x.tur!=='kendi'), pay = (V.icerik||[]).filter(x => bugunMu_(x.paylasim_tarih));
  const iyi = (V.temizlik||[]).filter(x => x.durum==='yapildi' && bugunMu_(x.yapildi_tarih));
  const notlar = [], rutin = [], tumNot = [], RUTIN = /^(Sabah düzeni|Öğle derin|Sabah duzeni|Ogle derin|İçerik Masası|Kâhya|Gün sonu)/i;
  P.forEach(p => (p.notlar||[]).forEach(n => { if((n.yazan==='claude' || String(n.yazan||'').startsWith('ajan')) && bugunMu_(n.tarih)){ tumNot.push(n.metin||''); (RUTIN.test(n.metin||'') ? rutin : notlar).push({p:p.ad, m:n.metin}); } }));
  const lonca = (V.lonca||[]).flatMap(z => (z.kaynaklar||[]).filter(k=>k.eklendi===t).map(k=>({z:z.ad, k:k.baslik})));
  const OTO = /^(denetim-|x-gunsonu-|\d{4}-\d\d-\d\d(-puan2|-elle-\d+)?\.md$)/;
  const gunEs = r => { const d = new Date(r.degisti*1000); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0') === t; };
  const notluMu = ad => { const k = ad.replace(/\.md$/,''); return tumNot.some(m => m.includes(k)); };
  const islenmemis = rap.filter(r => gunEs(r) && !OTO.test(r.ad) && !projeAd(r.ad) && !notluMu(r.ad));
  const dt_ = V.denetim||{}, kir = (dt_.kirmizi||[]).filter(k => !/^Kopuk halka/.test(k.parca));
  const yapilmadi = [...kir.map(k=>`<div class="sol-cizgi kir-c"><b>${esc(k.parca)}</b> <span class="soluk">${esc(kisalt(String(k.kanit||''),90))}</span></div>`),
    ...islenmemis.map(r=>`<div class="sol-cizgi kir-c"><b>${T('raporIslenmedi')}</b> ${esc(kisalt((r.baslik||r.ad),70))}</div>`)];
  const li = l => l.length ? l.join('') : `<div class="soluk" style="font-size:var(--t-3)">${T('bugunYok')}</div>`;
  const blok = (bas, n, ic_, g, ag) => `<div class="panel"><div class="ust-sira"><div class="b-kucuk">${bas} <span class="kir">${n}</span></div>${g?`<button class="cip kucuk" data-git="${g}"${ag?` data-altgit="${ag}"`:''}>${T('ac')} →</button>`:''}</div><div style="margin-top:10px;font-size:var(--t-4)">${ic_}</div></div>`;
  const s = x => `<div class="sol-cizgi">${x}</div>`;
  return `<div class="blok-bas"><div><h2 class="b-orta">${T('gunBas')}</h2><div class="etiket" style="margin-top:6px">${T('gunAlt')}</div></div></div>
    <div class="${yapilmadi.length?'uyari-kutu':'not-kutu'}" style="margin-bottom:20px"><div class="ust-sira"><b>${T('yapilmadi')} · ${yapilmadi.length}</b>${dt_.ad?`<button class="cip kucuk" data-git="bilgi" data-altgit="raporlar" data-rapor="${esc(dt_.ad)}">${T('denetim')} (${guzelTarih(dt_.tarih)}) →</button>`:`<span class="etiket">${T('denetimYok')}</span>`}</div>
      <div style="margin-top:8px">${yapilmadi.length?yapilmadi.slice(0,12).join(''):T('kirmiziYok')}</div></div>
    <div class="iki" style="gap:16px">
      ${blok(T('raporGelen'), rap.length, li(rap.slice(0,8).map(r=>{const pa=projeAd(r.ad); return s(`${esc(kisalt((r.baslik||r.ad),80))} <span class="soluk">→ ${pa?esc(pa):OTO.test(r.ad)?T('otomatik'):notluMu(r.ad)?T('notVar'):gunEs(r)?`<b class="kir">${T('islenmedi')}</b>`:T('dunden')}</span>`);})), 'bilgi', 'raporlar')}
      ${blok(T('yeniOneri'), oneri.length, li(oneri.map(o=>s(`${esc(o.baslik)} <span class="soluk">(${esc(o.durum)})</span>`))), 'projeler', 'oneriler')}
      ${blok(T('icerikB'), ic.length+' · '+pay.length, li([...ic.map(x=>s(`${esc(kisalt((x.metin||'').split('\n')[0],70))} <span class="soluk">(${esc(x.durum)})</span>`)), ...pay.filter(x=>!ic.includes(x)).map(x=>s(`✓ ${esc(kisalt((x.metin||'').split('\n')[0],60))}`))]), 'icerik')}
      ${blok(T('iyilestirme'), iyi.length, li(iyi.slice(0,8).map(x=>s(esc(kisalt(String(x.aciklama||x.yapildi_not||(x.eylem||'')+' '+(x.hedef||'')),100))))), 'bilgi', 'temizlik')}
      ${blok(T('projeNot'), notlar.length, li(notlar.slice(-8).reverse().map(n=>s(`<b>${esc(kisalt(n.p,30))}:</b> ${esc(kisalt(String(n.m),110))}`))), 'projeler')}
      ${blok(T('loncaYeni'), lonca.length, li(lonca.slice(0,6).map(x=>s(`${esc(kisalt(x.z,24))}: ${esc(kisalt(x.k,70))}`))), 'kurallar')}
    </div>
    ${rutin.length?`<details class="panel ic" style="margin-top:16px"><summary class="etiket">${T('rutinNot', rutin.length)}</summary>${rutin.slice().reverse().map(n=>`<div class="soluk sol-cizgi" style="font-size:var(--t-3)">${esc(kisalt(String(n.m),260))}</div>`).join('')}</details>`:''}`;
}
/* WHAT CHANGED (veri/degisiklikler.jsonl · who/what/why) */
let degF = 'hepsi';
function degisti(){
  const L = V.degisiklikler||[], sen = r => String(r.kim).startsWith('sen'), onemli = r => r.ne!=='adım bitti' && r.ne!=='adım eklendi';
  const sec = L.filter(r => degF==='hepsi' || (degF==='sen' ? sen(r) : degF==='onemli' ? onemli(r) : !sen(r)));
  const cumle = r => { const ad = `<b>${esc(kisalt((r.ad||r.id||''),60))}</b>`;
    if(r.ne==='eklendi') return `${r.liste==='oneriler'?T('yeniOneriK'):T('yeniProje')}: ${ad} <span class="soluk">(${esc(r.yeni)})</span>`;
    if(r.ne==='durum') return `${ad}: ${esc(r.eski)} → <b>${esc(r.yeni)}</b>`;
    if(r.ne==='sira') return `${ad}: ${T('siraK')} ${esc(r.eski||'-')} → <b>${esc(r.yeni)}</b>`;
    if(r.ne==='oncelik') return `${ad}: ${T('oncelikK')} ${esc(r.eski||'—')} → <b>${esc(r.yeni||'—')}</b>`;
    if(r.ne==='asama') return `${ad}: ${T('asamaK')} ${esc(r.eski)} → ${esc(r.yeni)}`;
    if(r.ne==='ad/amaç değişti') return `${T('adAmac')}: ${esc(kisalt(String(r.eski),40))} → ${ad}`;
    return `${ad}: ${esc(r.ne)} · <span class="soluk">${esc(kisalt(String(r.yeni||r.eski||''),100))}</span>`; };
  const renk = r => r.ne==='durum' && /durduruldu|arşiv|reddedildi|tutmadı/.test(r.yeni) ? 'kir-c' : ['durum','eklendi','sira','oncelik'].includes(r.ne) ? 'sari-c' : '';
  return `<div class="blok-bas"><h2 class="b-orta">${T('degisti')}</h2><span class="etiket">${T('degistiAlt', L.length)}</span></div>
    <div class="filtre">${['hepsi','onemli','sen','claude'].map(k=>`<button class="cip ${degF===k?'on':''}" data-degf="${k}">${T('df_'+k)}</button>`).join('')}</div>
    ${sec.length?`<div class="liste">${sec.slice(0,120).map(r=>`<div class="satir iki"><div><div class="sol-cizgi ${renk(r)}" style="margin:0"><span class="etiket">${saatTarih(r.zaman)}</span> ${sen(r)?kimEt('sen'):`<span class="kim ajan">${esc(String(r.kim).replace(/^claude · /,'').slice(0,30)||AD())}</span>`}<div style="margin-top:4px">${cumle(r)}</div>${r.neden?`<div class="alt">${T('neden')}: ${esc(kisalt(String(r.neden),180))}</div>`:''}</div></div><span></span></div>`).join('')}</div>`:`<div class="bos">${T('filtredeYok')}</div>`}`;
}
function saglikKart(){
  return `<div class="panel"><div class="b-kucuk">${T('saglik')}</div><div style="font-size:var(--t-5);margin-top:8px;color:var(--kemik2)">${esc((V.doktor||{}).ozet||T('doktorYok'))}</div><div class="dugmeler"><button class="cip kucuk" data-git="bilgi" data-altgit="temizlik">${T('temizligeBak')}</button></div></div>`;
}
function yakalaKart(){
  const bek = (V.inbox||[]).filter(x=>x.durum==='bekliyor').length;
  return `<div class="panel"><div class="b-kucuk">${T('yakala')}</div><div class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('yakalaAlt')} ${bek?`<b>${T('yakalaSira', bek)}</b>`:''}</div>
    <div class="mini-form"><input id="yakala-metin" placeholder="${esc(T('yakalaPh'))}" aria-label="capture"><button class="dug ikinci kucuk" data-yakala="1">${T('yakalaDug')}</button></div></div>`;
}
/* THE ASSISTANT NOW (durum.py "simdi" + pulse) + WATCH */
let izSuz = 'hepsi';
function sistem(){
  const du = V.durum||{}, sm = du.simdi||{}, so = V.sorunlar||{}, nb = V.nabiz||[];
  const eski = sm.metin && !(sm.basladi && Date.now() - new Date(sm.basladi) < 2*36e5);  // S-H1: an old status is not "working now"
  const aktif = (V.projeler||[]).filter(p=>p.durum==='yapiliyor'), sira = (V.projeler||[]).filter(p=>p.durum==='sirada');
  const b = V.bekci||{}, cl = (b.hatirlatmalar||[]).filter(h=>h.kim!=='sen'), Sx = b.sorunlar||[], O = b.oneriler||[], ko = V.koordinator||{};
  return `<div class="panel">
    <div class="ust-sira"><div class="b-kucuk">${esc(T(eski?'sonDurum':'simdi', AD()))}</div><span class="etiket">${sm.basladi?once(sm.basladi):''}</span></div>
    <div style="font-size:var(--t-6);line-height:1.35;margin:10px 0 4px">${sm.metin?esc(sm.metin)+(eski?` <span class="soluk" style="font-size:var(--t-4)">· ${T('eskiDurum')}</span>`:''):esc(T('bosta', AD()))} ${sm.proje?`<button class="cip kucuk" data-projegit="${esc(sm.proje)}">${T('projeyeGit')} →</button>`:''}</div>
    ${(V.takili||[]).length?`<div class="sol-cizgi kir-c"><b>${T('yarimKalan', V.takili.length)}</b> ${V.takili.slice(0,6).map(x=>`<button class="cip kucuk" data-projegit="${esc(x.id)}" style="margin:3px">${esc(kisalt(x.ad,32))} · ${x.saat} ${T('saat')} · ${x.kim==='sen'?T('siraSende2'):T('siraAjanda', AD())}</button>`).join('')}</div>`:''}
    <div style="margin-top:8px;font-size:var(--t-4)">${nb.length?`<b class="kir">${T('nabizKotu', nb.length)}</b> · ${nb.slice(0,5).map(x=>esc(x.ad)).join(' · ')}`:`<span class="an">${T('nabizIyi')}</span>`}</div>
  </div>
  <div class="sutunlar" style="margin-top:16px">
    <div class="panel"><div class="b-kucuk">${T('calisan', aktif.length)}${sira.length?` <span class="etiket">· ${T('sirada', sira.length)}</span>`:''}</div>
      ${aktif.map(p=>{ const a=(p.adimlar||[]).find(a=>!a.yapildi); return `<button class="satir iki" style="width:100%;text-align:left;border:0;padding:10px 0" data-projegit="${esc(p.id)}"><div><div class="baslik">${esc(kisalt(p.ad,70))}</div><div class="alt">${a?(a.kim==='sen'?`<b class="kir">${T('siraSende2')}:</b> `:esc(T('siraAjanda', AD()))+': ')+esc(kisalt(soruMetni(a.metin),90)):'—'}</div></div><span>→</span></button>`; }).join('')||`<div class="soluk">${T('yok')}</div>`}
      ${sira.length?`<div class="etiket" style="margin-top:10px">${T('siradaIs')}</div><div class="soluk" style="font-size:var(--t-3)">${sira.map(p=>esc(kisalt(p.ad,34))).join(' · ')}</div>`:''}</div>
    <div class="panel"><div class="b-kucuk">${esc(T('ajanYapacak', AD()))} · ${cl.length}</div>
      ${cl.map(h=>`<div class="sol-cizgi" style="font-size:var(--t-3)">${esc(h.metin)}</div>`).join('')||`<div class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('hatirlatmaYok')}</div>`}</div>
  </div>
  ${(so.engeller||[]).length?`<div class="panel"><div class="b-kucuk">${T('takildigimiz')} · ${so.engeller.length}</div><div class="akan">${so.engeller.map(e=>`<div class="sol-cizgi kir-c" style="font-size:var(--t-3)">${esc(e.engel)}<div class="soluk" style="font-size:var(--t-2)">${esc(e.durum)}</div></div>`).join('')}</div></div>`:''}
  ${(so.olmayanlar||[]).length||Sx.length||O.length?`<details class="panel" style="margin-top:16px"><summary class="b-kucuk">${T('olmayanlar', (so.olmayanlar||[]).length)} · ${T('bekciSorun', Sx.length)} · ${T('panoOneri', O.length)}</summary>
    ${(so.olmayanlar||[]).map(o=>`<div class="sol-cizgi" style="font-size:var(--t-3)">✕ <b>${esc(o.ad)}</b> <span class="soluk">${esc(o.neden)}</span></div>`).join('')}
    ${Sx.map(x=>`<div class="sol-cizgi sari-c soluk" style="font-size:var(--t-3)">${esc(x)}</div>`).join('')}
    ${O.map(x=>`<div class="sol-cizgi an-c" style="font-size:var(--t-3)">${esc(x)}</div>`).join('')}</details>`:''}
  <div class="etiket" style="margin-top:12px">${T('koordinator')}: ${T('sonBakis')} ${ko.son_bakis?saatTarih(ko.son_bakis):'—'} · ${T('uyandirma')} ${ko.bugun_uyandirma||0}${ko.kota?' · '+esc(ko.kota):''} · ${T('bekci')} ${b.tarih?saatTarih(b.tarih):''}</div>
  <div class="iki" style="margin-top:24px;gap:16px"><div>${saglikKart()}</div><div>${yakalaKart()}</div></div>
  ${nobetci()}`;
}
/* 21 Oct: the event kind column in human words; the internal id (sahip_karar...) on the line below, only in founder mode; never broken mid-word */
const olayHucre = t => `<b>${esc((T('olay')||{})[t] || String(t).replace(/_/g,' '))}</b><code class="olay-kimlik ic">${esc(t)}</code>`;
function nobetci(){
  if (!V.kural || !Object.keys(V.kural).length) return '';  // the watch exists only in the full install (not in the product package)
  const K = V.kural||{}, TT = K.turler||{}, N = V.nobetci||{}, E =K.eylemler||['usta_uyandir','ucuz_cevap','kalfa_kutu','sadece_kaydet','yok_say'], say = N.bugun||{};
  const ead = e => T('e_'+e) !== 'e_'+e ? T('e_'+e) : e;
  const secim = (tur, alan) => `<select data-kural="${esc(tur)}" data-alan="${alan}" aria-label="${alan}">${E.map(e=>`<option value="${e}" ${TT[tur][alan]===e?'selected':''}>${esc(ead(e))}</option>`).join('')}</select>`;
  const izT = [...new Set((V.karar_izi||[]).map(r=>r.tur))];
  const izL = (V.karar_izi||[]).slice().reverse().filter(r => izSuz==='hepsi' || r.eylem===izSuz || r.tur===izSuz);
  return `<section class="panel" style="margin-top:24px">
    <div class="ust-sira"><div><div class="b-orta">${T('nobetci')}</div><div class="etiket" style="margin-top:4px">${T('nobetciAlt')}</div></div>
      <span class="etiket">${T('bugunKarar', N.bugun_toplam||0)}${Object.keys(say).length?': '+Object.entries(say).map(([k,v])=>`${esc(ead(k).split(' ')[0])} ${v}`).join(' · '):''}${N.bilinmeyen?` · <b class="kir">${T('bilinmeyen')} ${N.bilinmeyen}</b>`:''}</span></div>
    <div class="${N.kapali||N.kalkan?'uyari-kutu':'not-kutu'}" style="margin-top:14px"><div class="ust-sira"><div><b>${T('kalkan')}: ${N.kapali?T('kapaliKip'):N.kalkan?T('kalkanAcik'):T('kalkanKapali')}</b> <span class="soluk">${esc(N.kalkan_neden||'')}</span><div class="soluk" style="font-size:var(--t-3);margin-top:4px">${T('kalkanAlt')}</div></div>
      <button class="dug ikinci kucuk" data-kalkan="${N.kalkan?'0':'1'}">${N.kalkan?T('kalkanKapat'):T('kalkanAc')}</button></div></div>
    <details style="margin-top:16px" open><summary class="b-kucuk">${T('kuralTablo')} <span class="etiket">· ${T('kuralAlt')}</span></summary>
      <div class="tablo" style="margin-top:10px"><table><tr><th>${T('olayTur')}</th><th>${T('neDemek')}</th><th>${T('eylem')}</th><th>${T('kalkanAcikken')}</th><th>${T('uyanamazsa')}</th><th>${T('cv_bas')}</th></tr>
      ${Object.keys(TT).map(t=>`<tr><td class="olay-hucre">${olayHucre(t)}${TT[t].oncelik==='hemen'?`<div class="etiket risk">${T('hemenEt')}</div>`:''}</td><td class="soluk">${esc(TT[t].aciklama||'')}<div class="etiket">${T('tavan')}: ${esc(TT[t].tavan||'-')}</div></td><td>${secim(t,'eylem')}</td><td>${secim(t,'kalkan_eylem')}</td><td>${secim(t,'engel_eylem')}</td><td>${typeof cevaplayanSecim==='function'?cevaplayanSecim(t):''}</td></tr>`).join('')}</table></div></details>
    <details style="margin-top:16px"><summary class="b-kucuk">${T('kararIzi')} <span class="etiket">· ${T('kararIziAlt')}</span></summary>
      <div class="filtre" style="margin-top:10px"><select data-izsuz aria-label="filter"><option value="hepsi">${T('hepsi')}</option>${E.map(e=>`<option value="${e}" ${izSuz===e?'selected':''}>${esc(ead(e))}</option>`).join('')}${izT.map(t=>`<option value="${esc(t)}" ${izSuz===t?'selected':''}>${esc(t)}</option>`).join('')}</select></div>
      ${izL.length?`<div class="tablo"><table><tr><th>${T('saatK')}</th><th>${T('olayTur')}</th><th>${T('eylem')}</th><th>${T('model')}</th><th>${T('sonucK')}</th></tr>${izL.map(r=>`<tr title="${esc(r.neden||'')}"><td style="white-space:nowrap">${saatTarih(r.zaman)}</td><td class="olay-hucre">${olayHucre(r.tur)}${r.kalkan?` <span class="cip kucuk durgun">${T('kalkanEt')}</span>`:''}</td><td class="${r.eylem==='usta_uyandir'?'kir':''}">${esc(ead(r.eylem))}</td><td>${esc(r.model||'—')}${r.sure?` <span class="soluk">${r.sure}s</span>`:''}</td><td>${esc(kisalt(String(r.sonuc||''),90))}<div class="soluk" style="font-size:var(--t-2)">${esc(kisalt(String(r.ozet||''),90))}</div></td></tr>`).join('')}</table></div>`:`<div class="bos">${T('izYok')}</div>`}</details>
  </section>`;
}

/* 20 Oct · CLOSING CARDS (owner: "nobody asks: we found it, what do we do, here is what we have, do you want better, shall we set up a workflow")
   Data: pano/veri/kapanis.json (STUDYO/araclar/kapanis.py; the noon deep routine renews it every day, a card is never deleted). A choice -> a "CLOSING DECISION" note on the project (writer: you, /api/not) -> the agent reads and applies it. */
sozlukEkle({
en:{ kp_bas:'Where each project stands', kp_alt:'what we have · what is missing · your options · my suggestion', kp_el:'We have', kp_eks:'Missing / wrong', kp_oneri:'My suggestion', kp_uyari:'Warning',
  kp_daha_iyisi:'Do it better', kp_is_akisi:'Turn into a workflow', kp_durdur:'Stop', kp_secildi:t=>`you chose: ${t} · waiting`, kp_uygulandi:t=>`applied: ${t}`, kp_gitti:'Sent: the agent will apply it.', kp_kanit:'evidence' },
tr:{ kp_bas:'Projeler: elimizde ne var', kp_alt:'elimizde ne var · ne eksik · seçeneklerin · önerim', kp_el:'Elimizde', kp_eks:'Eksik / yanlış', kp_oneri:'Önerim', kp_uyari:'Uyarı',
  kp_daha_iyisi:'Daha iyisi', kp_is_akisi:'İş akışına çevir', kp_durdur:'Durdur', kp_secildi:t=>`seçimin: ${t} · uygulanacak`, kp_uygulandi:t=>`uygulandı: ${t}`, kp_gitti:'Gönderildi: ajan okuyup uygulayacak.', kp_kanit:'sonuç' }
});
function kapanisSecim(pid){
  /* your last choice: the "CLOSING DECISION" note on the project · when applied, in the card's choices list (STUDYO/araclar/kapanis.py isle) */
  const p = (V.projeler||[]).find(x=>x.id===pid), k = ((V.kapanis||{}).kartlar||{})[pid]||{};
  const n = ((p||{}).notlar||[]).filter(n=>n.yazan==='sen' && /^KAPANIŞ KARARI/.test(n.metin||'')).pop();
  if(!n) return null;
  const u = (k.secimler||[]).find(s=>s.not_tarihi===n.tarih);
  return {ad:(n.metin.match(/→ ([^:]+):/)||[])[1] || '', uygulandi:!!u, ne:u?u.ne:''};
}
function kapanisKart(){
  const K = (V.kapanis||{}).kartlar||{}, P = V.projeler||[];
  const L = Object.entries(K).filter(([id])=>P.some(p=>p.id===id && !['arsiv','tutmadi','tuttu'].includes(p.durum)));
  if(!L.length) return '';
  return `<section class="blok"><div class="blok-bas"><h2 class="b-orta">${T('kp_bas')} <span class="kir">${L.length}</span></h2><span class="etiket">${T('kp_alt')} · ${guzelTarih(String((V.kapanis||{}).tarih||'').slice(0,10))}</span></div>
    <div class="izgara">${L.map(([id,k])=>{ const p = P.find(x=>x.id===id)||{}, sec = kapanisSecim(id);
      return `<article class="kart" data-kapanis="${esc(id)}">
        <div class="ust-sira"><span class="etiket">${esc(p.durum||'')}</span>${sec?`<span class="cip kucuk durgun ${sec.uygulandi?'an-c':'sari-c'}" title="${esc(sec.ne)}">${esc(sec.uygulandi?T('kp_uygulandi', sec.ad):T('kp_secildi', sec.ad))}</span>`:''}</div>
        <h3 style="font-size:var(--t-5)">${esc(kisalt(k.ad||p.ad,80))}</h3>
        <div style="font-size:var(--t-3)"><b>${T('kp_el')}:</b> ${esc(k.elimizde)}</div>
        <div style="font-size:var(--t-3);margin-top:6px"><b>${T('kp_eks')}:</b> ${esc(k.eksik)}</div>
        ${k.uyari?`<div class="sol-cizgi kir-c" style="font-size:var(--t-3);margin-top:8px"><b>${T('kp_uyari')}:</b> ${esc(k.uyari)}</div>`:''}
        <div class="sol-cizgi an-c" style="font-size:var(--t-3);margin-top:8px">${esc(k.oneri)}</div>
        <div style="margin-top:8px">${(k.secenekler||[]).map(o=>`<div style="display:flex;gap:8px;align-items:flex-start;margin-top:6px"><button class="cip kucuk" style="flex:none" data-kpsec="${esc(id)}" data-kptur="${esc(o.tur)}">${T('kp_'+o.tur)}</button><span class="soluk" style="font-size:var(--t-3)">${esc(o.metin)}</span></div>`).join('')}</div>
        <div class="alt-sira"><button class="cip kucuk" data-projegit="${esc(id)}">${T('ac')} →</button><span class="etiket ic" title="${esc((k.kanit||[]).join(' · '))}">${T('kp_kanit')}: ${(k.kanit||[]).length}</span></div>
      </article>`; }).join('')}</div></section>`;
}

BOLUM.bugun = {
  alt: [['ozet','bg_ozet'],['gun','bg_gun'],['degisti','bg_degisti'],['sistem','bg_sistem']],
  ic: ['degisti','sistem'],   // 21 Oct: raw record and diagnosis; only in founder mode
  rozet: () => bugunSayi(),
  sayac: k => k==='ozet' ? bugunSayi() : k==='gun' ? (((V.denetim||{}).kirmizi||[]).length) : 0,
  ciz(a){ const g = {gun, degisti, sistem}[a]; return g ? bolumBas('bugun') + g() : ozet(); },  // The summary draws its own header (the decisions)
  async tikla(e, t){
    if(t.dataset.gozdenAc){ await gozdenYukle(); return tazele(true); }
    if(t.dataset.gozdenKapat){ GOZDEN = null; return tazele(true); }
    if(t.dataset.gozdenTek) return gozdenKabul([t.dataset.gozdenTek], !!t.dataset.gerekceli);
    if(t.dataset.gozdenHepsi){ const L = gozdenSecili(); return gozdenKabul(L.map(x => x.work_id), L.some(x => x.needs_reason)); }
    if(t.dataset.sorusec){ if(await kaydet('sorular', t.dataset.sorusec, {cevap:t.dataset.secenek, cevap_tarih:bugunStr(), durum:'cevaplandi'})){ tost(T('kaydedildi')); await tazele(true); } return; }
    if(t.dataset.projegit){ if(window.tuvalAc) return window.tuvalAc(t.dataset.projegit); window.projeOdak = t.dataset.projegit; return git('projeler', 'projeler'); }  // bug hunt: the open button goes to that project canvas, not an empty Inbox
    if(t.dataset.kpsec){
      const k = ((V.kapanis||{}).kartlar||{})[t.dataset.kpsec]||{}, o = (k.secenekler||[]).find(x=>x.tur===t.dataset.kptur)||{};
      try{ await post('/api/not', {liste:'projeler', id:t.dataset.kpsec, metin:`KAPANIŞ KARARI → ${T('kp_'+t.dataset.kptur)}: ${o.metin||''}`}); tost(T('kp_gitti')); await tazele(true); }catch(_){ tost(T('hata')); }
      return;
    }
    if(t.dataset.correction){
      t.disabled = true;
      try{ await post('/api/v2/card/correction', {id:t.dataset.correction, secim:t.dataset.secim}); await tazele(true); tost(T('kaydedildi')); }
      catch(err){ t.disabled = false; tost(err && err.message ? err.message : T('hata')); }
      return;
    }
    if(t.dataset.takildi){
      t.disabled = true;
      try{ await post('/api/v2/card/stuck', {id:t.dataset.takildi, secim:t.dataset.secim}); await tazele(true); tost(T('kaydedildi')); }
      catch(err){ t.disabled = false; tost(err && err.message ? err.message : T('hata')); }
      return;
    }
    if(t.dataset.hizlionay){
      /* the SAME endpoint as the button pressed when the card is opened: approval card -> /api/v2/approval, work proposal -> /api/oneri */
      t.disabled = true;
      try{ const r = t.dataset.hizlitur==='onay' ? await post('/api/v2/approval', {id:t.dataset.hizlionay, karar:'onayla', not:'', ...(t.dataset.cikar ? {cikar:t.dataset.cikar} : {})})
          : await post('/api/oneri', {id:t.dataset.hizlionay, karar:'onayla', not:''});
        await tazele(true);
        // bug hunt Y3: say what happened (an approved job became a project); "the agent will see it" only when one reads
        const p = r && r.proje && (V.projeler||[]).find(x => x.id === r.proje);
        if(p && window.tostAc) window.tostAc(T('onaylandiProje', kisalt(p.ad || '', 40)), T('projeyiAc'), () => window.tuvalAc ? window.tuvalAc(p.id) : git('projeler', 'projeler'));
        else tost(T(V.ajan_okuyan===false ? 'onaylandiYalin' : 'onaylandiTost')); }
      catch(err){ t.disabled = false; tost(err && err.message && err.message.length > 3 && !/^\d+$/.test(err.message) ? err.message : T('hata')); }
      return;
    }
    if(t.dataset.sonra){ const L = sonraListe(); if(!L.includes(t.dataset.sonra)) L.push(t.dataset.sonra); yerel.koy('pano2-sonra', JSON.stringify({gun:bugunStr(), L})); tost(T('sonraTost')); return ciz(); }
    if(t.dataset.depoara){ window.depoAra = t.dataset.depoara; }
    if(t.dataset.rapor){ window.raporSecili = t.dataset.rapor; }
    if(t.dataset.degf){ degF = t.dataset.degf; return ciz(); }
    if(t.dataset.adimtik){
      const sat = t.closest('.satir'); t.setAttribute('aria-pressed', 'true'); if(sat) sat.classList.add('iyimser-bitti');  // Z-04: done at once, the server confirms after
      try{ const j = await post('/api/adim', {id:t.dataset.proje, adim:t.dataset.adimtik, yapildi:true}); tost(T('yapildiTost')); await tazele(true); }
      catch(_){ t.removeAttribute('aria-pressed'); if(sat) sat.classList.remove('iyimser-bitti'); tost(T('hata')); } return;
    }
    if(t.dataset.yakala){
      const v = ($('#yakala-metin').value||'').trim(); if(!v) return $('#yakala-metin').focus();
      try{ await post('/api/yakala', {metin:v}); tost(T('yakalandi')); await tazele(true); }catch(_){ tost(T('hata')); } return;
    }
    if(t.dataset.kalkan){
      try{ await post('/api/kalkan', {ac: t.dataset.kalkan==='1'}); tost(T('kaydedildi')); await tazele(true); }catch(_){ tost(T('hata')); } return;
    }
  },
  async degisti(e){
    const s = e.target.closest('select[data-kural]');
    if(s){ try{ await post('/api/kural', {tur:s.dataset.kural, alan:s.dataset.alan, deger:s.value}); tost(T('kuralDegisti')+': '+s.dataset.kural); await tazele(true); }catch(err){ tost(T('hata')); } return; }
    const f = e.target.closest('select[data-izsuz]'); if(f){ izSuz = f.value; ciz(); }
  }
};
window.siraSende = siraSende;  // the Projects section can use the same list
})();
