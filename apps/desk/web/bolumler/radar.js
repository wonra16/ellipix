/* Ellipix · RADAR section · Radar's important finds (score 9-10, with their outcome), run Radar now, Radar reports.
   Add to a personal source (inbox) + add to a shared project (voluntary contribution queue). */
sozlukEkle({
en:{ b_radar:'Radar', n_radar:'New tools and ideas, every day. Scans run only on what is yours: this computer, your connected agent or your own key. Our server never scans.',
  rd_onemli:'Strongest finds', rd_rapor:'Radar reports',
  radarBugun:n=>`Night of ${n} · score 9-10 · each one shows where it went`, ilkBiz:'Early, evidenced', akibetYok:'not processed yet', alinmadi:'not taken', iseDondu:'became a job', kartKayit:'card / record',
  islenmedi:n=>`${n} not processed yet`, hepsiIslendi:'all processed', tara:'🔎 Run radar now', taraniyor:'Radar running…',
  taraAlt:'Scans every layer now without waiting for the night (official blogs, pioneer regional feeds, rising GitHub, Hugging Face, news; Reddit only if you switch it on). Does not overwrite the night report.',
  taraBasladi:'Radar started. The report appears in the list when done (~3-10 min).', sonTarama:t=>`last manual scan: ${t}`, radarYok:'No strong finds tonight.',
  rd_gundem:'Trending now', gd_alt:'What people search and read right now (Google Trends TR/US + top news TR), refreshed every 2 h. Press "Make content" on any item.', gd_yok:'Agenda not loaded yet (refreshes in the background).', gd_alan:l=>`Your field: ${l}. What is outside it waits in the folded box below.`, gd_alanYok:'You have not picked your field yet, so everything is shown except politics, court, sport, betting and accident news.', gd_alanSec:'Pick your field', gd_g_trend:'Trending', gd_g_haber:'News', gd_elenen:n=>`Filtered out (${n})`, gd_elek:{'siyaset':'politics', 'yargı / suç':'court and crime', 'spor':'sport', 'bahis':'betting', 'kaza / ölüm / hava':'accidents and weather', 'ekonomi':'prices and money', 'alan_disi':'outside your field'},
  icerikYap:'Make content with this', icerikGitti:'Idea cards are in Content > Ideas.', bizde:'we have', bizdeYok:'not in our knowledge', kanit:'evidence', ilkPuan:'first score', nedenPuan:'Why this score', dagilim:'Score spread today', sisti:p=>`${p}% are 9-10: scale inflated, check`, haber:'News', sonGece:'last night scan', sonElle:'last manual scan',
  rd_hizli:'Quick scan', hz_alt:'Leave only what you want scanned: links, a topic, screenshots. Only these are scanned, nothing else. A topic is searched across open sources (Hacker News, GitHub, news, Hugging Face); every page passes the safety gate and is traced to its first source.',
  hz_ph:'Paste links or write the topic (one per line)…', hz_resim:'Add image', hz_ipucu:'Paste (Ctrl+V) or drop screenshots here', hz_tara:'🔎 Scan now', hz_gitti:'Scan started: first result in ~1-3 min.', hz_bos:'Leave a link, text or image first.',
  hz_ajan:'Research with my agent', hz_ajanAlt:'Your connected agent researches this question with its own tools; the answer comes here with its sources.', hz_ajanYine:'Research again', hz_ajanKosuyor:a=>`${a} is researching. The answer comes here with its sources.`, hz_ajanGitti:a=>`${a} started researching.`, rd_olcusuz:'I do not know what you care about yet, so these scores measure how strong a finding is, not how useful it is to you. Add a topic and I will score by it.', rd_olcusuzGit:'Add a topic',
  hz_liste:'Scans', hz_yok:'No scans yet.', hz_ne:'What we can do', hz_kalite:'Where quality rises', hz_yanlis:'What we do wrong', hz_deneme:'1 short trial', hz_kanit:'Evidence', hz_guven:'Trust and gaps', hz_bulgular:'What stands out', hz_anladim:'Understood as:', hz_aradim:'searched:', hz_senin:'For you:', hz_dene:'A small first step:', hz_bakilamadi:'Could not check (look with your own session):', hz_rapor:'Report', hz_kart:'Card', hz_usta:'Review', hz_supheli:'suspicious · read as data',
  kn_son:'Last scan', kn_tarandi:'items scanned', kn_iyi:'good', kn_guclu:'strong', kn_kart:'Knowledge cards', kn_kapi:'Safety gate',
  kn_kaynakEkle:'+ Add source', kn_tur:'Type', kn_deger:'Channel URL / subreddit / search words', kn_kad:'Name (optional)', kn_plan:n=>`Next scan: ${n} sources`, kn_anahtarDuz:'✎ keywords', kn_anahtarKaydet:'Save keywords',
  rd_konular:'Followed topics', kn_alt:'Everything the radar and research follow. Stop, continue or cancel any row: stopped and cancelled topics are really skipped by the night radar, the research queue and daily routines.',
  kn_senin:'Your topics', kn_otopsi:'Research queue (deep dives)', kn_kaynak:'Radar sources', kn_ekle:'+ New topic', kn_ad:'Topic (e.g. Vartolu)', kn_anahtar:'Keywords, comma separated', kn_ekleDug:'Add',
  rd_enZayif:'weakest:', rd_olc:{alaka:'Relevance', kanit:'Evidence', tazelik:'Freshness', uygulanabilirlik:'Doability', firsat:'Opportunity'}, rd_ayrinti:'Score detail and dispute', rd_yuksek:'too high', rd_dusuk:'too low', rd_itirazAlt:'↓ = too high, ↑ = too low. Your dispute changes this card now and teaches the Radar.', rd_itirazEdildi:'you disputed',
  rd_o_alaka:'Relevance', rd_o_kanit:'Evidence', rd_o_tazelik:'Freshness', rd_o_uygulanabilirlik:'Doability', rd_o_firsat:'Opportunity',
  rd_izle:'Watch', rd_atla:'Skip', rd_sessiz:'Mute source', rd_gun:g=>`${g} days`, rd_suresiz:'no end',
  rd_n_zaten_biliyordum:'already knew', rd_n_alanim_degil:'not my field', rd_n_kanit_zayif:'weak evidence', rd_n_bayat:'stale', rd_n_baska:'other',
  rd_s_bugun:'look today', rd_s_konu:k=>`changed in “${k}”`, rd_s_farkli:'off the beaten path', rd_s_guclu:'strong',
  rd_diger:n=>`${n} more cards`, rd_sessizde:n=>`${n} cards hidden by your mutes (Followed topics › How the Radar knows you)`,
  rd_tanir:'How the Radar knows you', rd_tanirAlt:(n,g)=>n>=g?`${n} signals: the Radar now weighs your sources by them.`:`I do not know you yet: ${n}/${g} signals (skip, save, watch, worked). Until then cards are not personalised.`,
  rd_sevilen:'Sources you use', rd_sevilmeyen:'Sources you skip', rd_unut:'Forget', rd_sessizler:'Muted', rd_ac:'Unmute', rd_bitis:t=>t?`until ${t}`:'no end', rd_ilgi:'Interests',
  rd_kaydedildi:'Saved. The Radar learns from it.', rd_izlendi:'Now followed: Radar › Followed topics.',
  rd_kullan:'Use', rd_kullanBaslik:'Use this finding', rd_yeniProje:'Start a new project', rd_projeyeEkle:'Add to a project:', rd_simdiAcik:'open now', rd_baskaProje:'Another project…', rd_projeAra:'Search projects', rd_projeEslesmez:'No matching project',
  rd_projeye:'Turn into a project', rd_projeOldu:p=>`Project "${p}" is open: 3 tasks and the source card.`, rd_cevrildi:'Turned into a project · open',
  rd_teknik:'Technique cards', tk_yap:'Keep as a technique', tk_oldu:'Saved as a technique card. Plans of matching jobs will use it.', tk_alt:'What is worth keeping from your scans. A card that fits a job enters its plan. A trend goes stale in a month, a method in six months, a principle never.', tk_yok:'No cards yet. Press Keep as a technique on a find in Quick scan.', tk_toplandi:'collected', tk_eskir:'goes stale', tk_eskirYok:'does not go stale', tk_bayat:'Stale: it stays here, but no longer enters plans until it is seen again.', tk_arsiv:'Archive', tk_geri:'Bring back', tk_durum:{goruldu:'Seen',sokuldu:'Taken apart',denendi:'Tried here',olculdu:'Measured',hatta:'In use'}, tk_tur:{trend:'Trend',yontem:'Method',ilke:'Principle'}, rd_tuvale:'Add to canvas', rd_begen:'Useful', rd_dahaFazla:'More', rd_tuvaleGitti:'On the canvas as a suggestion: apply it there.', rd_tuvaleEklendi:p=>`Added to the canvas of ${p} as a suggestion.`, rd_ac:'Open',
  rd_neOlur:'What can you do with this', rd_no_neden:'Why now', rd_no_yollar:'Ways', rd_no_maliyet:'Cost', rd_no_risk:'Risk', rd_no_deneme:'Cheapest trial',
  rd_ivmeAlt:'GitHub stars gained per day', rd_nabiz_parliyor:'shining in its first 48 hours', rd_nabiz_kisa_omurlu:'likely short-lived, wait for day two', rd_nabizAlt:'An attention sign from our first 13 days of data, not a forecast; score and order are unchanged.', rd_olcum:'{h} h: {d} ({v}/h)', rd_olcumAlt:'Measured again at 6, 24 and 48 hours after it was first seen: count, gain per hour.', rd_gunKisa:'day', rd_kacirilan:'not in 3 newsletters', rd_kacirilanAlt:'None of three public AI newsletters (TLDR AI, Ben’s Bites, The Rundown AI) carried this.',
  rd_arsiv:'Archive', rd_yarisma:'Competitions', rd_egriler:'Your topics: 30 and 90 days', rd_egriYok:'Follow a topic to see its curve.', rd_son7:(a,b)=>`last 7 days ${a}, the 7 before ${b}`,
  rd_yon_yukseliyor:'rising', rd_yon_dusuyor:'falling', rd_yon_duz:'flat', rd_yon_az:'too few finds yet', rd_kacirilanBas:'Strong finds not in 3 newsletters', rd_arsivBas:'Archive by date',
  rd_yarismaAlt:'Open AI competitions and hackathons from public lists (ML Contests: Kaggle, Hugging Face, Zindi, AIcrowd…; Devpost). Closing within 7 days and touching your interests also come to Today.',
  rd_kalanGun:n=>n<=0?'today':`${n} days left`, rd_yarismaYok:'No open competition found yet (the next scan reads the lists).',
  rd_oturum_bekliyor:(n,h)=>`Waiting: ${n} pages to be read in your own session (${h}), approval card in Today`, rd_bugun3:n=>`Scan of ${n} · calibrated scale (9-10 at most 10%, 8+ at most 25%) · each one shows where it went`, rd_sinyal:'signal · not verified at the source', rd_tart:'disputed', rd_ilk:'First source', rd_ilkYok:'first source: waiting, to be read in your own session', rd_aralik:'range',
  rd_maliyet:(u,k)=>`Free sources: ${u}, unlimited${k?` · sources that need your own paid access: ${k}`:''}`,
  rd_oncu:'Pioneer source suggestions', rd_oncuAlt:'Sites that had the story before everyone else. Nothing is added without your yes.', rd_oncuSatir:(i,p,g)=>`first in ${i} clusters · hit rate ${p}% · median ${g} days ahead`, rd_ekle:'Add',
  rd_eklenti:'Browser extension', rd_eklentiAlt:'While you browse X, YouTube and GitHub, save what you like to Radar with one click. The extension never browses on its own; no names and no X post text are kept.',
  rd_anahtar:'Extension key', rd_kopyala:'Copy', rd_nasil:'How do I do it?', rd_adimlar:k=>`<ol><li>Open <b>chrome://extensions</b> in Chrome and switch on <b>Developer mode</b> (top right).</li><li>Press <b>Load unpacked</b> and choose this folder: <code>${k}</code></li><li>Open the extension's <b>Options</b>, paste the key above, press Save.</li><li>On X, a <b>Save to Radar</b> button appears under each post you see; on YouTube and GitHub, bottom right.</li></ol>`,
  rd_oturum:'your own session', kn_bolge:'Region',
  rd_kimBas:'Who does which scan', rd_kimAlt:'Your agent works with your own subscription or key; no AI cost from us. Public sources need no agent at all.',
  rd_kimGit:'Settings › Scans and agents',
  rd_ekBas:'This scan needs the Chrome extension', rd_ekNeden:'It reads pages with your own logged-in session, only while you are signed in, and it never signs in for you. That is why it runs in your own Chrome, not on our servers.',
  rd_ekKurdum:'I installed it, turn the scan on', rd_ekSimdiDegil:'Not now',
  kd_aktif:'Active', kd_durduruldu:'Stopped', kd_iptal:'Cancelled', kn_durdur:'Stop', kn_kaldir:'Remove', kn_kaldirA:'Leaves the list; kept in the archive', kn_devam:'Continue', kn_iptal:'Cancel', kn_acik:n=>`${n} open in queue`, kn_kapali:n=>`${n} stopped/cancelled`, kn_engel:a=>`skipped: touches “${a}”`, kn_iptalSor:'Cancel this topic? It will not be scanned or researched. (Nothing is deleted.)', kn_tamam:'Saved. Radar and routines will skip it.', kn_kesif:'added by radar'
},
tr:{ b_radar:'Radar', n_radar:'Her gün yeni araçlar ve fikirler. Taramalar yalnız senin kaynaklarınla çalışır: bu bilgisayar, bağlı ajanın ya da kendi anahtarın. Bizim sunucumuz taramaz.',
  rd_onemli:'En güçlü bulgular', rd_rapor:'Radar raporları',
  radarBugun:n=>`${n} gecesi · puan 9-10 · her birinin nereye gittiği görünür`, ilkBiz:'Erken fırsat (kaynaklı)', akibetYok:'henüz işlenmedi', alinmadi:'alınmadı', iseDondu:'işe dönüştü', kartKayit:'kart / kayıt',
  islenmedi:n=>`${n} tanesi henüz işlenmedi`, hepsiIslendi:'hepsi işlendi', tara:'Şimdi tara', taraniyor:'Radar çalışıyor…',
  taraAlt:'Gece taramasını beklemeden bütün katmanları şimdi tarar (resmi bloglar, öncü bölge akışları, GitHub yükselen, Hugging Face, haberler; Reddit yalnız sen açarsan). Gece raporunu ezmez.',
  taraBasladi:'Radar başladı. Bitince rapor listede belirir (~3-10 dk).', sonTarama:t=>`son elle tarama: ${t}`, radarYok:'Bu gece güçlü bulgu yok.',
  rd_gundem:'Gündem', gd_alt:'Şu an aranan ve okunan konular (Google Trends TR/ABD + Türkiye’de en çok okunan haberler), 2 saatte bir tazelenir. Her maddede "Bununla içerik yap".', gd_yok:'Gündem henüz yüklenmedi (arka planda tazeleniyor).', gd_alan:l=>`Senin alanın: ${l}. Dışında kalanlar aşağıda katlı durur.`, gd_alanYok:'Henüz alanını seçmedin; siyaset, mahkeme, spor, bahis ve kaza haberleri dışında her şey gösteriliyor.', gd_alanSec:'Alanını seç', gd_g_trend:'Gündemde', gd_g_haber:'Haberler', gd_elenen:n=>`Elenen (${n})`, gd_elek:{'siyaset':'siyaset', 'yargı / suç':'mahkeme ve suç', 'spor':'spor', 'bahis':'bahis', 'kaza / ölüm / hava':'kaza ve hava', 'ekonomi':'fiyat ve para', 'alan_disi':'alanının dışında'},
  icerikYap:'Bununla içerik yap', icerikGitti:'Fikir kartları İçerik > Fikirler’de.', bizde:'bizde', bizdeYok:'bilgimizde yok', kanit:'kaynak', ilkPuan:'ilk puan', nedenPuan:'Neden bu puan', dagilim:'Bugünkü puan dağılımı', sisti:p=>`%${p}'i 9-10: ölçek şişmiş, kontrol et`, haber:'Haber', sonGece:'son gece taraması', sonElle:'son elle tarama',
  rd_hizli:'Hızlı tarama', hz_alt:'Yalnız taranmasını istediğini bırak: link, konu, ekran görüntüsü. Sadece bunlar taranır, başka hiçbir şey. Konu açık kaynaklarda (Hacker News, GitHub, haberler, Hugging Face) aranır; her sayfa güvenlik kapısından okunur ve ilk kaynağına kadar izlenir.',
  hz_ph:'Linkleri yapıştır ya da konuyu yaz (her satıra bir tane)…', hz_resim:'Görsel ekle', hz_ipucu:'Ekran görüntüsünü yapıştır (Ctrl+V) ya da buraya sürükle', hz_tara:'🔎 Şimdi tara', hz_gitti:'Tarama başladı: ilk sonuç ~1-3 dk.', hz_bos:'Önce link, yazı ya da görsel bırak.',
  hz_ajan:'Ajanımla araştır', hz_ajanAlt:'Bağlı ajanın bu soruyu kendi araçlarıyla araştırır; cevap kaynaklarıyla buraya gelir.', hz_ajanYine:'Yeniden araştırt', hz_ajanKosuyor:a=>`${a} araştırıyor. Cevap kaynaklarıyla buraya gelecek.`, hz_ajanGitti:a=>`${a} araştırmaya başladı.`, rd_olcusuz:'Neyle ilgilendiğini henüz bilmiyorum; bu puanlar bulgunun gücünü ölçüyor, sana yararını değil. Bir konu ekle, ona göre puanlayayım.', rd_olcusuzGit:'Konu ekle',
  hz_liste:'Taramalar', hz_yok:'Henüz tarama yok.', hz_ne:'Bununla ne yaparız', hz_kalite:'Kalite nereye çıkar', hz_yanlis:'Neyi yanlış yapıyoruz', hz_deneme:'1 kısa deneme', hz_kanit:'Kaynak', hz_guven:'Güven ve eksikler', hz_bulgular:'Öne çıkanlar', hz_anladim:'Şöyle anladım:', hz_aradim:'aradıklarım:', hz_senin:'Senin için:', hz_dene:'Küçük bir ilk adım:', hz_bakilamadi:'Bakılamayanlar (kendi oturumunla bakabilirsin):', hz_rapor:'Rapor', hz_kart:'Kart', hz_usta:'Denetim', hz_supheli:'şüpheli · veri olarak okundu',
  kn_son:'En son tarama', kn_tarandi:'bulgu tarandı', kn_iyi:'iyi', kn_guclu:'güçlü', kn_kart:'Bilgi kartı', kn_kapi:'Güvenlik kapısı',
  kn_kaynakEkle:'+ Kaynak ekle', kn_tur:'Tür', kn_deger:'Kanal adresi / subreddit / arama kelimesi', kn_kad:'Ad (isteğe bağlı)', kn_plan:n=>`Sonraki tarama: ${n} kaynak`, kn_anahtarDuz:'✎ anahtar kelime', kn_anahtarKaydet:'Kelimeleri kaydet',
  rd_konular:'Konular', kn_alt:'Radarın ve araştırmanın takip ettiği her şey. Her satırı durdur, devam ettir ya da iptal et: durdurulan ve iptal edilen konular gece radarında, araştırma sırasında ve günlük rutinlerde GERÇEKTEN atlanır.',
  kn_senin:'Senin konuların', kn_otopsi:'Araştırma sırası (derin inceleme)', kn_kaynak:'Radarın taradığı kaynaklar', kn_ekle:'+ Yeni konu', kn_ad:'Konu (ör. Vartolu)', kn_anahtar:'Anahtar kelimeler, virgülle', kn_ekleDug:'Ekle',
  rd_enZayif:'en zayıf:', rd_olc:{alaka:'Alaka', kanit:'Kaynak', tazelik:'Tazelik', uygulanabilirlik:'Uygulanabilirlik', firsat:'Fırsat'}, rd_ayrinti:'Puanın ayrıntısı ve itiraz', rd_yuksek:'fazla yüksek', rd_dusuk:'fazla düşük', rd_itirazAlt:'↓ = fazla yüksek, ↑ = fazla düşük. İtirazın bu kartı hemen değiştirir ve Radar’a öğretir.', rd_itirazEdildi:'itiraz ettin',
  rd_o_alaka:'Alaka', rd_o_kanit:'Kaynak', rd_o_tazelik:'Tazelik', rd_o_uygulanabilirlik:'Uygulanabilirlik', rd_o_firsat:'Fırsat',
  rd_izle:'İzlemeye al', rd_atla:'Atla', rd_sessiz:'Kaynağı sessize al', rd_gun:g=>`${g} gün`, rd_suresiz:'süresiz',
  rd_n_zaten_biliyordum:'zaten biliyordum', rd_n_alanim_degil:'alanım değil', rd_n_kanit_zayif:'kaynağı zayıf', rd_n_bayat:'bayat', rd_n_baska:'başka',
  rd_s_bugun:'bugün bak', rd_s_konu:k=>`“${k}” konusunda değişen`, rd_s_farkli:'alışılmışın dışı', rd_s_guclu:'güçlü',
  rd_diger:n=>`${n} kart daha`, rd_sessizde:n=>`${n} kart sessize aldıkların yüzünden gizli (Takip edilen konular › Radar seni böyle tanıyor)`,
  rd_tanir:'Radar seni böyle tanıyor', rd_tanirAlt:(n,g)=>n>=g?`${n} işaret: Radar kaynaklarını artık bunlara göre tartıyor.`:`Henüz seni tanımıyorum: ${n}/${g} işaret (atla, kaydet, izle, işe yaradı). O zamana kadar kartlar kişiselleşmez.`,
  rd_sevilen:'Kullandığın kaynaklar', rd_sevilmeyen:'Atladığın kaynaklar', rd_unut:'Unut', rd_sessizler:'Sessizdekiler', rd_ac:'Aç', rd_bitis:t=>t?`${t} tarihine kadar`:'süresiz', rd_ilgi:'İlgi alanları',
  rd_kaydedildi:'Kaydedildi. Radar bundan öğrenir.', rd_izlendi:'Takibe alındı: Radar › Takip edilen konular.',
  rd_kullan:'Kullan', rd_kullanBaslik:'Bu bulguyu kullan', rd_yeniProje:'Yeni proje başlat', rd_projeyeEkle:'Projeye ekle:', rd_simdiAcik:'şu an açık', rd_baskaProje:'Başka proje…', rd_projeAra:'Proje ara', rd_projeEslesmez:'Eşleşen proje yok',
  rd_projeye:'Projeye çevir', rd_projeOldu:p=>`"${p}" projesi açıldı: 3 iş ve kaynak kartı.`, rd_cevrildi:'Projeye çevrildi · aç',
  rd_teknik:'Teknik kartları', tk_yap:'Teknik olarak sakla', tk_oldu:'Teknik kartı oldu. Uyan işlerin planı bunu kullanır.', tk_alt:'Taramalarından saklamaya değer olanlar. İşe uyan kart o işin planına girer. Akım bir ayda, yöntem altı ayda eskir, ilke eskimez.', tk_yok:'Henüz kart yok. Hızlı taramadaki bir bulguda Teknik olarak sakla düğmesine bas.', tk_toplandi:'toplandı', tk_eskir:'eskir', tk_eskirYok:'eskimez', tk_bayat:'Eskidi: burada durur, yeniden görülene kadar plana girmez.', tk_arsiv:'Arşivle', tk_geri:'Geri al', tk_durum:{goruldu:'Görüldü',sokuldu:'Söküldü',denendi:'Bizde denendi',olculdu:'Ölçüldü',hatta:'Kullanımda'}, tk_tur:{trend:'Akım',yontem:'Yöntem',ilke:'İlke'}, rd_tuvale:'Tuvale ekle', rd_begen:'İşe yarar', rd_dahaFazla:'Daha fazla', rd_tuvaleGitti:'Tuvalde öneri olarak duruyor: orada uygula.', rd_tuvaleEklendi:p=>`${p} tuvaline öneri olarak eklendi.`, rd_ac:'Aç',
  rd_neOlur:'Bununla ne olur', rd_no_neden:'Neden şimdi', rd_no_yollar:'Yollar', rd_no_maliyet:'Maliyet', rd_no_risk:'Risk', rd_no_deneme:'En ucuz deneme',
  rd_ivmeAlt:'GitHub’da günde kazanılan yıldız', rd_nabiz_parliyor:'ilk 48 saatte parlıyor', rd_nabiz_kisa_omurlu:'büyük ihtimal kısa ömürlü, ikinci günü bekle', rd_nabizAlt:'İlk 13 günlük verimizden bir dikkat işareti, tahmin değil; puan ve sıra değişmez.', rd_olcum:'{h} sa: {d} ({v}/sa)', rd_olcumAlt:'İlk görüldükten 6, 24 ve 48 saat sonra yeniden ölçüldü: sayı, saatte kazanç.', rd_gunKisa:'gün', rd_kacirilan:'3 bültende yok', rd_kacirilanAlt:'Üç açık YZ bülteninin (TLDR AI, Ben’s Bites, The Rundown AI) hiçbiri bunu vermedi.',
  rd_arsiv:'Arşiv', rd_yarisma:'Yarışmalar', rd_egriler:'Konuların: 30 ve 90 gün', rd_egriYok:'Eğrisini görmek için bir konuyu takibe al.', rd_son7:(a,b)=>`son 7 gün ${a}, önceki 7 gün ${b}`,
  rd_yon_yukseliyor:'yükseliyor', rd_yon_dusuyor:'düşüyor', rd_yon_duz:'düz', rd_yon_az:'henüz az bulgu', rd_kacirilanBas:'3 bültende olmayan güçlü bulgular', rd_arsivBas:'Tarihe göre arşiv',
  rd_yarismaAlt:'Açık YZ yarışmaları ve hackathonlar, herkese açık listelerden (ML Contests: Kaggle, Hugging Face, Zindi, AIcrowd…; Devpost). 7 gün içinde kapanan ve ilgi alanına değenler Bugün’e de gelir.',
  rd_kalanGun:n=>n<=0?'bugün':`${n} gün kaldı`, rd_yarismaYok:'Henüz açık yarışma bulunmadı (bir sonraki tarama listeleri okur).',
  rd_oturum_bekliyor:(n,h)=>`Bekliyor: ${n} sayfa kendi oturumunla okunacak (${h}), onay kartı Bugün’de`, rd_bugun3:n=>`${n} taraması · kalibreli ölçek (9-10 en çok %10, 8+ en çok %25) · her birinin nereye gittiği görünür`, rd_sinyal:'sinyal · ilk kaynaktan doğrulanmadı', rd_tart:'tartışmalı', rd_ilk:'İlk kaynak', rd_ilkYok:'ilk kaynak: bekliyor, kendi oturumunla okunacak', rd_aralik:'aralık',
  rd_maliyet:(u,k)=>`Ücretsiz kaynaklar: ${u}, sınırsız${k?` · kendi ücretli erişimini isteyen kaynak: ${k}`:''}`,
  rd_oncu:'Öncü kaynak önerileri', rd_oncuAlt:'Haberi herkesten önce veren siteler. Sen onaylamadan hiçbiri eklenmez.', rd_oncuSatir:(i,p,g)=>`${i} kümede ilk çıktı · isabet %${p} · ortalama ${g} gün önde`, rd_ekle:'Ekle',
  rd_eklenti:'Tarayıcı eklentisi', rd_eklentiAlt:'X, YouTube ve GitHub’da gezerken beğendiğini tek tıkla Radar’a kaydet. Eklenti kendi başına gezmez; kişi adı ve X gönderisinin metni saklanmaz.',
  rd_anahtar:'Eklenti anahtarı', rd_kopyala:'Kopyala', rd_nasil:'Nasıl yaparım?', rd_adimlar:k=>`<ol><li>Chrome’da <b>chrome://extensions</b> sayfasını aç, sağ üstten <b>Geliştirici modu</b>nu aç.</li><li><b>Paketlenmemiş öğe yükle</b>’ye bas, şu klasörü seç: <code>${k}</code></li><li>Eklentinin <b>Seçenekler</b> sayfasını aç, yukarıdaki anahtarı yapıştır, Kaydet’e bas.</li><li>X’te gördüğün her gönderinin altında <b>Radar’a kaydet</b> düğmesi çıkar; YouTube ve GitHub’da sağ altta.</li></ol>`,
  rd_oturum:'kendi oturumunla', kn_bolge:'Bölge',
  rd_kimBas:'Hangi taramayı kim yapar', rd_kimAlt:'Ajanın senin aboneliğinle ya da kendi anahtarınla çalışır; bizden yapay zekâ ücreti yok. Açık kaynaklar için ajana hiç gerek yok.',
  rd_kimGit:'Ayarlar › Tarama ve ajanlar',
  rd_ekBas:'Bu tarama için Chrome eklentisi gerekir', rd_ekNeden:'Sayfaları kendi açık oturumunla, yalnız sen girişliyken okur; senin yerine asla giriş yapmaz. Bu yüzden bizim sunucumuzda değil, senin Chrome’unda çalışır.',
  rd_ekKurdum:'Kurdum, taramayı aç', rd_ekSimdiDegil:'Şimdi değil',
  kd_aktif:'Aktif', kd_durduruldu:'Durduruldu', kd_iptal:'İptal', kn_durdur:'Durdur', kn_kaldir:'Kaldır', kn_kaldirA:'Listeden çıkar; arşivde saklanır', kn_devam:'Devam', kn_iptal:'İptal', kn_acik:n=>`sırada ${n} açık iş`, kn_kapali:n=>`${n} durduruldu/iptal`, kn_engel:a=>`atlanıyor: “${a}” konusuna değiyor`, kn_iptalSor:'Bu konu iptal edilsin mi? Artık taranmaz, araştırılmaz. (Hiçbir şey silinmez.)', kn_tamam:'Kaydedildi. Radar ve rutinler buna göre atlar.', kn_kesif:'radarın eklediği'
}});
(() => {
const RT = ['radar','derin','x'];
// the extension key is a password for the browser extension: never on screen in full (a screenshot, a shared screen)
const gizliAnahtar = k => k ? '•'.repeat(8) + esc(String(k).slice(-4)) : '';
const TARA_T = {  // kept beside taraKutu (not in the big dictionary) so it merges cleanly with the text pass
  en:{ adim:(a,n,ne)=>`step ${a} of ${n}${ne==='puan'?' · scoring':ne==='rapor'?' · writing the report':ne?' · '+ne:''}`, gecen:d=>`${d} min so far` },
  tr:{ adim:(a,n,ne)=>`${n} adımın ${a}. adımı${ne==='puan'?' · puanlanıyor':ne==='rapor'?' · rapor yazılıyor':ne?' · '+ne:''}`, gecen:d=>`${d} dk oldu` } };
function taraKutu(){
  /* 20 Oct spec F5: the last night scan and the last manual scan are separate and correct */
  const rt = V.radar_tarama||{}, st = (V.konular||{}).son_tarama||{};
  /* bug hunt O9: while it runs, how far it is and about how long is left (the last run's length) */
  const il = rt.ilerleme, dk = s => Math.max(1, Math.round(s/60)), t = TARA_T[A.dil === 'en' ? 'en' : 'tr'];
  const ilerleme = rt.calisiyor ? [il ? t.adim(il.adim, il.toplam, il.ne) : '', rt.gecen != null ? t.gecen(dk(rt.gecen)) : ''].filter(Boolean).join(' · ') : '';
  return `<div class="dugmeler" style="margin:0"><button class="dug ikinci" data-radartara="1" ${rt.calisiyor?'disabled':''}>${rt.calisiyor?T('taraniyor'):T('tara')}</button>${ilerleme?`<span class="etiket" data-taraIlerleme="1" role="status">${esc(ilerleme)}</span>`:''}</div>
    ${(()=>{ const S = ((rt.oturum||{}).siteler||[]).filter(x=>x.bekleyen && x.onay!=='reddedildi'); return S.length ? `<div class="sol-cizgi" style="font-size:var(--t-3);margin-top:8px;max-width:380px">${T('rd_oturum_bekliyor', S.reduce((a,x)=>a+x.bekleyen,0), S.map(x=>esc(x.host)).join(', '))}</div>` : ''; })()}
    ${rt.ilk_sor ? `<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:8px;max-width:380px">${T('ilkSor')} <button class="cip kucuk" data-altsekme="hizli">${T('ilkSorGit')}</button></div>` : ''}
    ${(rt.uyarilar||[]).length?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:8px;max-width:380px">⚠ ${rt.uyarilar.map(esc).join(' · ')}</div>`:''}
    <div class="soluk" style="font-size:var(--t-3);margin-top:8px;max-width:380px">${rt.calisiyor?saatTarih(rt.basladi):`${T('sonGece')}: ${esc(st.tarih||'—')}${rt.basladi?` · ${T('sonElle')}: ${saatTarih(rt.basladi)}`:''}`}</div>`;
}
const kaynakTur = k => { const s = String(k||''); return /^YZ X|^X /.test(s) ? 'X' : /GitHub/.test(s) ? 'GitHub' : /Reddit/.test(s) ? 'Reddit' : /^HN/.test(s) ? 'Hacker News' : /YouTube/.test(s) ? 'YouTube' : /Haber/.test(s) ? T('haber') : /Product/.test(s) ? 'Product Hunt' : /Hugging/.test(s) ? 'Hugging Face' : s.split(' ').slice(0,2).join(' '); };
const icerikBtn = b => sakin((b.tur!=='hizli' && typeof derinDugme==='function' ? derinDugme(b) + ' ' : '') + icerikDugme(b) +  /* 21 Oct: + Look deeper (a quick scan result is already a deep look, not there) */ (typeof planDugme==='function' && !icAcik[icAnahtar(b)] ? ' ' + planDugme({baslik:b.baslik, url:b.url, id:'bulgu:'+(b.id||''), ozet:b.ozet||b.neden||''}) : ''));  /* 20 Oct: + Plan desk */  // 20 Oct: the shared button (anlik.js; note box + what will happen)
/* WS-9: first source line (primary page + first seen + how it was found) */
function ilkSatir(t){
  if(!t) return '';
  if(!t.ilk_gorulme) return `<div class="alt soluk">${T('rd_ilkYok')}${(t.bakilamadi||[]).length?': '+esc(t.bakilamadi.slice(0,2).join('; ')):''}</div>`;
  const u = t.birincil||'';
  return `<div class="alt"><b>${T('rd_ilk')}:</b> ${u?`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(u.replace(/^https?:[/][/]/,''),48))} ↗</a> · `:''}${esc(guzelTarih(t.ilk_gorulme))} <span class="etiket">(${esc(Object.keys(t.yollar||{}).join(', '))})</span></div>`;
}
/* WS-9 · one red: only the first card's main button is filled red on screen; every other button is outlined */
const sakin = h => String(h).replace(/class="dug kucuk" data-ic/g, 'class="dug ikinci kucuk" data-ic');
const OLC = ['alaka','kanit','tazelik','uygulanabilirlik','firsat'];
const rdAc = {atla:{}, ses:{}, menu:{}, kullan:{}, ara:{}};
const kokenIzle = x => { const m = String(x.url||'').match(/(?:github\.com|huggingface\.co)\/[^/]+\/([^/?#]+)/); return m ? m[1] : kisalt(String(x.baslik||'').split(' — ')[0], 40); };
function cubuklar(x, yalnizAyrinti){
  const o = x.olcut||{}, it = x.itiraz||{};
  if(!Object.keys(o).length) return `<div class="alt"><b>${T('nedenPuan')}:</b> ${esc(x.neden||'')}</div>`;
  // bug hunt #23: the stored line is in the scan's language; in English show the criterion and its value instead
  const zayif = A.dil === 'en' && x.zayif ? `${(T('rd_olc')||{})[x.zayif]||x.zayif} ${o[x.zayif] ?? ''}` : (x.satirlar||[])[OLC.indexOf(x.zayif)] || '';
  return `${yalnizAyrinti?'':`<div class="alt"><b>${T('nedenPuan')}:</b> ${T('rd_enZayif')} ${esc(zayif)}</div>`}
    <details class="rd-neden" style="margin-top:4px"><summary class="etiket">${T('rd_ayrinti')}</summary>
    <div style="display:grid;gap:6px;margin-top:6px;max-width:520px">${OLC.map((k,i)=>`<div style="display:grid;grid-template-columns:120px minmax(60px,1fr) auto;gap:8px;align-items:center;font-size:var(--t-3)">
      <span>${T('rd_o_'+k)} <b>${esc(o[k])}</b>${it[k]?` <span class="etiket">(${it[k]>0?'+':''}${it[k]})</span>`:''}</span>
      <span style="height:6px;background:var(--cizgi);position:relative" aria-hidden="true"><span style="position:absolute;inset:0 auto 0 0;width:${Math.max(0,Math.min(10,+o[k]||0))*10}%;background:var(--kemik)"></span></span>
      <span class="dugmeler" style="margin:0;gap:4px"><button class="cip kucuk" data-rditiraz="${esc(x.id)}" data-olcut="${k}" data-yon="yuksek" title="${esc(T('rd_yuksek'))}">↓</button><button class="cip kucuk" data-rditiraz="${esc(x.id)}" data-olcut="${k}" data-yon="dusuk" title="${esc(T('rd_dusuk'))}">↑</button></span></div>
      <div class="soluk" style="font-size:var(--t-2);margin:-2px 0 0 0">${esc((x.satirlar||[])[i]||'')}</div>`).join('')}
      <div class="soluk" style="font-size:var(--t-2)">${T('rd_itirazAlt')}</div></div></details>`;
}
/* #268: a Radar card has 4 controls: [Use v] like, dismiss, ...; ink-coloured buttons, no red (only errors/irreversible work).
   Tur 2a (lead decision): "Turn into a project" and "Add to canvas" are two answers to one question ("how do I bring this find into work?"), in one
   button: Use › Start a new project | Add to a project: the last 3 projects (the open one first) | Another project... Every path is at most 2 clicks;
   with no project the picker does not open, Use starts a new project directly. On a phone the picker is a sheet from the bottom. */
const projeler = () => (window.sonProjeler ? window.sonProjeler() : []);
function kullanIc(x){
  if(!rdAc.kullan[x.id]) return '';
  const L = projeler(), son = L.slice(0, 3), id = esc(x.id), acik = (window.sonProje && window.sonProje() || {}).id;
  const pb = (p, ek) => `<button type="button" role="menuitem" class="rd-k-sat${p.id === acik ? ' on' : ''}" data-rdtuval="${id}" data-proje="${esc(p.id)}"${ek || ''}>${esc(kisalt(p.ad || p.id, 48))}${p.id === acik ? ` <small>· ${T('rd_simdiAcik')}</small>` : ''}</button>`;
  return `<div class="rd-kullan" role="menu" aria-label="${esc(T('rd_kullanBaslik'))}" data-rdkullanic="${id}">
    <div class="rd-k-bas">${T('rd_kullanBaslik')}</div>
    <button type="button" role="menuitem" class="rd-k-sat" data-rdproje="${id}">${x.proje ? '✓ ' + T('rd_cevrildi') : '＋ ' + T('rd_yeniProje')}</button>
    <div class="rd-k-etk">${T('rd_projeyeEkle')}</div>${son.map(p => pb(p)).join('')}
    ${L.length > 3 ? (rdAc.ara[x.id] ? `<input type="search" class="rd-k-ara" data-rdkara="${id}" placeholder="${esc(T('rd_projeAra'))}" aria-label="${esc(T('rd_projeAra'))}">
      <div data-rdksonuc>${L.slice(3).map(p => pb(p, ` data-ad="${esc(String(p.ad || '').toLocaleLowerCase())}"`)).join('')}<div class="soluk rd-k-yok" hidden>${T('rd_projeEslesmez')}</div></div>`
      : `<button type="button" role="menuitem" class="rd-k-sat" data-rdkbaska="${id}">${T('rd_baskaProje')}</button>`) : ''}
    ${x.baslik ? `<button type="button" role="menuitem" class="rd-k-sat" data-icgonder='${esc(JSON.stringify({id:x.id, baslik:x.baslik, tr_baslik:x.tr_baslik||'', url:x.url||'', neden:x.neden||'', ozet:x.ozet||''}))}'>✨ ${T('icerikYap')}</button>` : ''}
  </div>`;
}
const kullanStil = `<style>.rd-kullan{display:grid;gap:2px;margin:6px 0 0;padding:6px;border:1px solid var(--cizgi);border-radius:10px;background:var(--lac);text-align:left}
  .rd-k-bas{font-weight:600;padding:4px 8px}.rd-k-etk{font-size:var(--t-2);color:var(--gri);padding:6px 8px 2px}
  .rd-k-sat{all:unset;cursor:pointer;padding:8px;border-radius:8px;font-size:var(--t-4)}.rd-k-sat:hover,.rd-k-sat:focus-visible{background:var(--lac2);outline:2px solid var(--murekkep);outline-offset:-2px}
  .rd-k-sat.on{border:1px solid var(--murekkep)}.rd-k-ara{margin:4px 8px;width:calc(100% - 16px)}
  @media (max-width:900px){.rd-kullan{position:fixed;left:0;right:0;bottom:0;z-index:95;margin:0;border-radius:16px 16px 0 0;padding:10px 10px calc(14px + env(safe-area-inset-bottom));box-shadow:0 -10px 30px rgba(0,0,0,.25);max-height:70vh;overflow:auto}}</style>`;
document.head.insertAdjacentHTML('beforeend', kullanStil);
const murekkep = h => String(h).replace(/class="dug (kucuk|ikinci kucuk)"/g, 'class="cip kucuk"');
const kullanDug = id => `<button class="cip kucuk rd-kullan-dug" data-rdkullan="${esc(id)}" aria-haspopup="menu" aria-expanded="${rdAc.kullan[id]?'true':'false'}">${T('rd_kullan')} ▾</button>`;
// wording round: an agenda item has the one chooser of the Radar card, Use v (new project / add to a project), and one
// secondary, "Make content" (what the agenda is for); the server finds the item by the same id (radar/desk_mount find_card)
function gdKullan(x){
  const id = 'gd-'+gdKimlik(x), b = {baslik:x.baslik + ((x.haberler||[])[0] ? ' — ' + x.haberler[0].baslik : ''), url:(x.haberler||[])[0]?.link||x.link||'', id, tur:'gundem'};
  return `<div class="dugmeler" style="margin:0;gap:6px;justify-content:flex-end">${kullanDug(id)}${murekkep(typeof icerikDugme==='function' ? icerikDugme(b) : '')}</div>${kullanIc({id})}`;
}
function dortKontrol(x){
  const j = esc(JSON.stringify({kart:x.id, koken:x.koken||'', kaynak:x.kaynak||'', baslik:x.baslik||''}));
  return `<div class="dugmeler" style="margin:0;gap:6px;justify-content:flex-end">
    ${kullanDug(x.id)}
    <button class="cip kucuk" data-rdbegen='${j}' aria-label="${esc(T('rd_begen'))}" title="${esc(T('rd_begen'))}">👍</button>
    <button class="cip kucuk" data-rdatla="${esc(x.id)}" aria-label="${esc(T('rd_atla'))}" title="${esc(T('rd_atla'))}">✕</button>
    <button class="cip kucuk" data-rdmenu="${esc(x.id)}" aria-label="${esc(T('rd_dahaFazla'))}" aria-expanded="${rdAc.menu[x.id]?'true':'false'}">⋯</button></div>
    ${kullanIc(x)}
    ${rdAc.atla[x.id] ? `<div class="dugmeler" style="margin:6px 0 0;gap:4px;justify-content:flex-end">${['zaten_biliyordum','alanim_degil','kanit_zayif','bayat','baska'].map(n=>`<button class="cip kucuk" data-rdatlaneden='${j}' data-neden="${n}">${T('rd_n_'+n)}</button>`).join('')}</div>` : ''}`;
}
const adres = u => String(u||'').toLowerCase().replace(/^https?:\/\/(www\.)?/,'').replace(/\/+$/,'');
const ayniAdres = x => !!(x.ilk_kaynak && x.ilk_kaynak.ilk_gorulme && x.ilk_kaynak.birincil && adres(x.ilk_kaynak.birincil) === adres(x.url));
function menuIc(x){
  if(!rdAc.menu[x.id]) return '';
  const b = {baslik:x.baslik, url:x.url||'', id:x.id, tur:'bulgu'}, j = esc(JSON.stringify({kart:x.id, koken:x.koken||'', kaynak:x.kaynak||'', baslik:x.baslik||''}));
  const no = x.ne_olur;
  return `<div class="panel" style="margin:8px 0 0;padding:10px 12px">
    <div class="dugmeler" style="margin:0;gap:6px">${murekkep(typeof icerikDugme==='function' ? icerikDugme(b) : '')}${murekkep(typeof derinDugme==='function' ? derinDugme(b) : '')}${typeof planDugme==='function' ? planDugme({baslik:x.baslik, url:x.url, id:'bulgu:'+x.id, ozet:x.neden||''}) : ''}
      <button class="cip kucuk" data-rdizle='${j}' data-ad="${esc(kokenIzle(x))}">👁 ${T('rd_izle')}</button>
      <button class="cip kucuk" data-rdses="${esc(x.id)}">🔕 ${T('rd_sessiz')}</button>
      <button class="cip kucuk" data-kaynak='${esc(JSON.stringify({metin:x.baslik+' '+(x.url||'')}))}'>+ ${T('kaynagaEkle')}</button></div>
    ${rdAc.ses[x.id] ? `<div class="dugmeler" style="margin:6px 0 0;gap:4px"><span class="etiket">${esc(x.koken||'')}</span>${[7,30,0].map(g=>`<button class="cip kucuk" data-rdsesgun="${esc(x.koken||'')}" data-gun="${g}">${g?T('rd_gun',g):T('rd_suresiz')}</button>`).join('')}</div>` : ''}
    ${x.bultende_yok && !x.kacirilan ? `<div class="alt soluk" style="margin-top:6px">${T('rd_kacirilan')}</div>` : ''}
    ${cubuklar(x, true)}
    ${no ? `<details style="margin-top:6px"><summary class="etiket">${T('rd_neOlur')}</summary><div style="font-size:var(--t-3);display:grid;gap:4px;margin-top:6px">
      <div><b>${T('rd_no_neden')}:</b> ${esc(no.neden_simdi)}</div>
      <div><b>${T('rd_no_yollar')}:</b> ${no.yollar.map(y=>esc(y.metin)).join(' · ')}</div>
      <div><b>${T('rd_no_maliyet')}:</b> ${esc(no.maliyet)}</div>
      <div><b>${T('rd_no_risk')}:</b> ${no.risk.map(esc).join(' · ')}</div>
      <div><b>${T('rd_no_deneme')}:</b> ${esc(no.en_ucuz_deneme)}</div></div></details>` : ''}
    ${typeof kartIs==='function' ? kartIs('bulgu:'+x.id, x.baslik) : ''}</div>`;
}
function egri(seri){
  const n = (seri||[]).map(x=>x[1]), m = Math.max(1, ...n), w = 160, h = 28;
  const pts = n.map((v,i)=>`${(i*(w/(Math.max(1,n.length-1)))).toFixed(1)},${(h - v/m*h).toFixed(1)}`).join(' ');
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true" style="vertical-align:middle;max-width:26vw;height:auto" preserveAspectRatio="none"><polyline fill="none" stroke="var(--kemik)" stroke-width="1.5" points="${pts}"/></svg>`;
}
let arsivGun = '', arsivKart = [];
function arsiv(){
  const D = V.radar_arsiv||[], K = (V.konular||{}), Z = K.zaman||{}, M = V.radar_kacirilan||[];
  const konu = (K.konular||[]).filter(k=>k.durum==='aktif' && Z[k.id]);
  return `<div class="panel"><div class="b-kucuk">${T('rd_egriler')}</div>
    ${konu.length ? `<div class="liste">${konu.map(k=>{ const e = Z[k.id].egri30, e9 = Z[k.id].egri90; return `<div class="satir" style="display:block"><div class="baslik" style="font-size:var(--t-4)">${esc(k.ad)}</div><div class="alt">${T('rd_yon_'+e.yon)} · ${T('rd_son7', e.son7, e.onceki7)}</div><div class="dugmeler" style="margin:6px 0 0;gap:14px"><span class="etiket">30 ${T('rd_gunKisa')}</span>${egri(e.seri)}<span class="etiket">90 ${T('rd_gunKisa')}</span>${egri(e9.seri)}</div></div>`; }).join('')}</div>` : `<div class="bos">${T('rd_egriYok')}</div>`}</div>
  <div class="panel"><div class="b-kucuk">${T('rd_kacirilanBas')}</div><div class="soluk" style="font-size:var(--t-3)">${T('rd_kacirilanAlt')}</div>
    ${M.length ? `<div class="liste">${M.map(x=>`<div class="satir" style="grid-template-columns:44px minmax(0,1fr)"><div class="puan" style="font-size:var(--t-6);color:var(--kemik)">${esc(x.puan??'')}</div><div><div class="baslik" style="font-size:var(--t-4)">${esc(x.baslik)}</div><div class="alt">${x.ivme?`★ ${esc(x.ivme)}/${T('rd_gunKisa')} · `:''}${x.url?`<a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(x.url.replace(/^https?:\/\//,''),50))} ↗</a>`:''}</div></div></div>`).join('')}</div>` : `<div class="bos">—</div>`}</div>
  <div class="panel"><div class="b-kucuk">${T('rd_arsivBas')}</div>
    <div class="dugmeler" style="margin-top:8px;gap:6px">${D.map(d=>`<button class="cip kucuk ${d.tarih===arsivGun?'durgun':''}" data-rdgun="${esc(d.tarih)}">${esc(guzelTarih(d.tarih))} · ${esc(d.bulgu)}${d.guclu?` (${esc(d.guclu)}★)`:''}</button>`).join('') || `<span class="bos">—</span>`}</div>
    ${arsivGun ? `<div class="liste" style="margin-top:10px">${arsivKart.slice(0,40).map(x=>`<div class="satir" style="grid-template-columns:44px minmax(0,1fr)"><div class="puan" style="font-size:var(--t-6);color:var(--kemik)">${esc(x.puan??'')}</div><div><div class="baslik" style="font-size:var(--t-4)">${esc(x.baslik)}</div><div class="alt">${esc(kaynakTur(x.kaynak))}${x.url?` · <a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(x.url.replace(/^https?:\/\//,''),50))} ↗</a>`:''}</div></div></div>`).join('')}</div>` : ''}</div>`;
}
function yarisma(){
  const L = V.radar_yarismalar||[], bugun = new Date().toISOString().slice(0,10);
  const kalan = d => Math.round((new Date(d+'T00:00:00') - new Date(bugun+'T00:00:00'))/86400000);
  return `<div class="panel"><div class="soluk" style="font-size:var(--t-4)">${T('rd_yarismaAlt')}</div></div>
    ${L.length ? `<div class="liste">${L.map(x=>`<div class="satir" style="grid-template-columns:90px minmax(0,1fr)"><div><div class="baslik" style="font-size:var(--t-4)">${esc(guzelTarih(x.son_gun))}</div><div class="etiket">${T('rd_kalanGun', kalan(x.son_gun))}</div></div>
      <div><div class="baslik" style="font-size:var(--t-4)"><a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer" style="text-decoration:none">${esc(x.ad)} ↗</a></div><div class="alt">${esc(x.platform)}${x.odul?` · ${esc(x.odul)}`:''}${(x.etiketler||[]).length?` · ${esc(x.etiketler.slice(0,4).join(', '))}`:''}</div></div></div>`).join('')}</div>` : `<div class="bos">${T('rd_yarismaYok')}</div>`}`;
}
function onemli(){
  const R = V.radar_onemli||{}, L = R.liste||[], D = R.diger||[], bos = L.filter(x=>!x.akibet).length, dag = R.dagilim||{};
  const top = Object.values(dag).reduce((a,b)=>a+b,0), yuksek = (dag['9']||0)+(dag['10']||0);
  const dagYaz = Object.keys(dag).sort((a,b)=>b-a).map(k=>`${k}: ${dag[k]}`).join(' · ');
  const kartAd = x => { const z = x.bizde; return z ? `<button class="cip kucuk" data-depoac="${esc(z.ad)}">📌 ${T('bizde')}: ${esc(kisalt(z.ad,50))}</button>` : `<span class="cip kucuk durgun">${T('bizdeYok')}</span>`; };
  const secim = s => !s ? '' : `<span class="cip kucuk durgun">${s.startsWith('konu:') ? T('rd_s_konu', s.slice(5)) : T('rd_s_'+s)}</span>`;
  return `<div class="blok-bas"><span class="etiket">${!R.tarih?T('hz_yok'):`${T(R.olcek==='puan3'?'rd_bugun3':'radarBugun', guzelTarih(R.tarih))} · ${bos?`<b>${T('islenmedi', bos)}</b>`:T('hepsiIslendi')}`}</span></div>
    ${V.radar_olcusuz?`<div class="sol-cizgi sari-c" data-test="olcusuz" style="font-size:var(--t-3);margin-bottom:10px">${T('rd_olcusuz')} <button class="cip kucuk" data-rdolcu="1">${T('rd_olcusuzGit')}</button></div>`:''}
    ${top?`<div class="sol-cizgi ${yuksek/top>0.3?'sari-c':''}" style="font-size:var(--t-3);margin-bottom:10px"><b>${T('dagilim')}:</b> ${esc(dagYaz)}${yuksek/top>0.3?` · <b>${T('sisti', Math.round(yuksek/top*100))}</b>`:''}</div>`:''}
    ${L.length ? `<div class="liste">${L.map((x,i)=>`<div class="satir" data-rdkart="${esc(x.id)}" data-koken="${esc(x.koken||'')}"><div class="puan" style="color:var(--kemik)" title="${esc(T('ilkPuan'))}: ${esc(x.puan??'')}">${x.puan2??''}${x.aralik?`<div class="etiket" title="${T('rd_aralik')}" style="font-size:var(--t-2)">${esc(x.aralik[0])}-${esc(x.aralik[1])}</div>`:''}</div>
      <div><div class="baslik">${esc(x.baslik)}</div>
        <div class="alt">${esc(guzelTarih(R.tarih))} · ${esc(kaynakTur(x.kaynak))}${x.etki?` · ${T('kanit')}: ${Number(x.etki).toLocaleString('tr-TR')}`:''}${x.puan!=null?` · ${T('ilkPuan')} ${esc(x.puan)}`:''}</div>
        <div class="dugmeler" style="margin:4px 0 0">${secim(x.secim)}${x.sinyal?`<span class="cip kucuk durgun sari-c">${T('rd_sinyal')}</span>`:''}${x.tartismali?`<span class="cip kucuk durgun sari-c">${T('rd_tart')}</span>`:''}${Object.keys(x.itiraz||{}).length?`<span class="cip kucuk durgun">${T('rd_itirazEdildi')}</span>`:''}${x.ivme?`<span class="cip kucuk durgun" title="${esc(T('rd_ivmeAlt'))}">★ ${x.ivme>0?'+':''}${esc(x.ivme)}/${T('rd_gunKisa')}</span>`:''}${x.kacirilan?`<span class="cip kucuk durgun" title="${esc(T('rd_kacirilanAlt'))}">${T('rd_kacirilan')}</span>`:''}${x.nabiz?`<span class="cip kucuk durgun sari-c" title="${esc(T('rd_nabizAlt'))}">${esc(T('rd_nabiz_'+x.nabiz))}</span>`:''}${x.olcum?`<span class="cip kucuk durgun" title="${esc(T('rd_olcumAlt'))}">${esc(T('rd_olcum').replace('{h}',x.olcum.saat).replace('{d}',x.olcum.deger).replace('{v}',(x.olcum.hiz>0?'+':'')+x.olcum.hiz))}</span>`:''}</div>
        <div class="alt"><b>${T('nedenPuan')}:</b> ${T('rd_enZayif')} ${esc(A.dil === 'en' && x.zayif ? `${(T('rd_olc')||{})[x.zayif]||x.zayif} ${(x.olcut||{})[x.zayif] ?? ''}` : (x.satirlar||[])[OLC.indexOf(x.zayif)]||x.neden||'')}</div>${ilkSatir(x.ilk_kaynak)}${x.fikir?`<div class="alt soluk">💡 ${esc(kisalt(x.fikir,200))}</div>`:''}
        <div class="dugmeler" style="margin-top:6px">${x.url && !ayniAdres(x) ? `<a class="cip kucuk" href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(x.url.replace(/^https?:\/\//,''),46))} ↗</a>`:''}${kartAd(x)}</div>
        ${menuIc(x)}</div>
      <div class="sag">${dortKontrol(x)}</div></div>`).join('')}</div>`
    : `<div class="bos">${T('radarYok')}</div>`}
    ${D.length ? `<details style="margin-top:14px"><summary class="etiket">${T('rd_diger', D.length)}</summary><div class="liste">${D.map(x=>`<div class="satir" style="grid-template-columns:40px minmax(0,1fr)"><div class="puan" style="font-size:var(--t-6);color:var(--kemik)">${esc(x.puan2??'')}</div><div><div class="baslik" style="font-size:var(--t-4)">${esc(x.baslik)}</div><div class="alt">${esc(kaynakTur(x.kaynak))}${x.url?` · <a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(x.url.replace(/^https?:\/\//,''),46))} ↗</a>`:''}</div></div></div>`).join('')}</div></details>` : ''}
    ${R.sessizde ? `<div class="soluk" style="font-size:var(--t-3);margin-top:10px">🔕 ${T('rd_sessizde', R.sessizde)}</div>` : ''}`;
}
const gdKimlik = x => { let h = 0; const t = String(x.baslik||''); for(let i=0;i<t.length;i++) h = (h*31 + t.charCodeAt(i)) >>> 0; return h.toString(36); };
function gundem(){
  // 20 Oct (owner: "nonsense news"): only items in our field (radar/gundem.py filter); the filtered ones fold at the bottom with their reason (never deleted)
  const G = V.gundem||{}, HEPSI = G.liste||[], L = HEPSI.filter(x=>x.uygun!==false), EL = HEPSI.filter(x=>x.uygun===false), gruplar = [...new Set(L.map(x=>x.tur))];
  const AL = G.alan || {}, alanL = [...(AL.ilgi||[]).map(i=>{const t=T('ig_'+i);return t==='ig_'+i?i:t;}), ...(AL.kelime||[])], elek = T('gd_elek') || {};
  const alan = alanL.length ? esc(T('gd_alan', alanL.join(', '))) : `${esc(T('gd_alanYok'))} <button class="cip kucuk" data-git="hesap" data-altgit="radar">${esc(T('gd_alanSec'))}</button>`;
  const elenen = EL.length ? `<details style="margin-top:16px"><summary class="etiket">${esc(T('gd_elenen', EL.length))}</summary>
    <div class="liste">${EL.map(x=>`<div class="satir" style="grid-template-columns:minmax(0,1fr) auto"><div style="font-size:var(--t-3)">${esc(x.baslik)} <span class="etiket">· ${esc(x.tur)}</span></div><span class="cip kucuk durgun">${esc(elek[x.elek]||x.elek||'')}</span></div>`).join('')}</div></details>` : '';
  return `<div class="panel"><div class="soluk" style="font-size:var(--t-4)">${T('gd_alt')}</div><div class="soluk" data-gdalan style="font-size:var(--t-3);margin-top:6px">${alan}</div><div class="etiket" style="margin-top:6px">${saatTarih(G.tarih)}${(G.hata||[]).length?' · '+esc(G.hata.join('; ')):''}</div></div>
    ${gruplar.map(g=>`<div class="b-kucuk" style="margin:14px 0 6px">${esc(T('gd_g_'+g)!=='gd_g_'+g?T('gd_g_'+g):g)}</div><div class="liste">${L.filter(x=>x.tur===g).map(x=>`<div class="satir"><div>${x.trafik?`<span class="cip kucuk durgun">${esc(x.trafik)}</span>`:''}</div>
      <div><div class="baslik">${esc(x.baslik)}</div>${(x.haberler||[]).slice(0,2).map(h=>`<div class="alt">${h.link?`<a href="${esc(h.link)}" target="_blank" rel="noopener noreferrer" style="text-decoration:none">${esc(kisalt(h.baslik,120))} ↗</a>`:esc(h.baslik)}${h.kaynak?` · ${esc(h.kaynak)}`:''}</div>`).join('')}
</div>
      <div class="sag">${gdKullan(x)}</div></div>`).join('')}</div>`).join('') || `<div class="bos">${T('gd_yok')}</div>`}${elenen}`;
}
function raporlar(){
  const L = (V.raporlar||[]).filter(r=>RT.includes(r.tur));
  if(!L.length) return `<div class="bos">${T('rp_yok')} <button class="cip kucuk" data-git="radar" data-altgit="hizli">${T('rp_tara')}</button></div>`;
  if(!window.radarRapor || !L.some(r=>r.ad===window.radarRapor)) window.radarRapor = (L[0]||{}).ad;
  return `<div class="okuyucu uc"><div class="ok-liste">${L.map(r=>`<button class="${r.ad===window.radarRapor?'on':''}" data-rrapor="${esc(r.ad)}"><span class="l-ad">${esc(r.baslik||r.ad)}</span><span class="etiket">${esc(r.tur)} · ${guzelTarih(r.tarih)}</span></button>`).join('') || `<div class="bos">—</div>`}</div><article class="md" id="radar-md"></article><nav class="toc" id="radar-toc" aria-label="contents"></nav></div>`;
}
/* 20 Oct · FOLLOWED TOPICS (owner: "I must see what is scanned, stop, resume, add new work")
   Data: V.konular = STUDYO/araclar/konu.py pano_ozeti() · write: POST /api/v2/topic · radar.py and the routines read the same file */
function knDug(id, d){
  return `<span class="dugmeler" style="margin:0;gap:6px;flex-wrap:wrap">${/^konu-/.test(id)&&d==='aktif'?`<button class="cip kucuk" data-rdsesgun="${esc(id)}" data-gun="7">🔕 ${T('rd_gun',7)}</button>`:''}${d!=='aktif'?`<button class="cip kucuk" data-konu="${esc(id)}" data-kdurum="aktif">▶ ${T('kn_devam')}</button>`:''}${d!=='durduruldu'?`<button class="cip kucuk" data-konu="${esc(id)}" data-kdurum="durduruldu">⏸ ${T('kn_durdur')}</button>`:''}${d!=='iptal'?`<button class="cip kucuk" data-konu="${esc(id)}" data-kdurum="iptal">✕ ${T('kn_iptal')}</button>`:''}<button class="cip kucuk" data-konu="${esc(id)}" data-kdurum="arsiv" title="${esc(T('kn_kaldirA'))}">🗑 ${T('kn_kaldir')}</button></span>`;
}
const knCip = d => `<span class="cip kucuk durgun ${d==='iptal'?'gri-c':d==='durduruldu'?'sari-c':'an-c'}">${T('kd_'+d)}</span>`;
let knEkle = false, kyEkle = false, kyOn = {}; const knDuz = new Set();
/* 20 Oct · QUICK SCAN: POST /api/v2/quick-scan {metin, ekler[data URL]} -> radar/hizli.py (plain Python) -> lead (Opus) review */
let hzEk = [], hzMetin = '';
/* R1 (RADAR-UCTAN-UCA 1.1, 1.4, 4.1): the "what are you looking for" goal card, "understood as" line or one question, a delivery
   whose sections follow the intent (s.iskelet), its status (hazir / yok / erisilemedi / bitmedi) and a live scan. */
sozlukEkle({
en:{ hz_soru:'What are you looking for?', hz_amac:'What will you do with it?', hz_zaman:'By when, in what form?', hz_zamanPh:'e.g. Friday, one page', hz_bildigin:'What do you already know?', hz_bildiginPh:'what you know, so only the new shows',
  rp_yok:'No reports yet. A Radar scan leaves one here.', rp_tara:'Start a quick scan', hz_amacSec:'—', hz_a_karar:'Decide', hz_a_icerik:'Make content', hz_a_ogrenme:'Learn', hz_a_satin_alma:'Buy', hz_a_teslim:'Deliver work',
  hz_anla:'Understood as:', hz_anlaSor:'Not sure what you need. Which one?', hz_otomatik:'guess from my words', hz_niyetDegis:'Change',
  hz_ilerleme:(a,n)=>`${a} of ${n} lines done`, hz_ilk:'first finds are in; sources are still being traced', hz_bitti:t=>`Scan finished: ${t}`,
  hz_tumu:n=>`All finds (${n})`, hz_denenen:'Paths tried:', hz_kontrol:'Still in force? Check the date in the original text.', hz_kaynakSay:n=>`${n} source${n>1?'s':''}`,
  hz_sutBulgu:'Find', hz_sutGuven:'Trust', hz_sutAdim:'Next step', hz_sutKaynak:'Source', taraSirada:n=>`A scan is running; yours is next in line (${n}).`, taraZaten:'This scan is already running with the same settings.', hz_diger:'Other…', hz_sonraki:'Next:', ilkSor:'What should the Radar start with? Write what you look for in Quick scan; our ready sources are about AI and content for now.', ilkSorGit:'Go to Quick scan',
  ny_N0:'Quick fact', ny_N1:'Pulse / trend', ny_N2:'Learn a technique', ny_N3:'Reference / inspiration', ny_N4:'Competitors and market', ny_N5:'Demand and complaints', ny_N6:'Tool comparison', ny_N7:'Fact check', ny_N8:'People and sources', ny_N9:'Deep literature', ny_N10:'Local market', ny_N11:'Rules and licences', ny_N12:'Past waves', ny_N13:'Calendar', ny_N14:'Find assets', ny_N16:'Troubleshooting', ny_N17:'Learning path', ny_:'General',
  tz_saat:'fresh within hours', tz_gun:'daily', tz_hafta:'weekly', tz_ay:'months', tz_yil:'years', tz_zamansiz:'timeless', tz_surum:'current version', tz_iddia:'as of the claim', tz_yururluk:'the text in force', tz_guncel:'current', hz_aynen:'Search as I wrote it', hz_aynenAlt:'Your words exactly as typed (quotes, site:, -word, OR kept), no guess and no rewrite.', ny_aynen:'As written', hz_iz:'Find the first source', hz_izAlt:'Who said it first and when: Hacker News, GitHub and the Wayback Machine, with an archive copy as proof.', hz_ornek:'Try one:', hz_brif:'Copy the brief for your agent', hz_takip:'Next:',
  hz_meslek:'Your field (optional)', hz_m_avukat:'Law', hz_m_doktor:'Medicine', hz_m_arastirmaci:'Research', hz_m_eticaret:'E-commerce', hz_m_kurgucu:'Video editing', hz_m_icerik:'Content (platforms)', hz_meslekPh:'e.g. accountant, architect, video editor', hz_m_yazilimci:'Software', hz_m_ogretmen:'Teaching', hz_m_tasarimci:'Design' },
tr:{ hz_soru:'Ne arıyorsun?', hz_amac:'Bununla ne yapacaksın?', hz_zaman:'Ne zamana, hangi biçimde?', hz_zamanPh:'ör. cuma, tek sayfa', hz_bildigin:'Zaten bildiğin ne?', hz_bildiginPh:'bildiklerin; yalnız yenisi gelsin',
  rp_yok:'Henüz rapor yok. Radar taraması bitince buraya düşer.', rp_tara:'Hızlı tarama başlat', hz_amacSec:'—', hz_a_karar:'Karar vereceğim', hz_a_icerik:'İçerik yapacağım', hz_a_ogrenme:'Öğreneceğim', hz_a_satin_alma:'Satın alacağım', hz_a_teslim:'İş teslim edeceğim',
  hz_anla:'Şöyle anladım:', hz_anlaSor:'Tam anlayamadım. Hangisini arıyorsun?', hz_otomatik:'sözlerimden tahmin et', hz_niyetDegis:'Değiştir',
  hz_ilerleme:(a,n)=>`${n} satırın ${a} tanesi bitti`, hz_ilk:'ilk bulgular geldi; kaynak izi sürüyor', hz_bitti:t=>`Tarama bitti: ${t}`,
  hz_tumu:n=>`Tüm bulgular (${n})`, hz_denenen:'Denenen yollar:', hz_kontrol:'Yürürlükte mi? Asıl metinden tarihini kontrol et.', hz_kaynakSay:n=>`${n} kaynak`,
  hz_sutBulgu:'Bulgu', hz_sutGuven:'Güven', hz_sutAdim:'Sonraki adım', hz_sutKaynak:'Kaynak', taraSirada:n=>`Bir tarama sürüyor; seninki sırada (${n}).`, taraZaten:'Aynı ayarlarla bir tarama zaten sürüyor.', hz_diger:'Diğer…', hz_sonraki:'Sonraki yol:', ilkSor:'Radar\'ı neyle başlatalım? Hızlı taramaya ne aradığını yaz; hazır kaynaklarımız şimdilik yapay zekâ ve içerik üzerine.', ilkSorGit:'Hızlı taramaya git',
  ny_N0:'Hızlı bilgi', ny_N1:'Nabız / trend', ny_N2:'Teknik öğren', ny_N3:'Referans / ilham', ny_N4:'Rakip ve pazar', ny_N5:'Talep ve şikâyet', ny_N6:'Araç karşılaştırma', ny_N7:'Doğrulama', ny_N8:'Kişi ve kaynak keşfi', ny_N9:'Derin literatür', ny_N10:'Yerel pazar', ny_N11:'Kural ve lisans', ny_N12:'Geçmiş dalgalar', ny_N13:'Takvim', ny_N14:'Varlık bul', ny_N16:'Sorun giderme', ny_N17:'Öğrenme yolu', ny_:'Genel',
  tz_saat:'saatler içinde taze', tz_gun:'günlük', tz_hafta:'haftalık', tz_ay:'aylar içinde', tz_yil:'yıllar', tz_zamansiz:'zamansız', tz_surum:'güncel sürüm', tz_iddia:'iddianın tarihi', tz_yururluk:'yürürlükteki metin', tz_guncel:'güncel', hz_aynen:'Yazdığım gibi ara', hz_aynenAlt:'Sözlerin yazdığın gibi aranır (tırnak, site:, -kelime, OR korunur); tahmin yok, değiştirme yok.', ny_aynen:'Yazdığın gibi', hz_iz:'İlk kaynağı bul', hz_izAlt:'Bunu ilk kim, ne zaman söyledi: Hacker News, GitHub ve Wayback Machine; kaynak için arşiv kopyasıyla.', hz_ornek:'Örnek sorular:', hz_brif:'Brifi kopyala (ajanın için)', hz_takip:'Sonra:',
  hz_meslek:'Alanın (isteğe bağlı)', hz_m_avukat:'Hukuk', hz_m_doktor:'Tıp', hz_m_arastirmaci:'Araştırma', hz_m_eticaret:'E-ticaret', hz_m_kurgucu:'Kurgu (video editörü)', hz_m_icerik:'İçerik (platformlar)', hz_meslekPh:'ör. muhasebeci, mimar, kurgucu', hz_m_yazilimci:'Yazılım', hz_m_ogretmen:'Öğretmenlik', hz_m_tasarimci:'Tasarım' }
});
const HZ_NIYET = ['N2','N6','N1','N7','N5','N11','N14','N16','N17','N3','N0','N4','N8','N9','N10','N12','N13'];
const HZ_AMAC = ['karar','icerik','ogrenme','satin_alma','teslim'];
const HZ_MESLEK = ['avukat','doktor','arastirmaci','eticaret','kurgucu','icerik','yazilimci','ogretmen','tasarimci'];  // suggestions only: any field can be typed (#390)
const hzMeslekAnahtar = v => HZ_MESLEK.find(m => T('hz_m_'+m).toLowerCase() === String(v).trim().toLowerCase()) || String(v).trim();
let hzNiyet = '', hzAnla = null, hzHedef = {}, hzAnlaZ = null, hzIzle = null, hzDiger = false;
const hzDurum = {};
function hzAnlaCiz(){
  const k = document.getElementById('hz-anla'); if(!k) return;
  const a = hzAnla, sec = hzNiyet || (a && a.niyet) || '';
  const o = document.getElementById('hz-ornek');
  if(o) o.innerHTML = !hzMetin.trim() && a && (a.ornek||[]).length ? `<div class="soluk" style="font-size:var(--t-3)">${T('hz_ornek')}</div><div class="dugmeler" style="margin-top:4px">${a.ornek.map(x=>`<button class="cip kucuk durgun" data-hzornek="${esc(x)}">${esc(x)}</button>`).join('')}</div>` : '';
  if(!a || !hzMetin.trim()){ k.innerHTML = ''; return; }
  const pv = a.onizleme ? `<div class="soluk" style="font-size:var(--t-3);margin-top:4px">${esc(a.onizleme.metin)} ${a.brif ? `<button class="cip kucuk durgun" data-hzbrif="1">${T('hz_brif')}</button>` : ''}</div>` : '';
  const opt = `<select id="hz-niyet" aria-label="${esc(T('hz_niyetDegis'))}"><option value="">${T('hz_otomatik')}</option>${HZ_NIYET.map(n=>`<option value="${n}" ${n===hzNiyet?'selected':''}>${esc(T('ny_'+n))}</option>`).join('')}</select>`;
  if(hzNiyet || a.goster){ k.innerHTML = `<div class="sol-cizgi an-c" style="font-size:var(--t-3)" role="status"><b>${T('hz_anla')}</b> ${esc(T('ny_'+sec))}${a.tazelik && !hzNiyet ? ` · ${esc(T('tz_'+a.tazelik))}` : ''} <span style="margin-left:6px">${opt}</span>${pv}</div>`; return; }
  k.innerHTML = `<div class="sol-cizgi sari-c" style="font-size:var(--t-3)" role="status"><b>${T('hz_anlaSor')}</b><div class="dugmeler" style="margin-top:6px">${(a.secenekler||[]).map(n=>`<button class="cip kucuk" data-hzniyet="${n}">${esc(T('ny_'+n))}</button>`).join('')}${hzDiger ? opt : `<button class="cip kucuk durgun" data-hzdiger="1">${T('hz_diger')}</button>`}</div>${pv}</div>`;
}
function hzAnlaSor(){ clearTimeout(hzAnlaZ); hzAnlaZ = setTimeout(async () => {
  const m = hzMetin.trim().split('\n')[0]; if(/^https?:\/\//.test(m)){ hzAnla = null; return hzAnlaCiz(); }
  try{ hzAnla = await post('/api/v2/radar/understand', {metin:m, hedef:hzHedef, niyet:hzNiyet, dil:(typeof A==='object' && A.dil)||''}); }catch(_){ hzAnla = null; } hzAnlaCiz(); }, hzMetin.trim() ? 400 : 0); }  // m lives inside the callback: the delay reads the text itself
function hzHedefKutu(){
  const g = hzHedef;
  return `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin-top:10px">
    <label class="etiket" style="display:grid;gap:4px">${T('hz_amac')}<select id="hz-amac"><option value="">${T('hz_amacSec')}</option>${HZ_AMAC.map(a=>`<option value="${a}" ${g.amac===a?'selected':''}>${esc(T('hz_a_'+a))}</option>`).join('')}</select></label>
    <label class="etiket" style="display:grid;gap:4px">${T('hz_zaman')}<input id="hz-zaman" value="${esc(g.zaman_bicim||'')}" placeholder="${esc(T('hz_zamanPh'))}"></label>
    <label class="etiket" style="display:grid;gap:4px">${T('hz_bildigin')}<input id="hz-bildigin" value="${esc(g.bildigin||'')}" placeholder="${esc(T('hz_bildiginPh'))}"></label>
    <label class="etiket" style="display:grid;gap:4px">${T('hz_meslek')}<input id="hz-meslek" list="hz-meslek-l" value="${esc(HZ_MESLEK.includes(g.meslek) ? T('hz_m_'+g.meslek) : (g.meslek||''))}" placeholder="${esc(T('hz_meslekPh'))}"><datalist id="hz-meslek-l">${HZ_MESLEK.map(m=>`<option value="${esc(T('hz_m_'+m))}">`).join('')}</datalist></label></div>`;
}
function hzIlerleme(x){
  const il = x.ilerleme; if(!il || il.bitti || !['sirada','calisiyor'].includes(x.durum)) return '';
  const ilk = (x.sonuclar||[]).some(s=>s.teslim && s.teslim.durum==='bitmedi');
  return `<div class="etiket" role="status" style="margin-top:6px">${T('hz_ilerleme', il.adim||0, il.toplam||1)}${il.ne && il.ne !== 'ilk' ? ' · '+esc(il.ne) : ''}${ilk?' · '+T('hz_ilk'):''}</div>`;
}
function hzTeslim(s){
  const d = s.teslim, M = d.maddeler||[], soz = d.sozlesme||{};
  const host = u => { try{ return new URL(u).hostname.replace(/^www\./, ''); }catch(_){ return ''; } };
  const url = m => ((m.kaynaklar||[])[0]||{}).url || '';
  const cumle = m => !m.alinti || url(m).includes('#') ? url(m) : url(m) + '#:~:text=' + encodeURIComponent(m.alinti.split(/\s+/).slice(0, 8).join(' ')).replace(/-/g, '%2D');
  const bas = m => url(m) ? `<a href="${esc(cumle(m))}" target="_blank" rel="noopener noreferrer">${esc(kisalt(m.bulgu, 120))}</a>` : esc(kisalt(m.bulgu, 120));
  const guv = m => `<span class="cip kucuk durgun" title="${esc(m.neden||'')}">${esc(m.guven.not)} · ${esc(T('hz_kaynakSay', m.guven.bagimsiz_kaynak))}</span> <button class="cip kucuk" data-tkyap="${esc(JSON.stringify({ad:m.bulgu||'', ne:m.alinti||m.sana_ne_demek||'', url:url(m), kaynak:host(url(m))}))}">${T('tk_yap')}</button>`;
  const alt = m => [m.sana_ne_demek, m.yenilik].filter(Boolean).map(esc).join(' · ');
  const altSat = m => (m.alinti ? `<div class="soluk" data-test="alinti" style="font-size:var(--t-3)">“${esc(m.alinti)}”</div>` : '') + (alt(m) ? `<div class="soluk" style="font-size:var(--t-3)">${alt(m)}</div>` : '');
  const satir = (m, on) => `<li style="margin:5px 0">${on||''}${bas(m)} ${guv(m)}${altSat(m)}</li>`;
  const td = 'style="text-align:left;padding:4px;border-bottom:1px solid var(--cizgi)"';
  const yollar = [(d.tried_paths||[]).length ? `${T('hz_denenen')} ${esc(d.tried_paths.slice(0,4).join('; '))}` : '', (s.sonraki_yol||[]).length ? `${T('hz_sonraki')} ${s.sonraki_yol.map(esc).join(' ')}` : '']
    .filter(Boolean).map(x=>`<div class="soluk" style="font-size:var(--t-3);margin-top:4px">${x}</div>`).join('');  // partial failure: said, never hidden (T6)
  const B = {
    karar: () => `<div style="font-size:var(--t-5);line-height:1.5;margin:6px 0"><b>${esc(soz.karar||'')}</b></div>`,
    maddeler: () => `<ul style="margin:4px 0 0 18px;font-size:var(--t-4)">${M.map(m=>satir(m)).join('')}</ul>`,
    adimlar: () => `<ol style="margin:4px 0 0 18px;font-size:var(--t-4)">${M.map(m=>satir(m, m.sonraki_adim ? `<b>${esc(m.sonraki_adim)}</b> ` : '')).join('')}</ol>`,
    alintilar: () => M.map(m=>`<blockquote class="sol-cizgi" style="margin:6px 0;font-size:var(--t-4)">“${bas(m)}” ${guv(m)}${altSat(m)}</blockquote>`).join(''),
    kanit: () => `<ul style="margin:4px 0 0 18px;font-size:var(--t-4)">${M.map(m=>`<li style="margin:5px 0">${guv(m)} ${bas(m)}${m.neden ? `<div class="soluk" style="font-size:var(--t-3)">${esc(m.neden)}</div>` : ''}</li>`).join('')}</ul>`,
    tablo: () => `<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:var(--t-3);margin-top:6px"><thead><tr>${['hz_sutBulgu','hz_sutGuven',...(d.eylemli?['hz_sutAdim']:[]),'hz_sutKaynak'].map(k=>`<th ${td}>${T(k)}</th>`).join('')}</tr></thead><tbody>${M.map(m=>`<tr><td ${td}>${bas(m)}</td><td ${td}>${guv(m)}</td>${d.eylemli ? `<td ${td}>${esc(m.sonraki_adim||'')}</td>` : ''}<td ${td}>${esc(host(url(m)))}</td></tr>`).join('')}</tbody></table></div>`,
    kontrol: () => `<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:6px">${T('hz_kontrol')}</div>`,
    kaynaklar: () => { const H = [...new Set(M.flatMap(m=>(m.kaynaklar||[]).map(k=>k.url)))].slice(0, 6);
      return H.length ? `<div class="dugmeler" style="margin-top:6px">${H.map(u=>`<a class="cip kucuk" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(u.replace(/^https?:\/\//,''),40))} ↗</a>`).join('')}</div>` : ''; },
  };
  if(d.durum !== 'hazir'){  // yok / erisilemedi / bitmedi: said plainly, never filled
    return `<div class="sol-cizgi ${d.durum==='erisilemedi'?'kir-c':d.durum==='bitmedi'?'':'sari-c'}" style="font-size:var(--t-4);margin-top:6px">${esc(soz.karar||'')}${yollar}</div>${d.durum==='bitmedi' && M.length ? B.maddeler() : ''}`;
  }
  const kart = s.kartlar||[];
  const tumu = kart.length > M.length ? `<details style="margin-top:6px"><summary class="etiket">${T('hz_tumu', kart.length)}</summary><ol style="margin:4px 0 0 18px;font-size:var(--t-3)">${kart.map(c=>`<li><a href="${esc(c.url||'')}" target="_blank" rel="noopener noreferrer">${esc(kisalt(c.baslik||'',110))}</a> <span class="soluk">· ${esc(host(c.url||''))}${typeof c.puan==='number'?' · '+c.puan+'/10':''}</span></li>`).join('')}</ol></details>` : '';
  return `${s.niyet ? `<div class="soluk" style="font-size:var(--t-3)">${T('hz_anla')} ${esc(T('ny_'+s.niyet))}${s.tazelik ? ' · ' + esc(T('tz_'+s.tazelik)) : ''}</div>` : ''}${(s.iskelet||['karar','maddeler','kaynaklar']).map(k=>(B[k]||(()=>''))()).join('')}${yollar}${tumu}`;
}
const hzAjanSira = new Set();  // shortcut: the wait lives in the open page, a closed page leaves the button; move it to the scan when scans run unattended
async function hzAjanBaslat(id){
  try{ const r = await post('/api/v2/radar-agent', {id, dil:A.dil}), d = r.data||{};
    tost(d.yok ? d.not : T('hz_ajanGitti', d.ajan)); await tazele(true); }catch(err){ tost(err.message||T('hata')); }
}
const hzAjanSat = x => {
  const a = (V.radar_ajan_durum||{})[x.id];
  if(a && a.durum === 'calisiyor') return `<div class="etiket" role="status" data-test="ajan-kosuyor" style="margin-top:8px">${T('hz_ajanKosuyor', esc(a.ad))}</div>`;
  if(['sirada','calisiyor'].includes(x.durum)) return '';
  const on = a && a.durum === 'olmadi' ? `<div class="sol-cizgi sari-c" data-test="ajan-olmadi" style="margin-top:8px;font-size:var(--t-3)">${esc(a.not)}</div>` : '';
  return `${on}<div class="dugmeler" style="margin-top:8px"><button class="cip kucuk" data-hzajan="${esc(x.id)}" title="${esc(T('hz_ajanAlt'))}">${T(a ? 'hz_ajanYine' : 'hz_ajan')}</button></div>`;
};
function hzBittiMi(){  // a scan that ended while the person looked elsewhere: one notice (4.1-3)
  for(const x of V.hizli||[]){
    const once = hzDurum[x.id]; hzDurum[x.id] = x.durum;
    if(once && once !== x.durum && hzAjanSira.delete(x.id)) hzAjanBaslat(x.id);
    if(once && once !== x.durum && x.durum === 'bitti'){
      const t = T('hz_bitti', kisalt(x.metin||'', 60)); tost(t);
      try{ if(window.Notification && Notification.permission === 'granted' && document.hidden) new Notification('Ellipix', {body:t}); }catch(_){}
    }
  }
  clearTimeout(hzIzle);
  if((V.hizli||[]).some(x=>['sirada','calisiyor'].includes(x.durum)) || Object.values(V.radar_ajan_durum||{}).some(a=>a.durum==='calisiyor')) hzIzle = setTimeout(() => tazele(false), 3000);  // stream: poll fast while one runs
}
const hzCip = d => `<span class="cip kucuk durgun ${d==='bitti'?'an-c':d==='hata'?'kir-c':'sari-c'}">${typeof AT==='function'?AT('d_'+d):d}</span>`;
function hzEkCiz(){ const k = document.getElementById('hz-ekler'); if(k) k.innerHTML = hzEk.map((v,i)=>`<span style="position:relative;display:inline-block;margin:6px 6px 0 0"><img src="${v}" alt="" style="height:64px;border:1px solid var(--cizgi)"><button data-hzkaldir="${i}" aria-label="x" class="cip kucuk" style="position:absolute;top:-6px;right:-6px">×</button></span>`).join(''); }
function hzResim(dosyalar){ [...dosyalar].filter(f=>f.type.startsWith('image/')).slice(0, 6-hzEk.length).forEach(f=>{ if(f.size > 8*1024*1024) return tost('8 MB+'); const r = new FileReader(); r.onload = () => { hzEk.push(r.result); hzEkCiz(); }; r.readAsDataURL(f); }); }
function hizli(){
  const L = (V.hizli||[]).filter(x=>x.mod!=='icerik').slice().reverse();
  const sat = (k, v) => v ? `<div style="font-size:var(--t-3);margin-top:4px"><b>${T(k)}:</b> ${esc(v)}</div>` : '';
  return `<div class="panel"><div class="b-kucuk">${T('hz_soru')}</div><div class="soluk" style="font-size:var(--t-4)">${T('hz_alt')}</div>
    <div id="hz-kutu" style="margin-top:10px"><textarea id="hz-metin" rows="4" style="width:100%;box-sizing:border-box" placeholder="${esc(T('hz_ph'))}">${esc(hzMetin)}</textarea>
    <div id="hz-ornek" style="margin-top:6px"></div><div id="hz-anla" style="margin-top:6px"></div><div class="soluk" style="font-size:var(--t-3);margin-top:4px">${T('hz_ipucu')}</div><div id="hz-ekler"></div>${hzHedefKutu()}
    <div class="dugmeler" style="margin-top:10px"><label class="cip kucuk" style="cursor:pointer">🖼 ${T('hz_resim')}<input type="file" accept="image/*" multiple id="hz-dosya" style="display:none"></label><button class="dug" data-hztara="1">${T('hz_tara')}</button><button class="dug ikinci" data-hztara="aynen" title="${esc(T('hz_aynenAlt'))}">${T('hz_aynen')}</button><button class="dug ikinci" data-hztara="iz" title="${esc(T('hz_izAlt'))}">${T('hz_iz')}</button></div></div></div>
  <div class="panel"><div class="b-kucuk">${T('hz_liste')} · ${L.length}</div>
    ${L.length ? L.map(x=>`<details ${x===L[0]?'open':''} style="margin-top:10px;border-top:1px solid var(--cizgi);padding-top:8px"><summary>${hzCip(x.durum)} <span class="etiket">${saatTarih(x.tarih)}</span> ${esc(kisalt(x.metin||((x.resim_sayisi||0)+' 🖼'),120))} ${x.usta&&x.usta.durum?`<span class="cip kucuk durgun ${x.usta.durum==='bekliyor'?'sari-c':x.usta.durum==='hata'?'kir-c':'an-c'}">${T('hz_usta')}: ${esc(x.usta.durum)}</span>`:''}</summary>
      ${hzIlerleme(x)}${x.hata?`<div class="sol-cizgi kir-c">${esc(x.hata)}</div>`:''}${hzAjanSat(x)}
      <div class="etiket" data-test="toplandi" style="margin-top:6px">${T('tk_toplandi')}: ${guzelTarih(x.tarih)} · ${T('tk_eskir')}: ${guzelTarih(hzEskir(x.tarih))}</div>
      ${(x.sonuclar||[]).map(s=>s.engel?`<div class="sol-cizgi sari-c" style="margin-top:8px"><b>${esc(kisalt(s.oge,90))}</b> · ${esc(s.engel)}</div>`:`<div class="sol-cizgi" style="margin-top:10px"><div class="b-kucuk" style="font-size:var(--t-4)">${esc(s.baslik||s.oge)} ${s.karar?`<span class="cip kucuk durgun ${s.karar==='dene'?'an-c':''}">${esc(s.karar)}</span>`:''}</div>
        <div class="dugmeler" style="margin:6px 0">${icerikBtn({baslik:s.baslik||s.oge, url:(s.kaynaklar||[])[0]||'', id:(x.id+'-'+esc(String(s.oge||'').length)), tur:'hizli'})}</div>${typeof kartIs==='function' ? kartIs('bulgu:'+x.id+'-'+((x.sonuclar||[]).indexOf(s)+1), s.baslik||s.oge) : ''}
        ${s.teslim ? hzTeslim(s) : hzRapor(s)}${(s.takip||[]).length ? `<div class="dugmeler" style="margin-top:6px"><span class="soluk" style="font-size:var(--t-3)">${T('hz_takip')}</span>${s.takip.map(f=>`<button class="cip kucuk durgun" ${f.mod==='iz' ? `data-hztakipiz="${esc(s.oge||'')}"` : `data-hzornek="${esc(f.metin)}"`}>${esc(f.metin)}</button>`).join('')}</div>` : ''}
        <div class="dugmeler" style="margin-top:6px">${(s.kaynaklar||[]).slice(0, s.yol==='ajan' ? 12 : 4).map(u=>`<a class="cip kucuk" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(u.replace(/^https?:\/\//,''),40))} ↗</a>`).join('')}${s.kart?`<button class="cip kucuk" data-hzkart="${esc(s.kart)}">${T('hz_kart')} ${esc(s.kart)}</button>`:''}</div></div>`).join('')}
      ${x.usta&&x.usta.not?`<div class="sol-cizgi an-c" style="margin-top:8px;font-size:var(--t-3)"><b>${T('hz_usta')}:</b> ${esc(x.usta.not)}</div>`:''}
      ${x.rapor?`<div class="dugmeler" style="margin-top:8px"><button class="cip kucuk" data-hzrapor="${esc(String(x.rapor).split('/').pop())}">📄 ${T('hz_rapor')}</button></div>`:''}
    </details>`).join('') : `<div class="bos">${T('hz_yok')}</div>`}</div>`;
}
/* #325 report for the person, not for us: what we understood -> one-line answer -> 3-5 sourced findings -> what it means
   for you -> trust and gaps (honest) -> sources. No internal headings ("what do we do wrong", reviewer notes). */
const hzEskir = t => { const d = new Date(String(t||'').slice(0,10)+'T00:00:00'); if(isNaN(d)) return ''; d.setDate(d.getDate()+30); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); };  // = teknik_masa.YARI_OMUR["trend"]
function hzRapor(s){
  const host = u => { try{ return new URL(u).hostname.replace(/^www\./, ''); }catch(_){ return ''; } };
  const kart = (s.kartlar||[]).slice(0, 5);
  const bul = kart.length ? `<div class="etiket" style="margin-top:10px">${T('hz_bulgular')}</div><ol style="margin:4px 0 0 18px;font-size:var(--t-4)">${kart.map(c => `<li style="margin:3px 0"><button class="cip kucuk" data-tkyap="${esc(JSON.stringify({ad:c.baslik||'', ne:c.metin||c.ozet||'', url:c.url||'', kaynak:c.kaynak||''}))}">${T('tk_yap')}</button> <a href="${esc(c.url||'')}" target="_blank" rel="noopener noreferrer">${esc(kisalt(c.baslik||'', 110))}</a> <span class="soluk">· ${esc(host(c.url||''))}${c.tarih ? ' · ' + esc(String(c.tarih).slice(0,10)) : ''}${typeof c.puan === 'number' ? ' · ' + c.puan + '/10' : ''}</span></li>`).join('')}</ol>` : '';
  const anl = s.anlasilan ? `<div class="soluk" style="font-size:var(--t-3);margin-bottom:4px">${T('hz_anladim')} ${esc(s.anlasilan)}${(s.sorgular||[]).length > 1 ? ' · ' + T('hz_aradim') + ' ' + s.sorgular.map(q => `<span class="cip kucuk durgun">${esc(kisalt(q, 40))}</span>`).join(' ') : ''}</div>` : '';
  const sen = s.ne ? `<div style="font-size:var(--t-4);margin-top:8px"><b>${T('hz_senin')}</b> ${esc(s.ne)}</div>` : '';
  const dene = s.deneme ? `<div style="font-size:var(--t-4);margin-top:4px"><b>${T('hz_dene')}</b> ${esc(s.deneme)}</div>` : '';
  const eks = (s.bakilamadi||[]).length ? `<div class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('hz_bakilamadi')} ${esc(s.bakilamadi.slice(0,3).join('; '))}</div>` : '';
  const guv = s.guven ? `<div class="soluk" style="font-size:var(--t-3);margin-top:6px"><b>${T('hz_guven')}:</b> ${esc(s.guven)}</div>` : '';
  return `${anl}<div style="font-size:var(--t-5);line-height:1.5">${s.guvenlik === 'supheli' ? `<span class="cip kucuk durgun" data-test="supheli">${T('hz_supheli')}</span> ` : ''}${esc(s.ne_bu||s.karar||'')}</div>${bul}${sen}${dene}${guv}${eks}`;
}
function tanir(P){
  if(!P) return '';
  const sat = (x, sag) => `<div class="satir" style="grid-template-columns:minmax(0,1fr) auto"><div style="font-size:var(--t-3)">${esc(x.ad||x.koken||x.anahtar)}${x.deger!=null?` <span class="etiket">${x.deger>0?'+':''}${esc(x.deger)}</span>`:''}${x.bitis!==undefined?` <span class="etiket">${esc(T('rd_bitis', x.bitis))}</span>`:''}</div><div class="sag">${sag}</div></div>`;
  return `<div class="panel"><div class="b-kucuk">${T('rd_tanir')}</div><div class="soluk" style="font-size:var(--t-3)">${T('rd_tanirAlt', P.n, P.gerekli)}</div>
    ${(P.ilgi||[]).length?`<div class="dugmeler" style="margin-top:8px"><span class="etiket">${T('rd_ilgi')}:</span>${P.ilgi.map(i=>`<span class="cip kucuk durgun">${esc(i)}</span>`).join('')}</div>`:''}
    ${(P.sevilen||[]).length?`<div class="etiket" style="margin-top:10px">${T('rd_sevilen')}</div><div class="liste">${P.sevilen.map(x=>sat(x, `<button class="cip kucuk" data-rdunut="${esc(x.koken)}">${T('rd_unut')}</button>`)).join('')}</div>`:''}
    ${(P.sevilmeyen||[]).length?`<div class="etiket" style="margin-top:10px">${T('rd_sevilmeyen')}</div><div class="liste">${P.sevilmeyen.map(x=>sat(x, `<button class="cip kucuk" data-rdunut="${esc(x.koken)}">${T('rd_unut')}</button>`)).join('')}</div>`:''}
    ${(P.sessiz||[]).length?`<div class="etiket" style="margin-top:10px">${T('rd_sessizler')}</div><div class="liste">${P.sessiz.map(x=>sat(x, `<button class="cip kucuk" data-rdsesac="${esc(x.anahtar)}">${T('rd_ac')}</button>`)).join('')}</div>`:''}</div>`;
}
// #296: which agent does which scan is set in one place, Settings › Scans and agents (tarama-ajan.js); Radar links there
const kimPanel = () => !V.radar_tarama_ajanlari ? '' : `<div class="panel" data-rota="tarama-ajan"><div class="b-kucuk">${T('rd_kimBas')}</div><div class="soluk" style="font-size:var(--t-3);margin:4px 0 8px">${T('rd_kimAlt')}</div>
  <button class="metin-dug" data-rdkimgit="1">${T('rd_kimGit')} →</button></div>`;
document.addEventListener('click', e => { if(e.target.closest && e.target.closest('[data-rdkimgit]') && window.ayarAc) ayarAc('tarama'); });
// #295: turning on a scan that reads with the person's own session explains the extension first; "Not now" leaves it off
function eklentiSor(){
  return new Promise(cevap => {
    const e = V.radar_eklenti || {}, html = `<h2 class="b-orta" style="margin:0 0 8px">${T('rd_ekBas')}</h2><p class="soluk" style="margin:0 0 10px">${T('rd_ekNeden')}</p>
      <div style="font-size:var(--t-3)">${T('rd_adimlar', esc(e.klasor||''))}</div>${e.anahtar?`<div class="etiket" style="margin-top:6px">${T('rd_anahtar')}: <code>${gizliAnahtar(e.anahtar)}</code> <button class="cip kucuk" data-rdkopya="1">${T('rd_kopyala')}</button></div>`:''}
      <div class="dugmeler" style="margin-top:12px"><button class="dug kucuk" data-ekcevap="1">${T('rd_ekKurdum')}</button><button class="dug ikinci kucuk" data-ekcevap="0">${T('rd_ekSimdiDegil')}</button></div>`;
    if(typeof pencereAc !== 'function') return cevap(confirm(T('rd_ekBas') + '\n\n' + T('rd_ekNeden')));
    const d = pencereAc('rd-eklenti-pen', html, T('rd_ekBas'));
    d.onclick = ev => { const b = ev.target.closest('[data-ekcevap]'); if(!b) return; d.classList.remove('acik'); cevap(b.dataset.ekcevap === '1'); };
  });
}
function konular(){
  const K = V.konular||{}, sen = K.konular||[], oto = K.otopsi||[], kay = K.kaynaklar||[];
  const satir = (x, ust, alt) => `<div class="satir" data-konusatir="${esc(x.id)}"><div>${knCip(x.durum)}</div><div><div class="baslik">${ust}</div>${alt?`<div class="alt">${alt}</div>`:''}</div><div class="sag">${knDug(x.id, x.durum)}</div></div>`;
  const otoAcik = x => /^(bekliyor|başladı)/.test(x.md_durum||'') && x.durum==='aktif' && !x.engelleyen;
  const otoSira = [...oto.filter(otoAcik), ...oto.filter(x=>!otoAcik(x))];
  const gruplar = [...new Set(kay.map(k=>k.grup))];
  const st = K.son_tarama||{};
  return `<div class="panel"><div class="soluk" style="font-size:var(--t-4)">${T('kn_alt')}</div>
    ${st.tarih?`<div class="sol-cizgi an-c" style="margin-top:10px;font-size:var(--t-3)"><b>${T('kn_son')}:</b> ${esc(st.tarih)} · ${esc(st.toplanan)} ${T('kn_tarandi')} · ${st.iyi} ${T('kn_iyi')} (${st.guclu} ${T('kn_guclu')}) · ${st.kart} ${T('kn_kart')} · <button class="cip kucuk" data-git="bilgi" data-altgit="raporlar" data-rapor="${esc(st.rapor)}">📄 ${esc(st.rapor)}</button>${st.kapi?`<div class="soluk" style="font-size:var(--t-3)">${T('kn_kapi')}: ${esc(st.kapi)}</div>`:''}</div>`:''}</div>
  <div class="panel"><div class="blok-bas"><span class="b-kucuk">${T('kn_senin')}</span><button class="dug ikinci kucuk" data-knekle="1">${T('kn_ekle')}</button></div>
    ${knEkle?`<form class="ekle-form" data-konuform="1" style="margin:10px 0"><input name="ad" placeholder="${esc(T('kn_ad'))}" required><input name="anahtar" placeholder="${esc(T('kn_anahtar'))}"><select name="durum" aria-label="status"><option value="aktif">${T('kd_aktif')}</option><option value="durduruldu">${T('kd_durduruldu')}</option><option value="iptal">${T('kd_iptal')}</option></select><button class="dug kucuk">${T('kn_ekleDug')}</button></form>`:''}
    <div class="liste">${sen.map(x=>satir(x, esc(x.ad) + ` <button class="cip kucuk" data-knduz="${esc(x.id)}">${T('kn_anahtarDuz')}</button>` + (x.durum==='aktif' ? `<div class="dugmeler" style="margin:6px 0 0">${icerikBtn({baslik:x.ad, url:'', id:x.id, tur:'konu'})}</div>${typeof kartIs==='function' ? kartIs('bulgu:kn-'+x.id, x.ad) : ''}` : ''), (knDuz.has(x.id)?`<span class="mini-form" style="display:flex"><input id="ka-${esc(x.id)}" value="${esc((x.anahtar||[]).join(', '))}"><button class="cip kucuk" data-knkaydet="${esc(x.id)}">${T('kn_anahtarKaydet')}</button></span>`:esc((x.anahtar||[]).join(', '))) + (x.neden?` · ${esc(x.neden)}`:''))).join('') || `<div class="bos">—</div>`}</div></div>
  <div class="panel"><div class="blok-bas"><span class="b-kucuk">${T('kn_otopsi')}</span><span class="etiket">${T('kn_acik', K.acik_otopsi||0)}</span></div>
    <div class="liste">${otoSira.map(x=>satir(x, `#${x.no} · ${esc(x.ad)}`, `${esc(x.md_durum)}${x.engelleyen?` · <b class="kir">${esc(T('kn_engel', x.engelleyen))}</b>`:''}`)).join('') || `<div class="bos">—</div>`}</div></div>
  <div class="panel"><div class="blok-bas"><span class="b-kucuk">${T('kn_kaynak')}</span><span class="etiket">${T('kn_plan', kay.filter(k=>k.durum==='aktif').length)} · ${T('kn_kapali', kay.filter(k=>k.durum!=='aktif').length)}</span><button class="dug ikinci kucuk" data-kyekle="1">${T('kn_kaynakEkle')}</button></div>
    ${K.maliyet?`<div class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('rd_maliyet', K.maliyet.ucretsiz, K.maliyet.kredili)}</div>`:''}
    ${kyEkle?`<form data-kaynakform="1" class="ekle-form" style="margin:10px 0"><select name="tur" aria-label="${T('kn_tur')}">${[['rss','RSS'],['youtube','YouTube'],['reddit','Reddit'],['github','GitHub'],['haber',T('haber')]].map(([v,a])=>`<option value="${v}" ${kyOn.tur===v?'selected':''}>${a}</option>`).join('')}</select><input name="deger" placeholder="${esc(T('kn_deger'))}" value="${esc(kyOn.deger||'')}" required><input name="ad" placeholder="${esc(T('kn_kad'))}"><select name="bolge" aria-label="${T('kn_bolge')}"><option value="">${T('kn_bolge')}</option>${['TR','CN','JP','KR','US'].map(b=>`<option>${b}</option>`).join('')}</select><button class="dug kucuk">${T('kn_ekleDug')}</button></form>`:''}
    ${gruplar.map(g=>{ const L = kay.filter(k=>k.grup===g), kap = L.filter(k=>k.durum!=='aktif').length;
      return `<details ${kap?'open':''} style="margin-top:8px"><summary class="etiket">${esc(g)} · ${L.length}${kap?` · ${T('kn_kapali', kap)}`:''}</summary><div class="liste">${L.map(x=>satir(x, esc(x.ad) + (x.bolge?` <span class="cip kucuk durgun">${esc(x.bolge)}</span>`:'') + (x.sinyal?` <span class="cip kucuk durgun sari-c">${T('rd_sinyal').split(' · ')[0]}</span>`:''), [x.kesif?T('kn_kesif'):'', x.tur==='x_oturum'?T('rd_oturum'):''].filter(Boolean).join(' · '))).join('')}</div></details>`; }).join('')}</div>
  ${(K.oncu||[]).length?`<div class="panel"><div class="b-kucuk">${T('rd_oncu')}</div><div class="soluk" style="font-size:var(--t-3)">${T('rd_oncuAlt')}</div><div class="liste">${K.oncu.map(o=>`<div class="satir" style="grid-template-columns:minmax(0,1fr) auto"><div><div class="baslik">${esc(o.kaynak)}</div><div class="alt">${T('rd_oncuSatir', o.ilk, Math.round(o.isabet*100), o.onde_gun)}</div></div><div class="sag"><button class="cip kucuk" data-oncuekle="${esc(o.kaynak)}">+ ${T('rd_ekle')}</button></div></div>`).join('')}</div></div>`:''}
  ${tanir(K.profil)}
  ${kimPanel()}
  ${V.radar_eklenti?`<div class="panel"><div class="b-kucuk">${T('rd_eklenti')}</div><div class="soluk" style="font-size:var(--t-3)">${T('rd_eklentiAlt')}</div>
    <div class="dugmeler" style="margin-top:8px;align-items:center"><span class="etiket">${T('rd_anahtar')}:</span> <code id="rd-anahtar" title="${A.dil==='en'?'Hidden: Copy puts it on the clipboard':'Gizli: Kopyala panoya alır'}">${gizliAnahtar(V.radar_eklenti.anahtar)}</code> <button class="cip kucuk" data-rdkopya="1">${T('rd_kopyala')}</button></div>
    <details style="margin-top:8px"><summary>${T('rd_nasil')}</summary><div style="font-size:var(--t-3)">${T('rd_adimlar', esc(V.radar_eklenti.klasor||''))}</div></details></div>`:''}`;
}
document.addEventListener('keydown', e => {
  const m = e.target.closest && e.target.closest('[data-rdkullanic]'); if(!m) return;
  const L = [...m.querySelectorAll('[role=menuitem],input')].filter(x => !x.hidden && x.offsetParent !== null), i = L.indexOf(e.target);
  if(e.key === 'ArrowDown' || e.key === 'ArrowUp'){ e.preventDefault(); const n = L[(i + (e.key === 'ArrowDown' ? 1 : -1) + L.length) % L.length]; if(n) n.focus(); }
  if(e.key === 'Escape'){ const id = m.dataset.rdkullanic; rdAc.kullan = {}; rdAc.ara = {}; Promise.resolve(ciz()).then(() => { const b = document.querySelector(`[data-rdkullan="${CSS.escape(id)}"]`); if(b) b.focus(); }); }
});
document.addEventListener('input', e => { const i = e.target.closest && e.target.closest('[data-rdkara]'); if(!i) return;
  const q = i.value.trim().toLocaleLowerCase(), k = i.parentElement.querySelector('[data-rdksonuc]'); let n = 0;
  k.querySelectorAll('[data-proje]').forEach(b => { const ok = !q || b.dataset.ad.includes(q); b.hidden = !ok; n += ok; }); k.querySelector('.rd-k-yok').hidden = n > 0; });
document.addEventListener('click', e => {
  const b = e.target.closest('[data-icgonder],[data-deringonder],[data-plkaynak],[data-kigonder]'), k = b && b.closest('[data-rdkart]');
  if(!k) return;
  post('/api/v2/radar/mark', {tur:'ise_yaradi', kart:k.dataset.rdkart, koken:k.dataset.koken||'', baslik:(k.querySelector('.baslik')||{}).textContent||''}).catch(()=>{});
}, true);
// K37: the technique table (pano_core/teknik_masa.py): state, half-life, what enters a plan
function teknikKartlari(){
  const L = V.radar_teknik||[], sec = (k, alan, D) => `<select data-tkdegis="${esc(k.id)}" data-alan="${alan}" aria-label="${esc(alan)}">${Object.entries(D).map(([v, ad])=>`<option value="${v}" ${k[alan]===v?'selected':''}>${esc(ad)}</option>`).join('')}</select>`;
  return `<div class="panel"><div class="soluk" style="font-size:var(--t-4)">${T('tk_alt')}</div></div>
  ${L.length ? `<div class="liste" data-tkliste>${L.map(k=>`<div class="satir" data-tkkart="${esc(k.id)}" style="grid-template-columns:minmax(0,1fr) auto${k.arsiv?';opacity:.6':''}"><div>
    <div class="baslik">${k.url?`<a href="${esc(k.url)}" target="_blank" rel="noopener noreferrer">${esc(k.ad)}</a>`:esc(k.ad)}</div>
    ${k.ne?`<div class="alt">${esc(k.ne)}</div>`:''}
    <div class="alt">${T('tk_toplandi')}: ${esc(k.toplandi||'')} · ${k.eskir?`${T('tk_eskir')}: ${esc(k.eskir)}`:T('tk_eskirYok')}${k.kaynak?` · ${esc(k.kaynak)}`:''}</div>
    ${k.bayat?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:4px">${T('tk_bayat')}</div>`:''}</div>
    <div class="sag" style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">${sec(k,'durum',T('tk_durum'))}${sec(k,'tur',T('tk_tur'))}<button class="cip kucuk" data-tkarsiv="${esc(k.id)}" data-deger="${k.arsiv?'0':'1'}">${T(k.arsiv?'tk_geri':'tk_arsiv')}</button></div></div>`).join('')}</div>` : `<div class="bos">${T('tk_yok')}</div>`}`;
}
document.addEventListener('change', async e => { const s = e.target.closest && e.target.closest('[data-tkdegis]'); if(!s) return;
  try{ await post('/api/v2/radar/technique', {id:s.dataset.tkdegis, alan:s.dataset.alan, deger:s.value}); await tazele(true); }catch(err){ tost(err.message||T('hata')); } });
BOLUM.radar = {
  alt: [['onemli','rd_onemli'],['gundem','rd_gundem'],['xmasa','rd_xmasa'],['hizli','rd_hizli'],['teknik','rd_teknik'],['konular','rd_konular'],['arsiv','rd_arsiv'],['yarisma','rd_yarisma'],['rapor','rd_rapor']],
  // Tur 23: few views in sight. 28 Oct: X desk and reports back in sight; quick scan in sight on the person's own desk,
  // where it runs (apps/radar/quick.py: open sources, no key needed); archive and competitions have no data here yet
  get gizli(){ return [...(V && V.own_desk ? [] : ['hizli']), 'arsiv', 'yarisma']; },
  sayac: k => k==='onemli' ? ((V.radar_onemli||{}).liste||[]).length : k==='hizli' ? (V.hizli||[]).filter(x=>['sirada','calisiyor'].includes(x.durum)).length : 0,
  rozet: () => ((V.radar_onemli||{}).liste||[]).filter(x=>!x.akibet).length,
  ciz(a){ return bolumBas('radar', taraKutu()) + (a==='teknik' ? teknikKartlari() : a==='rapor' ? raporlar() : a==='konular' ? konular() : a==='hizli' ? hizli() : a==='gundem' ? gundem() : a==='xmasa' ? xMasaCiz() : a==='arsiv' ? arsiv() : a==='yarisma' ? yarisma() : onemli()); },
  async sonra(kok, a){
    if(a==='rapor' && window.radarRapor) await okuyucuYukle($('#radar-md'), $('#radar-toc'), '/api/rapor?ad='+encodeURIComponent(window.radarRapor), window.radarRapor);
    if(a==='hizli'){ hzEkCiz(); hzAnlaCiz(); hzBittiMi(); if(!hzAnla && !hzMetin.trim()) hzAnlaSor(); const m = $('#hz-metin'), k = $('#hz-kutu'), d = $('#hz-dosya');
      [['hz-amac','amac'],['hz-zaman','zaman_bicim'],['hz-bildigin','bildigin'],['hz-meslek','meslek']].forEach(([id, f]) => { const e = document.getElementById(id); if(e) e.addEventListener(e.tagName === 'SELECT' ? 'change' : 'input', () => { hzHedef[f] = f === 'meslek' ? hzMeslekAnahtar(e.value) : e.value; }); });
      if(k) k.addEventListener('change', e => { if(e.target.id === 'hz-niyet'){ hzNiyet = e.target.value; hzAnlaCiz(); } });
      if(m){ m.addEventListener('input', ()=>{ hzMetin = m.value; hzAnlaSor(); }); m.addEventListener('paste', e=>{ const r = [...(e.clipboardData?.files||[])].filter(f=>f.type.startsWith('image/')); if(r.length){ e.preventDefault(); hzResim(r); } }); }
      if(k){ k.addEventListener('dragover', e=>e.preventDefault()); k.addEventListener('drop', e=>{ e.preventDefault(); hzResim(e.dataTransfer.files); }); }
      if(d) d.addEventListener('change', ()=>hzResim(d.files)); }
  },
  async gonder(e){
    const kf = e.target.closest('[data-kaynakform]');
    if(kf){ try{ await post('/api/v2/layout/source', Object.fromEntries(new FormData(kf).entries())); kyEkle = false; tost(T('kn_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    const f = e.target.closest('[data-konuform]'); if(!f) return;
    try{ await post('/api/v2/topic', {islem:'ekle', ...Object.fromEntries(new FormData(f).entries())}); knEkle = false; tost(T('kn_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); }
  },
  async tikla(e, t){
    if(window.xMasaTikla && await xMasaTikla(e, t)) return;
    /* 20 Oct: data-icerikyap now lives on the shared anlik.js button (note box) */ if(false && t.dataset.icerikyap){ try{ await post('/api/v2/content-idea', {bulgu:JSON.parse(t.dataset.icerikyap)}); tost(T('icerikGitti')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.depoac){ window.depoAra = t.dataset.depoac; return git('bilgi', 'kaynaklar'); }
    if(t.dataset.hzniyet){ hzNiyet = t.dataset.hzniyet; return hzAnlaCiz(); }
    if(t.dataset.hzornek){ const m = $('#hz-metin'); hzMetin = t.dataset.hzornek; if(m){ m.value = hzMetin; m.focus(); } return hzAnlaSor(); }  // only writes the text: the person edits it
    if(t.dataset.hzbrif){ return kopyala((hzAnla && hzAnla.brif) || ''); }
    if(t.dataset.hztakipiz){ t.disabled = true; try{ await post('/api/v2/quick-scan', {metin:t.dataset.hztakipiz, niyet:'iz'}); tost(T('hz_gitti')); await tazele(true); }catch(err){ tost(err.message||T('hata')); t.disabled = false; } return; }
    if(t.dataset.hzkaldir){ hzEk.splice(+t.dataset.hzkaldir, 1); return hzEkCiz(); }
    if(t.dataset.hzajan){ t.disabled = true; await hzAjanBaslat(t.dataset.hzajan); return; }
    if(t.dataset.rdolcu){ return git('radar', 'konular'); }
    if(t.dataset.hztara){
      hzMetin = ($('#hz-metin')||{}).value||''; if(!hzMetin.trim() && !hzEk.length) return tost(T('hz_bos'));
      t.disabled = true;
      try{ if(window.Notification && Notification.permission === 'default') Notification.requestPermission().catch(()=>{});  // to say "done" if the person leaves
        const yeni = await post('/api/v2/quick-scan', {metin:hzMetin, ekler:hzEk.map(v=>({veri:v})), niyet:['aynen','iz'].includes(t.dataset.hztara) ? t.dataset.hztara : hzNiyet || (hzAnla && hzAnla.goster ? hzAnla.niyet : ''), hedef:{...hzHedef, ulke:((navigator.language||'').split('-')[1]||'')}});
        const kim = (V.radar_tarama_ajanlari||{}).hizli||'ellipix'; if(kim !== 'ellipix' && !kim.startsWith('model:') && yeni.id) hzAjanSira.add(yeni.id);  // the agent chosen in Settings > Radar researches it too
        hzMetin = ''; hzEk = []; hzNiyet = ''; hzAnla = null; hzDiger = false; tost(T('hz_gitti')); await tazele(true); }catch(err){ tost(err.message||T('hata')); t.disabled = false; }
      return;
    }
    if(t.dataset.hzrapor){ window.raporSecili = t.dataset.hzrapor; return git('bilgi', 'raporlar'); }
    if(t.dataset.hzkart){ const d = (V.depo||[]).find(x=>x.id===t.dataset.hzkart); window.depoAra = d ? d.ad : t.dataset.hzkart; return git('bilgi', 'kaynaklar'); }
    const isaret = async (b, ok) => { try{ await post('/api/v2/radar/mark', b); if(ok) tost(T(ok)); await tazele(true); }catch(err){ tost(err.message||T('hata')); } };
    if(t.dataset.rdmenu){ rdAc.menu[t.dataset.rdmenu] = !rdAc.menu[t.dataset.rdmenu]; return ciz(); }
    if(t.dataset.rdbegen){ return isaret({...JSON.parse(t.dataset.rdbegen), tur:'kaydet'}, 'rd_kaydedildi'); }
    if(t.dataset.rdkullan){ const id = t.dataset.rdkullan;
      if(!projeler().length) t.dataset.rdproje = id;  // no project yet: no picker, this click starts one (next branch)
      else { const ac = !rdAc.kullan[id]; rdAc.kullan = {}; rdAc.ara = {}; if(ac) rdAc.kullan[id] = true; await ciz();
      if(ac){ const m = document.querySelector(`[data-rdkullanic="${CSS.escape(id)}"] [role=menuitem]`); if(m) m.focus(); } return; } }
    if(t.dataset.rdkbaska){ rdAc.ara[t.dataset.rdkbaska] = true; await ciz(); const i = document.querySelector(`[data-rdkara="${CSS.escape(t.dataset.rdkbaska)}"]`); if(i) i.focus(); return; }
    if(t.dataset.rdproje){ t.disabled = true; rdAc.kullan = {};  // Tur 2a step 7: one click, a project with 3 cards and the source card
      try{ const r = await post('/api/v2/radar/to-project', {kart:t.dataset.rdproje, dil:A.dil}); if(!r.ok) throw new Error(r.hata||T('hata'));
        await tazele(true); const ad = ((V.projeler||[]).find(p => p.id === r.proje) || {}).ad || '';
        if(window.tuvalAc) window.tuvalAc(r.proje); tost(T('rd_projeOldu', kisalt(ad, 40))); }catch(err){ tost(err.message||T('hata')); t.disabled = false; } return; }
    if(t.dataset.tkarsiv){ try{ await post('/api/v2/radar/technique', {id:t.dataset.tkarsiv, alan:'arsiv', deger:t.dataset.deger}); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.tkyap){ try{ await post('/api/v2/radar/technique', JSON.parse(t.dataset.tkyap)); tost(T('tk_oldu')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.rdtuval){ rdAc.kullan = {}; try{ const son = window.sonProje && window.sonProje(), r = await post('/api/v2/radar/to-canvas', {kart:t.dataset.rdtuval, proje: t.dataset.proje || (son ? son.id : '')});
      ciz();
      const ad = ((V.projeler||[]).find(p => p.id === r.proje) || {}).ad || '';  // olcum.md, finding 4: the toast names the project and opens it
      if(ad && window.tostAc) window.tostAc(T('rd_tuvaleEklendi', kisalt(ad, 40)), T('rd_ac'), () => window.tuvalAc(r.proje)); else tost(T('rd_tuvaleGitti')); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.rdgun){ try{ const j = await post('/api/v2/radar/archive', {tarih:t.dataset.rdgun}); arsivGun = t.dataset.rdgun; arsivKart = j.kartlar||[]; await ciz(); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.rdatla){ rdAc.atla[t.dataset.rdatla] = !rdAc.atla[t.dataset.rdatla]; return ciz(); }
    if(t.dataset.rdses){ rdAc.ses[t.dataset.rdses] = !rdAc.ses[t.dataset.rdses]; return ciz(); }
    if(t.dataset.rdatlaneden){ return isaret({...JSON.parse(t.dataset.rdatlaneden), tur:'atla', neden:t.dataset.neden}, 'rd_kaydedildi'); }
    if(t.dataset.rditiraz){ const k = t.closest('[data-rdkart]'); return isaret({tur:'itiraz', kart:t.dataset.rditiraz, koken:(k&&k.dataset.koken)||'', olcut:t.dataset.olcut, yon:t.dataset.yon}, 'rd_kaydedildi'); }
    if(t.dataset.rdunut){ return isaret({tur:'unut', koken:t.dataset.rdunut}, 'rd_kaydedildi'); }
    if(t.dataset.rdsesgun!==undefined){ try{ await post('/api/v2/radar/quiet', {anahtar:t.dataset.rdsesgun, gun:+t.dataset.gun}); tost(T('kn_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.rdsesac){ try{ await post('/api/v2/radar/quiet', {anahtar:t.dataset.rdsesac, ac:true}); tost(T('kn_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.rdizle){ const b = JSON.parse(t.dataset.rdizle);
      try{ await post('/api/v2/topic', {islem:'ekle', ad:t.dataset.ad, anahtar:t.dataset.ad}); }catch(err){ if(!/zaten|exists/.test(err.message||'')) return tost(err.message||T('hata')); }
      return isaret({...b, tur:'izle'}, 'rd_izlendi'); }
    if(t.dataset.rdkopya){ return kopyala((V.radar_eklenti||{}).anahtar || ''); }
    if(t.dataset.oncuekle){ kyEkle = true; kyOn = {tur:'rss', deger:'https://' + t.dataset.oncuekle.split('/')[0] + '/'}; await ciz(); const i = document.querySelector('[data-kaynakform] input[name=deger]'); if(i) i.focus(); return; }
    if(t.dataset.kyekle){ kyEkle = !kyEkle; kyOn = {}; await ciz(); const i = document.querySelector('[data-kaynakform] input'); if(i) i.focus(); return; }
    if(t.dataset.knduz){ knDuz.has(t.dataset.knduz) ? knDuz.delete(t.dataset.knduz) : knDuz.add(t.dataset.knduz); return ciz(); }
    if(t.dataset.knkaydet){ try{ await post('/api/v2/layout/topic', {id:t.dataset.knkaydet, anahtar:(document.getElementById('ka-'+t.dataset.knkaydet)||{}).value||''}); knDuz.delete(t.dataset.knkaydet); tost(T('kn_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(t.dataset.knekle){ knEkle = !knEkle; await ciz(); const i = document.querySelector('[data-konuform] input'); if(i) i.focus(); return; }
    if(t.dataset.konu){
      if(t.dataset.kdurum==='iptal' && !confirm(T('kn_iptalSor'))) return;
      const ky = ((V.konular||{}).kaynaklar||[]).find(k => k.id === t.dataset.konu);
      if(t.dataset.kdurum==='aktif' && ky && ky.tur==='x_oturum' && !(await eklentiSor())) return;
      try{ await post('/api/v2/topic', {id:t.dataset.konu, durum:t.dataset.kdurum, neden:'Ellipix'}); tost(T('kn_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); }
      return;
    }
    if(t.dataset.rrapor){ window.radarRapor = t.dataset.rrapor; t.closest('.ok-liste').querySelectorAll('button.on').forEach(b=>b.classList.remove('on')); t.classList.add('on'); const md = $('#radar-md'); await okuyucuYukle(md, $('#radar-toc'), '/api/rapor?ad='+encodeURIComponent(t.dataset.rrapor), t.dataset.rrapor); if(innerWidth<=900) md.scrollIntoView({behavior:'smooth'}); return; }
    if(t.dataset.hzdiger){ hzDiger = true; return hzAnlaCiz(); }
    if(t.dataset.radartara){ try{ const j = await post('/api/radar-tara', {}); tost(j.ok ? (j.zaten ? T('taraZaten') : j.sirada ? T('taraSirada', j.sirada) : T('taraBasladi')) : (j.hata||T('hata'))); await tazele(true); }catch(err){ tost(err.message||T('hata')); } }
  }
};
})();

/* Audit TUR6 9: a quick scan that ends while the person is on another screen still says so. The server's last
   notices (bildirim.jsonl) ride on /api/veri; seen ids stay in this browser. While a scan runs, refresh faster. */
(() => {
  const anahtar = 'rd-bildirim-gordum', sozluk = () => ((YEREL.radar||{})[A.dil==='en'?'en':'tr'])||{};
  let gordum = null;
  setInterval(() => {
    if(typeof V !== 'object' || !V) return;
    const L = V.radar_bildirim||[];
    if(gordum === null){ try{ gordum = new Set(JSON.parse(yerel.al(anahtar)||'null') || L.map(x=>x.id)); }catch(_){ gordum = new Set(L.map(x=>x.id)); } }
    const yeni = L.filter(x=>x.id && !gordum.has(x.id));
    if(yeni.length){
      const burada = sekme === 'radar' && altSecili('radar') === 'hizli';  // there, hzBittiMi already said it
      for(const x of yeni){
        gordum.add(x.id);
        if(burada) continue;
        const xm = x.tur === 'xmasa', f = xm ? T('xm_bildirim', x.metin||'') : sozluk().hz_bitti, t = xm ? f : typeof f === 'function' ? f(kisalt(x.metin||'', 60)) : String(x.metin||'');
        if(window.tostAc) window.tostAc(t, sozluk().rd_ac || 'OK', () => git('radar', xm ? 'xmasa' : 'hizli')); else tost(t);
        try{ if(window.Notification && Notification.permission === 'granted' && document.hidden) new Notification('Ellipix', {body:t}); }catch(_){}
      }
      yerel.koy(anahtar, JSON.stringify([...gordum].slice(-60)));
    }
    if((V.hizli||[]).some(x=>['sirada','calisiyor'].includes(x.durum)) && !(sekme === 'radar' && altSecili('radar') === 'hizli')) tazele(false);
  }, 5000);
})();
