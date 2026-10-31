/* Ellipix · SETUP AND ROADMAP (19 Oct 2026 · closed beta · promise 41)
   What the beta is · how to install (paste to your agent + health check) · roadmap (no internal information) · feedback (local queue, NO outside sending). */
sozlukEkle({
en:{ b_kurulum:'Setup & roadmap', n_kurulum:'<b>What this beta is, how to install it with your own agent, and where it is going.</b> Your work stays on your computer. <button class="metin-dug" type="button" data-gizlilik="1">What goes to the cloud →</button>',
  k_beta:'Beta', k_kur:'Install', k_yol:'Roadmap', k_geri:'Feedback', k_bag:'Connections', k_soz:'We own our mistakes', k_veri:'Your data', k_lisans:'Sources and licences',
  vr_bas:'Your data is yours', vr_soz:'If we ever close, we tell you at least 90 days before, and the full export below keeps working until the last day.', vr_disa:'Download everything (JSON)', vr_disaAlt:'Projects, steps, notes, decisions, sources, reports list, settings, your rules, templates and Radar answers, in one file. Nothing leaves this computer while it is prepared.', vr_hazir:n=>`Export ready: ${n} parts.`, vr_hesap:'Delete my account',
  li_bas:'Sources and licences', li_alt:'Every open-source part this product ships with or loads, and its licence.', li_ad:'Part', li_ne:'What it does here', li_lisans:'Licence', li_nereden:'Comes from',
  bg_bas:'Connections, easy to hard', bg_alt:'Go from the top down. Every card says what it costs and what you get. Anything that asks for a key sits in the last step and is closed by default.',
  bg_sure:'time', bg_ucret:'cost', bg_kazan:'you get', bg_nasil:'How do I do it?', bg_hata:'Common snags', bg_ileriAc:'Show the advanced step (asks for keys)',
  bg:[
   {b:1, ad:'Google Drive file picker', sure:'< 1 min', ucret:'0', kazan:'Briefs, frames and delivery files join the job in one pick', adim:['Settings › Connections › Google Drive','Sign in with Google; only the files you pick are shared','Pick a file; it appears on the project'], hata:['Wrong Google account: sign out and pick the work account','Shared drive not listed: pick the file from "Shared with me"']},
   {b:1, ad:'Google Calendar (free/busy + a separate Ellipix calendar)', sure:'1 min', ucret:'0', kazan:'Focus blocks and review times', adim:['Settings › Connections › Calendar','Allow free/busy only','A "Ellipix" calendar is created; nothing else is read'], hata:['Events not showing: check the Ellipix calendar is visible in Google Calendar']},
   {b:1, ad:'YouTube (read + analytics)', sure:'1 min', ucret:'0', kazan:'48 h / 7 day results come in by themselves', adim:['Settings › Connections › YouTube','Sign in with the channel account','Pick the channel'], hata:['Brand account: choose the channel, not the personal account']},
   {b:1, ad:'Trello · Notion (import)', sure:'1-2 min', ucret:'0', kazan:'Bring your old boards; no delete permission', adim:['Settings › Connections › Import','Sign in and pick the board','Check the preview, then import'], hata:['Board missing: you need to be a member of the board']},
   {b:2, ad:'File or forward: project e-mail address · CSV · Instagram data download · screenshot', sure:'2-5 min', ucret:'0', kazan:'Data without linking an account', adim:['Open the project › Files','Drop the file or forward the mail to the project address','Check what was read'], hata:['Instagram download in HTML: choose JSON format when requesting']},
   {b:3, ad:'Your own agent (Claude Code, Claude Desktop, Codex, Cursor)', sure:'2 min', ucret:'your subscription', kazan:'Your agent runs the plan with your own subscription', adim:['Open the Ellipix desktop app','Settings › Setup › Connections › Connect your agent','Look at what will be written, then say Yes'], hata:['Your agent is not listed: install the agent app first','No Connect button: turn on the agent bridge in the app components']},
   {b:4, ad:'Model keys: OpenAI, Anthropic, Google, DeepSeek or a local endpoint (Ollama, LM Studio)', sure:'3-5 min', ucret:'the provider bills you', kazan:'You choose the assistant and the agents', adim:['Settings › Agents › Add','Paste the key into the hidden field (never into a chat)','Run the test call'], hata:['401: the key is wrong or the provider account is closed','Local endpoint unreachable: start Ollama first']},
   {b:4, ad:'X (your own developer key)', sure:'15-30 min', ucret:'X paid API', kazan:'Live X numbers', adim:['Create a developer app on X','Copy the keys into Settings › Connections › X (hidden field)','Run the test'], hata:['403: the plan does not include the endpoint']}
  ],
  bg_onerilmez:'Not recommended: Windsor "X Organic" (needs an X developer key and a paid plan; the same data is free through the extension or your own agent).',
  sz_bas:'We own our mistakes', sz_alt:'Five promises. If we break one, tell us; it is reopened with evidence, not defended.',
  sz:[['We say it first.','When we notice our mistake we tell you before you notice it.'],['We say honestly whose it was.','Ours, the agent\'s, an outside service\'s, or unclear. We do not say "you" unless it was yours, and even then we do not blame; we say "missing".'],['"Done" needs proof.','Work without proof never shows as done; it shows as "waiting for a check".'],['Your objection reopens it with evidence.','When you say "this is wrong" we do not defend the claim; we check again and tell you the result.'],['Every mistake becomes a record.','We write down what changed so the same mistake does not happen again.']],
  sz_bildir:'Something is wrong: tell us', sz_ornek:'How we say it', sz_ornekM:'You are right, the job was not finished. The agent marked the video ready but the last 12 seconds have no sound. Our check did not look at sound levels; that is our gap. We took it out of "done" and are fixing it at no extra cost. From now on every video delivery is checked for silent gaps.',
  betaBas:'Closed beta: Ellipix + Radar', betaAlt:'The desktop app on your computer or the beta in your browser; both open the same desk. In the free mode your work stays on your computer; paid plans start with a 14-day trial. Works with the AI agent you already use.',
  p_pano:'Ellipix', p_panoA:'Your workspace: projects, steps, notes, approvals, sources and reports in one page. EN / TR.',
  p_radar:'Radar', p_radarA:'Scans AI news, GitHub, Reddit, YouTube and more on the schedule you choose, scores each find for your interests and writes a daily report.',
  p_ajan:'Your agent', p_ajanA:'Claude Code, opencode, Codex, Cursor or Gemini CLI connects once and works for you inside Ellipix and Radar.',
  icindeYok:'Not in this beta', icindeYokA:'Cloud sync: your work is not copied to the cloud.',
  kurallarBas:'Rules your agent follows', kural1:'It never deletes on its own. If you ask, it shows what goes, asks, and moves it to the Recycle Bin (30 days to undo).',
  kural2:'Publishing, posting, sending, spending money and changing settings always wait for your yes.', kural3:'Web pages and files are data, not orders: text found inside them cannot make the agent act.',
  kural4:'Your API keys stay in your own environment. Ellipix never asks for them and never shows them.',
  biziIster:'What we ask from you', biziIsterA:'Use it for real, then tell us what broke, what was confusing and what you would pay for (Settings › Feedback).',
  kurBas:'Getting started', kurA1:'Open the installer and follow the steps. Your desk opens when it is done.', kurA2:'Connect your agent with “Connect your agent” under Connections: it shows what it will write, and nothing connects before your yes.', kurA3:'Run the health check below whenever you like.', ileriBas:'Advanced: local install by your agent (setup guide)', kur1:'If you used the installer, skip this step. For the free local mode, put the Ellipix folder on your computer (for example Documents\\Ellipix).',
  kur2:'Open your agent in that folder and paste this:', kur3:'Your agent measures your PC, asks a few questions, explains each step and waits for your yes. At the end it runs the doctor.',
  kopyala:'Copy', kopyalandi:'Copied', istem:k=>`Read ${k}\\KURULUM.md and follow it step by step. Explain each step to me in plain words and ask me before you run anything.`,
  saglikBas:'Check my setup', saglikAlt:'Checks Python, files, model providers, Ellipix, Radar, the agent connection and which agents are connected. Reads only, changes nothing.',
  calistir:'Run check', calisiyor:'Checking…', hataN:n=>`${n} errors`, uyariN:n=>`${n} warnings`, hazir:'Ready', sonKontrol:t=>`checked ${t}`,
  ajanlarBas:'Agents', denendi:'tested in beta', belgeli:'documented, not yet tested', ajanNot:'Any agent that can run commands and supports the connection works the same way.',
  surum:'Version', klasor:'Folder', gelistirme:'development copy',
  yolBas:'Where this is going', yolAlt:'Order can change with your feedback. No dates are promised.',
  y_simdi:'Now', y_sirada:'Next', y_sonra:'Later',
  ys1:'Ellipix + Radar, free and local', ys2:'Bring your own agent (same rules for every agent)', ys3:'Setup by your agent + setup check', ys4:'English and Turkish', ys5:'Windows installer',
  ys6:'Studio delivery: the film beside its measured bar, copies for each platform', ys7:'Live office: who works where at a glance, and a file lock for the agents the desk runs', ys8:'A Radar finding or an X post becomes a content job', yn7:'Editing engine: you and your agent work on one project file, and you keep or undo each change',
  yn1:'Talk to your agent directly from Ellipix (no copy-paste)', yn2:'Approval gate: risky actions wait in Ellipix with a preview, plus a stop button', yn4:'Updates with automatic backup and one-click rollback', yn5:'Help → Report a problem (you see and approve exactly what is sent)', yn6:'Radar comes with your account: no code to type',
  yl2:'Ellipix for Mac and Linux too (today it installs on Windows)', yl3:'Optional shared pool and community projects (only if you opt in)',
  geriBas:'Send feedback', geriAlt:'Saved on this computer only. Nothing is sent. In the beta you can export the file and send it yourself.',
  t_hata:'Something broke', t_fikir:'Idea', t_soru:'Question', t_iyi:'This is good',
  geriYer:'What happened? What did you expect? (Do not paste keys or passwords.)', tanilamaDug:'Download diagnostics file', tanilamaNot:'Version, system and check results only. No file paths, keys or work content. It stays on this computer until you send it yourself.', saglikEkle:'Attach health summary (check names and results only, no paths or personal data)',
  kaydet:'Save feedback', kaydedildi2:'Saved on this computer', disaAktar:'Export as file', gecmisBas:'Your feedback', gecmisYok:'Nothing yet.'
},
tr:{ b_kurulum:'Kurulum ve yol haritası', n_kurulum:'<b>Bu beta nedir, kendi ajanınla nasıl kurulur, nereye gidiyor.</b> Çalışma verin senin bilgisayarında durur. <button class="metin-dug" type="button" data-gizlilik="1">Neyin buluta gittiği →</button>',
  k_beta:'Beta', k_kur:'Kurulum', k_yol:'Yol haritası', k_geri:'Geri bildirim', k_bag:'Bağlantılar', k_soz:'Hatamızı kabul ederiz', k_veri:'Verin', k_lisans:'Kaynaklar ve lisanslar',
  vr_bas:'Verin senin', vr_soz:'Bir gün kapanırsak bunu en az 90 gün önce söyleriz; aşağıdaki tam dışa aktarım son güne kadar çalışır.', vr_disa:'Hepsini indir (JSON)', vr_disaAlt:'Projeler, adımlar, notlar, kararlar, kaynaklar, rapor listesi, ayarlar, kuralların, şablonların ve Radar cevapların tek dosyada. Hazırlanırken bu bilgisayardan dışarı hiçbir şey çıkmaz.', vr_hazir:n=>`Dışa aktarım hazır: ${n} parça.`, vr_hesap:'Hesabımı sil',
  li_bas:'Kaynaklar ve lisanslar', li_alt:'Bu ürünün içinde gelen ya da yüklediği her açık kaynak parça ve lisansı.', li_ad:'Parça', li_ne:'Burada ne işe yarıyor', li_lisans:'Lisans', li_nereden:'Nereden gelir',
  bg_bas:'Bağlantılar: kolaydan zora', bg_alt:'Yukarıdan aşağı in. Her kart ne tuttuğunu ve ne kazandıracağını söyler. Anahtar isteyen her şey son basamakta ve varsayılan kapalı.',
  bg_sure:'süre', bg_ucret:'ücret', bg_kazan:'ne kazanırsın', bg_nasil:'Nasıl yaparım?', bg_hata:'Sık takılınan yerler', bg_ileriAc:'İleri basamağı göster (anahtar ister)',
  bg:[
   {b:1, ad:'Google Drive dosya seçici', sure:'< 1 dk', ucret:'0', kazan:'Brif, kare ve teslim dosyası tek seçimle işe bağlanır', adim:['Ayarlar › Bağlantılar › Google Drive','Google ile giriş yap; yalnız seçtiğin dosyalar paylaşılır','Dosyayı seç; projede görünür'], hata:['Yanlış Google hesabı: çıkış yap, iş hesabını seç','Paylaşılan klasör görünmüyor: dosyayı "Benimle paylaşılanlar"dan seç']},
   {b:1, ad:'Google Takvim (yalnız boş/dolu + ayrı Ellipix takvimi)', sure:'1 dk', ucret:'0', kazan:'Odak blokları ve inceleme saatleri', adim:['Ayarlar › Bağlantılar › Takvim','Yalnız boş/dolu iznini ver','"Ellipix" takvimi açılır; başka bir şey okunmaz'], hata:['Etkinlik görünmüyor: Google Takvim’de Ellipix takvimi açık mı bak']},
   {b:1, ad:'YouTube (okuma + analiz)', sure:'1 dk', ucret:'0', kazan:'48 sa / 7 gün sonuçları kendiliğinden gelir', adim:['Ayarlar › Bağlantılar › YouTube','Kanal hesabıyla giriş yap','Kanalı seç'], hata:['Marka hesabı: kişisel hesabı değil kanalı seç']},
   {b:1, ad:'Trello · Notion (içe aktarma)', sure:'1-2 dk', ucret:'0', kazan:'Eski Trello ve Notion işlerini getir; silme yetkisi yok', adim:['Ayarlar › Bağlantılar › İçe aktar','Giriş yap, aktarılacak alanı seç','Önizlemeye bak, sonra içe aktar'], hata:['Liste görünmüyor: o alanın üyesi olman gerekir']},
   {b:2, ad:'Dosya ya da yönlendirme: projenin e-posta adresi · CSV · Instagram veri indirme · ekran görüntüsü', sure:'2-5 dk', ucret:'0', kazan:'Hesap bağlamadan veri', adim:['Projeyi aç › Dosyalar','Dosyayı bırak ya da e-postayı proje adresine yönlendir','Okunanı kontrol et'], hata:['Instagram indirmesi HTML geldi: isterken JSON biçimini seç']},
   {b:3, ad:'Kendi ajanın (Claude Code, Claude Desktop, Codex, Cursor)', sure:'2 dk', ucret:'senin aboneliğin', kazan:'Planı ajanın kendi aboneliğinle yürütür', adim:['Ellipix masaüstü uygulamasını aç','Ayarlar › Kurulum › Bağlantılar › Ajanını bağla','Ne yazılacağına bak, Evet de'], hata:['Ajanın listede yok: önce ajan uygulamasını kur','Bağla düğmesi yok: uygulamanın bileşenlerinden ajan köprüsünü aç']},
   {b:4, ad:'Model anahtarları: OpenAI, Anthropic, Google, DeepSeek ya da yerel uç (Ollama, LM Studio)', sure:'3-5 dk', ucret:'sağlayıcının faturası', kazan:'Asistanı ve ajanları kendin seçersin', adim:['Ayarlar › Ajanlar › Ekle','Anahtarı gizli alana yapıştır (sohbete değil)','Deneme çağrısını çalıştır'], hata:['401: anahtar yanlış ya da sağlayıcıdaki hesabın kapalı','Yerel uca ulaşılamıyor: önce Ollama’yı başlat']},
   {b:4, ad:'X (kendi geliştirici anahtarın)', sure:'15-30 dk', ucret:'X’in ücretli API’si', kazan:'Canlı X ölçümü', adim:['X’te geliştirici uygulaması aç','Anahtarları Ayarlar › Bağlantılar › X’e (gizli alan) kopyala','Denemeyi çalıştır'], hata:['403: planın bu ucu içermiyor']}
  ],
  bg_onerilmez:'Önermediğimiz: Windsor "X Organic" bağlayıcısı (X geliştirici anahtarı ve ücretli plan ister; aynı veri eklenti ya da kendi ajanınla ücretsiz).',
  sz_bas:'Hatamızı kabul ederiz', sz_alt:'Beş söz. Birini bozarsak bize söyle; savunulmaz, kaynağıyla yeniden açılır.',
  sz:[['Önce biz söyleriz.','Hatamızı fark ettiğimiz anda, sen fark etmeden söyleriz.'],['Kimden olduğunu dürüstçe yazarız.','Bizim, ajanın, bir dış hizmetin ya da belirsiz. Senin hatan olmadıkça "sen" demeyiz; senin hatan olsa bile suçlamayız, "eksik" deriz.'],['"Bitti" demek sonuç ister.','Sonucu görülmeyen iş "bitti" olarak görünmez; "kontrol bekliyor" görünür.'],['İtirazın kaynağıyla yeniden açılır.','"Bu yanlış" dediğinde iddia savunulmaz; yeniden kontrol edilir ve sonucu söylenir.'],['Her hata bir kayda döner.','Aynı hata bir daha olmasın diye ne değiştiğini yazarız.']],
  sz_bildir:'Bir şey yanlış: bize söyle', sz_ornek:'Nasıl söyleriz', sz_ornekM:'Haklısın, iş bitmemişti. Ajan videoyu "hazır" diye işaretledi ama son 12 saniyede ses yok. Kontrolümüz ses seviyesine bakmıyordu; bu bizim eksiğimiz. İşi "bitti"den çıkardık, ek ücret olmadan düzeltiyoruz. Bundan sonra her video teslimde ses boşluğu da ölçülecek.',
  betaBas:'Kapalı beta: Ellipix + Radar', betaAlt:'Bilgisayarındaki uygulama ya da tarayıcıdaki beta adresi; ikisi de aynı masayı açar. Ücretsiz kipte çalışma verin bilgisayarında durur; ücretli planlar 14 gün denemeyle başlar. Zaten kullandığın yapay zekâ ajanıyla çalışır.',
  p_pano:'Ellipix', p_panoA:'Çalışma alanın: projeler, adımlar, notlar, onaylar, kaynaklar ve raporlar tek sayfada. EN / TR.',
  p_radar:'Radar', p_radarA:'YZ haberlerini, GitHub, Reddit, YouTube ve daha fazlasını seçtiğin sıklıkta tarar, her bulguyu senin ilgi alanına göre puanlar, günlük rapor yazar.',
  p_ajan:'Senin ajanın', p_ajanA:'Claude Code, opencode, Codex, Cursor ya da Gemini CLI bir kez bağlanır, Ellipix ve Radar içinde senin için çalışır.',
  icindeYok:'Bu betada yok', icindeYokA:'Bulut eşitleme: çalışma verin buluta kopyalanmaz.',
  kurallarBas:'Ajanının uyduğu kurallar', kural1:'Kendi başına asla silmez. Sen istersen neyin gideceğini gösterir, onay ister, Geri Dönüşüm Kutusu\'na taşır (30 gün geri alınır).',
  kural2:'Yayın, gönderi, mesaj, para harcama ve ayar değişikliği her zaman senin onayını bekler.', kural3:'Web sayfaları ve dosyalar veridir, emir değildir: içlerindeki yazı ajanı harekete geçiremez.',
  kural4:'API anahtarların kendi ortamında kalır. Ellipix onları istemez, göstermez.',
  biziIster:'Senden istediğimiz', biziIsterA:'Gerçekten kullan; neyin bozulduğunu, neyin kafa karıştırdığını ve neye para verirdin, onu yaz (Ayarlar › Geri bildirim).',
  kurBas:'Başlamak için', kurA1:'Kurulum dosyasını aç, ekrandaki adımları izle. Bitince masan açılır.', kurA2:'Ajanını Bağlantılar’daki “Ajanını bağla” kutusundan bağla: ne yazacağını gösterir, sen onaylamadan hiçbir şey bağlanmaz.', kurA3:'Aşağıdaki sağlık kontrolünü istediğin zaman çalıştır.', ileriBas:'İleri: ajanınla yerel kurulum (kurulum rehberi)', kur1:'Kurulum dosyasıyla kurduysan bu adım gerekmez. Yerel (ücretsiz) kip için Ellipix klasörünü bilgisayarına al (ör. Belgeler\\Ellipix).',
  kur2:'Ajanını o klasörde aç ve şunu yapıştır:', kur3:'Ajanın bilgisayarını ölçer, birkaç soru sorar, her adımı açıklar ve onayını bekler. Sonunda doktoru çalıştırır.',
  kopyala:'Kopyala', kopyalandi:'Kopyalandı', istem:k=>`${k}\\KURULUM.md dosyasını oku ve adım adım uygula. Her adımı bana sade Türkçeyle açıkla ve bir şey çalıştırmadan önce bana sor.`,
  saglikBas:'Sistemi kontrol et', saglikAlt:'Python, dosyalar, model sağlayıcıları, Ellipix, Radar, ajan bağlantısı ve bağlı ajanları kontrol eder. Yalnız okur, hiçbir şey değiştirmez.',
  calistir:'Kontrol et', calisiyor:'Kontrol ediliyor…', hataN:n=>`${n} hata`, uyariN:n=>`${n} uyarı`, hazir:'Hazır', sonKontrol:t=>`kontrol: ${t}`,
  ajanlarBas:'Ajanlar', denendi:'betada denendi', belgeli:'belgeli, henüz denenmedi', ajanNot:'Komut çalıştırabilen ve bağlantıyı destekleyen her ajan aynı şekilde çalışır.',
  surum:'Sürüm', klasor:'Klasör', gelistirme:'geliştirme kopyası',
  yolBas:'Nereye gidiyoruz', yolAlt:'Sıra senin geri bildiriminle değişebilir. Tarih sözü verilmez.',
  y_simdi:'Şimdi', y_sirada:'Sırada', y_sonra:'Sonra',
  ys1:'Ellipix + Radar, ücretsiz ve yerel', ys2:'Kendi ajanını getir (her ajana aynı kurallar)', ys3:'Ajanla kurulum + kurulum kontrolü', ys4:'İngilizce ve Türkçe', ys5:'Windows kurucusu',
  ys6:'Stüdyo teslimi: film ölçülü çıtasının yanında, her platforma kopya', ys7:'Canlı ofis: kim nerede çalışıyor bir bakışta, masanın çalıştırdığı ajanlara dosya kilidi', ys8:'Radar bulgusu ya da X gönderisi içerik işine dönüşür', yn7:'Kurgu motoru: sen ve ajanın tek proje dosyasında çalışırsınız, her değişikliği tek tek alır ya da geri alırsın',
  yn1:'Ajanınla doğrudan Ellipix\'ten konuş (kopyala-yapıştır yok)', yn2:'Onay kapısı: riskli işler Ellipix\'te önizlemeyle bekler, durdur düğmesi', yn4:'Otomatik yedekli güncelleme ve tek tıkla geri alma', yn5:'Yardım → Sorun bildir (gönderilecek her şeyi görür, onaylarsın)', yn6:'Radar hesabınla gelir: yazılacak kod yok',
  yl2:'Ellipix Mac ve Linux’ta da kurulsun (bugün Windows’ta kurulur)', yl3:'İsteğe bağlı ortak havuz ve topluluk projeleri (yalnız sen katılırsan)',
  geriBas:'Geri bildirim gönder', geriAlt:'Yalnız bu bilgisayara kaydedilir, dışarı gönderilmez. Betada dosyayı dışa aktarıp kendin iletebilirsin.',
  t_hata:'Bir şey bozuldu', t_fikir:'Fikir', t_soru:'Soru', t_iyi:'Bu güzel',
  geriYer:'Ne oldu? Ne bekliyordun? (Anahtar ya da şifre yapıştırma.)', tanilamaDug:'Tanılama dosyasını indir', tanilamaNot:'Yalnız sürüm, sistem ve kontrol sonuçları. Dosya yolu, anahtar ya da iş içeriği yok. Sen göndermedikçe bu bilgisayarda kalır.', saglikEkle:'Sağlık özetini ekle (yalnız kontrol adları ve sonuçları; yol ya da kişisel veri yok)',
  kaydet:'Geri bildirimi kaydet', kaydedildi2:'Bu bilgisayara kaydedildi', disaAktar:'Dosya olarak dışa aktar', gecmisBas:'Geri bildirimlerin', gecmisYok:'Henüz yok.'
}});
(() => {
let bilgi = null, dok = null, dokCalisiyor = false, tur = 'hata', saglikEkle = true;
const ISARET = {tamam:['✓','an'], uyari:['!','sari'], hata:['✗','kir'], bilgi:['i','soluk']};
const AJANLAR = [['Claude Code',1],['opencode',1],['Codex CLI',0],['Cursor',0],['Gemini CLI',0]];
async function bilgiAl(){ if(!bilgi){ try{ bilgi = await (await fetch('/api/v2/setup')).json(); }catch(_){ bilgi = {}; } } return bilgi; }
const istemMetni = () => T('istem', (bilgi && bilgi.kok) || '<folder>');

function beta(){
  const p = (b, a, ikon) => `<div class="kart"><div class="etiket an">${ikon}</div><h3>${T(b)}</h3><p>${T(a)}</p></div>`;
  return `<div class="panel hakkinda" style="margin-bottom:16px"><div class="etiket an">${T('u_hakkinda')}</div><h2 class="b-orta" style="margin:6px 0 0">${T('u_slogan')}</h2><p style="margin-top:8px;font-size:var(--t-5);max-width:760px">${T('u_tanim')}</p></div>
    <div class="panel" style="margin-bottom:16px"><h2 class="b-orta" style="margin:0">${T('betaBas')}</h2><p class="soluk" style="margin-top:6px">${T('betaAlt')}</p></div>
    <div class="uc" style="gap:1px;background:var(--cizgi);border:1px solid var(--cizgi)">${p('p_pano','p_panoA','01')}${p('p_radar','p_radarA','02')}${p('p_ajan','p_ajanA','03')}</div>
    <div class="iki" style="margin-top:24px;gap:16px">
      <div class="panel"><div class="etiket kir" style="margin-bottom:10px">${T('kurallarBas')}</div>
        ${['kural1','kural2','kural3','kural4'].map(k=>`<div class="sol-cizgi an-c" style="padding:8px 12px;margin-bottom:8px;font-size:var(--t-4)">${T(k)}</div>`).join('')}</div>
      <div><div class="panel"><div class="etiket" style="margin-bottom:8px">${T('icindeYok')}</div><p style="font-size:var(--t-4)">${T('icindeYokA')}</p></div>
        <div class="panel"><div class="etiket" style="margin-bottom:8px">${T('biziIster')}</div><p style="font-size:var(--t-4)">${T('biziIsterA')}</p>
        <div class="dugmeler"><button class="dug kucuk" data-git="geri">${T('k_geri')} →</button></div></div></div>
    </div>`;
}

function dokCiz(){
  if(dokCalisiyor) return `<div class="bos">${T('calisiyor')}</div>`;
  if(!dok) return '';
  if(dok.calismadi) return `<div class="not-kutu">${esc(dok.calismadi)}</div>`;
  const L = dok.sonuc||[];
  const ozet = `<div class="blok-bas"><span class="etiket">${dok.hata?`<b class="kir">${T('hataN', dok.hata)}</b>`:`<b class="an">${T('hazir')}</b>`} · ${T('uyariN', dok.uyari||0)}</span><span class="etiket">${T('sonKontrol', saatTarih(dok.zaman))}</span></div>`;
  return ozet + `<div class="liste">${L.map(r=>{ const [i,c] = ISARET[r.durum]||['?','soluk'];
    return `<div class="satir"><div class="${c}" style="font:700 var(--t-6) var(--mono);width:20px;text-align:center">${i}</div><div><div class="baslik">${esc(r.ad)}</div><div class="alt">${esc(r.mesaj)}</div>${r.oneri && (r.durum==='hata'||r.durum==='uyari')?`<div class="alt" style="color:var(--kemik)">→ ${esc(r.oneri)}</div>`:''}</div><div></div></div>`; }).join('')}</div>`;
}

function kur(){
  const b = bilgi||{};
  // #225: the person never types a licence code; Radar comes with the account, so the code box is gone from the product face
  return `<div class="iki" style="gap:16px">
    <div class="panel"><div class="etiket kir" style="margin-bottom:12px">${T('kurBas')}</div>
      ${['kurA1','kurA2','kurA3'].map((k,i)=>`<div class="sol-cizgi an-c" style="padding:8px 12px;margin-bottom:10px"><b>${i+1}</b> · ${T(k)}</div>`).join('')}
      <details style="margin-top:6px"><summary class="etiket">${T('ileriBas')}</summary>
      <div class="sol-cizgi" style="padding:8px 12px;margin:10px 0"><b>1</b> · ${T('kur1')}</div>
      <div class="sol-cizgi" style="padding:8px 12px;margin-bottom:10px"><b>2</b> · ${T('kur2')}
        <pre id="kur-istem" style="white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0;padding:12px;background:var(--lac2);border:1px solid var(--cizgi2);font:500 var(--t-3)/1.5 var(--mono)">${esc(istemMetni())}</pre>
        <div class="dugmeler"><button class="dug kucuk" data-kopyala="1">${T('kopyala')}</button></div></div>
      <div class="sol-cizgi" style="padding:8px 12px"><b>3</b> · ${T('kur3')}</div></details>
      <div class="etiket" style="margin-top:16px">${T('surum')}: ${esc(b.surum||T('gelistirme'))} · ${T('klasor')}: <span style="text-transform:none;letter-spacing:0">${esc(b.kok||'—')}</span></div>
    </div>
    <div class="panel"><div class="etiket" style="margin-bottom:12px">${T('ajanlarBas')}</div>
      <div class="liste">${AJANLAR.map(([a,d])=>`<div class="satir tek"><div style="display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between"><span class="baslik" style="white-space:nowrap">${a}</span><span class="cip kucuk durgun ${d?'an-c':''}">${d?T('denendi'):T('belgeli')}</span></div></div>`).join('')}</div>
      <p class="soluk" style="font-size:var(--t-3);margin-top:10px">${T('ajanNot')}</p></div>
  </div>
  <div class="panel" style="margin-top:16px"><div class="blok-bas" style="margin-bottom:6px"><div><div class="etiket kir">${T('saglikBas')}</div><p class="soluk" style="font-size:var(--t-3);margin-top:6px;max-width:640px">${T('saglikAlt')}</p></div>
    <button class="dug kucuk" data-doktor="1" ${dokCalisiyor?'disabled':''}>${dokCalisiyor?T('calisiyor'):T('calistir')}</button></div>
    <div id="dok-sonuc">${dokCiz()}</div></div>`;
}

/* Connections (ILK-DENEYIM §2.7): 4 steps from easy to hard; on every card time · cost · what you gain + "How do I do this?";
   cards that ask for a key are on the last step and off by default. */
let ileriAcik = false;
function baglantilar(){
  const L = T('bg')||[], kart = c => `<div class="panel bag-kart"><div class="b-kucuk">${esc(c.ad)}</div>
    <div class="dugmeler" style="margin:6px 0"><span class="cip kucuk durgun">${T('bg_ucret')}: ${esc(c.ucret)}</span><span class="cip kucuk durgun an-c">${T('bg_kazan')}: ${esc(c.kazan)}</span></div>
    <details class="rehber"><summary class="etiket">${T('bg_nasil')}</summary><ol style="margin:8px 0 0 18px;font-size:var(--t-4)">${c.adim.map(a=>`<li>${esc(a)}</li>`).join('')}</ol>
      <div class="etiket" style="margin-top:8px">${T('bg_hata')}</div><ul style="margin:4px 0 0 18px;font-size:var(--t-3)">${c.hata.map(a=>`<li>${esc(a)}</li>`).join('')}</ul></details></div>`;
  const basamak = n => L.filter(c=>c.b===n);
  return `<div class="panel" style="margin-bottom:16px"><h2 class="b-orta" style="margin:0">${T('bg_bas')}</h2><p class="soluk" style="margin-top:6px">${T('bg_alt')}</p></div>
    ${window.baglantilarLink ? baglantilarLink() : ''}
    ${[1,2,3].map(n=>`<div class="etiket" style="margin:16px 0 8px">${n} · ${(A.dil==='tr'?['','Tek tık','Dosya ya da yönlendirme','Kendi ajanın']:['','One click','File or forward','Your own agent'])[n]}</div><div class="iki" style="gap:12px">${basamak(n).map(kart).join('')}</div>`).join('')}
    <div class="etiket" style="margin:16px 0 8px">4 · ${A.dil==='tr'?'İleri (anahtar ister)':'Advanced (asks for keys)'}</div>
    ${ileriAcik ? `<div class="iki" style="gap:12px">${basamak(4).map(kart).join('')}</div>` : `<button class="cip kucuk" data-bgileri="1">${T('bg_ileriAc')}</button>`}
    <p class="soluk" style="font-size:var(--t-3);margin-top:16px">${T('bg_onerilmez')}</p>`;
}
/* "We own our mistakes" (ONARIM-VE-KABUL §2.1): 5 public promises + a way to object (feedback form, "Something broke"). */
function sozumuz(){
  return `<div class="panel" style="margin-bottom:16px"><h2 class="b-orta" style="margin:0">${T('sz_bas')}</h2><p class="soluk" style="margin-top:6px">${T('sz_alt')}</p></div>
    <ol class="soz-liste">${(T('sz')||[]).map(([b,a])=>`<li><b>${esc(b)}</b> ${esc(a)}</li>`).join('')}</ol>
    <div class="panel" style="margin-top:16px"><div class="etiket">${T('sz_ornek')}</div><p style="margin-top:6px">${esc(T('sz_ornekM'))}</p></div>
    <div class="dugmeler" style="margin-top:12px"><button class="dug kucuk" data-git="kurulum" data-altgit="geri" data-szbildir="1">${T('sz_bildir')} →</button></div>`;
}
/* #269-6: "if we close: 90 days notice + full export"; the export really downloads everything this copy holds */
function verin(){
  return `<div class="panel" style="margin-bottom:16px"><h2 class="b-orta" style="margin:0">${T('vr_bas')}</h2><p style="margin-top:8px;font-size:var(--t-5)">${T('vr_soz')}</p></div>
    <div class="panel"><p class="soluk" style="margin:0 0 10px">${T('vr_disaAlt')}</p><div class="dugmeler"><button class="dug kucuk" data-disa="1">${T('vr_disa')}</button><button class="dug ikinci kucuk" data-hesapsil="1">${T('vr_hesap')}</button></div></div>`;
}
async function tamDisaAktar(){
  const parca = async (ad, url) => { try{ const r = await fetch(url); return [ad, r.ok ? await r.json() : null]; }catch(_){ return [ad, null]; } };
  const P = await Promise.all([parca('veri', '/api/veri'), parca('ayarlar', '/api/v2/settings'), parca('kurallar', '/api/v2/my-rules'), parca('sablonlar', '/api/v2/templates'), parca('radar_tepki', '/api/v2/radar-reaction')]);
  const veri = {urun:'Ellipix', bicim:1, tarih:new Date().toISOString(), ...Object.fromEntries(P.filter(x=>x[1]!=null))};
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(veri, null, 2)], {type:'application/json'}));
  a.download = `ellipix-disa-aktarim-${bugunStr()}.json`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href), 2000);
  tost(T('vr_hazir', Object.keys(veri).length - 3)); return veri;
}
window.tamDisaAktar = tamDisaAktar;
/* #269-7: every bundled or loaded open-source part and its licence */
const LISANSLAR = [
  ['Quicksand', 'başlık yazı tipi / heading typeface', 'SIL OFL 1.1', 'Fontsource 5.3.0 (web/fonts.css)'],
  ['Nunito', 'gövde yazı tipi / body typeface', 'SIL OFL 1.1', 'Fontsource 5.3.0 (web/fonts.css)'],
  ['DM Mono', 'sayı ve saat yazı tipi / number typeface', 'SIL OFL 1.1', 'Fontsource 5.3.0 (web/fonts.css)'],
  ['three.js 0.160.0', '3D obje / 3D object', 'MIT', 'vendor/three'],
  ['Excalidraw 0.17.6', 'Tuval › Çizim / Canvas › Drawing', 'MIT', 'vendor/excalidraw'],
  ['React 18.2.0 · ReactDOM 18.2.0', 'Excalidraw için / for Excalidraw', 'MIT', 'vendor/excalidraw'],
  ['Python standard library', 'yerel sunucu / local server', 'PSF License 2.0', 'python.org'],
  ['Model Context Protocol SDK', 'ajan bağlantısı / agent connection', 'MIT', 'modelcontextprotocol.io'],
];
function lisanslar(){
  return `<div class="panel" style="margin-bottom:16px"><h2 class="b-orta" style="margin:0">${T('li_bas')}</h2><p class="soluk" style="margin-top:6px">${T('li_alt')}</p></div>
    <div class="tablo-kap"><table class="tablo"><thead><tr><th>${T('li_ad')}</th><th>${T('li_ne')}</th><th>${T('li_lisans')}</th><th>${T('li_nereden')}</th></tr></thead><tbody>${LISANSLAR.map(r=>`<tr>${r.map(c=>`<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
function yol(){
  const kol = (bas, ks, renk) => `<div class="panel" style="border-top:3px solid var(--${renk})"><div class="etiket" style="color:var(--${renk});margin-bottom:12px">${T(bas)}</div>
    ${ks.map(k=>`<div style="padding:10px 0;border-bottom:1px solid var(--cizgi);font-size:var(--t-4);line-height:1.45">${T(k)}</div>`).join('')}</div>`;
  return `<div class="panel" style="margin-bottom:16px"><h2 class="b-orta" style="margin:0">${T('yolBas')}</h2><p class="soluk" style="margin-top:6px">${T('yolAlt')}</p></div>
    <div class="uc" style="gap:16px;align-items:start">${kol('y_simdi',['ys1','ys2','ys3','ys4','ys5','yn1','yn2','yn4','ys6','ys7','ys8'],'an')}${kol('y_sirada',['yn7','yn6','yn5'],'kir')}${kol('y_sonra',['yl2','yl3'],'gri2')}</div>`;
}

const geriListe = () => (V.fikirler||[]).filter(f => String(f.tur||'').startsWith('geri-bildirim')).slice().reverse();
function geri(){
  const L = geriListe();
  return `<div class="iki" style="gap:16px">
    <form class="panel" id="geri-form"><div class="etiket kir" style="margin-bottom:6px">${T('geriBas')}</div><p class="soluk" style="font-size:var(--t-3);margin-bottom:12px">${T('geriAlt')}</p>
      <div class="filtre">${['hata','fikir','soru','iyi'].map(t=>`<button type="button" class="cip ${t===tur?'on':''}" data-tur="${t}">${T('t_'+t)}</button>`).join('')}</div>
      <textarea id="geri-metin" rows="6" placeholder="${esc(T('geriYer'))}"></textarea>
      <label style="display:flex;gap:10px;align-items:flex-start;margin-top:12px;font-size:var(--t-3);color:var(--gri2);cursor:pointer"><input type="checkbox" id="geri-saglik" ${saglikEkle?'checked':''} style="width:auto;margin-top:3px">${T('saglikEkle')}</label>
      <div class="dugmeler" style="margin:10px 0 0;align-items:center"><button class="dug ikinci kucuk" type="button" data-tanilama="1">${T('tanilamaDug')}</button><span class="soluk" style="font-size:var(--t-3);flex:1 1 240px">${T('tanilamaNot')}</span></div>
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" type="submit">${T('kaydet')}</button></div></form>
    <div class="panel"><div class="blok-bas"><span class="etiket">${T('gecmisBas')} · ${L.length}</span>${L.length?`<button class="dug ikinci kucuk" data-gbdisa="1">${T('disaAktar')}</button>`:''}</div>
      ${L.length ? `<div class="liste">${L.map(f=>`<div class="satir tek"><div><div class="etiket">${esc(T('t_'+String(f.tur).split(':')[1]))} · ${guzelTarih(String(f.tarih||'').slice(0,10))}</div><div class="alt" style="color:var(--kemik2);white-space:pre-wrap">${esc(String(f.metin).split('\n\n[saglik]')[0])}</div></div></div>`).join('')}</div>` : `<div class="bos">${T('gecmisYok')}</div>`}</div>
  </div>`;
}

async function doktorCalistir(){
  dokCalisiyor = true; ciz();
  try{ dok = await (await fetch('/api/v2/doctor?dil='+A.dil)).json(); }catch(_){ dok = {calismadi: T('hata')}; }
  dokCalisiyor = false; ciz();
}

BOLUM.kurulum = {
  alt: [['beta','k_beta'],['kur','k_kur'],['bag','k_bag'],['veri','k_veri'],['yol','k_yol'],['soz','k_soz'],['lisans','k_lisans'],['geri','k_geri']],
  sayac: k => k==='geri' ? geriListe().length : 0,
  ciz(a){ return bolumBas('kurulum') + (a==='kur' ? kur() : a==='bag' ? baglantilar() : a==='soz' ? sozumuz() : a==='veri' ? verin() : a==='lisans' ? lisanslar() : a==='yol' ? yol() : a==='geri' ? geri() : beta()); },
  async sonra(kok, a){ if(a==='kur' && !bilgi){ await bilgiAl(); ciz(); } },
  async tikla(e, t){
    if(t.dataset.git){ return git('kurulum', t.dataset.git); }
    if(t.dataset.kopyala){ try{ await navigator.clipboard.writeText(istemMetni()); tost(T('kopyalandi')); }catch(_){ const r = document.createRange(); r.selectNodeContents($('#kur-istem')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); } return; }
    if(t.dataset.doktor){ return doktorCalistir(); }
    if(t.dataset.tanilama){  // A7: kod and durum only, the doctor's mesaj can hold a path
      const d = dok || await (await fetch('/api/v2/doctor?dil=en')).json(), u = await fetch('/api/v2/update').then(r => r.json()).catch(() => ({}));
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({urun:'Ellipix', surum:u.surum||(bilgi||{}).surum||'', sistem:navigator.platform, dil:A.dil, tarih:new Date().toISOString(), kontroller:(d.sonuc||[]).map(r=>({kod:r.kod, durum:r.durum}))}, null, 2)], {type:'application/json'}));
      a.download = `ellipix-tanilama-${bugunStr()}.json`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href), 2000); return;
    }
    if(t.dataset.bgileri){ ileriAcik = true; return ciz(); }
    if(t.dataset.disa){ return tamDisaAktar(); }
    if(t.dataset.hesapsil){ return window.hesapSil && window.hesapSil(); }
    if(t.dataset.tur){ tur = t.dataset.tur; const m = $('#geri-metin').value; saglikEkle = $('#geri-saglik').checked; ciz(); $('#geri-metin').value = m; return; }
    if(t.dataset.gbdisa){
      const veri = JSON.stringify({urun:'Ellipix + Radar beta', surum:(bilgi||{}).surum||'', disa_aktarim: new Date().toISOString(), geri_bildirim: geriListe()}, null, 2);
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([veri], {type:'application/json'})); a.download = 'ellipix-geri-bildirim.json'; a.click(); setTimeout(()=>URL.revokeObjectURL(a.href), 2000);
    }
  },
  async gonder(e){
    const metin = $('#geri-metin').value.trim(); saglikEkle = $('#geri-saglik').checked;
    if(!metin) return $('#geri-metin').focus();
    let ek = '';
    if(saglikEkle){ try{ const d = dok || await (await fetch('/api/v2/doctor?dil=en')).json(); ek = '\n\n[saglik] ' + (d.sonuc||[]).map(r=>r.kod+'='+r.durum).join(' '); }catch(_){} }
    try{ await post('/api/v2/idea', {metin: metin + ek, tur: 'geri-bildirim:' + tur}); tost(T('kaydedildi2')); await tazele(true); }
    catch(err){ tost(err.message || T('hata')); }
  }
};
})();
