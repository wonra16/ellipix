/* Ellipix · product face helpers (WS-4): product sentence, skip link, tab title = page name, unknown address page.
   Loaded after every section file and before baslat(); wraps ciz()/git() the same way kopya.js wraps menuCiz(). */
sozlukEkle({
en:{ u_slogan:'Dream it; we will carry the rest together.', u_baslik:'Dream it; we will carry the rest together.', u_altbaslik:'Find the opportunity, turn it into a project, let your agents do it.',
  u_tanim:'Ellipix is a work system that runs the whole job, from researching an idea to delivering it, with a mixed team of people and AI agents; your money and your decisions stay with you.',
  u_atla:'Skip to content', u_yok:'This page does not exist', u_yokA:a=>`This page does not exist. The link may be old or mistyped.`, u_don:'Go to Today',
  u_hakkinda:'About Ellipix', u_sayfa:'Page', u_altMenu:'Main sections',
  u_eylem:'Action', e_radar_tara:'Run Radar now', e_yedek:'Back up now / restore a backup', e_tema:'Switch day / night', e_dil:'Türkçe’ye geç', e_yaz:n=>`Write to ${n}`, e_fikir:'Send an idea', e_kural:'Write a rule (My rules)', e_ajanlar:'Connections › Agents', e_kisayol:'Keyboard shortcuts', e_gorunum:'Switch founder / user view', e_sihirbaz:'Language and setup wizard',
  ks_bas:'Keyboard shortcuts', k_ara:'Search everything and run actions', k_bolum:'Go to the section with that number in the menu', k_tablo:'This table', k_kapat:'Close', k_kapatDug:'Close',
  a_bas:'Settings', a_ajanlar:'Agents', a_kural:'My rules', a_sihirbaz:'Language, agent name and sections', a_kurulum:'Setup and roadmap', a_ajanYok:'Agents (arrives with the work engine)',
  s_sirada:n=>`${n} queued`, s_calisan:n=>n===1?'1 agent working':`${n} agents working`, s_bos:'No agent is working now', s_ekibin:'Your team', s_bostaKisa:'free', s_bagliDegil:'not connected',
  b_bugun2:'Today', b_not:'Your own agent works on your own subscription; Ellipix charges you no AI fee.',
  hu_seviye:{bilgi:'Note', dikkat:'Heads up', dur:'Stop'}, hu_devam:'Continue anyway', hu_vazgec:'Cancel', hu_anladim:'Got it', hu_kapatSor:'Does this warning feel unnecessary? Turn it off?', hu_durdu:'Not sent. Nothing was saved.',
  be_bugun:'Open projects', be_projeler:'Find an idea on Radar', be_radar:'Add a topic to follow', be_bilgi:'Add a source', be_icerik:'Make content from a Radar find', be_kurallar:'Write a rule', be_ses:'See setup', be_belgeler:'See setup', be_arsiv:'Back to Today', be_kontrol:'See setup', be_kurulum:'Back to Today', be_yonetim:'See setup',
  n_calisiyor:'Working…', n_uzun:'Still working. You can keep using the page.', n_yok:'No connection. Your changes are kept and sent when the connection is back.', n_kuyruk:n=>`${n} changes waiting to be sent`, n_red:n=>`${n} changes could not be saved here`, n_birak:'Set aside', n_dolu:n=>`${n} changes are waiting, more than this page keeps comfortably. All are kept; connect to send them.`, n_yer:'This browser has no room left to keep more offline changes. Connect before making more.', n_gonderildi:n=>`${n} waiting changes sent.`, n_hata:m=>`Could not save: ${m}. Nothing else changed.`, n_tekrar:'Try again', n_iptal:'Cancel',
  yol_bas:(n,m)=>`Getting started ${n}/${m}`, yol_s:['Account','Your field','First plan','Who runs it','First job done'],
  a_veri:'Your data and our promise', ky_simdi:q=>`Tell the queue: “${q}” · do it now`, ky_kuyruk:q=>`Tell the queue: “${q}” · add to the queue`, ky_plan:q=>`Tell the queue: “${q}” · plan it first`, ky_eklendi:p=>`Added to the queue of ${p}.`, ky_projeYok:'Open a project first; the request joins its queue.', ky_eylem:'Queue',
  on_bas:'This cannot be undone', on_metin:t=>`“${t}” cannot be undone after you press it. Go ahead?`, on_evet:'Yes, do it', on_hayir:'Cancel',
  a_hesap:'Delete my account', hs_bas:'Delete my account', hs_1:'What happens: your personal data (name, e-mail, notes, files, keys) is deleted or made anonymous. Your jobs and decisions stay in the archive only as an event skeleton (date, kind, no content), so the history of a team does not break.', hs_anladim:'I understand', hs_2:n=>`To confirm, type ${n}`, hs_kelime:'DELETE', hs_sil:'Delete my account', hs_vazgec:'Cancel', hs_kapali:'Not available in this copy. In your account it is under Settings › Account; your data is not touched here.', hs_tamam:'Your account deletion request is in. You get an e-mail when it is done.',
  b_calisma:'Workspace', n_calisma:'<b>Your work on the canvas.</b> Pick a project on the left; F opens the canvas full screen.', d_gelen:'Inbox', d_alan:'Workspace', d_gelenler:'Incoming', d_bugunOzet:'Today', d_daha:'More', d_yeni:'+ New project', d_tuval:'Canvas', d_ayrinti:'Details', d_projeYok:'No project yet: write your dream and the first plan opens here.', d_hayal:'Write your dream', d_kutuphane:'Files', d_dahaProje:n=>`+${n} more projects`, d_tumProjeler:'All projects', d_alanKisa:'Space', e_ekle:'Add',
  isk_adlar:['Intent','Questions','Plan','Cards','Production','Check','Delivery','Result'], isk_bas:'The 8 steps of this job', isk_sen:'your approval',
  b_proje:'Project', d_projelerim:'My projects', d_sonProjeler:'Recent projects', d_tumProjeler:n=>`All projects (${n})`, d_menu:'Menu', d_yeniIs:'New job',
  ak_disarac:'Outside tool', ak_kopru:'connected, but it cannot reach Ellipix yet: see Connections', ak_bagli:'connected', ak_hazir:a=>`${a} · ready`, ak_yok:'No agent connected', ak_bagla:'Connect one: your plans still work without it', ak_kilitli:'connected, cannot answer yet', ak_calisiyor:m=>`working on: ${m}`, ak_sirada:n=>`${n} waiting`, ak_bakiliyor:'Checking your agent…',  // Tur 3 path bar: My projects / <project>
  yan_ozet:'Summary',
  nasilCalisir:'How does it work?', by_bugun:'When your agents or projects need a decision or an approval from you, it lines up here, most urgent first.', by_projeler:'Every project moves through stages: idea, plan, work, delivery. Open a project and write the first step; your agent suggests the next one.', by_radar:'Radar scans the sources you choose and brings what may matter to your work here, most important first.', by_bilgi:'Sources you read, save or your agent finds collect here and are reused in your projects.', by_icerik:'Post ideas from Radar or your projects become drafts here; nothing is shared until you approve it.', by_kurallar:'Each correction you make can become a rule; your agent follows these rules in the next job.', by_ses:'Sound files in the folder you connect are listed here and can be used in projects.', by_belgeler:'Files in the folder you connect are read here; your files stay on your computer.', by_arsiv:'Finished or stopped work is never deleted; it moves here and you can reopen it any time.', by_kontrol:'What you asked your agent for and the routines that run on a schedule show here; you can switch each one on or off.', by_kurulum:'Setup connects your agent, your folder and your apps once; after that everything runs on its own.', by_yonetim:'Members, devices and system health of the cloud account show here.',
  t_asistan:'✦ Assistant', t_paylas:'Share', t_paylasildi:'Link copied.', t_bekliyor:n=>`${n} changes are waiting for you`, t_isle:'Process now', t_yaz:n=>`Write to ${n}`, t_bildir:'Notify', t_butce:(a,b)=>`${a} / ${b}`, a_geri:'Feedback', t_tuvaleEklendi:p=>`Added to the canvas of ${p}.`, t_tuvalYok:'Open a project first.', t_odak:'Full screen (F)', t_odakYazi:'Full screen', t_odakCik:'Exit full screen · Esc', t_odakIpucu:'<kbd>F</kbd> for full screen, <kbd>Esc</kbd> to leave', t_ipucuKapat:'Close the hint',
  m_kanitli:'Proven ✓', m_bekliyor:'Delivered · proof pending', g_kaydedildi:'Saved.', g_geriAl:'Undo', g_alindi:'Undone; the change log keeps both.', g_olmadi:'Could not undo; nothing else changed.' },
tr:{ u_slogan:'Hayal et, gerisini birlikte yürütelim.', u_baslik:'Hayal et, gerisini birlikte yürütelim.', u_altbaslik:'Fırsatı bul, projeye çevir, ajanlarına yaptır.',
  u_tanim:'Ellipix, bir fikrin araştırılmasından teslimine kadar bütün işi insanlardan ve yapay zekâ ajanlarından oluşan karma bir ekiple yürüten çalışma sistemidir; paran ve kararın sende kalır.',
  u_atla:'İçeriğe atla', u_yok:'Böyle bir sayfa yok', u_yokA:a=>`Bu sayfa yok. Bağlantı eski ya da yanlış yazılmış olabilir.`, u_don:'Bugün’e git',
  u_hakkinda:'Ellipix nedir', u_sayfa:'Sayfa', u_altMenu:'Ana bölümler',
  u_eylem:'Eylem', e_radar_tara:'Radar’ı şimdi tara', e_yedek:'Yedek al / yedekten geri yükle', e_tema:'Gündüz / gece değiştir', e_dil:'Switch to English', e_yaz:n=>`${ek(n,'e')} yaz`, e_fikir:'Fikir gönder', e_kural:'Kural yaz (Kurallarım)', e_ajanlar:'Bağlantılar › Ajanlar', e_kisayol:'Klavye kısayolları', e_gorunum:'Kurucu / kullanıcı görünümü değiştir', e_sihirbaz:'Dil ve kurulum sihirbazı',
  ks_bas:'Klavye kısayolları', k_ara:'Her şeyde ara ve eylem çalıştır', k_bolum:'Menüde o numaradaki bölüme git', k_tablo:'Bu tablo', k_kapat:'Kapat', k_kapatDug:'Kapat',
  a_bas:'Ayarlar', a_ajanlar:'Ajanlar', a_kural:'Kurallarım', a_sihirbaz:'Dil, ajan adı ve bölümler', a_kurulum:'Kurulum ve yol haritası', a_ajanYok:'Ajanlar (iş motoruyla gelir)',
  s_sirada:n=>`sırada ${n}`, s_calisan:n=>`${n} ajan çalışıyor`, s_bos:'Şu an çalışan ajan yok', s_ekibin:'Ekibin', s_bostaKisa:'boşta', s_bagliDegil:'bağlı değil',
  b_bugun2:'Bugün', b_not:'Kendi ajanın kendi aboneliğinle çalışır; Ellipix senden yapay zekâ ücreti almaz.',
  hu_seviye:{bilgi:'Bilgi', dikkat:'Dikkat', dur:'Dur'}, hu_devam:'Yine de devam', hu_vazgec:'Vazgeç', hu_anladim:'Anladım', hu_kapatSor:'Bu uyarı sana gereksiz mi geliyor? Kapatayım mı?', hu_durdu:'Gönderilmedi; hiçbir şey kaydedilmedi.',
  be_bugun:'Projeleri aç', be_projeler:'Radar’da bir fikir bul', be_radar:'Takip edilecek konu ekle', be_bilgi:'Kaynak ekle', be_icerik:'Bir Radar bulgusundan içerik yap', be_kurallar:'Kural yaz', be_ses:'Kuruluma bak', be_belgeler:'Kuruluma bak', be_arsiv:'Bugün’e dön', be_kontrol:'Kuruluma bak', be_kurulum:'Bugün’e dön', be_yonetim:'Kuruluma bak',
  n_calisiyor:'Çalışıyor…', n_uzun:'Hâlâ çalışıyor. Sayfayı kullanmaya devam edebilirsin.', n_yok:'Bağlantı yok. Değişikliklerin saklanıyor, bağlantı gelince gönderilecek.', n_kuyruk:n=>`${n} değişiklik gönderilmeyi bekliyor`, n_red:n=>`${n} değişiklik bu masaya kaydedilemedi`, n_birak:'Kenara koy', n_dolu:n=>`${n} değişiklik bekliyor; bu çok fazla. Hepsi saklanıyor, göndermek için bağlan.`, n_yer:'Bu tarayıcıda çevrimdışı değişiklik saklayacak yer kalmadı. Yenilerini yapmadan önce bağlan.', n_gonderildi:n=>`Bekleyen ${n} değişiklik gönderildi.`, n_hata:m=>`Kaydedilemedi: ${m}. Başka hiçbir şey değişmedi.`, n_tekrar:'Yeniden dene', n_iptal:'İptal',
  yol_bas:(n,m)=>`Başlangıç yolu ${n}/${m}`, yol_s:['Hesap','Alanın','İlk plan','Planı yürüten','İlk iş bitti'],
  a_veri:'Verin ve sözümüz', ky_simdi:q=>`Kuyruğa söyle: “${q}” · şimdi yap`, ky_kuyruk:q=>`Kuyruğa söyle: “${q}” · sıraya ekle`, ky_plan:q=>`Kuyruğa söyle: “${q}” · önce planla`, ky_eklendi:p=>`${p} sırasına eklendi.`, ky_projeYok:'Önce bir proje aç; istek onun sırasına girer.', ky_eylem:'Sıra',
  on_bas:'Bu geri alınamaz', on_metin:t=>`“${t}” basınca geri alınamaz. Devam edeyim mi?`, on_evet:'Evet, yap', on_hayir:'Vazgeç',
  a_hesap:'Hesabımı sil', hs_bas:'Hesabımı sil', hs_1:'Ne olur: kişisel verin (ad, e-posta, notlar, dosyalar, anahtarlar) silinir ya da anonimleştirilir. İşlerin ve kararların arşivde yalnız olay iskeleti olarak kalır (tarih, tür, içerik yok); böylece ekibin geçmişi bozulmaz.', hs_anladim:'Anladım', hs_2:n=>`Onaylamak için ${n} yaz`, hs_kelime:'SİL', hs_sil:'Hesabımı sil', hs_vazgec:'Vazgeç', hs_kapali:'Bu kopyada kapalı. Hesabında Ayarlar › Hesap altında; burada verine dokunulmadı.', hs_tamam:'Hesap silme isteğin alındı. Bitince e-posta gelecek.',
  b_calisma:'Çalışma alanı', n_calisma:'<b>İşin tuvalde.</b> Soldan bir proje seç; F tuşu tuvali tam ekran açar.', d_gelen:'Gelen kutusu', d_alan:'Çalışma alanı', d_gelenler:'Gelenler', d_bugunOzet:'Bugün özeti', d_daha:'Daha', d_yeni:'+ Yeni proje', d_tuval:'Tuval', d_ayrinti:'Ayrıntı', d_projeYok:'Henüz proje yok: hayalini yaz, ilk plan burada açılsın.', d_hayal:'Hayalini yaz', d_kutuphane:'Dosyalar', d_dahaProje:n=>`+${n} proje daha`, d_tumProjeler:'Bütün projeler', d_alanKisa:'Alan', e_ekle:'Ekle',
  isk_adlar:['Niyet','Sorular','Plan','Kartlar','Üretim','Kontrol','Teslim','Sonuç'], isk_bas:'Bu işin 8 adımı', isk_sen:'senin onayın',
  b_proje:'Proje', d_projelerim:'Projelerim', d_sonProjeler:'Son projeler', d_tumProjeler:n=>`Tüm projeler (${n})`, d_menu:'Menü', d_yeniIs:'Yeni iş',
  ak_disarac:'Dış araç', ak_kopru:'bağlı, ama Ellipix\'e henüz ulaşamıyor: Bağlantılar\'a bak', ak_bagli:'bağlı', ak_hazir:a=>`${a} · hazır`, ak_yok:'Ajan bağlı değil', ak_bagla:'Bağla: planların ajansız da çalışır', ak_kilitli:'bağlı, henüz cevap veremiyor', ak_calisiyor:m=>`şu an: ${m}`, ak_sirada:n=>`${n} iş sırada`, ak_bakiliyor:'Ajanına bakılıyor…',  // Tur 3 path bar: My projects / <project>
  yan_ozet:'Özet',
  nasilCalisir:'Nasıl çalışır?', by_bugun:'Ajanların ya da projelerin senden bir karar veya onay beklediğinde burada sıraya girer; en acil olan en üstte durur.', by_projeler:'Her proje aşamalardan geçer: fikir, plan, iş, teslim. Bir proje aç, ilk adımı yaz; ajanın sıradakini önerir.', by_radar:'Radar seçtiğin kaynakları tarar, işine yarayabilecek yenilikleri önem sırasıyla buraya getirir.', by_bilgi:'Okuduğun, kaydettiğin ya da ajanının bulduğu kaynaklar burada toplanır ve projelerinde yeniden kullanılır.', by_icerik:'Radar’dan ya da projelerinden çıkan paylaşım fikirleri burada taslağa döner; sen onaylamadan hiçbir şey paylaşılmaz.', by_kurallar:'Yaptığın her düzeltme bir kurala dönüşebilir; ajanın sonraki işte bu kurallara uyar.', by_ses:'Bağladığın klasördeki ses dosyaları burada listelenir ve projelerde kullanılabilir.', by_belgeler:'Bağladığın klasördeki dosyalar burada okunur; dosyaların bilgisayarında kalır.', by_arsiv:'Biten ya da durdurulan işler silinmez, buraya taşınır; istediğin zaman yeniden açabilirsin.', by_kontrol:'Ajanından istediklerin ve düzenli çalışan rutinler burada görünür; her birini açıp kapatabilirsin.', by_kurulum:'Kurulum ajanını, klasörünü ve uygulamalarını bir kez bağlar; sonra her şey kendiliğinden çalışır.', by_yonetim:'Bulut hesabındaki üyeler, cihazlar ve sistem sağlığı burada görünür.',
  t_asistan:'✦ Asistan', t_paylas:'Paylaş', t_paylasildi:'Bağlantı kopyalandı.', t_bekliyor:n=>`${n} değişiklik seni bekliyor`, t_isle:'Şimdi işle', t_yaz:n=>`${ek(n,'e')} yaz`, t_bildir:'Bildir', t_butce:(a,b)=>`${a} / ${b}`, a_geri:'Geri bildirim', t_tuvaleEklendi:p=>`${p} tuvaline eklendi.`, t_tuvalYok:'Önce bir proje aç.', t_odak:'Tam ekran (F)', t_odakYazi:'Tam ekran', t_odakCik:'Tam ekrandan çık · Esc', t_odakIpucu:'<kbd>F</kbd> ile tam ekran, <kbd>Esc</kbd> ile çık', t_ipucuKapat:'İpucunu kapat',
  m_kanitli:'Sonucu ekli ✓', m_bekliyor:'Teslim edildi · sonucu bekleniyor', g_kaydedildi:'Kaydedildi.', g_geriAl:'Geri al', g_alindi:'Geri alındı; değişiklik defterinde ikisi de duruyor.', g_olmadi:'Geri alınamadı; başka hiçbir şey değişmedi.' }
});
/* One formatter for step and question text on every surface: the data keeps its "KARAR:" / "SEN:" marker (rules use it),
   the screen never shows it (22 Oct). */
/* Tur 23: ONE step vocabulary (BILGI-MIMARISI.md): Intent · Questions · Plan · Cards · Production · Check · Delivery · Result.
   The project's stored stage (1..10, older data) and its cards place it on these eight; the canvas header and the
   project page draw the same strip. Steps 1, 3, 7 and 8 wait for the person (an ink dot), the rest are the agent's. */
const ISK_ESKI = [0, 1, 2, 2, 3, 4, 5, 6, 7, 7];
const ISK_SEN = new Set([0, 2, 6, 7]);
function iskelet8(p, oz){
  p = p || {}; const ad = (oz && oz.toplam != null) ? null : (p.adimlar || []);
  const toplam = oz && oz.toplam != null ? oz.toplam : ad.length, bitti = oz && oz.bitti != null ? oz.bitti : ad.filter(a => a.yapildi).length;
  let i = ISK_ESKI[Math.min(10, Math.max(1, +p.asama || 1)) - 1];
  const K = (oz && oz.kartlar || []).filter(k => !k.olcum && k.sutun !== 5);  // "did it work?" cards wait for time
  if(K.length){  // a plan's cards are the truth (owner 28 Oct: "05 Production" while 4/6 done and delivered)
    const acik = K.filter(k => k.durum !== 'bitti'), bekler = k => ['kabul_bekliyor', 'review_pending', 'bekliyor'].includes(k.durum);
    // Kontrol earns its tick only when no delivery still waits for its check (31 Oct jury: ticked while it waited)
    const son = acik.some(k => k.bekler === 'kontrol') ? 5 : 6;
    i = !acik.length ? 6 : acik.every(bekler) ? son : acik.every(k => k.sutun === 4) ? 5 : acik.length < K.length ? 4 : 3;
  }
  else{ if(toplam && i < 3) i = 3; if(bitti && i < 4) i = 4; if(toplam && bitti >= toplam && i < 5) i = 5; }
  if(p.durum === 'sonuc_bekleniyor') i = Math.max(i, 7);
  if(['tuttu', 'tutmadi'].includes(p.durum)) i = 8;
  return i;
}
window.iskelet8 = iskelet8;
/* a delivery that waits while other cards are still being made: the rail stays on making and also lights where it waits */
const iskeletBekleyen = oz => { const K = (oz && oz.kartlar || []).filter(k => k.durum !== 'bitti'); return K.some(k => k.bekler === 'kontrol') ? 5 : K.some(k => k.bekler === 'karar') ? 6 : -1; };
window.iskeletSerit = (p, oz) => { const n = iskelet8(p, oz), bk = iskeletBekleyen(oz);
  return `<ol class="asama-cizgi iskelet-serit" aria-label="${esc(T('isk_bas'))}">${T('isk_adlar').map((a, i) => `<li data-d="${i === bk && i > n ? 'simdi' : i < n ? 'bitti' : i === n ? 'simdi' : 'sirada'}"${i === n ? ' aria-current="step"' : ''}><i class="isk-no" aria-hidden="true">${i < n ? '✓' : String(i + 1).padStart(2, '0')}</i><span>${esc(a)}</span>${ISK_SEN.has(i) ? `<em class="nokta-i" title="${esc(T('isk_sen'))}" aria-label="${esc(T('isk_sen'))}"></em>` : ''}</li>`).join('')}</ol>`; };
/* Proof seal on a finished step (TASARIM-GOZU 3.1): proven in green, delivered without proof in yellow. */
function kanitMuhru(a){ return !a || !a.yapildi ? '' : `<span class="cip kucuk durgun muhur ${a.kanit ? 'an-c' : 'sari-c'}">${T(a.kanit ? 'm_kanitli' : 'm_bekliyor')}</span>`; }
/* Z-25 money in the Turkish way: 1.234,56 with the lira sign (EN pages: 1,234.56); one formatter everywhere */
function paraTL(x, kurus){ const n = Number(x); if(!isFinite(n)) return '';
  return new Intl.NumberFormat(typeof A !== 'undefined' && A.dil === 'en' ? 'en-GB' : 'tr-TR', {style:'currency', currency:'TRY', currencyDisplay:'narrowSymbol', minimumFractionDigits: kurus === false || Number.isInteger(n) ? 0 : 2, maximumFractionDigits: kurus === false ? 0 : 2}).format(n); }
/* bug hunt O11: the label goes (the card says it is a decision), the sentence still starts with a capital */
function soruMetni(m){ const s = String(m || ''), k = s.replace(/^\s*(KARAR|SORU|SEN|DECISION|QUESTION)\s*:\s*/i, ''); return k === s ? s : k.charAt(0).toLocaleUpperCase(typeof A !== 'undefined' && A.dil === 'en' ? 'en' : 'tr') + k.slice(1); }
(() => {
  // the product's own default name "Asistan" is a Turkish word: Turkish capitals, no foreign-name span
  const koru0 = window.adiKoru;
  if(typeof koru0 === 'function') window.adiKoru = function(){ if(AD() === 'Asistan') return; return koru0.apply(this, arguments); };
  // the old section id "lonca" left the product face: the section is "kurallar"; old links, saved tabs and the core's
  // own lists still say "lonca" (WS-1 request), so it stays a hidden alias that always lands on "kurallar"
  // old addresses that lost their own page (simple desk, ledger #280 + the "lonca" rename) land on their new place;
  // pages that only moved in the menu (#bilgi, #icerik, #kurallar, #kontrol...) keep their address and light their new group
  const ESKI = {lonca:'kurallar', gelen:'bugun', inbox:'bugun', ozet:'bugun', alan:'calisma', workspace:'calisma', ayar:'ayarlar', settings:'ayarlar', daha:'ayarlar'};
  window.ESKI_ADRES = ESKI;
  if(BOLUM.kurallar && !BOLUM.lonca) Object.defineProperty(BOLUM, 'lonca', {get: () => BOLUM.kurallar, enumerable: false, configurable: true});
  const yeniAd = b => ESKI[b] || b;
  { const [h0, ...r] = decodeURIComponent(location.hash.slice(1)).split('/'); if(ESKI[h0]) history.replaceState(null, '', '#' + [ESKI[h0], ...r.filter(() => h0 === 'lonca')].join('/')); }
  if(ESKI[yerel.al('pano2-sekme')]) yerel.koy('pano2-sekme', ESKI[yerel.al('pano2-sekme')]);
  // which copy is this (owner / sample / local)? asked once before the first draw; the theme and other choices depend on it
  const bas0 = window.baslat;
  window.baslat = async function(){ try{ const k = await (await fetch('/api/v2/copy')).json(); window.ROTA_KIP = k.kip; window.ROTA_KURUCU = !!k.kurucu; }catch(_){ window.ROTA_KIP = ''; }
    gorunumUygula(yerel.al('pano2-gorunum'));  // kurucu view only where the server says this is the founder's desk
    if(!location.hash){ yerel.koy('rota-acilis', '1'); history.replaceState(null, '', '#calisma'); }  // #298: the app opens on the live canvas (last tab, else the Taslak)
    const ilk = decodeURIComponent((location.hash || '').slice(1).split('/')[0]); yok = ilk && !BOLUM[ilk] ? ilk : '';
    // the offline queue sends once the page is drawn: a refresh it starts earlier painted Today over the address' page
    try{ return await bas0.apply(this, arguments); } finally { agDurum(); kuyrukGonder(); } };
  // skip link: first focusable element on the page (D3-19)
  const kok = document.getElementById('icerik');
  kok.setAttribute('tabindex', '-1');
  const atla = document.createElement('a');
  atla.href = '#icerik'; atla.className = 'atla'; atla.dataset.t = 'u_atla';
  atla.addEventListener('click', e => { e.preventDefault(); kok.focus(); });
  document.body.insertBefore(atla, document.body.firstChild);

  // unknown address: '#nonsense' used to open Today silently (D3-19)
  // decided when the desk starts, after every section file (and urun.js's own Workspace page) has registered
  let yok = '';
  const baslik = () => { document.title = (yok ? T('u_yok') : T('b_' + sekme)) + ' · Ellipix'; };  // tab title = page name (D3-18)
  const ciz0 = window.ciz, git0 = window.git, menu0 = window.menuCiz;
  window.ciz = async function(){
    // a draw still in flight when the address turned unknown (hashchange) must not paint over the honest page
    if(!yok){ const r = await ciz0.apply(this, arguments); if(yok) return window.ciz(); tekKirmizi(); bosEylem(); durumUyari(); baslik(); return r; }
    kok.dataset.tip = 'liste';
    kok.innerHTML = `<div class="panel bos-sayfa" role="alert"><h1 class="b-orta">${T('u_yok')}</h1><p class="soluk">${esc(T('u_yokA', yok))}</p>
      <div class="dugmeler"><button class="dug kucuk" data-git="bugun">${T('u_don')}</button></div></div>`;
    baslik();
  };
  // workspace-state warnings (too many projects, a huge job, done without proof): one inline card on Today, never a modal
  function durumUyari(){
    const H = window.hafifUyari; if(!H || sekme !== 'bugun' || kok.querySelector('.hu-satir')) return;
    baslangicYolu();
    const u = H.sec(H.durumTetik(V)); if(!u || u.seviye === 'dur') return;
    const d = document.createElement('div'); d.className = 'hu-satir hu-' + u.seviye; d.setAttribute('role', 'status');
    d.innerHTML = `<span class="etiket">${(T('hu_seviye')||{})[u.seviye]}</span><span>${esc(H.metni(u, A.dil))}</span><button class="cip kucuk" data-huanladim="${u.no}">${T('hu_anladim')}</button>`;
    d.querySelector('button').onclick = () => { H.isle(u.no, 'anladim'); d.remove(); };
    const bas = kok.querySelector('.alt-sekmeler') || kok.querySelector('.bolum-bas'); if(bas) bas.after(d); else kok.prepend(d); H.isle(u.no, 'gosterildi');
  }
  // ILK-DENEYIM 2.1 start path: shown on Today after the first run until all five are done
  function baslangicYolu(){
    const ilk = (A && A.ilk_deneyim) || null; if(!ilk || ilk.atlandi || kok.querySelector('.baslangic-yolu')) return;
    const p = (V.projeler||[]).find(x => x.id === ilk.proje);
    const ok = [true, !!(ilk.hedefler||[]).length, !!p, !!ilk.yurutucu && ilk.yurutucu !== 'later', !!(p && (p.adimlar||[]).some(a => a.yapildi))];
    const n = ok.filter(Boolean).length; if(n === ok.length) return;
    const d = document.createElement('div'); d.className = 'baslangic-yolu'; d.setAttribute('aria-label', T('yol_bas', n, ok.length));
    d.innerHTML = `<span class="etiket">${T('yol_bas', n, ok.length)}</span>${(T('yol_s')||[]).map((x,i)=>`<span class="cip kucuk durgun ${ok[i]?'an-c':''}">${ok[i]?'✓ ':''}${esc(x)}</span>`).join('')}`;
    const bas = kok.querySelector('.alt-sekmeler') || kok.querySelector('.bolum-bas'); if(bas) bas.after(d); else kok.prepend(d);
  }
  // every empty state offers one clear action (Z-13)
  const BOS_EYLEM = {bugun:['projeler','projeler'], projeler:['radar','onemli'], radar:['radar','konular'], bilgi:['bilgi','kaynaklar'], icerik:['radar','onemli'],
    kurallar:['kurallar','kurallarim'], ses:['kurulum','kur'], belgeler:['kurulum','kur'], arsiv:['bugun',''], kontrol:['kurulum','kur'], kurulum:['bugun',''], yonetim:['kurulum','kur']};
  /* Tur 3 empty state (§3.5), one pattern: one sentence, one filled action, one How-does-it-work link that opens a
     short explanation in place. tur: ilk (first time) · bitti (all done) · suzgec (filter empty) · izin (no permission).
     Never red. eylem: HTML of the action button. (Named bosDurum: yonetim.js already has a file-level bos().) */
  window.bosYardim = m => `<a class="yardim" href="#" data-bosyardim="1" aria-expanded="false">${T('nasilCalisir')}</a><p class="bos-yardim soluk" hidden>${m}</p>`;
  window.bosDurum = ({tur='ilk', baslik='', cumle='', eylem='', yardim=''} = {}) =>
    '<div class="bos bos-' + tur + '" role="status"><div class="bos-metin">' + (baslik ? '<b>' + baslik + '</b> ' : '') + cumle + '</div>' + eylem + (yardim ? bosYardim(yardim) : '') + '</div>';
  document.addEventListener('click', e => { const a = e.target.closest('[data-bosyardim]'); if(!a) return; e.preventDefault();
    const p = a.nextElementSibling; p.hidden = !p.hidden; a.setAttribute('aria-expanded', String(!p.hidden)); });
  // Tur 3 §3.5: every empty box ends as the bosDurum() pattern: one action button + "How does it work?" (by_<section>).
  // The action is filled unless the screen already has its one filled button (tekKirmizi rule), then it is outlined.
  function bosEylem(){
    const h = BOS_EYLEM[sekme]; if(!h) return;
    kok.querySelectorAll('.bos').forEach(b => { if(b.textContent.trim().length < 3) return;  // a "—" / "…" placeholder is not an empty state
      if(!b.querySelector('button.dug')){ const eski = b.querySelector('button'), sinif = 'dug kucuk bos-eylem' + (kok.querySelector('button.dug:not(.ikinci):not(.yesil):not(.tehlike):not([aria-pressed])') ? ' ikinci' : '');
        if(eski) eski.className = sinif; else b.insertAdjacentHTML('beforeend', ` <button class="${sinif}" data-git="${h[0]}"${h[1]?` data-altgit="${h[1]}"`:''}>${T('be_'+sekme)}</button>`); }
      if(!b.querySelector('a.yardim')) b.insertAdjacentHTML('beforeend', bosYardim(T('by_'+sekme))); });
  }
  // one filled main button per screen (approved "red diet", now ink): the core's tekAna; again here for what sonra() added
  const tekKirmizi = () => tekAna(kok);
  window.git = function(b, ...r){ yok = ''; return git0.call(this, yeniAd(b), ...r); };
  // an address typed or changed in the bar without a reload: unknown -> the honest page, known -> that section (main 4521399)
  addEventListener('hashchange', () => { const [h0, ha] = decodeURIComponent(location.hash.slice(1)).split('/'), h = yeniAd(h0); if(!h) return;
    // Tur 1: the same section with another sub-tab (#bilgi/kaynaklar -> #bilgi/raporlar) redraws too; it used to stay put
    if(!BOLUM[h]){ yok = h; window.ciz(); } else if(h !== sekme || yok || (ha && ha !== altSecili(h))) window.git(h, ha); });
  const menudeki = () => [...new Set([...gorunenBolumler(), 'ayarlar'].map(yeniAd))].filter(b => b !== 'tuval' && BOLUM[b]);  // the canvas opens from a project card
  window.menuCiz = function(){ if(typeof A !== 'undefined' && Array.isArray(A.bolumler)) A.bolumler = [...new Set(A.bolumler.map(yeniAd))]; if(sekme === 'lonca') sekme = 'kurallar'; const r = menu0.apply(this, arguments); agac(); baslik(); altCiz(); rozetler(); serit(); ustCubuk(); sigdir(); return r; };

  // 8-second "Undo" after every write (3-ekranlar #5, S10): the server answers each write with _degisiklik and
  // window.geriAl(id) (WS-1) reverts it; without that the toast is not shown.
  // light warning layer (ILK-DENEYIM 3): text about to be sent is checked first; Stop blocks, Heads up asks, Note informs
  function uyariKart(u){ return new Promise(ok => {
    const H = window.hafifUyari, d = document.createElement('div'); d.className = 'hu-kart hu-' + u.seviye; d.setAttribute('role', u.seviye==='dur' ? 'alertdialog' : 'dialog');
    const dug = u.seviye==='dur' ? `<button class="dug kucuk" data-hu="dogru">${esc(A.dil==='en'?u.yolEn:u.yolTr)}</button><button class="dug ikinci kucuk" data-hu="vazgec">${T('hu_vazgec')}</button>`
      : u.seviye==='dikkat' ? `<button class="dug kucuk" data-hu="dogru">${esc(A.dil==='en'?u.yolEn:u.yolTr)}</button><button class="dug ikinci kucuk" data-hu="yine">${T('hu_devam')}</button>`
      : `<button class="dug ikinci kucuk" data-hu="anladim">${T('hu_anladim')}</button>`;
    d.innerHTML = `<div class="kutu"><div class="etiket">${(T('hu_seviye')||{})[u.seviye]}</div><p>${esc(H.metni(u, A.dil))}</p><div class="dugmeler">${dug}</div></div>`;
    d.addEventListener('click', e => { const b = e.target.closest('[data-hu]'); if(!b) return; const ne = b.dataset.hu; d.remove();
      const r = H.isle(u.no, ne==='vazgec' ? 'dogru' : ne);
      if(r.sorKapat && confirm(T('hu_kapatSor'))) H.isle(u.no, 'kapat');
      ok(ne); });
    document.body.appendChild(d); H.isle(u.no, 'gosterildi'); d.querySelector('button').focus(); }); }
  window.uyariKart = uyariKart;
  const metinler = o => Object.entries(o||{}).flatMap(([k, v]) => typeof v === 'string' ? [v] : (v && typeof v === 'object' && !Array.isArray(v)) ? metinler(v) : []);
  // Z-03 progress after 1 s, a longer note after 10 s · Z-11 offline banner < 2 s and a write queue that survives a reload
  // · Z-22 a failed write says what happened and offers "Try again" (the server's own text is shown, never hidden)
  const postCekirdek = window.post, KUYRUK = 'rota-kuyruk';
  const tumKuyruk = () => { try{ return JSON.parse(localStorage.getItem(KUYRUK) || '[]'); }catch(_){ return []; } };
  // a browser keeps one store per address, and another desk may have stood on this port: its changes wait for it, never sent here
  let masaKimlik = '';
  const masaHazir = fetch('/api/v2/kimlik').then(r => r.json()).then(j => { masaKimlik = j.veri || ''; agDurum(); }).catch(() => {});
  const bizim = x => !x.m || !masaKimlik || x.m === masaKimlik;
  const kuyruk = () => tumKuyruk().filter(bizim);
  // F4: nothing is dropped; over 200 the person is told (agDurum), and a full browser store says so instead of losing it
  const kuyrukYaz = L => { try{ localStorage.setItem(KUYRUK, JSON.stringify([...tumKuyruk().filter(x => !bizim(x)), ...L])); serit2('ag-yer', ''); return true; }catch(_){ serit2('ag-yer', T('n_yer')); return false; } };
  const yeniAnahtar = () => (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : Date.now().toString(36) + '-' + Math.random().toString(36).slice(2);
  const SERIT_ROTA = {'ag-yok':'cevrimdisi', 'ag-suruyor':'ilerleme'};  // test hooks (Z-03, Z-11)
  function serit2(id, metin, dug){ let e = document.getElementById(id); if(!metin){ if(e) e.remove(); return; }
    if(!e){ e = document.createElement('div'); e.id = id; e.className = 'ag-serit'; e.setAttribute('role', 'status'); document.body.appendChild(e);
      if(SERIT_ROTA[id]) e.dataset.rota = SERIT_ROTA[id]; if(id === 'ag-suruyor') e.setAttribute('aria-busy', 'true'); }
    e.innerHTML = `<span>${esc(metin)}</span>${dug ? `<button class="cip kucuk" type="button">${esc(dug[0])}</button>` : ''}`; if(dug) e.querySelector('button').onclick = dug[1]; }
  // a change the desk refused cannot be "waiting": it says so and the person can set it aside (kept, not deleted)
  function kenaraKoy(){ const L = kuyruk(), red = L.filter(x => x.hata); try{ localStorage.setItem(KUYRUK + '-kenar', JSON.stringify([...JSON.parse(localStorage.getItem(KUYRUK + '-kenar') || '[]'), ...red])); }catch(_){ return; } kuyrukYaz(L.filter(x => !x.hata)); agDurum(); }
  function agDurum(){ const L = kuyruk(), r = L.filter(x => x.hata).length, n = L.length - r;
    serit2('ag-yok', navigator.onLine === false || n ? (navigator.onLine === false ? T('n_yok') : '') + (n ? ' ' + T(n > 200 ? 'n_dolu' : 'n_kuyruk', n) : '') : '');
    serit2('ag-red', r ? T('n_red', r) : '', [T('n_birak'), kenaraKoy]); }
  // zero loss (K-40): each write leaves the stored queue only once the server has it, so a reload or a closed tab
  // mid-send loses nothing (at worst one write is sent again); a write the server refused stays, marked, never dropped
  let gonderiyor = false;
  const kuyrukCikar = (q, yeni) => { const L = kuyruk(), j = L.findIndex(x => x.t === q.t && x.yol === q.yol && JSON.stringify(x.govde) === JSON.stringify(q.govde));
    if(j >= 0) yeni ? L.splice(j, 1, yeni) : L.splice(j, 1); kuyrukYaz(L); };
  // two tabs share the stored queue: one sends at a time (Web Locks), and each item's key (k) makes a repeat the same write
  function kuyrukGonder(){ return navigator.locks ? navigator.locks.request('rota-kuyruk', kuyrukGonder1) : kuyrukGonder1(); }
  async function kuyrukGonder1(){ await masaHazir; if(gonderiyor || navigator.onLine === false || !kuyruk().length) return; gonderiyor = true; let ok = 0;
    try{  // the writes were made offline, against older data: they go with the versions the desk has now (no false 409),
      // and one refused last time is tried again on this run (it is still the person's change)
      const s = await fetch('/api/v2/version').then(r => r.ok ? r.json() : {}).catch(() => ({}));
      surumKoy(surumBirlestir(surumler(), s)); kuyrukYaz(kuyruk().map(({hata, ...x}) => x));
      for(let q; (q = kuyruk().find(x => !x.hata)); ){
      try{ await postCekirdek(q.yol, q.govde, false, q.k); ok++; kuyrukCikar(q); }
      catch(e){ if(e instanceof TypeError) break; kuyrukCikar(q, {...q, hata: String(e.message || '')}); } } }
    finally{ gonderiyor = false; }
    agDurum(); if(ok){ tost(T('n_gonderildi', ok)); tazele(true); } }
  addEventListener('offline', agDurum); addEventListener('online', () => { agDurum(); kuyrukGonder(); });
  window.post = async function(yol, govde){
    const dug = document.activeElement && document.activeElement.tagName === 'BUTTON' && document.activeElement.closest('#icerik, .ust, #ilk, .hu-kart') ? document.activeElement : null;
    if(dug && dug.dataset.mesgul) throw new Error('mesgul');  // second press while the first is still on its way
    if(dug && geriDonulmez(dug, yol, govde) && !(await onayIste(dug.textContent.trim()))) throw new Error(T('hu_durdu'));
    if(dug){ dug.dataset.mesgul = '1'; dug.setAttribute('aria-busy', 'true'); dug.classList.add('mesgul'); }
    try{ return await agPost.apply(this, arguments); }
    finally{ if(dug){ delete dug.dataset.mesgul; dug.removeAttribute('aria-busy'); dug.classList.remove('mesgul'); } }
  };
  // #93 like Linear/Notion: an approval that can be undone is one click; delete / send / publish / pay asks first
  const GERI_DONULMEZ = /(\bsil\b|kalıcı|gönder|yayınla|paylaş(ıldı)?\b|öde|satın al|\bdelete\b|\bsend\b|publish|\bpay\b|purchase)/i;
  function geriDonulmez(dug, yol, govde){
    if(dug.dataset.geriDonulmez === '1' || dug.classList.contains('tehlike')) return true;
    if(String(yol).includes('hesap/sil')) return false;  // account deletion has its own two steps
    const kart = dug.closest('[data-tur], .satir, .panel'), tur = kart && kart.dataset ? String(kart.dataset.tur || '') : '';
    return /odeme|yayin|gonder|paylasim|silme/.test(tur) || GERI_DONULMEZ.test(dug.textContent || '');
  }
  function onayIste(ad){ return new Promise(ok => { const d = document.createElement('div'); d.className = 'hu-kart hu-dur'; d.setAttribute('role', 'alertdialog');
    d.innerHTML = `<div class="kutu"><div class="etiket">${T('on_bas')}</div><p>${esc(T('on_metin', kisalt(ad, 60)))}</p><div class="dugmeler"><button class="dug tehlike kucuk" data-on="1">${T('on_evet')}</button><button class="dug ikinci kucuk" data-on="0">${T('on_hayir')}</button></div></div>`;
    d.addEventListener('click', e => { const b = e.target.closest('[data-on]'); if(!b) return; d.remove(); ok(b.dataset.on === '1'); });
    document.body.appendChild(d); d.querySelector('[data-on="0"]').focus(); }); }
  async function agPost(yol, govde){
    const t1 = setTimeout(() => serit2('ag-suruyor', T('n_calisiyor')), 1000), t2 = setTimeout(() => { serit2('ag-suruyor', T('n_uzun'), [T('n_iptal'), () => window.post.iptal()]); const b = document.querySelector('#ag-suruyor button'); if(b) b.dataset.rota = 'iptal'; }, 10000);
    try{ const j = await postCekirdek.apply(this, arguments); serit2('ag-hata', ''); return j; }
    catch(e){
      if(e instanceof TypeError){ kuyrukYaz([...kuyruk(), {yol, govde, t: Date.now(), k: yeniAnahtar(), m: masaKimlik}]); agDurum(); throw e; }  // network: kept, sent later
      if(!e.kapali && !/kapal|closed|disabled/i.test(String(e.message)) && e.message !== T('hu_durdu'))  // an 'off here' answer already has its own card (EN 'Off in the sample…' got a second, red one)
       
        serit2('ag-hata', T('n_hata', e.message || T('hata')), [T('n_tekrar'), () => { serit2('ag-hata', ''); window.post(yol, govde).then(() => tazele(true)).catch(() => {}); }]);
      throw e;
    } finally { clearTimeout(t1); clearTimeout(t2); serit2('ag-suruyor', ''); }
  }
  // Z-03 reads too: a refresh the person asked for (tazele(true), after every write) shows progress after 1 s
  const tazele0 = window.tazele;
  window.tazele = async function(zorla){ if(!zorla) return tazele0.apply(this, arguments);
    const t = setTimeout(() => serit2('ag-suruyor', T('n_calisiyor')), 1000);
    try{ return await tazele0.apply(this, arguments); } finally { clearTimeout(t); if(!postCekirdek.suruyor()) serit2('ag-suruyor', ''); } };
  const post00 = window.post;
  window.post = async function(yol, govde){
    const H = window.hafifUyari;
    if(H && typeof H.metinTetik === 'function' && govde && !/kurallarim|radar-tepki|geri-al/.test(String(yol))){
      const u = H.sec(H.metinTetik(metinler(govde).join(' · ')).map(no => [no]));
      if(u){ const ne = await uyariKart(u);
        if(u.seviye==='dur' || ((u.seviye==='dikkat') && ne!=='yine')){ tost(T('hu_durdu')); throw new Error(T('hu_durdu')); } } }
    return post00.apply(this, arguments);
  };
  const post0 = window.post;
  window.post = async function(yol){ const j = await post0.apply(this, arguments);
    if(j && j._degisiklik && typeof window.geriAl === 'function' && !String(yol).includes('geri-al') && Date.now() - sonEl < 4000) geriAlBildir(j._degisiklik); return j; };
  Object.assign(window.post, postCekirdek);  // the core's post.suruyor() / post.iptal() (WS-12b) stay on the wrapped post
  // bug hunt #12: "Undo" only for what the person just did; page-open and background writes do not raise it
  var sonEl = 0; addEventListener('pointerdown', () => { sonEl = Date.now(); }, true); addEventListener('keydown', () => { sonEl = Date.now(); }, true);
  function geriAlBildir(id){
    let n = document.getElementById('geri-al'); if(!n){ n = document.createElement('div'); n.id = 'geri-al'; n.className = 'kapali-not geri-al'; n.setAttribute('role', 'status'); n.dataset.rota = 'geri-al'; document.body.appendChild(n); }
    n.innerHTML = `<span>${T('g_kaydedildi')}</span><button class="dug ikinci kucuk" type="button" data-rota="geri-al-dug">${T('g_geriAl')}</button>`;
    n.querySelector('button').onclick = async () => { n.classList.remove('on'); try{ await window.geriAl(id); tost(T('g_alindi')); }catch(_){ tost(T('g_olmadi')); } };
    if(window.tekBildirim) tekBildirim(n); n.classList.add('on'); clearTimeout(geriAlBildir.z); geriAlBildir.z = setTimeout(() => n.classList.remove('on'), 8000);
  }
  addEventListener('hashchange', () => { const n = document.getElementById('geri-al'); if(n) n.classList.remove('on'); });  // bug hunt #12: never follows you to another page

  /* ===== Simple desk (ledger #280, A + B's text box): five menu items (Today, Workspace with the project tree, Radar,
     Archive, Settings); every other section lives in the Workspace tree, under Settings or in the profile menu (moving
     table: paylasim/2026-10-22-tasarim/sade/SECENEKLER.md §7). A project opens straight on its canvas (the canvas room,
     inside the desk); F = the one full-screen layer. Ink buttons; red only for errors and things that cannot be undone. ===== */
  const sonProje = () => { const L = (V && V.projeler || []).filter(p => !['arsiv','tuttu','tutmadi'].includes(p.durum) && !p.gelen && p.id !== 'p-gelen');
    const kayitli = yerel.al('rota-son-proje'); return L.find(p => p.id === kayitli) || L.find(p => p.durum === 'yapiliyor') || L[0]; };
  window.sonProje = sonProje;
  // which main item a section belongs to (the menu lights that one); sections not listed belong to Today
  // Tur 23 (BILGI-MIMARISI.md) + 28 Oct owner: Radar, Archive and Connections keep their own places in the rail
  // as before Tur 23 ("yan tarafta bir sıkıntı yoktu"); every old address still opens
  const GRUP = {yeni:['yeni'], bugun:['bugun'], projeler:['calisma','tuval','projeler','proje','icerik'], radar:['radar','rutinler'], bilgi:['bilgi','ses','belgeler'],
    arsiv:['arsiv'], baglantilar:['baglantilar'], ayarlar:['ayarlar','ajanlar','tanima','kurallar','lonca','kontrol','kurulum','yonetim','hesap']};
  const grupBul = b => Object.keys(GRUP).find(g => GRUP[g].includes(b)) || 'bugun';
  window.menuGrubu = grupBul;
  BOLUM.calisma = {
    // "Workspace" is the last project's canvas (the room); with no project yet, one clear action: a blank project
    // #298: no project yet (or the Draft was the last tab) = the Draft: drawing and canvas on one screen, no project needed
    ciz(){
      const p = sonProje(), taslak = !p || yerel.al('ellipix-tuval-son') === 'taslak';
      if(!BOLUM.tuval) return `<div class="calisma-bos panel"><p>${T('d_projeYok')}</p><button class="dug kucuk" data-ekle="proje">${T('d_yeni')}</button></div>`;
      if(taslak) alt.tuval = 'taslak'; else { sonaKoy(p.id); alt.tuval = p.id; }
      return BOLUM.tuval.ciz();
    },
    sonra(k, a){ return BOLUM.tuval ? BOLUM.tuval.sonra(k, a) : undefined; }
  };
  // the last 3 projects opened, newest first (Radar's "Use" lists them): one small list beside 'rota-son-proje'
  function sonaKoy(id){ let L = []; try{ L = JSON.parse(yerel.al('rota-son-projeler') || '[]'); }catch(_){}
    yerel.koy('rota-son-proje', id); yerel.koy('rota-son-projeler', JSON.stringify([id, ...L.filter(x => x !== id)].slice(0, 3))); }
  window.sonProjeler = () => { let L = []; try{ L = JSON.parse(yerel.al('rota-son-projeler') || '[]'); }catch(_){} const s = sonProje();
    const ok = (V && V.projeler || []).filter(p => !['arsiv','tuttu','tutmadi'].includes(p.durum) && !p.gelen && p.id !== 'p-gelen');
    return [...new Set([...(s ? [s.id] : []), ...L, ...ok.map(p => p.id)])].map(id => ok.find(p => p.id === id)).filter(Boolean); };
  window.tuvalAc = id => { sonaKoy(id); git('tuval', id); };
  /* full screen of the workspace canvas: F toggles (not while typing), Esc and the always-visible top-right button leave.
     Before: a key pressed inside the canvas frame (tuval.html) never reached this page and the frame sent nothing, so after
     one click on the canvas neither F nor Esc worked, and the only button was hidden with the header. Now the frame
     passes F and Esc up as messages. The browser's own full screen (F11) is not used, so the two never fight.
     A one-time hint; closed once (or full screen used once) = never again. */
  const IPUCU = 'ellipix-calisma-tam-ipucu';
  function odakIpucuGordu(){ return yerel.al(IPUCU) === '1'; }
  function odakIpucuKapat(){ yerel.koy(IPUCU, '1'); const t = document.getElementById('odakIpucu'); if(t) t.remove(); }
  /* ONE full-screen layer for the whole desk (#280 builds on it): html.odak. The workspace frame and the canvas room
     (#tvk, bolumler/tuval.js) both call window.tamEkran; one key listener, one exit button (#odakCik, top right). */
  const tamMi = () => document.documentElement.classList.contains('odak');
  const tamYer = () => sekme === 'calisma' || document.body.classList.contains('tv-tam');  // workspace or the open room
  let cikDug = null;
  window.tamEkran = ac => {
    const on = document.documentElement.classList.toggle('odak', ac ?? !tamMi());
    if(on){ odakIpucuKapat(); if(!cikDug){ cikDug = document.createElement('button'); cikDug.type = 'button'; cikDug.id = 'odakCik'; cikDug.className = 'dug kucuk odak-cikis'; cikDug.onclick = () => window.tamEkran(false); document.body.appendChild(cikDug); } cikDug.textContent = T('t_odakCik'); }
    dispatchEvent(new CustomEvent('tamekran', { detail: on }));
    return on;
  };
  const odakDegis = ac => window.tamEkran(ac);
  const yaziyor = t => t && (t.isContentEditable || (t.closest && t.closest('input,textarea,select,[contenteditable],dialog')));
  // capture phase on window: before the room's views and Excalidraw; never while typing
  addEventListener('keydown', e => { if(e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    if(e.key === 'Escape' && tamMi()){ e.preventDefault(); e.stopImmediatePropagation(); odakDegis(false); return; }
    if(tamYer() && e.key.toLowerCase() === 'f' && !yaziyor(e.target)){ e.preventDefault(); e.stopImmediatePropagation(); odakDegis(); } }, true);
  kok.addEventListener('click', e => { if(e.target.closest('[data-odak]')) odakDegis(); if(e.target.closest('[data-ipucu-kapat]')) odakIpucuKapat(); });
  addEventListener('message', e => { if(e.origin !== location.origin || !e.data || e.data.rota !== 'odak' || !tamYer()) return;  // F / Esc pressed inside the frame
    if(e.data.cik){ if(tamMi()) odakDegis(false); } else odakDegis(); });

  const svg = d => `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
  const IKON = {bugun:'M12 4v2M12 18v2M4 12h2M18 12h2M6.3 6.3l1.4 1.4M16.3 16.3l1.4 1.4M6.3 17.7l1.4-1.4M16.3 7.7l1.4-1.4M12 8a4 4 0 100 8 4 4 0 000-8z',
    projeler:'M4 5h6v14H4zM14 5h6v8h-6z', bilgi:'M6 4h12v16H6zM9 8h6M9 12h6M9 16h3', calisma:'M4 5h7v6H4zM13 5h7v14h-7zM4 13h7v6H4z', radar:'M12 12l6-6M12 3a9 9 0 109 9M12 7a5 5 0 105 5',
    arsiv:'M4 5h16v4H4zM6 9v10h12V9M10 13h4', baglantilar:'M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3a4 4 0 005.7 5.7l1-1', ayarlar:'M12 9a3 3 0 100 6 3 3 0 000-6zM12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1'};
  window.MENU_IKON = IKON;
  /* Tur 3 PR 5 (§3.8): Today · My projects (pinned, at most 5; none pinned = the last 3 opened; then "All projects (N)") ·
     Knowledge · Content · Files · Radar · Archive · Connections · Settings. Pins live on the desk (ayarlar_v2.sabit_projeler). */
  const SABIT_SINIR = 5;
  const sabitler = () => Array.isArray(A && A.sabit_projeler) ? A.sabit_projeler : [];
  function agac(){
    const m = document.getElementById('menu'); if(!m) return;
    const P = (V && V.projeler || []).filter(p => !['arsiv','tuttu','tutmadi'].includes(p.durum) && !p.gelen && p.id !== 'p-gelen');
    const g = yok ? '' : grupBul(sekme), acikP = (sekme === 'tuval' || sekme === 'calisma') ? (alt.tuval || yerel.al('rota-son-proje')) : '';
    const rz = b => { let n = 0; try{ n = BOLUM[b] && BOLUM[b].rozet ? BOLUM[b].rozet() : 0; }catch(_){} return n ? `<span class="rz">${n}</span>` : ''; };
    const ana = (b, ad) => BOLUM[b] ? `<button data-b="${b}" class="ana-oge ${g===b?'on':''}"${g===b?' aria-current="page"':''} title="${esc(ad)}">${svg(IKON[b])}<span class="ad">${esc(ad)}</span>${b==='bugun'||b==='radar'?rz(b):''}</button>` : '';
    const nokta = p => (p.adimlar||[]).some(a => !a.yapildi && (a.usta||{}).durum === 'alindi') ? 'calisiyor' : (p.adimlar||[]).some(a => !a.yapildi && a.kim === 'sen') ? 'bekliyor' : '';
    const sabit = sabitler();
    const isaret = n => `<i class="${n === 'calisiyor' ? 'kare-i' : n === 'bekliyor' ? 'nokta-i' : 'bos-nokta-i'}" aria-hidden="true"></i>`;
    const proje = p => `<div class="agac-sat"><button class="agac-yaprak proje ${acikP===p.id?'on':''}" data-agactuval="${esc(p.id)}">${isaret(nokta(p))}<span class="ad">${esc(p.ad)}</span><i class="durum-nokta ${nokta(p)}" aria-hidden="true"></i></button><button class="agac-dah" data-sabitmenu="${esc(p.id)}" aria-haspopup="menu" aria-label="${esc(T('pl_sabitMenu', p.ad))}">⋯</button></div>`;
    const goster = sabit.length ? sabit.map(id => P.find(p => p.id === id)).filter(Boolean).slice(0, SABIT_SINIR) : (window.sonProjeler ? window.sonProjeler() : P).slice(0, 3);  // yonler/a-tuval.png: the last three, the rest under "All projects"
    // Tur 23 rail (yonler/a-tuval.png): Today · Projects · Radar · Knowledge, the recent projects (amber square = the agent is on it,
    // ink dot = it waits for your approval, ring = quiet), Settings. A name wraps to a second line rather than being cut.
    m.innerHTML = ana('bugun', T('b_bugun')) + ana('projeler', T('b_projeler')) + ana('radar', T('b_radar')) + ana('bilgi', T('b_bilgi'))
      + (goster.length ? `<div class="ray-grup" id="ray-son">${esc(T('d_sonProjeler'))}</div><div class="agac" role="group" aria-labelledby="ray-son">${goster.map(proje).join('')}`
        + (P.length > goster.length ? `<button class="agac-yaprak daha" data-b="projeler" data-agacalt="projeler"><span class="ad">${esc(T('d_tumProjeler', P.length))}</span></button>` : '') + `</div>` : '')
      + ana('arsiv', T('b_arsiv')) + ana('baglantilar', T('b_baglantilar'))
      + `<span class="ray-bosluk" aria-hidden="true"></span>` + ana('ayarlar', T('b_ayarlar'));
  }
  // ⋯ on a project (or a right click): Pin / Unpin. Saved on the desk, so a reload or another browser keeps the order.
  async function sabitle(id){
    // a pin whose project is gone (archived, removed) no longer takes one of the five places
    const P = (V && V.projeler || []).map(p => p.id), s = sabitler().filter(x => P.includes(x)), var_ = s.includes(id);
    if(!var_ && s.length >= SABIT_SINIR) return tost(T('pl_sabitSinir'));
    try{ const r = await post('/api/v2/settings', {sabit_projeler: var_ ? s.filter(x => x !== id) : [...s, id]}); A = {...A, ...(r.ayar || {}), dil:A.dil}; }
    catch(err){ return tost(err.message || T('hata')); }
    window.menuCiz(); tost(T(var_ ? 'pl_sabitKalkti' : 'pl_sabitlendi'));
  }
  function sabitMenu(id, yer){
    document.querySelectorAll('.sabit-menu').forEach(x => x.remove());
    const d = document.createElement('div'); d.className = 'sabit-menu profil-menu'; d.setAttribute('role', 'menu');
    d.innerHTML = `<button role="menuitem" data-sabitle="${esc(id)}">${esc(T(sabitler().includes(id) ? 'pl_sabitKaldir' : 'pl_sabitle'))}</button><button role="menuitem" data-sonmenu="${esc(id)}">${esc(T('pl_finish'))}</button>`;
    yer.after(d); d.querySelector('button').focus();
    d.addEventListener('click', e => { const b = e.target.closest('[data-sabitle]'); if(b){ d.remove(); sabitle(b.dataset.sabitle); }
      // 28 Oct: close/archive from the menu goes through the project page's own "Finish the work" (reasons + note, nothing deleted)
      const s = e.target.closest('[data-sonmenu]'); if(s){ d.remove(); window.projeOdak = s.dataset.sonmenu; git('projeler', 'projeler');
        let n = 0; const bekle = () => { const k = document.querySelector(`[data-son-ac="${CSS.escape(s.dataset.sonmenu)}"]`);  // the page draws after its data
          if(!k) return ++n < 30 && setTimeout(bekle, 100); k.click(); setTimeout(() => { const f = document.querySelector('[data-sonlandir]'); (f || k).scrollIntoView({block:'center'}); }, 50); };
        bekle(); } });
    d.addEventListener('keydown', e => { if(e.key === 'Escape'){ d.remove(); yer.querySelector('.agac-dah') && yer.querySelector('.agac-dah').focus(); } });
    setTimeout(() => document.addEventListener('click', function k(ev){ if(!d.contains(ev.target)){ d.remove(); document.removeEventListener('click', k); } }), 0);
  }
  window.projeSabitle = sabitle; window.yolCiz = ustCubuk;
  document.getElementById('menu').addEventListener('click', e => { const b = e.target.closest('[data-sabitmenu]'); if(!b) return; e.preventDefault(); e.stopPropagation(); sabitMenu(b.dataset.sabitmenu, b.closest('.agac-sat')); }, true);
  document.getElementById('menu').addEventListener('contextmenu', e => { const b = e.target.closest('.agac-sat'); if(!b) return; e.preventDefault(); sabitMenu(b.querySelector('[data-sabitmenu]').dataset.sabitmenu, b); });
  document.getElementById('menu').addEventListener('click', e => {
    const a = e.target.closest('[data-agactuval],[data-agacalt],[data-b="calisma"]'); if(!a) return;
    if(a.dataset.agacalt){ alt[a.dataset.b] = a.dataset.agacalt; window.projeOdak = null; return; }  // core handler then opens the section on that tab
    e.stopPropagation(); document.getElementById('ray').classList.remove('acik');
    if(a.dataset.agactuval) return window.tuvalAc(a.dataset.agactuval);
    const p = sonProje(); return p ? window.tuvalAc(p.id) : git('calisma');
  }, true);

  // top bar: where you are (one line), Share, the Assistant (the Assistant panel: sade.js); the budget sits in the agent strip
  function ustCubuk(){
    const ust = document.querySelector('.ust'); if(!ust) return;
    const yol = document.getElementById('sayfa-yolu');
    if(yol){ const g = grupBul(sekme), p = (V && V.projeler || []).find(x => x.id === alt.tuval);
      const pj = sekme === 'proje' ? (V && V.projeler || []).find(x => x.id === alt.proje) : sekme === 'tuval' ? p
        : sekme === 'projeler' && window.projeOdak ? (V && V.projeler || []).find(x => x.id === window.projeOdak) : null;  // owner 29 Oct: a project page under Projects has its way back too  // Tur 3 §3.3: My projects / <name>
      yol.innerHTML = yok ? '' : pj ? `<button class="metin-dug yol-dug" data-yol="projeler">${esc(T('d_projelerim'))}</button> / <b>${esc(pj.ad)}</b>`
        : g === sekme || g === 'bugun' ? `<b>${esc(T('b_' + sekme))}</b>` : `<span>${esc(T('b_' + g))}</span> / <b>${esc(T('b_' + sekme))}</b>`;
      yol.onclick = e => { if(e.target.closest('[data-yol]')){ window.projeOdak = null; git('projeler', 'projeler'); } }; }
    if(document.getElementById('asistan-dug')){ document.getElementById('asistan-dug').textContent = T('t_asistan'); document.getElementById('paylas-dug').textContent = T('t_paylas'); return; }  // the language may have changed
    const sag = document.createElement('div'); sag.className = 'ust-sag';
    sag.innerHTML = `<button class="metin-dug" id="paylas-dug">${T('t_paylas')}</button>
      <button class="dug ikinci kucuk" id="asistan-dug" aria-haspopup="dialog" aria-controls="cekmece">${T('t_asistan')}</button>`;
    ust.appendChild(sag);
    document.getElementById('paylas-dug').onclick = async () => { try{ await navigator.clipboard.writeText(location.href); tost(T('t_paylasildi')); }catch(_){ tost(location.href); } };
    document.getElementById('asistan-dug').onclick = e => { e.stopPropagation(); if(typeof window.asistanPanel === 'function') return window.asistanPanel(); cekmeceAc(); };
  }
  /* "Delete my account" (KVKK page promises it): step 1 says what happens, step 2 asks for the word; the server
     deletes or anonymises personal data and keeps jobs/decisions as an event skeleton (route: WS-1 / WS-7). */
  window.hesapSil = () => hesapSil();
  function hesapSil(){
    const d = document.createElement('div'); d.className = 'hu-kart hu-dur'; d.setAttribute('role', 'alertdialog'); d.setAttribute('aria-label', T('hs_bas'));
    const adim1 = () => { d.innerHTML = `<div class="kutu"><div class="etiket">${T('hs_bas')}</div><p>${esc(T('hs_1'))}</p><div class="dugmeler"><button class="dug ikinci kucuk" data-hs="2">${T('hs_anladim')} →</button><button class="cip kucuk" data-hs="x">${T('hs_vazgec')}</button></div></div>`; };
    const adim2 = () => { d.innerHTML = `<div class="kutu"><div class="etiket">${T('hs_bas')}</div><label for="hs-onay">${esc(T('hs_2', T('hs_kelime')))}</label>
      <div class="mini-form" style="margin-top:8px"><input id="hs-onay" autocomplete="off"><button class="dug tehlike kucuk" data-hs="sil" disabled>${T('hs_sil')}</button></div><div class="dugmeler"><button class="cip kucuk" data-hs="x">${T('hs_vazgec')}</button></div></div>`;
      const i = d.querySelector('#hs-onay'), b = d.querySelector('[data-hs="sil"]'); i.oninput = () => { b.disabled = i.value.trim().toLocaleUpperCase(A.dil==='tr'?'tr':'en') !== T('hs_kelime'); }; i.focus(); };
    d.addEventListener('click', async e => { const b = e.target.closest('[data-hs]'); if(!b) return; const k = b.dataset.hs;
      if(k === 'x') return d.remove(); if(k === '2') return adim2();
      try{ await post('/api/v2/account/delete', {onay: T('hs_kelime')}); d.remove(); tost(T('hs_tamam')); }  // shared post(): version header, busy guard
      catch(_){ d.remove(); serit2('ag-hata', ''); tost(T('hs_kapali')); } });
    adim1(); document.body.appendChild(d); d.querySelector('button').focus();
  }
  // A2: the old "share to common pool" button is gone (scan agreement B1: read data never goes to a shared pool);
  // if any old card still renders it, it acts as "Make content with this" on that card
  document.addEventListener('click', e => { const k = e.target.closest('[data-katki]'); if(!k) return; e.preventDefault(); e.stopImmediatePropagation();
    const ic = (k.closest('.satir, .panel, .kart') || document).querySelector('[data-icac]'); if(ic) ic.click(); }, true);

  // menu shortcut badges: 1..7 open the main sections (Z-07)
  const anaMenu = () => [...document.querySelectorAll('#menu > button[data-b]')].filter(b => getComputedStyle(b).display !== 'none');
  function rozetler(){ anaMenu().slice(0, 7).forEach((b, i) => { if(!b.querySelector('.kisa')) b.insertAdjacentHTML('beforeend', `<kbd class="kisa" aria-hidden="true">${i+1}</kbd>`); }); }
  // agent strip under the menu: who works now, honestly (TASARIM-GOZU 3.1, owner complaint 21 Oct)
  // "Ekibin" (owner 22 Oct, Grok Bot pattern D4): every role as a character, what it does now in one line; budget on top
  /* Tur 23: one agent card at the bottom of the rail (SORUNLAR #20: four "free / not connected" tiles said nothing).
     It says who answers and what it does now, in one line: "Claude Code · ready", "working on: Cover text", or
     "No agent connected" with the way to connect. The same live source as the Assistant panel and Today. */
  let beyin = null, beyinZ = 0;
  async function beyinAl(){ if(Date.now() - beyinZ < 60000) return; beyinZ = Date.now();
    try{ const r = await fetch('/api/v2/assistant/brain?proje='); const j = await r.json(); if(r.ok && j.data){ beyin = j.data; serit(); } }catch(_){ } }
  window.ajanSeritTazele = () => { beyinZ = 0; beyinAl(); };  // Connections or New job just changed who can answer
  function serit(){
    let e = document.getElementById('ajan-serit'); if(!e){ e = document.createElement('div'); e.id = 'ajan-serit'; e.className = 'ajan-serit'; e.setAttribute('aria-live', 'polite'); const alt = document.querySelector('.ray .alt'); alt.parentNode.insertBefore(e, alt); }
    beyinAl();
    const ad = (V && V.projeler || []).flatMap(p => (p.adimlar||[]).filter(a => !a.yapildi && a.kim !== 'sen' && !['atlandi','bekletildi','iptal'].includes(a.durum)));
    const L = ad.filter(a => (a.usta||{}).durum === 'alindi'), sira = ad.filter(a => (a.usta||{}).durum === 'sirada').length;
    const canli = (window.CANLI_LISTE || []).map(r => r.title), simdi = canli[0] || (L[0] && L[0].metin) || '';
    // the brain's answer is the one truth once it is here: a message the desk marked read says nothing about an agent
    const s = beyin && beyin.secilen, k = (beyin && beyin.kurulum) || {}, kilitli = !s && ['abonelik', 'dis_ag'].includes(k.yol);
    const temas = V && V.ajan_temas;  // an agent reached Ellipix just now, also one that came with its own key
    const bagli = !!(s || temas || canli.length || (beyin ? false : V && V.ajan_okuyan));
    const ad1 = s ? s.ad : kilitli ? k.ad : temas ? (temas === 'outside_tool' ? T('ak_disarac') : temas) : bagli ? AD() : T('ak_yok');
    const kopruYok = bagli && beyin && beyin.kopru === false;
    const alt = simdi ? T('ak_calisiyor', simdi) : kilitli ? T('ak_kilitli') : kopruYok ? T('ak_kopru') : !beyin && V && V.ajan_okuyan === undefined ? T('ak_bakiliyor') : bagli ? (sira ? T('ak_sirada', sira) : T('ak_bagli')) : T('ak_bagla');
    e.innerHTML = `<button type="button" class="ajan-kart-ray${simdi ? ' calisiyor' : ''}" data-seritrol="${bagli ? 'ekip' : 'bagla'}" aria-label="${esc(ad1 + ' · ' + alt)}">
      <span class="ak-ust"><i class="${simdi ? 'kare-i' : bagli && !kopruYok ? 'yesil-i' : 'bos-nokta-i'}" aria-hidden="true"></i><b>${esc(ad1)}</b></span><span class="ak-alt">${esc(alt)}</span></button>`;
  }
  // the menu never scrolls (owner 26 Oct: "scrolling down does not suit it at all"): the project rows are the one part
  // whose length varies, so the menu shows as many as the window holds (the open one always) and "All projects (N)"
  // keeps the rest one click away; only when no project row is left to give does the team fold to a row of faces,
  // and last (the app's 600 px floor) search becomes an icon on the logo row
  function sigdir(){ const r = document.querySelector('.ray'), n = r && r.querySelector('nav'); if(!n) return;
    const tasar = () => n.scrollHeight > n.clientHeight + 1;
    r.classList.remove('sik', 'sik2'); n.querySelectorAll('.agac-sat[hidden]').forEach(x => { x.hidden = false; });
    const satir = [...n.querySelectorAll('.agac-sat')].filter(x => !x.querySelector('.on')).reverse();
    while(tasar() && satir.length) satir.shift().hidden = true;
    if(tasar()) r.classList.add('sik');
    if(tasar()) r.classList.add('sik2'); }
  addEventListener('resize', sigdir); const rayEl = document.querySelector('.ray'); if(rayEl && window.ResizeObserver) new ResizeObserver(sigdir).observe(rayEl);  // the window's height reaches the rail as its own size
  new MutationObserver(sigdir).observe(document.documentElement, {attributes: true, attributeFilter: ['class', 'data-oda']});
  window.seritCiz = () => { serit(); sigdir(); };
  document.addEventListener('click', e => { const b = e.target.closest('[data-seritrol]'); if(!b) return;
    if(b.dataset.seritrol === 'bagla') return window.ayarAc ? ayarAc('ajan') : git('ayarlar', 'ajan');
    if(window.asistanPanel){ const c = document.getElementById('cekmece'); if(!(c && c.classList.contains('acik'))) asistanPanel(); } });
  // Ctrl+K: actions too, not only pages and records (Z-05)
  const EYLEM = {
    tema: () => document.getElementById('tema').click(),
    dil: () => { const b = document.querySelector(`#dil [data-dil="${A.dil==='tr'?'en':'tr'}"]`); if(b) b.click(); },
    yaz: () => cekmeceAc(), fikir: () => document.getElementById('fikir-ac').click(),
    kural: () => git('kurallar', 'kurallarim'), ajanlar: () => git('baglantilar', 'ajanlar'),
    kisayol: () => kisayolAc(), gorunum: () => { const b = document.querySelector(`#gorunum [data-gorunum="${kurucuMu()?'kullanici':'kurucu'}"]`); if(b) b.click(); },
    sihirbaz: () => sihirbazAc(),
    yedek: () => git('hesap', 'yedek'),  // bug hunt Y5: 'yedek' (backup) in Ctrl K finds the backup page
    radar_tara: () => { git('radar'); setTimeout(() => { const b = document.querySelector('[data-radartara]:not([disabled])'); if(b) b.click(); }, 300); },
    ky_simdi: () => kuyrugaSoyle('simdi'), ky_kuyruk: () => kuyrugaSoyle('kuyruk'), ky_plan: () => kuyrugaSoyle('plan'),
  };
  let kuyrukMetni = '';
  async function kuyrugaSoyle(kip){
    const q = kuyrukMetni; if(!q) return;
    if(kip === 'plan'){ git('icerik', 'plan'); setTimeout(() => { const a = document.querySelector('#icerik textarea'); if(a){ a.value = q; a.dispatchEvent(new Event('input', {bubbles:true})); a.focus(); } }, 400); return; }
    const p = sonProje(); if(!p) return tost(T('ky_projeYok'));
    try{ await post('/api/adim', {id:p.id, yeni:q, kim:'claude'}); tost(T('ky_eklendi', kisalt(p.ad, 40))); await tazele(true);
      if(kip === 'simdi'){ const u = document.getElementById('uygula-dug'); if(u) u.click(); } }catch(err){ tost(err.message || T('hata')); }
  }
  const havuz1 = window.aramaHavuzu;
  window.aramaHavuzu = function(){
    const e = Object.keys(EYLEM).filter(k => k !== 'gorunum' || window.ROTA_KURUCU).map(k => ({tur:T('u_eylem'), baslik:T('e_'+k, AD()), alt:'', git:'__eylem:'+k}));
    const q = (document.getElementById('ara').value || '').trim();
    // bug hunt Y5: a search never turns into work by itself: "tell the queue" comes after every real result
    const ky = q.length >= 3 ? ['simdi','kuyruk','plan'].map(m => ({tur:T('ky_eylem'), baslik:T('ky_'+m, q), alt:'', git:'__eylem:ky_'+m})) : [];
    if(ky.length) kuyrukMetni = q;
    return [...e, ...havuz1.apply(this, arguments), ...ky];
  };
  const git1 = window.git;
  window.git = function(b){ if(String(b).startsWith('__eylem:')){ document.getElementById('ara').value = ''; return EYLEM[b.slice(8)](); } return git1.apply(this, arguments); };

  // "?" shows the shortcut table; 1..7 jump to the menu sections (Z-06, Z-07)
  function kisayolAc(){
    let d = document.getElementById('kisayol'); if(d){ d.remove(); document.documentElement.classList.remove('kisayol-acik'); return; }
    d = document.createElement('div'); d.id = 'kisayol'; d.className = 'kisayol acik'; d.setAttribute('role', 'dialog'); d.dataset.rota = 'kisayollar'; d.setAttribute('aria-label', T('ks_bas'));  // ks_: Today has its own k_bas
    const sat = (k, v) => `<tr><td>${k.map(x=>`<kbd>${x}</kbd>`).join(' ')}</td><td>${esc(v)}</td></tr>`;
    d.innerHTML = `<div class="kutu"><div class="b-kucuk">${T('ks_bas')}</div><table class="tablo">${sat(['Ctrl','K'], T('k_ara'))}${sat(['/'], T('k_ara'))}${sat(['1','…','7'], T('k_bolum'))}${sat(['?'], T('k_tablo'))}${sat(['Esc'], T('k_kapat'))}</table>
      <div class="dugmeler"><button class="dug ikinci kucuk" data-penkapat="1">${T('k_kapatDug')}</button></div></div>`;
    kapanir(d, () => { d.remove(); document.documentElement.classList.remove('kisayol-acik'); });
    document.body.appendChild(d); document.documentElement.classList.add('kisayol-acik'); d.querySelector('button').focus();
  }
  window.kisayolAc = kisayolAc;
  addEventListener('keydown', e => {
    const yaziyor_ = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || document.activeElement.isContentEditable;
    if(e.key === 'Escape'){ const a = document.getElementById('ayar-menu'); if(a) a.remove(); }
    if(yaziyor_ || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('.sihirbaz.acik')) return;
    if(e.key === '?'){ e.preventDefault(); return kisayolAc(); }
    // inside the canvas room the number keys are the canvas's own (1 = fit, WS-3); menu numbers only outside it
    if(/^[1-7]$/.test(e.key) && !(sekme === 'tuval' || document.documentElement.dataset.oda === 'tuval')){ const b = anaMenu()[+e.key - 1]; if(b){ e.preventDefault(); git(b.dataset.b); } }
  });

  // "Setup and settings" opens a small settings menu (fit #8) instead of jumping straight into the old wizard
  const ayar = document.getElementById('ayar-ac');
  if(ayar) ayar.onclick = e => {
    e.stopPropagation(); let m = document.getElementById('ayar-menu'); if(m){ m.remove(); return; }
    m = document.createElement('div'); m.id = 'ayar-menu'; m.className = 'ayar-menu'; m.setAttribute('role', 'menu');
    const s_ = (k, f, dis) => `<button role="menuitem" data-ayar="${f}" ${dis?'disabled':''}>${T(k)}</button>`;
    m.innerHTML = `<div class="etiket">${T('a_bas')}</div>${s_('a_ajanlar', 'ajanlar').replace('</button>', `<small class="soluk" style="display:block;font-size:var(--t-2);margin-top:2px">${T('ay_ajanlarA')}</small></button>`)}${s_('a_kural', 'kural')}${s_('a_sihirbaz', 'sihirbaz')}${s_('a_kurulum', 'kurulum')}${s_('a_geri', 'geri')}${s_('a_veri', 'veri')}${s_('a_hesap', 'hesap')}`;
    m.addEventListener('click', ev => { const b = ev.target.closest('[data-ayar]'); if(!b) return; m.remove(); const f = b.dataset.ayar;
      if(f==='ajanlar') return git('baglantilar', 'ajanlar'); if(f==='kural') return git('kurallar', 'kurallarim'); if(f==='sihirbaz') return sihirbazAc(); if(f==='geri') return document.getElementById('fikir-ac').click(); if(f==='hesap') return hesapSil(); if(f==='veri') return git('kurulum', 'veri'); return git('kurulum', 'kur'); });
    ayar.parentNode.insertBefore(m, ayar.nextSibling); m.querySelector('button:not([disabled])').focus();
    setTimeout(() => document.addEventListener('click', function k(ev){ if(!m.contains(ev.target)){ m.remove(); document.removeEventListener('click', k); } }), 0);
  };

  // Ctrl+K / "/" already open the one search box: pages are now in it too, so it works as a command palette (S5)
  const havuz0 = window.aramaHavuzu;
  window.aramaHavuzu = function(){
    const sayfa = menudeki().map(b => ({tur:T('u_sayfa'), baslik:T('b_'+b), alt:String(T('n_'+b)).replace(/<[^>]+>/g, ''), git:b}));
    return [...sayfa, ...havuz0.apply(this, arguments)];
  };

  // phone: the first five sections as a fixed bottom bar; the full menu stays behind the menu button (D3-20)
  const altNav = document.createElement('nav');
  altNav.className = 'alt-sekme';
  altNav.addEventListener('click', e => { const b = e.target.closest('[data-b],[data-daha]'); if(!b) return;
    if(b.dataset.daha){ const r = document.getElementById('ray'); r.classList.toggle('acik'); b.setAttribute('aria-expanded', r.classList.contains('acik')); return; }
    document.getElementById('ray').classList.remove('acik');
    if(b.dataset.b === 'calisma'){ const p = sonProje(); return p ? window.tuvalAc(p.id) : git('calisma'); } window.projeOdak = null; git(b.dataset.b); });
  document.body.appendChild(altNav);
  // phone (simple desk): Today · Workspace · "+" · Radar · More (More opens the whole menu)
  function altCiz(){
    altNav.setAttribute('aria-label', T('u_altMenu'));
    const g = yok ? '' : grupBul(sekme), ik = b => `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${IKON[b]}"/></svg>`;
    const d = (b, ad) => `<button data-b="${b}" class="${g===b ? 'on' : ''}"${g===b ? ' aria-current="page"' : ''}>${ik(b)}<span>${esc(ad)}</span></button>`;
    // Tur 23: the same three places as the rail (Today · Projects · Knowledge), "+" = New work, Menu opens the rail
    altNav.innerHTML = d('bugun', T('b_bugun')) + d('projeler', T('b_projeler')) + `<button class="arti" data-ekle="" aria-label="${esc(T('b_yeni'))}"><span aria-hidden="true">+</span></button>`
      + d('bilgi', T('b_bilgi')) + `<button data-daha="1" aria-expanded="false">${ik('ayarlar').replace(IKON.ayarlar, 'M4 7h16M4 12h16M4 17h16')}<span>${esc(T('d_menu'))}</span></button>`;
  }
})();
