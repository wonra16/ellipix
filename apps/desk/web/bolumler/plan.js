/* DESK 2.0 · PLAN DESK (20 Oct, owner: "something that turns my dream into a prompt; first plan, dream, edit; then the workflow").
   The Content › Plan desk tab. Flow: write the dream (+link, image) -> Plan -> at most 3 multiple-choice questions -> plan card
   (dream · master prompt · style card · edit card · materials list: YOU MAKE / AGENT) -> Fix (note, versions kept) -> Open the work.
   Server (WS-2): /api/v2/plan/{hayal,cevap,duzelt,onayla} + /api/v2/card (cards) + /api/v2/card/log (live log).
   Within 2 s of writing the dream a model-free skeleton plan arrives (6 stages, money and price date, at most 3 questions); with an agent connected it fills the plan.
   The sub-agent runs ONLY on the Plan / Send answers / Fix / Try again buttons; writing a note wakes nobody. Opus · Claude · wonra */
(() => {
const PL = {
 tr:{ sekme:'Plan masası',
   kodAdim:'Kod adımı: masa bunu ajansız, kendisi koşar.', kodCalistir:'Çalıştır', kodTekrar:'Yeniden çalıştır', kodHepsi:'Kod adımlarını çalıştır', kodKabul:'Kabul et',
   kodBitti:(g,n)=>`${n} kod adımı koştu, ${g} tanesi geçti.`, k_gecti:'geçti', k_kaldi:'sorun var', k_girdi:'girdi bekliyor', k_olmadi:'olmadı', kodDosyalar:'Dosyalar',
   k_sirada:'sırada', kodOzetBas:'Kod adımları', kodOzet:(g,n)=>`${g}/${n} geçti`, kodIlerleme:'Kod adımlarının ilerlemesi',
   kodSay:{girdi:n=>`${n} girdi bekliyor`, kaldi:n=>`${n} sorun var`, olmadi:n=>`${n} olmadı`, sirada:n=>`${n} sırada`},
   kodOnizleYok:'Bu dosyanın önizlemesi yok; proje klasöründe açabilirsin.', kodOnizleKes:n=>`… ${n} satır daha`,
   kodAyrinti:n=>`Ayrıntıları göster (${n})`, eskiBas:n=>`Eski teslimler (${n})`, eskiNe:'Yeniden çalıştırma geçmedi, bu yüzden teslim geri alındı. Dosyaları teslim edildiği gibi saklandı.',
   eskiSatir:(t,g)=>`Teslim: ${t} · geri alındı: ${g}`, eskiAc:'Aç', eskiIndir:'İndir', eskiKlasorde:y=>`Proje klasöründe: ${y}`, eskiDosyaYok:'Dosyası saklanamadı (değişmişti).',
   kd:{hazir:'Hazır', calisiyor:'Çalışıyor', takildi:'Takıldı', review_pending:'İncelemede', kabul_bekliyor:'Seni bekliyor', bitti:'Bitti', taslak:'Taslak', arsiv:'Arşivde', devredildi:'Devredildi'},
   eskidi:'Eskidi: kök kayıt bu karttan sonra değişti', eskidiSurum:n=>`kök sürüm ${n}`, guncelSay:'Hâlâ geçerli',
   yapim:'Yapım dosyasını oluştur', yapimDurum:{taslak:'taslak', eksik:'eksik var', tamam:'tamam'},
   citaTopla:'Örnekleri Radar\'la topla', citaToplandi:n=>`${n} örnek eklendi.`, citaToplanamadi:'Radar ölçülü örnek bulamadı; elle ekleyebilirsin.',
   kok:'Kök kayıt', kokIpucu:'Sonraki bütün kartlar bunun üstüne kurulur. Değiştirirsen bağlı kartlar “eskidi” diye işaretlenir.', kokKaydet:'Kökü kaydet', kokOneri:'Kökten gelen öneriler', kokKabul:'Uygula', kokRed:'Reddet',
   kokKaydedildi:n=>n?`Kaydedildi: ${n} kart eskidi olarak işaretlendi.`:'Kaydedildi.', kokBirim:'Bölümler / sahneler', kokEskiyen:n=>`${n} kart eskidi`, kokBirimIpucu:'Ekle, çıkar, sırasını değiştir; kaydedince değişen bölüme bağlı kartlar eskidi olur. Eski sürümler saklanır.', kokBirimAd:n=>`${n}. bölümün adı`, kokYukari:'Yukarı taşı', kokAsagi:'Aşağı taşı', kokCikar:'Çıkar', kokYeniPh:'Yeni bölüm ya da sahne adı', kokEkle:'Ekle', kokDegisti:'Kaydedilmemiş değişiklik var.',
   basSoru:'Nereden başlıyorsun?', bas_fikir_yok:'Fikrim yok', bas_belirsiz:'Fikrim belirsiz', bas_net:'Fikrim net', bas_mevcut:'Mevcut bir iş var', basEtiket:'Başlangıç',
   basIpucu_fikir_yok:'Kutu boş kalabilir: önce kim için yaptığını ve ne hissettireceğini sorarım.', basIpucu_belirsiz:'Aklındakini yaz: net olan parçadan başlar, kalanını sorarım.', basIpucu_net:'Hayalini yaz: doğrudan plana geçerim.', basIpucu_mevcut:'Elindeki işi anlat: baştan başlatmam, üstüne kurarım.',
   basVar:(s,p,d)=>`“${s}” dedin ama masanda ${p} açık plan, proje klasöründe ${d} dosya var. Sıfırdan başlamak yerine onlardan birine devam etmek ister misin? Karar senin.`, basYok:'“Mevcut bir iş var” dedin ama masanda açık plan ya da bu projeye ait dosya bulamadım. İşin başka bir yerdeyse projeye bağla; yoksa “Fikrim net” ile başlamak daha doğru olur.',
   teslimBaslik:'İlk teslim', teslimSira:'Yapım sırası: en riskli önce', teslimItiraz:(n,s)=>`İlk teslimde ${n} madde var; ${s} maddeyi geçen ilk teslim genelde gecikir. Önerim: sondakileri sonraki teslime bırak.`, teslimKes:'Kesilmesini önerdiklerim', teslimKesUygula:'Öneriyi uygula', teslimDevam:'Yine de devam', teslimDevamNot:'Sınırı aşmayı sen seçtin; karar deftere yazıldı.', teslimDuzenle:'Listeyi düzenle (her satır bir madde)', teslimKaydet:'Listeyi kaydet', teslimBos:'Listeye en az bir madde yaz.',
   risk_ucretli:'ücretli bitiş', risk_dis_arac:'dış araç', risk_fiyat_belirsiz:'fiyat belirsiz', risk_model:'model gerekir', risk_yeni_arac:'bizde denenmemiş',
 alt:'Hayalini yaz; ajan önce en çok 3 kısa soru sorar, sonra master prompt, stil kartı, sahne sahne kurgu ve malzeme listesi hazırlar. Her malzemede ya <b>SEN ÜRET</b> (ücretsiz araçta, hazır promptla) ya <b>AJAN</b> (senin ajanın ya da yerel hat) yazar. Hiçbir şey üretilmez, paylaşılmaz, ücret ödenmez.',
   hayalPh:'Hayalini anlat, serbestçe. ör. "Uçan Tesla Roadster nasıl uçuyor, 60 sn; izleyen ağzı açık kalsın"', link:'Link (isteğe bağlı: referans video, haber)', gorsel:'Görsel', planla:'Planla', hayalKisa:'Hayalini biraz daha anlat (en az bir cümle).',
   gitti:'Gönderildi. Sorular 1-2 dk içinde burada.', planGitti:'Gönderildi. Plan 3-10 dk içinde bu kartta.', yok:'Henüz plan yok. Yukarıya ilk hayalini yaz.',
   d_soru_hazirlaniyor:'sorular hazırlanıyor…', d_soru:'sorular seni bekliyor', d_plan_hazirlaniyor:'plan hazırlanıyor (3-10 dk)…', d_hazir:'plan hazır', d_acildi:'iş açıldı', d_hata:'hata', d_arsiv:'arşiv',
   sorular:'Önce kısa sorular', neden:'Neden soruyorum', kendi:'ya da kendi cevabın', cevapGonder:'Cevapları gönder, planı oluştur', bosOk:'Boş bıraktıklarında ajan önerdiği seçeneği kullanır.',
   hayal:'Hayal', his:'His', izle:'Neden izlesin', paylas:'Neden paylaşsın', takip:'Neden takip etsin', kanca:'Kanca cümlesi',
   master:'Master prompt', stil:'Stil kartı', gorselDil:'Görsel dil', referans:'Referanslar', palet:'Palet', isik:'Işık', kamera:'Kamera dili', yasak:'Yasaklar', styleBlok:'STYLE bloğu (her prompta eklenir)',
   karakter:'Karakterler', kurgu:'Kurgu kartı', sure:'Süre', oran:'Oran', kanca2:'İlk 2 saniye', sesMuzik:'Ses ve müzik', kapanis:'Kapanış',
   malzeme:'Malzeme listesi', sen:'SEN ÜRET', ajan:'AJAN', ucretli:'ücretli', ayar:'Ayarlar', beklenen:'Beklenen', dosya:'Dosya adı', maliyet:'Maliyet', negatif:'Kaçınılacaklar', deneme:'Deneme',
   kopyala:'Promptu kopyala', kopyalaMaster:'Master promptu kopyala', kopyalaStil:'STYLE bloğunu kopyala', riskler:'Nerede bozulur', kaynaklar:'Kaynaklar',
   yaptim:'✓ Ürettim', atla:'Atla', geriAl:'Geri al', klasor:'📂 Üretim klasörü', yapildi:'üretildi', atlandi:'atlandı',
   duzeltPh:'Ne değişsin? ör. "daha komik olsun, 30 sn, Tesla yerine kendi uçan arabamız"', duzelt:'Düzelt (yeni sürüm)', isac:'Onayla, işi aç', isacSor:'Plan onaylansın ve iş açılsın mı? Senin üretim adımların Projeler › Sende\'ye düşer; ana ajan kendi malzemelerini (önce 10 sn örnek) ve kurguyu yürütür.',
   arsivle:'Arşivle', tekrar:'Tekrar dene', surum:n=>`sürüm ${n}`, surumler:'Eski sürümler', ajan_bekliyor:'Ajan denetimi bekliyor', ajan_onay:'Ajan onayladı', ajan_duzeltildi:'Ajan düzeltti', ajan_yapilamadi:'Ajan denetimi kurulamadı',
   notlar:'Notların',
   agentReject:'Reddet', agentStop:'Durdur', agentStopped:'Durduruldu.', kaynak:'Kaynak', ilerleme:(a,b)=>`${a}/${b} malzeme üretildi`,
   planlaBuIle:'📝 Bununla plan yap', planlaGitti:'Plan masasına gönderildi: İçerik › Plan masası.',
   iskelet:'İskelet plan', asama:'Aşama', kalem:'Kalem', kim:'Kim yapar', neKadar:'Ne kadar', bitti:'Şu olunca bitti', sen2:'sen', ajan2:'ajan', toplam:'Toplam tahmin',
   dusukGuven:'Bazı fiyatlar düşük güvenli (±%30)', onOlum:'Nerede bozulur, önlemi', ustaBaslik:'Bu işin ustası nasıl yapardı', ustaEnIyi:'En iyisi ne yapardı', ustaHam:'Hangi ham malzemeye iner', ustaYontem:'Yöntem ve araç', ustaKanit:'Doğru olduğunu ne kanıtlar', kontrol:'Son kontrol', kontrolTamam:'tamam', kontrolEksik:n=>`${n} eksik`,
   kartlar:'İş kartları', kilitli:'kilitli: önce ilk kare onayı', gunluk:'Canlı çalışma günlüğü', gunlukYok:'Henüz hareket yok.', ajanPlanliyor:'Bağlı ajanın planı dolduruyor; sen soruları cevaplayabilirsin.',
   hak:'Önce bak', bizUret:'biz üretelim (kendi anahtarınla)', stilKilit:'Stili ve karakteri kilitle', stilKilitli:'stil kilitli',
   onerilen:'Önerilen', iskeletGeldi:ms=>`İskelet plan ${ms} ms içinde hazır.`, onaylandi:n=>`Plan onaylandı: ${n} iş kartı açıldı.`,
   paket:'Uzmanlık paketi', yolHaritasi:'Yol haritası', planRaporu:'Plan raporu', secimin:'Seçimin',
   olcu:'İşe yaradı mı? Neye bakacaksın', olcuIpucu:'Bu yazılmadan plan onaylanmaz. Örnek: “48 saatte 1.000 izlenme, 7 günde 20 kayıt”.',
   olcuZaman:z=>`Ölçüm günleri: ${z}`, olcuGerek:'Önce “İşe yaradı mı?” ölçüsünü yaz; ölçüsüz plan onaylanmaz.',
   bittiDug:'Bitti', hedef:'Hedef', gercek:'Gerçek', bittiMi:'Tuttu mu', iseYaradi:'İşe yaradı mı?', neZaman:'Ne zaman', tuttu:'Tuttu', tutmadi:'Tutmadı', neOldu:'Ne oldu?', neOlduPh:'Tek satır: ör. 1.240 izlenme, 23 gönüllü',
   adres:'Okunacak adres', adresPh:'X gönderi linki (sayıyı kod okur)', hedefSayi:'Hedef sayı', bagla:'Bağla', simdiBak:'Şimdi bak', sonOkuma:'son okuma', okundu:n=>`Okundu: ${n}`, sonucKayit:'Sonuç kaydedildi.', neOlduGerek:'Önce ne olduğunu tek satırla yaz.',
   olcumKartlari:'Ölçüm kartları', projedeAc:'Projede aç', sa:n=>`${n} sa`, gun:n=>`${n} gün`, secenekler:n=>`${n}. sorunun seçenekleri`, sonTarih:'son gün',
   olcuSure:'Ölçüm süreleri', olcuSureIpucu:'Virgülle yaz: saat için “sa”, gün için “g”. Örnek: 48sa, 7g ya da 30g, 90g. Süreler iş teslim edilince başlar.', olcuSureHata:'Süreleri “48sa, 7g” gibi yaz.',
   olcumBekliyor:'teslim bekliyor: süre iş teslim edilince başlar', yayinLink:'Yayın bağlantısı', yayinPh:'https://… (yayımladığın sayfa)', yayinBirak:'Bağlantıyı bırak, ölçümü başlat', yayinGitti:n=>`${n} ölçüm kartının süresi bugün başladı.`,
   gecenSonuc:'Bu projenin son teslimleri (senin yazdığın)', gecenSatir:(y,n)=>n==null?y:`${y}: ${n} izlenme`,
   cita:'Çıta paftası', citaDurum:(g,n)=>`${g}/${n} gerçek örnek`, citaIpucu:'Alanının son dönemdeki en iyi işlerinden örnek ekle: bağlantı, kaynak, tarih ve en az bir gerçek sayı. Plan bu sayı dolmadan onaylanmaz.', citaToplayici:'Toplayıcıyla doldurmak için: python apps/radar/cita_topla.py <paket.json> <klasör> --plan',
   citaLink:'Bağlantı', citaKaynak:'Kaynak (ör. YouTube)', citaTarih:'Tarih', citaOlcu:'Ölçü', citaSayi:'Sayı', citaAraclar:'Kullanılan araçlar (virgülle, isteğe bağlı)', citaEkle:'Örnek ekle', citaEklendi:(g,n)=>`Eklendi: ${g}/${n} gerçek örnek.`, citaRed:'Sayılmadı', citaEksik:'Bağlantı, kaynak, tarih ve sayı gerekli.',
   hazirSoru:'Önce hazır varlıkla çözülebilir mi?', hazirBulundu:(a,l)=>`Hazır bulundu, 0 ₺: ${a} · lisans ${l}`, atif:'Atıf', taslak:'Taslak', bitis:'Bitiş', fiyatYok:'tahmin, güven düşük',
   taslakOnce:'Önce taslak: ücretli bitiş yolu, taslağı beğenene kadar kapalı.', taslakBegendim:'Taslağı beğendim, bitişe geç', denemeSayisi:'Doğrudan bitişle kaç deneme yapardın?',
   para:t=>`${t} ₺`, korundu:t=>`${t} ₺ korundu`, korunanYok:'Korunan tutar hesaplanamadı: yollardan birinin fiyatı tabloda yok (tahmin, güven düşük).',
   varsayim:(n,b,d,t,y)=>`Varsayım: ${n} deneme. Doğrudan bitişle: ${n} × ${b} ₺ = ${d} ₺. Taslak yoluyla: ${n} × ${t} ₺ taslak + 1 bitiş ${b} ₺ = ${y} ₺.`,
   yapimOldu:(d,e)=>`Yapım dosyası hazır (${d}); proje klasöründe teslim/ altında.${e?` Önceki sürüm silinmedi: ${e} altında saklandı.`:''}`,
   productionOpen:'Dosyayı aç',
   productionFolder:'Klasörde göster',
   isAcildi:'İş açıldı. Ajanın kartlarını "Ajana başlat" ile sırayla çalıştır; senin adımların Projeler › Sende\'de.',
   agentHead:n=>`Ajana başlat (${n} kart)`,
   agentQueue:(i,n,b)=>`Ajan çalışıyor: ${i}/${n} · ${b}`,
   agentDone:n=>`Ajan ${n} kartı bitirdi; sonuçlar kartlarda, kabulünü bekliyor.`,
   agentApprove:'Senin onayını bekliyor',
   agentPermit:'İzin ver',
   agentDesk:'Ajan masasını aç',
   barNeeded:(g,n)=>`Önce çıta paftasına gerçek örnek ekle: ${g}/${n}. Plan bu sayı dolmadan onaylanmaz.`,
 },
 en:{ sekme:'Plan desk',
   kodAdim:'Code step: the desk runs this itself, no agent needed.', kodCalistir:'Run', kodTekrar:'Run again', kodHepsi:'Run the code steps', kodKabul:'Accept',
   kodBitti:(g,n)=>`${n} code steps ran, ${g} passed.`, k_gecti:'passed', k_kaldi:'problems found', k_girdi:'waiting for input', k_olmadi:'failed', kodDosyalar:'Files',
   k_sirada:'queued', kodOzetBas:'Code steps', kodOzet:(g,n)=>`${g}/${n} passed`, kodIlerleme:'Code step progress',
   kodSay:{girdi:n=>`${n} waiting for input`, kaldi:n=>`${n} with problems`, olmadi:n=>`${n} failed`, sirada:n=>`${n} queued`},
   kodOnizleYok:'No preview for this file; open it in the project folder.', kodOnizleKes:n=>`… ${n} more lines`,
   kodAyrinti:n=>`Show details (${n})`, eskiBas:n=>`Earlier deliveries (${n})`, eskiNe:'A run again did not pass, so this delivery was taken back. Its files are kept as delivered.',
   eskiSatir:(t,g)=>`Delivered ${t} · taken back ${g}`, eskiAc:'Open', eskiIndir:'Download', eskiKlasorde:y=>`In the project folder: ${y}`, eskiDosyaYok:'Its file could not be kept (it had changed).',
   kd:{hazir:'Ready', calisiyor:'Working', takildi:'Stuck', review_pending:'In review', kabul_bekliyor:'Waiting for you', bitti:'Done', taslak:'Draft', arsiv:'Archived', devredildi:'Handed over'},
   eskidi:'Out of date: the root record changed after this card', eskidiSurum:n=>`root version ${n}`, guncelSay:'Still holds',
   yapim:'Build the production file', yapimOldu:(d,e)=>`Production file ready (${d}); in the project folder under teslim/.${e?` The previous version was not deleted: it is kept under ${e}.`:''}`, productionOpen:'Open the file', productionFolder:'Show in folder', yapimDurum:{taslak:'draft', eksik:'missing parts', tamam:'complete'},
   citaTopla:'Collect examples with Radar', citaToplandi:n=>`${n} examples added.`, citaToplanamadi:'Radar found no measured examples; you can add them by hand.',
   kok:'Root record', kokIpucu:'Every later card is built on this. Change it and the cards built on it are marked “out of date”.', kokKaydet:'Save the root', kokOneri:'Suggestions from the root', kokKabul:'Apply', kokRed:'Decline',
   kokKaydedildi:n=>n?`Saved: ${n} cards marked out of date.`:'Saved.', kokBirim:'Sections / scenes', kokEskiyen:n=>`${n} cards out of date`, kokBirimIpucu:'Add, remove, reorder; on save the cards bound to a changed section are marked out of date. Earlier versions are kept.', kokBirimAd:n=>`Name of section ${n}`, kokYukari:'Move up', kokAsagi:'Move down', kokCikar:'Remove', kokYeniPh:'New section or scene name', kokEkle:'Add', kokDegisti:'There are unsaved changes.',
   basSoru:'Where are you starting from?', bas_fikir_yok:'No idea yet', bas_belirsiz:'A vague idea', bas_net:'A clear idea', bas_mevcut:'Existing work', basEtiket:'Start',
   basIpucu_fikir_yok:'The box can stay empty: I first ask who it is for and how it should feel.', basIpucu_belirsiz:'Write what you have: I start from the clear part and ask the rest.', basIpucu_net:'Write your idea: I go straight to the plan.', basIpucu_mevcut:'Describe the work you have: I build on it, I do not start over.',
   basVar:(s,p,d)=>`You said “${s}”, but the desk has ${p} open plan(s) and the project folder has ${d} file(s). Would you rather continue one of them than start from zero? Your call.`, basYok:'You said “Existing work”, but I found no open plan and no file for this project. If the work lives elsewhere, link it to the project; otherwise “A clear idea” is the better start.',
   teslimBaslik:'First delivery', teslimSira:'Build order: riskiest first', teslimItiraz:(n,s)=>`The first delivery has ${n} items; a first delivery past ${s} items usually runs late. My advice: move the last ones to the next delivery.`, teslimKes:'What I suggest cutting', teslimKesUygula:'Apply the advice', teslimDevam:'Go on anyway', teslimDevamNot:'You chose to go past the limit; the decision is in the ledger.', teslimDuzenle:'Edit the list (one item per line)', teslimKaydet:'Save the list', teslimBos:'Write at least one item.',
   risk_ucretli:'paid finish', risk_dis_arac:'outside tool', risk_fiyat_belirsiz:'price unsure', risk_model:'needs a model', risk_yeni_arac:'not tried here yet',
 alt:'Write your idea; the agent asks up to 3 short questions, then drafts a master prompt, style card, shot-by-shot edit and a materials list. Each material is either <b>YOU MAKE</b> (free tool, ready prompt) or <b>AGENT</b> (your agent or a local pipeline). Nothing is generated, posted or paid.',
   hayalPh:'Describe your idea freely.', link:'Link (optional)', gorsel:'Image', planla:'Plan it', hayalKisa:'Tell a bit more (at least one sentence).',
   gitti:'Sent. Questions appear here in 1-2 min.', planGitti:'Sent. The plan appears on this card in 3-10 min.', yok:'No plans yet. Write your first idea above.',
   d_soru_hazirlaniyor:'preparing questions…', d_soru:'questions waiting', d_plan_hazirlaniyor:'drafting plan (3-10 min)…', d_hazir:'plan ready', d_acildi:'job opened', d_hata:'error', d_arsiv:'archived',
   sorular:'A few short questions', neden:'Why I ask', kendi:'or your own answer', cevapGonder:'Send answers, build the plan', bosOk:'Left blank: the agent uses its suggested option.',
   hayal:'Idea', his:'Feeling', izle:'Why watch', paylas:'Why share', takip:'Why follow', kanca:'Hook line',
   master:'Master prompt', stil:'Style card', gorselDil:'Visual language', referans:'References', palet:'Palette', isik:'Light', kamera:'Camera language', yasak:'Avoid', styleBlok:'STYLE block (appended to every prompt)',
   karakter:'Characters', kurgu:'Edit card', sure:'Length', oran:'Ratio', kanca2:'First 2 seconds', sesMuzik:'Sound and music', kapanis:'Ending',
   malzeme:'Materials', sen:'YOU MAKE', ajan:'AGENT', ucretli:'paid', ayar:'Settings', beklenen:'Expected', dosya:'File name', maliyet:'Cost', negatif:'Avoid', deneme:'Tries',
   kopyala:'Copy prompt', kopyalaMaster:'Copy master prompt', kopyalaStil:'Copy STYLE block', riskler:'Where it breaks', kaynaklar:'Sources',
   yaptim:'✓ Made it', atla:'Skip', geriAl:'Undo', klasor:'📂 Output folder', yapildi:'made', atlandi:'skipped',
   duzeltPh:'What should change?', duzelt:'Revise (new version)', isac:'Approve, open job', isacSor:'Approve the plan and open the job?',
   arsivle:'Archive', tekrar:'Try again', surum:n=>`version ${n}`, surumler:'Older versions', ajan_bekliyor:'Awaiting agent check', ajan_onay:'Agent approved', ajan_duzeltildi:'Agent fixed it', ajan_yapilamadi:'Agent check not queued',
   notlar:'Your notes', isAcildi:'Job opened. Run the agent\'s cards in order with "Start the agent"; your own steps are in Projects › Yours.',
   agentHead:n=>`Start the agent (${n} cards)`, agentQueue:(i,n,b)=>`Agent working: ${i}/${n} · ${b}`, agentDone:n=>`The agent finished ${n} cards; the results are on the cards, waiting for your acceptance.`,
   agentApprove:'Waiting for your approval', agentPermit:'Allow', agentReject:'Deny', agentStop:'Stop', agentStopped:'Stopped.', agentDesk:'Open the agent desk', kaynak:'Source', ilerleme:(a,b)=>`${a}/${b} materials made`,
   planlaBuIle:'📝 Plan with this', planlaGitti:'Sent to the plan desk.',
   iskelet:'Skeleton plan', asama:'Stage', kalem:'Item', kim:'Who', neKadar:'How much', bitti:'Done when', sen2:'you', ajan2:'agent', toplam:'Total estimate',
   dusukGuven:'Some prices are low confidence (±30%)', ustaBaslik:'How a master of this would do it', ustaEnIyi:'What the best would do', ustaHam:'Which raw material', ustaYontem:'Method and tools', ustaKanit:'What proves it is right', onOlum:'Where it breaks, and the precaution', kontrol:'Final check', kontrolTamam:'ok', kontrolEksik:n=>`${n} missing`,
   kartlar:'Work cards', kilitli:'locked: approve the first frame first', gunluk:'Live work log', gunlukYok:'Nothing yet.', ajanPlanliyor:'Your connected agent is filling the plan; you can answer the questions.',
   hak:'Check first', bizUret:'we make it (with your own key)', stilKilit:'Lock style and character', stilKilitli:'style locked',
   onerilen:'Recommended', iskeletGeldi:ms=>`Skeleton plan ready in ${ms} ms.`, onaylandi:n=>`Plan approved: ${n} work cards opened.`,
   paket:'Expertise pack', yolHaritasi:'Road map', planRaporu:'Plan report', secimin:'Your choice',
   hazirSoru:'Can a ready asset do it first?', hazirBulundu:(a,l)=>`Ready asset found, 0 ₺: ${a} · licence ${l}`, atif:'Credit', taslak:'Draft', bitis:'Finish', fiyatYok:'estimate, low confidence',
   taslakOnce:'Draft first: the paid finish route stays closed until you like the draft.', taslakBegendim:'I like the draft, go to finish', denemeSayisi:'How many tries would you make straight on the finish route?',
   para:t=>`${t} ₺`, korundu:t=>`${t} ₺ saved`, korunanYok:'Could not work out the saving: one route has no price in the table (estimate, low confidence).',
   varsayim:(n,b,d,t,y)=>`Assumption: ${n} tries. Straight on the finish route: ${n} × ${b} ₺ = ${d} ₺. With drafts: ${n} × ${t} ₺ draft + 1 finish ${b} ₺ = ${y} ₺.`,
   olcu:'Did it work? What will you look at', olcuIpucu:'The plan cannot be approved without this. Example: “1,000 views in 48 hours, 20 saves in 7 days”.',
   olcuZaman:z=>`Measured after: ${z}`, olcuGerek:'Write the “did it work?” measure first; a plan without one cannot be approved.', barNeeded:(g,n)=>`Add real examples to the quality bar board first: ${g}/${n}. The plan cannot be approved until the count is met.`,
   bittiDug:'Done', hedef:'Target', gercek:'Result', bittiMi:'Worked?', iseYaradi:'Did it work?', neZaman:'When', tuttu:'Worked', tutmadi:'Did not work', neOldu:'What happened?', neOlduPh:'One line, e.g. 1,240 views, 23 volunteers',
   adres:'Address to read', adresPh:'X post link (code reads the number)', hedefSayi:'Target number', bagla:'Connect', simdiBak:'Look now', sonOkuma:'last reading', okundu:n=>`Read: ${n}`, sonucKayit:'Result saved.', neOlduGerek:'First write what happened, in one line.',
   olcumKartlari:'Measure cards', projedeAc:'Open in project', sa:n=>`${n} h`, gun:n=>`${n} days`, secenekler:n=>`Options for question ${n}`, sonTarih:'due',
   olcuSure:'Measure windows', olcuSureIpucu:'Comma separated: “sa” for hours, “g” for days. Example: 48sa, 7g or 30g, 90g. Windows start when the work is delivered.', olcuSureHata:'Write the windows like “48sa, 7g”.',
   olcumBekliyor:'waiting for delivery: the window starts when the work is delivered', yayinLink:'Published link', yayinPh:'https://… (the page you published)', yayinBirak:'Leave the link, start measuring', yayinGitti:n=>`${n} measure window(s) started today.`,
   gecenSonuc:'This project\'s last deliveries (as you wrote them)', gecenSatir:(y,n)=>n==null?y:`${y}: ${n} views`,
   cita:'Quality bar board', citaDurum:(g,n)=>`${g}/${n} real examples`, citaIpucu:'Add recent top work from your field: link, source, date and at least one real number. The plan cannot be approved until the count is met.', citaToplayici:'To fill it with the collector: python apps/radar/cita_topla.py <paket.json> <folder> --plan',
   citaLink:'Link', citaKaynak:'Source (e.g. YouTube)', citaTarih:'Date', citaOlcu:'Measure', citaSayi:'Number', citaAraclar:'Tools used (comma separated, optional)', citaEkle:'Add example', citaEklendi:(g,n)=>`Added: ${g}/${n} real examples.`, citaRed:'Not counted', citaEksik:'Link, source, date and a number are needed.' }
};
const YARIM = {tr:{bas:'Yarım kalan planlar', devam:'Devam et', cikar:'Listeden çıkar', soru:'Soruların cevabı bekleniyor', hazir:'Onayın bekleniyor', diger:'Hazırlanıyor'},
  en:{bas:'Unfinished plans', devam:'Continue', cikar:'Remove from list', soru:'Waiting for your answers', hazir:'Waiting for your approval', diger:'Being prepared'}};
const P = (k,...x) => { const v = (PL[A.dil]||PL.tr)[k] ?? PL.tr[k] ?? k; return typeof v==='function' ? v(...x) : v; };
window.PT = P;
const plEk = [], duzAcik = new Set(), cevap = {};
const satir = (k, v) => v ? `<div style="font-size:var(--t-4);margin-top:4px"><b>${P(k)}:</b> ${esc(v)}</div>` : '';
const liste = L => (L||[]).filter(Boolean).map(x=>esc(typeof x==='string'?x:JSON.stringify(x))).join(' · ');
const durumCip = d => `<span class="cip kucuk durgun ${d==='hazir'||d==='acildi'?'an-c':d==='hata'?'kir-c':'sari-c'}">${P('d_'+d)}</span>`;
const yolu = (pid, ad) => `plan-masasi/${pid}/uretim/${ad||''}`;
const oneri = s => (s.secenekler||[])[s.onerilen||0] || '';
const zamanAd = z => /sa$/.test(z) ? P('sa', z.slice(0,-2)) : P('gun', String(z).replace(/g$/,''));
const olcuTaslak = {}, sureTaslak = {};
const productionReady = new Set();  // plans whose production file was built in this session: "open" and "show" buttons
let plBas = 'net';  // d11: where the person starts (fikir_yok | belirsiz | net | mevcut)
const BASLAR = ['fikir_yok','belirsiz','net','mevcut'];
const SURE_RE = /^[1-9][0-9]*(sa|g)$/;
const sureler = s => String(s||'').split(/[\s,;]+/).map(x=>x.trim().toLowerCase()).filter(Boolean);

function form(){
  // a redraw (the desk's data arriving after the page opened) keeps what the person already typed (CI 40768593862)
  const yazilan = id => esc((document.getElementById(id) || {}).value || '');
  return `<div class="panel" style="margin-bottom:18px"><div class="soluk" style="font-size:var(--t-4);margin-bottom:8px">${P('alt')}</div>
    <div class="b-kucuk" id="pl-bas-soru">${P('basSoru')}</div>
    <div class="dugmeler pl-bas" role="group" aria-labelledby="pl-bas-soru" style="margin:6px 0">${BASLAR.map(b=>`<button class="cip kucuk ${plBas===b?'an-c':''}" aria-pressed="${plBas===b}" aria-describedby="pl-bas-ipucu" data-plbas="${b}">${P('bas_'+b)}</button>`).join('')}</div>
    <div class="soluk" id="pl-bas-ipucu" style="font-size:var(--t-3);margin-bottom:8px">${P('basIpucu_'+plBas)}</div>
    <textarea id="pl-hayal" rows="3" placeholder="${esc(P('hayalPh'))}" style="width:100%">${yazilan('pl-hayal')}</textarea>
    <div class="mini-form" style="margin-top:8px;flex-wrap:wrap"><input id="pl-link" placeholder="${esc(P('link'))}" value="${yazilan('pl-link')}">
      <label class="cip kucuk" style="cursor:pointer">🖼 ${P('gorsel')}<input type="file" accept="image/*" multiple id="pl-dosya" style="display:none"></label><span class="etiket">${plEk.length?plEk.length+' 🖼':''}</span>
      <button class="dug kucuk" data-plyeni="1">${P('planla')}</button></div></div>`;
}
function sorularHtml(x){
  return `<div class="sol-cizgi sari-c" style="margin-top:10px"><div class="b-kucuk">${P('sorular')}</div>
    ${(x.sorular||[]).map((s,i)=>{ const c = (cevap[x.id]||{})[i] ?? (s.cevap || oneri(s)); return `<div style="margin:10px 0"><div style="font-size:var(--t-4)" id="pl-q-${esc(x.id)}-${i}">${i+1}. ${esc(s.soru)}</div>
      ${s.neden?`<div class="soluk" style="font-size:var(--t-3)">${P('neden')}: ${esc(s.neden)}</div>`:''}
      <div class="dugmeler" role="group" aria-labelledby="pl-q-${esc(x.id)}-${i}" style="margin:6px 0">${(s.secenekler||[]).map((o,j)=>`<button class="cip kucuk ${c===o?'an-c':''}" aria-pressed="${c===o}" data-plsec="${esc(x.id)}|${i}" data-deger="${esc(o)}">${esc(o)}${j===(s.onerilen||0)&&!o.includes(P('onerilen'))?` · ${P('onerilen')}`:''}</button>`).join('')}</div>
      <input data-plcevap="${esc(x.id)}|${i}" aria-label="${esc(P('kendi'))}: ${esc(s.soru)}" placeholder="${esc(P('kendi'))}" value="${esc((s.secenekler||[]).includes(c)?'':c)}" style="width:100%"></div>`; }).join('')}
    <div class="soluk" style="font-size:var(--t-3)">${P('bosOk')}</div><button class="dug kucuk" style="margin-top:8px" data-plcevapgonder="${esc(x.id)}">${P('cevapGonder')}</button></div>`;
}
function malzemeHtml(x, m){
  const d = (x.malzeme_durum||{})[m.id]||{}, sen = (m.kim==='SEN'||m.who==='owner'), ay = m.ayarlar||{};
  const ayar = Object.entries(ay).filter(([,v])=>v).map(([k,v])=>`${esc(k)}: ${esc(v)}`).join(' · ');
  return `<div class="panel" style="margin-top:10px;${d.durum==='yapildi'?'opacity:.75':''}">
    <div class="dugmeler" style="margin:0"><span class="cip kucuk durgun ${sen?'sari-c':'an-c'}">${sen?P('sen'):P('ajan')}</span><b>${esc(m.id)}</b> ${esc(m.ne||'')}
      <span class="cip kucuk durgun">${esc(m.arac||'')}${m.model?' · '+esc(m.model):''}</span>${m.ucretli?`<span class="cip kucuk durgun kir-c">${P('ucretli')}</span>`:''}
      ${d.durum?`<span class="cip kucuk durgun an-c">${P(d.durum==='atla'?'atlandi':'yapildi')}</span>`:''}</div>
    ${m.prompt?`<pre style="white-space:pre-wrap;font-size:var(--t-3);margin:8px 0;padding:8px;border:1px solid var(--cizgi);max-height:260px;overflow:auto">${esc(m.prompt)}</pre>
      <div class="dugmeler" style="margin:0"><button class="cip kucuk" data-kopyala="${esc(m.prompt)}">⧉ ${P('kopyala')}</button>${m.negatif?`<button class="cip kucuk" data-kopyala="${esc(m.negatif)}">⧉ ${P('negatif')}</button>`:''}</div>`:''}
    ${m.negatif?satir('negatif', m.negatif):''}${ayar?`<div style="font-size:var(--t-4);margin-top:4px"><b>${P('ayar')}:</b> ${ayar}</div>`:''}
    ${satir('beklenen', m.beklenen)}${satir('dosya', m.dosya_adi)}${satir('maliyet', m.maliyet)}${satir('deneme', m.deneme)}
    ${sen && typeof rehberKutu==='function' ? rehberKutu(m.rehber, false) : ''}
    ${x.durum==='acildi'?`<div class="dugmeler" style="margin-top:8px">${d.durum?`<button class="cip kucuk" data-plmalz="${esc(x.id)}|${esc(m.id)}" data-deger="bekliyor">${P('geriAl')}</button>`:sen?`<button class="dug yesil kucuk" data-plmalz="${esc(x.id)}|${esc(m.id)}" data-deger="yapildi">${P('yaptim')}</button><button class="cip kucuk" data-plmalz="${esc(x.id)}|${esc(m.id)}" data-deger="atla">${P('atla')}</button>`:''}
      <button class="cip kucuk" data-medyaklasor2="${esc(yolu(x.id))}">${P('klasor')}</button></div>`:''}</div>`;
}
function kartHtml(x, k, son){
  const h = k.hayal||{}, s = k.stil||{}, g = k.kurgu||{};
  return `<div class="sol-cizgi an-c" style="margin-top:10px;font-size:var(--t-4)"><b>${P('hayal')}:</b> ${esc(h.temiz||'')}${satir('his', h.his)}${satir('izle', h.neden_izlesin)}${satir('paylas', h.neden_paylassin)}${satir('takip', h.neden_takip)}${satir('kanca', h.kanca_cumlesi)}</div>
    ${k.master_prompt?`<details open style="margin-top:12px"><summary class="b-kucuk">${P('master')}</summary><pre style="white-space:pre-wrap;font-size:var(--t-3);padding:8px;border:1px solid var(--cizgi)">${esc(k.master_prompt)}</pre><button class="cip kucuk" data-kopyala="${esc(k.master_prompt)}">⧉ ${P('kopyalaMaster')}</button></details>`:''}
    <details ${son?'open':''} style="margin-top:12px"><summary class="b-kucuk">${P('stil')}</summary>${satir('gorselDil', s.gorsel_dil)}${satir('referans', liste(s.referanslar))}${satir('palet', liste(s.palet))}${satir('isik', s.isik)}${satir('kamera', s.kamera_dili)}${satir('yasak', liste(s.yasaklar))}
      ${s.style_blok?`<div style="font-size:var(--t-4);margin-top:6px"><b>${P('styleBlok')}:</b></div><pre style="white-space:pre-wrap;font-size:var(--t-3);padding:8px;border:1px solid var(--cizgi)">${esc(s.style_blok)}</pre><button class="cip kucuk" data-kopyala="${esc(s.style_blok)}">⧉ ${P('kopyalaStil')}</button>`:''}</details>
    ${(k.karakterler||[]).length?`<details style="margin-top:12px"><summary class="b-kucuk">${P('karakter')} (${k.karakterler.length})</summary>${k.karakterler.map(c=>`<div class="sol-cizgi" style="margin-top:6px"><b>${esc(c.ad||'')}</b> · ${esc(c.tarif||'')}${c.degismez_isaret?` · <i>${esc(c.degismez_isaret)}</i>`:''}${c.prompt?`<pre style="white-space:pre-wrap;font-size:var(--t-3)">${esc(c.prompt)}</pre><button class="cip kucuk" data-kopyala="${esc(c.prompt)}">⧉ ${P('kopyala')}</button>`:''}</div>`).join('')}</details>`:''}
    <details ${son?'open':''} style="margin-top:12px"><summary class="b-kucuk">${P('kurgu')} · ${esc(g.sure_sn||'?')} sn · ${esc(g.oran||'')}</summary>${satir('kanca2', g.kanca_2sn)}
      <div class="tablo" style="margin-top:8px"><table><tr><th>#</th><th>sn</th><th>rol</th><th>ne olur</th><th>kamera</th><th>ses</th><th>malzeme</th></tr>${(g.sahneler||[]).map(r=>`<tr><td>${esc(r.no)}</td><td>${esc(r.sn)}</td><td>${esc(r.rol||'')}</td><td>${esc(r.ne_olur||'')}</td><td>${esc(r.kamera||'')}</td><td>${esc(r.ses||'')}</td><td>${esc((r.malzeme||[]).join(', '))}</td></tr>`).join('')}</table></div>
      ${satir('sesMuzik', g.ses_muzik)}${satir('kapanis', g.kapanis)}</details>
    <div class="b-kucuk" style="margin-top:16px">${P('malzeme')} (${(k.malzeme||[]).length})</div>${(k.malzeme||[]).map(m=>malzemeHtml(x, m)).join('')}
    ${(k.riskler||[]).length?`<details style="margin-top:12px"><summary class="b-kucuk">${P('riskler')}</summary><ul style="margin:6px 0 0 18px">${k.riskler.map(r=>`<li>${esc(r)}</li>`).join('')}</ul></details>`:''}
    ${(k.kaynaklar||[]).length?`<div class="dugmeler" style="margin-top:8px">${k.kaynaklar.slice(0,8).map(u=>/^https?:/.test(u)?`<a class="cip kucuk" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(String(u).replace(/^https?:\/\//,''),40))} ↗</a>`:`<span class="cip kucuk durgun">${esc(kisalt(u,60))}</span>`).join('')}</div>`:''}`;
}
async function api(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(()=>({}));
  const w = (j.data||{}).words;  // a message the desk gave in both languages is shown in the page's own
  if(!j.ok) throw new Error(w && w[A.dil] ? w[A.dil] : ((j.error||{}).message || T('hata')) + ((j.error||{}).fix_hint ? ' ' + j.error.fix_hint : ''));
  return j.data;
}
const tl = t => t ? `${Math.round(t.tl).toLocaleString('tr-TR')} ₺${t.guven==='dusuk'&&t.tl?' <span class="soluk">±%30</span>':''}` : '';
/* V3: under every item and card the three lines the plan engine wrote (who / how / how much) */
const ucSatir = s => s ? `<div class="pl-uc" style="font-size:var(--t-3);margin-top:2px">${['kim','nasil','tl'].map(f=>`<div data-satir="${f}">${esc(s[f]||'')}</div>`).join('')}</div>` : '';
/* U3: step zero (a ready asset, zero cost), draft and finish TL side by side, the draft gate and what it saved */
const R = v => Math.round(Number(v)||0).toLocaleString(A.dil==='tr'?'tr-TR':'en-US');
const yolTl = y => y && y.tl!=null ? P('para', R(y.tl)) : P('fiyatYok');
const kiyasHtml = c => c && c.onizleme ? `<div class="dugmeler pl-kiyas" style="margin:4px 0 0;font-size:var(--t-3)"><span class="cip kucuk durgun an-c">${P('taslak')}: ${yolTl(c.onizleme)} · ${esc(c.onizleme.ad)}</span><span class="cip kucuk durgun">${P('bitis')}: ${yolTl(c.bitis)} · ${esc(c.bitis.ad)}</span></div>` : '';
const hazirHtml = L => (L||[]).length ? `<div class="sol-cizgi an-c pl-hazir" style="margin-top:4px;font-size:var(--t-3)"><b>${P('hazirSoru')}</b>${L.map(h=>`<div>${P('hazirBulundu', esc(h.ad), esc(h.lisans))}${/^https?:\/\//.test(h.link||'')?` <a href="${esc(h.link)}" target="_blank" rel="noopener noreferrer">↗</a>`:''}${h.atif?` <span class="soluk">· ${P('atif')}: ${esc(h.atif)}</span>`:''}</div>`).join('')}</div>` : '';
function korunanHtml(kr, c){
  if(!kr) return '';
  if(kr.tl==null) return `<div class="soluk pl-korunan" style="font-size:var(--t-3)">${P('korunanYok')}</div>`;
  return `<div class="pl-korunan" style="font-size:var(--t-3)"><b>${P('korundu', R(kr.tl))}</b><div class="soluk" style="font-size:var(--t-3)">${P('varsayim', kr.deneme, R((c.bitis||{}).tl), R(kr.dogrudan_tl), R((c.onizleme||{}).tl), R(kr.taslakla_tl))}</div></div>`;
}
const denemeTaslak = {};
function taslakHtml(k){
  const d = k.draft; if(!d) return '';
  if(d.durum==='onaylandi') return korunanHtml(d.korunan, k.compare||{});
  if(k.status==='kilitli') return `<div class="alt soluk">${P('taslakOnce')}</div>`;
  const id = esc(k.id);
  return `<div class="pl-taslak" style="margin-top:6px"><div class="alt">${P('taslakOnce')}</div><div class="mini-form" style="margin-top:4px;flex-wrap:wrap"><label class="etiket" for="pl-den-${id}">${P('denemeSayisi')}</label><input id="pl-den-${id}" data-pldeneme="${id}" type="number" min="1" max="100" step="1" value="${esc(denemeTaslak[k.id]||'4')}" style="width:80px"><button class="dug yesil kucuk" data-pltaslak="${id}">${P('taslakBegendim')}</button></div></div>`;
}
const bizSec = {};
/* the master's brief (owner 29 Oct): the four answers the assistant wrote the steps from */
const ustaHtml = u => !u ? '' : `<details class="pl-yontem" open style="margin-bottom:8px"><summary class="b-kucuk">${P('ustaBaslik')}</summary>${[['en_iyi','ustaEnIyi'],['ham','ustaHam'],['yontem','ustaYontem'],['kanit','ustaKanit']].filter(([f])=>u[f]).map(([f,w])=>`<div style="margin-top:4px;font-size:var(--t-4)"><span class="etiket">${P(w)}:</span> ${esc(u[f])}</div>`).join('')}</details>`;
function iskeletHtml(k, x){
  if(!(k.asamalar||[]).length) return '';
  const top = k.toplam||{}, ft = k.fiyat_tablosu||{};
  const hak = (k.hak_bayraklari||[]).length ? `<div class="sol-cizgi sari-c" style="margin-top:10px;font-size:var(--t-4)"><b>${P('hak')}:</b> ${k.hak_bayraklari.map(f=>`<div>${esc(f.metin)} <span class="soluk">(${esc(f.bulunan)})</span></div>`).join('')}</div>` : '';
  const acik = x && x.durum !== 'acildi';
  const ustaKisim = ustaHtml(k.usta);
  const pk = k.paket ? `<div class="pl-paket" style="margin-bottom:6px"><span class="etiket">${P('paket')}:</span> <b>${esc(k.paket.baslik||k.paket.ad)}</b></div>` : '';
  return hak + `<section class="sol-cizgi an-c pl-yol" aria-label="${esc(P('yolHaritasi'))}" style="margin-top:10px">${pk}${ustaKisim}<div class="b-kucuk">${P(k.paket?'yolHaritasi':'iskelet')} · <span class="cip kucuk durgun">${esc(ft.etiket||'')}</span></div>
    ${k.asamalar.map(a=>`<div class="pl-asama" style="margin-top:10px"><div class="b-kucuk">${esc(a.no)}. ${esc(a.ad)}</div>${a.kalemler.map(m=>`<div class="sol-cizgi pl-kalem" style="margin-top:6px;font-size:var(--t-4);overflow-wrap:anywhere">
      <div>${esc(m.ne)}${m.kilit?` <span class="cip kucuk durgun sari-c">${P('kilitli')}</span>`:''}</div>
      ${hazirHtml(m.hazir)}${kiyasHtml(m.kiyas)}
      ${m.satirlar ? ucSatir(m.satirlar) + `<div class="soluk" style="font-size:var(--t-3)">${P('bitti')}: ${esc(m.olcut||'')}</div>` : `<div class="soluk" style="font-size:var(--t-3)">${P('kim')}: <b>${P(m.kim==='sahip'?'sen2':'ajan2')}</b> · ${P('neKadar')}: ${tl(m.tahmin)} · ${P('bitti')}: ${esc(m.olcut||'')}</div>`}
      ${acik && m.kim==='sahip' ? `<label class="etiket" style="display:inline-flex;gap:6px;align-items:center;margin-top:4px;cursor:pointer"><input type="checkbox" data-plbiz="${esc(x.id)}|${esc(m.id)}" ${(bizSec[x.id]||new Set()).has(m.id)?'checked':''}> ${P('bizUret')}</label>` : ''}</div>`).join('')}</div>`).join('')}
    <div style="margin-top:8px;font-size:var(--t-4)"><b>${P('toplam')}:</b> ${tl(top)} <span class="soluk">(${esc((top.aralik||[]).map(v=>Math.round(v).toLocaleString('tr-TR')+' ₺').join(' – '))})</span>${top.dusuk_guven?` · <span class="soluk">${P('dusukGuven')}</span>`:''}</div>
    ${(k.on_olum||[]).length?`<details style="margin-top:8px"><summary class="etiket">${P('onOlum')} (${k.on_olum.length})</summary><ul style="margin:6px 0 0 18px">${k.on_olum.map(r=>`<li><b>${esc(r.risk)}</b> ${esc(r.onlem)} <span class="soluk">(${esc(r.kalem)})</span></li>`).join('')}</ul></details>`:''}</section>`;
}
/* T17 care for this job (third layer): the plan's project, else the account; the person's pick rides on Approve.
   Each level shows its own estimate (the table's planning multipliers on this plan's total). */
const ozenSec = {}; let plOzenIstendi = false;
function ozenIsHtml(x, k){
  if(!window.ozenSecici) return '';
  if(!window.ozenV && !plOzenIstendi){ plOzenIstendi = true; window.ozenYukle().then(d => { if(d) ciz(); }); }
  const pr = ((window.V && V.projeler) || []).find(p => p.id === x.proje) || {}, oz = window.ozenV || {};
  const sev = ozenSec[x.id] || pr.ozen || oz.hesap || 'dengeli', top = Number((k.toplam || {}).tl) || 0;
  const car = (oz.tablo || []).find(r => r.sinir === 'tahmin_carpani') || {};
  const tahmin = s => top && car[s] ? T('oz_tl', Math.round(top * car[s]).toLocaleString(A.dil === 'en' ? 'en-GB' : 'tr-TR')) : T('oz_abonelik');
  return `<div class="pl-ozen oz-satir"><span class="b-kucuk">${T('oz_is')}</span>${ozenSecici(sev, `data-plid="${esc(x.id)}" data-plozen`, tahmin).replace('class="oz-sec"', 'class="oz-sec kucuk"')}</div>`;
}
/* V4: the "did it work?" measure; Approve stays off while it is empty */
function olcuHtml(x, k){
  const o = k.olcu||{}, id = esc(x.id), v = olcuTaslak[x.id] ?? (o.ne||''), z = sureTaslak[x.id] ?? (o.ne_zaman||['48sa','7g']).join(', ');
  return `<div class="pl-olcu" style="display:grid;gap:4px"><label class="b-kucuk" for="pl-olcu-${id}">${P('olcu')}</label>
    <input id="pl-olcu-${id}" data-plolcu="${id}" value="${esc(v)}" required aria-required="true" aria-invalid="${!v.trim()}" aria-describedby="pl-olcu-ip-${id}" style="width:100%">
    <div id="pl-olcu-ip-${id}" class="soluk" style="font-size:var(--t-3)">${P('olcuIpucu')}</div>
    <label class="b-kucuk" for="pl-sure-${id}">${P('olcuSure')}</label>
    <input id="pl-sure-${id}" data-plsure="${id}" value="${esc(z)}" aria-describedby="pl-sure-ip-${id}" style="width:100%">
    <div id="pl-sure-ip-${id}" class="soluk" style="font-size:var(--t-3)">${P('olcuSureIpucu')}</div></div>`;
}
/* #455 + audit Tur 13: the plan's quality bar board can be filled from here (a person) or by the collector/agent */
// typed example fields survive a redraw (an answer saved, the live card refresh): CI 40350208491 lost link + source
const citaTaslak = {};
function citaHtml(x, k){
  const c = k.cita; if(!c || x.durum==='acildi') return '';
  const pf = c.pafta||{}, id = esc(x.id), olc = pf.olculer||[], v = f => esc(citaTaslak[x.id+'|'+f]||'');
  const red = (pf.reddedilen||[]).slice(-3).map(r=>`<li>${esc(kisalt(r.link||'-',50))}: ${esc((r.sorunlar||[]).join(' · '))}</li>`).join('');
  return `<section class="sol-cizgi ${pf.tamam?'an-c':'sari-c'} pl-cita" aria-label="${esc(P('cita'))}" style="margin-top:10px">
    <div class="b-kucuk">${P('cita')} · <span class="cip kucuk durgun">${P('citaDurum', pf.gercek||0, pf.en_az||0)}</span></div>
    ${pf.tamam?'':`<div class="soluk" style="font-size:var(--t-3);margin-top:4px">${P('citaIpucu')}</div>
    <div class="mini-form" style="margin-top:6px;flex-wrap:wrap;gap:6px">
      <input data-plcita="link" data-id="${id}" value="${v('link')}" aria-label="${esc(P('citaLink'))}" placeholder="https://…" style="flex:2 1 220px">
      <input data-plcita="kaynak" data-id="${id}" value="${v('kaynak')}" aria-label="${esc(P('citaKaynak'))}" placeholder="${esc(P('citaKaynak'))}" style="flex:1 1 120px">
      <input data-plcita="tarih" data-id="${id}" type="date" value="${v('tarih')}" aria-label="${esc(P('citaTarih'))}" style="flex:0 1 150px">
      <select data-plcita="olcu" data-id="${id}" aria-label="${esc(P('citaOlcu'))}">${olc.map(o=>`<option value="${esc(o)}"${citaTaslak[x.id+'|olcu']===o?' selected':''}>${esc(o)}</option>`).join('')}</select>
      <input data-plcita="sayi" data-id="${id}" value="${v('sayi')}" type="number" min="0" step="1" aria-label="${esc(P('citaSayi'))}" placeholder="${esc(P('citaSayi'))}" style="flex:0 1 120px">
      <input data-plcita="araclar" data-id="${id}" value="${v('araclar')}" aria-label="${esc(P('citaAraclar'))}" placeholder="${esc(P('citaAraclar'))}" style="flex:2 1 200px">
      <button class="dug kucuk" data-plcitaekle="${id}">${P('citaEkle')}</button></div>
    ${red?`<details style="margin-top:6px"><summary class="etiket">${P('citaRed')}</summary><ul style="margin:4px 0 0 18px;font-size:var(--t-3)">${red}</ul></details>`:''}
    <div class="dugmeler" style="margin:8px 0 0"><button class="cip kucuk" data-plcitatopla="${id}">${P('citaTopla')}</button></div>`}</section>`;
}
/* audit Tur 13: measure windows start at delivery; the person can start them by leaving the published link */
function yayinHtml(x){
  if(x.durum!=='acildi' || !(x.olcum_kartlari||[]).length || x.yayin) return '';
  const id = esc(x.id);
  return `<div class="mini-form pl-yayin" style="margin-top:10px;flex-wrap:wrap"><label class="b-kucuk" for="pl-yayin-${id}">${P('yayinLink')}</label>
    <input id="pl-yayin-${id}" type="url" placeholder="${esc(P('yayinPh'))}" style="flex:1 1 260px">
    <button class="dug kucuk" data-plyayin="${id}">${P('yayinBirak')}</button></div>`;
}
/* the report the person reads on the plan desk and inside the project: pack, questions and choices, road map, measure */
function raporHtml(x){
  const V_ = x.surumler||[], k = (V_[V_.length-1]||{}).kart||{}, o = k.olcu||{};
  const sor = (x.sorular||[]).length ? `<div class="b-kucuk" style="margin-top:8px">${P('sorular')}</div><ul style="margin:4px 0 0 18px">${x.sorular.map(q=>`<li style="font-size:var(--t-4)">${esc(q.soru)} → <b>${esc(q.cevap||oneri(q))}</b></li>`).join('')}</ul>` : '';
  return `<section class="panel pl-rapor" aria-label="${esc(P('planRaporu'))}" style="margin-top:12px"><div class="b-kucuk">${P('planRaporu')} · ${esc(x.baslik||'')}</div>${sor}${iskeletHtml(k, null)}
    ${o.ne?`<div class="sol-cizgi" style="margin-top:8px;font-size:var(--t-4)"><b>${P('olcu')}:</b> ${esc(o.ne)} <span class="soluk">· ${esc((o.ne_zaman||[]).map(zamanAd).join(', '))}</span></div>`:''}</section>`;
}
/* the 8th step inside the project: target / result / worked, one row per measure (pano_core.olcum) */
function sonucHtml(p){
  const L = (p && p.olcumler) || []; if(!L.length) return '';
  return `<section class="panel pl-sonuc" aria-label="${esc(P('iseYaradi'))}" style="margin-top:12px"><div class="b-kucuk">${P('iseYaradi')}</div><div class="tablo" style="margin-top:8px"><table><tr><th>${P('neZaman')}</th><th>${P('hedef')}</th><th>${P('gercek')}</th><th>${P('bittiMi')}</th></tr>${L.map(x=>`<tr><td>${esc(x.ne_zaman_ad||x.ne_zaman||'')}</td><td>${esc(x.hedef||'')}</td><td>${esc(x.gercek||'')}</td><td><span class="cip kucuk durgun ${x.tuttu?'an-c':'kir-c'}">${P(x.tuttu?'tuttu':'tutmadi')}</span></td></tr>`).join('')}</table></div></section>`;
}
window.planRaporu = (pid, p) => sonucHtml(p) + (V.planlar||[]).filter(x=>x.proje===pid && x.durum==='acildi').map(raporHtml).join('');
const kontrolCip = v => v && v.son_kontrol ? `<span class="cip kucuk durgun ${v.son_kontrol.durum==='tamam'?'an-c':'sari-c'}" title="${esc((v.son_kontrol.sorunlar||[]).join(' · '))}">${P('kontrol')}: ${v.son_kontrol.durum==='tamam'?P('kontrolTamam'):P('kontrolEksik', (v.son_kontrol.sorunlar||[]).length)}</span>` : '';
const kartCache = {}, gunCache = {};
const kokCache = {}, kokTaslak = {}, kokBirim = {};  // kokBirim: the unit list being edited, per plan
async function kartYukle(pid){
  const x = (V.planlar||[]).find(y=>y.id===pid);
  if(x && x.proje){ try{ kokCache[pid] = await api('/api/v2/root?proje=' + encodeURIComponent(x.proje)); }catch(_){ kokCache[pid] = null; } }
  try{ kartCache[pid] = (await api('/api/v2/card?scope=project&limit=50&project_id=' + encodeURIComponent(pid))).items; }catch(_){ kartCache[pid] = []; }
  try{ const g = await api('/api/v2/card/log'); const ids = new Set((kartCache[pid]||[]).map(k=>k.id)); gunCache[pid] = g.events.filter(e=>ids.has(String(e.ref).replace(/^crd_/,'wrk_')) || e.ref===pid).slice(-12).reverse(); }catch(_){ gunCache[pid] = []; }
}
const olcTaslak = {};
const sayiYaz = v => Number(v).toLocaleString(A.dil==='tr'?'tr-TR':'en-US');
/* a measure card: the target, then the result (one line + worked or not); an api card also takes the address code reads */
function olcumKart(k){
  const o = k.measure||{}, s = o.sonuc, id = esc(k.id), son = (o.okumalar||[]).slice(-1)[0];
  const hedef = (o.ne ? `<div class="alt">${esc(o.ne)}</div>` : '') + (o.hedef_sayi!=null ? `<div class="alt">${P('hedefSayi')}: ${sayiYaz(o.hedef_sayi)}</div>` : '');
  if(s) return `<div class="satir tek pl-olcum-kart" data-bitti="1"><div class="baslik">${esc(k.title)}</div>${hedef}<div class="alt">${P('gercek')}: <b>${esc(s.gercek)}</b> <span class="cip kucuk durgun ${s.tuttu?'an-c':'kir-c'}">${P(s.tuttu?'tuttu':'tutmadi')}</span></div></div>`;
  const api = o.kaynak==='api';
  return `<div class="satir tek pl-olcum-kart"><div class="baslik">${esc(k.title)}</div>${hedef}<div class="alt">${k.due?`${P('sonTarih')}: ${esc(k.due)}`:P('olcumBekliyor')}${son?` · ${P('sonOkuma')}: ${sayiYaz(son.deger)}`:''}</div>
    ${api && !o.adres ? `<div class="mini-form" style="margin-top:6px;flex-wrap:wrap"><input data-olcadres="${id}" value="${esc(olcTaslak['a'+k.id]||'')}" aria-label="${esc(P('adres'))}" placeholder="${esc(P('adresPh'))}" style="flex:1 1 240px"><input data-olchedef="${id}" value="${esc(olcTaslak['h'+k.id]||'')}" type="number" min="0" aria-label="${esc(P('hedefSayi'))}" placeholder="${esc(P('hedefSayi'))}" style="width:130px"><button class="cip kucuk" data-olcbagla="${id}">${P('bagla')}</button></div>` : ''}
    ${api && o.adres ? `<div class="dugmeler" style="margin:6px 0 0"><button class="cip kucuk" data-olcoku="${id}">${P('simdiBak')}</button><span class="etiket" style="overflow-wrap:anywhere">${esc(kisalt(o.adres, 60))}</span></div>` : ''}
    <div class="mini-form" style="margin-top:6px;flex-wrap:wrap"><label class="etiket" for="pl-olcg-${id}">${P('neOldu')}</label><input id="pl-olcg-${id}" data-olcgercek="${id}" value="${esc(olcTaslak['g'+k.id] ?? (son?String(son.deger):''))}" placeholder="${esc(P('neOlduPh'))}" style="flex:1 1 220px">
      <button class="dug yesil kucuk" data-olccevap="${id}" data-deger="1">${P('tuttu')}</button><button class="dug ikinci kucuk" data-olccevap="${id}" data-deger="0">${P('tutmadi')}</button></div></div>`;
}
/* T16: a code step runs here (no agent); its result, missing inputs and files; a stale mark from a root change.
   T17: a status badge per step, its files as previews that open in place (text and pictures), a coloured edge by state */
const kodDurum = k => (k.code_run || {}).durum || 'sirada';
const IKON = {gecti:'✓', kaldi:'!', girdi:'…', olmadi:'✕', sirada:'○'};
const kodRozet = d => `<span class="pl-rozet" data-kodrozet data-d="${esc(d)}"><b aria-hidden="true">${IKON[d]||'○'}</b>${esc(P('k_'+d))}</span>`;
const onizCache = {};
const onizlenir = y => /\.(md|txt|json|png|jpe?g|webp|gif)$/i.test(y);
function dosyaHtml(r){
  const L = r.dosyalar || []; if(!L.length) return '';
  return `<div class="pl-dosyalar"><span class="etiket">${P('kodDosyalar')}</span>${L.map(d => {
    const ad = esc(String(d.yol).split('/').pop()), baslik = `${esc(d.yol)}${d.sha256 ? ' · sha256 ' + esc(String(d.sha256).slice(0, 12)) : ''}`;
    if(!r.klasor || !onizlenir(d.yol)) return `<span class="pl-dosya" title="${baslik}">📄 ${ad}</span>`;
    const url = '/api/v2/file?k=projeler&p=' + encodeURIComponent(r.klasor + '/' + d.yol);
    return `<details class="pl-dosya" data-kodonizle="${esc(url)}"><summary title="${baslik}">📄 ${ad}</summary><div class="pl-onizle">${onizCache[url] || ''}</div></details>`;
  }).join('')}</div>`;
}
// a preview loads the first time its file is opened, then stays with the page (the cards redraw every few seconds)
document.addEventListener('toggle', async e => {
  const d = e.target; if(!(d instanceof HTMLDetailsElement) || !d.open || !d.dataset.kodonizle) return;
  const url = d.dataset.kodonizle, kutu = d.querySelector('.pl-onizle'); if(onizCache[url]) return;
  let h = `<p class="soluk">${esc(P('kodOnizleYok'))}</p>`;
  try{
    const r = await fetch(url), tur = r.headers.get('content-type') || '';
    if(r.ok && tur.startsWith('image/') && !tur.includes('svg')) h = `<img src="${esc(url)}" alt="">`;
    else if(r.ok && !tur.startsWith('image/')){ const sat = (await r.text()).split('\n'), fazla = sat.length - 40;
      h = `<pre>${esc(sat.slice(0, 40).join('\n'))}</pre>${fazla > 0 ? `<p class="soluk">${esc(P('kodOnizleKes', fazla))}</p>` : ''}`; }
  }catch(_){ /* the honest "no preview" line stays */ }
  onizCache[url] = h; if(kutu) kutu.innerHTML = h;
}, true);
/* the folds the person opened (long output, earlier deliveries) stay open when the cards redraw every few seconds */
const acikKat = new Set();
document.addEventListener('toggle', e => { const d = e.target, a = d instanceof HTMLDetailsElement && d.dataset.kat; if(a) d.open ? acikKat.add(a) : acikKat.delete(a); }, true);
const kat = (anahtar, ozet, ic, cls) => `<details class="${cls}" data-kat="${esc(anahtar)}"${acikKat.has(anahtar)?' open':''}><summary>${ozet}</summary>${ic}</details>`;
const KOD_UZUN = 4;  // more lines than this (missing inputs, files, a long reason) fold under one control
/* audit T16-17 #5: a delivery taken back by a run again that did not pass, kept with its files as delivered */
function eskiHtml(k){
  const L = k.old_deliveries || []; if(!L.length) return '';
  const url = y => '/api/v2/file?k=projeler&p=' + encodeURIComponent(((k.code_run||{}).klasor||'') + '/' + y);
  const neden = x => { const d = String(x||'').split(': ').pop(); return P('k_'+d) !== 'k_'+d ? P('k_'+d) : String(x||''); };
  const dosya = f => { const ad = esc(String(f.path).split('/').pop());
    if(!f.copy) return `<li><span class="pl-dosya">📄 ${ad}</span> <span class="soluk">${esc(P('eskiDosyaYok'))}</span></li>`;
    if(!(k.code_run||{}).klasor || !onizlenir(f.copy)) return `<li><span class="pl-dosya" title="${esc(f.copy)}">📄 ${ad}</span> <span class="soluk">${esc(P('eskiKlasorde', f.copy))}</span></li>`;
    return `<li><span class="pl-dosya" title="${esc(f.path)}${f.sha256?' · sha256 '+esc(String(f.sha256).slice(0,12)):''}">📄 ${ad}</span> <a href="${esc(url(f.copy))}" target="_blank" rel="noopener" data-eskiac>${esc(P('eskiAc'))}</a> · <a href="${esc(url(f.copy))}" download="${ad}" data-eskiindir>${esc(P('eskiIndir'))}</a></li>`; };
  return kat('eski:'+k.id, esc(P('eskiBas', L.length)), `<p class="soluk">${esc(P('eskiNe'))}</p>${L.map(e => `<div class="pl-eski-satir" data-eskisatir>
    <div>${esc(P('eskiSatir', saatTarih(e.delivered), saatTarih(e.removed)))}${e.reason?` · <span class="soluk">${esc(neden(e.reason))}</span>`:''}</div>
    ${e.summary?`<div class="soluk">${esc(e.summary)}</div>`:''}<ul>${(e.files||[]).map(dosya).join('')}</ul></div>`).join('')}`, 'pl-eski');
}
function kodHtml(k){
  if(!k.code_step && !k.stale) return '';
  const r = k.code_run, id = esc(k.id), acik = ['hazir','calisiyor','takildi','review_pending','taslak'].includes(k.status) || k.order_locked;
  const yaz = o => esc((o||{})[A.dil] || (o||{}).tr || '');
  const govde = r ? `${(r.eksik||[]).length?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:4px">${r.eksik.map(x=>`<div>${yaz(x)}</div>`).join('')}</div>`:''}
    ${(r.eksik_alan||[]).length?`<div class="soluk" style="font-size:var(--t-3)">${r.eksik_alan.map(esc).join(' · ')}</div>`:''}
    ${r.neden?`<div class="soluk" style="font-size:var(--t-3);overflow-wrap:anywhere">${esc(r.neden)}</div>`:''}
    ${dosyaHtml(r)}` : '';
  const satir = r ? (r.eksik||[]).length + (r.eksik_alan||[]).length + (r.dosyalar||[]).length + Math.ceil(String(r.neden||'').length / 160) : 0;
  const sonuc = r ? `${yaz(r.ozet) ? `<div class="alt">${yaz(r.ozet)}</div>` : ''}
    ${satir > KOD_UZUN ? kat('kod:'+k.id, esc(P('kodAyrinti', satir)), govde, 'pl-kod-ayrinti') : govde}` : '';
  const dug = k.code_step ? (acik ? `<button class="dug kucuk" data-plkod="${id}">${P('kodCalistir')}</button>`
    : k.status==='kabul_bekliyor' ? `<button class="dug yesil kucuk" data-plbitti="${id}">${P('kodKabul')}</button><button class="cip kucuk" data-plkod="${id}">${P('kodTekrar')}</button>`
    : k.status==='bitti' && k.stale ? `<button class="cip kucuk" data-plkod="${id}">${P('kodTekrar')}</button>` : '') : '';
  return `<div class="pl-kod" data-kod="${id}">
    ${k.stale?`<div class="sol-cizgi sari-c pl-eskidi" style="font-size:var(--t-3);margin-top:4px">${P('eskidi')} · ${P('eskidiSurum', k.stale.surum)} <button class="cip kucuk" data-plguncel="${id}">${P('guncelSay')}</button></div>`:''}
    ${k.code_step?`<div class="pl-kod-bas">${kodRozet(kodDurum(k))}<span class="soluk">${P('kodAdim')}</span></div>`:''}${sonuc}${eskiHtml(k)}
    ${dug?`<div class="dugmeler" style="margin:6px 0 0">${dug}</div>`:''}</div>`;
}
/* T17: the code steps at a glance: "N/M passed", one bar segment per step in its state, what is still open, one Run */
function kodOzetHtml(x, L){
  const K = L.filter(k => k.code_step); if(!K.length) return '';
  const say = {}; K.forEach(k => { const d = kodDurum(k); say[d] = (say[d] || 0) + 1; });
  const g = say.gecti || 0, acik = ['girdi','kaldi','olmadi','sirada'].filter(d => say[d]).map(d => (P('kodSay')[d])(say[d]));
  return `<section class="pl-kod-ozet" data-kodozet aria-label="${esc(P('kodOzetBas'))}">
    <div class="pl-kod-ozet-bas"><b>${P('kodOzetBas')}</b><span class="pl-kod-sayi">${esc(P('kodOzet', g, K.length))}</span>${acik.length ? `<span class="soluk">${esc(acik.join(' · '))}</span>` : ''}
      <button class="dug kucuk" data-plkodhepsi="${esc(x.id)}">${P('kodHepsi')}</button></div>
    <div class="pl-cubuk" role="progressbar" aria-label="${esc(P('kodIlerleme'))}" aria-valuemin="0" aria-valuemax="${K.length}" aria-valuenow="${g}">${K.map(k => `<i data-d="${esc(kodDurum(k))}" title="${esc(k.title)}"></i>`).join('')}</div></section>`;
}
/* T16 (#453): the project's root record, editable by field; suggestions from a root change; what went out of date */
function kokHtml(x){
  const d = kokCache[x.id]; if(!d || !d.kok) return '';
  const ad = a => ((d.alan_adlari||{})[A.dil]||{})[a] || ((d.alan_adlari||{}).tr||{})[a] || a, id = esc(x.id);
  const alanlar = Object.entries(d.kok).filter(([a,v])=>typeof v==='string' && !['tur','baslik'].includes(a));
  const B = kokBirimleri(x.id), son = B.length - 1;
  return `<section class="panel pl-kok" aria-label="${esc(P('kok'))}" style="margin-top:12px"><div class="etiket">${P('kok')} · ${P('eskidiSurum', d.surum)}${(d.eskiyen||[]).length?` · <span class="cip kucuk durgun sari-c">${P('kokEskiyen', d.eskiyen.length)}</span>`:''}</div>
    <div class="soluk" style="font-size:var(--t-3);margin:4px 0 6px">${P('kokIpucu')}</div>
    ${alanlar.map(([a,v])=>`<label style="display:block;font-size:var(--t-3);margin-top:6px">${esc(ad(a))}<input data-plkokalan="${esc(a)}" data-id="${id}" value="${esc(kokTaslak[x.id+'|'+a] ?? v)}" style="width:100%"></label>`).join('')}
    <section class="pl-kok-birimler" aria-label="${esc(P('kokBirim'))}"><div class="etiket" style="margin-top:10px">${P('kokBirim')}</div>
      <div class="soluk" style="font-size:var(--t-3)">${P('kokBirimIpucu')}</div>
      <ol class="pl-kok-liste">${B.map((b,i)=>`<li class="mini-form pl-kok-birim"><input data-plkokbirimad="${i}" data-id="${id}" value="${esc(b.ad)}" aria-label="${esc(P('kokBirimAd', i+1))}"><button class="cip kucuk" data-plkokbirim="yukari" data-i="${i}" data-id="${id}" aria-label="${esc(P('kokYukari'))}" ${i?'':'disabled'}>↑</button><button class="cip kucuk" data-plkokbirim="asagi" data-i="${i}" data-id="${id}" aria-label="${esc(P('kokAsagi'))}" ${i<son?'':'disabled'}>↓</button><button class="cip kucuk" data-plkokbirim="cikar" data-i="${i}" data-id="${id}" aria-label="${esc(P('kokCikar'))}">✕</button></li>`).join('')}</ol>
      <div class="mini-form"><input id="pl-kokyeni-${id}" aria-label="${esc(P('kokYeniPh'))}" placeholder="${esc(P('kokYeniPh'))}"><button class="cip kucuk" data-plkokbirim="ekle" data-id="${id}">${P('kokEkle')}</button></div>
      ${kokBirim[x.id]?`<div class="sol-cizgi sari-c pl-kok-degisti" role="status" style="font-size:var(--t-3)">${P('kokDegisti')}</div>`:''}</section>
    ${(d.oneriler||[]).length?`<div class="etiket" style="margin-top:8px">${P('kokOneri')}</div>${d.oneriler.map(o=>`<div class="sol-cizgi" style="font-size:var(--t-3)">${esc(o.metin||o.sahne)} <button class="cip kucuk" data-plkokkarar="${esc(o.id)}" data-id="${id}" data-kabul="1">${P('kokKabul')}</button><button class="cip kucuk" data-plkokkarar="${esc(o.id)}" data-id="${id}" data-kabul="0">${P('kokRed')}</button></div>`).join('')}`:''}
    <div class="dugmeler" style="margin:8px 0 0"><button class="dug kucuk" data-plkokkaydet="${id}">${P('kokKaydet')}</button></div></section>`;
}
/* the units of the root in the order shown: the draft being edited, else the saved list */
function kokBirimleri(pid){
  if(kokBirim[pid]) return kokBirim[pid];
  const k = (kokCache[pid]||{}).kok || {};
  return ('bolumler' in k ? k.bolumler : k.sahneler || []).map(b=>({id:b.id, ad:String(b.ad||b.baslik||b.id)}));
}
function kartlarHtml(x){
  const L = kartCache[x.id];
  if(L === undefined){ kartYukle(x.id).then(()=>ciz()); return ''; }
  // measure cards in the plan's own order (shortest window first); the card list's order ties on equal timestamps
  const G = gunCache[x.id]||[], olc = new Set(x.olcum_kartlari||[]);
  return `<div class="panel" style="margin-top:12px"><div class="etiket" style="margin-bottom:8px">${P('kartlar')} · ${L.length}</div>
    ${kodOzetHtml(x, L)}
    <div class="liste">${L.filter(k=>!olc.has(k.id)).map(k=>`<div class="satir tek" data-durum="${esc(k.status)}"${k.code_step?` data-kod="${esc(kodDurum(k))}"`:''}><div class="baslik">${esc(k.title)}</div>${k.lines?ucSatir(k.lines):`<div class="alt">${P('kim')}: ${P(k.owner==='sahip'?'sen2':'ajan2')}</div>`}<div class="alt pl-durum">${k.code_step?'':`<span class="pl-rozet" data-d="${esc(k.status)}">${esc((P('kd')||{})[k.status]||k.status)}</span>`}${k.due?`<span>${esc(k.due)}</span>`:''}</div>${k.who_line?`<div class="alt soluk">${esc(k.who_line)}</div>`:''}${kodHtml(k)}${hazirHtml(k.ready_assets)}${kiyasHtml(k.compare)}${taslakHtml(k)}${k.owner==='sahip'&&['hazir','calisiyor'].includes(k.status)?`<div class="dugmeler" style="margin:6px 0 0"><button class="dug yesil kucuk" data-plbitti="${esc(k.id)}">${P('bittiDug')}</button></div>`:''}</div>`).join('')}</div>
    ${olc.size?`<section class="pl-olcum" aria-label="${esc(P('olcumKartlari'))}"><div class="etiket" style="margin:12px 0 6px">${P('olcumKartlari')}</div><div class="liste">${[...olc].map(id=>L.find(k=>k.id===id)).filter(Boolean).map(olcumKart).join('')}</div></section>${yayinHtml(x)}`:''}
    ${agentHtml(x, L.filter(k=>!olc.has(k.id)))}
    <div class="dugmeler" style="margin:10px 0 0"><button class="cip kucuk" data-plyapim="${esc(x.id)}">${P('yapim')}</button>${productionReady.has(x.id)?`<button class="cip kucuk" data-plyapimac="dosya" data-id="${esc(x.id)}">${P('productionOpen')}</button><button class="cip kucuk" data-plyapimac="klasor" data-id="${esc(x.id)}">${P('productionFolder')}</button>`:''}${x.proje?`<button class="cip kucuk" data-plproje="${esc(x.proje)}">${P('projedeAc')}</button>`:''}</div>
    ${kokHtml(x)}
    <div class="etiket" style="margin:12px 0 6px">${P('gunluk')}</div>
    ${G.length?G.map(e=>`<div style="font-size:var(--t-3);font-family:var(--mono)">${esc(String(e.tarih).slice(11,19))} · ${esc(e.kim&&e.kim.kind==='agent'?P('ajan2'):P('sen2'))} · ${esc(e.tur)} · ${esc(e.ozet)}</div>`).join(''):`<div class="soluk" style="font-size:var(--t-3)">${P('gunlukYok')}</div>`}</div>`;
}
let gunZ = null;
/* 28 Oct: "Start the agent" runs the plan's agent cards one by one through the agent desk's engine
   (/api/v2/executor/card, pano_core.dispatch): the person's own Claude Code / Codex / key, its permission gate and
   approval cards. Progress and approvals show here under the plan; the desk keeps the full session. */
const agentGo = {};  // plan id -> the agent run's queue, session, state and approvals
const agentQueueOf = L => L.filter(k=>k.owner!=='sahip' && !k.code_step && k.status==='hazir');
function agentHtml(x, L){
  const s = agentGo[x.id], n = agentQueueOf(L).length;
  if(!s) return n ? `<div class="dugmeler" style="margin:10px 0 0"><button class="dug yesil kucuk" data-plajan="${esc(x.id)}">${P('agentHead', n)}</button></div>` : '';
  const k = s.sira[s.i], calisiyor = !s.bitti;
  const onay = (s.onaylar||[]).map(c=>`<div class="satir tek"><div class="baslik">${P('agentApprove')}: ${esc(c.baslik||c.arac)}</div><div class="dugmeler" style="justify-content:flex-start;margin:6px 0 0"><button class="dug kucuk" data-plajanonay="onayla" data-id="${esc(c.id)}">${P('agentPermit')}</button><button class="dug kucuk ikinci" data-plajanonay="reddet" data-id="${esc(c.id)}">${P('agentReject')}</button></div></div>`).join('');
  return `<div class="sol-cizgi an-c" data-plajankos="${esc(x.id)}" style="margin-top:10px;font-size:var(--t-4)" role="status">
    ${calisiyor && k ? esc(P('agentQueue', s.i+1, s.sira.length, k.title)) : esc(s.mesaj||'')}
    ${onay?`<div class="liste" style="margin-top:6px">${onay}</div>`:''}
    <div class="dugmeler" style="margin:6px 0 0">${calisiyor?`<button class="dug kucuk ikinci" data-plajandur="${esc(x.id)}">${P('agentStop')}</button>`:''}<a class="cip kucuk" href="#baglantilar/masa">${P('agentDesk')}</a></div></div>`;
}
async function agentRun(pid){
  const s = agentGo[pid] = {sira: agentQueueOf(kartCache[pid]||[]), i: 0, durum: '', onaylar: [], mesaj: '', bitti: false, dur: false};
  ciz();
  let yapilan = 0;
  try{
    for(; s.i < s.sira.length && !s.dur; s.i++){
      const r = await api('/api/v2/executor/card', {work_id: s.sira[s.i].id});
      s.oturum = r.oturum;
      for(;;){  // a Claude Code turn ends "hazir" with its chat still open; the card is delivered at that point
        await new Promise(z=>setTimeout(z, 1000));
        const v = await api('/api/v2/executor/events?oturum=' + encodeURIComponent(s.oturum) + '&sonra=0');
        const once = JSON.stringify(s.onaylar); s.onaylar = v.onaylar || []; s.durum = v.durum;
        if(JSON.stringify(s.onaylar) !== once) ciz();
        if(['bitti','durdu','hata','hazir'].includes(v.durum)){
          if(v.durum === 'hazir') await api('/api/v2/executor/stop', {oturum: s.oturum}).catch(()=>{});
          if((v.olaylar||[]).some(e=>e.tur==='teslim' && !['yarim','birakildi'].includes(e.durum))) yapilan++;
          else if(v.durum === 'hata') throw new Error((v.sonuc||{}).metin || P('agentStopped'));
          break;
        }
      }
      s.onaylar = []; delete kartCache[pid]; await kartYukle(pid); ciz();
    }
    s.mesaj = s.dur ? P('agentStopped') : P('agentDone', yapilan);
  }catch(err){ s.mesaj = err.message; }
  s.bitti = true; delete kartCache[pid]; await kartYukle(pid); ciz();
}
/* the cards' live log: one round at a time (an interval let slow rounds pile up), and the panel is drawn again only
   when what it shows changed: a redraw for nothing replaced the buttons under the person's click (CI 40479104060) */
function gunlukIzle(){ if(gunZ) return;
  const tur = async()=>{ if(!window.planEkrani()){ gunZ = null; return; }
    const once = JSON.stringify([kartCache, gunCache, kokCache]);
    for(const pid of Object.keys(kartCache)) await kartYukle(pid);
    const f = document.activeElement, yaziyor = f && f.closest('#icerik') && /^(INPUT|TEXTAREA|SELECT)$/.test(f.tagName);
    if(!yaziyor && JSON.stringify([kartCache, gunCache, kokCache]) !== once) ciz();
    gunZ = setTimeout(tur, 2500); };
  gunZ = setTimeout(tur, 2500); }
function teslimHtml(x, k){  // d12: the first delivery list, an objection past the limit, the build order riskiest first
  const t = k.ilk_teslim; if(!t || !t.sayi) return '';
  const byId = Object.fromEntries(t.liste.map(i=>[i.id, i])), id = esc(x.id);
  return `<div class="pl-ilk-teslim" style="margin-top:12px"><div class="etiket" style="margin-bottom:6px">${P('teslimBaslik')} · ${t.sayi}/${t.sinir}</div>
    ${t.fazla && k.kapsam_karar!=='devam'?`<div class="sol-cizgi sari-c pl-teslim-itiraz" role="alert" style="font-size:var(--t-4)">${P('teslimItiraz', t.sayi, t.sinir)}
      <div class="soluk" style="font-size:var(--t-3);margin-top:4px">${P('teslimKes')}: ${t.kes.map(i=>esc(i.ne)).join(', ')}</div>
      <div class="dugmeler" style="margin:6px 0 0"><button class="dug kucuk" data-plkapsam="kes" data-id="${id}">${P('teslimKesUygula')}</button><button class="cip kucuk" data-plkapsam="devam" data-id="${id}">${P('teslimDevam')}</button></div></div>`:''}
    ${t.fazla && k.kapsam_karar==='devam'?`<div class="soluk pl-teslim-devam" style="font-size:var(--t-3)">${P('teslimDevamNot')}</div>`:''}
    <div class="soluk" style="font-size:var(--t-3);margin:6px 0 2px">${P('teslimSira')}</div>
    <ol class="pl-teslim-sira" style="margin:0;padding-left:20px;font-size:var(--t-4)">${t.sira.map(i=>byId[i]).map(i=>`<li>${esc(i.ne)}${(i.risk.neden||[]).map(n=>` <span class="cip kucuk sari-c">${P('risk_'+n)}</span>`).join('')}</li>`).join('')}</ol>
    <details style="margin-top:6px"><summary class="etiket">${P('teslimDuzenle')}</summary><textarea id="pl-teslim-${id}" rows="5" aria-label="${esc(P('teslimDuzenle'))}" style="width:100%">${esc(t.liste.map(i=>i.ne).join('\n'))}</textarea>
      <button class="cip kucuk" data-plkapsam="liste" data-id="${id}">${P('teslimKaydet')}</button></details></div>`;
}
function planHtml(x){
  const V = x.surumler||[], s = V[V.length-1], k = (s||{}).kart||{}, u = (s||{}).usta||{} /* stored field name of older plan data; never shown */, M = k.malzeme||[], D = x.malzeme_durum||{};
  const sen = M.filter(m=>(m.kim==='SEN'||m.who==='owner')), bitti = sen.filter(m=>(D[m.id]||{}).durum).length;
  return `<div class="panel" style="margin-bottom:18px" id="pl-${esc(x.id)}">
    <div class="ust-sira"><span class="etiket">${esc(String(x.tarih||'').slice(5,16).replace('T',' '))}</span>${durumCip(x.durum)}${V.length?`<span class="cip kucuk durgun">${P('surum', V.length)}</span>`:''}
      ${kontrolCip(s)}${x.durum==='acildi'&&sen.length?`<span class="cip kucuk durgun">${P('ilerleme', bitti, sen.length)}</span>`:''}</div>
    <div class="b-orta" style="font-size:var(--t-6);margin-top:4px">${esc(x.baslik||'')}</div>
    <div class="soluk" style="font-size:var(--t-3);margin-top:2px">“${esc(kisalt(x.hayal,300))}”${x.link?` <a class="cip kucuk" href="${esc(x.link)}" target="_blank" rel="noopener noreferrer">↗</a>`:''}${x.kaynak&&x.kaynak!=='yeni'?` · ${P('kaynak')}: ${esc(x.kaynak)}`:''}</div>
    ${x.baslangic&&x.baslangic!=='net'?`<span class="cip kucuk durgun pl-baslangic" style="margin-top:6px">${P('basEtiket')}: ${P('bas_'+x.baslangic)}</span>`:''}
    ${x.baslangic_uyari?`<div class="sol-cizgi sari-c pl-bas-uyari" role="note" style="margin-top:8px;font-size:var(--t-4)">${x.baslangic_uyari.kod==='yok'?P('basYok'):P('basVar', P('bas_'+x.baslangic), x.baslangic_uyari.plan, x.baslangic_uyari.dosya)}</div>`:''}
    ${u.not?`<div class="soluk" style="font-size:var(--t-3);margin-top:4px">Ajan: ${esc(u.not)}</div>`:''}
    ${x.durum==='hata'?`<div class="sol-cizgi kir-c" style="margin-top:8px;font-size:var(--t-4)">${esc(x.hata||'')}<div><button class="cip kucuk" data-plis="yeniden" data-id="${esc(x.id)}">${P('tekrar')}</button></div></div>`:''}
    ${x.durum==='soru'?sorularHtml(x):''}
    ${x.ajan_istegi?`<div class="soluk" style="font-size:var(--t-3);margin-top:6px">${P('ajanPlanliyor')}</div>`:''}
    ${iskeletHtml(k, x)}
    ${['soru','hazir'].includes(x.durum)?teslimHtml(x, k):''}
    ${(x.gecen_sonuc||[]).length?`<div class="sol-cizgi" data-gecen-sonuc style="margin-top:8px;font-size:var(--t-3)"><b>${esc(P('gecenSonuc'))}</b>${x.gecen_sonuc.map(r=>`<div>${esc(P('gecenSatir',r.yer,r.izlenme))}</div>`).join('')}</div>`:''}
    ${citaHtml(x, k)}
    ${(k.style||k.stil) && x.durum!=='acildi' ? (x.stil_kilit ? `<span class="cip kucuk durgun an-c" style="margin-top:8px">${P('stilKilitli')}</span>` : `<button class="cip kucuk" style="margin-top:8px" data-plstil="${esc(x.id)}">${P('stilKilit')}</button>`) : ''}
    ${s&&(k.master_prompt||(k.items||k.malzeme||[]).length)?kartHtml(x, k, true):''}
    ${(x.notlar||[]).length?`<details style="margin-top:12px"><summary class="etiket">${P('notlar')} (${x.notlar.length})</summary>${x.notlar.map(n=>`<div class="sol-cizgi" style="font-size:var(--t-3)">${esc(String(n.tarih).slice(5,16).replace('T',' '))} · v${esc(n.surum)} → ${esc(n.metin)}</div>`).join('')}</details>`:''}
    ${V.length>1?`<details style="margin-top:12px"><summary class="etiket">${P('surumler')} (${V.length-1})</summary>${V.slice(0,-1).reverse().map(v=>`<details style="margin:6px 0 0 10px"><summary class="etiket">${P('surum', v.no)} · ${esc(String(v.tarih).slice(5,16).replace('T',' '))}${(v.notlar||[]).length?' · '+esc(kisalt(v.notlar.join(' / '),80)):''}</summary>${kartHtml(x, v.kart||{}, false)}</details>`).join('')}</details>`:''}
    ${x.durum==='acildi'?`<div class="sol-cizgi an-c" style="margin-top:10px;font-size:var(--t-4)">${P('isAcildi')}</div>${kartlarHtml(x)}`:''}
    ${['hazir','acildi'].includes(x.durum)?`<div style="margin-top:12px;display:grid;gap:6px"><textarea id="pl-not-${esc(x.id)}" rows="2" aria-label="${esc(P('duzelt'))}" placeholder="${esc(P('duzeltPh'))}"></textarea>
      ${x.durum==='hazir'?olcuHtml(x, k) + ozenIsHtml(x, k):''}
      <div class="dugmeler" style="margin:0"><button class="dug kucuk ikinci" data-plis="duzelt" data-id="${esc(x.id)}">${P('duzelt')}</button>${x.durum==='hazir'?`<button class="dug yesil kucuk" data-plis="isac" data-id="${esc(x.id)}" ${(olcuTaslak[x.id] ?? ((k.olcu||{}).ne||'')).trim()?'':'disabled aria-disabled="true"'}>${P('isac')}</button>`:''}<button class="cip kucuk" data-plis="arsiv" data-id="${esc(x.id)}">${P('arsivle')}</button></div></div>`:''}</div>`;
}
// Tur 23: a plan is shown on the first screen (bolumler/yeni.js) and, for old links, under Content › Plan desk
/* Y31 + PROG-2: a plan not yet approved lives on the server; the New job page lists it after a reload or a page change.
   "Remove from list" archives it, nothing is deleted. Empty list = nothing on screen. */
window.planYarim = () => {
  const L = (V.planlar||[]).filter(x => !['acildi','arsiv'].includes(x.durum) && x.hayal).slice(-5).reverse(), Y = YARIM[A.dil] || YARIM.tr;
  if(!L.length) return '';
  return `<section class="yn-yarim" data-rota="yn-yarim" aria-labelledby="yn-yarim-bas" style="margin-top:var(--b-4)"><h2 class="b-kucuk" id="yn-yarim-bas">${esc(Y.bas)}</h2>${L.map(x => `<div class="panel" style="display:flex;align-items:center;gap:var(--b-3);margin-top:var(--b-2);padding:10px 12px"><div style="flex:1;min-width:0"><b style="display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${esc(x.hayal)}">${esc(x.hayal)}</b><span class="soluk" style="font-size:var(--t-3)">${esc(Y[x.durum] || Y.diger)}</span></div><button type="button" class="dug kucuk" data-plyarim="${esc(x.id)}">${esc(Y.devam)}</button><button type="button" class="metin-dug" data-plis="arsiv" data-id="${esc(x.id)}">${esc(Y.cikar)}</button></div>`).join('')}</section>`;
};
window.planEkrani = () => sekme === 'yeni' || (sekme === 'icerik' && altSecili('icerik') === 'plan');
window.planQuestions = sorularHtml;  // the New job page asks the same questions on itself (owner 28 Oct)
window.planKart = x => { if(/hazirlaniyor/.test(x.durum)) bekle(); if(x.durum === 'acildi') gunlukIzle(); return planHtml(x); };
window.planMasasi = function(){
  const L = (V.planlar||[]).filter(x=>x.durum!=='arsiv').slice().reverse();
  if(L.some(x=>/hazirlaniyor/.test(x.durum))) bekle();
  if(L.some(x=>x.durum==='acildi')) gunlukIzle();
  return form() + (L.length ? L.map(planHtml).join('') : `<div class="bos">${P('yok')}</div>`);
};
let bekZ = null;
function bekle(){ if(bekZ) return; bekZ = setTimeout(async()=>{ bekZ = null; if(window.planEkrani()){ await tazele(true); } }, 8000); }
/* From a card (Content idea, Radar find, report) "Plan with this": the dream box opens filled with the source */
window.planDugme = (b) => `<button class="cip kucuk" data-plkaynak='${esc(JSON.stringify({baslik:String(b.baslik||'').slice(0,200), url:b.url||'', id:String(b.id||'').slice(0,60), ozet:String(b.ozet||'').slice(0,600)}))}'>${P('planlaBuIle')}</button>`;
document.addEventListener('click', async e => {
  const t = e.target.closest('[data-plyarim],[data-plozen],[data-plkapsam],[data-plbas],[data-plstil],[data-plyeni],[data-plsec],[data-plcevapgonder],[data-plis],[data-plmalz],[data-plkaynak],[data-medyaklasor2],[data-plproje],[data-olcbagla],[data-olcoku],[data-olccevap],[data-plbitti],[data-plcitaekle],[data-plyayin],[data-pltaslak],[data-plkod],[data-plkodhepsi],[data-plyapim],[data-plyapimac],[data-plguncel],[data-plcitatopla],[data-plkokkaydet],[data-plkokkarar],[data-plkokbirim],[data-plajan],[data-plajandur],[data-plajanonay]'); if(!t) return;
  e.stopPropagation(); e.preventDefault();
  try{
    const olcTazele = () => { Object.keys(kartCache).forEach(k=>delete kartCache[k]); return tazele(true); };
    if(t.dataset.plyarim){ window.yeniPlan = t.dataset.plyarim; window.yeniCumle = '';
      // back from the list: the page has no answer of its own yet on who can write this plan
      fetch('/api/v2/assistant/brain?proje=').then(r => r.json()).then(j => { const d = j.data || {}, s = d.secilen, ok = !!s && s.tur !== 'mcp'; window.newBrain = {ready: ok, ad: s ? s.ad : '', kurulum: ok ? null : d.kurulum}; ciz(); }).catch(() => {});
      return ciz(); }
    if(t.dataset.plozen){ ozenSec[t.dataset.plid] = t.dataset.plozen; document.querySelectorAll(`[data-plozen][data-plid="${CSS.escape(t.dataset.plid)}"]`).forEach(b => b.setAttribute('aria-checked', String(b === t))); return; }
    if(t.dataset.pltaslak){ const id = t.dataset.pltaslak, n = Number((document.getElementById('pl-den-'+id)||{}).value||4);
      const d = await api('/api/v2/plan/preview-approval', {work_id:id, deneme:n}); delete denemeTaslak[id]; tost(d.korunan.tl==null ? P('korunanYok') : P('korundu', R(d.korunan.tl))); return olcTazele(); }
    if(t.dataset.plkod){ t.disabled = true; const r = await api('/api/v2/code-step/run', {work_id:t.dataset.plkod}); tost(P('k_'+r.durum) + ': ' + ((r.ozet||{})[A.dil]||(r.ozet||{}).tr||'')); return olcTazele(); }
    if(t.dataset.plkodhepsi){ t.disabled = true; const r = await api('/api/v2/code-step/plan', {plan_id:t.dataset.plkodhepsi}); tost(P('kodBitti', r.sonuclar.filter(s=>s.durum==='gecti').length, r.sonuclar.length)); return olcTazele(); }
    if(t.dataset.plguncel){ await api('/api/v2/root/current', {work_id:t.dataset.plguncel}); tost(T('kaydedildi')); return olcTazele(); }
    if(t.dataset.plajan){ t.disabled = true; agentRun(t.dataset.plajan); return; }
    if(t.dataset.plajandur){ const s = agentGo[t.dataset.plajandur]; if(s){ s.dur = true; t.disabled = true; if(s.oturum) await api('/api/v2/executor/stop', {oturum: s.oturum}); } return; }
    if(t.dataset.plajanonay){ t.disabled = true; await api('/api/v2/approval', t.dataset.plajanonay === 'onayla' ? {id: t.dataset.id, karar: 'onayla'} : {id: t.dataset.id, karar: 'reddet', not: P('agentReject')}); return; }
    if(t.dataset.plyapim){ t.disabled = true; const id = t.dataset.plyapim, r = await api('/api/v2/production-desk/create', {plan_id:id});
      productionReady.add(id);
      // 28 Oct: the desktop window opens no new tab (a blob page never showed): the system opens the saved file there
      if(window.ELLIPIX_MASAUSTU) api('/api/v2/production-desk/open', {plan_id:id, ne:'dosya'}).catch(()=>{});
      else if(r.sayfa_html){ const u = URL.createObjectURL(new Blob([r.sayfa_html], {type:'text/html'})); window.open(u, '_blank', 'noopener'); setTimeout(()=>URL.revokeObjectURL(u), 60000); }
      tost(P('yapimOldu', (P('yapimDurum')||{})[r.durum] || r.durum, r.eski)); return olcTazele(); }
    if(t.dataset.plyapimac){ await api('/api/v2/production-desk/open', {plan_id:t.dataset.id, ne:t.dataset.plyapimac}); return; }
    if(t.dataset.plcitatopla){ t.disabled = true; const r = await api('/api/v2/plan/bar-collect', {plan_id:t.dataset.plcitatopla}); tost(r.eklenen ? P('citaToplandi', r.eklenen) : P('citaToplanamadi')); return tazele(true); }
    if(t.dataset.plkokkaydet){ const id = t.dataset.plkokkaydet, x = (V.planlar||[]).find(y=>y.id===id) || {}, alanlar = {};
      document.querySelectorAll(`[data-plkokalan][data-id="${CSS.escape(id)}"]`).forEach(i=>{ alanlar[i.dataset.plkokalan] = i.value; });
      const r = await api('/api/v2/root/save', {proje:x.proje, alanlar, ...(kokBirim[id]?{birimler:kokBirim[id]}:{})}); Object.keys(kokTaslak).forEach(k=>{ if(k.startsWith(id+'|')) delete kokTaslak[k]; }); delete kokBirim[id]; tost(P('kokKaydedildi', (r.eskiyen||[]).length)); return olcTazele(); }
    if(t.dataset.plkokbirim){ const id = t.dataset.id, L = (kokBirim[id] = kokBirimleri(id).map(b=>({...b}))), i = Number(t.dataset.i), ne = t.dataset.plkokbirim;
      if(ne==='ekle'){ const g = document.getElementById('pl-kokyeni-'+id), ad = ((g||{}).value||'').trim(); if(!ad){ if(g) g.focus(); return; } L.push({ad}); }
      else if(ne==='cikar') L.splice(i, 1);
      else { const j = ne==='yukari' ? i-1 : i+1; if(j<0 || j>=L.length) return; [L[i], L[j]] = [L[j], L[i]]; }
      await ciz(); const odak = ne==='ekle' ? document.getElementById('pl-kokyeni-'+id) : document.querySelector(`[data-plkokbirimad="${ne==='yukari'?i-1:ne==='asagi'?i+1:Math.min(i, L.length-1)}"][data-id="${CSS.escape(id)}"]`); if(odak) odak.focus(); return; }
    if(t.dataset.plkokkarar){ const x = (V.planlar||[]).find(y=>y.id===t.dataset.id) || {};
      await api('/api/v2/root/decision', {proje:x.proje, oneri_id:t.dataset.plkokkarar, kabul:t.dataset.kabul==='1'}); tost(T('kaydedildi')); return olcTazele(); }
    if(t.dataset.plbitti){ await api('/api/v2/card/accept', {work_id:t.dataset.plbitti, karar:'kabul'}); tost(T('kaydedildi')); return olcTazele(); }
    if(t.dataset.olcbagla){ const id = t.dataset.olcbagla, adres = ((document.querySelector(`[data-olcadres="${CSS.escape(id)}"]`)||{}).value||'').trim(), h = (document.querySelector(`[data-olchedef="${CSS.escape(id)}"]`)||{}).value;
      await api('/api/v2/plan/measure', {work_id:id, adres, ...(h!==''&&h!=null?{hedef_sayi:Number(h)}:{})}); delete olcTaslak['a'+id]; delete olcTaslak['h'+id]; tost(T('kaydedildi')); return olcTazele(); }
    if(t.dataset.olcoku){ const d = await api('/api/v2/plan/measure', {work_id:t.dataset.olcoku, oku:true}); tost(d.tuttu!==undefined ? P('sonucKayit') : P('okundu', sayiYaz(d.reading))); return olcTazele(); }
    if(t.dataset.olccevap){ const id = t.dataset.olccevap, alan = document.getElementById('pl-olcg-'+id), gercek = ((alan||{}).value||'').trim();
      if(!gercek){ if(alan){ alan.setAttribute('aria-invalid','true'); alan.focus(); } return tost(P('neOlduGerek')); }
      await api('/api/v2/plan/measure', {work_id:id, gercek, tuttu:t.dataset.deger==='1'}); delete olcTaslak['g'+id]; tost(P('sonucKayit')); return olcTazele(); }
    if(t.dataset.plproje){ window.projeOdak = t.dataset.plproje; return git('projeler', 'projeler'); }
    if(t.dataset.plcitaekle){ const id = t.dataset.plcitaekle, a = f => ((document.querySelector(`[data-plcita="${f}"][data-id="${CSS.escape(id)}"]`)||{}).value||'').trim();
      const sayi = a('sayi'); if(!a('link') || !a('kaynak') || !a('tarih') || sayi==='' || !a('olcu')) return tost(P('citaEksik'));
      const o = {link:a('link'), kaynak:a('kaynak'), tarih:a('tarih'), olculer:{[a('olcu')]: Number(sayi)}, araclar:a('araclar').split(',').map(s=>s.trim()).filter(Boolean)};
      const d = await api('/api/v2/plan/bar', {plan_id:id, ornekler:[o]});
      const r = (d.reddedilen||[]).find(y=>y.link===o.link); if(!r) Object.keys(citaTaslak).forEach(k=>{ if(k.startsWith(id+'|')) delete citaTaslak[k]; }); if(r) tost(P('citaRed') + ': ' + (r.sorunlar||[]).join(' · ')); else tost(P('citaEklendi', d.gercek, d.en_az)); return tazele(true); }
    if(t.dataset.plyayin){ const id = t.dataset.plyayin, link = ((document.getElementById('pl-yayin-'+id)||{}).value||'').trim();
      const d = await api('/api/v2/plan/publish', {plan_id:id, link}); delete kartCache[id]; tost(P('yayinGitti', d.started.length)); return tazele(true); }
    if(t.dataset.plstil){ await api('/api/v2/plan/style-lock', {plan_id:t.dataset.plstil}); tost(T('kaydedildi')); return tazele(true); }
    if(t.dataset.plkaynak){ const b = JSON.parse(t.dataset.plkaynak); window.plOn = b; git('icerik','plan'); setTimeout(()=>{ const h = document.getElementById('pl-hayal'), l = document.getElementById('pl-link'); if(h){ h.value = b.baslik + '\n'; h.focus(); } if(l && b.url) l.value = b.url; }, 60); return; }
    if(t.dataset.medyaklasor2){ await post('/api/v2/folder-open', {k:'projeler', p:t.dataset.medyaklasor2}); return; }
    if(t.dataset.plkapsam){ const id = t.dataset.id, k = t.dataset.plkapsam, b = {plan_id:id};
      if(k==='liste'){ b.liste = ((document.getElementById('pl-teslim-'+id)||{}).value||'').split(/\r?\n/).map(s=>s.trim()).filter(Boolean); if(!b.liste.length) return tost(P('teslimBos')); } else b.karar = k;
      await api('/api/v2/plan/scope', b); tost(T('kaydedildi')); return tazele(true); }
    if(t.dataset.plbas){ plBas = t.dataset.plbas;  // no redraw: the dream box keeps what is typed
      document.querySelectorAll('[data-plbas]').forEach(b=>{ const on = b.dataset.plbas===plBas; b.setAttribute('aria-pressed', String(on)); b.classList.toggle('an-c', on); });
      const ip = document.getElementById('pl-bas-ipucu'); if(ip) ip.textContent = P('basIpucu_'+plBas); return; }
    if(t.dataset.plyeni){ const h = (document.getElementById('pl-hayal')||{}).value||''; if(h.trim().length < 8 && plBas!=='fikir_yok') return tost(P('hayalKisa'));
      const on = window.plOn || null;
      const d = await api('/api/v2/plan/dream', {hayal:h, baslangic:plBas, link:(document.getElementById('pl-link')||{}).value||'', kaynak:on?(on.id||'kart'):'yeni'});
      for(const id of ['pl-hayal', 'pl-link']){ const x = document.getElementById(id); if(x) x.value = ''; }  // planned: the form starts empty
      plEk.length = 0; window.plOn = null; tost(P('iskeletGeldi', d.ms)); return tazele(true); }
    if(t.dataset.plsec){ const [id, i] = t.dataset.plsec.split('|'); (cevap[id] ||= {})[i] = t.dataset.deger; return ciz(); }
    if(t.dataset.plcevapgonder){ const id = t.dataset.plcevapgonder; const c = {...(cevap[id]||{})};
      document.querySelectorAll(`[data-plcevap^="${CSS.escape(id)}|"]`).forEach(i=>{ const n = i.dataset.plcevap.split('|')[1]; if(i.value.trim()) c[n] = i.value.trim(); });
      const p = (V.planlar||[]).find(y=>y.id===id) || {sorular:[]}; const byId = {};
      p.sorular.forEach((q, n)=>{ if(!(n in c) && !q.cevap && oneri(q)) c[n] = oneri(q); });  // untouched = the recommended choice shown selected
      Object.entries(c).forEach(([n, v])=>{ const q = p.sorular[+n]; if(q) byId[q.id || n] = {secim:v}; });
      await api('/api/v2/plan/answer', {plan_id:id, cevaplar:byId, dil:A.dil}); delete cevap[id]; tost(T('kaydedildi')); return tazele(true); }
    if(t.dataset.plmalz){ const [id, mid] = t.dataset.plmalz.split('|'); await post('/api/v2/plan', {islem:'malzeme', id, mid, durum:t.dataset.deger}); tost(T('kaydedildi')); return tazele(true); }
    if(t.dataset.plis){ const id = t.dataset.id, isl = t.dataset.plis;
      if(isl==='duzelt'){ const n = ((document.getElementById('pl-not-'+id)||{}).value||'').trim(); if(n.length < 3) return tost(P('duzeltPh')); await api('/api/v2/plan/fix', {plan_id:id, not:n, dil:A.dil}); tost(T('kaydedildi')); return tazele(true); }
      if(isl==='isac'){ const alan = document.getElementById('pl-olcu-'+id), ne = ((alan||{}).value||'').trim();
        if(!ne){ if(alan){ alan.setAttribute('aria-invalid','true'); alan.focus(); } return tost(P('olcuGerek')); }
        const p = (V.planlar||[]).find(y=>y.id===id) || {}, sk = ((p.surumler||[]).slice(-1)[0]||{}).kart||{}, o = sk.olcu||{};
        // K6: the board's own words before the server's refusal (its message + API hint was too long, so the generic error showed)
        const pf = (sk.cita||{}).pafta; if(pf && !pf.tamam){ const l = document.querySelector(`[data-plcita="link"][data-id="${CSS.escape(id)}"]`); if(l) l.focus(); return tost(P('barNeeded', pf.gercek||0, pf.en_az||0)); }
        if(!confirm(P('isacSor'))) return;
        const sa = document.getElementById('pl-sure-'+id), z = sa ? sureler(sa.value) : (o.ne_zaman||['48sa','7g']);
        if(!z.length || !z.every(v=>SURE_RE.test(v))){ if(sa){ sa.setAttribute('aria-invalid','true'); sa.focus(); } return tost(P('olcuSureHata')); }
        const d = await api('/api/v2/plan/approve', {plan_id:id, biz_uretelim:[...(bizSec[id]||[])], olcu:{ne, ne_zaman:z, kaynak:o.kaynak||'beyan'}, ...(ozenSec[id] ? {ozen:ozenSec[id]} : {})}); delete olcuTaslak[id]; delete sureTaslak[id]; delete kartCache[id]; tost(P('onaylandi', d.cards.length)); return tazele(true); }
      await post('/api/v2/plan', {islem:isl, id, not:((document.getElementById('pl-not-'+id)||{}).value||'').trim()}); tost(T('kaydedildi')); return tazele(true); }
  }catch(err){ tost(err.message && err.message.length < 200 ? err.message : T('hata')); }
}, true);
document.addEventListener('input', e => { const d = e.target.dataset || {};
  if(d.plcita){ citaTaslak[d.id+'|'+d.plcita] = e.target.value; return; }
  if(d.plkokalan){ kokTaslak[d.id+'|'+d.plkokalan] = e.target.value; return; }
  if(d.plkokbirimad){ const L = (kokBirim[d.id] ||= kokBirimleri(d.id).map(b=>({...b}))); L[Number(d.plkokbirimad)].ad = e.target.value; return; }
  if(d.pldeneme){ denemeTaslak[d.pldeneme] = e.target.value; return; }
  if(d.plsure){ sureTaslak[d.plsure] = e.target.value; e.target.setAttribute('aria-invalid', String(!sureler(e.target.value).every(v=>SURE_RE.test(v)))); return; }
  if(d.olcgercek || d.olcadres || d.olchedef){ olcTaslak[(d.olcgercek?'g':d.olcadres?'a':'h') + (d.olcgercek||d.olcadres||d.olchedef)] = e.target.value; return; }
  const id = d.plolcu; if(!id) return;
  olcuTaslak[id] = e.target.value; const bos = !e.target.value.trim(); e.target.setAttribute('aria-invalid', String(bos));
  const b = document.querySelector(`[data-plis="isac"][data-id="${CSS.escape(id)}"]`); if(b){ b.disabled = bos; b.setAttribute('aria-disabled', String(bos)); } });
document.addEventListener('change', e => { const b = e.target.dataset && e.target.dataset.plbiz; if(b){ const [pid, kid] = b.split('|'); const S = (bizSec[pid] ||= new Set()); e.target.checked ? S.add(kid) : S.delete(kid); return; } if(e.target.id !== 'pl-dosya') return;
  [...e.target.files].filter(x=>x.type.startsWith('image/')).slice(0,6).forEach(x=>{ const rd = new FileReader(); rd.onload = () => { plEk.push(rd.result); const h = document.getElementById('pl-hayal'), v = h && h.value; ciz().then(()=>{ const h2 = document.getElementById('pl-hayal'); if(h2 && v) h2.value = v; }); }; rd.readAsDataURL(x); }); });
})();
