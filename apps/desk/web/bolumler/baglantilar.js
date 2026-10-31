/* Ellipix · CONNECTIONS (Tur 2a step 6, Tur 2b step 13, BAGLANTI-MIMARISI §b.1-§b.9): one page for everything Ellipix
   works with. Agents: the agent apps on this computer (ajan-bagla.js in page mode: four states, connect, test, undo,
   what it may do, recent work), the free models on this computer and the cloud models with your own key (DeepSeek
   with where its data is processed). Files: the folder on this computer and Google Drive (Tur 4) work; OneDrive, Dropbox are "Coming soon".
   Apps: Telegram opens its own settings; Google Calendar (#99) connects; Instagram and LinkedIn are connection
   cards (#286, LinkedIn never scanned); the rest are "Coming soon" (no Slack, decision #352). No dead button: a card
   that cannot do anything yet says so in one sentence and has no button. */
sozlukEkle({
tr:{ b_baglantilar:'Bağlantılar', n_baglantilar:'Ellipix\'in birlikte çalıştığı her şey burada. Büyük ya da geri dönüşü olmayan bir şeyi sana sormadan yapmaz.',
  bl_ajanlar:'Ajanlar', bl_masa:'Ajan masası', bl_dosyalar:'Dosyalar', bl_uygulamalar:'Uygulamalar', bl_yakinda:'Yakında',
  bl_g_ide:'Bilgisayarındaki araçlar', bl_ideNe:'Claude Code, Codex, Cursor gibi araçlar bilgisayarında çalışır ama modelleri bulutta: verdiğin iş o şirketin sunucusuna gider. Gizli işler bunlara gitmez.', bl_g_yerel:'Bilgisayarındaki modeller', bl_g_bulut:'Bulut modeller (kendi anahtarınla)',
  bl_yerelNe:'Ollama, LM Studio gibi ücretsiz modeller. Verin bilgisayarından çıkmaz; gizli işler yalnız bunlarda çalışır. Adı -cloud ile biten modeller (ör. gpt-oss:120b-cloud) ve ücretsiz model aracısı buluta gider, gizli işe kullanılmaz.', bl_yerelEkle:'Yerel model ekle',
  bl_y_adres:'Modelin adresi', bl_y_getir:'Modelleri getir', bl_y_getiriyor:'Soruyorum…', bl_y_yok:'Bu adreste cevap veren model yok. Uygulama açık mı?', bl_y_model:'Model', bl_y_ad:'Ad',
  bl_y_asistan:'Asistan bunu kullansın', bl_y_burada:'Bu model gerçekten bilgisayarımda çalışıyor (gizli işler de buna gidebilir)', bl_y_radar:'Radar özetini bu yazsın', bl_y_kaydet:'Kaydet', bl_y_kayitli:'Kaydedildi. Adres bilgisayarının anahtar zincirinde.',
  bl_y_ne:'Yalnız model listesini sorar: hiçbir şey üretmez, adres kaydedilmez.', bl_y_dis:'Bu adres bu bilgisayar değil: gizli işler burada çalışmaz, yalnız bu bilgisayardaki modelde.',
  bl_y_kasa:'Adres kasada', bl_y_kasaYok:'Bu bilgisayarda anahtar zinciri yok: adres kaydedilmedi.',
  bl_bulutNe:'Anahtarın yalnız bu bilgisayarın şifre kasasında durur, ekrana bir daha dönmez. Deneme ücretsizdir: yalnız model listesine bakar.',
  bl_m:{deepseek:'Ucuz ve güçlü bir model. Asistan, Radar ve plan işlerinde kullanılabilir.', google:'Google\'ın modelleri (Gemini). Uzun metin ve görsellerde iyi.', openrouter:'Tek anahtarla birçok şirketin modeli, DeepSeek dahil.', openai:'OpenAI\'nin modelleri (GPT).', anthropic:'Anthropic\'in modelleri (Claude).'},
  bl_dsYer:'Verin nerede işlenir: DeepSeek\'in kendi hizmeti verileri Çin\'deki sunucularda işler. Gizli işlerde ve hassas projelerde kullanılmaz. Aynı modeli OpenRouter üzerinden de seçebilirsin.',
  bl_anahtarEkle:'Anahtarını ekle', bl_anahtar:'Anahtar', bl_kayitli:'Anahtar: kayıtlı', bl_degistir:'Değiştir', bl_dene:'Dene', bl_vazgec:'Vazgeç', bl_deniyor:'Deniyorum…', bl_calisiyor:'Çalışıyor ✓',
  bl_nasil:'Anahtar nasıl alınır?', bl_nasilMetin:'Sağlayıcının sitesinde hesabına gir, "API keys" bölümünden yeni bir anahtar oluştur, kopyala ve buraya yapıştır.',
  bl_h_yanlis:'Bu anahtar kabul edilmedi. Doğru kopyaladığından emin ol.', bl_h_ag:n=>`${n} hizmetine ulaşamadım. İnternetini kontrol edip tekrar dene.`, bl_h_kota:n=>`${n} hesabın şu an cevap vermiyor (kota ya da bakiye). Hesabına bak.`,
  bl_h_kasa:'Bu bilgisayarda güvenli şifre kasası bulamadım, o yüzden anahtarı kaydetmedim.', bl_h_diger:'Olmadı. Biraz sonra tekrar dene.',
  bl_klasor:'Bilgisayardaki klasör', bl_klasorNe:'İşlerinin durduğu klasör. Ellipix onu yalnız okur, dosyalarını bulur; sen istemeden hiçbir şeyi değiştirmez.', bl_klasorSecili:'Seçili klasör:', bl_klasorYok:'Henüz klasör seçilmedi.',
  bl_klasorYer:'Klasörün tam yolu', bl_klasorGozat:'Klasör seç', bl_klasorKullan:'Bu klasörü kullan', bl_klasorOneri:'Bulduklarım:', bl_klasorTamam:n=>`Klasör seçildi. ${n} dosya bulundu.`, bl_klasorUyari:{indirilenler:'İndirilenler klasörünü seçme: oraya internetten gelen dosyalar düşer ve ajan onları talimat sanabilir. Bunun yerine işe ayrı bir klasör aç.', ev:'Bütün kullanıcı klasörünü seçme: ajan her şeyine erişir. Bunun yerine işe ayrı bir klasör aç.', genis:'Bu klasörde birçok proje var. Tek bir projenin klasörünü seç ya da işe ayrı bir klasör aç.', dolu:'Bu klasörde başka işler var. Ajan buradaki dosyaları okuyup değiştirebilir. Yine de kullanılsın mı?'}, bl_klasorYeni:'Önerdiğim yeni klasör:',
  bl_drive:'Google Drive', bl_onedrive:'OneDrive', bl_dropbox:'Dropbox', bl_bulutDosya:'Bu klasörlerdeki dosyalarını bulup işine ekler. Seçtiğin dosyalar dışında hiçbir şeye bakmaz.',
  bl_telegram:'Telegram', bl_telegramNe:'Yalnız acil işler ve senin istediğin bildirimler telefonuna gelir. Telefondan iş de gönderebilirsin.', bl_telegramAc:'Telegram ayarları',
  bl_eposta:'E-postayla iş gönder', bl_epostaNe:'Bir e-posta at, iş olarak Gelen kutuna düşsün.', bl_takvim:'Takvim', bl_takvimNe:'Bitiş tarihleri takvimine gelsin.',
  bl_webhook:'Form ve webhook', bl_webhookNe:'Bir formdan ya da başka bir uygulamadan gelen istek iş olsun.', bl_onizleme:'Canlı önizleme', bl_onizlemeNe:'Yapılan işin önizlemesini tek bağlantıyla paylaş.',
  bl_gtakvim:'Google Takvim', bl_gtakvimNe:'Yalnız boş/dolu saatlerine bakar (etkinlik adlarını görmez) ve yalnız ayrı bir "Ellipix" takvimine yazar. Her blok önce Bugün\'de tek bir onay kartı olur; sen onaylamadan hiçbir şey yazılmaz, hiçbir etkinlik kendiliğinden taşınmaz.',
  bl_gt_kurNe:'Google Takvim, Google Drive ile aynı Google kurulumunu kullanır. Kurulum yapılınca burada "Bağla" düğmesi çıkar.', bl_gt_bagla:'Google Takvim\'i bağla', bl_gt_bekle:'Google\'da onay bekleniyor. Açılan sekmede izin ver.',
  bl_gt_kaldir:'Bağlantıyı kaldır', bl_gt_kalkti:'Bağlantı kaldırıldı.', bl_gt_bloklar:'Son bloklar', bl_gt_d:{golge:'onayını bekliyor', yazildi:'Ellipix takvimine yazıldı', cakisti:'o saat doldu; yeni saat soruldu', reddedildi:'reddettin'},
  bl_instagram:'Instagram', bl_instagramNe:'Bugün: Instagram\'dan indirdiğin verini (JSON) projeye bırakırsan gönderilerin ve sayıların okunur. Hesabı doğrudan bağlama (Meta\'nın resmi yolu, profesyonel hesap) yakında.',
  bl_ig_nasil:'Veri indirmeyi nasıl alırım?', bl_ig_adim:['Instagram › Ayarlar › Hesaplar Merkezi › Bilgilerin ve izinlerin › Bilgilerini indir.', 'Biçim olarak JSON\'u seç (HTML değil).', 'Gelen dosyayı projenin Dosyalar bölümüne bırak.'],
  bl_linkedin:'LinkedIn', bl_linkedinNe:'Yalnız bağlantı kartı: LinkedIn\'i buradan açarsın. Ellipix LinkedIn\'den hiçbir veri toplamaz, taramaz, senin adına bir şey göndermez.', bl_li_ac:'LinkedIn\'i aç',
  bl_kapali:'Bu kopyada bağlantılar kapalı: yalnız kendi bilgisayarındaki Ellipix\'te çalışır.',
  bl_kurulumGerek:'Kurulum gerekiyor', bl_bagli:'Bağlı', bl_d_kurNe:'Google Drive\'ı bağlamak için önce Google\'dan kendi uygulama kimliğini alman gerekiyor. Bir kez yapılır.',
  bl_d_adimlar:'Nasıl yapılır?', bl_d_adim:['console.cloud.google.com adresinde yeni bir proje oluştur.', '"Google Drive API" ve "Google Picker API" hizmetlerini aç.', '"OAuth izin ekranı"nı kur: türü "Harici" seç, izin olarak yalnız "drive.file" ekle, kendi e-postanı test kullanıcısı yap.', '"Kimlik bilgileri" bölümünde "OAuth istemci kimliği" oluştur, türü "Masaüstü uygulaması" olsun. İstemci kimliğini ve istemci sırrını kopyala.', 'Aynı bölümde bir "API anahtarı" oluştur ve yalnız Google Picker API ile sınırla.', 'Proje ayarlarından proje numarasını al (yalnız rakam).', 'Dördünü aşağıya yapıştır ve kaydet.'],
  bl_d_kimlik:'İstemci kimliği', bl_d_sir:'İstemci sırrı', bl_d_api:'API anahtarı', bl_d_no:'Proje numarası', bl_d_kaydet:'Kaydet', bl_d_kayitli:'Kaydedildi.',
  bl_d_bagla:'Google Drive\'ı bağla', bl_d_bekle:'Google\'da onay bekleniyor. Açılan sekmede izin ver.', bl_d_hesap:h=>`Bağlı hesap: ${h}`,
  bl_d_proje:'Hangi projeye?', bl_d_projeYok:'Önce bir proje oluştur, dosyalar ona eklenir.', bl_d_sec:'Dosya seç', bl_d_kaldir:'Bağlantıyı kaldır',
  bl_d_eklendi:n=>`${n} dosya projeye bilgi kaynağı olarak eklendi. Tuvalde girdi kartı olarak duruyor.`, bl_d_son:'Son eklenenler',
  bl_d_kalkti:'Bağlantı kaldırıldı. Google\'daki erişim de kapatıldı.', bl_d_kalktiYarim:'Bağlantı bu bilgisayardan kaldırıldı ama Google\'a ulaşamadım. Google hesabında "Üçüncü taraf erişimi" bölümünden Ellipix\'i da kaldır.',
  bl_d_ekipSahip:'Ekipte kullanılan Drive: ekip sahibininki.', bl_d_ekipUye:'Ekipte kullanılan Drive: ekibin seçtiği üyeninki.',
  bl_d_ileri:'Kendi Google kimliğimi kullan (ileri seçenek)', bl_d_kendiAc:'Kendi kimliğimle bağlan', bl_d_kendiKapa:'Hazır bağlantıyı kullan',
  bl_d_kendiNe:'Kendi Google Cloud projen varsa onunla bağlanabilirsin. Çoğu kişinin buna ihtiyacı yok.',
  bl_x_bas:'Üretim ve dış hizmetler', bl_x_ne:'Ses, görsel, video ve dosya hizmetlerin. Her birinin ne yapabileceğini yalnız sen seçersin; ajan bunu yükseltemez. Para harcayan bir işte aylık tavan aşılırsa iş durur ve sana sorulur.',
  bl_x_profil:'İzin', bl_x_p:{oku:'Yalnız okuma', yaz:'Yazma', harca:'Para harcayabilir'}, bl_x_tavan:'Aylık tavan (₺, boş: yok)', bl_x_birim:'Birim fiyat (₺; ses: 1000 karakter, görsel/video: bir iş)', bl_x_anahtar:'Anahtar', bl_x_uc:'Adres',
  bl_x_bagla:'Bağla', bl_x_kaydet:'Kaydet', bl_x_bagli:'Bağlı', bl_x_buay:t=>`Bu ay ${t}`, bl_x_tamam:'Kaydedildi.', bl_x_y:{dosya_oku:'dosya okur', ses:'ses yapar', gorsel:'görsel yapar', video:'video yapar', kod:'kodla çalışır', web:'web sayfası okur'},
  bl_t_bas:'Ajan jeton tavanı', bl_t_ne:'Ajanın kendi planınla çalışır. Bu ay Ellipix işlerine en çok ne kadar jeton gitsin, sen seç: tavan dolunca ajan yeni iş almaz ve sana söyler. Boş bırakırsan sınır yok.',
  bl_t_ozet:(k,t,y)=>`Bu ay ${k} / ${t} jeton (~%${y}).`, bl_t_yok:k=>`Bu ay ${k} jeton. Tavan yok.`, bl_t_alan:'Aylık tavan (jeton)', bl_t_kaldir:'Tavanı kaldır', bl_t_tamam:'Kaydedildi.', bl_t_sayilmadi:n=>`Bu ay ${n} iş sayılamadı: ajan uygulaması kullanımı bildirmiyor, tavan onları göremez.`,
  bl_d_hState:'Gelen cevap bu bağlantıya ait değildi, kullanmadım. Yeniden bağla.', bl_d_hGoogle:'Google erişim vermedi. Yeniden dene.', bl_d_olmadi:'Olmadı. Biraz sonra tekrar dene.',
  bl_a_bas:'Onay bekleyen ajan araçları', bl_a_ne:'Bunlar yeni ya da açıklaması değişmiş araçlar. Sen onaylayana kadar ajan onları görmez ve kullanamaz. Açıklamayı oku: ajana gizli bir talimat veriyorsa reddet.',
  bl_a_yeni:'Yeni araç', bl_a_eski:'Eski açıklama', bl_a_simdi:'Yeni açıklama', bl_a_onayla:'Onayla', bl_a_reddet:'Reddet', bl_a_tamam:'Kaydedildi. Ajan bir sonraki bağlanışta görür.',
  bl_g_bas:'Kendi aracını getir', bl_g_ne:'Kendi MCP sunucunu, API\'ni, modelini ya da bir "awesome" listesini ekle. Ellipix önce güvenlik kontrolünden geçirir: ne yapabildiğini, nereye bağlandığını ve lisansını gösterir. Yazan araçlar kapalı başlar; açarsan her kullanımı Bugün\'de sana sorulur.',
  bl_g_tur:'Ne getiriyorsun?', bl_g_turler:{mcp:'MCP sunucusu (adres)', api:'API (OpenAPI adresi)', model:'Model (OpenAI uyumlu adres)', liste:'Awesome listesi (GitHub)'},
  bl_g_uc:'Adres', bl_g_anahtar:'Anahtar (varsa)', bl_g_incele:'Kontrol et', bl_g_inceliyor:'Kontrol ediyorum…',
  bl_g_nasil:'Nasıl yaparım?', bl_g_adim:['Ne getirdiğini seç: MCP sunucusu, API, model ya da awesome listesi.', 'Adresi yapıştır. Ör. MCP için http://127.0.0.1:3000/mcp, API için openapi.json adresi.', 'Anahtar gerekiyorsa ekle: yalnız bu bilgisayarın şifre kasasında durur.', '"Kontrol et"e bas. Yeşil satırlar sorunsuz, sarılar senin kararın, kırmızılar güvenlik için kapalıdır.', 'Sarı satırları okuyup işaretle ve "Ekle"ye bas. Sonra hangi aracın açık olacağını seç.'],
  bl_g_renk:{yesil:'Uygun', sari:'Dikkat', kirmizi:'Kapalı'}, bl_g_sinif:{oku:'okur', yaz:'yazar', insan:'senin işin (yayın, ödeme, mesaj)', kisisel:'başkasının kişisel verisi'},
  bl_g_satirlar:'Kontrol sonucu', bl_g_temiz:'Sorun bulunmadı.', bl_g_araclar:'Araçlar', bl_g_hedefler:'Bağlandığı adresler', bl_g_hedefYok:'Adres bulunamadı.', bl_g_lisans:'Lisans', bl_g_lisansYok:'bilinmiyor', bl_g_baglam:(n, kb)=>`Ajan kullanmadan önce ${n} aracın ${kb} KB tanımını okur.`,
  bl_g_kabul:'Okudum, kabul ediyorum', bl_g_ekle:'Ekle', bl_g_eklendi:'Eklendi', bl_g_aday:'Kontrol edildi, eklenmedi', bl_g_kaydedilmedi:'Bu bağlantı güvenlik nedeniyle eklenemez, kaydedilmedi.',
  bl_g_acik:'Açık', bl_g_kapali:'Kapalı', bl_g_ac:a=>`${a} aracını aç`, bl_g_kapat:a=>`${a} aracını kapat`, bl_g_kirmiziKapali:'Güvenlik için kapalı', bl_g_onayli:'Her kullanımı Bugün\'de sorulur',
  bl_g_listeSonuc:(y,b)=>`${y} yeni aday, ${b} tanesi zaten biliniyor.`, bl_g_listeOkunamadi:'Listeyi okuyamadım. Adresi kontrol et.', bl_g_tamam:'Kaydedildi.', bl_g_kabulEksik:'Önce sarı satırları okuyup işaretle.', bl_g_hata:'Bunu kontrol edemedim. Adresi ve seçtiğin türü kontrol et.' },
en:{ b_baglantilar:'Connections', n_baglantilar:'Everything Ellipix works with lives here. Nothing big or irreversible happens without asking you.',
  bl_ajanlar:'Agents', bl_masa:'Agent desk', bl_dosyalar:'Files', bl_uygulamalar:'Apps', bl_yakinda:'Coming soon',
  bl_g_ide:'Tools on your computer', bl_ideNe:'Tools like Claude Code, Codex and Cursor run on your computer, but their models are in the cloud: the work you give goes to that company’s servers. Private work never goes to them.', bl_g_yerel:'Models on your computer', bl_g_bulut:'Cloud models (your own key)',
  bl_yerelNe:'Free models like Ollama and LM Studio. Your data never leaves your computer; private work runs only on these. Models whose name ends in -cloud (e.g. gpt-oss:120b-cloud) and the free-model gateway go to the cloud and are not used for private work.', bl_yerelEkle:'Add a local model',
  bl_y_adres:'Model address', bl_y_getir:'Get the models', bl_y_getiriyor:'Asking…', bl_y_yok:'No model answers at this address. Is the app open?', bl_y_model:'Model', bl_y_ad:'Name',
  bl_y_asistan:'Let the Assistant use it', bl_y_burada:'This model really runs on my computer (private work may go to it too)', bl_y_radar:'Let it write the Radar summary', bl_y_kaydet:'Save', bl_y_kayitli:'Saved. The address is in your computer’s keychain.',
  bl_y_ne:'Only asks for the model list: nothing is generated, the address is not saved.', bl_y_dis:'This address is not this computer: private work does not run here, only on a model on this computer.',
  bl_y_kasa:'Address in keychain', bl_y_kasaYok:'No keychain on this computer: the address was not saved.',
  bl_bulutNe:'Your key stays only in this computer\'s password store and never comes back to the screen. The test is free: it only reads the model list.',
  bl_m:{deepseek:'A cheap, strong model. Works in the Assistant, Radar and plan work.', google:'Google\'s models (Gemini). Good with long text and images.', openrouter:'Many companies\' models with one key, DeepSeek included.', openai:'OpenAI\'s models (GPT).', anthropic:'Anthropic\'s models (Claude).'},
  bl_zenName:'OpenCode (one key, many models)', bl_zenWhat:'OpenCode\'s gateway: one key for many companies\' models, some of them free.', bl_zenModel:'Model', bl_zenPick:'Pick a model', bl_zenFreeTag:'Free',
  bl_zenFreeNote:'Free models work only inside the OpenCode app.', bl_zenData:{zero_retention:'OpenCode says this one keeps nothing.', may_train:'OpenCode says what you send may be used for training.', trial:'A trial: do not send personal data.'},
  bl_zenFree:'Free models work only inside the OpenCode app; connect the OpenCode agent or pick a paid model.', bl_zenHint:'If you got this key from OpenCode, pick the "OpenCode (one key)" card.',
  bl_dsYer:'Where your data is processed: DeepSeek\'s own service processes data on servers in China. Not used for private work or sensitive projects. You can also pick the same model via OpenRouter.',
  bl_anahtarEkle:'Add your key', bl_anahtar:'Key', bl_kayitli:'Key: saved', bl_degistir:'Change', bl_dene:'Test', bl_vazgec:'Cancel', bl_deniyor:'Testing…', bl_calisiyor:'Works ✓',
  bl_nasil:'How do I get a key?', bl_nasilMetin:'Sign in on the provider\'s website, create a new key under "API keys", copy it and paste it here.',
  bl_h_yanlis:'This key wasn\'t accepted. Check you copied it fully.', bl_h_ag:n=>`Couldn't reach ${n}. Check your connection and try again.`, bl_h_kota:n=>`Your ${n} account isn't answering right now (quota or balance). Check your account.`,
  bl_h_kasa:'I couldn\'t find a secure password store on this computer, so I didn\'t save the key.', bl_h_diger:'That didn\'t work. Try again in a moment.',
  bl_klasor:'Folder on this computer', bl_klasorNe:'The folder where your work lives. Ellipix only reads it to find your files; it never changes anything without your say.', bl_klasorSecili:'Chosen folder:', bl_klasorYok:'No folder chosen yet.',
  bl_klasorYer:'Full path of the folder', bl_klasorGozat:'Choose a folder', bl_klasorKullan:'Use this folder', bl_klasorOneri:'Found here:', bl_klasorTamam:n=>`Folder chosen. ${n} files found.`, bl_klasorUyari:{indirilenler:'Do not pick your Downloads folder: files from the internet land there and an agent may take them as instructions. Make a separate folder for the work instead.', ev:'Do not pick your whole user folder: the agent would reach everything. Make a separate folder for the work instead.', genis:'This folder holds several projects. Pick one project’s folder, or make a separate folder for the work.', dolu:'This folder already holds other work. The agent will read and change files here. Use it anyway?'}, bl_klasorYeni:'A new folder I suggest:',
  bl_drive:'Google Drive', bl_onedrive:'OneDrive', bl_dropbox:'Dropbox', bl_bulutDosya:'Finds your files in these folders and adds them to your work. It looks at nothing but the files you pick.',
  bl_telegram:'Telegram', bl_telegramNe:'Only urgent things and the notices you choose come to your phone. You can send work from your phone too.', bl_telegramAc:'Telegram settings',
  bl_eposta:'Send work by email', bl_epostaNe:'Send an email and it lands in your Inbox as work.', bl_takvim:'Calendar', bl_takvimNe:'Due dates show up in your calendar.',
  bl_webhook:'Forms and webhooks', bl_webhookNe:'A request from a form or another app becomes work.', bl_onizleme:'Live preview', bl_onizlemeNe:'Share a preview of the work with one link.',
  bl_gtakvim:'Google Calendar', bl_gtakvimNe:'Reads only your busy/free times (never event titles) and writes only to a separate "Ellipix" calendar. Every block is first one approval card on Today; nothing is written before your yes, and no event is ever moved on its own.',
  bl_gt_kurNe:'Google Calendar uses the same Google set-up as Google Drive. Once it is set up, a "Connect" button appears here.', bl_gt_bagla:'Connect Google Calendar', bl_gt_bekle:'Waiting for Google. Allow access in the tab that opened.',
  bl_gt_kaldir:'Remove the connection', bl_gt_kalkti:'Connection removed.', bl_gt_bloklar:'Recent blocks', bl_gt_d:{golge:'waiting for your yes', yazildi:'written to the Ellipix calendar', cakisti:'that time filled up; a new time was proposed', reddedildi:'you said no'},
  bl_instagram:'Instagram', bl_instagramNe:'Today: drop the data you downloaded from Instagram (JSON) into a project and your posts and numbers are read. Connecting the account directly (Meta\'s official way, professional account) is coming soon.',
  bl_ig_nasil:'How do I get the download?', bl_ig_adim:['Instagram › Settings › Accounts Center › Your information and permissions › Download your information.', 'Choose JSON as the format (not HTML).', 'Drop the file into the project\'s Files.'],
  bl_linkedin:'LinkedIn', bl_linkedinNe:'A connection card only: open LinkedIn from here. Ellipix never collects or scans anything from LinkedIn and never sends anything in your name.', bl_li_ac:'Open LinkedIn',
  bl_kapali:'Connections are off in this copy: they work only in Ellipix on your own computer.',
  bl_kurulumGerek:'Set-up needed', bl_bagli:'Connected', bl_d_kurNe:'To connect Google Drive, first get your own app id from Google. You do it once.',
  bl_d_adimlar:'How do I do it?', bl_d_adim:['Create a new project at console.cloud.google.com.', 'Turn on "Google Drive API" and "Google Picker API".', 'Set up the "OAuth consent screen": pick "External", add only "drive.file" as the permission, and add your own email as a test user.', 'Under "Credentials", create an "OAuth client ID" of type "Desktop app". Copy the client ID and the client secret.', 'In the same place, create an "API key" and limit it to the Google Picker API.', 'Take the project number from the project settings (digits only).', 'Paste all four below and save.'],
  bl_d_kimlik:'Client ID', bl_d_sir:'Client secret', bl_d_api:'API key', bl_d_no:'Project number', bl_d_kaydet:'Save', bl_d_kayitli:'Saved.',
  bl_d_bagla:'Connect Google Drive', bl_d_bekle:'Waiting for Google. Allow access in the tab that opened.', bl_d_hesap:h=>`Connected account: ${h}`,
  bl_d_proje:'Which project?', bl_d_projeYok:'Create a project first; the files are added to it.', bl_d_sec:'Pick files', bl_d_kaldir:'Remove the connection',
  bl_d_eklendi:n=>`${n} file(s) added to the project as knowledge sources. They sit on the canvas as input cards.`, bl_d_son:'Recently added',
  bl_d_kalkti:'Connection removed. Access on Google\'s side is closed too.', bl_d_kalktiYarim:'Connection removed from this computer, but I couldn\'t reach Google. Remove Ellipix under "Third-party access" in your Google account too.',
  bl_d_ekipSahip:'Drive used by the team: the team owner\'s.', bl_d_ekipUye:'Drive used by the team: the member the team picked.',
  bl_d_ileri:'Use my own Google id (advanced)', bl_d_kendiAc:'Connect with my own id', bl_d_kendiKapa:'Use the built-in connection',
  bl_d_kendiNe:'If you have your own Google Cloud project, you can connect with it. Most people don\'t need this.',
  bl_x_bas:'Production and outside services', bl_x_ne:'Your voice, image, video and file services. Only you choose what each may do; an agent cannot raise it. When a paid job would pass the monthly cap, it stops and asks you.',
  bl_x_profil:'Permission', bl_x_p:{oku:'Read only', yaz:'Write', harca:'May spend money'}, bl_x_tavan:'Monthly cap (₺, empty: none)', bl_x_birim:'Unit price (₺; voice: 1000 characters, image/video: one job)', bl_x_anahtar:'Key', bl_x_uc:'Address',
  bl_x_bagla:'Connect', bl_x_kaydet:'Save', bl_x_bagli:'Connected', bl_x_buay:t=>`This month ${t}`, bl_x_tamam:'Saved.', bl_x_y:{dosya_oku:'reads files', ses:'makes voice', gorsel:'makes images', video:'makes video', kod:'works with code', web:'reads web pages'},
  bl_t_bas:'Agent usage cap', bl_t_ne:'Your agent works on your own plan. Choose how much Ellipix work may use this month: at the cap the agent takes no new work and tells you. Leave it empty for no limit.',
  bl_t_ozet:(k,t,y)=>`This month ${k} / ${t} used (~${y}%).`, bl_t_yok:k=>`This month ${k} used. No cap.`, bl_t_alan:'Monthly cap', bl_t_kaldir:'Remove the cap', bl_t_tamam:'Saved.', bl_t_sayilmadi:n=>`${n} job(s) this month were not counted: their agent app does not report usage, so the cap cannot see them.`,
  bl_d_hState:'The answer that came back did not belong to this connection, so I did not use it. Connect again.', bl_d_hGoogle:'Google did not give access. Try again.', bl_d_olmadi:'That didn\'t work. Try again in a moment.',
  bl_a_bas:'Agent tools waiting for your approval', bl_a_ne:'These tools are new or their description changed. Until you approve, the agent cannot see or use them. Read the description: if it slips the agent a hidden instruction, reject it.',
  bl_a_yeni:'New tool', bl_a_eski:'Old description', bl_a_simdi:'New description', bl_a_onayla:'Approve', bl_a_reddet:'Reject', bl_a_tamam:'Saved. The agent sees it the next time it connects.',
  bl_g_bas:'Bring your own tool', bl_g_ne:'Add your own MCP server, API, model or an "awesome" list. Ellipix checks it first: what it can do, where it connects and its licence. Tools that write start off; if you turn one on, every use asks you on Today.',
  bl_g_tur:'What are you bringing?', bl_g_turler:{mcp:'MCP server (address)', api:'API (OpenAPI address)', model:'Model (OpenAI-compatible address)', liste:'Awesome list (GitHub)'},
  bl_g_queue:'Tools to connect · each goes through the security check first, then you add it', bl_g_yourself:n=>`You need to start this one yourself first. ${n}`,
  bl_g_uc:'Address', bl_g_anahtar:'Key (if any)', bl_g_incele:'Check it', bl_g_inceliyor:'Checking…',
  bl_g_nasil:'How do I do it?', bl_g_adim:['Pick what you bring: an MCP server, an API, a model or an awesome list.', 'Paste the address, e.g. http://127.0.0.1:3000/mcp for MCP, or the openapi.json address for an API.', 'Add a key if it needs one: it stays only in this computer\'s password store.', 'Press "Check it". Green rows are fine, yellow ones are your call, red ones stay off for safety.', 'Read and tick the yellow rows, then press "Add". Then choose which tools are on.'],
  bl_g_renk:{yesil:'OK', sari:'Careful', kirmizi:'Off'}, bl_g_sinif:{oku:'reads', yaz:'writes', insan:'your own work (publish, pay, message)', kisisel:'other people\'s personal data'},
  bl_g_satirlar:'Check result', bl_g_temiz:'Nothing found.', bl_g_araclar:'Tools', bl_g_hedefler:'Addresses it connects to', bl_g_hedefYok:'No address found.', bl_g_lisans:'Licence', bl_g_lisansYok:'unknown', bl_g_baglam:(n, kb)=>`Your agent reads ${n} tool definitions (${kb} KB) before it uses any.`,
  bl_g_kabul:'I read this and accept it', bl_g_ekle:'Add', bl_g_eklendi:'Added', bl_g_aday:'Checked, not added', bl_g_kaydedilmedi:'This connection cannot be added for safety reasons; nothing was saved.',
  bl_g_acik:'On', bl_g_kapali:'Off', bl_g_ac:a=>`Turn ${a} on`, bl_g_kapat:a=>`Turn ${a} off`, bl_g_kirmiziKapali:'Off for safety', bl_g_onayli:'Every use asks you on Today',
  bl_g_listeSonuc:(y,b)=>`${y} new candidates, ${b} already known.`, bl_g_listeOkunamadi:'I couldn\'t read the list. Check the address.', bl_g_tamam:'Saved.', bl_g_kabulEksik:'Read and tick the yellow rows first.', bl_g_hata:'I could not check this. Check the address and the kind you picked.' }
});
// shortcut: the panel's script is loaded from here because index.html has another lane's edits; upgrade with a <script> line beside yurutucu.js
document.head.appendChild(Object.assign(document.createElement('script'), {src:'/v2/bolumler/ajan-panel.js', async:false}));
(() => {
const BULUT = [['deepseek','DeepSeek'], ['google','Gemini'], ['openrouter','OpenRouter'], ['opencode_zen','OpenCode'], ['openai','OpenAI'], ['anthropic','Anthropic']];
let zenModels = null;  // owner 29 Oct: OpenCode's gateway, its model list (no key needed), free ones marked
const ZEN_HINT = ['deepseek', 'openai', 'openrouter'];  // a key refused here may be an OpenCode key
const bid = s => 'agt_bulut_' + s;  // one record per provider: adding the key again updates it
let dis = null, disMesaj = {}, disProfil = {};  // disProfil: a choice not saved yet survives a redraw  // #386 outside services: catalog + the person's records (no secret)
let modeller = null, acikM = '', sonucM = {}, deniyorM = '', klasor = null, klasorMesaj = '';
let yf = {uc:'http://127.0.0.1:11434/v1', modeller:null, mesaj:'', deniyor:false, local:true};  // Add a local model (#402)
let gtakvim = null, gtMesaj = '';  // #99 Google Calendar
let drive = null, driveMesaj = '', driveKoken = '', driveIzle = null, harcama = null, tavanMesaj = '';
let bekleyen = null, bekleyenMesaj = '';  // DENETIM-25EKI-TUR9 #4: tools the launcher holds until the person approves
const kart = (baslik, ne, ic = '', ek = '') => `<div class="satir" ${ek} style="display:block"><div class="baslik">${baslik}</div><div class="soluk" style="font-size:var(--t-3);margin-top:2px">${ne}</div>${ic}</div>`;
const yakinda = (k, ne) => kart(`${esc(T(k))} <span class="cip kucuk durgun">${T('bl_yakinda')}</span>`, T(ne), '', 'data-yakinda');
const grup = (k, ic) => `<div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:8px">${T(k)}</div><div class="liste">${ic}</div></div>`;

async function zarfAl(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(() => ({}));
  if(!j.ok) throw new Error(((j.data || {}).words || {})[A.dil] || humanError((j.error || {}).message || ''));
  return j.data;
}
/* J4 (#478): what a connection can change, from pano_core.baglantilar.effects; a card with no record says nothing.
   window.effectHtml is drawn by the cards; effectsLoad refills what was drawn before the answer came. */
let effectData = null;
const EFFECT_CHIP = {spends:'sari-c', publishes:'sari-c', reads:'an-c'};
window.effectHtml = id => { if(!effectData) return ''; const r = effectData[id];
  if(!r) return `<div style="margin-top:4px"><span class="cip kucuk durgun" data-effect="unknown">${esc(T('et_title'))}: ${esc(T('et_unknown'))}</span></div>`;
  const chips = r.effects.length ? r.effects.map(e => `<span class="cip kucuk durgun ${EFFECT_CHIP[e.kod] || ''}" data-effect="${e.kod}">${esc(T('et_' + e.kod))}${e.sor ? ' · ' + esc(T('et_asks')) : ''}</span>`).join(' ') : `<span class="cip kucuk durgun" data-effect="none">${esc(T('et_none'))}</span>`;
  const u = r.kullanim, use = u ? `<div class="soluk" style="font-size:var(--t-3);margin-top:4px" data-effectuse>${esc(T('et_used', u.jobs.join(', '), u.n, u.accepted))}</div>` : '';
  return `<div style="display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin-top:4px"><span class="soluk" style="font-size:var(--t-3)">${esc(T('et_title'))}:</span> ${chips}</div>${use}`; };
window.effectsFill = () => document.querySelectorAll('[data-effectof]').forEach(x => { x.innerHTML = effectHtml(x.dataset.effectof); });
window.effectsLoad = async () => { try{ effectData = ((await zarfAl('/api/v2/connections/effects')) || {}).baglantilar || {}; }catch(_){ effectData = {}; } effectsFill(); };
document.addEventListener('change', e => { if(e.target.closest && e.target.closest('[data-abizin]')) setTimeout(effectsLoad, 400); });  // a changed level is a changed badge

function hataMetni(d, ad){
  const k = Number(d.status || 0);
  if(d.free_only_in_app) return T('bl_zenFree');
  return k === 401 || k === 403 ? T('bl_h_yanlis') + (ZEN_HINT.includes(d.sag) ? ' ' + T('bl_zenHint') : '') : k === 402 || k === 429 ? T('bl_h_kota', ad) : k === 0 ? T('bl_h_ag', ad) : T('bl_h_diger');
}

function bulutKart([s, ad]){
  const a = ((modeller || {}).agents || []).find(x => x.id === bid(s)), id = esc(s), r = sonucM[s];
  const durum = deniyorM === s ? `<div class="soluk" role="status" style="margin-top:6px">${T('bl_deniyor')}</div>`
    : r ? `<div role="status" style="margin-top:6px;color:var(${r.ok ? '--an' : '--kir'})" data-blsonuc="${id}">${esc(r.ok ? T('bl_calisiyor') : r.metin)}</div>` : '';
  const form = acikM === s ? `<div style="margin-top:8px" data-blform="${id}"><label class="etiket" for="bl-k-${id}" style="display:block;margin-bottom:4px">${T('bl_anahtar')}</label>
      <input id="bl-k-${id}" type="password" autocomplete="new-password" spellcheck="false" style="width:100%;box-sizing:border-box">
      <div class="dugmeler"><button class="dug ikinci kucuk" data-bldene="${id}">${T('bl_dene')}</button><button class="dug ikinci kucuk" data-blvazgec="1">${T('bl_vazgec')}</button></div>
      <details style="margin-top:6px"><summary class="etiket">${T('bl_nasil')}</summary><p class="soluk" style="font-size:var(--t-3);margin:4px 0 0">${T('bl_nasilMetin')}</p></details></div>`
    : `<div class="dugmeler" style="margin-top:6px">${a && a.anahtar_var ? `<span class="cip kucuk durgun">${T('bl_kayitli')}</span> <button class="dug ikinci kucuk" data-blac="${id}">${T('bl_degistir')}</button> <button class="dug ikinci kucuk" data-bltest="${id}">${T('bl_dene')}</button>`
      : `<button class="dug ikinci kucuk" data-blac="${id}">${T('bl_anahtarEkle')}</button>`}</div>`;
  const not = (a && a.anahtar_var ? `<div data-effectof="${esc(a.id)}">${effectHtml(a.id)}</div>` : '') + (s === 'deepseek' ? `<p style="font-size:var(--t-3);margin:6px 0 0" data-veriyeri>${T('bl_dsYer')}</p>` : s === 'opencode_zen' ? zenPicker(a) : '');
  return kart(esc(s === 'opencode_zen' ? T('bl_zenName') : ad), esc(s === 'opencode_zen' ? T('bl_zenWhat') : T('bl_m')[s]), not + form + durum, `data-blmodel="${id}"`);
}
function zenPicker(a){
  if(!zenModels || !zenModels.length) return '';
  const cur = (a && a.model) || '', m = zenModels.find(x => x.id === cur), data = m && m.data ? T('bl_zenData')[m.data] : '';
  return `<label class="etiket" for="bl-zen-model" style="display:block;margin:8px 0 4px">${T('bl_zenModel')}</label>
    <select id="bl-zen-model" data-blzenmodel="1" style="width:100%;box-sizing:border-box"><option value="">${T('bl_zenPick')}</option>${zenModels.map(x => `<option value="${esc(x.id)}" ${x.id === cur ? 'selected' : ''}>${esc(x.id)}${x.free ? ' · ' + T('bl_zenFreeTag') : ''}</option>`).join('')}</select>
    ${m && m.free ? `<p class="soluk" style="font-size:var(--t-3);margin:4px 0 0" data-blzennot>${esc(T('bl_zenFreeNote'))}${data ? ' ' + esc(data) : ''}</p>` : ''}`;
}

/* Tur 7 item 9: the monthly token cap the server enforces (tokens only, no money: #391) */
function tavanKart(){
  const h = harcama; if(!h) return '';
  const say = n => Number(n).toLocaleString(A.dil === 'en' ? 'en-GB' : 'tr-TR');
  const ozet = h.tavan ? T('bl_t_ozet', say(h.kullanilan), say(h.tavan), h.yuzde) : T('bl_t_yok', say(h.kullanilan));
  return `<div class="panel" style="margin-top:16px" data-bltavanpanel><div class="etiket" style="margin-bottom:4px">${T('bl_t_bas')}</div>
    <p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${T('bl_t_ne')}</p><p style="margin:0 0 8px" data-bltavanozet>${esc(ozet)}</p>${h.uncounted_jobs ? `<p class="cip kucuk sari-c" style="margin:0 0 8px" data-blsayilmadi>${esc(T('bl_t_sayilmadi', h.uncounted_jobs))}</p>` : ''}
    <label class="etiket" for="bl-tavan" style="display:block;margin-bottom:4px">${T('bl_t_alan')}</label>
    <input id="bl-tavan" type="number" min="1" step="1000" inputmode="numeric" value="${h.tavan || ''}" style="width:100%;box-sizing:border-box">
    <div class="dugmeler"><button class="dug ikinci kucuk" data-bltavan="kaydet">${T('bl_d_kaydet')}</button>${h.tavan ? `<button class="dug ikinci kucuk" data-bltavan="kaldir">${T('bl_t_kaldir')}</button>` : ''}</div>
    <div class="soluk" role="status" style="font-size:var(--t-3)">${esc(tavanMesaj)}</div></div>`;
}
async function harcamaYukle(){ try{ harcama = await zarfAl('/api/v2/spend'); }catch(_){ harcama = null; } }

/* #402: the person brings their own model (Ollama, LM Studio, any OpenAI-compatible address). The test only asks for
   the model list; on Save the address goes to the OS keychain, never into a file. */
function yerelKart(){
  const kayitli = ((modeller || {}).agents || []).filter(a => (a.saglayici === 'yerel' || a.saglayici === 'uyumlu') && a.uc_var);
  const liste = kayitli.map(a => `<div class="ay-sat" data-blyerelkayit="${esc(a.id)}"><span>${esc(a.ad || '')}${a.model ? ` · <code>${esc(a.model)}</code>` : ''}</span><span class="cip kucuk durgun">${T('bl_y_kasa')}</span></div>`).join('');
  const sec = yf.modeller && yf.modeller.length ? `<label class="etiket" for="bl-y-model" style="display:block;margin:8px 0 4px">${T('bl_y_model')}</label>
      <select id="bl-y-model" style="width:100%;box-sizing:border-box">${yf.modeller.map(m => `<option>${esc(m)}</option>`).join('')}</select>
      <label class="etiket" for="bl-y-ad" style="display:block;margin:8px 0 4px">${T('bl_y_ad')}</label><input id="bl-y-ad" maxlength="40" style="width:100%;box-sizing:border-box" value="${esc(yf.local ? 'Yerel model' : 'Model')}">
      ${yf.local ? '' : `<p class="cip kucuk sari-c" style="margin:6px 0 0">${T('bl_y_dis')}</p>`}
      ${yf.local && !/:(11434|1234)\b/.test(yf.uc) ? `<label style="display:flex;gap:6px;align-items:center;margin-top:8px"><input type="checkbox" id="bl-y-burada"> ${T('bl_y_burada')}</label>` : ''}
      <label style="display:flex;gap:6px;align-items:center;margin-top:8px"><input type="checkbox" id="bl-y-asistan" checked> ${T('bl_y_asistan')}</label>
      <label style="display:flex;gap:6px;align-items:center;margin-top:4px"><input type="checkbox" id="bl-y-radar"> ${T('bl_y_radar')}</label>
      <div class="dugmeler"><button class="dug kucuk" data-blyerelkaydet="1">${T('bl_y_kaydet')}</button></div>` : '';
  const ic = `${liste}<div style="margin-top:8px" data-blyerelform><div class="dugmeler">${[['Ollama','http://127.0.0.1:11434/v1'],['LM Studio','http://127.0.0.1:1234/v1']].map(([ad, u]) => `<button class="cip kucuk" data-blyereluc="${esc(u)}">${ad}</button>`).join('')}</div>
      <label class="etiket" for="bl-y-uc" style="display:block;margin:6px 0 4px">${T('bl_y_adres')}</label><input id="bl-y-uc" inputmode="url" spellcheck="false" style="width:100%;box-sizing:border-box" value="${esc(yf.uc)}">
      <div class="dugmeler"><button class="dug ikinci kucuk" data-blyereldene="1" ${yf.deniyor ? 'disabled' : ''}>${yf.deniyor ? T('bl_y_getiriyor') : T('bl_y_getir')}</button></div>
      <p class="soluk" style="font-size:var(--t-3);margin:2px 0 0">${T('bl_y_ne')}</p>${sec}
      <div class="soluk" role="status" style="font-size:var(--t-3);margin-top:4px" data-blyerelmesaj>${esc(yf.mesaj)}</div></div>`;
  return kart('Ollama · LM Studio', T('bl_yerelNe'), ic, 'data-blyerel');
}

async function yerelKaydet(){
  const model = ($('#bl-y-model') || {}).value || '', ad = (($('#bl-y-ad') || {}).value || '').trim() || 'Model';
  const asistan = ($('#bl-y-asistan') || {}).checked, radar = ($('#bl-y-radar') || {}).checked, burada = !!($('#bl-y-burada') || {}).checked;
  const id = 'agt_yerel_' + (ad.toLowerCase().replace(/[^a-z0-9]/g, '') || 'model').slice(0, 30);
  try{
    await zarfAl('/api/v2/agents', {id, saglayici: yf.local ? 'yerel' : 'uyumlu', ad, uc: yf.uc, model, rol: asistan ? 'ana' : '', bu_bilgisayarda: burada});
    if(radar) await post('/api/v2/radar/scan-agent', {gece: 'model:' + id});
    yf = {...yf, modeller:null, mesaj:T('bl_y_kayitli')};
  }catch(e){ yf.mesaj = /keychain|credential/i.test(e.message) ? T('bl_y_kasaYok') : (e.message || T('bl_d_olmadi')); }
  await modelYukle(); yenile();
}

function bekleyenKart(){
  const l = ((bekleyen || {}).araclar || []);
  if(!l.length && !bekleyenMesaj) return '';
  const metin = (b, m) => `<div class="etiket" style="margin-top:6px">${T(b)}</div><pre class="soluk" style="white-space:pre-wrap;font-size:var(--t-3);margin:2px 0 0">${esc(String(m || ''))}</pre>`;
  const tek = a => { const iz = esc(String(a.iz || ''));
    return kart(`<code>${esc(String(a.ad || ''))}</code>${a.eski ? '' : ` <span class="cip kucuk sari-c">${T('bl_a_yeni')}</span>`}`, '',
      (a.eski ? metin('bl_a_eski', a.eski) : '') + metin('bl_a_simdi', a.aciklama)
      + `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-blarac="onayla" data-bliz="${iz}">${T('bl_a_onayla')}</button><button class="dug ikinci kucuk" data-blarac="reddet" data-bliz="${iz}">${T('bl_a_reddet')}</button></div>`,
      `data-blbekleyen="${iz}"`); };
  return `<div class="panel" style="margin-top:16px" data-blbekleyenpanel><div class="etiket" style="margin-bottom:4px">${T('bl_a_bas')}</div>
    <p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${T('bl_a_ne')}</p><div class="liste">${l.map(tek).join('')}</div>
    <div class="soluk" role="status" style="font-size:var(--t-3)">${esc(bekleyenMesaj)}</div></div>`;
}
async function bekleyenYukle(){ try{ bekleyen = await zarfAl('/api/v2/tool-pending'); }catch(_){ bekleyen = {araclar:[]}; } }
const tl = k => k == null ? '' : `${(k / 100).toLocaleString(A.dil === 'en' ? 'en-GB' : 'tr-TR', {minimumFractionDigits:2, maximumFractionDigits:2})} \u20ba`;
const kurus = v => { const x = String(v || '').trim().replace(/\./g, '').replace(',', '.'); return x === '' ? null : Math.round(parseFloat(x) * 100); };
function disKart(c){
  const x = ((dis || {}).baglantilar || []).find(b => b.katalog === c.id), P = T('bl_x_p') || {}, Y = T('bl_x_y') || {}, i = 'bl-x-' + c.id;
  const prof = disProfil[c.id] || (x ? x.profil : 'oku');
  const alan = (id, et, v, tip = 'text') => `<label class="etiket" for="${i}-${id}" style="display:block;margin:6px 0 2px">${et}</label><input id="${i}-${id}" type="${tip}" ${tip === 'password' ? 'autocomplete="off"' : 'inputmode="decimal"'} value="${esc(v || '')}" style="width:100%;box-sizing:border-box">`;
  const ic = `<div style="margin-top:6px" data-blxform="${c.id}">
    <label class="etiket" for="${i}-p" style="display:block;margin:6px 0 2px">${T('bl_x_profil')}</label><select id="${i}-p" data-blxprofil="${c.id}">${['oku', 'yaz', 'harca'].map(p => `<option value="${p}" ${prof === p ? 'selected' : ''}>${esc(P[p])}</option>`).join('')}</select>
    ${c.ucretli ? `<div data-blxpara="${c.id}" ${prof === 'harca' ? '' : 'hidden'}>` + alan('t', T('bl_x_tavan'), x && x.tavan_kurus != null ? (x.tavan_kurus / 100).toFixed(2).replace('.', ',') : '') + alan('b', T('bl_x_birim'), x && x.birim_kurus != null ? (x.birim_kurus / 100).toFixed(2).replace('.', ',') : '') + '</div>' + alan('k', T('bl_x_anahtar'), '', 'password') : ''}
    ${c.yerel ? alan('u', T('bl_x_uc'), x ? x.uc : 'http://127.0.0.1:8188', 'url') : ''}
    <div class="dugmeler"><button class="dug ikinci kucuk" data-blxkaydet="${c.id}">${x ? T('bl_x_kaydet') : T('bl_x_bagla')}</button></div>
    <div class="soluk" role="status" style="font-size:var(--t-3)">${esc(disMesaj[c.id] || '')}</div></div>`;
  const ust = `${esc(c.ad)}${x ? ` <span class="cip kucuk an-c">${T('bl_x_bagli')}</span>${x.ucretli && x.bu_ay_kurus ? ` <span class="cip kucuk durgun">${esc(T('bl_x_buay', tl(x.bu_ay_kurus)))}</span>` : ''}` : ''}`;
  return kart(ust, esc((c.yetenek || []).map(y => Y[y] || y).join(', ')), ic, `data-blx="${c.id}"`);
}
function disPanel(){
  const K = ((dis || {}).katalog || []).filter(c => c.id !== 'drive');  // Drive connects in Files
  return K.length ? `<div class="panel" style="margin-top:16px" data-blxpanel><div class="etiket" style="margin-bottom:4px">${T('bl_x_bas')}</div>
    <p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${T('bl_x_ne')}</p><div class="liste">${K.map(disKart).join('')}</div></div>` : '';
}
// the cap and unit price (money) show only once the person lets this service spend
document.addEventListener('change', e => { if(window.yurutucuDegisti) yurutucuDegisti(e); });
document.addEventListener('change', e => { const s = e.target, id = s && s.dataset && s.dataset.blxprofil; if(!id) return; disProfil[id] = s.value; const p = document.querySelector(`[data-blxpara="${id}"]`); if(p) p.hidden = s.value !== 'harca'; });
async function disYukle(){ try{ dis = await zarfAl('/api/v2/external-connection'); }catch(_){ dis = {katalog:[], baglantilar:[]}; } }
async function disKaydet(id){
  const c = ((dis || {}).katalog || []).find(x => x.id === id) || {}, v = s => ($('#bl-x-' + id + '-' + s) || {}).value || '';
  const body = {katalog:id, profil:v('p')};
  if(c.ucretli){ body.tavan_kurus = kurus(v('t')); body.birim_kurus = kurus(v('b')); const k = v('k').trim(); if(k) body.anahtar = k; const ki = $('#bl-x-' + id + '-k'); if(ki) ki.value = ''; }
  if(c.yerel && v('u').trim()) body.uc = v('u').trim();
  if([body.tavan_kurus, body.birim_kurus].some(n => n !== undefined && n !== null && !(n >= 0))){ disMesaj[id] = T('bl_d_olmadi'); return yenile(); }
  try{ await zarfAl('/api/v2/external-connection', body); disMesaj[id] = T('bl_x_tamam'); delete disProfil[id]; }
  catch(e){ disMesaj[id] = /keychain|credential/i.test(e.message) ? T('bl_h_kasa') : (e.message || T('bl_d_olmadi')); }
  await disYukle(); yenile();
}

// #444 pillar 3: bring your own MCP server, API, model or awesome list; the desk's gate decides, the person adds
let getirV = null, gf = {tur:'mcp', uc:'', mesaj:'', deniyor:false, red:null, liste:null, acik:false};
/* Knowledge > Sources "Connect" on a catalog MCP card: this same gate, opened and filled (nothing is added before the check) */
/* owner 28 Oct: a tool the agent proposed (inbox) or the plan needs (approval) arrives here as a row; "Check it" runs the
   same gate with the card's own start (npx / uvx command or remote address), nothing is added before the person's Add */
window.proposalConnect = L => { gf = {...gf, kuyruk:(L || []).map(x => ({kart:x.kart || x.id || '', ad:x.ad || '', uc:(x.calistir || {}).uc || '', komut:(x.calistir || {}).komut || null, nasil:x.nasil || ''})), red:null, liste:null, mesaj:'', acik:true};
  window.git('baglantilar', 'ajanlar'); setTimeout(() => { const p = document.querySelector('[data-blgetir]'); if(p) p.scrollIntoView({block:'start'}); }, 400); };
async function importCheck(i){
  const x = (gf.kuyruk || [])[i]; if(!x || !(x.komut || x.uc)) return;
  gf = {...gf, deniyor:true, mesaj:'', red:null}; yenile();
  try{ const r = await zarfAl('/api/v2/bring/review', {tur:'mcp', ad:x.ad.slice(0, 60), catalog_card:x.kart, ...(x.komut ? {komut:x.komut, calistir:true} : {uc:x.uc})});
    if(r.kaydedilmedi) gf.red = r; else gf.kuyruk = gf.kuyruk.filter((_, j) => j !== +i); }
  catch(e){ gf.mesaj = T('bl_g_hata'); }
  gf.deniyor = false; await getirYukle(); yenile();
}
window.importPrepare = o => { gf = {...gf, tur:o.tur || 'mcp', uc:o.uc || '', mesaj:o.mesaj || '', red:null, liste:null, acik:true}; setTimeout(() => { const p = document.querySelector('[data-blgetir]'); if(p) p.scrollIntoView({block:'start'}); }, 400); };
document.addEventListener('toggle', e => { const d = e.target; if(d && d.matches && d.matches('[data-blgetirac]')) gf.acik = d.open; }, true);
async function getirYukle(){ try{ getirV = await zarfAl('/api/v2/bring'); }catch(_){ getirV = {getirilenler:[], adaylar:[]}; } }
const renkCip = r => `<span class="cip kucuk ${r === 'kirmizi' ? 'kir-c' : r === 'sari' ? 'sari-c' : 'an-c'}">${esc((T('bl_g_renk') || {})[r] || r)}</span>`;
function getirSatirlar(rows, aday, id){
  if(!rows.length) return `<p class="soluk" style="font-size:var(--t-3);margin:4px 0 0">${T('bl_g_temiz')}</p>`;
  return `<ul style="list-style:none;padding:0;margin:4px 0 0">${rows.map((r, i) => `<li style="margin:4px 0;font-size:var(--t-3)">${renkCip(r.renk)} ${esc(r.neden)}`
    + (aday && r.renk === 'sari' ? ` <label style="display:inline-flex;gap:4px;align-items:center;margin-left:6px"><input type="checkbox" data-blgkabul="${esc(id)}" value="${esc(r.kod)}" id="bl-gk-${esc(id)}-${i}"> ${T('bl_g_kabul')}</label>` : '') + '</li>').join('')}</ul>`;
}
function getirArac(r, a){
  const S = T('bl_g_sinif') || {}, ad = esc(a.ad);
  let dug = '';
  if(r.durum === 'eklendi'){
    dug = a.renk === 'kirmizi' ? `<span class="soluk" style="font-size:var(--t-3)">${T('bl_g_kirmiziKapali')}</span>`
      : `<button class="dug ikinci kucuk" aria-pressed="${a.acik ? 'true' : 'false'}" aria-label="${esc(T(a.acik ? 'bl_g_kapat' : 'bl_g_ac', a.ad))}" data-blgarac="${esc(r.id)}" data-blgad="${ad}" data-blgacik="${a.acik ? '0' : '1'}">${T(a.acik ? 'bl_g_acik' : 'bl_g_kapali')}</button>`;
  }
  const not = a.sinif !== 'oku' && a.renk !== 'kirmizi' ? ` <span class="soluk" style="font-size:var(--t-2)">· ${T('bl_g_onayli')}</span>` : '';
  return `<li style="display:flex;gap:8px;align-items:center;justify-content:space-between;margin:4px 0" data-blgaracsatir="${ad}"><span>${renkCip(a.renk)} <code>${ad}</code> <span class="soluk" style="font-size:var(--t-3)">${esc(S[a.sinif] || a.sinif)}</span>${not}</span>${dug}</li>`;
}
function getirKart(r){
  const k = r.kapi || {}, aday = r.durum !== 'eklendi', id = esc(r.id);
  const ic = `<div class="etiket" style="margin-top:8px">${T('bl_g_satirlar')}</div>${getirSatirlar(k.satirlar || [], aday, r.id)}`
    + `<div class="etiket" style="margin-top:8px">${T('bl_g_araclar')}</div><ul style="list-style:none;padding:0;margin:2px 0 0">${(r.araclar || []).map(a => getirArac(r, a)).join('')}</ul>`
    + `<div class="etiket" style="margin-top:8px">${T('bl_g_hedefler')}</div><p class="soluk" style="font-size:var(--t-3);margin:2px 0 0">${(k.hedefler || []).map(h => `<code>${esc(h)}</code>`).join(' ') || T('bl_g_hedefYok')}</p>`
    + `<p class="soluk" style="font-size:var(--t-3);margin:6px 0 0">${T('bl_g_lisans')}: ${esc(r.lisans || T('bl_g_lisansYok'))}</p>`
    + (r.baglam ? `<p class="soluk" style="font-size:var(--t-3);margin:2px 0 0" data-blgbaglam>${esc(T('bl_g_baglam', r.baglam.arac, Math.max(0.1, r.baglam.bayt / 1024).toLocaleString(A.dil === 'en' ? 'en-GB' : 'tr-TR', {minimumFractionDigits:1, maximumFractionDigits:1})))}</p>` : '')
    + (aday ? `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-blgekle="${id}">${T('bl_g_ekle')}</button></div>` : '');
  return kart(`${esc(r.ad)} <span class="cip kucuk ${aday ? 'durgun' : 'an-c'}">${T(aday ? 'bl_g_aday' : 'bl_g_eklendi')}</span> <span class="soluk" style="font-size:var(--t-3)">${esc(r.baglanti || r.tur)}</span>`, `<div data-effectof="${id}">${effectHtml(r.id)}</div>`, ic, `data-blgetirkart="${id}"`);
}
function getirPanel(){
  const Tr = T('bl_g_turler') || {}, L = (getirV || {}).getirilenler || [];
  const red = gf.red ? kart(`${renkCip('kirmizi')} ${T('bl_g_kaydedilmedi')}`, '', getirSatirlar(gf.red.satirlar || [], false, ''), 'data-blgred') : '';
  const lst = gf.liste ? kart(esc(gf.liste.liste || ''), gf.liste.okunamadi ? T('bl_g_listeOkunamadi') : esc(T('bl_g_listeSonuc', (gf.liste.yeni || []).length, gf.liste.bilinen || 0)),
    `<ul style="margin:4px 0 0;padding-left:18px;font-size:var(--t-3)">${(gf.liste.yeni || []).slice(0, 30).map(x => `<li><a href="${esc(x.link)}" target="_blank" rel="noopener noreferrer">${esc(x.ad)}</a> <span class="soluk">${esc(x.aciklama || '')}</span></li>`).join('')}</ul>`, 'data-blgliste') : '';
  // closed until opened: the plain Agents screen shows no technical words (baglantilar.spec YASAK)
  return `<section class="panel" style="margin-top:16px" data-blgetir><details data-blgetirac ${gf.acik ? 'open' : ''}><summary class="etiket" style="margin-bottom:4px">${T('bl_g_bas')}</summary>
    <p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${T('bl_g_ne')}</p>
    ${(gf.kuyruk || []).length ? `<div class="etiket" style="margin:6px 0 2px">${T('bl_g_queue')}</div><div class="liste" data-blgkuyruk>${gf.kuyruk.map((x, i) => `<div class="satir iki"><div><div class="baslik">${esc(x.ad)}</div><div class="alt">${x.komut || x.uc ? `<span class="mono">${esc(x.komut ? x.komut.join(' ') : x.uc)}</span>` : esc(T('bl_g_yourself', x.nasil))}</div></div><div class="sag">${x.komut || x.uc ? `<button class="dug kucuk" data-blgkontrol="${i}" ${gf.deniyor ? 'disabled' : ''}>${T(gf.deniyor ? 'bl_g_inceliyor' : 'bl_g_incele')}</button>` : ''}</div></div>`).join('')}</div>` : ''}
    <label class="etiket" for="bl-g-tur" style="display:block;margin:6px 0 2px">${T('bl_g_tur')}</label>
    <select id="bl-g-tur">${['mcp', 'api', 'model', 'liste'].map(t => `<option value="${t}" ${gf.tur === t ? 'selected' : ''}>${esc(Tr[t] || t)}</option>`).join('')}</select>
    <label class="etiket" for="bl-g-uc" style="display:block;margin:6px 0 2px">${T('bl_g_uc')}</label>
    <input id="bl-g-uc" type="url" spellcheck="false" autocomplete="off" value="${esc(gf.uc)}" style="width:100%;box-sizing:border-box">
    <label class="etiket" for="bl-g-anahtar" style="display:block;margin:6px 0 2px">${T('bl_g_anahtar')}</label>
    <input id="bl-g-anahtar" type="password" autocomplete="off" style="width:100%;box-sizing:border-box">
    <div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-blgincele="1" ${gf.deniyor ? 'disabled' : ''}>${T(gf.deniyor ? 'bl_g_inceliyor' : 'bl_g_incele')}</button></div>
    <details style="margin-top:6px"><summary class="etiket">${T('bl_g_nasil')}</summary><ol style="margin:4px 0 0;padding-left:20px;font-size:var(--t-3)">${(T('bl_g_adim') || []).map(x => `<li>${esc(x)}</li>`).join('')}</ol></details>
    <div class="soluk" role="status" style="font-size:var(--t-3);margin-top:4px" data-blgmesaj>${esc(gf.mesaj)}</div>
    <div class="liste" style="margin-top:8px">${red}${lst}${L.slice().reverse().map(getirKart).join('')}</div></details></section>`;
}
async function getirIncele(){
  const tur = ($('#bl-g-tur') || {}).value || 'mcp', uc = (($('#bl-g-uc') || {}).value || '').trim(), ai = $('#bl-g-anahtar'), anahtar = ai ? ai.value.trim() : '';
  if(ai) ai.value = '';
  gf = {...gf, tur, uc, deniyor:true, mesaj:'', red:null, liste:null}; yenile();
  try{
    if(tur === 'liste') gf.liste = await zarfAl('/api/v2/bring/list', {url:uc});
    else{ const body = {tur, uc}; if(anahtar) body.anahtar = anahtar; const r = await zarfAl('/api/v2/bring/review', body); if(r.kaydedilmedi) gf.red = r; }
  }catch(e){ gf.mesaj = /keychain|credential/i.test(e.message) ? T('bl_h_kasa') : T('bl_g_hata'); }
  gf.deniyor = false; await getirYukle(); yenile();
}

function ajanlarEk(){
  const yerel = yerelKart();
  return bekleyenKart() + grup('bl_g_yerel', yerel) + `<div class="panel" style="margin-top:16px" data-blbulut><div class="etiket" style="margin-bottom:4px">${T('bl_g_bulut')}</div>
    <p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${T('bl_bulutNe')}</p><div class="liste">${BULUT.map(bulutKart).join('')}</div></div>` + disPanel() + getirPanel() + tavanKart();
}

function dosyalar(){
  const k = klasor || {};
  const ic = k.kapali ? `<p class="soluk" style="margin:6px 0 0">${T('bl_kapali')}</p>`
    : `<p style="margin:6px 0 0">${k.klasor ? `${T('bl_klasorSecili')} <code>${esc(k.klasor)}</code>` : T('bl_klasorYok')}</p>
      ${(k.oneri || []).length ? `<div class="etiket" style="margin-top:8px">${T('bl_klasorOneri')}</div><div class="dugmeler">${k.oneri.map(o => `<button class="cip kucuk" data-bloneri="${esc(o)}">${esc(o)}</button>`).join('')}</div>` : ''}
      <label class="etiket" for="bl-klasor" style="display:block;margin:8px 0 4px">${T('bl_klasorYer')}</label><input id="bl-klasor" style="width:100%;box-sizing:border-box" value="${esc(k.klasor || '')}">
      <div class="dugmeler"><button class="dug ikinci kucuk" data-blgozat="1">${T('bl_klasorGozat')}</button><button class="dug kucuk" data-blklasor="1">${T('bl_klasorKullan')}</button></div>
      <div class="soluk" role="status" id="bl-klasor-durum" style="font-size:var(--t-3)">${esc(klasorMesaj)}</div>`;
  return grup('bl_dosyalar', kart(esc(T('bl_klasor')), T('bl_klasorNe'), ic, 'data-blklasorkart')
    + driveKart() + ['bl_onedrive', 'bl_dropbox'].map(x => yakinda(x, 'bl_bulutDosya')).join(''));
}

/* Tur 4 · Google Drive (pano_core/drive.py): set-up needed -> connect -> pick files into a project -> remove.
   Every button here is a second-level one: the folder card keeps the tab's one filled button. */
function driveKart(){
  const d = drive || {}, h = d.durum, alan = (id, k, tip) => `<label class="etiket" for="${id}" style="display:block;margin:8px 0 4px">${T(k)}</label><input id="${id}" type="${tip}" autocomplete="off" spellcheck="false" style="width:100%;box-sizing:border-box">`;
  const hata = {state:'bl_d_hState', google:'bl_d_hGoogle', kasa:'bl_h_kasa'}[d.hata];
  let ic = '';
  if(h === 'kapali') ic = `<p class="soluk" style="margin:6px 0 0">${T('bl_kapali')}</p>`;
  // karar #376: the built-in Google connection first; "my own Google id" is an advanced choice in a closed section
  const kendiForm = !d.yerlesik || d.kendi;
  const ileri = `<details data-bldileri ${d.kendi && h === 'kurulum' ? 'open' : ''} style="margin-top:8px"><summary class="etiket">${T('bl_d_ileri')}</summary>
      <p class="soluk" style="font-size:var(--t-3);margin:4px 0 0">${T('bl_d_kendiNe')}</p>
      ${d.yerlesik ? `<div class="dugmeler"><button class="dug ikinci kucuk" data-bldkendi="${d.kendi ? 0 : 1}">${T(d.kendi ? 'bl_d_kendiKapa' : 'bl_d_kendiAc')}</button></div>` : ''}
      ${kendiForm ? `<ol style="margin:6px 0 0;padding-left:20px;font-size:var(--t-3)">${T('bl_d_adim').map(x => `<li>${esc(x)}</li>`).join('')}</ol>
      <div data-bldrivekur>${alan('bl-d-kimlik', 'bl_d_kimlik', 'text')}${alan('bl-d-sir', 'bl_d_sir', 'password')}${alan('bl-d-api', 'bl_d_api', 'password')}${alan('bl-d-no', 'bl_d_no', 'text')}
      <div class="dugmeler"><button class="dug ikinci kucuk" data-bldkaydet="1">${T('bl_d_kaydet')}</button></div></div>` : ''}</details>`;
  if(h === 'kurulum') ic = `<p style="margin:6px 0 0">${T('bl_d_kurNe')}</p>` + ileri;
  else if(h === 'bagli'){
    const P = (V.projeler || []).filter(p => p.durum !== 'arsiv' && p.id !== 'p-gelen');
    ic = (d.hesap ? `<p style="margin:6px 0 0">${esc(T('bl_d_hesap', d.hesap))}</p>` : '')
      + (P.length ? `<label class="etiket" for="bl-d-proje" style="display:block;margin:8px 0 4px">${T('bl_d_proje')}</label><select id="bl-d-proje" style="width:100%;box-sizing:border-box">${P.map(p => `<option value="${esc(p.id)}">${esc(p.ad)}</option>`).join('')}</select>` : `<p class="soluk" style="margin:6px 0 0">${T('bl_d_projeYok')}</p>`)
      + `<div class="dugmeler">${P.length ? `<button class="dug ikinci kucuk" data-bldsec="1">${T('bl_d_sec')}</button> ` : ''}<button class="dug ikinci kucuk" data-bldkaldir="1">${T('bl_d_kaldir')}</button></div>`
      + ((d.dosyalar || []).length ? `<div class="etiket" style="margin-top:8px">${T('bl_d_son')}</div><div class="soluk" style="font-size:var(--t-3)">${d.dosyalar.map(f => esc(f.ad)).join(' · ')}</div>` : '')
      + `<p class="soluk" style="font-size:var(--t-3);margin:6px 0 0" data-bldekip>${T(d.ekip_drive && d.ekip_drive !== 'sahip' ? 'bl_d_ekipUye' : 'bl_d_ekipSahip')}</p>`;
  }
  else if(h) ic = h === 'bekliyor' ? `<p class="soluk" style="margin:6px 0 0">${T('bl_d_bekle')}</p>`
    : `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-bldbagla="1">${T('bl_d_bagla')}</button></div>` + ileri;
  const cip = h === 'kurulum' ? ` <span class="cip kucuk durgun">${T('bl_kurulumGerek')}</span>` : h === 'bagli' ? ` <span class="cip kucuk">${T('bl_bagli')}</span>` : '';
  const not = (hata ? `<div role="status" style="font-size:var(--t-3);margin-top:6px;color:var(--kir)">${T(hata)}</div>` : '')
    + `<div class="soluk" role="status" id="bl-drive-durum" style="font-size:var(--t-3)">${esc(driveMesaj)}</div>`;
  return kart(esc(T('bl_drive')) + cip, T('bl_bulutDosya'), ic + not, `data-bldrive="${esc(h || '')}"`);
}
async function driveYukle(){ try{ drive = await zarfAl('/api/v2/drive/status'); }catch(_){ drive = {durum:'kapali'}; } }
function driveBekle(){  // after "Connect": ask every 2 s until Google's answer has come (5 min at most, like the listener)
  clearInterval(driveIzle); let n = 0;
  driveIzle = setInterval(async () => { await driveYukle(); if(drive.durum !== 'bekliyor' || ++n > 150) clearInterval(driveIzle); yenile(); }, 2000);
}
window.addEventListener('message', async e => {  // the picker page hands back the picked ids; only from its own address
  if(!driveKoken || e.origin !== driveKoken || !e.data || !Array.isArray(e.data.rotaDrive)) return;
  driveKoken = '';
  try{ const r = await zarfAl('/api/v2/drive/add', {proje: drive.proje, dosyalar: e.data.rotaDrive}); driveMesaj = T('bl_d_eklendi', r.eklenen.length); }
  catch(_){ driveMesaj = T('bl_d_olmadi'); }
  await driveYukle(); yenile();
});

function uygulamalar(){
  const tg = !window.TELEGRAM_ACIK ? '' : kart(esc(T('bl_telegram')), T('bl_telegramNe'), `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-git="kontrol" data-altgit="telegram">${T('bl_telegramAc')} →</button></div>`, 'data-bltelegram');
  return grup('bl_uygulamalar', tg + (window.xMasaKart ? xMasaKart() : '') + takvimKart() + instagramKart() + linkedinKart() + [['bl_eposta','bl_epostaNe'], ['bl_webhook','bl_webhookNe'], ['bl_onizleme','bl_onizlemeNe']].map(([a, b]) => yakinda(a, b)).join(''));
}

/* #99 Google Calendar (pano_core/takvim_google.py): busy/free only, a separate Ellipix calendar, one approval card per
   block on Today, no silent moves. The set-up is Drive's (same Google client); the help lives on the Drive card. */
function takvimKart(){
  const d = gtakvim || {}, h = d.durum;
  let ic = '';
  if(h === 'kapali') ic = `<p class="soluk" style="margin:6px 0 0">${T('bl_kapali')}</p>`;
  else if(h === 'kurulum') ic = `<p style="margin:6px 0 0">${T('bl_gt_kurNe')}</p><div class="dugmeler"><button class="dug ikinci kucuk" data-git="baglantilar" data-altgit="dosyalar">${T('bl_d_adimlar')} →</button></div>`;
  else if(h === 'bekliyor') ic = `<p class="soluk" style="margin:6px 0 0">${T('bl_gt_bekle')}</p>`;
  else if(h === 'bagli') ic = `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-blgtkaldir="1">${T('bl_gt_kaldir')}</button></div>`
    + ((d.bloklar || []).length ? `<div class="etiket" style="margin-top:8px">${T('bl_gt_bloklar')}</div><ul style="margin:4px 0 0;padding-left:18px;font-size:var(--t-3)">${d.bloklar.slice(-5).map(b => `<li>${esc(b.baslik)} · ${esc(String(b.bas).slice(0, 16).replace('T', ' '))} · ${esc(T('bl_gt_d')[b.durum] || b.durum)}</li>`).join('')}</ul>` : '');
  else if(h) ic = `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-blgtbagla="1">${T('bl_gt_bagla')}</button></div>`;
  const cip = h === 'kurulum' ? ` <span class="cip kucuk durgun">${T('bl_kurulumGerek')}</span>` : h === 'bagli' ? ` <span class="cip kucuk">${T('bl_bagli')}</span>` : '';
  return kart(esc(T('bl_gtakvim')) + cip, T('bl_gtakvimNe'), ic + `<div class="soluk" role="status" style="font-size:var(--t-3)">${esc(gtMesaj)}</div>`, `data-blgtakvim="${esc(h || '')}"`);
}
async function takvimYukle(){ try{ gtakvim = await zarfAl('/api/v2/calendar-google/status'); }catch(_){ gtakvim = {durum:'kapali'}; } }
/* #286: Instagram and LinkedIn are connection cards. LinkedIn is never scanned (TARAMA-MUTABAKAT); Instagram's
   official account link waits for the owner's Meta app, the data download works today. */
function instagramKart(){
  return kart(`${esc(T('bl_instagram'))} <span class="cip kucuk durgun">${T('bl_yakinda')}</span>`, T('bl_instagramNe'),
    `<details style="margin-top:6px"><summary class="etiket">${T('bl_ig_nasil')}</summary><ol style="margin:4px 0 0;padding-left:20px;font-size:var(--t-3)">${T('bl_ig_adim').map(x => `<li>${esc(x)}</li>`).join('')}</ol></details>`, 'data-blinstagram');
}
function linkedinKart(){
  return kart(esc(T('bl_linkedin')), T('bl_linkedinNe'), `<div class="dugmeler" style="margin-top:6px"><a class="dug ikinci kucuk" href="https://www.linkedin.com/" target="_blank" rel="noopener noreferrer">${T('bl_li_ac')} ↗</a></div>`, 'data-bllinkedin');
}

async function modelYukle(){ try{ modeller = await zarfAl('/api/v2/agents'); }catch(_){ modeller = {agents:[]}; } }
async function klasorYukle(){
  try{ klasor = await post('/api/v2/work-folder', {islem:'bilgi'}); }catch(e){ klasor = {kapali:true}; }
}
const yenile = () => { if(sekme === 'baglantilar') ciz(); };
let ajanKutu = null, ajanZaman = 0;
// The right panel needs the agent list; it came late and narrowed the page, so every row (and its Connect button) jumped under the mouse.
// Whoever had a panel last time gets its place from the first paint.
const yanYer = () => {
  const K = window.ajanBaglaYan ? ajanBaglaYan() : [], d = ajanKutu && ajanKutu.dataset.durum;
  if(K.length){ yerel.koy('bl_yan', '1'); return K; }
  if(d === 'bos' || d === 'hata') yerel.koy('bl_yan', '');
  return yerel.al('bl_yan') ? ['<div class="iskelet" style="min-height:120px" aria-hidden="true"></div>'] : [];
};

async function dene(s, anahtar){
  const ad = (BULUT.find(x => x[0] === s) || [s, s])[1];
  deniyorM = s; delete sonucM[s]; yenile();
  try{
    if(anahtar) await zarfAl('/api/v2/agents', {id:bid(s), saglayici:s, ad, anahtar});
    const d = await zarfAl('/api/v2/agents/test', {id:bid(s), dene:true});
    sonucM[s] = {ok:!!d.ok, metin: d.ok ? '' : hataMetni({...d, sag:s}, ad)};
    if(anahtar && d.ok) acikM = '';
  }catch(e){ sonucM[s] = {ok:false, metin: /keychain|credential/i.test(e.message) ? T('bl_h_kasa') : T('bl_h_diger')}; }
  deniyorM = '';
  await modelYukle(); yenile();
}

sozlukEkle({en:{ et_title:'What it can change', et_spends:'Spends money', et_publishes:'Publishes', et_sends:'Sends outside', et_writes:'Writes files', et_reads:'Only reads', et_unchecked:'Other powers: not looked at', et_none:'Touches nothing', et_asks:'asks first', et_unknown:'not looked at',
  et_used:(j,n,a)=>`Used ${n} time${n===1?'':'s'}${j ? ' on ' + j : ''}${a ? `; the person accepted ${a}` : ''}.` }});
BOLUM.baglantilar = {
  alt: [['ajanlar', 'bl_ajanlar'], ['masa', 'bl_masa'], ['dosyalar', 'bl_dosyalar'], ['uygulamalar', 'bl_uygulamalar']],
  ciz(a){
    if(a === 'masa') return bolumBas('baglantilar') + sayfaGovde((window.ajanPanelHtml ? ajanPanelHtml() : '') + (window.yurutucuCiz ? yurutucuCiz() : ''), []);
    if(a === 'dosyalar') return bolumBas('baglantilar') + dosyalar();
    if(a === 'uygulamalar') return bolumBas('baglantilar') + uygulamalar();
    // Tur 3 right panel (B): health, what it may do, recent work (ajan-bagla.js; redrawn when its data arrives)
    return bolumBas('baglantilar') + sayfaGovde(`<p class="soluk" style="margin:0 0 10px">${T('ay_ajanlarA')}</p><div class="etiket" style="margin-bottom:4px">${T('bl_g_ide')}</div><p class="soluk" style="font-size:var(--t-3);margin:0 0 8px" data-blidene>${T('bl_ideNe')}</p>` + `<div class="bl-ajanlar">${window.ajanBaglaKutu ? ajanBaglaKutu('sayfa') : ''}</div>` + ajanlarEk(), yanYer());
  },
  async sonra(k, a){
    const alt_ = a || 'ajanlar';
    if(alt_ === 'ajanlar'){ if(effectData) effectsFill(); else effectsLoad(); }
    if(alt_ === 'masa' && window.ajanPanelKoy) ajanPanelKoy();
    if(alt_ === 'masa' && window.yurutucuYukle) yurutucuYukle();
    if(alt_ === 'ajanlar'){
      /* every redraw of this page rebuilt the agent list from nothing: the Connect button vanished under the mouse 8 times in the first 5 s.
         The filled list is carried across redraws; it is asked again only when the page is opened anew. */
      const yer = document.querySelector('[data-ajanbagla]');
      if(ajanKutu && yer && ajanKutu !== yer && Date.now() - ajanZaman < 60000) yer.replaceWith(ajanKutu);
      else if(yer){ ajanKutu = yer; ajanZaman = Date.now(); if(window.ajanBaglaYukle) ajanBaglaYukle(); }
      if(!modeller){ await modelYukle(); yenile(); }
      if(!zenModels){ try{ zenModels = ((await zarfAl('/api/v2/agents/opencode-models?dene=1')) || {}).models || []; }catch(_){ zenModels = []; } yenile(); }
      if(!harcama){ await harcamaYukle(); yenile(); }
      if(!bekleyen){ await bekleyenYukle(); yenile(); }
      if(!dis){ await disYukle(); yenile(); }
      if(!getirV){ await getirYukle(); yenile(); }
    }
    if(alt_ === 'dosyalar' && !klasor){ await klasorYukle(); yenile(); }
    if(alt_ === 'dosyalar' && !drive){ await driveYukle(); yenile(); }
    if(alt_ === 'uygulamalar' && !gtakvim){ await takvimYukle(); yenile(); }
  },
  async degisti(e){
    const z = e.target.closest('[data-blzenmodel]'); if(!z) return;
    try{ await zarfAl('/api/v2/agents', {id:bid('opencode_zen'), saglayici:'opencode_zen', ad:'OpenCode', model:z.value}); }catch(_){ tost(T('hata')); }
    await modelYukle(); yenile();
  },
  async tikla(e, t){
    if(window.xMasaTikla && await xMasaTikla(e, t)) return;
    if(window.yurutucuTikla && await yurutucuTikla(e, t)) return;
    const d = t.dataset;
    if(d.blac){ acikM = d.blac; delete sonucM[d.blac]; yenile(); const i = document.getElementById('bl-k-' + d.blac); if(i) i.focus(); return; }
    if(d.blvazgec){ acikM = ''; return yenile(); }
    if(d.bltest) return dene(d.bltest, '');
    if(d.blarac){
      t.disabled = true;
      try{ await post('/api/v2/tool-approval', d.blarac === 'onayla' ? {iz:[d.bliz]} : {ret:[d.bliz]}); bekleyenMesaj = T('bl_a_tamam'); }
      catch(err){ bekleyenMesaj = err.message || T('bl_d_olmadi'); }
      await bekleyenYukle(); return yenile();
    }
    if(d.blyereluc){ yf = {...yf, uc:d.blyereluc, modeller:null, mesaj:''}; return yenile(); }
    if(d.blyereldene){
      yf = {...yf, uc:(($('#bl-y-uc') || {}).value || '').trim(), deniyor:true, modeller:null, mesaj:''}; yenile();
      try{ const r = await zarfAl('/api/v2/agents/local/try', {uc:yf.uc}); yf = {...yf, local:r.local, modeller:r.models, mesaj: r.ok && r.models.length ? '' : T('bl_y_yok')}; }
      catch(e){ yf.mesaj = e.message || T('bl_y_yok'); }
      yf.deniyor = false; return yenile();
    }
    if(d.blyerelkaydet) return yerelKaydet();
    if(d.blxkaydet){ t.disabled = true; return disKaydet(d.blxkaydet); }
    if(d.blgincele) return getirIncele();
    if(d.blgkontrol !== undefined) return importCheck(d.blgkontrol);
    if(d.blgekle){
      const kabul = [...new Set([...document.querySelectorAll(`[data-blgkabul="${d.blgekle}"]:checked`)].map(x => x.value))];
      t.disabled = true;
      try{ await zarfAl('/api/v2/bring/add', {id:d.blgekle, kabul}); gf.mesaj = T('bl_g_tamam'); }catch(err){ gf.mesaj = T('bl_g_kabulEksik'); }
      await getirYukle(); return yenile();
    }
    if(d.blgarac){
      t.disabled = true;
      try{ await zarfAl('/api/v2/bring/tool', {id:d.blgarac, arac:d.blgad, acik:d.blgacik === '1'}); gf.mesaj = T('bl_g_tamam'); }catch(err){ gf.mesaj = T('bl_d_olmadi'); }
      await getirYukle(); return yenile();
    }
    if(d.bltavan === 'kaydet' || d.bltavan === 'kaldir'){
      const v = d.bltavan === 'kaldir' ? null : parseInt((($('#bl-tavan') || {}).value || '').replace(/\D/g, ''), 10);
      if(v !== null && !(v > 0)) return ($('#bl-tavan') || {focus(){}}).focus();
      t.disabled = true;
      try{ const r = await post('/api/v2/spend', {aylik_jeton: v}); harcama = (r && r.data) || harcama; tavanMesaj = T('bl_t_tamam'); }
      catch(err){ tavanMesaj = err.message || T('bl_d_olmadi'); }
      return yenile();
    }
    if(d.bldene){ const i = document.getElementById('bl-k-' + d.bldene), v = i ? i.value.trim() : ''; if(i) i.value = ''; if(!v) return i && i.focus(); return dene(d.bldene, v); }
    if(d.bloneri){ const i = document.getElementById('bl-klasor'); if(i) i.value = d.bloneri; return; }
    if(d.bldkaydet){
      const v = id => { const i = document.getElementById(id), x = i ? i.value.trim() : ''; if(i && i.type === 'password') i.value = ''; return x; };
      try{ drive = await zarfAl('/api/v2/drive/settings', {istemci_kimligi:v('bl-d-kimlik'), istemci_sirri:v('bl-d-sir'), api_anahtari:v('bl-d-api'), uygulama_no:v('bl-d-no')}); driveMesaj = T('bl_d_kayitli'); }
      catch(err){ driveMesaj = err.message || T('bl_d_olmadi'); }
      return yenile();
    }
    if(d.bldkendi){
      try{ drive = await zarfAl('/api/v2/drive/settings', {kendi: d.bldkendi === '1'}); driveMesaj = ''; }
      catch(err){ driveMesaj = T('bl_d_olmadi'); }
      return yenile();
    }
    if(d.bldbagla){
      const w = window.open('about:blank', '_blank');  // opened inside the click, so no pop-up blocker; Google's page goes into it
      try{ const r = await zarfAl('/api/v2/drive/connect', {dil:A.dil}); if(w) w.location = r.url; driveMesaj = ''; drive = {...drive, durum:'bekliyor', hata:''}; driveBekle(); }
      catch(_){ if(w) w.close(); driveMesaj = T('bl_d_olmadi'); }
      return yenile();
    }
    if(d.bldsec){
      const w = window.open('about:blank', '_blank'), proje = ($('#bl-d-proje') || {}).value || '';
      try{ const r = await zarfAl('/api/v2/drive/picker', {dil:A.dil}); drive = {...drive, proje}; driveKoken = r.koken; if(w) w.location = r.url; driveMesaj = ''; }
      catch(_){ if(w) w.close(); driveMesaj = T('bl_d_olmadi'); }
      return yenile();
    }
    if(d.bldkaldir){
      t.disabled = true;
      try{ const r = await zarfAl('/api/v2/drive/remove', {}); driveMesaj = T(r.iptal === 'yapilamadi' ? 'bl_d_kalktiYarim' : 'bl_d_kalkti'); }
      catch(_){ driveMesaj = T('bl_d_olmadi'); }
      await driveYukle(); return yenile();
    }
    if(d.blgtbagla){
      const w = window.open('about:blank', '_blank');  // opened inside the click, so no pop-up blocker
      try{ const r = await zarfAl('/api/v2/calendar-google/connect', {dil:A.dil}); if(w) w.location = r.url; gtMesaj = ''; gtakvim = {...gtakvim, durum:'bekliyor'};
        let n = 0; const iz = setInterval(async () => { await takvimYukle(); if(gtakvim.durum !== 'bekliyor' || ++n > 150) clearInterval(iz); yenile(); }, 2000); }
      catch(_){ if(w) w.close(); gtMesaj = T('bl_d_olmadi'); }
      return yenile();
    }
    if(d.blgtkaldir){
      t.disabled = true;
      try{ await zarfAl('/api/v2/calendar-google/remove', {}); gtMesaj = T('bl_gt_kalkti'); }
      catch(_){ gtMesaj = T('bl_d_olmadi'); }
      await takvimYukle(); return yenile();
    }
    if(d.blgozat){  // G40: the computer's own folder window; typing a path stays for those who want it
      t.disabled = true;
      try{ const r = await post('/api/v2/data-folder', {islem:'gozat', baslangic:($('#bl-klasor') || {}).value || ''}); const i = $('#bl-klasor'); if(r.klasor && i) i.value = r.klasor; }
      catch(err){ klasorMesaj = err.message; yenile(); }
      t.disabled = false; return;
    }
    if(d.blklasor){
      const v = ($('#bl-klasor') || {}).value || '';
      t.disabled = true;
      try{ const sec = onay => post('/api/v2/work-folder', {islem:'sec', klasor:v, ...(onay ? {onay:true} : {})});
        // Tur 22 fix 8: a folder with other work in it is used only after the person says so
        const r = await sec(false).catch(err => (err.veri || {}).klasor_uyari === 'dolu' && confirm((T('bl_klasorUyari') || {}).dolu) ? sec(true) : Promise.reject(err)); klasorMesaj = T('bl_klasorTamam', r.dosya); klasor = {...klasor, klasor:r.klasor}; }
      catch(err){ const u = (err.veri || {}).klasor_uyari; klasorMesaj = u ? (T('bl_klasorUyari') || {})[u] + ' ' + T('bl_klasorYeni') + ' ' + (err.veri.oneri || [])[0] : err.message; if(u) klasor = {...(klasor || {}), oneri: err.veri.oneri}; }
      return yenile();
    }
  }
};
})();
