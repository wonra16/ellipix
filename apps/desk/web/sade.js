/* Ellipix · SIMPLE DESK (ledger #280): Option A with B's one text box in the Assistant panel.
   - "+ Add" everywhere (rail button, phone "+", Ctrl K, N I P L D keys inside the box): Note · Job · Project · Link · File.
     "Where" = the project you opened last, or the Inbox; a note never lands on a sample board; a new project is blank
     (a template is optional, one link away).
   - Ctrl K finds pages, records and actions; with an empty box it lists the actions first.
   - Assistant panel (right): "Now" (who works, Watch / Take over), waiting changes, chat and one box with
     "Save as note · Open as job · @agent · File".
   - Small helpers: a toast with one action ("Added to the Kafe Pera canvas · Open"), the profile menu.
   Loaded after urun.js; wraps window.* the same way urun.js wraps the core. Opus · Claude · wonra */
sozlukEkle({
en:{ corr_accept:'Accept', corr_back:'Go back to the old version', sd_ekle:'+ Add', sd_ekleBas:'Add', sd_not:'Note', sd_is:'Job', sd_proje:'Project', sd_link:'Link', sd_dosya:'File',
  sd_cumleBas:'What do you want to do?', sd_cumlePh:'e.g. a short film from my script, with visuals for each scene', sd_cumleDug:'Start', sd_cumleAlt:'Write it in a sentence: the Assistant suggests where it goes and asks what it needs.', sd_yaDa:'or add one thing',
  sd_nereye:'Where', sd_gelen:'Inbox', sd_son:'(last opened)', sd_kaydet:'Save', sd_vazgec:'Cancel',
  sd_notPh:'Write your note… Enter saves', sd_isPh:'What needs doing?', sd_projePh:'Project name', sd_linkPh:'https://…', sd_linkAdPh:'What is it? (optional)', sd_dosyaA:'Pick an image (files other than images arrive later).',
  sd_sablon:'Start from a template', sd_bosProje:'A blank project opens; you can add steps on its canvas.',
  sd_notOldu:p=>`Note added to ${p}.`, sd_isOldu:p=>`Job added to ${p}.`, sd_projeOldu:p=>`Project “${p}” opened.`, sd_linkOldu:'Saved to Knowledge › Sources.', sd_dosyaOldu:p=>`File added to ${p}.`, sd_yalnizResim:'Only images for now.',
  sd_ac:'Open', sd_tuvalOldu:p=>`Added to the canvas of ${p}.`,
  sd_eNot:'Add a note', sd_eIs:'Add a job', sd_eProje:'New project', sd_eLink:'Add a link', sd_eDosya:'Add a file', sd_eAsistan:'Open the Assistant',
  sd_simdi:'Now', sd_kimseYok:'No agent is working right now.', sd_izle:'Watch', sd_masa:'Agent desk: sessions, approvals, queued work', sd_devral:'Take over', sd_devralindi:'The job is yours; the agent stopped.',
  sd_bekliyor:n=>`${n} of your requests are waiting`, sd_isle:'Process now', sd_bildir:'Notify',
  sd_ckNot:'Save as note', sd_ckAjan:'@ agent', sd_ckIs:'Open as job', sd_ckDosya:'File', sd_ckPh:n=>`Write to ${n}: a note, a job, a question… or drop a link`, sd_ckDaha:'More: job type and tag',
  sd_sende:'Yours now', sd_bitir:'Finish', sd_bitirA:'The job stays with you; the frame closes.', sd_durdur:'Stop and take over',
  sd_t_ayrinti:'Details', sd_t_kitap:'Knowledge', sd_t_calisiyor:'Working', sd_guven:'It always asks before it changes anything, and you can stop it any time.',
  sd_rolAsistan:'Runs Ellipix for you; hands work to the team.', sd_bugun:'today', sd_onayla:'Approve', sd_sonra:'Later',
  sd_kitapA:n=>`What ${n} knows and reads before it works.`, sd_kaynaklar:'Sources', sd_kararDers:'Decisions and lessons', sd_raporlar:'Reports', sd_tanima:'How I know you', sd_sonKaynak:'Latest sources',
  sd_ogret:'Teach a task', sd_ogretPh:'Tell it step by step how you do it. It turns this into a skill and asks before it uses it.', sd_ogretOldu:n=>`Sent to ${n} as a skill to learn.`,
  sd_bag:'Connections', sd_bagAra:'Search connections', sd_bagOner:'Suggested for you', sd_bagEkle:'Add', sd_bagKat:{hepsi:'All', ajan:'Agents', kaynak:'Radar sources', arac:'Tools (MCP)'}, sd_bagBagli:n=>`${n} connected`,
  sd_ayProfil:'Profile', sd_ayGenel:'General', sd_ayAjan:'Agents and models', sd_ayGorunum:'Appearance', sd_ayRadar:'Radar', sd_ajanListe:'Agent list', sd_ayKullanim:'Usage', sd_ayGuncel:'Updates', sd_ayVeri:'Your data and backup', sd_ayDeneysel:'Experimental', sd_deneyselA:'New canvas abilities. Each one is off until you turn it on, and you can turn it off again any time.', sd_dalga2:'second wave', sd_kapatildi:'switched off by an update', sd_ayGizlilik:'Privacy', sd_gizlilik:'<div class="gz-iki"><section class="panel gz"><h3><i class="gz-ik yerel" aria-hidden="true"></i>Stays on this computer</h3><ul><li><b>Your projects and jobs</b><span>steps, notes, decisions, drawings and the files you add</span></li><li><b>Your settings and rules</b><span>Radar finds and the topics you follow too</span></li><li><b>Your keys and sign-ins</b><span>kept in their own settings folder; never in a backup</span></li><li><b>Your backups</b><span>only where you put them</span></li></ul></section><section class="panel gz"><h3><i class="gz-ik dis" aria-hidden="true"></i>Goes out, only when you turn it on</h3><ul><li><b>Work you give an agent</b><span>goes to that agent&rsquo;s company (for example Anthropic). Private work never goes.</span></li><li><b>Radar searches</b><span>go from your computer to open sites: only the words of the topics you follow. Never to our server.</span></li><li><b>Ellipix account</b><span>if you sign in: your name, role and plan live in your account. Your work is not uploaded.</span></li><li><b>Telegram notices</b><span>if you turn them on: only the notices you pick</span></li><li><b>Update check</b><span>only the question &ldquo;is there a new version?&rdquo;</span></li></ul></section></div><p class="soluk">The desk at the trial address runs on a server with sample data; do not write your own data there.</p>', sd_ornekAc:'Open the sample workspace', sd_ornekA:'Made-up data on its own desk and in its own folder; your work is not touched.', sd_ayHepsi:'All settings pages',
  sd_ayA:{genel:'Language, the first-run steps and shortcuts.', gorunum:'Light or dark, and the accent colour.', ajan:'Choose who does the work. The choices come from what you connected: connect an agent or add a key, it shows here.', radar:'Who scans, and when. Scans run only on what is yours: this computer, your connected agent or your own key. Our server never scans.', veri:'Where your work lives and where its backup goes.', gizlilik:'What stays on this computer and what goes out, at a glance.', ozen:'How much effort AI work gets.', profil:'Your name and picture.', kullanim:'What your work cost, when something really costs.', guncel:'Your version and new ones.', deneysel:'New abilities to try before everyone.'}, sd_ayOzen:'Care', oz_bas:'How much effort should AI work get?', oz_alt:'Your choice. Set it here for your account; a project or a single job (on plan approval) can have its own. The most specific choice holds.',
  oz_hizli:'Quick', oz_dengeli:'Balanced', oz_en_iyisi:'Best', oz_hizliA:'Short answers, few sources, the cheaper model first. For a quick look.', oz_dengeliA:'For most work: enough depth in a fair time.', oz_en_iyisiA:'Your strongest connected model, the most sources; limits only warn. Takes longer and uses more of your plan.',
  oz_kaydedildi:s=>`Saved: care level ${s}.`, oz_ne:'What changes', oz_bagliDegil:'not wired yet', oz_sinirsiz:'no limit', oz_acik:'on', oz_kapali:'off', oz_simdi:(s,k)=>`Now: ${s} (${k})`,
  oz_k_is:'this job', oz_k_proje:'project', oz_k_hesap:'account', oz_k_varsayilan:'default',
  oz_s_cevap_tavani:'Longest single answer', oz_s_model_sirasi:'Model choice', oz_s_arastirma:'Research', oz_s_arastirma_tavanda:'When the research budget is used', oz_s_mercek:'Deep research viewpoints', oz_s_radar_puanlama:'Radar: findings scored', oz_s_radar_ilk_kaynak:'Radar: first sources traced', oz_s_kart_notu:'Your notes sent with a job', oz_s_teslim_model:'Model differences in the delivery check', oz_s_bolme_esigi:'"Split it?" question', oz_s_guclu_model_uyarisi:'"Strong model not needed" warning', oz_s_tahmin_carpani:'Plan estimate', oz_s_mcp_ayrinti:'Answer detail sent to agents', oz_s_dogrulama_turu:'Check round', oz_s_cita_ornek:'Reference examples', oz_s_taslak_deneme:'Draft rewrites', oz_s_netlestirme_sorusu:'Clarifying questions', oz_s_radar_beyni:'Radar thinking',
  oz_kelime:n=>`~${n} words`, oz_karakter:n=>`${n} characters`, oz_bulgu:n=>`${n} findings`, oz_kaynak:(k,d)=>`${k} sources · ${d} min`, oz_carpan:n=>`×${n}`, oz_buyuk:n=>`past ~${n} words`,
  oz_v_fiyat:'cheaper first', oz_v_guc:'stronger first', oz_v_sor:'stops, gives an interim report, asks', oz_v_uyar:'only warns', oz_v_short:'short', oz_v_full:'full', oz_v_orneklem:'sample', oz_v_tam:'full', oz_v_tam_iki_model:'two models', oz_v_kural:'rules', oz_v_yerel:'local model', oz_v_en_guclu:'your strongest connection',
  oz_eski:'Where the old switches went', oz_d_radar_kota:'Radar › Quota is now "Radar care" (Quick, Balanced, Best): how many findings the Radar scores and how many first sources it traces. Not chosen: your account care.', oz_d_radar_dusunme_yerel:'Radar › Thinking: local uses the model on this computer.', oz_d_radar_dusunme_otomatik:'Radar › Thinking: automatic uses a local model when one is on, else scores by rules.', oz_d_radar_dusunme_bulut:'Radar › Thinking: cloud is not wired yet: your interests would leave this computer, so it waits for a decision.', oz_d_pahali_onay:'Your "move to a stronger model" yes for a job is now used for that job.', oz_d_kural_ucuz_model:'A rule "use a cheap model" or "use the best model" beats the care level.',
  oz_proje:'Care for this project', oz_hesabaUy:'Follow my account setting', oz_is:'Care for this job', oz_tl:t=>`~${t} ₺`, oz_abonelik:'from your own plan', oz_yukleniyor:'Loading…',
  sd_tema:'Theme', sd_gunduz:'Day', sd_gece:'Night', sd_vurgu:'Mascot colour', sd_vurguA:{turkuaz:'Turquoise', mor:'Violet', turuncu:'Orange', pembe:'Pink', mavi:'Blue'}, sd_sistem:'System', sd_dil:'Language', sd_gorunum:'View',
  sd_izin:'Before your agents act outside Ellipix', sd_izinS:{careful:'Always ask', fast:'Do not ask for small trusted jobs', researcher:'Never (no publishing, no sending)'}, sd_izinA:'This is your rule profile; the agents and the work engine follow it.',
  sd_kullanimA:'Your own agent works on your own subscription; Ellipix charges you no AI fee.', sd_planYonet:'Manage plan',
  sd_surum:v=>`Version ${v}`, sd_guncel:'You are up to date.', sd_yeniVar:v=>`Version ${v} is ready.`, sd_kontrol:'Check for updates', sd_guncelle:'Update (backup first)', sd_guncelYok:'Updates are handled by the package on this copy.', sd_kanalHata:'Could not check for updates; it will try again later.', sd_tekrar:'Try again', sd_girisGerek:'Sign in to your Ellipix account to download it.', sd_girisYap:'Sign in', sd_asama:{basliyor:'Starting the update…', yedek:'Taking a backup…', indiriliyor:'Downloading…', degistiriliyor:'Installing…', tamam:'Updated. Restart Ellipix to use the new version.', hata:'The update stopped; your old version still works.', geri_donuluyor:'Going back to your old version…', geri_donuldu:'Went back to your old version.'}, sd_yeniTost:v=>`Ellipix ${v} is ready`, sd_bak:'See',
  vk_projects:'New projects are made in:', vk_bas:'Your work folder', vk_alt:'All your data lives in this folder. If you move to another folder, this one stays as it is.', vk_ac:'Show in folder', vk_acildi:'Opened in the file manager.', vk_acilmadi:'The folder could not be shown on this computer.', vk_degistir:'Change folder', vk_aktar:'Import another folder',
  vk_degistirA:'The desk opens on the folder you pick. An empty folder starts a fresh workspace; an Ellipix folder opens as it is. Your current folder is not moved or deleted.', vk_aktarA:'Brings a work folder in to this desk. What is on the desk now is moved aside first (nothing is deleted); the folder you pick is only read.',
  vk_yol:'New folder path', vk_gozat:'Browse…', vk_gec:'Move to this folder', vk_aktarDug:'Import', vk_ne:'What comes in', vk_pano:'Desk work: projects, steps, notes, decisions (always)', vk_radar:'Radar', vk_notlar:'Notes', vk_raporlar:'Old reports', vk_secilmedi:'No folder picked. You can also type the path.', vk_geciliyor:'Opening the desk on the new folder…', vk_okunuyor:'Reading the folder…', vk_aktarildi:n=>`Imported: ${n} files.`,
  vk_sorBos:(y,e)=>`Move the desk to this folder?\n\n${y}\n\nIt is empty, so a fresh workspace starts there. Your current folder stays as it is:\n${e}`, vk_sorAlan:(y,e)=>`Open the Ellipix workspace in this folder?\n\n${y}\n\nYour current folder stays as it is:\n${e}`, vk_aktarSor:y=>`Import this folder?\n\n${y}\n\nWhat is on the desk now is moved aside first; nothing is deleted.`,
  vk_s:{bos_yol:'Type or pick a folder first.', tam_yol:'Write the full path (like C:\\Ellipix).', sistem:'That is a system or program folder. Pick a folder of your own, like Documents\\Ellipix.', ayni:'The desk already uses this folder.', ic_ice:'Pick a folder outside your current data and the sample.', dosya:'That is a file, not a folder.', dolu:'That folder already holds other files. Pick an empty folder.', yok:'That folder could not be found.', yazilamaz:'This folder cannot be written to. Pick a folder you can write in.'},
  sd_veriA:'Your work stays on this computer; export it any time. <button class="metin-dug" type="button" data-gizlilik="1">What stays here, what goes to the cloud →</button>', sd_veriAc:'Your data and our promise', sd_sil:'Delete my account',
  sd_hareket:'Motion', sd_hareketA:'Reduce motion: everything appears at once.',
  sd_kullanim:'Usage', sd_destek:'Support', sd_cikis:'Account and sign-in',
  sd_bosMetin:'Write something first.', sd_profil:'Profile', sd_dk:n=>n<60?`${n} s`:`${Math.round(n/60)} min` },
tr:{ sd_ekle:'+ Ekle', sd_ekleBas:'Ekle', sd_not:'Not', sd_is:'İş', sd_proje:'Proje', sd_link:'Link', sd_dosya:'Dosya',
  sd_cumleBas:'Ne yapmak istiyorsun?', sd_cumlePh:'ör. senaryomdan her sahnesi görselli kısa bir film', sd_cumleDug:'Başla', sd_cumleAlt:'Bir cümleyle yaz: Asistan nereye gideceğini önerir ve gerekenleri sorar.', sd_yaDa:'ya da tek bir şey ekle',
  sd_nereye:'Nereye', sd_gelen:'Gelen kutusu', sd_son:'(son açtığın)', sd_kaydet:'Kaydet', sd_vazgec:'Vazgeç',
  sd_notPh:'Notunu yaz… Enter kaydeder', sd_isPh:'Ne yapılacak?', sd_projePh:'Projenin adı', sd_linkPh:'https://…', sd_linkAdPh:'Bu ne? (isteğe bağlı)', sd_dosyaA:'Bir resim seç (resim dışındaki dosyalar sonra gelecek).',
  sd_sablon:'Şablondan başla', sd_bosProje:'Boş bir proje açılır; adımları tuvalinde eklersin.',
  sd_notOldu:p=>`${ek(p,'e')} not eklendi.`, sd_isOldu:p=>`${ek(p,'e')} iş eklendi.`, sd_projeOldu:p=>`“${p}” projesi açıldı.`, sd_linkOldu:'Bilgi › Kaynaklar\'a kaydedildi.', sd_dosyaOldu:p=>`${ek(p,'e')} dosya eklendi.`, sd_yalnizResim:'Şimdilik yalnız resim.',
  sd_ac:'Aç', sd_tuvalOldu:p=>`${p} tuvaline eklendi.`,
  sd_eNot:'Not ekle', sd_eIs:'İş ekle', sd_eProje:'Yeni proje', sd_eLink:'Link ekle', sd_eDosya:'Dosya ekle', sd_eAsistan:'Asistanı aç',
  sd_simdi:'Şu an', sd_kimseYok:'Şu an çalışan ajan yok.', sd_izle:'İzle', sd_masa:'Ajan masası: oturumlar, onaylar, sıradaki işler', sd_devral:'Devral', sd_devralindi:'İş sende; ajan durdu.',
  sd_bekliyor:n=>`${n} isteğin bekliyor`, sd_isle:'Şimdi işle', sd_bildir:'Bildir',
  sd_ckNot:'Not olarak kaydet', sd_ckAjan:'@ ajan', sd_ckIs:'İş olarak aç', sd_ckDosya:'Dosya', sd_ckPh:n=>`${ek(n,'e')} yaz: not, iş, soru… ya da link bırak`, sd_ckDaha:'Daha: iş türü ve etiket',
  sd_sende:'İş sende', sd_bitir:'Bitir', sd_bitirA:'İş sende kalır; çerçeve kapanır.', sd_durdur:'Durdur ve devral',
  sd_t_ayrinti:'Ayrıntılar', sd_t_kitap:'Bilgi', sd_t_calisiyor:'Çalışıyor', sd_guven:'Değişiklik yapmadan önce her zaman sorar, istediğin zaman kesebilirsin.',
  sd_rolAsistan:'Ellipix’i senin için yürütür; işi ekibe dağıtır.', sd_bugun:'bugün', sd_onayla:'Onayla', sd_sonra:'Sonra',
  sd_kitapA:n=>`${ek(n,'in')} bildikleri, çalışmadan önce okudukları.`, sd_kaynaklar:'Kaynaklar', sd_kararDers:'Kararlar ve dersler', sd_raporlar:'Raporlar', sd_tanima:'Seni nasıl tanıyorum', sd_sonKaynak:'Son kaynaklar',
  sd_ogret:'Bir görev öğret', sd_ogretPh:'Nasıl yaptığını adım adım anlat. Bunu beceriye çevirir, kullanmadan önce sorar.', sd_ogretOldu:n=>`${ek(n,'e')} öğrenmesi için gönderildi.`,
  sd_bag:'Bağlantılar', sd_bagAra:'Bağlantılarda ara', sd_bagOner:'Sana önerilenler', sd_bagEkle:'Ekle', sd_bagKat:{hepsi:'Hepsi', ajan:'Ajanlar', kaynak:'Radar kaynakları', arac:'Araçlar (MCP)'}, sd_bagBagli:n=>`${n} bağlı`,
  sd_ayProfil:'Profil', sd_ayGenel:'Genel', sd_ayAjan:'Ajanlar ve modeller', sd_ayGorunum:'Görünüm', sd_ayRadar:'Radar', sd_ajanListe:'Ajan listesi', sd_ayKullanim:'Kullanım', sd_ayGuncel:'Güncellemeler', sd_ayVeri:'Verin ve yedek', sd_ayDeneysel:'Deneysel', sd_deneyselA:'Tuvalin yeni yetenekleri. Her biri sen açana kadar kapalı; istediğin an yeniden kapatabilirsin.', sd_dalga2:'ikinci dalga', sd_kapatildi:'güncellemeyle kapatıldı', sd_ayGizlilik:'Gizlilik', sd_gizlilik:'<div class="gz-iki"><section class="panel gz"><h3><i class="gz-ik yerel" aria-hidden="true"></i>Bu bilgisayarda kalır</h3><ul><li><b>Projelerin ve işlerin</b><span>adımlar, notlar, kararlar, çizimler ve eklediğin dosyalar</span></li><li><b>Ayarların ve kuralların</b><span>Radar bulguları ve takip ettiğin konular da</span></li><li><b>Anahtarların ve girişlerin</b><span>kendi ayar klasöründe durur; yedeğe girmez</span></li><li><b>Yedeklerin</b><span>yalnız senin seçtiğin yere gider</span></li></ul></section><section class="panel gz"><h3><i class="gz-ik dis" aria-hidden="true"></i>Dışarı çıkar, yalnız sen açınca</h3><ul><li><b>Ajanına verdiğin iş</b><span>o ajanın şirketine gider (örneğin Anthropic). Gizli işler gitmez.</span></li><li><b>Radar aramaları</b><span>senin bilgisayarından açık sitelere gider: yalnız takip ettiğin konuların kelimeleri. Bizim sunucumuza gitmez.</span></li><li><b>Ellipix hesabı</b><span>giriş yaparsan adın, rolün ve üyeliğin hesabında durur. İşlerin buluta yüklenmez.</span></li><li><b>Telegram bildirimleri</b><span>açarsan, yalnız seçtiğin bildirimler</span></li><li><b>Güncelleme kontrolü</b><span>yalnız &ldquo;yeni sürüm var mı&rdquo; sorusu</span></li></ul></section></div><p class="soluk">Deneme adresindeki masa örnek veriyle bir sunucuda çalışır; oraya kendi verini yazma.</p>', sd_ornekAc:'Örnek alanı aç', sd_ornekA:'Uydurma veri, ayrı bir masada ve ayrı klasörde açılır; senin işine dokunmaz.', sd_ayHepsi:'Bütün ayar sayfaları',
  sd_ayA:{genel:'Dil, ilk açılış adımları ve kısayollar.', gorunum:'Açık ya da koyu, ve vurgu rengi.', ajan:'İşleri kimin yapacağını seç. Seçenekler bağladıklarından gelir: ajan bağla ya da anahtar ekle, burada belirir.', radar:'Kim tarar, ne zaman. Taramalar yalnız senin kaynaklarınla çalışır: bu bilgisayar, bağlı ajanın ya da kendi anahtarın. Bizim sunucumuz taramaz.', veri:'İşlerin nerede duruyor, yedeği nereye gidiyor.', gizlilik:'Neyin bu bilgisayarda kaldığını, neyin dışarı çıktığını tek bakışta gör.', ozen:'Yapay zekâ işlerine ne kadar emek harcansın.', profil:'Adın ve resmin.', kullanim:'İşlerinin tuttuğu para, gerçekten bir şey tutunca.', guncel:'Sürümün ve yenileri.', deneysel:'Herkesten önce denenecek yeni yetenekler.'}, sd_ayOzen:'Özen', oz_bas:'Yapay zekâ işlerinde ne kadar emek harcansın?', oz_alt:'Bu senin seçimin. Hesabın için burada seçersin; bir projeye ya da tek bir işe (plan onayında) ayrıca özen verebilirsin. En özel seçim geçerli olur.',
  oz_hizli:'Hızlı', oz_dengeli:'Dengeli', oz_en_iyisi:'En iyisi', oz_hizliA:'Kısa cevaplar, az kaynak, ucuz model önce. Hızlı bir bakış için.', oz_dengeliA:'Çoğu iş için: yeterli derinlik.', oz_en_iyisiA:'En güçlü bağlı modelin, en çok kaynak; sınırlar yalnız uyarır. Aboneliğinden daha çok harcar.',
  oz_kaydedildi:s=>`Kaydedildi: özen ${s}.`, oz_ne:'Neler değişir', oz_bagliDegil:'henüz bağlı değil', oz_sinirsiz:'sınırsız', oz_acik:'açık', oz_kapali:'kapalı', oz_simdi:(s,k)=>`Şu an: ${s} (${k})`,
  oz_k_is:'bu iş', oz_k_proje:'proje', oz_k_hesap:'hesap', oz_k_varsayilan:'varsayılan',
  oz_s_cevap_tavani:'Bir cevabın en uzun hali', oz_s_model_sirasi:'Model seçimi', oz_s_arastirma:'Araştırma', oz_s_arastirma_tavanda:'Araştırma bütçesi dolunca', oz_s_mercek:'Derin araştırmada bakış açısı', oz_s_radar_puanlama:'Radar: puanlanan bulgu', oz_s_radar_ilk_kaynak:'Radar: ilk kaynağı izlenen', oz_s_kart_notu:'İşle giden notların', oz_s_teslim_model:'Teslim denemesinde model farkları', oz_s_bolme_esigi:'"Bölelim mi?" sorusu', oz_s_guclu_model_uyarisi:'"Güçlü model gerekmez" uyarısı', oz_s_tahmin_carpani:'Plan tahmini', oz_s_mcp_ayrinti:'Ajana giden cevap ayrıntısı', oz_s_dogrulama_turu:'Doğrulama turu', oz_s_cita_ornek:'Çıta paftası örneği', oz_s_taslak_deneme:'Taslak yeniden yazma', oz_s_netlestirme_sorusu:'Netleştirme sorusu', oz_s_radar_beyni:'Radar beyni',
  oz_kelime:n=>`~${n} kelime`, oz_karakter:n=>`${n} karakter`, oz_bulgu:n=>`${n} bulgu`, oz_kaynak:(k,d)=>`${k} kaynak · ${d} dk`, oz_carpan:n=>`×${n}`, oz_buyuk:n=>`~${n} kelimeyi geçince`,
  oz_v_fiyat:'ucuz önce', oz_v_guc:'güçlü önce', oz_v_sor:'durur, ara rapor verir, sorar', oz_v_uyar:'yalnız uyarır', oz_v_short:'kısa', oz_v_full:'tam', oz_v_orneklem:'örneklem', oz_v_tam:'tam', oz_v_tam_iki_model:'iki modelle', oz_v_kural:'kural', oz_v_yerel:'yerel model', oz_v_en_guclu:'en güçlü bağlantın',
  oz_eski:'Eski düğmeler nereye gitti', oz_d_radar_kota:'Radar › Kota artık "Radar özeni" (Hızlı, Dengeli, En iyisi): Radar\'ın kaç bulgu puanlayacağı ve kaç ilk kaynağı izleyeceği. Seçilmezse hesap özenin geçer.', oz_d_radar_dusunme_yerel:'Radar › Düşünme: yerel, bu bilgisayardaki modeli kullanır.', oz_d_radar_dusunme_otomatik:'Radar › Düşünme: otomatik, yerel model açıksa onu kullanır, yoksa kurala göre puanlar.', oz_d_radar_dusunme_bulut:'Radar › Düşünme: bulut henüz bağlı değil: ilgi alanların bilgisayardan çıkar, bu yüzden karar bekliyor.', oz_d_pahali_onay:'Bir iş için verdiğin "daha güçlü modele geç" onayı artık o işte kullanılır.', oz_d_kural_ucuz_model:'"Ucuz model kullan" ya da "en iyi model kullan" kuralın özenin önüne geçer.',
  oz_proje:'Bu projenin özeni', oz_hesabaUy:'Hesap ayarıma uy', oz_is:'Bu işin özeni', oz_tl:t=>`~${t} ₺`, oz_abonelik:'kendi aboneliğinden', oz_yukleniyor:'Yükleniyor…',
  sd_tema:'Tema', sd_gunduz:'Gündüz', sd_gece:'Gece', sd_vurgu:'Maskot rengi', sd_vurguA:{turkuaz:'Turkuaz', mor:'Mor', turuncu:'Turuncu', pembe:'Pembe', mavi:'Mavi'}, sd_sistem:'Sistem', sd_dil:'Dil', sd_gorunum:'Görünüm',
  sd_izin:'Ajanların Ellipix dışına iş yapmadan önce', sd_izinS:{careful:'Her zaman sor', fast:'Güvendiğim küçük işlerde sorma', researcher:'Hiç (yayın yok, gönderim yok)'}, sd_izinA:'Bu senin kural profilin; ajanlar ve iş motoru buna uyar.',
  sd_kullanimA:'Kendi ajanın kendi aboneliğinle çalışır; Ellipix senden yapay zekâ ücreti almaz.', sd_planYonet:'Planı yönet',
  sd_surum:v=>`Sürüm ${v}`, sd_guncel:'Güncelsin.', sd_yeniVar:v=>`${v} sürümü hazır.`, sd_kontrol:'Güncellemeleri kontrol et', sd_guncelle:'Güncelle (önce yedek)', sd_guncelYok:'Bu kopyada güncellemeyi paket yapar.', sd_kanalHata:'Güncelleme kontrol edilemedi, sonra tekrar denenecek.', sd_tekrar:'Tekrar dene', sd_girisGerek:'İndirmek için Ellipix hesabına giriş yap.', sd_girisYap:'Giriş yap', sd_asama:{basliyor:'Güncelleme başlıyor…', yedek:'Yedek alınıyor…', indiriliyor:'İndiriliyor…', degistiriliyor:'Kuruluyor…', tamam:'Güncellendi. Yeni sürüm için Ellipix\'i yeniden başlat.', hata:'Güncelleme durdu; eski sürümün çalışmaya devam ediyor.', geri_donuluyor:'Eski sürüme dönülüyor…', geri_donuldu:'Eski sürüme dönüldü.'}, sd_yeniTost:v=>`Ellipix ${v} hazır`, sd_bak:'Gör',
  vk_bas:'Çalışma klasörün', vk_alt:'Bütün verin bu klasörde durur. Başka klasöre geçersen bu klasör olduğu gibi kalır.', vk_ac:'Klasörde aç', vk_acildi:'Klasör açıldı.', vk_acilmadi:'Klasör bu bilgisayarda gösterilemedi.', vk_degistir:'Klasörü değiştir', vk_aktar:'Başka klasörü içe aktar',
  vk_degistirA:'Masa seçtiğin klasörde açılır. Boş klasörde yeni bir alan başlar; Ellipix klasörü olduğu gibi açılır. Şu anki klasörün taşınmaz, silinmez.', vk_aktarA:'Bir çalışma klasörünü bu masaya getirir. Masada şu an olan önce kenara taşınır (hiçbir şey silinmez); seçtiğin klasör yalnız okunur.',
  vk_yol:'Yeni klasörün yolu', vk_gozat:'Gözat…', vk_gec:'Bu klasöre geç', vk_aktarDug:'İçe aktar', vk_ne:'Ne gelsin', vk_pano:'Masa işleri: projeler, adımlar, notlar, kararlar (her zaman)', vk_radar:'Radar', vk_notlar:'Notlar', vk_raporlar:'Eski raporlar', vk_secilmedi:'Klasör seçilmedi. Yolu elle de yazabilirsin.', vk_geciliyor:'Masa yeni klasörde açılıyor…', vk_okunuyor:'Klasör okunuyor…', vk_aktarildi:n=>`Aktarıldı: ${n} dosya.`,
  vk_sorBos:(y,e)=>`Masa bu klasöre geçsin mi?\n\n${y}\n\nKlasör boş, orada yeni bir alan başlar. Şu anki klasörün olduğu gibi kalır:\n${e}`, vk_sorAlan:(y,e)=>`Bu klasördeki Ellipix alanı açılsın mı?\n\n${y}\n\nŞu anki klasörün olduğu gibi kalır:\n${e}`, vk_aktarSor:y=>`Bu klasör içe aktarılsın mı?\n\n${y}\n\nMasada şu an olan önce kenara taşınır; hiçbir şey silinmez.`,
  vk_s:{bos_yol:'Önce bir klasör yaz ya da seç.', tam_yol:'Tam yolu yaz (C:\\Ellipix gibi).', sistem:'Bu bir sistem ya da program klasörü. Kendi klasörünü seç, Belgeler\\Ellipix gibi.', ayni:'Masa zaten bu klasörü kullanıyor.', ic_ice:'Şu anki verinin ve örnek alanın dışında bir klasör seç.', dosya:'Bu bir dosya, klasör değil.', dolu:'Bu klasörde başka dosyalar var. Boş bir klasör seç.', yok:'Bu klasör bulunamadı.', yazilamaz:'Bu klasöre yazılamıyor. Yazabildiğin bir klasör seç.'},
  sd_veriA:'Çalışma verin bu bilgisayarda durur; istediğin zaman dışa aktar. <button class="metin-dug" type="button" data-gizlilik="1">Neyin burada kaldığı, neyin buluta gittiği →</button>', sd_veriAc:'Verin ve sözümüz', sd_sil:'Hesabımı sil',
  sd_hareket:'Hareket', sd_hareketA:'Hareketleri azalt: her şey bir kerede görünür.',
  sd_kullanim:'Kullanım', sd_destek:'Destek', sd_cikis:'Hesap ve giriş',
  sd_bosMetin:'Önce bir şey yaz.', sd_profil:'Profil', sd_dk:n=>n<60?`${n} sn`:`${Math.round(n/60)} dk` }
});
(() => {
const projeler = () => (V && V.projeler || []).filter(p => !['arsiv','tuttu','tutmadi'].includes(p.durum));
const gelen = () => projeler().find(p => p.id === 'p-gelen' || p.ozel === 'gelen');
const pAd = id => ((V && V.projeler || []).find(p => p.id === id) || {}).ad || T('sd_gelen');
// where a quick note goes: the project open on screen, else the Inbox; never silently the one opened last (Tur 22, finding 2)
const varsayilanHedef = () => { const acik = (sekme === 'tuval' || sekme === 'calisma') && alt.tuval; return (acik && projeler().some(p => p.id === acik) ? acik : '') || (gelen() || {}).id || ''; };

/* ---- toast with one action ---- */
function tostAc(metin, dugAd, fn){
  const t = document.getElementById('tost'); if(window.tekBildirim) tekBildirim(t); t.innerHTML = ''; t.append(document.createTextNode(metin));
  if(dugAd){ const b = document.createElement('button'); b.type = 'button'; b.className = 'tost-dug'; b.textContent = dugAd; b.onclick = () => { t.classList.remove('on'); fn(); }; t.append(' · ', b); }
  t.classList.add('on'); clearTimeout(tost.z); tost.z = setTimeout(() => t.classList.remove('on'), 6000);
}
window.tostAc = tostAc;

/* ---- writes (same server routes the sections use) ---- */
async function notKaydet(metin, hedef, ekler){
  if(hedef){ await post('/api/not', {liste:'projeler', id:hedef, metin, ekler: ekler || []}); return pAd(hedef); }
  await post('/api/yakala', {metin}); return T('sd_gelen');  // a copy without an Inbox project: the capture queue
}
async function isKaydet(metin, hedef){ await post('/api/adim', {id:hedef, yeni:metin, kim:'sen'}); return pAd(hedef); }
async function projeKaydet(ad){ const r = await post('/api/ekle', {liste:'projeler', alanlar:{ad}}); return r.id; }
async function linkKaydet(link, ad){ await post('/api/ekle', {liste:'depo', alanlar:{ad: ad || link, link, ne_icin:''}}); }
const resimOku = f => new Promise((ok, no) => { if(!f || !f.type.startsWith('image/')) return no(new Error(T('sd_yalnizResim'))); const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(f); });

/* ---- "+ Ekle" box ---- */
const TURLER = [['not','N','M4 20l4-1 11-11-3-3L5 16z'], ['is','İ','M5 5h14v14H5z'], ['proje','P','M4 6h6l2 2h8v10H4z'], ['link','L','M10 14a4 4 0 006 0l3-3a4 4 0 00-6-6l-1 1M14 10a4 4 0 00-6 0l-3 3a4 4 0 006 6l1-1'], ['dosya','D','M7 3h7l4 4v14H7z'], ['ogret','G','M12 3l2.6 5.6 6 .7-4.4 4.1 1.2 6L12 16.4 6.6 19.4l1.2-6L3.4 9.3l6-.7z']];
const KISA = {n:'not', i:'is', 'İ':'is', p:'proje', l:'link', d:'dosya', g:'ogret'};
let ekleTur = '';
function ekleAc(tur){
  // Tur 23: "New work" is one sentence on the first screen (bolumler/yeni.js); the small kinds (note, link, file...) keep this window
  if(!tur && BOLUM.yeni){ ekleKapat(); const pm = document.getElementById('profil-menu'); if(pm) pm.hidden = true;  // one layer at a time (bug hunt #18): the first screen closes the profile menu too
    window.yeniPlan = null; window.yeniCumle = ''; if(sekme !== 'yeni') git('yeni'); else ciz(); return yeniOdak(); }
  let d = document.getElementById('ekle-pen');
  if(!d){ d = document.createElement('div'); d.id = 'ekle-pen'; d.className = 'ekle-pen'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
    kapanir(d, ekleKapat);
    d.addEventListener('click', e => { const b = e.target.closest('[data-ekletur]'); if(b) return ekleAc(b.dataset.ekletur);
      if(e.target.closest('[data-eklevaz]')) return ekleKapat(); if(e.target.closest('[data-eklesablon]')){ ekleKapat(); window.projeOdak = null; return git('projeler', 'projeler'); } });
    d.addEventListener('keydown', e => {
      if(e.target.id === 'ekle-cumle'){ if(e.key === 'Enter' && !e.shiftKey){ e.preventDefault(); ekleCumle(); } return; }
      if(!ekleTur && !e.ctrlKey && !e.metaKey && !e.altKey && KISA[e.key.toLocaleLowerCase('tr')] ){ e.preventDefault(); return ekleAc(KISA[e.key.toLocaleLowerCase('tr')]); }
      if(ekleTur && e.key === 'Enter' && !e.shiftKey && e.target.tagName !== 'SELECT'){ e.preventDefault(); ekleKaydet(); } });
    d.addEventListener('change', e => { if(e.target.id === 'ekle-dosya') ekleKaydet(); });
    document.body.appendChild(d); }
  ekleTur = tur || '';
  d.setAttribute('aria-label', T('sd_ekleBas'));
  const hedef = varsayilanHedef(), son = window.sonProje && (window.sonProje() || {}).id;
  const nereye = ['not','is','dosya'].includes(ekleTur) || !ekleTur ? `<label class="ekle-nereye"><span>${T('sd_nereye')}:</span><select id="ekle-hedef">${gelen() ? `<option value="${esc(gelen().id)}">${T('sd_gelen')}</option>` : (ekleTur === 'is' ? '' : `<option value="">${T('sd_gelen')}</option>`)}
    ${projeler().filter(p => p !== gelen()).map(p => `<option value="${esc(p.id)}"${p.id===hedef?' selected':''}>${esc(kisalt(p.ad, 40))}${p.id===son?' '+T('sd_son'):''}</option>`).join('')}</select></label>` : '';
  const form = {
    not: `<textarea id="ekle-metin" rows="3" placeholder="${esc(T('sd_notPh'))}"></textarea>`,
    is: `<input id="ekle-metin" placeholder="${esc(T('sd_isPh'))}">`,
    proje: `<input id="ekle-metin" placeholder="${esc(T('sd_projePh'))}"><p class="soluk">${T('sd_bosProje')} <button class="metin-dug" type="button" data-eklesablon="1">${T('sd_sablon')} →</button></p>`,
    link: `<input id="ekle-metin" type="url" placeholder="${esc(T('sd_linkPh'))}"><input id="ekle-ad" placeholder="${esc(T('sd_linkAdPh'))}">`,
    ogret: `<textarea id="ekle-metin" rows="5" placeholder="${esc(T('sd_ogretPh'))}"></textarea>`,
    dosya: `<label class="dosya-sec"><input type="file" id="ekle-dosya" accept="image/*"><span class="soluk">${T('sd_dosyaA')}</span></label>`,
  }[ekleTur];
  d.innerHTML = `<div class="kutu ekle-kutu"><button class="metin-dug ekle-x" type="button" data-penkapat="1" aria-label="${esc(T('kapat'))}">✕</button>${ekleTur
    ? `<div class="ekle-bas"><b>${T('sd_' + ekleTur)}</b>${kapatX()}</div>${form}${nereye}<div class="dugmeler"><button class="dug kucuk" type="button" id="ekle-kaydet">${T('sd_kaydet')}</button><button class="metin-dug" type="button" data-eklevaz="1">${T('sd_vazgec')}</button></div>`
    : `<div class="ekle-cumle" data-rota="ekle-cumle"><label class="etiket" for="ekle-cumle">${T('sd_cumleBas')}</label><div style="display:flex;gap:6px"><input id="ekle-cumle" style="flex:1" placeholder="${esc(T('sd_cumlePh'))}"><button class="dug kucuk" type="button" id="ekle-cumle-dug">${T('sd_cumleDug')}</button></div><p class="soluk" style="font-size:var(--t-3);margin:4px 0 10px">${T('sd_cumleAlt')}</p></div><div class="etiket">${T('sd_yaDa')}</div><div class="ekle-liste" role="menu">${TURLER.map(([k, kis, ik]) => `<button role="menuitem" data-ekletur="${k}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="${ik}"/></svg><span>${T('sd_' + k)}</span><kbd>${kis}</kbd></button>`).join('')}</div>${nereye}`}</div>`;
  if(ekleTur){ d.querySelector('#ekle-kaydet').onclick = ekleKaydet; } else d.querySelector('#ekle-cumle-dug').onclick = () => ekleCumle();
  d.classList.add('acik');
  (d.querySelector('#ekle-metin, #ekle-dosya') || d.querySelector('#ekle-cumle')).focus();
}
function yeniOdak(n = 0){ const i = document.getElementById('ekle-cumle'); if(i && sekme === 'yeni') return i.focus(); if(n < 40) setTimeout(() => yeniOdak(n + 1), 50); }
// finding 2: the first choice is a sentence; the Assistant proposes kind, place and method, the person picks
// owner 28 Oct: the New job page's own box keeps the whole talk on that page (yeni.js window.newStart)
function ekleCumle(sayfada){ const i = sayfada ? document.querySelector('.yn-yaz #ekle-cumle') : document.getElementById('ekle-cumle'), m = (i && i.value || '').trim();
  if(m.length < 3){ if(i) i.focus(); return tost(T('sd_bosMetin')); }
  ekleKapat(); if(sayfada && window.newStart) return window.newStart(m);
  window.yeniCumle = m; if(sekme === 'yeni') ciz(); window.asistanOner(m); }
function ekleKapat(){ const d = document.getElementById('ekle-pen'); if(d) d.classList.remove('acik'); ekleTur = ''; }
let ekleSuruyor = null;  // bug hunt Y4: Enter pressed again while saving joins that save, never a second write (a 409)
function ekleKaydet(){ return ekleSuruyor || (ekleSuruyor = ekleKaydet1().finally(() => { ekleSuruyor = null; })); }
async function ekleKaydet1(){
  const d = document.getElementById('ekle-pen'), v = id => ((d.querySelector('#' + id) || {}).value || '').trim();
  const metin = v('ekle-metin'), hedef = v('ekle-hedef') || (d.querySelector('#ekle-hedef') ? '' : varsayilanHedef());
  try{
    if(ekleTur === 'dosya'){ const f = (d.querySelector('#ekle-dosya').files || [])[0]; const veri = await resimOku(f); const ad = await notKaydet(f.name, hedef, [{veri}]); ekleKapat(); tost(T('sd_dosyaOldu', ad)); }
    else if(!metin){ (d.querySelector('#ekle-metin') || {}).focus && d.querySelector('#ekle-metin').focus(); return tost(T('sd_bosMetin')); }
    else if(ekleTur === 'not'){ const ad = await notKaydet(metin, hedef); ekleKapat(); tost(T('sd_notOldu', ad)); }
    else if(ekleTur === 'is'){ const ad = await isKaydet(metin, hedef); ekleKapat(); tostAc(T('sd_isOldu', ad), T('sd_ac'), () => window.tuvalAc(hedef)); }
    else if(ekleTur === 'proje'){ const id = await projeKaydet(metin); ekleKapat(); await tazele(true); tost(T('sd_projeOldu', metin)); return window.tuvalAc(id); }
    else if(ekleTur === 'ogret'){ await post('/api/v2/chief', {is:'beceri_ekle', metin, etiket:'', ekler:[]}); ekleKapat(); tost(T('sd_ogretOldu', AD())); }
    else if(ekleTur === 'link'){ await linkKaydet(metin, v('ekle-ad')); ekleKapat(); tostAc(T('sd_linkOldu'), T('sd_ac'), () => git('bilgi', 'kaynaklar')); }
    await tazele(true);
  }catch(e){ tost(e.message || T('hata')); }
}
window.ekleAc = ekleAc;
// the canvas room's add palette has its own [data-ekle] buttons (card types: Drive, GitHub…) and removes itself on click, so
// the button is already detached here: that click opened "+ Add" as "sd_Drive / undefined". Only a live "+ Add" kind counts.
document.addEventListener('click', e => { const b = e.target.closest('[data-ekle]'); if(!b || !b.isConnected || b.closest('#ekle-pen, #tvk') || !['', 'not', 'is', 'proje', 'link', 'dosya', 'ogret'].includes(b.dataset.ekle || '')) return; e.preventDefault(); ekleAc(b.dataset.ekle || ''); });
const ekleDug = document.getElementById('ekle-ac'); if(ekleDug) ekleDug.onclick = () => ekleAc('');
document.addEventListener('click', e => { const b = e.target.closest('[data-ekletur]'); if(!b || b.closest('#ekle-pen')) return; e.preventDefault(); ekleAc(b.dataset.ekletur); });
document.addEventListener('keydown', e => { if(e.target.id !== 'ekle-cumle' || e.target.closest('#ekle-pen') || e.key !== 'Enter' || e.shiftKey) return; e.preventDefault(); ekleCumle(!!e.target.closest('.yn-yaz')); });
document.addEventListener('click', e => { if(e.target.closest('#ekle-cumle-dug') && !e.target.closest('#ekle-pen')) ekleCumle(!!e.target.closest('.yn-yaz')); });

/* ---- Ctrl K = the command palette (Tur 3 PR 4, §3.7): in the middle of the screen, the page dimmed behind it, one
   heading per group (Actions · My projects · Pages · People and agents · Settings · the rest), "Ask the Assistant: ..."
   always last, up/down Enter Esc. The core still filters (cekirdek.js); this file only orders, groups and draws. ---- */
sozlukEkle({
en:{ pl_eylem:'Actions', pl_sayfa:'Pages', pl_kisi:'People and agents', pl_sor:q=>`Ask the Assistant: “${q}”`, pl_ara:'Search or command', pl_ayak:'↑↓ move · Enter open · Esc close', pl_bos:'Nothing found',
  pl_tum:n=>`All projects (${n})`, pl_sabitle:'Pin to the menu', pl_finish:'Close this job…', pl_sabitKaldir:'Unpin', pl_sabitlendi:'Pinned to the menu.', pl_sabitKalkti:'Unpinned.', pl_sabitSinir:'You can pin at most 5 projects.', pl_sabitMenu:p=>`More for ${p}`, pl_geri:'Back', pl_dahaAyar:'More settings' },
tr:{ pl_eylem:'Eylemler', pl_sayfa:'Sayfalar', pl_kisi:'Kişiler ve ajanlar', pl_sor:q=>`Asistan’a sor: “${q}”`, pl_ara:'Ara ya da komut', pl_ayak:'↑↓ seç · Enter aç · Esc kapat', pl_bos:'Bir şey bulunamadı',
  pl_tum:n=>`Tüm projeler (${n})`, pl_sabitle:'Menüye sabitle', pl_sabitKaldir:'Sabitlemeyi kaldır', pl_sabitlendi:'Menüye sabitlendi.', pl_sabitKalkti:'Sabitleme kaldırıldı.', pl_sabitSinir:'En çok 5 proje sabitlenebilir.', pl_sabitMenu:p=>`${p} için diğer`, pl_geri:'Geri', pl_dahaAyar:'Diğer ayarlar' }
});
const EYLEMLER = [['not','sd_eNot'], ['is','sd_eIs'], ['proje','sd_eProje'], ['link','sd_eLink'], ['dosya','sd_eDosya'], ['ogret','sd_ogret']];
const havuz0 = window.aramaHavuzu;
const KISAYOL = {not:'+ N', is:'+ İ', proje:'+ P', link:'+ L', dosya:'+ D', ogret:'+ G'}, SAYFA_NO = {bugun:'1', calisma:'2', radar:'3', arsiv:'4', ayarlar:'5'};
const AYAR_ALT = [['genel','sd_ayGenel'],['gorunum','sd_ayGorunum'],['ajan','sd_ayAjan'],['radar','sd_ayRadar'],['veri','sd_ayVeri'],['gizlilik','sd_ayGizlilik'],['ozen','sd_ayOzen'],['profil','sd_ayProfil'],['kullanim','sd_ayKullanim'],['guncel','sd_ayGuncel'],['deneysel','sd_ayDeneysel']];
const etkinProjeler = () => ((V && V.projeler) || []).filter(p => !['arsiv','tuttu','tutmadi'].includes(p.durum) && !p.gelen && p.id !== 'p-gelen');
window.aramaHavuzu = function(){
  const e = x => ({tur:T('u_eylem'), alt:'', ...x}), s = (b, a, ad) => ({tur:T('u_sayfa'), grup:'sayfa', baslik:ad, alt:'', git:b, altgit:a});
  const cekirdek = havuz0.apply(this, arguments)
    // an action that only opens a page is that page (Connections › Agents): no twin rows; projects open their canvas
    // (and "tell the queue" only with words typed: without them it showed as "e_ky_simdi")
    .filter(x => x.git !== '__eylem:ajanlar' && !(x.tur === T('b_projeler') && x.git === 'projeler' && !x.altgit) && !(x.tur === T('u_eylem') && String(x.git).startsWith('__eylem:ky_')))
    .map(x => x.tur === T('u_sayfa') && SAYFA_NO[x.git] ? {...x, kisa:SAYFA_NO[x.git]} : x.git === '__eylem:kisayol' ? {...x, kisa:'?'} : x);
  const var_ = new Set(cekirdek.filter(x => x.tur === T('u_sayfa')).map(x => x.git));
  // every menu item is in the palette (§5 PR 4 kabul)
  const menu = [...document.querySelectorAll('#menu [data-b]')].map(b => b.dataset.b).filter(b => BOLUM[b] && !var_.has(b) && (var_.add(b), true)).map(b => s(b, undefined, T('b_' + b)));
  const bag = BOLUM.baglantilar ? (BOLUM.baglantilar.alt || []).map(([k, t]) => s('baglantilar', k, `${T('b_baglantilar')} › ${T(t)}`)) : [];
  const proje = etkinProjeler().map(p => ({tur:T('d_projelerim'), grup:'proje', baslik:p.ad, alt:p.amac || '', git:'__sade:tuval:' + p.id}));
  const kisi = [{tur:T('pl_kisi'), grup:'kisi', baslik:AD(), alt:T('sd_rolAsistan'), git:'__sade:asistan'},
    ...BAGLANTI.filter(x => x.k === 'ajan').map(x => ({tur:T('pl_kisi'), grup:'kisi', baslik:x.ad, alt:x.alt[A.dil === 'en' ? 'en' : 'tr'], git:'baglantilar', altgit:'ajanlar'}))];
  const ayar = AYAR_ALT.map(([k, t]) => ({tur:T('b_ayarlar'), grup:'ayar', baslik:`${T('b_ayarlar')} › ${T(t)}`, alt:'', git:'ayarlar', altgit:k}));
  return [...EYLEMLER.map(([k, t]) => e({baslik:T(t), git:'__sade:' + k, kisa:KISAYOL[k]})), e({baslik:T('sd_eAsistan'), git:'__sade:asistan'}),
    ...proje, ...cekirdek, ...menu, ...bag, ...kisi, ...ayar];
};
const git0 = window.git;
window.git = function(b){ if(String(b).startsWith('__sade:')){ paletKapat(false); const k = b.slice(7);
  if(k.startsWith('tuval:')) return window.tuvalAc(k.slice(6));
  if(k.startsWith('sor:')){ window.cekmeceAc(); const m = document.getElementById('ck-metin'); if(m){ m.value = k.slice(4); m.focus(); } return; }
  return k === 'asistan' ? asistanPanel() : k === 'baglanti' ? baglantiAc() : k === 'ayarlar' ? ayarAc() : ekleAc(k); } return git0.apply(this, arguments); };
const ara = document.getElementById('ara'), kutu = document.getElementById('ara-sonuc'), palet = document.getElementById('kpalet'), perde = document.getElementById('kpalet-perde');
const GRUP_SIRA = ['eylem', 'proje', 'sayfa', 'kisi', 'ayar'];
const grupAnah = x => x.grup || (x.tur === T('u_eylem') ? 'eylem' : x.tur === T('u_sayfa') ? 'sayfa' : 'tur:' + x.tur);
const grupAd = (g, x) => ({eylem:T('pl_eylem'), proje:T('d_projelerim'), sayfa:T('pl_sayfa'), kisi:T('pl_kisi'), ayar:T('b_ayarlar')})[g] || x.tur;
let paletSec = 0;
// one heading per group, the groups in the fixed order (others after them, as they came), "Ask the Assistant" last
function paletCiz(L, q){
  const sira = [...new Set(L.map(grupAnah))].sort((a, b) => (GRUP_SIRA.indexOf(a) + 1 || 99) - (GRUP_SIRA.indexOf(b) + 1 || 99));
  const S = sira.flatMap(g => L.filter(x => grupAnah(x) === g));
  if(q) S.push({grup:'sor', tur:'', baslik:T('pl_sor', q), alt:'', git:'__sade:sor:' + q});
  let i = 0;
  const grup = g => { const G = S.filter(x => grupAnah(x) === g), ad = g === 'sor' ? '' : grupAd(g, G[0]);
    return `<div class="kpalet-grup" role="group"${ad ? ` aria-label="${esc(ad)}"` : ''}>${ad ? `<div class="kpalet-bas" aria-hidden="true">${esc(ad)}</div>` : ''}`
      + G.map(x => `<button data-i="${i++}" role="option"${/^__(eylem|sade):/.test(x.git || '') ? ' data-eylem="1"' : ''}><span class="kpalet-ad"><b>${esc(kisalt(x.baslik, 90))}</b>${x.alt ? `<span class="soluk">${esc(kisalt(x.alt, 120))}</span>` : ''}</span>${x.kisa ? `<kbd class="kisa-rozet">${esc(x.kisa)}</kbd>` : ''}</button>`).join('') + '</div>'; };
  kutu.innerHTML = (L.length ? '' : `<div class="bos" style="border:0">${esc(T('pl_bos'))}</div>`) + [...sira, ...(q ? ['sor'] : [])].map(grup).join('');
  // Enter alone never turns a search into work: the first pick skips "tell the queue" (the arrows can still reach it)
  kutu._L = S; kutu.classList.add('acik'); paletSec = Math.max(0, S.findIndex(x => !String(x.git || '').startsWith('__eylem:ky_'))); secGoster();
}
function secGoster(){ kutu.querySelectorAll('[data-i]').forEach(b => { const on = +b.dataset.i === paletSec; b.classList.toggle('sec', on); b.setAttribute('aria-selected', String(on)); if(on && b.scrollIntoView) b.scrollIntoView({block:'nearest'}); }); }
// empty box: actions, the first 3 projects and the main pages
function bosListe(){ if(ara.value.trim()) return; let e = 0, p = 0;
  paletCiz(window.aramaHavuzu().filter(x => { const g = grupAnah(x); return (g === 'eylem' && e++ < 7) || (g === 'proje' && p++ < 3) || (g === 'sayfa' && !x.altgit); }), ''); }
// after the core filtered (its listener runs first): the same rows, grouped
ara.addEventListener('input', () => { const q = ara.value.trim(); if(!q) return bosListe(); paletCiz((kutu._L || []).filter(x => x.grup !== 'sor'), q); });  // a core that did not refilter never stacks 'Ask' rows
ara.addEventListener('focus', bosListe);
let paletOnce = null;
function paletAc(){ if(!palet || !palet.hidden) return; paletOnce = document.activeElement; palet.hidden = false; perde.hidden = false; document.body.classList.add('kpalet-acik'); ara.value = ''; ara.focus(); }
function paletKapat(geri = true){ if(!palet || palet.hidden) return; palet.hidden = true; perde.hidden = true; document.body.classList.remove('kpalet-acik'); kutu.classList.remove('acik'); ara.value = ''; ara.blur();
  if(geri && paletOnce && paletOnce.isConnected && paletOnce.focus) paletOnce.focus(); paletOnce = null; }
window.paletAc = paletAc; window.paletKapat = paletKapat;
const tuvalAcik = () => document.documentElement.dataset.oda === 'tuval' || document.body.classList.contains('tv-tam');
// capture on window: open the palette before the core's own Ctrl K / "/" focuses the box (the canvas room keeps its own)
addEventListener('keydown', e => { const yaziyor_ = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || document.activeElement.isContentEditable;
  if(((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') || (e.key === '/' && !yaziyor_)){ if(!tuvalAcik()) paletAc(); return; }
  if(!palet || palet.hidden) return;
  if(e.key === 'Escape'){ e.preventDefault(); return paletKapat(); }
  const n = (kutu._L || []).length; if(!n) return;
  if(e.key === 'ArrowDown' || e.key === 'ArrowUp'){ e.preventDefault(); paletSec = (paletSec + (e.key === 'ArrowDown' ? 1 : n - 1)) % n; return secGoster(); }
  if(e.key === 'Enter' && document.activeElement === ara){ e.preventDefault(); const b = kutu.querySelector(`[data-i="${paletSec}"]`); if(b) b.click(); }
}, true);
if(perde) perde.addEventListener('click', () => paletKapat());
kutu.addEventListener('click', e => { if(e.target.closest('[data-i]')) paletKapat(false); });  // the core opens the row (its listener runs first)
const tetik = document.getElementById('ara-tetik'); if(tetik) tetik.addEventListener('click', e => { e.stopPropagation(); paletAc(); });
// focus stays inside the dialog (Tab wraps)
if(palet) palet.addEventListener('keydown', e => { if(e.key !== 'Tab') return; const F = [...palet.querySelectorAll('input,button')].filter(x => x.offsetParent); if(!F.length) return;
  const i = F.indexOf(document.activeElement), j = e.shiftKey ? (i <= 0 ? F.length - 1 : i - 1) : (i === F.length - 1 ? 0 : i + 1); e.preventDefault(); F[j].focus(); });

/* ---- Assistant panel: the drawer gets "Now", waiting changes and the four choices under one box ---- */
let ajanlar = null;
/* Intervention is always visible (Grok Bot REA D6): while an agent works, a "Stop and take over" bar sits on top of the
   panel and of that project's canvas; after taking over, the area gets an accent frame (never red) and a counter. */
const DEVRAL = { id:'', baslik:'', proje:'', t0:0 };
let CANLI = [];
const sure = s => `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
async function canliAl(){ let d = null; try{ const r = await fetch('/api/v2/card/live'); if(r.ok) d = (await r.json()).data; }catch(_){}
  const yeni = (d && d.running) || [], degisti = JSON.stringify(yeni.map(x => x.id)) !== JSON.stringify(CANLI.map(x => x.id));
  CANLI = yeni; window.CANLI_LISTE = yeni; if(degisti && typeof window.seritCiz === 'function') window.seritCiz(); return d; }
function mudahaleHtml(yer, proje){
  if(DEVRAL.id && (!proje || DEVRAL.proje === proje)) return `<div class="mudahale sende" data-rota="devralindi"><span class="ad"><b>${T('sd_sende')}</b> · ${esc(kisalt(DEVRAL.baslik, 40))}</span><span class="sayac sayi" data-sayac="1">${sure(Math.round((Date.now()-DEVRAL.t0)/1000))}</span><button class="dug ikinci kucuk" data-mbitir="1" title="${esc(T('sd_bitirA'))}">${T('sd_bitir')}</button></div>`;
  const r = CANLI.find(x => !proje || x.project === proje); if(!r) return '';
  return `<div class="mudahale" data-rota="mudahale">${window.karakter ? window.karakter(window.rolBul(r.who + ' ' + r.title), 20, 'calisiyor') : ''}<span class="ad"><b>${esc(canliKim(r.who))}</b> · ${esc(kisalt(r.title, 40))}</span><button class="dug kucuk" data-mdevral="${esc(r.id)}" data-mbaslik="${esc(r.title)}" data-mproje="${esc(r.project || '')}">${T('sd_durdur')}</button></div>`;
}
async function devralYap(b){
  try{ await post('/api/v2/card/take-over', {work_id: b.dataset.mdevral}); Object.assign(DEVRAL, {id:b.dataset.mdevral, baslik:b.dataset.mbaslik || '', proje:b.dataset.mproje || '', t0:Date.now()}); tost(T('sd_devralindi')); }
  catch(err){ tost(err.message || T('hata')); }
  await canliAl(); mudahaleCiz();
}
// the live loop redraws every 1-4 s: touch the DOM only when the markup changed (a needless rewrite stalls a drag or a glide on the canvas)
const yazHtml = (el, h) => { if(el._h !== h){ el._h = h; el.innerHTML = h; } };
function mudahaleCiz(){
  const pan = document.getElementById('ck-mudahale'); if(pan) yazHtml(pan, mudahaleHtml('panel', ''));
  document.getElementById('cekmece').classList.toggle('devralindi', !!DEVRAL.id);
  const k = document.getElementById('tvk'), pid = alt.tuval;
  if(k && k.hidden && k.querySelector('.tv-mudahale')) yazHtml(k.querySelector('.tv-mudahale'), '');  // Y19: gone while unseen, so a canvas opened later never shows an old run
  if(k && !k.hidden){ let bar = k.querySelector('.tv-mudahale'); if(!bar){ bar = document.createElement('div'); bar.className = 'tv-mudahale'; bar.setAttribute('aria-live', 'polite'); k.querySelector('.tv-oda').prepend(bar); }
    yazHtml(bar, mudahaleHtml('tuval', pid)); k.classList.toggle('devralindi', !!DEVRAL.id && DEVRAL.proje === pid); }
}
document.addEventListener('click', e => { const b = e.target.closest('[data-mdevral],[data-mbitir]'); if(!b) return; e.preventDefault(); e.stopPropagation();
  if(b.dataset.mbitir){ DEVRAL.id = ''; document.getElementById('tvk') && document.getElementById('tvk').classList.remove('devralindi'); return mudahaleCiz(); }
  devralYap(b); }, true);
setInterval(() => { document.querySelectorAll('[data-sayac]').forEach(s => { s.textContent = sure(Math.round((Date.now()-DEVRAL.t0)/1000)); }); }, 1000);
// the team strip, panel and canvas follow the live cards (same interval as the core's live steps)
async function canliDongu(){ clearTimeout(canliDongu.z); const acik = document.getElementById('cekmece').classList.contains('acik') || (document.getElementById('tvk') && !document.getElementById('tvk').hidden);
  if(document.hidden){ canliDongu.z = setTimeout(canliDongu, 5000); return; }
  const d = await canliAl(); mudahaleCiz(); if(acik) simdiCiz();  // the team list and the takeover bar follow it always; the panel's list while open
  canliDongu.z = setTimeout(canliDongu, canliAra(d)); }  // one rule with Today's live steps (K-41: an agent shows within 5 s)
setTimeout(canliDongu, 800);
function simdiCiz(){
  const k = document.getElementById('ck-simdi'); if(!k) return;
  const n = window.bekleyenIstek ? window.bekleyenIstek().length : 0, uygula = document.getElementById('uygula-dug'), bildir = document.getElementById('bildir');
  yazHtml(k, `<div class="ck-simdi-bas">${T('sd_simdi')}</div>` + (CANLI.length ? CANLI.map(r => `<div class="ck-simdi-sat">${window.karakter ? window.karakter(window.rolBul(r.who + ' ' + r.title), 22, 'calisiyor') : ''}<span class="ad"><b>${esc(canliKim(r.who))}</b> · ${esc(kisalt(r.title, 48))}</span>
      <button class="metin-dug" data-ckizle="${esc(r.project || '')}">${T('sd_izle')}</button><button class="metin-dug" data-mdevral="${esc(r.id)}" data-mbaslik="${esc(r.title)}" data-mproje="${esc(r.project || '')}">${T('sd_devral')}</button></div>`).join('') : `<div class="bos-karakter">${window.karakter ? window.karakter('asistan', 40, 'uyuyor') : ''}<p class="soluk">${T('sd_kimseYok')}</p></div>`)
    + (n || (bildir && !bildir.classList.contains('gizli')) ? `<div class="ck-simdi-sat bekleyen"><span class="ad">${esc(T('sd_bekliyor', n))}</span>${uygula ? `<button class="metin-dug" data-ckisle="1">${T('sd_isle')}</button>` : ''}${bildir && !bildir.classList.contains('gizli') ? `<button class="metin-dug" data-ckbildir="1">${T('sd_bildir')}</button>` : ''}</div>` : '')
    + `<div class="ayar-liste" style="margin-top:var(--b-3)"><button class="ayar-satir" data-ckmasa="1"><span><b>${esc(T('sd_masa'))}</b></span><span class="ok" aria-hidden="true">›</span></button></div>`);  // T17: the same desk, the open project first
}
document.getElementById('ck-simdi').addEventListener('click', async e => {
  const b = e.target.closest('button'); if(!b) return;
  if(b.dataset.ckizle !== undefined){ cekmeceKapat(); const p = b.dataset.ckizle || (window.sonProje && (window.sonProje() || {}).id); return p ? window.tuvalAc(p) : git('bugun'); }
  if(b.dataset.ckisle){ cekmeceKapat(); return document.getElementById('uygula-dug').click(); }
  if(b.dataset.ckbildir){ return document.getElementById('bildir').click(); }
  if(b.dataset.ckmasa){ cekmeceKapat(); window.masaProje = sekme === 'proje' ? (window.projeOdak || '') : ''; return git('baglantilar', 'masa'); }
});
/* tabs: Details (who, budget, questions as A/B/C cards, approvals as cards in the chat) · Library · Working */
let ckSekme = 'ayrinti';
function sekmeSec(s){ ckSekme = s; document.querySelectorAll('#ck-sekmeler [data-cksekme]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.cksekme === s)));
  ['ayrinti','kitap','calisiyor'].forEach(x => { document.getElementById('ck-p-' + x).hidden = x !== s; });
  if(s === 'kitap') kitapCiz(); if(s === 'calisiyor') simdiCiz(); if(s === 'ayrinti') detayCiz(); }
document.getElementById('ck-sekmeler').addEventListener('click', e => { const b = e.target.closest('[data-cksekme]'); if(b) sekmeSec(b.dataset.cksekme); });
const GUVEN = () => `<p class="guven">${T('sd_guven')}</p>`;
function detayCiz(){
  const d = document.getElementById('ck-detay'); if(!d) return;
  const tl = Number(((V||{}).butce||{}).bugun_tl || 0);
  const sorular = (V.sorular||[]).filter(s => s.durum !== 'cevaplandi' && (s.secenekler||[]).length).slice(0, 3);
  const onaylar = (V.onaylar_v2||[]).filter(o => o.durum === 'bekliyor' && !o.test).slice(0, 3);
  const harf = i => String.fromCharCode(65 + i);
  d.innerHTML = `<div class="ck-kim">${window.karakter ? window.karakter('asistan', 48) : ''}<div><b>${esc(AD())}</b><div class="soluk">${T('sd_rolAsistan')}</div></div></div>`
    + sorular.map(s => `<div class="sohbet-kart soru-kart" data-rota="soru-kart"><b>${esc(s.soru)}</b>${s.neden ? `<p class="soluk">${esc(s.neden)}</p>` : ''}${(s.connection_proposal || s['baglanti_oneri']) && window.oneriKart ? window.oneriKart(s) : ''}<div class="abc">${s.secenekler.map((c, i) => `<button data-abc="${esc(s.id)}" data-cevap="${esc(c)}"><span class="harf">${harf(i)}</span>${esc(c)}</button>`).join('')}</div></div>`).join('')
    + onaylar.map(o => `<div class="sohbet-kart onay-kart" data-rota="onay-kart"><b>${esc(o.baslik)}</b>${o.neden ? `<p class="soluk">${esc(kisalt(o.neden, 160))}</p>` : ''}${o.onaylarsa ? `<p>${esc(kisalt(o.onaylarsa, 140))}</p>` : ''}
      <div class="dugmeler">${o.eylem === 'correction' ? ['kabul', ...((o.yuk||{}).eski ? ['eski'] : [])].map((c, i) => `<button class="dug ${i ? 'ikinci ' : ''}kucuk" data-kcorrection="${esc(o.id)}" data-secim="${c}">${T(c === 'eski' ? 'corr_back' : 'corr_accept')}</button>`).join('') : o.eylem === 'takildi' ? ['devral','yeniden_ata','beklet'].map((c, i) => `<button class="dug ${i ? 'ikinci ' : ''}kucuk" data-ktakildi="${esc(o.id)}" data-secim="${c}">${T('tk_' + c)}</button>`).join('') : `<button class="dug kucuk" data-konay="${esc(o.id)}">${T('sd_onayla')}</button>`}<button class="metin-dug" data-ksonra="${esc(o.id)}">${T('sd_sonra')}</button></div>${GUVEN()}</div>`).join('');
}
document.getElementById('ck-detay').addEventListener('click', async e => {
  const b = e.target.closest('button'); if(!b) return;
  const bo = b.dataset.abc && (V.sorular||[]).find(x => x.id === b.dataset.abc && (x.connection_proposal || x['baglanti_oneri']));
  if(bo && window.proposalAnswer){ await window.proposalAnswer(bo.id, b.dataset.cevap === bo.secenekler[0]); detayCiz(); return; }  // Connect opens the security check
  if(b.dataset.abc){ if(await kaydet('sorular', b.dataset.abc, {cevap:b.dataset.cevap, cevap_tarih:bugunStr(), durum:'cevaplandi'})){ tost(T('kaydedildi')); await tazele(true); detayCiz(); } return; }
  if(b.dataset.konay){ try{ await post('/api/v2/approval', {id:b.dataset.konay, karar:'onayla', not:''}); tost(T('kaydedildi')); await tazele(true); detayCiz(); }catch(err){ tost(err.message || T('hata')); } return; }
  if(b.dataset.kcorrection){ try{ await post('/api/v2/card/correction', {id:b.dataset.kcorrection, secim:b.dataset.secim}); tost(T('kaydedildi')); await tazele(true); detayCiz(); }catch(err){ tost(err.message || T('hata')); } return; }
  if(b.dataset.ktakildi){ try{ await post('/api/v2/card/stuck', {id:b.dataset.ktakildi, secim:b.dataset.secim}); tost(T('kaydedildi')); await tazele(true); detayCiz(); }catch(err){ tost(err.message || T('hata')); } return; }
  if(b.dataset.ksonra){ b.closest('.onay-kart').remove(); }
});
function kitapCiz(){
  const k = document.getElementById('ck-p-kitap'); const D = (V.depo||[]).slice(-5).reverse();
  const sat = (git_, alt_, ad, n) => `<button class="ayar-satir" data-kgit="${git_}" data-kalt="${alt_}"><span><b>${esc(ad)}</b>${n != null ? `<span class="soluk">${n}</span>` : ''}</span><span class="ok" aria-hidden="true">›</span></button>`;
  k.innerHTML = `<p class="soluk">${T('sd_kitapA', AD())}</p><div class="ayar-liste">${sat('bilgi','kaynaklar', T('sd_kaynaklar'), (V.depo||[]).length)}${sat('bilgi','kd', T('sd_kararDers'), (V.kararlar||[]).length + (V.dersler||[]).length)}${sat('bilgi','raporlar', T('sd_raporlar'), (V.raporlar||[]).length)}${BOLUM.tanima ? sat('tanima','', T('sd_tanima')) : ''}${sat('kurallar','kurallarim', T('ay_kurallar'))}</div>`
    + (D.length ? `<div class="ck-simdi-bas" style="margin-top:12px">${T('sd_sonKaynak')}</div>${D.map(x => `<div class="ck-simdi-sat"><span class="ad">${esc(kisalt(x.ad, 60))}</span></div>`).join('')}` : '');
}
document.getElementById('ck-p-kitap').addEventListener('click', e => { const b = e.target.closest('[data-kgit]'); if(!b) return; cekmeceKapat(); git(b.dataset.kgit, b.dataset.kalt || undefined); });
const metinAl = () => document.getElementById('ck-metin').value.trim();
async function kutudan(tur){
  const m = metinAl(); if(!m) { tost(T('sd_bosMetin')); return document.getElementById('ck-metin').focus(); }
  const hedef = varsayilanHedef();
  try{ const ad = tur === 'not' ? await notKaydet(m, hedef) : await isKaydet(m, hedef || (gelen() || {}).id);
    document.getElementById('ck-metin').value = ''; tost(T(tur === 'not' ? 'sd_notOldu' : 'sd_isOldu', ad)); await tazele(true); }
  catch(e){ tost(e.message || T('hata')); }
}
document.getElementById('ck-not').onclick = () => kutudan('not');
document.getElementById('ck-is').onclick = () => kutudan('is');
document.getElementById('ck-ajan').onclick = async () => {
  const L = document.getElementById('ck-ajanlar'); if(!L.hidden){ L.hidden = true; return; }
  if(!ajanlar){ ajanlar = [AD()]; try{ const j = await (await fetch('/api/v2/agents')).json(); ajanlar = [...new Set([AD(), ...((j.data || {}).agents || []).map(a => a.ad || a.name).filter(Boolean)])]; }catch(_){} }
  L.innerHTML = ajanlar.map(a => `<button role="option" type="button" data-ckad="${esc(a)}">@${esc(a)}</button>`).join(''); L.hidden = false; L.querySelector('button').focus();
};
document.getElementById('ck-ajanlar').addEventListener('click', e => { const b = e.target.closest('[data-ckad]'); if(!b) return; const t = document.getElementById('ck-metin');
  t.value = ('@' + b.dataset.ckad + ' ' + t.value.replace(/^@\S+\s*/, '')).trimStart(); document.getElementById('ck-ajanlar').hidden = true; t.focus(); });
const cekmece0 = window.cekmeceAc;
window.cekmeceAc = function(){ const r = cekmece0.apply(this, arguments);
  const bas = document.querySelector('#cekmece header'); if(bas && !bas.querySelector('.karakter') && window.karakter) document.getElementById('mini-obje').insertAdjacentHTML('afterend', window.karakter('asistan', 36));
  document.getElementById('ck-resim-et').textContent = T('sd_ckDosya'); document.getElementById('ck-not').textContent = T('sd_ckNot'); document.getElementById('ck-is').textContent = T('sd_ckIs'); document.getElementById('ck-ajan').textContent = T('sd_ckAjan');
  document.getElementById('ck-metin').placeholder = T('sd_ckPh', AD()); document.getElementById('ck-daha-bas').textContent = T('sd_ckDaha');
  document.getElementById('asistan-dug') && document.getElementById('asistan-dug').setAttribute('aria-expanded', 'true');
  document.querySelectorAll('#ck-sekmeler [data-cksekme]').forEach(b => { b.textContent = T('sd_t_' + b.dataset.cksekme); });
  canliAl().then(() => { mudahaleCiz(); sekmeSec(CANLI.length ? 'calisiyor' : 'ayrinti'); }); detayCiz(); canliDongu(); return r; };
function asistanPanel(){ if(document.getElementById('cekmece').classList.contains('acik')) return cekmeceKapat(); window.cekmeceAc(); }
window.asistanPanel = asistanPanel;

/* ---- profile menu: language, theme, founder/user view, settings (and Feedback / Account through Settings) ---- */
const pDug = document.getElementById('profil-ac'), pMenu = document.getElementById('profil-menu');
if(pDug && pMenu){
  pDug.onclick = e => { e.stopPropagation(); pMenu.hidden = !pMenu.hidden; pDug.setAttribute('aria-expanded', String(!pMenu.hidden)); };
  document.addEventListener('click', e => { if(!pMenu.hidden && !pMenu.contains(e.target) && !e.target.closest('#profil-ac')) { pMenu.hidden = true; pDug.setAttribute('aria-expanded', 'false'); } });
}
const menu0 = window.menuCiz;
window.menuCiz = function(){ const r = menu0.apply(this, arguments);
  const ad = (A && (A.kisi_ad || (A.kullanici || {}).ad)) || T('sen');
  const e1 = document.getElementById('profil-ad'), e2 = document.getElementById('profil-harf'), e3 = document.getElementById('ekle-ac');
  const pr = (typeof profilAl === 'function' ? profilAl() : {}) || {}, ad2 = pr.ad || ad;
  if(e1) e1.textContent = ad2; if(e2 && window.avatar) e2.outerHTML = window.avatar({...pr, ad:ad2}, 28, {cevrimici:true}).replace('class="avatar kisi-av"', 'id="profil-harf" class="avatar kisi-av"'); if(e3){ e3.innerHTML = `<span aria-hidden="true">+</span><span class="ad">${esc(T('d_yeniIs'))}</span><kbd aria-hidden="true">N</kbd>`; e3.removeAttribute('title'); e3.setAttribute('aria-label', T('d_yeniIs')); e3.setAttribute('aria-keyshortcuts', 'N'); }  // finding 1: the collapsed rail shows only "+"
  if(pDug) pDug.setAttribute('aria-label', T('sd_profil'));
  const ara_ = document.getElementById('ara'), yer = document.getElementById('ara-yer'), ayak = document.getElementById('kpalet-ayak');
  if(ara_) ara_.placeholder = T('pl_ara'); if(yer) yer.textContent = T('pl_ara'); if(ayak) ayak.textContent = T('pl_ayak');
  return r; };

/* ---- keys: Esc closes the box and the panel; "+" opens the box when not typing ---- */
addEventListener('keydown', e => {
  const yaziyor_ = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || document.activeElement.isContentEditable;
  if(e.key === 'Escape' && pMenu) pMenu.hidden = true;  // windows close through kapanir()
  if(!yaziyor_ && !e.ctrlKey && !e.metaKey && !e.altKey && (e.key === '+' || e.key === 'n' || e.key === 'N') && !(sekme === 'tuval' || sekme === 'calisma')){ e.preventDefault(); ekleAc(''); }
});

/* ---- one window for small boxes (Connections, Settings): Esc or the backdrop closes it ---- */
function pencereAc(id, html, etiket){
  let d = document.getElementById(id);
  if(!d){ d = document.createElement('div'); d.id = id; d.className = 'ekle-pen genis-pen'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
    kapanir(d); document.body.appendChild(d); }
  d.setAttribute('aria-label', etiket); d.innerHTML = `<div class="kutu">${html}</div>`; d.classList.add('acik'); return d;
}

/* ---- Connections (Grok Bot pattern D9): search, category chips, suggested, "Add" on every row. "Add" opens the place
   that really connects it (Agents, Radar sources, Setup › Connections); nothing is connected from this list itself. ---- */
const BAGLANTI = [
  {k:'ajan', ad:'Claude Code', alt:{tr:'Terminal ya da uygulama', en:'Terminal or app'}, git:['baglantilar','ajanlar'], oner:1},
  {k:'ajan', ad:'Codex', alt:{tr:'OpenAI kod ajanı', en:'OpenAI coding agent'}, git:['baglantilar','ajanlar']},
  {k:'ajan', ad:'Gemini CLI', alt:{tr:'Google, ücretsiz katman', en:'Google, free tier'}, git:['baglantilar','ajanlar']},
  {k:'ajan', ad:'Cursor', alt:{tr:'Editör içi ajan', en:'Editor-based agent'}, git:['baglantilar','ajanlar']},
  {k:'ajan', ad:'Ollama', alt:{tr:'Yerel model, bu bilgisayarda', en:'Local model, on this computer'}, git:['baglantilar','ajanlar'], oner:1},
  {k:'kaynak', ad:'YouTube', alt:{tr:'Kanallar ve aramalar', en:'Channels and searches'}, git:['radar','takip'], oner:1},
  {k:'kaynak', ad:'GitHub', alt:{tr:'Yeni depolar, yıldız ivmesi', en:'New repos, star speed'}, git:['radar','takip']},
  {k:'kaynak', ad:'Reddit', alt:{tr:'Topluluk konuları', en:'Community threads'}, git:['radar','takip']},
  {k:'kaynak', ad:'RSS', alt:{tr:'Herhangi bir blog ya da haber', en:'Any blog or news feed'}, git:['radar','takip']},
  {k:'kaynak', ad:'X', alt:{tr:'Kendi oturumunla okunur', en:'Read with your own session'}, git:['radar','takip']},
  {k:'arac', ad:'Ellipix MCP', alt:{tr:'Ajanını bağla: Claude Code, Claude Desktop, Codex, Cursor', en:'Connect your agent: Claude Code, Claude Desktop, Codex, Cursor'}, git:['kurulum','bag'], oner:1},
  {k:'arac', ad:'Telegram', alt:{tr:'Yalnız acil işler telefona', en:'Only urgent things to your phone'}, git:['kontrol','telegram']},
];
let bagKat = 'hepsi', bagAra = '';
function baglantiAc(){
  const dil = A.dil === 'en' ? 'en' : 'tr', K = T('sd_bagKat'), q = kucult(bagAra);
  const L = BAGLANTI.filter(x => (x.ad !== 'Telegram' || window.TELEGRAM_ACIK) && (bagKat === 'hepsi' || x.k === bagKat) && (!q || kucult(x.ad + ' ' + x.alt[dil]).includes(q)));
  const sat = x => `<div class="bag-sat"><span class="bag-ik" aria-hidden="true">${esc(x.ad.slice(0, 1))}</span><span class="ad"><b>${esc(x.ad)}</b><span class="soluk">${esc(x.alt[dil])}</span></span><button class="dug ikinci kucuk" data-baggit="${esc(x.git.join('|'))}">${T('sd_bagEkle')}</button></div>`;
  const oner = L.filter(x => x.oner), diger = L.filter(x => !x.oner);
  const d = pencereAc('bag-pen', `<div class="ekle-bas"><b>${T('sd_bag')}</b><button class="metin-dug" data-penkapat="1" aria-label="${esc(T('kapat'))}">✕</button></div>
    <input id="bag-ara" type="search" placeholder="${esc(T('sd_bagAra'))}" value="${esc(bagAra)}">
    <div class="cipler">${Object.keys(K).map(k => `<button class="cip kucuk ${k === bagKat ? 'on' : ''}" data-bagkat="${k}" aria-pressed="${k === bagKat}">${esc(K[k])}</button>`).join('')}</div>
    ${oner.length ? `<div class="ck-simdi-bas">${T('sd_bagOner')}</div>${oner.map(sat).join('')}` : ''}${diger.length ? `<div class="ck-simdi-bas">${esc(K[bagKat])}</div>${diger.map(sat).join('')}` : ''}`, T('sd_bag'));
  d.onclick2 || (d.onclick2 = 1, d.addEventListener('click', e => { const c = e.target.closest('[data-bagkat]'); if(c){ bagKat = c.dataset.bagkat; return baglantiAc(); }
    const g = e.target.closest('[data-baggit]'); if(g){ d.classList.remove('acik'); const [b, a] = g.dataset.baggit.split('|'); git(b, a || undefined); } }),
    d.addEventListener('input', e => { if(e.target.id === 'bag-ara'){ bagAra = e.target.value; const pos = e.target.selectionStart; baglantiAc(); const i = document.getElementById('bag-ara'); i.focus(); i.setSelectionRange(pos, pos); } }));
  if(!bagAra) d.querySelector('#bag-ara').focus();
}
window.baglantiAc = baglantiAc;

/* ---- Settings as a window (owner 22 Oct, patterns 13-17): General · Agents and computer · Usage and budget ·
   Updates · Your data; the full settings pages stay one click away. Red only for what cannot be undone. ---- */
let ayBolum = 'profil', guncel = null, kural = null, vk = null, vkSoru = null, vkMod = '';  // vk: Settings › Your data folder
const VK = '/api/v2/data-folder';
const VURGU = ['turkuaz','mor','turuncu','pembe','mavi'];  // #283: the mascot colour is the one accent
function vurguUygula(v){ const x = VURGU.includes(v) ? v : (VURGU.includes(yerel.al('rota-vurgu')) ? yerel.al('rota-vurgu') : 'turkuaz'); document.documentElement.dataset.vurgu = x; yerel.koy('rota-vurgu', x); }
async function vurguSec(v){ vurguUygula(v); try{ const r = await post('/api/v2/settings', {vurgu:v}); A = {...A, ...(r.ayar || {}), dil:A.dil}; }catch(err){ /* the sample copy keeps it in this browser */ } }
const renkSecici = () => `<span class="maskot-sec" role="radiogroup" aria-label="${esc(T('sd_vurgu'))}">${VURGU.map(v => `<button role="radio" aria-checked="${document.documentElement.dataset.vurgu === v}" data-maskot="${v}" title="${esc(T('sd_vurguA')[v])}" style="--m:var(--m-${v})"></button>`).join('')}</span>`;
const temaSecici = () => { const s_ = yerel.al('rota-tema-secim') || 'gunduz'; return `<span class="dil tema3">${['gunduz','gece','sistem'].map(t => `<button data-temasec="${t}" class="${s_ === t ? 'on' : ''}">${T('sd_' + t)}</button>`).join('')}</span>`; };
document.addEventListener('click', e => { const m = e.target.closest('[data-maskot]'); if(m){ vurguSec(m.dataset.maskot); document.querySelectorAll('[data-maskot]').forEach(b => b.setAttribute('aria-checked', String(b.dataset.maskot === m.dataset.maskot))); return; }
  const t = e.target.closest('[data-temasec]'); if(t && typeof temaSec === 'function'){ temaSec(t.dataset.temasec); document.querySelectorAll('[data-temasec]').forEach(b => b.classList.toggle('on', b === t || b.dataset.temasec === t.dataset.temasec)); } });
const DENEYSEL_BAGLI = new Set();  // flag names the app really reads (pano_core/bayrak.py FLAGS); add one when it is wired
/* Tur 3 PR 5 (§3.9): one Settings, a page with its own address per part (#ayarlar/genel, #ayarlar/veri ...); the window is
   gone (pencereAc stays for Connections and the avatar maker). ayarAc(part) goes to that address; on the page it redraws.
   The page itself (header, left menu, "More settings") is bolumler/ayarlar.js; this fills the right column. */
async function ayarAc(b){
  if(b) ayBolum = b === 'tarama' ? 'radar' : b;  // Tur 23: who scans lives under Radar
  if(sekme === 'ayarlar' && document.querySelector('#ayar-pen .ay-ic') && altSecili('ayarlar') === ayBolum) return ayarDoldur();
  return git('ayarlar', ayBolum);
}
/* T17 care setting (OZEN-AYARI-DENETIM §4): Quick / Balanced / Best, the person's choice in three layers. The
   numbers come from the one table (GET /api/v2/care, rota_shared/ozen.py); the screen never shows internal billing units. */
const OZ = ['hizli', 'dengeli', 'en_iyisi'];
async function ozenYukle(proje){ try{ const j = await (await fetch('/api/v2/care' + (proje ? '?proje=' + encodeURIComponent(proje) : ''))).json(); if(!proje) window.ozenV = j.data; return j.data || null; }catch(_){ return null; } }
function ozenSecici(sev, attr, alt){
  return `<div class="oz-sec" role="radiogroup" aria-label="${esc(T('sd_ayOzen'))}">${OZ.map(s => `<button type="button" role="radio" aria-checked="${s === sev}" ${attr}="${s}"><b>${T('oz_' + s)}</b>${alt ? `<span>${alt(s)}</span>` : ''}</button>`).join('')}</div>`;
}
function ozenDeger(satir, v){
  const yuz = n => Number(n).toLocaleString(A.dil === 'en' ? 'en-GB' : 'tr-TR');
  if(v === null || v === undefined) return T('oz_sinirsiz');
  if(typeof v === 'boolean') return T(v ? 'oz_acik' : 'oz_kapali');
  if(typeof v === 'string') return T('oz_v_' + v);
  if(typeof v === 'object') return T('oz_kaynak', v.sources, v.minutes);
  if(satir === 'cevap_tavani') return T('oz_kelime', yuz(Math.round(v * 0.75 / 100) * 100));  // ~0.75 words per unit
  if(satir === 'bolme_esigi') return T('oz_buyuk', yuz(Math.round(v * 0.75 / 1000) * 1000));
  if(satir === 'kart_notu') return T('oz_karakter', yuz(v));
  if(satir.startsWith('radar_')) return T('oz_bulgu', yuz(v));
  if(satir === 'tahmin_carpani') return T('oz_carpan', yuz(v));
  return yuz(v);
}
function ozenAyarHtml(){
  const v = window.ozenV; if(!v) return `<p class="soluk">${T('oz_yukleniyor')}</p>`;
  const satir = r => `<tr${r.bagli ? '' : ' class="soluk" data-bagli-degil'}><th scope="row">${esc(T('oz_s_' + r.sinir))}${r.bagli ? '' : ` <span class="cip kucuk durgun">${T('oz_bagliDegil')}</span>`}</th>${OZ.map(s => `<td>${esc(ozenDeger(r.sinir, r[s]))}</td>`).join('')}</tr>`;
  return `<p>${T('oz_bas')}</p><p class="soluk">${T('oz_alt')}</p>${ozenSecici(v.hesap, 'data-ozenhesap', s => T('oz_' + s + 'A'))}
    <h3 class="b-kucuk oz-ara">${T('oz_ne')}</h3><div class="oz-kaydir"><table class="oz-tablo"><thead><tr><td></td>${OZ.map(s => `<th scope="col">${T('oz_' + s)}</th>`).join('')}</tr></thead><tbody>${v.tablo.map(satir).join('')}</tbody></table></div>
    <details class="oz-ara"><summary class="etiket">${T('oz_eski')}</summary><ul class="oz-eski">${(v.eski_dugmeler || []).map(d => `<li data-dugme="${esc(d.dugme)}"${d.bagli ? '' : ' data-bagli-degil'}>${T('oz_d_' + d.dugme)}</li>`).join('')}</ul></details>`;
}
window.ozenYukle = ozenYukle; window.ozenSecici = ozenSecici;
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-ozenhesap]'); if(!b) return;
  try{ await post('/api/v2/care', {ozen: b.dataset.ozenhesap}); tost(T('oz_kaydedildi', T('oz_' + b.dataset.ozenhesap))); await ozenYukle(); ayarDoldur(); }catch(err){ tost(err.message || T('hata')); }
});
async function ayarDoldur(b){
  if(b) ayBolum = b === 'tarama' ? 'radar' : b;
  const sol = BOLUM.ayarlar.alt;
  const tl = Number(((V||{}).butce||{}).bugun_tl || 0);
  if(ayBolum === 'ajan' && window.ajanAyarYukle) await ajanAyarYukle();
  if(ayBolum === 'ajan' && !kural){ try{ kural = await (await fetch('/api/v2/my-rules')).json(); }catch(_){ kural = {}; } }
  if(ayBolum === 'veri' && !vk && window.ornekVar && ornekVar()){ vkSoru = vkSoru || post(VK, {islem:'bilgi'}).catch(() => ({})); vk = await vkSoru; }  // two draws at once ask once
  if(ayBolum === 'ozen') await ozenYukle();
  if(ayBolum === 'deneysel'){ try{ window.bayrakVeri = await (await fetch('/api/v2/flags')).json(); }catch(_){ window.bayrakVeri = {bayraklar:[]}; } }
  if(ayBolum === 'guncel' && !guncel){ try{ const r = await fetch('/api/v2/update'); guncel = r.ok ? await r.json() : {hata:r.status}; }catch(_){ guncel = {hata:'ag'}; } }  // unreachable is never 'up to date'
  const tavan = ((kural && (kural.profiller||[]).find(p => p.id === kural.profil)) || {}).daily_spend_cap_try;
  const oran = Math.min(100, tl / Math.max(1, typeof tavan === 'number' ? tavan : 50) * 100);
  const sec = (ad, ic) => `<div class="ay-sat"><span>${ad}</span><span>${ic}</span></div>`;
  if(ayBolum === 'profil') avTaslak = JSON.parse(JSON.stringify(profilAl()));
  const ic = {
    profil: ayBolum === 'profil' ? `<div data-avkok="1">${avatarHtml()}</div>` : '',
    gorunum: sec(T('sd_tema'), temaSecici()) + sec(T('sd_vurgu'), renkSecici())
      + sec(T('sd_hareket'), `<label class="anahtar"><input type="checkbox" id="ay-hareket"${hareketAz() ? ' checked' : ''}><span>${T('sd_hareketA')}</span></label>`),
    genel: sec(T('sd_dil'), `<span class="dil">${['tr','en'].map(d => `<button data-aydil="${d}" class="${A.dil === d ? 'on' : ''}">${d.toUpperCase()}</button>`).join('')}</span>`)
      + (window.ROTA_KURUCU ? sec(T('sd_gorunum'), `<span class="dil">${['kurucu','kullanici'].map(g => `<button data-aygorunum="${g}" class="${(kurucuMu() ? 'kurucu' : 'kullanici') === g ? 'on' : ''}">${T('g_' + g)}</button>`).join('')}</span>`) : '')
      + `<div class="ay-sat"><button class="dug ikinci kucuk" data-aygit="!sihirbaz">${T('ay_sihirbaz')}</button><button class="dug ikinci kucuk" data-aygit="!kisayol">${T('ay_kisayol')}</button>${window.ELLIPIX_MASAUSTU ? `<button class="dug ikinci kucuk" data-aygit="!masaustu">${T('ay_masaustu')}</button>` : ''}</div>`,
    ajan: sec(T('sd_izin'), `<select id="ay-izin">${Object.entries(T('sd_izinS')).map(([k, v]) => `<option value="${k}"${kural && kural.profil === k ? ' selected' : ''}>${esc(v)}</option>`).join('')}${kural && kural.profil && !(kural.profil in T('sd_izinS')) ? `<option value="${esc(kural.profil)}" selected>${esc(kural.profil)}</option>` : ''}</select>`)
      + `<p class="soluk">${T('sd_izinA')}</p>` + (window.ajanAyarHtml ? ajanAyarHtml() : ''),
    radar: window.taramaAjanHtml ? taramaAjanHtml() : '',  // #296 tarama-ajan.js; Tur 23: who scans is Radar's heading
    kullanim: `${tl ? '' : `<p>${A.dil === 'en' ? 'No spending measured yet: Ellipix shows money only when something really costs.' : 'Henüz ölçülen bir harcama yok: Ellipix yalnız gerçekten para tutan bir iş olunca tutar gösterir.'}</p>`}${tl ? `<div class="butce-satir"><span class="sayi">${esc(T('t_butce', paraTL(tl), paraTL(typeof tavan === 'number' ? tavan : 50, false)))} · ${T('sd_bugun')}</span><i><b style="width:${oran}%"></b></i></div>` : ''}<p class="soluk">${T('sd_kullanimA')}</p><button class="metin-dug" data-aygit="kurulum">${T('sd_planYonet')} →</button>`,
    guncel: guncel && (guncel.surum || guncel.hata) ? `${sec(guncel.surum ? T('sd_surum', esc(guncel.surum)) : T('sd_ayGuncel'), guncel.hata ? T('sd_kanalHata') : guncel.yeni ? esc(T('sd_yeniVar', guncel.yeni)) : T('sd_guncel'))}${guncel.notlar && guncel.yeni ? `<p class="soluk">${esc(guncel.notlar)}</p>` : ''}${asamaYazi(guncel.durum)}${guncel.yeni && guncel.giris === false ? `<p class="soluk">${T('sd_girisGerek')}</p>` : ''}<div class="dugmeler"><button class="dug ikinci kucuk" data-aykontrol="1">${T(guncel.hata ? 'sd_tekrar' : 'sd_kontrol')}</button>${guncel.yeni && !ASAMA_IS.includes((guncel.durum || {}).asama) ? (guncel.giris === false ? `<button class="dug kucuk" data-aygit="hesap">${T('sd_girisYap')} →</button>` : `<button class="dug kucuk" data-ayguncelle="1">${T('sd_guncelle')}</button>`) : ''}</div>`
      : `<p class="soluk">${T('sd_guncelYok')}</p><div class="dugmeler"><button class="dug ikinci kucuk" data-aykontrol="1">${T('sd_kontrol')}</button></div>`,
    veri: (vk ? vkHtml() : '') + `<p>${T('sd_veriA')}</p><div class="dugmeler"><button class="dug ikinci kucuk" data-aygit="kurulum|veri">${T('sd_veriAc')} →</button><button class="dug tehlike kucuk" data-aysil="1">${T('sd_sil')}</button></div><div data-rota="ay-baslangic"></div>`  // Tur 22 fix 8: baslangic.js
      + (window.ornekVar && window.ornekVar() ? `<p class="soluk">${T('sd_ornekA')}</p><div class="dugmeler"><button class="dug ikinci kucuk" data-ayornek="1">${T('sd_ornekAc')} ↗</button></div>` : ''),
    // BDA T2: new canvas abilities, off until turned on; a kill from the update channel shows as locked
    // 23 Eki (37): only switches something in the app reads; the 9 canvas flags changed nothing yet, so none is shown
    deneysel: (DENEYSEL_BAGLI.size ? '' : `<p>${A.dil === 'en' ? 'Nothing to try right now. New abilities appear here when they are ready to test.' : 'Şu an denenecek bir özellik yok. Yeni yetenekler denemeye hazır olunca burada görünür.'}</p>`) + `<p class="soluk">${T('sd_deneyselA')}</p>` + ((window.bayrakVeri||{}).bayraklar||[]).filter(f => DENEYSEL_BAGLI.has(f.ad)).map(f => {
      const kilit = ((window.bayrakVeri||{}).kapatilan||[]).includes(f.ad);
      return `<div class="ay-sat"><span>${esc(A.dil === 'en' ? f.en : f.tr)}${f.dalga === 2 ? ` <span class="cip kucuk durgun">${T('sd_dalga2')}</span>` : ''}</span><span><label class="anahtar"><input type="checkbox" data-bayrak="${esc(f.ad)}"${f.acik ? ' checked' : ''}${kilit ? ' disabled' : ''}><span>${kilit ? T('sd_kapatildi') : f.acik ? T('ac_') : T('kapali')}</span></label></span></div>`; }).join(''),
    gizlilik: `<div class="gizlilik">${T('sd_gizlilik')}</div>`,
    ozen: ozenAyarHtml(),
  }[ayBolum];
  const kok = document.querySelector('#ayar-pen .ay-ic'); if(!kok) return;
  const ust = window.ayarUst ? ayarUst(ayBolum) : ayBolum;  // a part under a heading keeps its heading lit in the menu
  document.querySelectorAll('#ayar-pen [data-aybolum]').forEach(x => { const on = x.dataset.aybolum === (x.closest('.ay-sol') ? ust : ayBolum); x.setAttribute('aria-selected', String(on)); x.toggleAttribute('aria-current', on); });
  kok.innerHTML = `${window.ayarAltSec ? ayarAltSec(ayBolum) : ''}<h2>${T((sol.find(x => x[0] === ayBolum) || sol[0])[1])}</h2><p class="ay-aciklama">${esc((T('sd_ayA') || {})[ayBolum] || '')}</p>${ic}`;
  if(ayBolum === 'radar' && window.taramaAjanYukle) taramaAjanYukle();
  if(ayBolum === 'veri' && window.baslangicDoldur) baslangicDoldur();
}
window.ayarAc = ayarAc; window.ayarDoldur = ayarDoldur;
// entering Settings from another page adds a history step, so Back (and "←" / Esc on the page) returns there
let ayarGiris = false;
const gitA = window.git;
const ayarda = s => s === 'ayarlar' || !!(window.ayarAilesi && window.ayarAilesi(s));  // Tur 22: Rules, Setup … open inside the Settings shell
window.git = function(b, a, ...r){ if(!ayarda(b)) return gitA.call(this, b, a, ...r);
  if(!ayarda(sekme)){ history.pushState(null, '', location.href); ayarGiris = true; }
  return gitA.call(this, b, b === 'ayarlar' ? a || altSecili('ayarlar') : a, ...r); };  // always a full address: #ayarlar/genel, never bare #ayarlar
function ayarGeri(){ if(ayarGiris){ ayarGiris = false; return history.back(); } git('bugun'); }
document.addEventListener('click', e => { if(e.target.closest('[data-aygeri]')) ayarGeri(); });
addEventListener('keydown', e => { if(e.key !== 'Escape' || !ayarda(sekme) || e.defaultPrevented) return;
  if(/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || document.querySelector('.ekle-pen.acik, .sabit-menu, #sihirbaz.acik, .hu-kart, .cekmece.acik') || (document.getElementById('kpalet') && !document.getElementById('kpalet').hidden)) return;
  ayarGeri(); });
// the update's stage while the detached updater works (yerel/update.py writes durum.json)
const ASAMA_IS = ['basliyor', 'yedek', 'indiriliyor', 'degistiriliyor', 'geri_donuluyor'];
function asamaYazi(du){ const a = du && du.asama, m = a && T('sd_asama')[a]; return m ? `<p class="${a === 'hata' || a === 'geri_donuldu' ? 'uyari-kutu' : 'soluk'}" role="status">${esc(m)}</p>` : ''; }
async function guncelIzle(){ let n = 0; do { await new Promise(r => setTimeout(r, 2000)); try{ guncel = await (await fetch('/api/v2/update')).json(); }catch(_){ /* the desk restarts during the swap */ }
  if(document.getElementById('ayar-pen') && ayBolum === 'guncel') ayarAc('guncel'); } while(++n < 300 && guncel && ASAMA_IS.includes((guncel.durum || {}).asama)); }
// once after opening: a new version announces itself, the person does not have to go looking
async function guncelBak(){ let g = null; try{ const r = await fetch('/api/v2/update'); g = r.ok ? await r.json() : {hata:r.status}; }catch(_){ g = {hata:'ag'}; }
  if(g.yeni){ guncel = g; tostAc(T('sd_yeniTost', g.yeni), T('sd_bak'), () => ayarAc('guncel')); }
  else if(g.hata){ guncel = null; setTimeout(guncelBak, 10 * 60000); } }  // could not check: the Updates page says so and this tries again (sd_kanalHata)
setTimeout(guncelBak, 8000);
/* Settings › Your data: the folder the data lives in; show it, move the desk to another one (the old folder stays as it
   is), or import another folder (the existing import, /api/v2/account/folder). Local install only (yerel/veri_klasoru.py). */
const vkHtml = () => `<div class="panel" data-rota="veri-klasoru" style="margin-bottom:14px"><div class="b-kucuk">${T('vk_bas')}</div>
  <p class="soluk" style="font-size:var(--t-3);margin:4px 0 8px">${T('vk_alt')}</p><code data-rota="veri-yol" style="display:block;font-family:var(--mono);font-size:var(--t-3);overflow-wrap:anywhere">${esc(vk.klasor || '…')}</code>
  ${vk.esitleme && window.esitlemeNotu ? `<p class="soluk" data-rota="esitleme-not" style="font-size:var(--t-3);margin:6px 0 0">${esc(esitlemeNotu(vk.esitleme))}</p>` : ''}
  ${vk.projects_root ? `<p style="font-size:var(--t-3);margin:8px 0 0" data-vkprojeler>${T('vk_projects')} <code style="overflow-wrap:anywhere">${esc(vk.projects_root)}</code> <button class="dug ikinci kucuk" data-vk="projeler">${T('vk_degistir')}</button></p>` : ''}
  <div class="dugmeler"><button class="dug ikinci kucuk" data-vk="ac">${T('vk_ac')}</button><button class="dug ikinci kucuk" data-vk="degistir" aria-expanded="${vkMod === 'degistir'}">${T('vk_degistir')}</button><button class="dug ikinci kucuk" data-vk="aktar" aria-expanded="${vkMod === 'aktar'}">${T('vk_aktar')}</button></div>
  ${vkMod ? `<p class="soluk" style="font-size:var(--t-3);margin:8px 0">${T(vkMod === 'aktar' ? 'vk_aktarA' : 'vk_degistirA')}</p>
  <div class="mini-form"><input id="ay-vk-yol" aria-label="${esc(T('vk_yol'))}" placeholder="${esc(T('vk_yol'))}" style="font-family:var(--mono);flex:1;min-width:0"><button class="dug ikinci kucuk" data-vk="gozat">${T('vk_gozat')}</button></div>
  ${vkMod === 'aktar' ? `<fieldset style="border:0;padding:0;margin:8px 0 0" data-rota="vk-secim"><legend class="etiket">${T('vk_ne')}</legend><label style="display:block"><input type="checkbox" checked disabled> ${T('vk_pano')}</label>${['radar','notlar','raporlar'].map(k => `<label style="display:block"><input type="checkbox" name="vk-secim" value="${k}"> ${T('vk_' + k)}</label>`).join('')}</fieldset>` : ''}
  <div class="dugmeler"><button class="dug kucuk" data-vk="tamam">${T(vkMod === 'aktar' ? 'vk_aktarDug' : 'vk_gec')}</button></div>` : ''}
  <div class="etiket" id="ay-vk-durum" aria-live="polite" style="text-transform:none;letter-spacing:0;margin-top:6px"></div></div>`;
async function vkIs(k, b){
  const durum = m => { const x = document.getElementById('ay-vk-durum'); if(x) x.textContent = m; };
  const kutu = () => document.getElementById('ay-vk-yol'), yol = () => ((kutu() || {}).value || '').trim();
  const sorun = r => r && r.ok === false && r.sorun ? (durum((T('vk_s') || {})[r.sorun] || r.sorun), true) : false;
  try{
    if(k === 'degistir' || k === 'aktar'){ vkMod = vkMod === k ? '' : k; await ayarAc(); if(kutu()) kutu().focus(); return; }
    if(k === 'ac'){ const r = await post(VK, {islem:'ac'}); return r.ok ? tost(T('vk_acildi')) : durum(T('vk_acilmadi')); }
    if(k === 'gozat'){ b.disabled = true; const r = await post(VK, {islem:'gozat', baslangic:yol()}); b.disabled = false;
      if(r.klasor && kutu()){ kutu().value = r.klasor; durum(''); } else durum(T('vk_secilmedi')); return; }
    if(k === 'projeler'){ b.disabled = true; const r = await post(VK, {islem:'gozat', baslangic:vk.projects_root || ''}); b.disabled = false;  // owner 29 Oct: new projects' folder
      if(!r.klasor) return durum(T('vk_secilmedi'));
      const s = await post(VK, {islem:'projects_root', klasor:r.klasor}); if(sorun(s)) return; vk.projects_root = s.projects_root; return ayarAc(); }
    if(k !== 'tamam') return;
    const y = yol(); if(!y) return durum(T('vk_s').bos_yol);
    if(vkMod === 'aktar'){ if(!confirm(T('vk_aktarSor', y))) return; b.disabled = true; durum(T('vk_okunuyor'));
      const secim = [...document.querySelectorAll('[name=vk-secim]:checked')].map(x => x.value);  // #427: desk work always, the rest when ticked
      const r = await post('/api/v2/account/folder', {kok:y, secim}); b.disabled = false; durum(T('vk_aktarildi', r.dosya)); if(typeof tazele === 'function') tazele(true); return; }
    durum('');  // bug hunt D2: an earlier path's problem does not stay under this one
    const r = await post(VK, {islem:'denetle', klasor:y}); if(sorun(r)) return;
    const not = r.esitleme && window.esitlemeNotu ? '\n\n' + esitlemeNotu(r.esitleme) : '';  // #338: said at the choice
    if(!confirm(T(r.durum === 'alan' ? 'vk_sorAlan' : 'vk_sorBos', r.klasor, vk.klasor) + not)) return;
    b.disabled = true; durum(T('vk_geciliyor'));
    const r2 = await post(VK, {islem:'degistir', klasor:r.klasor}); if(sorun(r2)){ b.disabled = false; return; }
    location.href = r2.url;  // the desk on the new folder; this one stops a moment later
  }catch(err){ if(b) b.disabled = false; durum(err.message || T('hata')); }
}
// one privacy page: every sentence about where data goes links here
document.addEventListener('click', e => { if(e.target.closest('[data-gizlilik]')){ e.preventDefault(); ayarAc('gizlilik'); } });
document.addEventListener('click', async e => {
  const pen = e.target.closest('#ayar-pen'); if(!pen) return; const b = e.target.closest('button'); if(!b) return;
  const d = b.dataset;
  if(d.aybolum) return ayarAc(d.aybolum);
  if(d.aydil){ const x = document.querySelector(`#dil [data-dil="${d.aydil}"]`); if(x) x.click(); return setTimeout(() => ayarAc(), 50); }
  if(d.aygorunum){ const x = document.querySelector(`#gorunum [data-gorunum="${d.aygorunum}"]`); if(x) x.click(); return ayarAc(); }
  if(d.aykontrol){ guncel = null; return ayarAc('guncel'); }
  if(d.ayguncelle){ b.disabled = true; try{ await post('/api/v2/update', {}); guncel = {...guncel, durum:{asama:'basliyor'}}; ayarAc('guncel'); guncelIzle(); }catch(err){ b.disabled = false; tost(err.message || T('hata')); } return; }  // one click: the button goes while the update runs
  if(d.vk) return vkIs(d.vk, b);
  if(d.ayornek) return window.ornekAc();
  if(d.aysil){ pen.classList.remove('acik'); return window.hesapSil && window.hesapSil(); }
  if(d.aygit){ pen.classList.remove('acik'); if(d.aygit === '!sihirbaz') return sihirbazAc(); if(d.aygit === '!kisayol') return window.kisayolAc(); if(d.aygit === '!masaustu'){ location.href = 'https://masaustu.ellipix.invalid/bilesenler'; return; } /* the desktop app catches this address */ const [s_, a_] = d.aygit.split('|'); return git(s_, a_ || undefined); }
});
document.addEventListener('change', async e => {
  if(e.target.id === 'ay-izin'){ try{ await post('/api/v2/my-rules', {islem:'profil', id:e.target.value}); kural = null; tost(T('kaydedildi')); }catch(err){ tost(err.message || T('hata')); } }
  if(e.target.id === 'ay-hareket'){ yerel.koy('rota-hareket-az', e.target.checked ? '1' : '0'); document.documentElement.classList.toggle('hareket-az', e.target.checked); }
});
// (Tur 3 PR 5: the menu's "Settings" no longer opens a window; the core opens the #ayarlar page like every item)

/* ---- profile menu (pattern 18): usage, Settings, How I know you, Support, Sign out ---- */
function profilCiz(){
  if(!pMenu || pMenu.querySelector('.profil-ust')) return;
  const tl = Number(((V||{}).butce||{}).bugun_tl || 0);
  pMenu.insertAdjacentHTML('afterbegin', `<button role="menuitem" data-pm="ayar">${T('b_ayarlar')}</button>${BOLUM.tanima ? `<button role="menuitem" data-pm="tanima">${T('sd_tanima')}</button>` : ''}<button role="menuitem" data-pm="bag">${T('sd_bag')}</button><button role="menuitem" data-pm="destek">${T('sd_destek')}</button>${BOLUM.hesap ? `<button role="menuitem" data-pm="cikis">${T('sd_cikis')}</button>` : ''}`);
}
if(pMenu) pMenu.addEventListener('click', e => { const b = e.target.closest('[data-pm]'); if(!b) return; pMenu.hidden = true; const k = b.dataset.pm;
  if(k === 'ayar') return ayarAc('genel'); if(k === 'tanima') return git('tanima'); if(k === 'bag') return baglantiAc(); if(k === 'destek') return document.getElementById('fikir-ac').click(); if(k === 'cikis') return git('hesap'); });
if(pDug) pDug.addEventListener('click', () => { const u = pMenu.querySelector('.profil-ust'); if(u){ pMenu.querySelectorAll('.profil-ust,[data-pm],[data-pm-ayar]').forEach(x => x.remove()); } profilCiz(); }, true);

/* ---- delight, small and switchable: characters appear on empty states and while loading; a finished job with proof
   gets a short celebration; characters blink. Off with "Moments of delight" in Settings or prefers-reduced-motion. ---- */
const hareketAz = () => yerel.al('rota-hareket-az') === '1';
document.documentElement.classList.toggle('hareket-az', hareketAz());
function karakterSus(kok){
  (kok || document).querySelectorAll('.bos:not([data-karakter]), .calisma-bos:not([data-karakter])').forEach((b, i) => {
    b.dataset.karakter = '1'; if(!window.karakter) return; b.insertAdjacentHTML('afterbegin', `<span class="bos-k" aria-hidden="true">${window.karakter(['asistan','arastirmaci','yazar','kurgucu'][i % 4], 36, /açılıyor|opening|yükleniyor|loading/i.test(b.textContent) ? 'calisiyor' : '')}</span>`); });
}
new MutationObserver(() => { clearTimeout(karakterSus.z); karakterSus.z = setTimeout(() => karakterSus(), 60); }).observe(document.body, {childList:true, subtree:true});
let kanitSay = null;
function kutlaKontrol(){
  const n = (V && V.projeler || []).reduce((t, p) => t + (p.adimlar||[]).filter(a => a.yapildi && a.kanit).length, 0);
  kanitSay = n;
}
function kutla(){
  const d = document.createElement('div'); d.className = 'kutlama'; d.setAttribute('aria-hidden', 'true');
  d.innerHTML = window.karakter ? window.karakter('kurgucu', 56) + `<span>${T('m_kanitli')}</span>` + Array.from({length:14}, (_, i) => `<i style="--a:${i * 26}deg;--r:var(--p-${i % 6 + 1})"></i>`).join('') : '';
  document.body.appendChild(d); setTimeout(() => d.remove(), 1600);
}
window.kutla = kutla;

/* ---- trust sentence under every inline approval list (Today decisions) ---- */
// #367: a suggestion in the language the screen reads now (the server sends both; an untranslated one keeps its words)
const oneriDili = () => ((typeof V !== 'undefined' && V && V.oneriler) || []).forEach(o => { const m = o && o.metin, x = m && (m[A.dil] || m[o.dil]); if(x) Object.assign(o, x); });
const ciz0 = window.ciz;
window.ciz = async function(){ oneriDili(); document.documentElement.dataset.sekme = sekme; try{ document.documentElement.dataset.alt = altSecili(sekme) || ''; }catch(_){ document.documentElement.dataset.alt = ''; }
  const r = await ciz0.apply(this, arguments); kutlaKontrol();
  const k = document.getElementById('icerik');
  // Library: documents and the sound library are one tree page; each links to the other
  if(['ses','belgeler'].includes(sekme) && k && !k.querySelector('[data-kutuphane]')){ const o = sekme === 'ses' ? 'belgeler' : 'ses', bas = k.querySelector('.bolum-bas');
    if(BOLUM[o] && bas) bas.insertAdjacentHTML('beforeend', `<div class="bolum-sag"><button class="metin-dug" data-git="${o}" data-kutuphane="1">${esc(T('b_' + o))} →</button></div>`); }
  if(sekme === 'bugun' && k && !k.querySelector('.guven')){ const L = k.querySelector('[data-hizlitur], .karar-liste, .karar-kart'); const kap = L && (L.closest('.karar-liste') || L.closest('.panel') || L.parentElement); if(kap) kap.insertAdjacentHTML('afterend', GUVEN()); }
  return r; };
vurguUygula(A && A.vurgu);
const yukle0 = window.yukle;
window.yukle = async function(){ const r = await yukle0.apply(this, arguments); vurguUygula(A.vurgu); return r; };

/* ---- the canvas room's own Share and Assistant buttons (its header is the top bar while it is open) ---- */
document.addEventListener('click', async e => { const b = e.target.closest('#tvPaylas, #tvAsistan'); if(!b) return;
  if(b.id === 'tvAsistan') return asistanPanel();
  try{ await navigator.clipboard.writeText(location.href); tost(T('t_paylasildi')); }catch(_){ tost(location.href); } });

/* ---- the person's own mascot: avatar maker (Settings › Profile, and optionally on the first run) ----
   Parts: shape, hair/accessory, expression, colour, skin; "Random"; an optional photo shown in the same ring.
   Saved to the local profile (/api/v2/settings "profil") and in this browser, so the sample copy keeps it too. */
const PROFIL_ANAHTAR = 'rota-profil';
function profilAl(){ let p = (A && A.profil) || null; if(!p){ try{ p = JSON.parse(yerel.al(PROFIL_ANAHTAR) || 'null'); }catch(_){ p = null; } } return p || {}; }
async function profilKaydet(p){ yerel.koy(PROFIL_ANAHTAR, JSON.stringify(p)); A = {...A, profil:p};
  try{ const r = await post('/api/v2/settings', {profil:p}); A = {...A, ...(r.ayar || {}), dil:A.dil}; }catch(_){ /* this browser keeps it */ }
  window.menuCiz(); }
window.profilAl = profilAl;
let avTaslak = null;
const AV_AD = {tr:{sekil:'Şekil', sac:'Saç ya da aksesuar', ifade:'İfade', renk:'Renk ve ten', yuvarlak:'Yuvarlak', yumusak:'Yumuşak kare', oval:'Oval', genis:'Geniş', kisa:'Kısa', dalgali:'Dalgalı', topuz:'Topuz', kulaklik:'Kulaklık', bere:'Bere', gozluk:'Gözlük', gulumse:'Gülümse', kahkaha:'Kahkaha', kirp:'Göz kırp', sakin:'Sakin', bas:'Avatarını oluştur', alt:'Ekip arkadaşların seni bu maskotla görür: kartlarda, imleçte, onay izinde.', foto:'Fotoğraf yükle', fotoA:'İsteğe bağlı · aynı halkanın içinde durur', fotoSil:'Fotoğrafı kaldır', rastgele:'Rastgele', kaydet:'Kaydet', ad:'Adın', rol:'İş rolün', rolA:'Ekip arkadaşların seni bu rolle görür. Listede yoksa ekle; ekibin listesine girer.', rolEkle:'Rol ekle', rolPh:'Yeni rol (ör. Kurgu sorumlusu)', rolYok:'Rol yok'},
  en:{sekil:'Shape', sac:'Hair or accessory', ifade:'Expression', renk:'Colour and skin', yuvarlak:'Round', yumusak:'Soft square', oval:'Oval', genis:'Wide', kisa:'Short', dalgali:'Wavy', topuz:'Bun', kulaklik:'Headphones', bere:'Beanie', gozluk:'Glasses', gulumse:'Smile', kahkaha:'Laugh', kirp:'Wink', sakin:'Calm', bas:'Make your avatar', alt:'Your teammates see you as this mascot: on cards, on the cursor, on the approval trail.', foto:'Upload a photo', fotoA:'Optional · sits in the same ring', fotoSil:'Remove the photo', rastgele:'Random', kaydet:'Save', ad:'Your name', rol:'Your work role', rolA:'Your teammates see you with this role. Not in the list? Add it; it joins the team list.', rolEkle:'Add role', rolPh:'New role (e.g. Edit lead)', rolYok:'No role'}};
const av = k => (AV_AD[A.dil === 'en' ? 'en' : 'tr'])[k] || k;
function avatarHtml(){
  const P = window.AVATAR_PARCA, p = avTaslak, ad = p.ad || T('sen'), g = {...window.varsayilanGorunum(ad), ...(p.avatar || {})};
  const kisi = o => ({ad, avatar:{...g, ...o}});
  const sec = parca => `<h3>${av(parca)}</h3><div class="av-satir">${P[parca].map(v => `<button class="av-secenek" type="button" data-avparca="${parca}" data-avdeger="${v}" aria-pressed="${g[parca] === v}">${window.avatar(kisi({[parca]:v}), 44)}<span>${av(v)}</span></button>`).join('')}</div>`;
  return `<div class="av-ol" data-rota="avatar-olusturucu"><div class="av-onizle">${window.avatar({...kisi({}), foto:p.foto}, 132, {cevrimici:true, rol:p.rol, dil:A.dil})}
      <input id="av-ad" value="${esc(p.ad || '')}" placeholder="${esc(av('ad'))}" maxlength="40" style="text-align:center">
      <p class="soluk">${av('alt')}</p>
      <label class="av-foto"><b>${av('foto')}</b><span class="soluk">${av('fotoA')}</span><input type="file" id="av-foto" accept="image/png,image/jpeg,image/webp" hidden></label>
      ${p.foto ? `<button class="metin-dug" type="button" data-avfotosil="1">${av('fotoSil')}</button>` : ''}</div>
    <div class="av-sec">${rolSec(p)}${sec('sekil')}${sec('sac')}${sec('ifade')}<h3>${av('renk')}</h3><div class="av-satir">${P.renk.map(r => `<button class="av-renk" type="button" data-avparca="renk" data-avdeger="${r}" aria-pressed="${g.renk === r}" style="--r:var(--${r})" aria-label="${r}"></button>`).join('')}
      <span style="width:12px"></span>${P.ten.map(t => `<button class="av-renk" type="button" data-avparca="ten" data-avdeger="${t}" aria-pressed="${g.ten === t}" style="--r:${['#F7D7BE','#EDBB95','#D19A70','#A06A45','#6E4630'][t]}" aria-label="ten ${t + 1}"></button>`).join('')}</div></div></div>
    <div class="av-alt"><button class="dug ikinci kucuk" type="button" data-avrastgele="1">🎲 ${av('rastgele')}</button><button class="dug kucuk" type="button" data-avkaydet="1" id="ekle-kaydet">${av('kaydet')}</button></div>`;
}
// #302: work role = the ready list + the roles the admin added (ayarlar is_rolleri); none is a choice too
function rolSec(p){
  const ozel = (A && A.is_rolleri) || [], L = ['', ...(window.HAZIR_ROL || []), ...ozel];
  return `<h3 id="av-rol-bas">${av('rol')}</h3><p class="soluk" style="margin:0 0 6px">${av('rolA')}</p><div class="av-satir" role="radiogroup" aria-labelledby="av-rol-bas">${L.map(r => `<button class="cip kucuk" type="button" role="radio" data-avrol="${esc(r)}" aria-checked="${(p.rol || '') === r}">${esc(r ? window.kisiRol(r, A.dil) : av('rolYok'))}</button>`).join('')}</div>
    <div class="mini-form" style="margin-top:6px"><input id="av-rol-yeni" maxlength="40" placeholder="${esc(av('rolPh'))}" aria-label="${esc(av('rolPh'))}"><button class="dug ikinci kucuk" type="button" data-avrolekle="1">${av('rolEkle')}</button></div>`;
}
function avatarCiz(){ const k = document.querySelector('[data-avkok]'); if(k) k.innerHTML = avatarHtml(); }
// a photo is resized to 160 px in the browser before it is kept (small, square, no file leaves the computer)
function fotoKucult(f){ return new Promise((ok, no) => { if(!f || !/^image\/(png|jpeg|webp)$/.test(f.type)) return no(new Error(T('sd_yalnizResim')));
  const r = new FileReader(); r.onerror = no; r.onload = () => { const im = new Image(); im.onerror = no; im.onload = () => { const c = document.createElement('canvas'), n = 160, s = Math.min(im.width, im.height);
    c.width = c.height = n; c.getContext('2d').drawImage(im, (im.width - s) / 2, (im.height - s) / 2, s, s, 0, 0, n, n); ok(c.toDataURL('image/jpeg', .85)); }; im.src = r.result; }; r.readAsDataURL(f); }); }
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-avparca],[data-avrastgele],[data-avkaydet],[data-avfotosil],[data-avrol],[data-avrolekle]'); if(!b || !avTaslak) return;
  const P = window.AVATAR_PARCA, g = {...window.varsayilanGorunum(avTaslak.ad || T('sen')), ...(avTaslak.avatar || {})};
  if(b.dataset.avparca){ const v = b.dataset.avparca === 'ten' ? +b.dataset.avdeger : b.dataset.avdeger; avTaslak.avatar = {...g, [b.dataset.avparca]: v}; return avatarCiz(); }
  if(b.dataset.avrastgele){ const r = L => L[Math.floor(Math.random() * L.length)]; avTaslak.avatar = Object.fromEntries(Object.keys(P).map(k => [k, r(P[k])])); return avatarCiz(); }
  if(b.dataset.avfotosil){ delete avTaslak.foto; return avatarCiz(); }
  if(b.dataset.avrol !== undefined){ avTaslak.rol = b.dataset.avrol; return avatarCiz(); }
  if(b.dataset.avrolekle){ const yeni = ((document.getElementById('av-rol-yeni') || {}).value || '').trim().slice(0, 40); if(!yeni) return;
    try{ const r = await post('/api/v2/settings', {is_rolleri:[...((A && A.is_rolleri) || []), yeni]}); A = {...A, is_rolleri:(r.ayar || {}).is_rolleri || []}; avTaslak.rol = yeni; avatarCiz(); }catch(err){ tost(err.message || T('hata')); } return; }
  if(b.dataset.avkaydet){ avTaslak.avatar = g; await profilKaydet({...avTaslak}); tost(T('kaydedildi')); const pen = b.closest('.ekle-pen'); if(pen) pen.classList.remove('acik'); }
});
document.addEventListener('input', e => { if(e.target.id === 'av-ad' && avTaslak) avTaslak.ad = e.target.value.trim(); });
document.addEventListener('change', async e => { const b = e.target.closest && e.target.closest('[data-bayrak]'); if(!b) return;
  try{ window.bayrakVeri = await post('/api/v2/flags', {ad: b.dataset.bayrak, acik: b.checked}); ayarAc('deneysel'); }catch(err){ b.checked = !b.checked; tost(err.message || T('hata')); } });
document.addEventListener('change', async e => { if(e.target.id !== 'av-foto' || !avTaslak) return; try{ avTaslak.foto = await fotoKucult(e.target.files[0]); avatarCiz(); }catch(err){ tost(err.message || T('hata')); } });
function avatarOlustur(){ avTaslak = JSON.parse(JSON.stringify(profilAl())); pencereAc('avatar-pen', `<div class="ekle-bas"><b>${av('bas')}</b><button class="metin-dug" data-penkapat="1" aria-label="${esc(T('kapat'))}">✕</button></div><div data-avkok="1">${avatarHtml()}</div>`, av('bas')); }
window.avatarOlustur = avatarOlustur;
document.addEventListener('click', e => { if(e.target.closest('[data-ilkavatar]')) avatarOlustur(); });
// while a canvas is open the menu folds to its icons (the canvas needs the width; the five items stay one click away)
new MutationObserver(() => { const a = document.body.classList.contains('tv-tam'); if((document.documentElement.dataset.oda === 'tuval') !== a){ if(a) document.documentElement.dataset.oda = 'tuval'; else delete document.documentElement.dataset.oda; } }).observe(document.body, {attributes:true, attributeFilter:['class']});
document.addEventListener('click', e => { const b = e.target.closest('[data-izleproje]'); if(b) window.tuvalAc(b.dataset.izleproje); });
// bug hunt #8: in the canvas room the first click on the icon rail opens the menu over the canvas (the canvas stays);
// only picking an item goes there. Outside click or Esc folds it back.
// 28 Oct: the rail no longer folds in the canvas room (Tur 23), so no click on it is taken as 'open the rail' any more
})();
