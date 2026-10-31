/* DESK CORE · language, data, menu, section registry, shared helpers, search, main agent drawer, urgent strip,
   idea/contribution, setup wizard · Opus · Claude · wonra
   Sections register in their own files (bolumler/<name>.js) with BOLUM.<name> = {...}; this file draws no section content. */

// #412: Telegram/phone waits; the screen's one switch (the cloud's is ROTA_TELEGRAM). Off = no card, no menu, no search hit.
window.TELEGRAM_ACIK = false;

/* Tur 1 (local key): when the desk restarts the page's cookie goes stale and /api/ returns 401 YEREL_ANAHTAR; one reload
   brings the new cookie (at most once in 30 s, so it never loops). */
(() => { const f = window.fetch; if(!f) return;
  window.fetch = async (...a) => { const r = await f(...a);
    const yenile = () => { let son = 0; try{ son = +sessionStorage.getItem('rota-yenile') || 0; }catch(_){}
      if(Date.now() - son > 30000){ try{ sessionStorage.setItem('rota-yenile', String(Date.now())); }catch(_){} location.reload(); } };
    if(r.status === 401 && r.headers.get('X-Rota-Kod') === 'YEREL_ANAHTAR') yenile();
    /* 31 Oct: no cookie at all answers the agents' 403 ("... (MCP) ..."). This is a page, so a person: same one reload, and
       every screen's error reads the person's sentence (the desk's own page decides what comes next) */
    if(r.status === 403 && (r.headers.get('Content-Type') || '').includes('json')){ const j = await r.clone().json().catch(() => null);
      if(j && (j.kod === 'AJAN_YOLU_DEGIL' || j.kod === 'insan_karari')){ yenile();
        return new Response(JSON.stringify({...j, hata: T('oturumDustu')}), {status: 403, headers: {'Content-Type': 'application/json'}}); } }
    /* Tur 15: in the cloud a route of the person's own computer (cloud.DESK_ONLY) answers MASADA; every button that
       reaches one says "runs on this computer" instead of a bare failure */
    if(r.status === 404 && r.headers.get('X-Rota-Kod') === 'MASADA' && window.kapaliGoster){
      r.clone().json().then(j => j && j.hata && window.kapaliGoster(j.hata)).catch(() => {}); }
    return r; }; })();

/* ================= LANGUAGE (EN default, TR option) ================= */
const S = {
en:{ errGoThere:p=>`Go there: ${p}`, errNoDesk:'The desk could not be reached. Check that it is open, then try again.', ayarlar:'Setup & settings', diger:'More', g_kurucu:'Founder', g_kullanici:'User view', g_kurucuNot:'Founder mode: everything is visible. Core safeguards stay on.', g_kullaniciNot:'You see what a customer sees. Internal sections are hidden.', tRapor:'Report', tDers:'Lesson', varsayilan:'Default', secenekDil:'Option', acilEt:'URGENT', sure_15:'15 min', sure_1s:'1 h', sure_gun:'1 day', eskiPano:'← Classic Ellipix', fikirGonder:'Send idea', ara:'Search everything: projects, sources, reports, decisions…',
  yaz:n=>`Write to ${n}`, neYapsin:'What should it do?', gonder:'Send', canli:'live', baglantiYok:'no connection', sunucuYok:h=>`Ellipix server is not reachable (${h}).`,
  dkOnce:m=>`${m} min ago`, saOnce:h=>`${h} h ago`, gunOnce:d=>`${d} days ago`,
  oturumDustu:'Your session ended. Reopening the page.', kopyalandi:'Copied.', yukleniyor:'Loading…', acilamadi:'Could not open.', sen:'You', ac:'Open', kapat:'Close', tumu:'All', hepsi:'All', link:'Link',
  bildir:(n,a)=>`${n} new · notify ${a}`, bildirildi:a=>`${a} notified ✓`,
  acilBas:n=>`We need you · ${n} item${n>1?'s':''} only you can solve`, sendenIstenen:'Needed from you', denediklerimiz:n=>`What we tried (${n})`,
  halletin:'You handled it; the agent will verify and close it.', cevabin:'Your answer or problem (optional)', hallettim:'I handled it',
  is_serbest:'Free message', is_haber_denetle:'Check the news', is_kaynak_ayikla:'Sort useful sources', is_is_plani:'Open a work plan', is_beceri_ekle:'Add a skill / source', is_pano_duzenle:'Tidy up Ellipix',
  etiketler:['Question','Result','Idea','Stuck','Screenshot'], resimEkle:'Add image', resimIpucu:'Paste a screenshot (Ctrl+V) or drop it here',
  yolKuyruk:'Goes to your agent\'s inbox. (Direct link activates when the core layer is ready.)',
  gonderildi:n=>`Sent to ${n}.`, gonderiliyor:n=>`Sending to ${n}…`, ajanYokGitti:'Saved. No helper is connected yet, so nobody reads it for now.', ajanYokNot:'No helper is connected yet: your messages wait here until one reads them.', yardimciBagla:'Connect a helper', okunmadiAjanYok:'waiting · no helper connected', kaydedildi:'Saved.', hata:'Something went wrong. Nothing was lost.',
  ckDiger:n=>`${n} messages from other projects stay in their own project.`, ckIslendi:'handled', ckCevapsiz:'left unanswered', ckSimdiIsle:'Process now',
  ckPlanAcildi:(n,p)=>`I opened a plan${p?' ('+p+')':''}: ${n} questions are waiting for you.`, ckSorulariAc:'Open the questions', ckDusunuyor:n=>`${n} is working on it…`, ckMcpSira:n=>`Queued for ${n}: it reads it when you open that app.`,
  ckBeyinYok:'No helper is set to answer yet. The plan questions work anyway.', ckBeyinYokGizli:'This project is private and no helper on this computer can answer it yet.',
  ckKurAbonelik:n=>`Let ${n} answer with my subscription`, ckKurDisAg:n=>`Let ${n} answer`, ckKurNot:'This lets the helper go online with your own sign-in. You can turn it off at Connections › Agent desk.', ckKurBagla:n=>`Connect ${n}`, ckKuruldu:n=>`${n||'Your helper'} answers from now on.`,
  ckSoruCevap:n=>`${n} is answering your question…`, ckIsOlarakAc:'Open this as a job', ckCevapGelmedi:n=>`No answer came from ${n}. You can try again.`, ckYenidenDene:'Try again', ckBaskaSec:'Pick another model or agent', ckAyrinti:'Details',
  ckIslendiAjan:n=>`Sent to ${n}.`, ckIslenemedi:'No agent can read this yet. Connect one and press Process now.',
  ckHata_kota:n=>`${n} hit its usage limit, so it could not answer. Nothing is lost: try again when the limit opens, or pick another agent in Connections > Agents.`, ckHata_giris:n=>`${n} needs you to sign in. Connect it again in Connections > Agents.`, ckHata_model:n=>`${n} could not find the chosen model. Pick another one in Connections > Agents.`, ckHata_ag:n=>`${n} could not be reached because of a network problem. You can try again.`, ckHata_donmus:n=>`${n} went silent for a long time, so it was stopped. You can try again.`, ckHata_diger:n=>`${n} could not answer. You can try again.`,
  ckBeyinHata:(n,h)=>`${n} could not answer: ${h}`, ckOnar:'Fix the connection', ckBeyinBakiliyor:'checking who answers…', ckBasYok:'no helper answers yet', ckBasMcp:n=>`${n} reads it from its inbox`, ckBasHazir:n=>`${n} answers`,
  ckBekleyen:n=>`${n} waiting`, ckKimCevaplar:'Who answers in this project', ckEnGuclu:'Strongest connected', ckOneriBas:'Where should this go?', ckOneriPaket:p=>`Suggested method: ${p}.`, ckOneriPaketYok:'A general plan will be prepared.', ckProposalPackClosed:p=>`The “${p}” method fits this job, but it is not open on this desk, so a general plan will be prepared. To open it, link your account (Settings › Account).`,
  ckOneriIs:n=>`Add to ${n}`, ckOneriYeni:'Start a new project', ckOneriAd:'Project name', ckOneriBaska:'or another project', ckEkle:'Add',
  fikirBas:'Send an idea', fikirAlt:'Have an idea to make the system better? Write it plainly. It goes into the ideas box; nothing is published.',
  ortakEkle:'Share to common pool', katkiBas:'Share to common pool', katkiAlt:'This source will be offered to the shared library that grows as people use the product. It is voluntary: it waits in your queue until you send it. Recipes stay private.',
  vazgec:'Cancel', kaydet:'Save', kaynagaEkle:'Add to my sources',
  okundu:'agent read it', okunmadi:'not read yet', cevapladi:n=>`${n} replied`,
  // wizard
  s_hos:'Welcome', s_hosBas:'Set up your studio brain', s_hosP:'In a few steps you will know exactly what this system is, what each part does, and which agent runs it. You can change everything later.',
  s_parcalar:'What you get', s_basla:'Start setup', s_geri:'Back', s_ileri:'Continue', s_bitir:'Finish setup',
  s_dil:'Language', s_dilBas:'Pick your language', s_dilP:'Interface language. Your own notes stay as you wrote them.',
  s_ajan:'Lead agent', s_ajanBas:'Name your lead agent', s_ajanP:'Instead of "write to Claude", you get one lead agent with a name. It manages Ellipix for you. Bring any agent: Claude Code, Codex, Gemini CLI, Cursor, a local model…',
  s_ad:'Its name', s_tur:'Which agent runs it', s_model:'Model',
  s_anahtar:'Your API keys never go into Ellipix. They stay inside your own agent or environment.',
  t_claude:'Claude Code', t_claude_p:'Anthropic, in your terminal or app', t_codex:'Codex', t_codex_p:'OpenAI coding agent', t_gemini:'Gemini CLI', t_gemini_p:'Google, free tier', t_cursor:'Cursor', t_cursor_p:'Editor-based agent', t_opencode:'OpenCode', t_opencode_p:'Open source, many models', t_yerel:'Local model', t_yerel_p:'Ollama on your machine, private', t_api:'Cloud API', t_api_p:'Any provider, your own key',
  s_bolum:'Sections', s_bolumBas:'What matters most to you?', s_bolumP:'Ellipix shows sections in this order. Turn off what you don\'t need — when data grows, it stays organised around your priorities.',
  s_siklik:'Rhythm', s_siklikBas:'How often should it work?', s_siklikP:n=>`No blind automation. ${n} only does these when you ask — or on the rhythm you choose here.`,
  f_elle:'Only when I ask', f_gunluk:'Daily', f_haftalik:'Weekly', f_sor:'Ask me each time',
  s_ozet:'Ready', s_ozetBas:n=>`${n} is ready`, s_ozetP:'This is your setup. You can reopen it any time from "Setup & settings".',
  ac_:'on', kapali:'off', sag1:'Shared memory', sag2:'Your agent', sag3:'Your order', sag4:'Your rhythm', sag5:'Your studio',
  h_radar:'Radar', h_radar_p:'Scans for new tools, models and trends; scores them.',
  h_beyin:'Knowledge', h_beyin_p:'Keeps sources, decisions and lessons. Searchable.',
  h_ajan:n=>n, h_ajan_p:'Your lead agent. Checks news, sorts sources, opens plans, adds skills.',
  h_tezgah:'Canvas', h_tezgah_p:'See, move and finish your work in one place.',
  ay_ajanlarA:'Helpers that do work for you: Claude Code, Codex, Cursor and others.',
  ig_video_modeli:'Video models', ig_gorsel_duzenleme:'Image editing', ig_ses_muzik:'Sound & music', ig_3d_vfx:'3D & VFX', ig_kurgu_otomasyon:'Editing automation', ig_ajan_claude_mcp:'Agents & connections', ig_stil_teknik:'Style & technique', ig_site_arac:'Sites & tools',
},
tr:{ ayarlar:'Kurulum ve ayarlar', diger:'Daha', g_kurucu:'Kurucu', g_kullanici:'Kullanıcı gözüyle', g_kurucuNot:'Kurucu modu: her şey görünür. Temel korumalar açık.', g_kullaniciNot:'Müşterinin göreceği yüz. İç bölümler gizli.', tRapor:'Rapor', tDers:'Ders', varsayilan:'Varsayılan', secenekDil:'Seçenek', acilEt:'ACİL', sure_15:'15 dk', sure_1s:'1 saat', sure_gun:'1 gün', eskiPano:'← Klasik Ellipix', fikirGonder:'Fikir gönder', ara:'Her şeyde ara: proje, kaynak, rapor, karar…',
  yaz:n=>`${ek(n,'e')} yaz`, neYapsin:'Ne yapsın?', gonder:'Gönder', canli:'canlı', baglantiYok:'bağlantı yok', sunucuYok:h=>`Ellipix sunucusuna ulaşılamıyor (${h}).`,
  dkOnce:m=>`${m} dk önce`, saOnce:h=>`${h} sa önce`, gunOnce:d=>`${d} gün önce`,
  oturumDustu:'Oturum kapandı. Sayfa yeniden açılıyor.', kopyalandi:'Kopyalandı.', yukleniyor:'Yükleniyor…', acilamadi:'Açılamadı.', sen:'Sen', ac:'Aç', kapat:'Kapat', tumu:'Hepsi', hepsi:'Hepsi', link:'Link',
  bildir:(n,a)=>`${n} yeni · ${ek(a,'e')} bildir`, bildirildi:a=>`${ek(a,'e')} bildirildi ✓`,
  acilBas:n=>`Sana ihtiyacımız var · yalnız senin çözebileceğin ${n} iş`, sendenIstenen:'Senden istenen', denediklerimiz:n=>`Denediklerimiz (${n})`,
  halletin:'Hallettin; ajan kontrol edip kapatacak.', cevabin:'Cevabın ya da sorun (isteğe bağlı)', hallettim:'Hallettim',
  is_serbest:'Serbest mesaj', is_haber_denetle:'Haberleri denetle', is_kaynak_ayikla:'Yararlı kaynakları ayıkla', is_is_plani:'İş planı aç', is_beceri_ekle:'Beceri / kaynak ekle', is_pano_duzenle:'Ellipix\'i düzene koy',
  etiketler:['Soru','Sonuç','Fikir','Takıldım','Ekran görüntüsü'], resimEkle:'Resim ekle', resimIpucu:'Ekran görüntüsünü yapıştır (Ctrl+V) ya da buraya sürükle',
  yolKuyruk:'Ajanının gelen kutusuna düşer.',
  gonderildi:n=>`${ek(n,'e')} gönderildi.`, gonderiliyor:n=>`${ek(n,'e')} gönderiliyor…`, ajanYokGitti:'Kaydedildi. Henüz bağlı bir yardımcı yok, şimdilik kimse okumuyor.', ajanYokNot:'Henüz bağlı bir yardımcı yok: mesajların biri okuyana kadar burada bekler.', yardimciBagla:'Bir yardımcı bağla', okunmadiAjanYok:'bekliyor · bağlı yardımcı yok', kaydedildi:'Kaydedildi.', hata:'Bir şey ters gitti. Hiçbir veri kaybolmadı.',
  ckDiger:n=>`Diğer projelerdeki ${n} mesaj kendi projesinde duruyor.`, ckIslendi:'işlendi', ckCevapsiz:'cevapsız kaldı', ckSimdiIsle:'Şimdi işle',
  ckPlanAcildi:(n,p)=>`Bir plan açtım${p?' ('+p+')':''}: ${n} soru seni bekliyor.`, ckSorulariAc:'Soruları aç', ckDusunuyor:n=>`${n} üzerinde çalışıyor…`, ckMcpSira:n=>`${n} için sıraya alındı: o uygulamayı açınca okur.`,
  ckBeyinYok:'Henüz cevap verecek bir yardımcı yok. Plan soruları yine de çalışır.', ckBeyinYokGizli:'Bu proje gizli ve bu bilgisayarda cevap verebilecek bir yardımcı henüz yok.',
  ckKurAbonelik:n=>`${n} aboneliğimle cevap versin`, ckKurDisAg:n=>`${n} cevap versin`, ckKurNot:'Bu, yardımcının senin girişinle internete çıkmasına izin verir. Bağlantılar › Ajan masası’ndan kapatabilirsin.', ckKurBagla:n=>`Bağla: ${n}`, ckKuruldu:n=>`Artık ${n||'yardımcın'} cevap veriyor.`,
  ckSoruCevap:n=>`${n} sorunu cevaplıyor…`, ckIsOlarakAc:'Bunu iş olarak aç', ckCevapGelmedi:n=>`${n} cevap vermedi. Yeniden deneyebilirsin.`, ckYenidenDene:'Yeniden dene', ckBaskaSec:'Başka model ya da ajan seç', ckAyrinti:'Ayrıntı',
  ckIslendiAjan:n=>`${n} ajanına gönderildi.`, ckIslenemedi:'Bunu okuyacak bir ajan henüz yok. Bir ajan bağla, sonra Şimdi işle düğmesine bas.',
  ckHata_kota:n=>`${n} kullanım sınırına takıldı, cevap veremedi. Mesajın duruyor: sınır açılınca yeniden dene ya da Bağlantılar > Ajanlar'dan başka bir ajan seç.`, ckHata_giris:n=>`${n} giriş istiyor. Bağlantılar > Ajanlar'dan yeniden bağlan.`, ckHata_model:n=>`${n} seçili modeli bulamadı. Bağlantılar > Ajanlar'dan başka bir model seç.`, ckHata_ag:n=>`${n} ağ sorunu yüzünden ulaşılamadı. Yeniden deneyebilirsin.`, ckHata_donmus:n=>`${n} uzun süre ses vermedi, durduruldu. Yeniden deneyebilirsin.`, ckHata_diger:n=>`${n} cevap veremedi. Yeniden deneyebilirsin.`,
  ckBeyinHata:(n,h)=>`${n} cevap veremedi: ${h}`, ckOnar:'Bağlantıyı onar', ckBeyinBakiliyor:'kimin cevap vereceğine bakılıyor…', ckBasYok:'cevap veren yardımcı yok', ckBasMcp:n=>`${n} gelen kutusundan okur`, ckBasHazir:n=>`${n} cevaplıyor`,
  ckBekleyen:n=>`${n} istek bekliyor`, ckKimCevaplar:'Bu projede kim cevaplasın', ckEnGuclu:'En güçlü bağlı olan', ckOneriBas:'Bu nereye gitsin?', ckOneriPaket:p=>`Önerilen yöntem: ${p}.`, ckOneriPaketYok:'Genel bir plan hazırlanır.', 
  ckOneriIs:n=>`Şuna ekle: ${n}`, ckOneriYeni:'Yeni proje başlat', ckOneriAd:'Proje adı', ckOneriBaska:'ya da başka bir proje', ckEkle:'Ekle',
  fikirBas:'Fikir gönder', fikirAlt:'Sistemi daha iyi yapacak bir fikrin mi var? Sade yaz. Fikir kutusuna düşer; hiçbir yerde yayınlanmaz.',
  ortakEkle:'Ortak projeye ekle', katkiBas:'Ortak projeye ekle', katkiAlt:'Bu kaynak, ürün kullanıldıkça büyüyen ortak havuza önerilir. Gönüllüdür: sen gönderene kadar kuyruğunda bekler. Tarifler gizli kalır.',
  vazgec:'Vazgeç', kaydet:'Kaydet', kaynagaEkle:'Kaynaklarıma ekle',
  okundu:'ajan okudu', okunmadi:'henüz okunmadı', cevapladi:n=>`${n} cevapladı`,
  s_hos:'Hoş geldin', s_hosBas:'Stüdyo beynini kur', s_hosP:'Birkaç adımda bu sistemin ne olduğunu, her parçanın ne işe yaradığını ve onu hangi ajanın yöneteceğini tam olarak bileceksin. Her şeyi sonra değiştirebilirsin.',
  s_parcalar:'Neler var', s_basla:'Kuruluma başla', s_geri:'Geri', s_ileri:'Devam', s_bitir:'Kurulumu bitir',
  s_dil:'Dil', s_dilBas:'Dilini seç', s_dilP:'Arayüz dili. Kendi notların yazdığın gibi kalır.',
  s_ajan:'Ana ajan', s_ajanBas:'Ana ajanına ad ver', s_ajanP:'"Claude\'a yaz" yerine adı olan tek bir ana ajanın olur. Ellipix\'i senin için yönetir. İstediğin ajanı getir: Claude Code, Codex, Gemini CLI, Cursor, yerel model…',
  s_ad:'Adı', s_tur:'Hangi ajan çalıştırır', s_model:'Model',
  s_anahtar:'API anahtarların Ellipix\'e girmez. Kendi ajanında ya da ortamında kalır.',
  t_claude:'Claude Code', t_claude_p:'Anthropic, terminal ya da uygulama', t_codex:'Codex', t_codex_p:'OpenAI kod ajanı', t_gemini:'Gemini CLI', t_gemini_p:'Google, ücretsiz katman', t_cursor:'Cursor', t_cursor_p:'Editör içi ajan', t_opencode:'OpenCode', t_opencode_p:'Açık kaynak, çok model', t_yerel:'Yerel model', t_yerel_p:'Bilgisayarında Ollama, gizli', t_api:'Bulut API', t_api_p:'Herhangi bir sağlayıcı, kendi anahtarın',
  s_bolum:'Bölümler', s_bolumBas:'Senin için en önemlisi ne?', s_bolumP:'Ellipix bölümleri bu sırayla gösterir. Gerekmeyeni kapat; veri çoğaldıkça her şey senin önceliğine göre düzenli kalır.',
  s_siklik:'Ritim', s_siklikBas:'Ne sıklıkla çalışsın?', s_siklikP:n=>`Kör otomasyon yok. ${n} bunları yalnız sen isteyince ya da burada seçtiğin ritimde yapar.`,
  f_elle:'Yalnız ben isteyince', f_gunluk:'Her gün', f_haftalik:'Haftada bir', f_sor:'Her seferinde bana sor',
  s_ozet:'Hazır', s_ozetBas:n=>`${n} hazır`, s_ozetP:'Kurulumun bu. "Kurulum ve ayarlar"dan istediğin zaman yeniden açabilirsin.',
  ac_:'açık', kapali:'kapalı', sag1:'Ortak hafıza', sag2:'Senin ajanın', sag3:'Senin sıran', sag4:'Senin ritmin', sag5:'Senin stüdyon',
  h_radar:'Radar', h_radar_p:'Yeni araç, model ve akımları tarar, puanlar.',
  h_beyin:'Bilgi', h_beyin_p:'Kaynakları, kararları ve dersleri saklar. Aranabilir.',
  h_ajan:n=>n, h_ajan_p:'Ana ajanın. Haberleri denetler, kaynak ayıklar, plan açar, beceri ekler.',
  h_tezgah:'Tuval', h_tezgah_p:'İşlerini tek yerde gör, sürükle, bitir.',
  ay_ajanlarA:'Senin yerine iş yapan yardımcıların: Claude Code, Codex, Cursor ve diğerleri.',
  ig_video_modeli:'Video modelleri', ig_gorsel_duzenleme:'Görsel düzenleme', ig_ses_muzik:'Ses ve müzik', ig_3d_vfx:'3D ve VFX', ig_kurgu_otomasyon:'Kurgu otomasyonu', ig_ajan_claude_mcp:'Ajanlar ve bağlantılar', ig_stil_teknik:'Stil ve teknik', ig_site_arac:'Siteler ve araçlar',
}};
/* Turkish suffix: the agent name is inflected correctly in every case (Şef'e / Atlas'a / Şef'ten / Nova'dan) */
/* brand names take the suffix by how they are said, not how they are written: Claude Code'u, Cursor'a, Codex'in */
const OKUNUS = {code:'kod', opencode:'kod', cursor:'körsır', codex:'kodeks', claude:'klod', windsurf:'sörf', onedrive:'vandrayv', drive:'drayv', dropbox:'dropboks'};
function ek(ad, tur){
  const k = String(ad||'').trim(), son0 = k.toLocaleLowerCase('tr').split(/\s+/).pop();
  const kk = OKUNUS[son0] || k.toLocaleLowerCase('tr'), unl = kk.match(/[aeıioöuü]/g) || ['e'], son = unl[unl.length-1];
  const dar = 'ııiiuuüü'['aıeiouöü'.indexOf(son)] || 'i';  /* the narrow vowel that follows: a/ı -> ı, e/i -> i, o/u -> u, ö/ü -> ü */
  const ince = 'eiöü'.includes(son), sesliBiter = /[aeıioöuü]$/.test(kk), sert = /[fstkçşhp]$/.test(kk);
  if(tur==='e') return k + "'" + (sesliBiter ? 'y' : '') + (ince ? 'e' : 'a');
  if(tur==='in')return k + "'" + (sesliBiter ? 'n' : '') + dar + 'n';
  if(tur==='i')return k + "'" + (sesliBiter ? 'y' : '') + dar;
  if(tur==='de') return k + "'" + (sert ? 't' : 'd') + (ince ? 'e' : 'a');
  return k + "'" + (sert ? 't' : 'd') + (ince ? 'en' : 'an');
}
let A = {dil:'tr', ajan:{ad:'',tur:'',model:''}, bolumler:['bugun','projeler','radar','bilgi','icerik'], siklik:{}, kurulum_bitti:false};
/* Dictionary: core words live in S (shared). A section file's words live in its own space (YEREL[section]); only those starting with b_ and n_ (section name and description) are shared.
   The open section's word is looked up first, then the core -> two sections using the same key never overwrite each other (19 Oct: the "<- back" bug). */
const YEREL = {};
/* a word another section owns (Settings window, search results) is found there instead of showing its raw key */
const yabanci = k => { for(const y of Object.values(YEREL)){ const v = (y[A.dil]||{})[k] ?? (y.en||{})[k]; if(v !== undefined) return v; } };
const T = (k,...x) => { const sk = typeof sekme==='undefined' ? '' : sekme, y = YEREL[(typeof BOLUM!=='undefined' && BOLUM[sk] && BOLUM[sk].sozluk) || sk] || {};  /* sozluk: for bridge sections that use another section's words */ const v = (y[A.dil]||{})[k] ?? (y.en||{})[k] ?? (S[A.dil]||S.en)[k] ?? S.en[k] ?? yabanci(k) ?? k; return typeof v==='function' ? v(...x) : v; };
/* The agent name follows the language (owner 19 Oct: a Turkish name in Turkish, an English one in English); with no name for that language the shared name, else the default */
/* 23 Oct #8/#12: the old desk's in-house names are not product words: they read as the default name */
const AD = () => { const n = ((A.ajan||{}).adlar||{})[A.dil] || (A.ajan||{}).ad || ''; return n && !/^(Şef|Chief)$/i.test(n) ? n : (A.dil==='tr'?'Asistan':'Assistant'); };
const $ = s => document.querySelector(s);
/* One way to close every window: Esc, its ✕ ([data-penkapat]) or a click on the dim backdrop around it.
   An element counts as open while it carries the class "acik". */
function kapanir(el, kapat = () => el.classList.remove('acik')){
  if(el.dataset.kapanir) return el;
  el.dataset.kapanir = '1'; el._kapat = kapat;
  el.addEventListener('click', e => { if(e.target === el || e.target.closest('[data-penkapat]')) kapat(); });
  return el;
}
const kapatX = () => `<button class="metin-dug" type="button" data-penkapat="1" aria-label="${esc(T('kapat'))}">✕</button>`;
// shortcut: with two windows open, Esc closes the one later in the page, not the one opened last; track order if they ever stack
// dropdown menus (More, canvas ...): outside click, Esc or picking an item closes them; one open at a time (bug hunt #1 #13 #18)
const ACILIR = 'details.sekme-daha[open], details.ust-daha[open], details.acilir[open]';
const acilirKapat = (dis = null) => document.querySelectorAll(ACILIR).forEach(d => { if(d !== dis) d.open = false; });
addEventListener('pointerdown', e => { acilirKapat(e.target.closest(ACILIR)); }, true);
addEventListener('click', e => { const d = e.target.closest(ACILIR); if(d && e.target.closest('button,a,[data-altsekme]') && !e.target.closest('summary')) d.open = false; });
addEventListener('keydown', e => { if(e.key === 'Escape' && document.querySelector(ACILIR)){ e.stopImmediatePropagation(); acilirKapat(); } }, true);
// hata avi #18: one layer at a time - a window opening closes the profile menu and any open dropdown
new MutationObserver(ms => { if(ms.some(m => m.target.dataset && m.target.dataset.kapanir && m.target.classList.contains('acik') && !String(m.oldValue||'').includes('acik'))){
  acilirKapat(); const pm = document.getElementById('profil-menu'); if(pm) pm.hidden = true; } })
  .observe(document.body, {subtree:true, attributes:true, attributeFilter:['class'], attributeOldValue:true});
addEventListener('keydown', e => {
  if(e.key !== 'Escape') return;
  const ust = [...document.querySelectorAll('[data-kapanir]')].filter(x => x.classList.contains('acik')).pop();
  if(ust){ e.stopPropagation(); e.preventDefault(); ust._kapat(); }
}, true);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const kac = esc;
/* 23 Eki #7: a message to the agent carries the canvas as machine lines after '---'; the person sees only their words */
const gorunen = m => String(m||'').split(/\n---\n/)[0];
/* 23 Oct #20: addresses in plain text (https://... or domain.name/path) become clickable links; the text is escaped first */
const linkli = s => esc(s).replace(/\b(https?:\/\/[^\s<>"]+|(?:[a-z0-9-]+\.)+[a-z]{2,}\/[^\s<>"]*)/gi, u => {
  u = u.replace(/[.,;:)!?]+$/, '');  // the sentence's own full stop is not part of the address
  return `<a href="${/^https?:/i.test(u) ? u : 'https://' + u}" target="_blank" rel="noopener">${u}</a>`;
});
/* 23 Oct #2: the desktop window does not open new-window requests; an outside link is requested in the same window, the shell (src-tauri on_navigation)
   opens it in the system browser and stays on the desk */
if(window.ELLIPIX_MASAUSTU) document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href]');
  if(!a || e.defaultPrevented) return;
  const u = new URL(a.href, location.href);
  if(!/^https?:$/.test(u.protocol) || u.origin === location.origin) return;
  e.preventDefault(); location.assign(u.href);
}, true);
/* 21 Oct: cut at a word boundary (no half words such as 'rada r', 'y') */
const kisalt = (s,n) => { s = String(s||''); if(s.length<=n) return s; const k = s.slice(0,n-1), i = k.lastIndexOf(' '); return (i > n*.35 ? k.slice(0,i) : k).replace(/[\s.,;:·(\-]+$/,'')+'…'; };
const yerel = {al:k=>{try{return localStorage.getItem(k)}catch(e){return null}}, koy:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
const ISLER = ['serbest','haber_denetle','kaynak_ayikla','is_plani','beceri_ekle','pano_duzenle'];
const TURLER = [['claude-code','t_claude'],['codex','t_codex'],['gemini-cli','t_gemini'],['cursor','t_cursor'],['opencode','t_opencode'],['yerel','t_yerel'],['api','t_api']];
const MODEL_ONERI = {'claude-code':['claude-opus-5-5','claude-sonnet-5-5','claude-haiku-5-5'],'gemini-cli':['gemini-3.8-flash'],'yerel':['gemma4:12b','gemma4:e4b'],'opencode':['deepseek','qwen3.8-flash-next']};

let V = null, sekme = 'bugun';
/* One notice at a time (Tur 2a leftovers): the desk's #tost, the canvas's #toast and the undo strip #geri-al share one
   slot (ortak.css --bildirim-alt: above the phone bar, below what the person reads); the newest takes it, the rest close. */
function tekBildirim(el){ document.querySelectorAll('#tost.on,#geri-al.on,#kapali-not.on').forEach(x => { if(x !== el){ x.style.transition = 'none'; x.classList.remove('on'); void x.offsetWidth; x.style.transition = ''; } });  // gone at once, no fading twin
  const c = document.getElementById('toast'); if(c && c !== el) c.style.display = 'none'; }
window.tekBildirim = tekBildirim;
/* J3: an error says where it is fixed and takes the person there. The place comes from the words, so every message on
   every screen and from the server gets the same button without its text being rewritten (word files are add-only).
   First match wins: the narrow places come before the wide ones. Each destination opens a real section and tab. */
const AGENTS_PLACE = ['baglantilar', 'ajanlar'];
const ERROR_PLACES = [
  [/üretici|producer|anahtarını ya da adresini|your key or address/i, ['ureticiler', '']],
  [/ajan masas|agent desk|[iİ]nternet izni|internet permission/i, ['baglantilar', 'masa']],
  [/(ayarlar|settings)\s*[›>]\s*(özen|care)\b/i, ['ayarlar', 'ozen']],
  [/(ayarlar|settings)\s*[›>]\s*(tarama|scans)/i, ['ayarlar', 'radar']],
  [/(ayarlar|settings)\s*[›>]\s*(hesap|account)\b/i, ['hesap', '']],
  [/(ayarlar|settings)\s*[›>]\s*(verin|your data)/i, ['ayarlar', 'veri']],
  [/(ayarlar|settings)\s*[›>]\s*(ajanlar|agents)\b/i, ['ajanlar', '']],
  [/giriş reddedildi|sign-in was refused/i, ['hesap', '']],
  [/(bağlantılar|connections)\s*[›>]\s*(dosyalar|files)\b|çalışma klasör|work folder|klasör seçilmedi|klasör bulunamadı|no folder is/i, ['baglantilar', 'dosyalar']],
  [/bağlantılar|connections\b|giriş istiyor|needs you to sign in|kullanım sınırı|usage limit|api anahtar|api key|dış ağ|outside network|seçili modeli|chosen model|yerel modele ulaşılamadı|local model could not/i, AGENTS_PLACE],
];
const placeFor = m => { const hit = ERROR_PLACES.find(([re]) => re.test(String(m || ''))); if(!hit || !BOLUM[hit[1][0]] || !bolumAcik(hit[1][0])) return null; return hit[1]; };
const placeName = ([b, a]) => { const sub = a && (BOLUM[b].alt || []).find(x => x[0] === a); return T('b_' + b) + (sub ? ' › ' + T(sub[1]) : ''); };
/* for an error card or line: '' when the message names no place */
const placeButton = (m, cls = 'metin-dug') => { const p = placeFor(m); return p ? `<button type="button" class="${cls}" data-goplace="${p.join('/')}">${esc(T('errGoThere', placeName(p)))} →</button>` : ''; };
document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-goplace]'); if(!b) return;
  const [s, a] = b.dataset.goplace.split('/'); document.querySelectorAll('#tost.on,#kapali-not.on').forEach(x => x.classList.remove('on'));
  const pen = b.closest('.ekle-pen.acik'); if(pen) pen._kapat(); git(s, a || undefined); });
/* raw English never reaches a Turkish screen: a machine's message says plainly what happened, or the general line */
const RAW_NET = /failed to fetch|networkerror|load failed|timed? ?out|econn|\bhttp \d{3}\b|status \d{3}/i;
const RAW_CODE = /is not a function|is not defined|cannot read|undefined|unexpected (token|end)|\bjson\b|traceback|exception|^\s*\d+\s*$/i;
const RAW_ENGLISH = /\b(the|this|that|cannot|could not|must|failed|error|invalid|unknown|missing|no such|already)\b/i;
const humanError = m => { const s = String(m ?? ''); if(!s) return s;
  if(RAW_NET.test(s)) return T('errNoDesk');
  if(RAW_CODE.test(s)) return T('hata');
  return A.dil === 'tr' && RAW_ENGLISH.test(s) && !/[çğıöşüÇĞİÖŞÜ]/.test(s) ? T('hata') : s; };
Object.assign(window, {placeFor, placeButton, humanError});
function tost(m){ if(m && window.kapaliGoster && m === kapaliGoster.son && document.querySelector('#kapali-not.on')) return;  /* the 'off in this copy' card already says it */
  // Tur 3 §3.6: an error notice does not close by itself (it has ✕); the next notice still takes the one slot
  const ham = m; m = humanError(m);
  const t=$('#tost'), hata = !!m && (m !== ham || m === T('hata') || m === tost.sonHata), place = m && placeFor(m); tekBildirim(t); clearTimeout(tost.z);
  t.classList.toggle('hata', hata); t.setAttribute('role', hata ? 'alert' : 'status');
  t.textContent = m + (hata || place ? ' ' : '');
  if(place) t.insertAdjacentHTML('beforeend', placeButton(m, 'tost-dug'));
  if(hata){ const x = document.createElement('button'); x.className = 'tost-dug'; x.textContent = '✕'; x.setAttribute('aria-label', T('kapat')); x.onclick = () => t.classList.remove('on'); t.appendChild(x); }
  else tost.z = setTimeout(()=>t.classList.remove('on'), place ? 6000 : 2600);
  t.classList.add('on'); }
/* DATA LAYER · version lock: every write sends the versions it read (V._surumler); a request written over an old version gets 409,
   and a "two answers" card appears on screen (see the current one / save mine again). A successful write's new versions are applied at once. */
// versions learned before the desk data arrives live here (the offline queue sends at page load, K-40)
let _surumOnce = {};
const surumler = () => (V && V._surumler) || _surumOnce;
const surumKoy = m => { if(V) V._surumler = m; else _surumOnce = m; };
/* versions only move forward: a read that left before a write finished must not take the newer version back (that
   stale version made the next save a spurious 409, maket FT-110 on CI). Keeps the higher number per collection. */
const surumBirlestir = (a, b) => { const m = {...(a || {})}; for(const [k, n] of Object.entries(b || {})) if(!(k in m) || +n > +m[k]) m[k] = n; return m; };
window.surumBirlestir = surumBirlestir;
/* Z-03 cancel: every running write carries an AbortController; post.iptal() cuts them all (the "Cancel" in the 10 s note).
   A cut request throws AbortError (not TypeError: it does not enter the network queue). A write that reached the server may finish there;
   the real state shows when the screen refreshes. */
const _sureniyor = new Set();
async function post(yol, govde, _tekrar, anahtar){ const ac = new AbortController(); _sureniyor.add(ac); let r;
  try{ r = await fetch(yol,{method:'POST',signal:ac.signal,headers:{'Content-Type':'application/json','X-Rota-Surum':JSON.stringify(surumler()),'X-Rota-Dil':A.dil,...(anahtar ? {'X-Rota-Anahtar':anahtar} : {})},body:JSON.stringify(govde)}); }
  finally{ _sureniyor.delete(ac); }
  const j = await r.json().catch(()=>({}));
  if(r.ok && j.uyari && window.hafifUyari && window.uyariKart){ const u = window.hafifUyari.sec([[j.uyari.no, j.uyari.n]]); if(u) window.uyariKart(u); }  /* engine warning (pano_core.uyari) with WS-4's light warning card */
  if(r.status===503 && j.kilit && !_tekrar){ await new Promise(z=>setTimeout(z,1500)); return post(yol, govde, true, anahtar); }  /* 20 Oct (owner: SKIP sometimes fails): when the Ellipix lock is taken, retry once by itself */
  if(r.status===428 && j._surumler && !_tekrar){ surumKoy(surumBirlestir(surumler(), j._surumler)); return post(yol, govde, true, anahtar); }
  if(r.ok && j._surum){ surumKoy({...surumler(), ...j._surum}); }
  if(r.ok) canliDurt();
  if(r.status===409 && j.kod==='VERSION_CONFLICT'){ if(typeof cakismaGoster==='function') cakismaGoster(yol, govde, j); throw new Error(j.hata || T('hata')); }
  if(!r.ok || j.hata){ if(j.kapali) kapaliGoster(j.hata); const w = ((j.data||{}).words||{})[A.dil]; throw Object.assign(new Error(tost.sonHata = w || ((A.dil==='tr' || j.kapali) && j.hata ? humanError(j.hata) : T('hata'))), {kapali: !!j.kapali, veri: j}); } return j; }  // tost() keeps this one open
post.iptal = () => { const n = _sureniyor.size; for(const ac of [..._sureniyor]) ac.abort(); return n; };
post.suruyor = () => _sureniyor.size;
/* duration labels are kept in Turkish in the data ('15 dk', '1 saat', 'gün'); the screen shows them in the chosen language */
const sureYaz = s => ({'15 dk':T('sure_15'), '1 saat':T('sure_1s'), 'gün':T('sure_gun')})[s] || s;

/* ================= SHARED HELPERS (used by the section files) ================= */
const bugunStr = () => { const d = new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); };
const gunFark = t => { if(!t) return null; const a = new Date(String(t).slice(0,10)+'T00:00:00'), b = new Date(bugunStr()+'T00:00:00'); return Math.round((a-b)/864e5); };
const AYLAR = {tr:['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'], en:['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']};
const guzelTarih = t => { if(!t) return ''; const d = new Date(String(t).slice(0,10)+'T00:00:00'); return isNaN(d) ? esc(t) : d.getDate()+' '+AYLAR[A.dil==='tr'?'tr':'en'][d.getMonth()]; };
const saatTarih = t => { if(!t) return ''; const d = new Date(t); return isNaN(d) ? esc(t) : guzelTarih(t)+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'); };
const once = t => { const m = Math.round((Date.now()-new Date(t))/60000); if(isNaN(m)) return ''; return m<60 ? T('dkOnce', m) : m<2880 ? T('saOnce', Math.round(m/60)) : T('gunOnce', Math.round(m/1440)); };
async function kaydet(liste, id, alanlar){
  try{ await post('/api/kaydet', {liste, id, alanlar}); const o = (V[liste]||[]).find(o=>o.id===id); if(o) Object.assign(o, alanlar); return true; }
  catch(_){ tost(T('hata')); return false; }
}
async function kopyala(m){ try{ await navigator.clipboard.writeText(m); tost(T('kopyalandi')); }catch(_){ tost(T('hata')); } }
/* mini markdown (the same rules as the old desk) */
function satirIci(s){
  s = esc(s);
  s = s.replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/(^|[^*])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>');
  s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  return s.replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, '$1<a href="$2" target="_blank" rel="noopener noreferrer">$2</a>');
}
function md(metin){
  const L = String(metin||'').replace(/\r/g,'').split('\n'); let h = '', i = 0;
  while(i < L.length){
    const s = L[i];
    if(/^```/.test(s)){ const k=[]; i++; while(i<L.length && !/^```/.test(L[i])) k.push(L[i++]); i++; h += `<pre><code>${esc(k.join('\n'))}</code></pre>`; continue; }
    if(/^#{1,4}\s/.test(s)){ const n = s.match(/^#+/)[0].length; h += `<h${Math.min(n,3)}>${satirIci(s.replace(/^#+\s*/,''))}</h${Math.min(n,3)}>`; i++; continue; }
    if(/^\s*(---|\*\*\*)\s*$/.test(s)){ h += '<hr>'; i++; continue; }
    if(/^\|/.test(s)){ const r=[]; while(i<L.length && /^\|/.test(L[i])) r.push(L[i++]);
      const hucre = x => x.trim().replace(/^\||\|$/g,'').split('|').map(c=>c.trim());
      h += '<div class="tablo"><table>' + r.filter((x,j)=>!(j===1 && /^\|?\s*:?-/.test(x))).map((x,j)=>'<tr>'+hucre(x).map(c=>j===0?`<th>${satirIci(c)}</th>`:`<td>${satirIci(c)}</td>`).join('')+'</tr>').join('') + '</table></div>'; continue; }
    if(/^>\s?/.test(s)){ const k=[]; while(i<L.length && /^>\s?/.test(L[i])) k.push(L[i++].replace(/^>\s?/,'')); h += `<blockquote>${k.map(satirIci).join('<br>')}</blockquote>`; continue; }
    if(/^\s*([-*]|\d+\.)\s/.test(s)){ const sirali = /^\s*\d+\./.test(s), k=[];
      while(i<L.length && /^\s*([-*]|\d+\.)\s/.test(L[i])){ let x = L[i++].replace(/^\s*([-*]|\d+\.)\s/,'').replace(/^\[ \]\s*/,'☐ ').replace(/^\[x\]\s*/i,'☑ ');
        while(i<L.length && /^\s{2,}\S/.test(L[i]) && !/^\s*([-*]|\d+\.)\s/.test(L[i])) x += ' ' + L[i++].trim(); k.push(`<li>${satirIci(x)}</li>`); }
      h += sirali ? `<ol>${k.join('')}</ol>` : `<ul>${k.join('')}</ul>`; continue; }
    if(!s.trim()){ i++; continue; }
    const k=[]; while(i<L.length && L[i].trim() && !/^(#{1,4}\s|```|\||>|\s*([-*]|\d+\.)\s)/.test(L[i])) k.push(L[i++]);
    h += `<p>${k.map(satirIci).join('<br>')}</p>`;
  }
  return h;
}
async function mdYukle(el, url){
  if(!el) return; el.innerHTML = `<div class="bos">${T('yukleniyor')}</div>`;
  try{ const r = await fetch(url); el.innerHTML = r.ok ? md(await r.text()) : `<div class="bos">${T('acilamadi')}</div>`; }catch(_){ el.innerHTML = `<div class="bos">${T('acilamadi')}</div>`; }
}
/* #413/4 (owner 22 Oct): the person is shown by the name in their profile, never by a role word; "You" only until a name is set */
const benAd = () => { try{ const p = (window.profilAl ? window.profilAl() : (A && A.profil)) || {}; return String(p.ad || '').trim().slice(0, 40) || T('sen'); }catch(_){ return T('sen'); } };
const kimEt = k => k==='sen' ? `<span class="kim sen">${esc(benAd())}</span>` : `<span class="kim ajan">${esc(AD())}</span>`;
const ekResim = a => `<img src="/api/ek?ad=${encodeURIComponent(a)}" alt="" class="ek-resim" data-buyut>`;
const balonlar = L => (L||[]).map(n=>`<div class="balon ${n.yazan==='sen'?'sen':'ajan'}"><span class="t">${n.yazan==='sen'?esc(benAd()):esc(AD())} · ${saatTarih(n.tarih)}</span>${esc(n.metin)}${(n.ekler||[]).map(ekResim).join('')}</div>`).join('');
/* enlarge an image */
document.addEventListener('click', e => { const r = e.target.closest('[data-buyut]'); if(!r) return; const k = document.createElement('div'); k.className='resim-buyuk acik'; k.innerHTML=`<img src="${r.src}" alt="">`; k.onclick=()=>k.remove(); kapanir(k, () => k.remove()); document.body.appendChild(k); });

/* ================= DATA ================= */
async function yukle(){
  const [v, a, o] = await Promise.all([veriAl(true), fetch('/api/v2/settings').then(r=>r.json()), onaylarAl()]);
  V = v; A = a; V.onaylar_v2 = o;
  V._surumler = surumBirlestir(V._surumler, _surumOnce);  // K-40: writes the offline queue sent while this read was on its way
  { const q = new URLSearchParams(location.search); if(['gece','gunduz'].includes(q.get('tema'))) A.tema = q.get('tema'); if(['tr','en'].includes(q.get('dil'))) A.dil = q.get('dil'); }  // Ellipix: deep link ?tema= / ?dil= (this tab only, nothing saved)
  document.documentElement.lang = A.dil;
  if(A.klasik === false){ const k = document.querySelector('[data-t="eskiPano"]'); if(k) k.remove(); }  // the product package has no classic desk
}
/* live refresh: every 30 s; it does not redraw while text is typed or a window is open (no text is lost) */
const yaziyor = () => { const a = document.activeElement; return a && ['TEXTAREA','INPUT','SELECT'].includes(a.tagName) && a.id !== 'ara'; };
/* approval cards with previews (slice 2: v2/onay.py · /api/v2/approvals); with no endpoint an empty list, the desk keeps working */
async function onaylarAl(){ try{ const r = await fetch('/api/v2/approvals'); return r.ok ? await r.json() : []; }catch(_){ return []; } }
/* 21 Oct: the server gives an ETag; when the data did not change it returns 304 and nothing is downloaded (null = the V in hand is current) */
let veriEtag = '';
async function veriAl(tam){
  // no-store: only our own If-None-Match revalidates; the browser's own one could answer 304 with no body (ERR_ABORTED)
  // tam: the first load always takes the body; a 304 there left V null (a refresh that ran first had set the ETag)
  const r = await fetch('/api/veri', veriEtag && !tam ? {cache:'no-store', headers:{'If-None-Match': veriEtag}} : {cache:'no-store'});
  if(r.status === 304) return null;
  if(!r.ok) throw new Error('veri ' + r.status);
  const v = await r.json(); veriEtag = r.headers.get('ETag') || ''; return v;
}
async function tazele(zorla){
  try{
    const [v0, o] = await Promise.all([veriAl(), onaylarAl()]); const v = v0 || {...V}; v.onaylar_v2 = o;
    if(V && V.surum && v.surum && v.surum !== V.surum && !yaziyor()) return location.reload();
    const iz = o => o && JSON.stringify({...o, simdi:0});
    if(v !== V) v._surumler = surumBirlestir(v._surumler, V ? V._surumler : _surumOnce);
    const degisti = iz(v) !== iz(V); V = v;
    canliYaz(true);
    if(zorla || (degisti && !yaziyor() && !$('#pencere').classList.contains('acik'))){ const y = scrollY; menuCiz(); await ciz(); scrollTo({top:y}); }
    sinyalCiz(); acilCiz(); ckOtoIsle();
  }catch(_){ canliYaz(false); }
}
function canliYaz(ok){ const c = $('#canli'); c.textContent = ok ? T('canli') + ' · ' + new Date().toLocaleTimeString(A.dil==='tr'?'tr-TR':'en-GB',{hour:'2-digit',minute:'2-digit'}) : T('baglantiYok'); c.classList.toggle('kir', !ok); }
setInterval(() => tazele(false), 30000);

/* ================= MENU ================= */
const BOLUM = {};
// Tur 3 page types (TUR3-DUZEN-SISTEMI §3.1): liste = centred, at most --kap-liste; calisma = full width; ayar = settings.
// A section may say its own (BOLUM.<name>.tip); these are the defaults so section files stay untouched.
const SAYFA_TIP = {calisma:'calisma', tuval:'calisma', proje:'calisma', belgeler:'calisma', ayarlar:'ayar', tanima:'ayar', kurulum:'ayar', hesap:'ayar'};
const SIRA = ['bugun','kontrol','projeler','radar','bilgi','icerik','lonca','ses','belgeler','kurulum','ajanlar','tanima','hesap','yonetim','arsiv'];  // 21 Oct owner: the Canvas left the menu, it opens from the project  // sections the user did not pick go under "More" in this order
let alt = (() => { try{ return JSON.parse(yerel.al('pano2-alt')||'{}'); }catch(_){ return {}; } })();
// owner: the file the words belong to, when another file brings them (words-tr.js); else the calling script
function sozlukEkle(d, owner){
  const ad = ((owner || (document.currentScript||{}).src || '').match(/bolumler\/([a-z0-9-]+)\.js/)||[])[1];
  for(const dil in d) for(const k in d[dil]){
    if(!ad || /^[bn]_/.test(k)) (S[dil] ||= {})[k] = d[dil][k];
    else ((YEREL[ad] ||= {})[dil] ||= {})[k] = d[dil][k];
  }
}
/* 21 Oct · FOUNDER MODE (owner: "everything open to me; one click to switch to the user version").
   Tur 1 (#351): the default is USER; the option only on the founder account (the server's /api/v2/copy says "kurucu", ROTA_KURUCU).
   The server gives the internal sections' data only to the founder too (server.py FOUNDER_ONLY_DATA, /api/v2/admin/*); this is only the view. */
const IC_BOLUM = ['kontrol','yonetim'];   // diagnostic / developer sections: not in the menu for the user (Setup belongs to everyone: Connect, Your data, Feedback live there)
const kurucuMu = () => document.documentElement.dataset.gorunum === 'kurucu';
function gorunumUygula(g){ document.documentElement.dataset.gorunum = g === 'kurucu' && window.ROTA_KURUCU ? 'kurucu' : 'kullanici'; }
gorunumUygula(yerel.al('pano2-gorunum'));
// the founder's own address to an internal section (account 'Open the cloud admin panel' -> /v2#yonetim) opens it in
// either view; the menu stays the customer's (incident 2026-10-26: the link landed on Today)
const bolumAcik = b => BOLUM[b] && (kurucuMu() || !IC_BOLUM.includes(b) || (window.ROTA_KURUCU && b === sekme && adresBolum() === b));
const adresBolum = () => decodeURIComponent(location.hash.slice(1).split('/')[0]);
function gorunenBolumler(){ const k = A.bolumler.filter(bolumAcik); return [...k, ...SIRA.filter(b=>bolumAcik(b) && !k.includes(b))]; }
const ANA_EN_COK = 7;
function menuCiz(){
  const tum = gorunenBolumler(), ana = A.bolumler.filter(bolumAcik).slice(0, ANA_EN_COK), diger = tum.filter(b=>!ana.includes(b));
  if(!bolumAcik(sekme)) sekme = ana[0] || 'bugun';
  /* badges are neutral; only "waiting for your decision" (Today) is red */
  const dug = b => { let n = 0; try{ n = BOLUM[b].rozet ? BOLUM[b].rozet() : 0; }catch(_){} return `<button data-b="${b}" class="${b===sekme||SEKME_EV[sekme]===b?'on':''}"><span class="ad">${T('b_'+b)}</span>${n?`<span class="rz${b==='bugun'?' karar':''}">${n}</span>`:''}</button>`; };
  $('#menu').innerHTML = ana.map(dug).join('') + (diger.length ? `<details class="menu-daha"${diger.includes(sekme)||yerel.al('pano2-daha')==='1'?' open':''}><summary class="menu-ara etiket">${T('diger')} · ${diger.length}</summary>${diger.map(dug).join('')}</details>` : '');
  const gd = $('#gorunum'); if(gd){ gd.querySelectorAll('button').forEach(b=>{ b.classList.toggle('on', b.dataset.gorunum===(kurucuMu()?'kurucu':'kullanici')); b.textContent = T('g_'+b.dataset.gorunum); }); $('#gorunum-not').textContent = T(kurucuMu()?'g_kurucuNot':'g_kullaniciNot'); }
  document.querySelectorAll('#dil button').forEach(b=>b.classList.toggle('on', b.dataset.dil===A.dil));
  document.querySelectorAll('[data-t]').forEach(e=>e.textContent=T(e.dataset.t));
  $('#ara').placeholder = T('ara');
  $('#sef-dug').textContent = T('yaz', AD());
  if(typeof temaYaz==='function') temaYaz();
}
$('#menu').addEventListener('click', e => { const b=e.target.closest('[data-b]'); if(!b) return; window.projeOdak = null; git(b.dataset.b);  // owner 29 Oct: a menu press opens the section itself, never the project page left open there
 $('#ray').classList.remove('acik'); });
// K28: Sounds and Files are tabs of Knowledge now; their own old addresses open those tabs
const MOVED = {ses:['bilgi','ses'], belgeler:['bilgi','belgeler']};
function git(b, a){ if(MOVED[b]) [b, a] = MOVED[b]; if(a) alt[b] = a; sekme=b; yerel.koy('pano2-sekme', b); history.replaceState(null,'','#'+b+(alt[b]?'/'+alt[b]:'')); menuCiz(); ciz(); scrollTo({top:0}); }
$('#menu-ac').onclick = () => $('#ray').classList.toggle('acik');
$('#menu').addEventListener('toggle', e => { if(e.target.matches('.menu-daha')) yerel.koy('pano2-daha', e.target.open ? '1' : '0'); }, true);
$('#gorunum').addEventListener('click', e => { const b = e.target.closest('[data-gorunum]'); if(!b) return; yerel.koy('pano2-gorunum', b.dataset.gorunum); gorunumUygula(b.dataset.gorunum); menuCiz(); ciz(); });
$('#dil').addEventListener('click', async e => { const b=e.target.closest('[data-dil]'); if(!b) return; A.dil=b.dataset.dil; document.documentElement.lang=A.dil; menuCiz(); ciz(); sinyalCiz(); acilCiz(); try{ await post('/api/v2/settings',{dil:A.dil}); }catch(_){} });

/* ================= SECTION REGISTRY =================
   bolumler/<name>.js ->  BOLUM.<name> = { alt:[[key, dictionary-key]], ciz(alt)->html, sonra(root, alt), tikla(e, button), degisti(e), girdi(e), rozet()->number, sayac(alt)->number }
   Dictionary: sozlukEkle({en:{b_<name>, n_<name>, ...}, tr:{...}}). A section never writes into another section's file. */
/* Tur 23 (BILGI-MIMARISI.md): every tab in sight, never a "More" menu; at most 6 per place. A section that now lives as a
   tab of another place (Radar in Knowledge, the archive in Projects) draws that place's tabs with itself selected, and its
   own few views as a small switch under them. A tab a section keeps only for old links (BOLUM.<b>.gizli) is not in the
   row, but its address still opens it. */
const SEKME_EV = {};  // 28 Oct owner: Radar and the archive are their own places again, not tabs of another
const SEKME_EK = {};
function sekmeSirasi(b){
  const B = BOLUM[b], L = altAcik(b).filter(x => !(B.gizli||[]).includes(x[0]) || (sekme === b && x[0] === altSecili(b))).map(x => [b, ...x]);
  for(const [i, eb, t] of (SEKME_EK[b]||[])) if(BOLUM[eb] && bolumAcik(eb)) L.splice(Math.min(i, L.length), 0, [eb, '', t]);
  return L;
}
function altSekmeler(b){
  const ev = SEKME_EV[b] && BOLUM[SEKME_EV[b]] ? SEKME_EV[b] : b, B = BOLUM[ev]; if(!B || !B.alt) return '';
  const s = ev === b ? altSecili(b) : '';
  const dug = ([eb, k, t]) => { const on = eb === b && (k === s || !k); let n = 0; try{ n = eb === ev && B.sayac ? B.sayac(k) : 0; }catch(_){}
    return `<button role="tab" aria-selected="${on}" class="${on?'on':''}" data-altsekme="${k}"${eb !== sekme ? ` data-altbolum="${eb}"` : ''}>${T(t)}${n?`<span class="rz">${n}</span>`:''}</button>`; };
  const sira = `<div class="alt-sekmeler" role="tablist">${sekmeSirasi(ev).map(dug).join('')}</div>`;
  if(ev === b || !BOLUM[b].alt) return sira;
  const g = altSecili(b), gor = altAcik(b).filter(x => !(BOLUM[b].gizli||[]).includes(x[0]) || x[0] === g);
  return sira + `<div class="gorunum-sec" role="group" aria-label="${esc(T('b_' + b))}">${gor.map(([k, t]) => `<button type="button" class="cip${k===g?' on':''}" aria-pressed="${k===g}" data-altsekme="${k}">${T(t)}</button>`).join('')}</div>`;
}
const altAcik = b => BOLUM[b].alt.filter(x => kurucuMu() || !(BOLUM[b].ic||[]).includes(x[0]));
const altSecili = b => { const B = BOLUM[b]; if(!B || !B.alt) return ''; const L = altAcik(b); return alt[b] && L.some(x=>x[0]===alt[b]) ? alt[b] : L[0][0]; };
const bolumNo = b => String(gorunenBolumler().indexOf(b)+1).padStart(2,'0');
// Tur 3 page header, one for every page (TUR3-DUZEN-SISTEMI §3.3): optional top line (kas), the page's one h1, one
// "what it is for" sentence, the right side (at most 1 filled + 1 outlined button), tabs. h1: extra attributes.
const sayfaBas = ({kas='', baslik, neden='', sag='', sekmeler='', h1=''}) => '<div class="bolum-bas sayfa-bas"><div>' + (kas ? '<div class="sayfa-kas">' + kas + '</div>' : '')
  + '<h1 class="b-sayfa"' + h1 + '>' + baslik + '</h1>' + (neden ? '<p class="neden">' + neden + '</p>' : '') + '</div>'
  + (sag ? '<div class="bolum-sag">' + sag + '</div>' : '') + '</div>' + (sekmeler ? altSekmeler(sekmeler) : '');  // plain strings: the embedded-text scan reads no nested templates
const bolumBas = (b, sag='') => sayfaBas({baslik:T('b_'+(SEKME_EV[b] && BOLUM[SEKME_EV[b]] ? SEKME_EV[b] : b)), neden:T('n_'+b), sag, sekmeler:b});
// Tur 3 right panel (TUR3-DUZEN-SISTEMI §3.4, layout B): at most 3 cards beside the main column, sticky while it scrolls;
// under 1200 px the same cards sit in a closed Summary row above the main column. No card, no panel: the main column widens.
const sayfaGovde = (ana, kartlar=[]) => { const K = kartlar.filter(Boolean).slice(0, 3); if(!K.length) return ana;
  const ic = K.map(k => '<section class="panel yan-kart">' + k + '</section>').join('');
  return '<details class="yan-ozet"><summary>' + T('yan_ozet') + '</summary>' + ic + '</details>'
    + '<div class="sayfa-govde"><div class="sayfa-ana">' + ana + '</div><aside class="sag-panel" aria-label="' + esc(T('yan_ozet')) + '">' + ic + '</aside></div>'; };
// panel data that arrives after the page is drawn: rebuild the body around the same nodes, they keep their state
const yanYenile = kartlar => { const kok = document.getElementById('icerik'), bas = kok && kok.querySelector(':scope > .sayfa-bas'); if(!bas) return;
  const eski = kok.querySelector(':scope > .sayfa-govde'), ana = eski && eski.querySelector(':scope > .sayfa-ana');
  const N = ana ? [...ana.childNodes] : [...kok.childNodes].slice([...kok.childNodes].indexOf(bas) + 1).filter(n => !(n.classList && n.classList.contains('yan-ozet')));
  kok.querySelectorAll(':scope > .yan-ozet').forEach(e => e.remove());
  const t = document.createElement('template'); t.innerHTML = sayfaGovde('<i data-yanyer></i>', kartlar);
  t.content.querySelector('[data-yanyer]').replaceWith(...N); if(eski) eski.remove(); bas.after(t.content); };

/* one filled (main) button per screen: the first stays filled, later ones are outlined. Run in the same task as the
   HTML is set, before anything reads layout: a class changed after the first style pass animates (--gecis), and a
   screen that redraws every second (agent desk, plan cards) then kept its buttons half-faded, grey, "switched off" (T17).
   A pressed choice (aria-pressed) is a selected segment, not an action: it never takes the main place. */
function tekAna(kok){ kok.querySelectorAll('button.dug:not(.ikinci):not(.yesil):not(.tehlike):not([aria-pressed])').forEach((b, i) => { if(i) b.classList.add('ikinci'); }); }
async function ciz(){
  const B = BOLUM[sekme] || BOLUM.bugun; if(!B) return;
  const a = altSecili(sekme), kok = $('#icerik');
  const kabuk = !!(window.ayarAilesi && window.ayarAilesi(sekme));  // Tur 22: a set-once section opens inside the Settings shell (bolumler/ayarlar.js)
  kok.dataset.tip = kabuk ? 'ayar' : B.tip || (MOVED[a] && SAYFA_TIP[a]) || SAYFA_TIP[sekme] || 'liste';  // K28: the Files tab keeps its full-width reader
  // inner scroll positions (reader list, text) survive a redraw when the same section/tab stays open
  const anahtar = sekme+'/'+a+'/'+(window.projeOdak||''), ayni = ciz.son === anahtar, kay = ayni ? [...kok.querySelectorAll('.ok-liste, .md')].map(e=>e.scrollTop) : null; ciz.son = anahtar;
  // 21 Oct: a <details> the person opened or closed by hand survives a redraw (Done items "..." closed on press). Only those that differ from
  // the drawn default are carried; one the code opens on purpose (e.g. decisions) is not overridden. Key = the summary text (numbers as #) + its order among equal summaries.
  const detAnah = () => { const n = {}; return [...kok.querySelectorAll('details')].map(d => { const k = ((d.querySelector(':scope>summary')||{}).textContent||'').replace(/\d+/g,'#').trim(); return k + '|' + (n[k] = (n[k]||0) + 1); }); };
  const det = ayni ? Object.fromEntries(detAnah().map((k,i)=>[k, kok.querySelectorAll('details')[i]]).filter(([,d]) => '_ilk' in d && d.open !== d._ilk).map(([k,d]) => [k, d.open])) : null;
  try{ const h = await B.ciz(a); kok.innerHTML = kabuk ? window.ayarKabuk(sekme, h) : h; tekAna(kok); if(B.sonra) await B.sonra(kok, a); }
  catch(e){ console.error(e); kok.innerHTML = `<div class="bos">${T('hata')}</div>`; }
  if(kay) kok.querySelectorAll('.ok-liste, .md').forEach((e,i)=>{ if(kay[i]!=null) e.scrollTop = kay[i]; });
  const D = kok.querySelectorAll('details'); D.forEach(d => d._ilk = d.open);
  if(det) detAnah().forEach((k,i)=>{ if(k in det) D[i].open = det[k]; });
  const k = $('#kahraman-obje'); if(k) obje(k, {});
  if(sekme === 'bugun') canliAdimlar(kok);
  kok.dataset.cizildi = anahtar + '#' + (ciz.n = (ciz.n || 0) + 1); // this screen finished drawing (tests wait on it, not on time)
}
/* Z-21 live step list: the cards the agent works on right now and their last steps (GET /api/v2/card/live). While something runs it
   asks at the interval the server gives (1 s while running, 4 s idle; 1 s for 30 s after a write: canliAra). "Stop and take over" hands the card back to the person
   (the agent's lease ends, its next step is refused; the steps and the evidence stay). */
const CANLI = {tr:{izle:'İzle', calisan:'Ajanlar çalışıyor', bas:'Canlı adımlar', bos:'Şu an çalışan ajan yok. Bir işi ajana verince adımlarını burada canlı görürsün.', sn:n=>n<60?`${n} sn`:`${Math.floor(n/60)} dk`, dur:'Durdur ve devral', durdu:'İş sende; ajan durdu.', onay:'senin onayını bekliyor', adim:'çalışıyor', stepDone:'bir adımı bitirdi'},
  en:{izle:'Watch', calisan:'Agents working', bas:'Live steps', bos:'No agent is working right now. Give a job to an agent and its steps show here live.', sn:n=>n<60?`${n} s`:`${Math.floor(n/60)} min`, dur:'Stop and take over', durdu:'The job is yours; the agent stopped.', onay:'waiting for your approval', adim:'working', stepDone:'finished a step'}};
const CT = (k, ...x) => { const v = (CANLI[A.dil]||CANLI.en)[k]; return typeof v === 'function' ? v(...x) : v; };
// a raw engine id (AGENT-1, ajan_2) is never shown: the agent's own name (Assistant or the name given at setup) is
// a connection id shows as the app's name; shortcut: same rows as the card module's connection names, add both
const BAG_AD = {claude:'Claude Code', claudedesktop:'Claude Desktop', codex:'Codex', cursor:'Cursor', gemini:'Gemini CLI', opencode:'OpenCode'};
const canliKim = w => { const b = /^bag_([a-z]+)_[0-9a-f]{6}$/.exec(String(w || ''));
  return b ? BAG_AD[b[1]] || b[1].charAt(0).toUpperCase() + b[1].slice(1) : !w || /^(agent|ajan)[-_ ]?\d+$/i.test(String(w)) || /^(claude|ajan)$/.test(String(w)) ? AD() : String(w); };
// a live step in plain words (owner 28 Oct: "claim wrk_baccf482", "plan with 1 connections: waiting for the person"):
// the engine's log line is English and carries ids, so the screen says what kind of step it was, never the line itself
const LIVE_APPROVAL = new Set(['plan_sor', 'izin_sor', 'uretim_sor', 'human_ask']);
const liveStep = x => { const g = (T('gc_ne') || {})[x.kind];
  if(x.kind === 'work_handoff' && x.summary) return x.summary;  // the agent's own words when it hands over
  return LIVE_APPROVAL.has(x.kind) ? CT('onay') : x.kind === 'step_submit' ? CT('stepDone') : typeof g === 'string' ? g : CT('adim'); };
/* Z-21 / K-36: after a write (often "give this to the agent") both live lists ask every second for 30 s, so the
   agent's first step shows within ~1 s; otherwise the server's own interval. */
let canliHizli = 0;
const canliAra = d => Date.now() < canliHizli ? 1000 : ((d && d.poll_after_ms) || 15000);
function canliDurt(){ canliHizli = Date.now() + 30000;
  if(sekme === 'bugun'){ clearTimeout(canliAdimlar.z); canliAdimlar.z = setTimeout(() => canliAdimlar($('#icerik')), 1000); }
  if(typeof window.canliDongu === 'function'){ clearTimeout(window.canliDongu.z); window.canliDongu.z = setTimeout(window.canliDongu, 1000); } }
async function canliAdimlar(kok){
  clearTimeout(canliAdimlar.z);
  if(sekme !== 'bugun' || !kok) return;
  let d = null; try{ const r = await fetch('/api/v2/card/live'); if(r.ok) d = (await r.json()).data; }catch(_){ }
  if(!d) return;  // a copy without the work engine: nothing to show
  let e = kok.querySelector('[data-rota="canli-adimlar"]');
  if(!e){ e = document.createElement('section'); e.className = 'panel'; e.dataset.rota = 'canli-adimlar'; e.setAttribute('aria-live', 'polite'); e.style.marginBottom = '16px';
    const bas = kok.querySelector('.karar-blok') || kok.querySelector('.bolum-bas'); bas ? bas.after(e) : kok.prepend(e);  // simple desk: the agenda comes after your decisions
    e.addEventListener('click', async ev => { const b = ev.target.closest('[data-canli-dur]'); if(!b) return;
      try{ await post('/api/v2/card/take-over', {work_id: b.dataset.canliDur}); tost(CT('durdu')); canliAdimlar(kok); }catch(err){ tost(err.message || T('hata')); } }); }
  // simple desk / glow (#283): each running agent is a card in its colour: character, last step, a progress bar, Take over
  const rol = r => window.rolBul ? window.rolBul((r.who || '') + ' ' + (r.title || '')) : 'asistan';
  e.innerHTML = d.running.length
    ? `<div class="b-kucuk">${CT('calisan')} <span class="rz">${d.running.length}</span></div><div class="ajan-kartlar">${d.running.map(r => { const n = r.steps.length, son = r.steps[n - 1];
      return `<div class="ajan-kart" style="--rc:var(--k-${rol(r)})"><div class="ajan-kart-ust"><span class="kr-kutu" aria-hidden="true">${window.karakter ? window.karakter(rol(r), 26, 'calisiyor') : ''}</span>
      <div><div class="baslik">${esc(r.title)}</div><div class="alt">${esc(canliKim(r.who))}${son ? ' · ' + esc(liveStep(son)) : ''}</div></div></div>
      <div class="ilerleme" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(Math.min(.9, (n + 1) / 6) * 100)}"><i style="width:${Math.round(Math.min(.9, (n + 1) / 6) * 100)}%"></i></div>
      <ol class="adim-liste">${r.steps.map(x => `<li>${esc(liveStep(x))} <span class="soluk">${saatTarih(x.at)}</span></li>`).join('')}</ol>
      <div class="dugmeler"><button class="dug ikinci kucuk" data-canli-dur="${esc(r.id)}">${CT('dur')}</button>${r.project ? `<button class="metin-dug" data-izleproje="${esc(r.project)}">${CT('izle')}</button>` : ''}<span class="bosluk"></span></div></div>`; }).join('')}</div>`
    : `<div class="b-kucuk">${CT('bas')}</div><p class="soluk" style="font-size:var(--t-4);margin-top:6px">${CT('bos')}</p>`;
  if(!document.hidden) canliAdimlar.z = setTimeout(() => canliAdimlar($('#icerik')), canliAra(d));
}
document.addEventListener('visibilitychange', () => { if(!document.hidden && sekme === 'bugun') canliAdimlar($('#icerik')); });
$('#icerik').addEventListener('click', async e => {
  const t = e.target.closest('button,[data-git],[data-tikla],[data-projegit]'); if(!t) return;
  if(t.tagName==='A') e.preventDefault();
  if(t.dataset.git){ if(t.dataset.rapor) window.raporSecili = t.dataset.rapor; if(t.dataset.depoara) window.depoAra = t.dataset.depoara; if(t.dataset.kd) window.kdSecili = t.dataset.kd; if(t.dataset.masaproje !== undefined) window.masaProje = t.dataset.masaproje; return git(t.dataset.git, t.dataset.altgit); }
  if(t.dataset.projegit && t.dataset.kart && window.tuvalAc){ window.tuvalAc(t.dataset.projegit);
    // shortcut: waits for the board to draw the card, upgrade when the board's address names a card
    const id = t.dataset.kart; let n = 0; const z = setInterval(() => { const B = window.TV; if(B && B.ayrintiAc && document.querySelector(`#dunya .dugum[data-id="${CSS.escape(id)}"]`)){ clearInterval(z); B.ayrintiAc(id); } else if(++n > 50) clearInterval(z); }, 100); return; }
  if(t.dataset.projegit){ if(window.tuvalAc) return window.tuvalAc(t.dataset.projegit); window.projeOdak = t.dataset.projegit; return git('projeler', 'projeler'); }  // bug hunt: "Open" opens that project's canvas, not an empty Inbox
  if(t.dataset.altbolum && t.dataset.altbolum !== sekme) return git(t.dataset.altbolum, t.dataset.altsekme || undefined);
  if(t.dataset.altsekme){ alt[sekme] = t.dataset.altsekme; yerel.koy('pano2-alt', JSON.stringify(alt)); history.replaceState(null,'','#'+sekme+'/'+alt[sekme]); return ciz(); }
  if(t.dataset.ac==='sef') return cekmeceAc();
  if(t.dataset.kaynak){ try{ await post('/api/yakala', JSON.parse(t.dataset.kaynak)); tost(T('kaydedildi')); t.disabled=true; }catch(_){ tost(T('hata')); } return; }
  if(t.dataset.katki){ return pencere('katki', JSON.parse(t.dataset.katki)); }
  if(t.dataset.kopyala){ return kopyala(t.dataset.kopyala); }
  const B = BOLUM[sekme]; if(B && B.tikla) return B.tikla(e, t);
});
$('#icerik').addEventListener('change', e => { const B = BOLUM[sekme]; if(B && B.degisti) B.degisti(e); });
$('#icerik').addEventListener('input', e => { const B = BOLUM[sekme]; if(B && B.girdi) B.girdi(e); });
$('#icerik').addEventListener('submit', e => { const B = BOLUM[sekme]; if(B && B.gonder){ e.preventDefault(); B.gonder(e); } });

/* ================= SEARCH (one box, everything) ================= */
function aramaHavuzu(){
  const H = [];
  if(!V) return H;  // Ctrl K before the data arrives: pages and actions still come from the wrappers
  (V.projeler||[]).forEach(p=>H.push({tur:T('b_projeler'), baslik:p.ad, alt:p.amac, git:'projeler'}));
  (V.oneriler||[]).forEach(o=>H.push({tur:T('b_projeler'), baslik:o.baslik, alt:o.ne_yapacagiz, git:'projeler', altgit:'oneriler'}));
  (V.depo||[]).forEach(d=>H.push({tur:T('b_bilgi'), baslik:d.ad, alt:d.ne_icin, link:d.link}));
  (V.raporlar||[]).forEach(r=>H.push({tur:T('tRapor'), baslik:r.baslik||r.ad, alt:r.ad, git:'bilgi', altgit:'raporlar', rapor:r.ad}));
  (V.kararlar||[]).forEach(r=>H.push({tur:'ADR', baslik:r.baslik||r.ad, alt:r.ad, git:'bilgi', altgit:'kd', kd:'karar|'+r.ad}));
  (V.dersler||[]).forEach(r=>H.push({tur:T('tDers'), baslik:r.baslik||r.ad, alt:r.ad, git:'bilgi', altgit:'kd', kd:'ders|'+r.ad}));
  (V.radar_onemli?.liste||[]).forEach(x=>H.push({tur:T('b_radar'), baslik:x.baslik, alt:x.neden, link:x.url}));
  (V.mesajlar||[]).forEach(m=>H.push({tur:AD(), baslik:kisalt(gorunen(m.metin),90), alt:(m.yanitlar||[]).map(y=>y.metin).join(' '), sef:true}));
  (V.sorular||[]).forEach(s=>H.push({tur:'?', baslik:s.soru, alt:s.cevap||s.neden, git:'arsiv', altgit:'sorular'}));
  (V.lonca||[]).forEach(z=>H.push({tur:T('b_kurallar'), baslik:z.ad, alt:z.ozet, git:'kurallar'}));
  /* 20 Oct (spec B7): everything is searchable */
  const K_ = V.konular||{};
  (K_.konular||[]).forEach(k=>H.push({tur:'Konu', baslik:k.ad, alt:`${k.durum} · ${(k.anahtar||[]).join(', ')}`, git:'radar', altgit:'konular'}));
  (K_.otopsi||[]).forEach(o=>H.push({tur:'Araştırma', baslik:`#${o.no} ${o.ad}`, alt:o.md_durum, git:'radar', altgit:'konular'}));
  (K_.kaynaklar||[]).forEach(k=>H.push({tur:'Kaynak', baslik:k.ad, alt:`${k.grup} · ${k.durum}`, git:'radar', altgit:'konular'}));
  (V.rutinler||[]).forEach(r=>H.push({tur:'Rutin', baslik:r.ad, alt:`${r.aktif===false?'kapalı':'açık'} · ${r.siklik||''} ${r.saat||''} · ${r.ne||''}`, git:'rutinler'}));
  (V.istekler||[]).forEach(x=>H.push({tur:'İstek', baslik:x.metin, alt:x.durum, git:'kontrol', altgit:'istekler'}));
  (V.hizli||[]).forEach(x=>H.push({tur:'Hızlı tarama', baslik:x.metin||'görsel', alt:(x.sonuclar||[]).map(s=>s.baslik||'').join(' · '), git:'radar', altgit:'hizli'}));
  Object.entries((V.kapanis||{}).kartlar||{}).forEach(([id,k])=>H.push({tur:'Kapanış', baslik:k.ad||id, alt:k.oneri||'', git:'bugun'}));
  return H.filter(x => !IC_BOLUM.includes(x.git) || bolumAcik(x.git));  // a hit the person cannot open dropped them on Today
}
const kucult = s => String(s||'').toLocaleLowerCase('tr').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/ı/g,'i');
$('#ara').addEventListener('input', e => {
  const q = kucult(e.target.value.trim()), kutu = $('#ara-sonuc');
  if(q.length<2){ kutu.classList.remove('acik'); return; }
  const kel = q.split(/\s+/);
  const L = aramaHavuzu().filter(x => { const m = kucult(x.baslik+' '+x.alt); return kel.every(k=>m.includes(k)); }).filter((x,_,H_)=>{ const n = (aramaHavuzu.say ||= {}); if(_===0) for(const k in n) delete n[k]; n[x.tur]=(n[x.tur]||0)+1; return n[x.tur]<=6; }).slice(0,40);  /* 20 Oct: at most 6 of each kind (so routines/topics/sources show too) */
  kutu.innerHTML = L.length ? L.map((x,i)=>`<button data-i="${i}"><span class="etiket">${esc(x.tur)}</span><span><b style="font-weight:600">${esc(kisalt(x.baslik,90))}</b><br><span class="soluk" style="font-size:var(--t-3)">${esc(kisalt(x.alt,120))}</span></span></button>`).join('') : `<div class="bos" style="border:0">—</div>`;
  kutu._L = L; kutu.classList.add('acik');
});
$('#ara-sonuc').addEventListener('click', e => {
  const b=e.target.closest('[data-i]'); if(!b) return; const x=$('#ara-sonuc')._L[+b.dataset.i]; $('#ara-sonuc').classList.remove('acik');
  if(x.rapor) window.raporSecili = x.rapor; if(x.kd) window.kdSecili = x.kd;
  if(x.sef) return cekmeceAc(); if(x.git) return git(x.git, x.altgit); if(x.link) open(x.link,'_blank','noopener');
});
addEventListener('keydown', e => {
  if((e.key==='/' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) || ((e.ctrlKey||e.metaKey) && e.key.toLowerCase()==='k')){ e.preventDefault(); $('#ara').focus(); }
  if(e.key==='Escape') $('#ara-sonuc').classList.remove('acik');  // windows close through kapanir()
});
document.addEventListener('click', e => { if(!e.target.closest('.ara-kap')) $('#ara-sonuc').classList.remove('acik'); });

/* ================= "NOTIFY THE ASSISTANT": report unread notes with one signal (formerly "send to Claude") ================= */
function okunmamislar(){
  if(!V) return 0;  // the live loop can tick before the first data arrives (beta, slow link)
  let n = 0;
  n += (V.mesajlar||[]).filter(m=>!m.okundu).length;
  n += (V.sorular||[]).filter(s=>s.durum==='cevaplandi' && !s.claude_okudu).length;
  (V.gorevler||[]).forEach(g => { n += (g.notlar||[]).filter(x=>x.yazan==='sen' && !x.okundu).length; if(g.yapildi && !g.claude_okudu) n++; if(!g.yapildi && g.is_durumu==='takildim' && !g.claude_okudu) n++; });
  (V.projeler||[]).forEach(p => { n += (p.notlar||[]).filter(x=>x.yazan==='sen' && !x.okundu).length;
    (p.adimlar||[]).forEach(a => { if(a.cevap && !a.claude_okudu) n++; n += (a.notlar||[]).filter(x=>x.yazan==='sen' && !x.okundu).length; }); });
  (V.depo||[]).forEach(d => { n += (d.notlar||[]).filter(x=>x.yazan==='sen' && !x.okundu).length; if(d.deneme_kim==='sahibi' && d.durum==='deneniyor' && !d.claude_okudu) n++; });
  return n;
}
function sinyalCiz(){
  const n = okunmamislar(), s = V.sinyal || {}, b = $('#bildir');
  b.classList.toggle('gizli', !n);
  b.textContent = s.goruldu === false && s.bekleyen ? T('bildirildi', AD()) : T('bildir', n, AD());
}
$('#bildir').onclick = async () => { try{ await post('/api/sinyal', {bekleyen: okunmamislar()}); tost(T('gonderildi', AD())); await tazele(true); }catch(_){ tost(T('hata')); } };

/* ================= URGENT STRIP: only work the owner can solve, that the agents could not get past in 3 ways ================= */
let acilAcik = false;
function acilCiz(){
  const L = (V.acil||[]).filter(x=>x.durum!=='cozuldu').sort((a,b)=>(a.onem==='acil'?0:1)-(b.onem==='acil'?0:1) || String(b.tarih).localeCompare(a.tarih));
  const k = $('#acil');
  if(!L.length){ k.innerHTML = ''; k.classList.add('gizli'); return; }
  k.classList.remove('gizli');
  const pAd = id => ((V.projeler||[]).find(p=>p.id===id)||{}).ad || '';
  k.innerHTML = `<button class="acil-serit" data-acilac><span class="nokta"></span>${esc(T('acilBas', L.length))}<span class="ok">${acilAcik?'▴':'▾'}</span></button>${acilAcik?`<div class="acil-govde">${L.map(x=>`<div class="acil-kart">
    <div class="b-kucuk">${x.onem==='acil'?'<span class="kir">● </span>':''}${esc(x.baslik)}</div>${x.proje?`<div class="etiket" style="margin-top:4px">${esc(kisalt(pAd(x.proje),70))}</div>`:''}
    <div style="margin-top:8px"><b class="kir">${T('sendenIstenen')}:</b> ${esc(x.sen||'')}</div>
    ${(x.denenen||[]).length?`<details style="margin-top:6px"><summary class="etiket">${T('denediklerimiz', x.denenen.length)}</summary>${x.denenen.map(d=>`<div class="soluk" style="font-size:var(--t-3)">✕ ${esc(d)}</div>`).join('')}</details>`:''}
    ${balonlar(x.notlar)}
    ${x.durum==='sahibi_halletti'?`<div class="soluk" style="margin-top:6px">✓ ${T('halletin')}</div>`:`<textarea id="acil-${esc(x.id)}" rows="2" placeholder="${T('cevabin')}" style="margin-top:8px"></textarea>
    <div class="dugmeler"><button class="dug kucuk" data-acil="${esc(x.id)}" data-islem="cevap">${T('kaydet')}</button><button class="dug ikinci kucuk" data-acil="${esc(x.id)}" data-islem="hallettim">✓ ${T('hallettim')}</button></div>`}</div>`).join('')}</div>`:''}`;
}
$('#acil').addEventListener('click', async e => {
  if(e.target.closest('[data-acilac]')){ acilAcik = !acilAcik; return acilCiz(); }
  const b = e.target.closest('[data-acil]'); if(!b) return;
  const metin = (document.getElementById('acil-'+b.dataset.acil)||{}).value || '';
  if(b.dataset.islem==='cevap' && !metin.trim()) return;
  try{ await post('/api/acil', {id:b.dataset.acil, metin, islem:b.dataset.islem}); tost(T('kaydedildi')); await tazele(true); }catch(_){ tost(T('hata')); }
});

/* ================= OBJECT (Vercel: one strong object on stage) =================
   Uses 3D (three.js, the module in index.html) when ready; when it does not arrive in 4 s (no internet) it draws a 2D fallback. */
// speed: three.js (1.27 MB) only when a 3D object is really drawn, not on every page open (beta "keeps spinning", 23 Oct)
// every file loaded later carries the page's ?v= stamp: without it the beta's CDN stalls ~20 s on each (23 Eki) and nothing caches
function vSurum(){ const src = (document.querySelector('script[src*="cekirdek.js"]') || {}).src || ''; return src.includes('?') ? src.slice(src.indexOf('?')) : ''; }
window.vSurum = vSurum;
function obje3dYukle(){
  if(obje3dYukle.s) return; obje3dYukle.s = 1;
  const el = document.createElement('script'); el.type = 'module'; el.src = '/v2/obje3d.js' + vSurum(); document.head.append(el);
}
function obje(canvas, ayar={}){
  if(window.obje3d) return window.obje3d(canvas, ayar);
  obje3dYukle();
  let oldu = false;
  addEventListener('obje3d-hazir', () => { if(!oldu){ oldu = true; window.obje3d(canvas, ayar); } }, {once:true});
  setTimeout(() => { if(!oldu){ oldu = true; obje2d(canvas, ayar); } }, 4000);
}
function obje2d(canvas, ayar={}){  // fallback: a plain bone-coloured octahedron (with no internet)
  const c = canvas.getContext('2d'); const r = canvas.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio||1);
  canvas.width = (r.width||canvas.width)*dpr; canvas.height = (r.height||canvas.height)*dpr; c.scale(dpr,dpr);
  const w = r.width||canvas.width, h = r.height||canvas.height, R = Math.min(w,h)*.28, ox = w/2, oy = h/2;
  const P = [[ox,oy-R*1.3],[ox-R*.86,oy],[ox+R*.86,oy],[ox,oy+R*1.3]];
  [[0,1,2,'#DCD7CE'],[1,3,2,'#283846']].forEach(([a,b,d,f])=>{ c.beginPath(); c.moveTo(...P[a]); c.lineTo(...P[b]); c.lineTo(...P[d]); c.closePath(); c.fillStyle=f; c.fill(); c.strokeStyle='rgba(255,70,85,.8)'; c.stroke(); });
}

/* ================= MAIN AGENT DRAWER (text + image + label) ================= */
let secilenIs = 'serbest', miniKuruldu = false, ckEtiket = '', ckEkler = [];
/* Tur 22 (findings 5, 8, 10): the Assistant answers in the open project's thread. A free sentence starts the plan's
   intent step (/api/v2/assistant/request); replies are codes rendered here in the person's language. */
let ckBeyin = {}, ckPid = '', ckOneri = '', ckOneriIs = false;
// finding 7: one count for 'waiting for you' everywhere: the person's own requests; the internal change log is folded
const bekleyenIstek = () => ((V && V.bekleyen_degisiklik) || []).filter(x => !x.sistem);
window.bekleyenIstek = bekleyenIstek;
const ckProje = () => { const L = (V && V.projeler) || [], a = (sekme === 'tuval' || sekme === 'calisma') && alt.tuval;
  return (a && L.some(p => p.id === a) ? a : '') || (L.some(p => p.id === ckPid) ? ckPid : ''); };
function ckDurum(m){
  const y = m.yanitlar || [], b = y.find(x => x.kod === 'beyin');
  if(b) return T('cevapladi', esc(b.yazan || AD()));
  if(y.some(x => !x.kod)) return T('cevapladi', esc(AD()));
  if(y.length) return esc(T('ckIslendi'));
  if(m.okundu) return T('okundu');
  const eski = Date.now() - new Date(m.tarih) > 864e5;
  return `${eski ? esc(T('ckCevapsiz')) : T((V && V.ajan_okuyan)===false ? 'okunmadiAjanYok' : 'okunmadi')} · <button type="button" class="metin-dug" data-ckyeniden="${esc(m.id || '')}">${esc(T('ckSimdiIsle'))}</button>`;
}
const ckKurulum = k => { if(!k) return '';
  if(k.yol === 'abonelik' || k.yol === 'dis_ag') return `<div style="margin-top:6px"><button type="button" class="dug kucuk" data-ckkur="${esc(k.taki)}">${esc(T(k.yol === 'abonelik' ? 'ckKurAbonelik' : 'ckKurDisAg', k.ad || ''))}</button><div class="soluk" style="font-size:var(--t-2);margin-top:4px">${esc(T('ckKurNot'))} ${placeButton(T('ckKurNot'))}</div></div>`;
  return `<div style="margin-top:6px"><button type="button" class="cip kucuk" data-ckbagla="1">${esc(k.yol === 'bagla' ? T('ckKurBagla', k.ad || '') : T('yardimciBagla'))}</button></div>`; };
const CK_CEVAPSIZ_MS = 11 * 60 * 1000;  // longer than the gate's own wait: this one will not come any more
const ckBekliyor = (y, hepsi, m, anahtar) => { const ad = (y.beyin || {}).ad || y.ad || '';
  if(Date.now() - new Date(y.tarih) < CK_CEVAPSIZ_MS) return `<div class="soluk" style="margin-top:6px">${esc(T(anahtar, ad))}</div>`;
  return `<div class="soluk" style="margin-top:6px">${esc(T('ckCevapGelmedi', ad))} ${m && m.id ? `<button type="button" class="cip kucuk" data-ckyeniden="${esc(m.id)}">${esc(T('ckYenidenDene'))}</button>` : ''}</div>`; };
const ckCevapVar = hepsi => hepsi.some(x => x.kod === 'beyin' || x.kod === 'beyin_hata');
function ckYanit(y, _i, hepsi, m){
  const bas = ad => `<div class="balon ajan" data-kod="${esc(y.kod || '')}"><span class="t">${esc(ad)} · ${saatTarih(y.tarih)}</span>`;
  if(y.kod === 'plan_acildi'){ const b = y.beyin || {}, cevap = hepsi.some(x => x.kod === 'beyin' || x.kod === 'beyin_hata');
    let s = bas('Ellipix') + esc(T('ckPlanAcildi', y.soru || 0, y.paket || '')) + ` <button type="button" class="cip kucuk" data-ckplan="${esc(y.plan || '')}">${esc(T('ckSorulariAc'))}</button>`;
    if(b.durum === 'calisiyor' && !cevap) s += ckBekliyor(y, hepsi, m, 'ckDusunuyor');
    else if(b.durum === 'mcp') s += `<div class="soluk" style="margin-top:6px">${esc(T('ckMcpSira', b.ad || ''))}</div>`;
    else if(b.durum === 'yok') s += `<div class="soluk" style="margin-top:6px">${esc(T(b.gizli ? 'ckBeyinYokGizli' : 'ckBeyinYok'))}</div>` + (ckBeyin.hazir ? '' : ckKurulum(b.kurulum));
    return s + '</div>'; }
  if(y.kod === 'soru_alindi'){ const b = y.beyin || {};  // a question: the answer comes under it, no plan opens (G18)
    if(b.durum === 'calisiyor') return ckCevapVar(hepsi) ? '' : bas('Ellipix') + ckBekliyor(y, hepsi, m, 'ckSoruCevap') + '</div>';
    return bas('Ellipix') + `<span class="soluk">${esc(b.durum === 'mcp' ? T('ckMcpSira', b.ad || '') : T('ckBeyinYok'))}</span>` + (ckBeyin.hazir ? '' : ckKurulum(b.kurulum)) + '</div>'; }
  if(y.kod === 'islendi') return ckCevapVar(hepsi) ? '' : bas('Ellipix') + esc(T('ckIslendiAjan', y.ad || '')) + ckBekliyor(y, hepsi, m, 'ckDusunuyor') + '</div>';
  if(y.kod === 'islenemedi') return bas('Ellipix') + esc(y.ad ? T('ckMcpSira', y.ad) : T('ckIslenemedi')) + ckKurulum(y.kurulum) + (m && m.id ? ` <button type="button" class="cip kucuk" data-ckyeniden="${esc(m.id)}">${esc(T('ckSimdiIsle'))}</button>` : '') + '</div>';
  if(y.kod === 'beyin_hata') return bas('Ellipix') + esc(T('ckHata_' + (['kota','giris','model','ag','donmus'].includes(y.hata_kod) ? y.hata_kod : 'diger'), y.ad || '')) + (m && m.id ? ` <button type="button" class="cip kucuk" data-ckyeniden="${esc(m.id)}">${esc(T('ckYenidenDene'))}</button>` : '') + ` <button type="button" class="cip kucuk" data-ckbagla="1">${esc(T(['kota','model'].includes(y.hata_kod) ? 'ckBaskaSec' : 'ckOnar'))}</button>` + (y.hata ? `<details style="margin-top:6px"><summary class="soluk">${esc(T('ckAyrinti'))}</summary><span class="soluk" style="font-size:var(--t-2)">${esc(y.hata)}</span></details>` : '') + '</div>';
  if(y.kod === 'beyin' && m && m.id && hepsi.some(x => x.kod === 'soru_alindi')) return bas(y.yazan || AD()) + esc(kisalt(y.metin || '', 800)) + `<div style="margin-top:6px"><button type="button" class="cip kucuk" data-ckisac="${esc(m.id)}">${esc(T('ckIsOlarakAc'))}</button></div></div>`;
  return bas(y.kod === 'beyin' ? (y.yazan || AD()) : AD()) + esc(kisalt(y.metin || '', 800)) + '</div>';
}
// finding 8: the header says who really answers (not the setup wizard's wish) and lets the person pick per project
function ckAltCiz(){ const b = ckBeyin, el = $('#ck-alt'); if(!el) return;
  if(b.hazir === undefined){ el.textContent = T('ckBeyinBakiliyor'); return; }
  const s = b.secilen, durum = !s ? T('ckBasYok') : s.tur === 'mcp' ? T('ckBasMcp', s.ad) : T('ckBasHazir', s.ad);
  const sec = ckProje() && (b.secenekler || []).length > 1 ? `<select id="ck-beyin" aria-label="${esc(T('ckKimCevaplar'))}" style="margin-left:6px;font-size:var(--t-2);padding:2px 4px"><option value="">${esc(T('ckEnGuclu'))}</option>${b.secenekler.map(x => `<option value="${esc(x.id)}" ${x.id === b.secim ? 'selected' : ''}>${esc(x.ad)}</option>`).join('')}</select>` : '';
  const n = bekleyenIstek().length;
  el.innerHTML = `<span data-rota="ck-beyin-durum" data-hazir="${s && s.tur !== 'mcp' ? 1 : 0}">${esc(durum)}</span>${n ? ` · <span data-rota="ck-bekleyen">${esc(T('ckBekleyen', n))}</span>` : ''}${sec}${!s && b.kurulum ? ckKurulum(b.kurulum) : ''}`;
}
async function ckBeyinAl(pid){ try{ const r = await fetch('/api/v2/assistant/brain?proje=' + encodeURIComponent(pid || '')); const j = await r.json(); if(r.ok && j.data){ ckBeyin = j.data; ckAltCiz(); } }catch(_){ } }
function planGoster(id){ cekmeceKapat(); window.yeniPlan = id; if(BOLUM.yeni) git('yeni'); else git('icerik', 'plan'); let n = 0;
  const t = setInterval(() => { const el = document.getElementById('pl-' + id); if(el || ++n > 40){ clearInterval(t); if(el) el.scrollIntoView({block:'start'}); } }, 150); }
window.planGoster = planGoster;
// no project open: the system proposes kind, place and method; nothing lands anywhere until the person picks (finding 2)
function ckOneriCiz(metin, o){
  ckOneri = metin; const g = $('#ck-gecmis'), eski = g.querySelector('[data-rota="ck-oneri"]'); if(eski) eski.remove();
  const P = ((V && V.projeler) || []).filter(p => !['arsiv','tuttu','tutmadi'].includes(p.durum) && !p.gelen && p.id !== 'p-gelen' && p.id !== o.proje);
  g.insertAdjacentHTML('beforeend', `<div class="panel" data-rota="ck-oneri" style="padding:12px;margin:8px 0">
    <div class="b-kucuk">${esc(T('ckOneriBas'))}</div><p class="soluk" style="font-size:var(--t-3);margin:4px 0 8px">${esc(o.paket ? T('ckOneriPaket', o.paket.baslik) : o.closed_pack ? T('ckProposalPackClosed', o.closed_pack.baslik) : T('ckOneriPaketYok'))}</p>
    ${o.tur === 'is' && o.proje ? `<button type="button" class="dug kucuk" data-ckyer="${esc(o.proje)}">${esc(T('ckOneriIs', o.proje_ad || o.proje))}</button>` : ''}
    <label class="etiket" for="ck-yeni-ad">${esc(T('ckOneriAd'))}</label>
    <div style="display:flex;gap:6px;align-items:center"><input id="ck-yeni-ad" type="text" maxlength="60" value="${esc(o.ad || '')}" style="flex:1"><button type="button" class="dug ${o.tur === 'is' ? 'ikinci ' : ''}kucuk" data-ckyer="yeni">${esc(T('ckOneriYeni'))}</button></div>
    ${P.length ? `<label class="etiket" for="ck-oneri-proje">${esc(T('ckOneriBaska'))}</label><div style="display:flex;gap:6px;align-items:center"><select id="ck-oneri-proje" style="flex:1">${P.map(p => `<option value="${esc(p.id)}"${p.id === ckProje() ? ' selected' : ''}>${esc(p.ad || p.id)}</option>`).join('')}</select><button type="button" class="dug ikinci kucuk" data-ckyer="sec">${esc(T('ckEkle'))}</button></div>` : ''}
  </div>`);
  g.scrollTop = g.scrollHeight;
}
// "+ Ekle" and the empty canvas hand a sentence to the same proposal (one path, finding 2)
window.asistanOner = async (metin, pid) => { cekmeceAc(); $('#ck-metin').value = metin;
  try{ if(pid) return await ckIstek(metin, pid); await ckProjesiz(metin); }catch(_){ tost(tost.sonHata || T('hata')); } };
// no project open: a question is answered right here; anything else gets the proposal
async function ckProjesiz(metin, isAc){
  const j = await post('/api/v2/assistant/request', {metin, dil: A.dil, is_ac: !!isAc}), d = j.data || {};
  ckOneriIs = !!isAc;
  if(!d.soru) return ckOneriCiz(metin, d.oneri);
  $('#ck-metin').value = ''; await tazele(true); cekmeceAc();
  if(((d.yanit || {}).beyin || {}).durum === 'calisiyor') ckBekle(d.mesaj);
}
async function ckIstek(metin, pid, yeniAd, isAc){
  const j = await post('/api/v2/assistant/request', {metin, proje: pid, yeni_ad: yeniAd || '', dil: A.dil, is_ac: !!(isAc || ckOneriIs)}), d = j.data || {};
  ckPid = d.proje || ckPid; ckOneri = ''; ckOneriIs = false; $('#ck-metin').value = '';
  await tazele(true); cekmeceAc();
  if(((d.yanit || {}).beyin || {}).durum === 'calisiyor') ckBekle(d.mesaj);
  return d;
}
// "Open as a job" on a card and the Apply line write a message only: from here it goes to the agent (G29)
const ckOtoGiden = new Set();
function ckOtoIsle(){ const yeni = Date.now() - 120000;
  for(const m of (V && V.mesajlar) || []){
    if(!['kart-is', 'uygula'].includes(m.etiket) || m.okundu || (m.yanitlar || []).length || ckOtoGiden.has(m.id) || new Date(m.tarih) < yeni) continue;
    ckOtoGiden.add(m.id);
    fetch('/api/v2/assistant/process', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({mesaj: m.id})}).then(() => ckBekle(m.id)).catch(() => {});
  } }
// the brain answers in the background; the drawer picks the answer up when it lands (the gate's own wait at most)
function ckBekle(mid){ let n = 0;
  const t = setInterval(async () => { await tazele(true).catch(() => {});
    const m = ((V && V.mesajlar) || []).find(x => x.id === mid), bitti = m && (m.yanitlar || []).some(x => x.kod === 'beyin' || x.kod === 'beyin_hata');
    if(bitti || ++n > 210){ clearInterval(t); if($('#cekmece').classList.contains('acik')) cekmeceAc(); } }, 3000); }
function cekmeceAc(is){
  if(is) secilenIs = is;
  $('#ck-ad').textContent = AD();
  ckAltCiz();
  $('#ck-isler').innerHTML = ISLER.map(i=>`<button class="cip ${i===secilenIs?'on':''}" data-is="${i}">${T('is_'+i)}</button>`).join('');
  $('#ck-etiket').innerHTML = T('etiketler').map(x=>`<button class="cip kucuk ${x===ckEtiket?'on':''}" data-etiket="${esc(x)}">${esc(x)}</button>`).join('');
  $('#ck-yol').textContent = T('yolKuyruk');
  $('#ck-ipucu').textContent = T('resimIpucu'); $('#ck-resim-et').textContent = '+ ' + T('resimEkle');
  ekCiz();
  // finding 5: the open project's own thread; other projects' messages fold under one line, never mixed in
  const pid = ckProje(), tum = (V && V.mesajlar)||[]; // the drawer can open before the first data load lands
  const M = tum.filter(m => (m.proje||'') === pid).slice(-12), digerN = tum.length - tum.filter(m => (m.proje||'') === pid).length;
  $('#ck-gecmis').innerHTML = (digerN ? `<div class="soluk" style="font-size:var(--t-3);margin-bottom:8px" data-rota="ck-diger">${esc(T('ckDiger', digerN))}</div>` : '') + M.map(m=>`<div class="balon sen" data-mesaj="${esc(m.id||'')}"><span class="t">${saatTarih(m.tarih)}${m.etiket?' · '+esc(m.etiket):''} · ${ckDurum(m)}</span>${esc(kisalt(gorunen(m.metin),600))}${(m.ekler||[]).map(ekResim).join('')}</div>${(m.yanitlar||[]).map((y,i,h) => ckYanit(y,i,h,m)).join('')}`).join('');
  if((V && V.ajan_okuyan)===false && !ckBeyin.hazir) $('#ck-gecmis').insertAdjacentHTML('afterbegin', `<div class="sol-cizgi" id="ck-ajanyok" style="font-size:var(--t-3);margin-bottom:8px">${T('ajanYokNot')} <button type="button" class="cip kucuk" data-ckbagla="1">${T('yardimciBagla')}</button></div>`);
  ckBeyinAl(pid);
  $('#cekmece').classList.add('acik'); $('#perde').classList.add('acik');
  setTimeout(()=>{ const g=$('#ck-gecmis'); g.scrollTop=g.scrollHeight; $('#ck-metin').focus(); }, 60);
  if(!miniKuruldu){ obje($('#mini-obje'), {hiz:1.6, ip:false, halka:false, zemin:false, uzak:6.4}); miniKuruldu = true; }
}
function ekCiz(){ $('#ck-ekler').innerHTML = ckEkler.map((v,i)=>`<span><img src="${v}" alt=""><button data-ekkaldir="${i}" aria-label="x">×</button></span>`).join(''); }
function resimOku(dosyalar){
  [...dosyalar].filter(f=>f.type.startsWith('image/')).slice(0, 6-ckEkler.length).forEach(f=>{
    if(f.size > 8*1024*1024) return tost('8 MB+');
    const r = new FileReader(); r.onload = () => { ckEkler.push(r.result); ekCiz(); }; r.readAsDataURL(f);
  });
}
function cekmeceKapat(){ $('#cekmece').classList.remove('acik'); $('#perde').classList.remove('acik'); }
$('#sef-ac').onclick = () => cekmeceAc(); $('#ck-kapat').onclick = cekmeceKapat; $('#perde').onclick = cekmeceKapat; kapanir($('#cekmece'), cekmeceKapat);
$('#cekmece').addEventListener('click', async e => {
  const b = e.target.closest('button'); if(!b) return;
  if(b.dataset.is){ secilenIs=b.dataset.is; document.querySelectorAll('#ck-isler .cip').forEach(x=>x.classList.toggle('on', x===b)); }
  if(b.dataset.etiket){ ckEtiket = ckEtiket===b.dataset.etiket ? '' : b.dataset.etiket; document.querySelectorAll('#ck-etiket .cip').forEach(x=>x.classList.toggle('on', x.dataset.etiket===ckEtiket)); }
  if(b.dataset.ekkaldir){ ckEkler.splice(+b.dataset.ekkaldir, 1); ekCiz(); }
  if(b.dataset.ckbagla){ cekmeceKapat(); git('baglantilar', 'ajanlar'); }
  if(b.dataset.ckplan) planGoster(b.dataset.ckplan);
  if(b.dataset.ckkur){ b.disabled = true; try{ const j = await post('/api/v2/assistant/setup', {taki: b.dataset.ckkur}); tost(T('ckKuruldu', ((j.data || {}).secilen || {}).ad || '')); await ckBeyinAl(ckProje()); cekmeceAc(); }catch(_){ tost(tost.sonHata || T('hata')); b.disabled = false; } }
  if(b.dataset.ckyeniden){ b.disabled = true; try{ await post('/api/v2/assistant/process', {mesaj: b.dataset.ckyeniden}); await tazele(true); cekmeceAc(); ckBekle(b.dataset.ckyeniden); }catch(_){ tost(tost.sonHata || T('hata')); b.disabled = false; } }
  if(b.dataset.ckisac){ const m = ((V && V.mesajlar) || []).find(x => x.id === b.dataset.ckisac); if(!m) return; b.disabled = true;
    try{ if(m.proje) await ckIstek(gorunen(m.metin), m.proje, '', true); else await ckProjesiz(gorunen(m.metin), true); }catch(_){ tost(tost.sonHata || T('hata')); b.disabled = false; } }
  if(b.dataset.ckyer){ const y = b.dataset.ckyer, pid = y === 'sec' ? ($('#ck-oneri-proje') || {}).value : y; if(!pid || !ckOneri) return;
    b.disabled = true; try{ await ckIstek(ckOneri, pid, y === 'yeni' ? ($('#ck-yeni-ad') || {}).value : ''); }catch(_){ tost(tost.sonHata || T('hata')); b.disabled = false; } }
});
$('#cekmece').addEventListener('change', async e => { if(e.target.id !== 'ck-beyin') return;
  try{ await post('/api/v2/assistant/brain', {proje: ckProje(), taki: e.target.value}); tost(T('kaydedildi')); }catch(_){ tost(tost.sonHata || T('hata')); }
  ckBeyinAl(ckProje()); });
$('#ck-dosya').addEventListener('change', e => resimOku(e.target.files));
$('#ck-metin').addEventListener('paste', e => { const r = [...(e.clipboardData?.files||[])].filter(f=>f.type.startsWith('image/')); if(r.length){ e.preventDefault(); resimOku(r); } });
$('#cekmece').addEventListener('dragover', e => { e.preventDefault(); });
$('#cekmece').addEventListener('drop', e => { e.preventDefault(); resimOku(e.dataTransfer.files); });
$('#ck-gonder').onclick = async () => {
  const metin = $('#ck-metin').value.trim();
  if(!metin && !ckEkler.length && secilenIs==='serbest') return $('#ck-metin').focus();
  const b = $('#ck-gonder'); b.disabled = true;
  // K-35: the message shows in the panel at once with "sending…"; the agent's own answer comes after
  const yan = document.createElement('div'); yan.className = 'ck-gidiyor'; yan.dataset.rota = 'ilk-yanit'; yan.setAttribute('role', 'status'); yan.setAttribute('aria-busy', 'true');
  yan.innerHTML = `<b>${esc(kisalt(metin || T('is_'+secilenIs), 140))}</b><span class="soluk"> · ${esc(T('gonderiliyor', AD()))}</span>`; $('#ck-gecmis').prepend(yan);
  // finding 4: a free sentence is processed now (plan questions + the brain), never parked as an unread note
  if(secilenIs === 'serbest' && !ckEkler.length && metin.length >= 3){
    try{ const pid = ckProje();
      if(pid) await ckIstek(metin, pid);
      else await ckProjesiz(metin); }
    catch(_){ tost(tost.sonHata || T('hata')); }
    yan.remove(); b.disabled = false; return;
  }
  try{ await post('/api/v2/chief', {is:secilenIs, proje: ckProje(), metin: metin || T('is_'+secilenIs), etiket:ckEtiket, ekler:ckEkler.map(v=>({veri:v}))});
    $('#ck-metin').value=''; ckEkler=[]; ckEtiket=''; await tazele(true); tost(T(V.ajan_okuyan===false?'ajanYokGitti':'gonderildi', AD())); cekmeceAc(); }
  catch(_){ tost(T('hata')); }
  yan.remove(); b.disabled = false;
};

/* ================= IDEA / CONTRIBUTION WINDOW ================= */
function pencere(tur, veri={}){
  const katki = tur==='katki';
  $('#pencere-kutu').innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><div class="etiket kir">${katki?T('ortakEkle'):T('fikirGonder')}</div>${kapatX()}</div><h2 class="b-orta">${katki?T('katkiBas'):T('fikirBas')}</h2><p class="soluk">${katki?T('katkiAlt'):T('fikirAlt')}</p>
    ${katki?`<div class="not-kutu"><b>${esc(veri.metin)}</b>${veri.link?`<br><span style="font-size:var(--t-3);overflow-wrap:anywhere">${esc(veri.link)}</span>`:''}</div>`:''}
    <textarea id="p-metin" rows="4"></textarea>
    <div class="dugmeler" style="justify-content:flex-end"><button class="dug ikinci kucuk" id="p-vaz">${T('vazgec')}</button><button class="dug kucuk" id="p-kay">${katki?T('ortakEkle'):T('gonder')}</button></div>`;
  $('#pencere').classList.add('acik'); setTimeout(()=>$('#p-metin').focus(),50);
  $('#p-vaz').onclick = () => $('#pencere').classList.remove('acik');
  $('#p-kay').onclick = async () => {
    const e2 = $('#p-metin').value.trim();
    const govde = katki ? {...veri, metin: veri.metin + (e2 ? ' — ' + e2 : '')} : {metin: e2, tur:'fikir'};
    if(!govde.metin) return $('#p-metin').focus();
    try{ await post(katki?'/api/v2/contribution':'/api/v2/idea', govde); $('#pencere').classList.remove('acik'); tost(T('kaydedildi')); }
    catch(_){ tost(T('hata')); }
  };
}
$('#fikir-ac').onclick = () => pencere('fikir');
kapanir($('#pencere'));

/* ================= SETUP WIZARD ================= */
let sAdim = 0, sTaslak = null, sihObjeKuruldu = false;
const SIH = ['hos','dil','ajan','bolum','siklik','ozet'];
function sihirbazAc(){
  sTaslak = JSON.parse(JSON.stringify(A));
  sTaslak.ajan.ad = (sTaslak.ajan.adlar||{})[sTaslak.dil] || sTaslak.ajan.ad || (sTaslak.dil==='tr' ? 'Asistan' : 'Assistant');
  if(!sTaslak.ajan.tur) sTaslak.ajan.tur = 'claude-code';
  ISLER.slice(1).forEach(i => { if(!sTaslak.siklik[i]) sTaslak.siklik[i] = 'elle'; });
  // hata avi #15: from Settings it must close without saving too (Esc, ✕); nothing changes until "Finish"
  const sh = $('#sihirbaz'); kapanir(sh, () => sh.classList.remove('acik'));
  if(!sh.querySelector('.sih-x')) sh.insertAdjacentHTML('afterbegin', `<button class="metin-dug sih-x" type="button" data-penkapat="1" aria-label="${esc(T('kapat'))}">✕</button>`);
  sAdim = 0; sh.classList.add('acik'); sihCiz();
  if(!sihObjeKuruldu){ obje($('#sih-obje'), {uzak:9.5}); sihObjeKuruldu = true; }
}
function sihCiz(){
  const ad = sTaslak.ajan.ad || 'Assistant', k = SIH[sAdim], eski = A.dil; A.dil = sTaslak.dil; // the wizard speaks the chosen language
  $('#sihirbaz').lang = sTaslak.dil; // TR upper case: i -> İ (only in the wizard; the page behind stays in its own language)
  const ilerle = `<div class="dugmeler" style="margin-top:8px">${sAdim?`<button class="dug ikinci" data-s="-1">← ${T('s_geri')}</button>`:''}<button class="dug" data-s="1">${k==='hos'?T('s_basla'):k==='ozet'?T('s_bitir'):T('s_ileri')} →</button></div>`;
  const ust = `<div class="adimlar">${SIH.map((_,i)=>`<i class="${i<sAdim?'gecti':i===sAdim?'on':''}"></i>`).join('')}</div><div class="etiket">${String(sAdim+1).padStart(2,'0')} / 06 · ${T('s_'+k)}</div>`;
  let g = '';
  if(k==='hos') g = `<h1 class="b-dev">${T('s_hosBas')}</h1><p class="soluk" style="font-size:var(--t-6);max-width:560px">${T('s_hosP')}</p>
    <div class="etiket">${T('s_parcalar')}</div>
    <div class="harita iki-kolon">${[['h_radar','h_radar_p'],['h_beyin','h_beyin_p'],['h_ajan','h_ajan_p']].map(([a,p])=>`<div><div class="b-kucuk">${esc(T(a, ad))}</div><p>${T(p)}</p></div>`).join('')}</div>`;
  if(k==='dil') g = `<h1 class="b-dev">${T('s_dilBas')}</h1><p class="soluk" style="font-size:var(--t-6)">${T('s_dilP')}</p>
    <div class="secenekler">${[['en','English',T('varsayilan')],['tr','Türkçe',T('secenekDil')]].map(([d,a,b])=>`<button class="secenek ${sTaslak.dil===d?'on':''}" data-dil-s="${d}"><b>${a}</b><span>${b}</span></button>`).join('')}</div>`;
  if(k==='ajan') g = `<h1 class="b-dev">${T('s_ajanBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('s_ajanP')}</p>
    <label class="etiket" for="s-ad">${T('s_ad')}</label><input type="text" id="s-ad" maxlength="24" value="${esc(sTaslak.ajan.ad)}" style="font:650 var(--t-7)/1.1 var(--baslik);text-transform:uppercase;letter-spacing:.02em">
    <div class="etiket">${T('s_tur')}</div>
    <div class="secenekler">${TURLER.map(([t,a])=>`<button class="secenek ${sTaslak.ajan.tur===t?'on':''}" data-tur="${t}"><b>${T(a)}</b><span>${T(a+'_p')}</span></button>`).join('')}</div>
    <label class="etiket" for="s-model">${T('s_model')}</label><input type="text" id="s-model" list="model-oneri" value="${esc(sTaslak.ajan.model)}" placeholder="${esc((MODEL_ONERI[sTaslak.ajan.tur]||[''])[0])}">
    <datalist id="model-oneri">${(MODEL_ONERI[sTaslak.ajan.tur]||[]).map(m=>`<option value="${m}">`).join('')}</datalist>
    <div class="not-kutu">🔒 ${T('s_anahtar')}</div>`;
  if(k==='bolum'){ const tam = [...sTaslak.bolumler.filter(b=>BOLUM[b]), ...SIRA.filter(b=>BOLUM[b] && !sTaslak.bolumler.includes(b))];
    g = `<h1 class="b-dev">${T('s_bolumBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('s_bolumP')}</p>
    <div class="sira-liste">${tam.map(b=>{ const on = sTaslak.bolumler.includes(b); return `<div class="${on?'':'kapali'}"><span class="etiket">${on?String(sTaslak.bolumler.indexOf(b)+1).padStart(2,'0'):'—'}</span><div><div class="b-kucuk">${T('b_'+b)}</div><div class="soluk" style="font-size:var(--t-3)">${String(T('n_'+b)).replace(/<[^>]+>/g,'')}</div></div><div class="ok-d"><button data-yukari="${b}" ${!on||b==='bugun'?'disabled':''} aria-label="up">↑</button><button data-ac-kapa="${b}" ${b==='bugun'?'disabled':''}>${on?T('ac_'):T('kapali')}</button></div></div>`; }).join('')}</div>`; }
  if(k==='siklik') g = `<h1 class="b-dev">${T('s_siklikBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${esc(T('s_siklikP', ad))}</p>
    <div class="siklik">${ISLER.slice(1).map(i=>`<div class="b-kucuk" style="font-size:var(--t-6)">${T('is_'+i)}</div><select data-siklik="${i}">${['elle','gunluk','haftalik','sor'].map(f=>`<option value="${f}" ${sTaslak.siklik[i]===f?'selected':''}>${T('f_'+f)}</option>`).join('')}</select>`).join('')}</div>`;
  if(k==='ozet') g = `<h1 class="b-dev">${esc(T('s_ozetBas', ad))}</h1><p class="soluk" style="font-size:var(--t-6)">${T('s_ozetP')}</p>
    <div class="ozet"><dl><dt>${T('s_dil')}</dt><dd>${sTaslak.dil==='tr'?'Türkçe':'English'}</dd><dt>${T('s_ajan')}</dt><dd><b>${esc(ad)}</b> · ${esc(T((TURLER.find(t=>t[0]===sTaslak.ajan.tur)||[,''])[1]))}${sTaslak.ajan.model?' · '+esc(sTaslak.ajan.model):''}</dd><dt>${T('s_bolum')}</dt><dd>${sTaslak.bolumler.filter(b=>BOLUM[b]).map(b=>T('b_'+b)).join(' → ')}</dd><dt>${T('s_siklik')}</dt><dd>${ISLER.slice(1).map(i=>`${T('is_'+i)}: <span class="soluk">${T('f_'+sTaslak.siklik[i])}</span>`).join('<br>')}</dd></dl></div>
    <div class="not-kutu">🔒 ${T('s_anahtar')}</div>`;
  const yeniAdim = sihCiz.son !== sAdim; sihCiz.son = sAdim;
  $('#sih-sol').innerHTML = ust + g + ilerle;
  if(yeniAdim) $('#sih-sol').scrollTop = 0;
  $('#sih-sag-etiket').textContent = String(sAdim+1).padStart(2,'0') + ' / 06';
  $('#sih-sag-baslik').textContent = k==='ajan'||k==='ozet' ? ad : T('sag'+Math.min(5,Math.max(1,sAdim)));
  A.dil = eski;
}
$('#sih-sol').addEventListener('input', e => {
  if(e.target.id==='s-ad'){ sTaslak.ajan.ad = e.target.value; $('#sih-sag-baslik').textContent = e.target.value || '—'; }
  if(e.target.id==='s-model') sTaslak.ajan.model = e.target.value;
});
$('#sih-sol').addEventListener('change', e => { if(e.target.dataset.siklik) sTaslak.siklik[e.target.dataset.siklik] = e.target.value; });
$('#sih-sol').addEventListener('click', async e => {
  const b = e.target.closest('button'); if(!b) return;
  if(b.dataset.dilS){ sTaslak.ajan.adlar = {...(sTaslak.ajan.adlar||{}), [sTaslak.dil]: sTaslak.ajan.ad.trim()}; sTaslak.dil = b.dataset.dilS; sTaslak.ajan.ad = sTaslak.ajan.adlar[sTaslak.dil] || (sTaslak.dil==='tr'?'Asistan':'Assistant'); return sihCiz(); }
  if(b.dataset.tur){ sTaslak.ajan.tur = b.dataset.tur; return sihCiz(); }
  if(b.dataset.yukari){ const L=sTaslak.bolumler, i=L.indexOf(b.dataset.yukari); if(i>1){ [L[i-1],L[i]]=[L[i],L[i-1]]; } return sihCiz(); }
  if(b.dataset.acKapa){ const L=sTaslak.bolumler, x=b.dataset.acKapa; sTaslak.bolumler = L.includes(x) ? L.filter(y=>y!==x) : [...L, x]; return sihCiz(); }
  if(b.dataset.s){
    if(SIH[sAdim]==='ajan' && !sTaslak.ajan.ad.trim()) return $('#s-ad').focus();
    if(b.dataset.s==='1' && sAdim===SIH.length-1){
      sTaslak.ajan.adlar = {...(sTaslak.ajan.adlar||{}), [sTaslak.dil]: sTaslak.ajan.ad.trim()};
      try{ const r = await post('/api/v2/settings', {dil:sTaslak.dil, ajan:sTaslak.ajan, bolumler:sTaslak.bolumler, siklik:sTaslak.siklik, kurulum_bitti:true}); A = r.ayar; }
      catch(_){ return tost(T('hata')); }
      $('#sihirbaz').classList.remove('acik'); document.documentElement.lang = A.dil; menuCiz(); ciz(); sinyalCiz(); acilCiz(); tost(T('kaydedildi')); return;
    }
    sAdim = Math.max(0, Math.min(SIH.length-1, sAdim + +b.dataset.s)); sihCiz();
  }
});
$('#ayar-ac').onclick = () => BOLUM.ajanlar ? git('ajanlar') : sihirbazAc();  // Setup and settings -> Settings › Agents (WS-2); else the old wizard

/* ================= START (index.html calls it after loading the section files) ================= */
function betikYukle(src){ return new Promise(ok => { const s = document.createElement('script'); s.src = src + '?y=' + Date.now(); s.onload = s.onerror = ok; document.body.appendChild(s); }); }
async function baslat(){
  // Safety net (19 Oct measurement): when a section file failed to load while the server was busy, the section quietly fell out of the menu -> load the missing one once more
  const eksik = SIRA.filter(b => !BOLUM[b]);
  if(eksik.length) await Promise.all(eksik.map(b => betikYukle('/v2/bolumler/' + b + '.js' + vSurum())));
  try{ await yukle(); }catch(e){ $('#icerik').innerHTML = `<div class="bos">${T('sunucuYok', esc(location.host))}</div>`; return; }
  let [h, ha] = location.hash.slice(1).split('/'); if(MOVED[h]){ [h, ha] = MOVED[h]; history.replaceState(null, '', '#' + h + '/' + ha); }
  if(ha) alt[h] = ha; sekme = BOLUM[h] ? h : (yerel.al('pano2-sekme') || A.bolumler[0] || 'bugun'); if(MOVED[sekme]) [sekme, alt.bilgi] = MOVED[sekme];
  if(typeof temaUygula==='function') temaUygula(); menuCiz(); await ciz(); sinyalCiz(); acilCiz(); canliYaz(true);
  if(!A.kurulum_bitti || location.search.includes('kurulum')) sihirbazAc();
}

/* ================= DEVELOPER CHECK: overlapping text + horizontal overflow (owner 19 Oct: "texts can overlap") =================
   In the browser console: await tara()  -> measures the text boxes in every section and inner tab; contents of scrolled/clipped boxes and closed <details> do not count.
   It never runs by itself; anyone adding a section/tab runs it at 375, 820 and 1440 width before finishing. */
function ustUste(kok){
  const kirp = (b, el) => { let L=b.left, R=b.right, U=b.top, D=b.bottom;
    for(let a = el; a && a !== document.body; a = a.parentElement){ const cs = getComputedStyle(a);
      if(/(auto|scroll|hidden|clip)/.test(cs.overflow+cs.overflowX+cs.overflowY) || cs.textOverflow==='ellipsis'){ const r = a.getBoundingClientRect(); L=Math.max(L,r.left); R=Math.min(R,r.right); U=Math.max(U,r.top); D=Math.min(D,r.bottom); } }
    return R-L>1 && D-U>1 ? {left:L,right:R,top:U,bottom:D} : null; };
  const K = [], w = document.createTreeWalker(kok||document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.textContent.trim() ? 1 : 2});
  let n; while((n = w.nextNode())){
    const el = n.parentElement; if(!el || el.closest('.gizli,#sihirbaz:not(.acik),.cekmece:not(.acik),.pencere:not(.acik),.ara-sonuc:not(.acik),script,style,option,datalist')) continue;
    if(innerWidth<=900 && el.closest('.ray:not(.acik)')) continue;
    const d = el.closest('details:not([open])'); if((d && !el.closest('summary')) || !el.checkVisibility()) continue;  // 21 Oct: closed nested <details> summaries do not count either
    const cs = getComputedStyle(el); if(cs.visibility==='hidden' || cs.display==='none' || +cs.opacity===0) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for(const b0 of r.getClientRects()){ const b = kirp(b0, el); if(b) K.push({b, el, t:n.textContent.trim().slice(0,40)}); }
  }
  const S = [];
  for(let i=0;i<K.length;i++) for(let j=i+1;j<K.length;j++){ const a = K[i], c = K[j]; if(a.el===c.el) continue;
    const x = Math.min(a.b.right,c.b.right)-Math.max(a.b.left,c.b.left), y = Math.min(a.b.bottom,c.b.bottom)-Math.max(a.b.top,c.b.top);
    if(x>2 && y>3) S.push(`${a.t} ⟂ ${c.t} (${Math.round(x)}x${Math.round(y)})`); }
  return {sorun:S.slice(0,8), toplam:S.length};
}
/* 21 Oct DESIGN AUDIT (owner: text does not fit, gaps, unbalanced columns). tara() measures this too in every section/tab. Read only.
   a: text broken in the middle of a word · b: an element overflowing its container · c: 300 px+ dead space / unbalanced column · d: overlapping text (ustUste) · e: text under 12 px */
function denetle(kok){
  kok = kok || $('.sahne');
  const gor = el => el.checkVisibility({visibilityProperty:true, opacityProperty:true}) && !(innerWidth<=900 && el.closest('.ray:not(.acik)')) && !el.closest('#sihirbaz:not(.acik),.cekmece:not(.acik),.pencere:not(.acik),.ara-sonuc:not(.acik),script,style,option,textarea,svg');
  const ad = el => (el.className && typeof el.className==='string' ? '.'+el.className.trim().split(/\s+/).slice(0,2).join('.') : el.tagName.toLowerCase()) + ' «' + (el.textContent||'').trim().slice(0,30) + '»';
  const S = {a:[], b:[], c:[], e:[]}, kucuk = new Set();
  const w = document.createTreeWalker(kok, NodeFilter.SHOW_TEXT, {acceptNode: n => n.textContent.trim() ? 1 : 2}); let n;
  while((n = w.nextNode())){
    const el = n.parentElement; if(!el || !gor(el) || el.closest('pre,code,kbd')) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize); if(fs < 12 && !kucuk.has(el)){ kucuk.add(el); S.e.push(fs+'px '+ad(el)); }
    const re = /[\p{L}\p{N}_]{3,}/gu; let m;
    while((m = re.exec(n.textContent))){ const t_ = n.textContent, bas = t_.lastIndexOf(' ', m.index)+1, son = (t_.indexOf(' ', m.index)+1 || t_.length+1)-1, parca = t_.slice(bas, son); if(/[\/_.@:#=&]/.test(parca) || parca.length > 24 || /^\d+$/.test(m[0])) continue;
      const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
      const R = [...r.getClientRects()].filter(x=>x.width>0); if(R.length > 1 && R[R.length-1].top - R[0].top > 2) S.a.push(m[0] + ' · ' + ad(el)); }
  }
  for(const el of kok.querySelectorAll('*')){
    if(!gor(el) || !el.clientWidth) continue; const cs = getComputedStyle(el); if(cs.overflowX !== 'visible' || cs.display === 'inline') continue;
    if(el.scrollWidth > el.clientWidth + 2 && ![...el.children].some(c => c.scrollWidth > c.clientWidth + 2 && getComputedStyle(c).overflowX === 'visible')) S.b.push(`${el.scrollWidth}>${el.clientWidth} ` + ad(el));
  }
  const ic = $('#icerik'), r = ic.getBoundingClientRect(); if(r.width > 0 && r.right > 0 && innerWidth - r.right > 300) S.c.push(`sağda ${Math.round(innerWidth - r.right)} px boş şerit`);  // a full-screen room hides or moves #icerik off screen: no strip
  const icAlt = c => Math.max(c.getBoundingClientRect().top, ...[...c.children].filter(gor).map(x=>x.getBoundingClientRect().bottom)) - c.getBoundingClientRect().top;
  for(const g of kok.querySelectorAll(':is(.iki,.uc,.izgara,.harita,.sutunlar):not(.okuyucu)')){ if(!gor(g)) continue;
    const C = [...g.children].filter(gor), satir = {}; C.forEach(c => (satir[Math.round(c.getBoundingClientRect().top)] ||= []).push(icAlt(c)));
    for(const h of Object.values(satir)) if(h.length > 1 && Math.max(...h) - Math.min(...h) > 300 && Math.max(...h) > 2*Math.min(...h)) S.c.push(`dengesiz sütun ${Math.round(Math.min(...h))}/${Math.round(Math.max(...h))} px ` + ad(g));
  }
  const d = ustUste(kok);
  return {a:S.a.length, b:S.b.length, c:S.c.length, d:d.toplam, e:S.e.length, ornek:{a:S.a.slice(0,6), b:S.b.slice(0,6), c:S.c.slice(0,4), d:d.sorun.slice(0,4), e:S.e.slice(0,6)}};
}
async function tara(){
  const sonuc = {}, top = {a:0,b:0,c:0,d:0,e:0}; let temiz = 0, eskiS = sekme, eskiA = {...alt};
  for(const b of Object.keys(BOLUM)) for(const a of (BOLUM[b].alt ? BOLUM[b].alt.map(x=>x[0]) : [''])){
    git(b, a||undefined); await new Promise(r=>setTimeout(r,900));
    const s = denetle($('.sahne')); for(const k in top) top[k] += s[k];
    if(document.documentElement.scrollWidth > innerWidth+1){ s.tasma = document.documentElement.scrollWidth; }
    if(s.a+s.b+s.c+s.d+s.e || s.tasma) sonuc[b+'/'+a] = s; else temiz++;
  }
  alt = eskiA; git(eskiS);
  return {genislik: innerWidth, temizSayfa: temiz, toplam: top, sorunlu: sonuc};
}

/* AGENT NAME GUARD (19 Oct: the owner named it "Chief"): Turkish upper case turned the foreign name into "CHİEF".
   When the name is in Latin letters every occurrence on the page is wrapped in <span lang="en"> -> upper case gives "CHIEF". The text does not change, only the letter rule. */
/* Names that are Turkish words (the default "Asistan") are not guarded: they are written in Turkish upper case ("ASİSTAN'A") and no space appears before the suffix. */
const TURKCE_ADLAR = ['asistan','yardımcı','danışman','ekip','ajan'];
function adiKoru(kok){
  const ad = AD(); if(A.dil!=='tr' || !/^[A-Za-z][A-Za-z0-9 .-]*$/.test(ad) || !/i/.test(ad) || TURKCE_ADLAR.includes(ad.toLocaleLowerCase('tr'))) return;
  const w = document.createTreeWalker(kok || document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.textContent.includes(ad) && !n.parentElement.closest('[lang="en"],script,style,textarea,option') ? 1 : 2});
  const L = []; let n; while((n = w.nextNode())) L.push(n);
  for(const t of L){
    const parca = t.textContent.split(ad), f = document.createDocumentFragment();
    parca.forEach((p, i) => { if(p) f.append(p); if(i < parca.length-1){ const s = document.createElement('span'); s.lang = 'en'; s.textContent = ad; f.append(s); } });
    t.replaceWith(f);
  }
}
new MutationObserver(() => { clearTimeout(adiKoru.z); adiKoru.z = setTimeout(() => adiKoru(), 30); }).observe(document.body, {childList:true, subtree:true});
// 20 Oct AGENT MODE strip: when clicks in this browser count as an agent's (the built-in Claude browser or a ?kim=<name> cookie) it shows on screen.
// The server resolves who it is on every POST itself (server.py kim_coz); the strip is only for showing. Exit: ?kim=sen in the address (lasting in the built-in browser).
(async function ajanSeridi(){
  try{
    const j = await (await fetch('/api/v2/who')).json();
    if(!j.kim) return;
    const s = document.createElement('div');
    s.id = 'ajan-seridi'; s.setAttribute('role', 'status');
    s.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#F2C94C;color:#0F1923;font:700 var(--t-2)/1.3 "Geist Mono",monospace;letter-spacing:.08em;text-align:center;padding:7px 12px';
    s.textContent = 'AJAN KİPİ · ' + j.kim + ' · bu ekrandaki tıklamalar sahibinin onayı sayılmaz';
    document.body.append(s);
  }catch(_){ }
})();
