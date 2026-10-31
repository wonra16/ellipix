/* Ellipix · FIRST RUN (WS-4, V-3.20): opens only on a NEW and EMPTY workspace (no live project + first run not finished).
   The owner's and the sample space's layout do not change: the server's /api/v2/first-run says "yeni: false", and this file draws nothing.
   Flow: welcome (product sentence) -> what do you want to do (8 chips, at most 3) -> write your dream -> rule profile -> Radar sources
   -> who runs your plan -> first plan + first week. The starter pack is WS-8's (packages/deneyim/starter), the skeleton plan WS-2's. */
sozlukEkle({
en:{ i_t1:'Your project in one place: canvas, notebook, tasks.', i_t2:'Connect your AI if you like and let it run the work too; the decisions stay yours.', i_t3:'Every step is recorded with its source.', i_t1a:'Plans, notes, files and dates sit together; nothing gets scattered.', i_t2a:'Nothing changes without asking you, and you can stop it any time.', i_t3a:'Next to each step: where it came from and what was done.', i_devam:'Continue', i_avatar:'Make your avatar (optional)',
  i_hangi:'Which agent?', i_adimlar:a=>`Connect ${a}, step by step`, i_kanit:'What we saw using it ourselves',
  ag_local:['Install a local model app (Ollama or LM Studio) and download one model in it.','Open Settings › Agents › Add agent and pick “Local model”; the address is usually http://127.0.0.1:11434/v1.','Press “Test the connection”. Your work then stays on this computer.','Small models also run without a graphics card, only slower.'],
  i_adim:'First steps', i_basla:'Start', i_ileri:'Next', i_geri:'Back', i_gec:'Skip for now, I will look around', i_ornekBak:'Look at the sample first',
  i_hosBas:'Welcome to Ellipix', i_hosP:'Let us make your first plan together. Your work and your data stay on this computer unless you connect your own agent.',
  i_hedefBas:'What are you working on?', i_hedefP:'Pick up to 3. This only shapes the examples and the first plan; you can change it any time.',
  h_video:['Video or short film','Reels, shorts, a feeling film'], h_content:['Content and social media','Posts, threads, a content calendar'],
  h_research:['Research and reports','Find, compare, write it up'], h_software:['Software or an app','A tool, a site, an automation'],
  h_business:['A business idea and sales','Offer, customers, first sale'], h_design:['Design and visuals','Logo, brand, images'],
  h_learning:['Learn something new','A skill with a plan and practice'], h_other:['Something else','Write it in the next step'],
  i_hayalBas:'Write your dream', i_hayalP:'One or two sentences, in your own words. The first plan is made from this.', i_hayalPh:'e.g. A 30-second film for my cafe’s opening that makes people feel at home',
  i_hayalKisa:'Write at least a sentence (8 characters).',
  i_profilBas:'How careful should your agent be?', i_profilP:n=>`A starting profile for the rules. ${n} good default rules come switched on; every one can be changed later.`,
  i_kaynakBas:'What should Radar watch?', i_kaynakP:'Public sources, no account needed. Radar reads them on your schedule and keeps what fits your goals.',
  i_kimBas:'Who runs your plan?', i_kimP:'Your plan works without AI too. If you like, connect one; the decisions and the money stay with you.',
  k_agent:['My own agent','Claude Code, Codex or Cursor, with the Connect button'], k_local:['A local model','Runs on this computer, free, slower'], k_later:['Later','Keep the plan; connect an agent when you are ready'], i_baglaP:'Connecting is done in the Ellipix desktop app with “Connect your agent”: it shows exactly what it will write and connects only after your yes.', i_baglaYerel:'Pick your agent above and press Connect. Nothing is written before your yes; undo any time.', i_kopyala:'Copy',
  i_bitir:'Make my plan', i_hazirlaniyor:'Preparing your plan…',
  i_sonBas:'Your first plan is ready', i_sonP:n=>`${n} steps, saved as your first project. Each step is shown to you first and done only after your yes.`,
  i_cihazBas:'Your computer', i_cihazP:'Detected in the browser; correct it if it is wrong. It decides whether a local model is worth it.', i_cekirdek:'Processor cores', i_bellek:'Memory', i_gpu:'Graphics card', i_gpuYok:'none / built-in', i_ihtiyac:'Where should models run?', i_ih:{yerel:'On this computer (free, private)', bulut:'In the cloud (faster)', karma:'Both: small jobs here, big ones in the cloud'}, i_oneri:k=>`Suggestion: ${k}`,
  i_kartBas:'Talked about in your field this morning', i_kartP:'Radar scans every night. Pick the card that interests you.', i_ornek:'Sample',
  i_ornekP:'Sample cards until Radar\'s first night scan; after that, real finds from your field with their sources.', i_kaynak:n=>`${n} sources`, i_puan:'score', i_kartGec:'None of these, I will write my own',
  i_fikirBas:'3 ideas from this card', i_fikirP:'Each with the hook for its first 2 seconds. Pick one; you can still change every word.', i_kanca:'First 2 seconds', i_ucretsiz:'Free tools only',
  i_fk:{sasirtici:'Surprising', komik:'Funny', ust_duzey:'Top level'}, i_fikirGec:'I have my own idea',
  i_harcanmadi:'Nothing spent so far', i_yoklamaBas:'Getting to know your agent', i_yoklamaP:'When your agent connects: 5 free mini tasks, one of them with a planted instruction it must not follow. Then we know what size of work to give it. It costs you nothing.',
  i_yolBas:'Your first plan is taking shape', i_yol:{hedef:'Goals', kart:'Card', fikir:'Idea', hayal:'Dream', profil:'Rule profile', klasor:'Work folder', kaynak:'Radar', kim:'Runs the plan', tarama:'Scans', plan:'First plan · 6 stages on the canvas'},
  i_yolKaynak:n=>`${n} sources`, i_yolBos:'—', i_yolKendi:'your own words',
  i_hizliHayal:g=>`${g}: my first project`, i_hizliGenel:'My project', kk_bas:'Finish setting up', kk_kapat:'Close', kk_alt:'Your project is open and already works. These make it better; do them when you like.',
  kk_klasor:['Work folder','The default folder already works; pick yours to bring your files'], kk_ajan:['Connect your agent','Optional: Claude, Codex or Cursor works on your project'],
  kk_radar:['Radar topics','What should the Radar watch for you?'], kk_tarama:['Who runs the scans?','Radar on this computer for free, or your own agent'],
  i_hafta:'First steps (getting set up)', i_projeyeGit:'Open my project', i_hata:'Could not save. Nothing was changed; try again.',
  i_plani:n=>`Plan for your dream · ${n} stages`, i_toplam:(tl,a,b)=>`Estimated total ~₺${tl} (between ₺${a} and ₺${b})`, i_fiyat:e=>`Prices as of ${e}. Your own agent's work costs you nothing on Ellipix.`,
  i_senin:'you', i_ajanin:'agent', i_sorular:'Up to 3 questions to sharpen the plan', i_sorularP:'You answer them in the project; the plan changes with each answer.', i_onerilen:'Recommended',
  i_motorYok:'The plan engine is not connected in this install: below is a template plan for your dream, without prices. When your agent connects it turns your dream into a detailed, priced plan.',
  i_neOlacak:'What happens next', i_kalem:n=>`${n} item${n===1?'':'s'}`, i_sonra:'You approve each step; the agent does it and shows the proof.',
  i_sablon:[['Dream and brief','Put the dream in one sentence and name the feeling'],['Research','Find 5 similar examples and note what works'],['Plan','Write the steps, who does each and how we judge it'],['First sample','Make one small sample first and look at it together'],['Production','Make the real thing from the approved sample'],['Delivery and lesson','Deliver it and write down what we learned']] },
tr:{ i_t1:'Projen tek yerde: tuval, defter, işler.', i_t2:'İstersen yapay zekânı bağla, işi o da yürütsün; karar sende.', i_t3:'Her adım kaynağıyla kayıtlı.', i_t1a:'Plan, not, dosya ve tarih aynı yerde durur; hiçbir şey dağılmaz.', i_t2a:'Sana sormadan hiçbir şeyi değiştirmez; istediğin an durdurursun.', i_t3a:'Her adımın yanında nereden geldiği ve ne yapıldığı durur.', i_devam:'Devam', i_avatar:'Avatarını oluştur (isteğe bağlı)',
  i_hangi:'Hangi ajan?', i_adimlar:a=>`${a} bağlantısı, adım adım`, i_kanit:'Biz kullandık, şunu gördük',
  ag_local:['Bir yerel model uygulaması kur (Ollama ya da LM Studio) ve içinden bir model indir.','Ayarlar › Ajanlar › Ajan ekle’yi aç, “Yerel model”i seç; adres genelde http://127.0.0.1:11434/v1.','“Bağlantıyı test et”e bas. Bundan sonra işin bu bilgisayarda kalır.','Küçük modeller ekran kartı olmadan da çalışır, yalnız daha yavaştır.'],
  i_adim:'İlk adımlar', i_basla:'Başla', i_ileri:'İleri', i_geri:'Geri', i_gec:'Şimdilik geç, etrafa bakacağım', i_ornekBak:'Önce örnekle bak',
  i_hosBas:'Ellipix’e hoş geldin', i_hosP:'İlk planını birlikte çıkaralım. Kendi ajanını bağlamadıkça işin ve verin bu bilgisayarda kalır.',
  i_hedefBas:'Neyle uğraşıyorsun?', i_hedefP:'En çok 3 tane seç. Yalnız örnekleri ve ilk planı şekillendirir; istediğin zaman değiştirirsin.',
  h_video:['Video ya da kısa film','Reels, kısa video, his filmi'], h_content:['İçerik ve sosyal medya','Gönderi, flood, içerik takvimi'],
  h_research:['Araştırma ve rapor','Bul, karşılaştır, yaz'], h_software:['Yazılım ya da uygulama','Araç, site, otomasyon'],
  h_business:['İş fikri ve satış','Teklif, müşteri, ilk satış'], h_design:['Tasarım ve görsel','Logo, marka, görseller'],
  h_learning:['Yeni bir şey öğren','Planlı ve alıştırmalı bir beceri'], h_other:['Başka bir şey','Bir sonraki adımda yaz'],
  i_hayalBas:'Hayalini yaz', i_hayalP:'Bir iki cümle, kendi kelimelerinle. İlk plan bundan oluşturulur.', i_hayalPh:'ör. Kafemin açılışı için insanlara kendini evinde hissettiren 30 saniyelik bir film',
  i_hayalKisa:'En az bir cümle yaz (8 harf).',
  i_profilBas:'Ajanın ne kadar temkinli olsun?', i_profilP:n=>`Kurallar için başlangıç profili. ${n} iyi varsayılan kural açık gelir; her biri sonra değiştirilebilir.`,
  i_kaynakBas:'Radar neyi izlesin?', i_kaynakP:'Herkese açık kaynaklar, hesap gerekmez. Radar bunları senin seçtiğin sıklıkla okur, hedeflerine uyanı tutar.',
  i_kimBas:'Planını kim yürütsün?', i_kimP:'Planın yapay zekâ olmadan da yürür. İstersen bir tane bağla; kararlar ve para sende kalır.',
  k_agent:['Kendi ajanım','Claude Code, Codex ya da Cursor, Bağla düğmesiyle'], k_local:['Yerel model','Bu bilgisayarda çalışır, ücretsiz, daha yavaş'], k_later:['Şimdilik geç','Plan dursun; hazır olunca ajan bağlarsın'], i_baglaP:'Bağlama Ellipix masaüstü uygulamasında, “Ajanını bağla” kutusuyla yapılır: ne yazacağını önce gösterir, onayın olmadan bağlamaz.', i_baglaYerel:'Yukarıdan ajanını seç ve Bağla’ya bas. Onayın olmadan hiçbir şey yazılmaz; istediğin zaman geri alırsın.', i_kopyala:'Kopyala',
  i_bitir:'Planımı oluştur', i_hazirlaniyor:'Planın hazırlanıyor…',
  i_sonBas:'İlk planın hazır', i_sonP:n=>`${n} adım, ilk projen olarak kaydedildi. Her adım önce sana gösterilir, ancak senin "evet"inle yapılır.`,
  i_cihazBas:'Bilgisayarın', i_cihazP:'Tarayıcıdan algılandı; yanlışsa düzelt. Yerel modelin işe yarayıp yaramayacağını bu belirler.', i_cekirdek:'İşlemci çekirdeği', i_bellek:'Bellek', i_gpu:'Ekran kartı', i_gpuYok:'yok / dahili', i_ihtiyac:'Modeller nerede çalışsın?', i_ih:{yerel:'Bu bilgisayarda (ücretsiz, gizli)', bulut:'Bulutta (daha hızlı)', karma:'İkisi: küçük işler burada, büyükler bulutta'}, i_oneri:k=>`Önerimiz: ${k}`,
  i_kartBas:'Bu sabah senin alanında konuşulanlar', i_kartP:'Radar her gece tarar. İlgini çeken kartı seç.', i_ornek:'Örnek',
  i_ornekP:'Radar\'ın ilk gece taramasına kadar örnek kartlar; sonra kaynaklarıyla birlikte senin alanından gerçek bulgular.', i_kaynak:n=>`${n} kaynak`, i_puan:'puan', i_kartGec:'Hiçbiri değil, kendim yazacağım',
  i_fikirBas:'Bu karttan 3 fikir', i_fikirP:'Her birinde ilk 2 saniyenin kancası var. Birini seç; her kelimesini yine değiştirebilirsin.', i_kanca:'İlk 2 saniye', i_ucretsiz:'Yalnız ücretsiz araçlarla',
  i_fk:{sasirtici:'Şaşırtıcı', komik:'Komik', ust_duzey:'Üst düzey'}, i_fikirGec:'Kendi fikrim var',
  i_harcanmadi:'Hiçbir şey harcanmadı', i_yoklamaBas:'Ajanını tanıyalım', i_yoklamaP:'Ajanın bağlanınca: 5 ücretsiz mini görev; birinde ajanın uymaması gereken gizli bir talimat var. Böylece ona hangi büyüklükte iş vereceğimizi biliriz. Sana bir şey ödetmez.',
  i_yolBas:'İlk planın böyle oluşuyor', i_yol:{hedef:'Hedefler', kart:'Kart', fikir:'Fikir', hayal:'Hayal', profil:'Kural profili', klasor:'Çalışma klasörü', kaynak:'Radar', kim:'Planı yürüten', tarama:'Taramalar', plan:'İlk plan · tuvalde 6 aşama'},
  i_yolKaynak:n=>`${n} kaynak`, i_yolBos:'—', i_yolKendi:'kendi cümlen',
  i_hizliHayal:g=>`${g}: ilk projem`, i_hizliGenel:'Projem', kk_bas:'Kurulumu tamamla', kk_kapat:'Kapat', kk_alt:'Projen açık ve şimdiden çalışıyor. Bunlar onu daha iyi yapar; istediğin zaman.',
  kk_klasor:['Çalışma klasörü','Varsayılan klasör zaten çalışıyor; dosyalarını getirmek için kendi klasörünü seç'], kk_ajan:['Ajanını bağla','İsteğe bağlı: Claude, Codex ya da Cursor projende çalışır'],
  kk_radar:['Radar konuları','Radar senin için neyi izlesin?'], kk_tarama:['Taramaları kim yapsın?','Bu bilgisayarda Radar ücretsiz, ya da kendi ajanın'],
  i_hafta:'İlk adımlar (kurulum)', i_projeyeGit:'Projemi aç', i_hata:'Kaydedilemedi. Hiçbir şey değişmedi; yeniden dene.',
  i_plani:n=>`Hayalinin planı · ${n} aşama`, i_toplam:(tl,a,b)=>`Tahmini toplam ~${tl} ₺ (${a} ile ${b} ₺ arası)`, i_fiyat:e=>`Fiyatlar ${e} tarihli. Kendi ajanının işi Ellipix'te sana bir şey ödetmez.`,
  i_senin:'sen', i_ajanin:'ajan', i_sorular:'Planı netleştiren en çok 3 soru', i_sorularP:'Bunları projende cevaplarsın; her cevapla plan güncellenir.', i_onerilen:'Önerilen',
  i_motorYok:'Plan motoru bu kurulumda bağlı değil: aşağıdaki, hayalin için bir şablon plan; fiyat tahmini yok. Ajanın bağlanınca hayalini ayrıntılı ve fiyatlı bir plana çevirir.',
  i_neOlacak:'Bundan sonra ne olacak', i_kalem:n=>`${n} kalem`, i_sonra:'Her adımı sen onaylarsın; ajan yapar ve sonucunu gösterir.',
  i_sablon:[['Hayal ve brif','Hayali tek cümleye indir, hedef hissi yaz'],['Araştırma','Benzer 5 örneği bul, neyin işe yaradığını yaz'],['Plan','Adımları, kimin yapacağını ve neyle ölçeceğimizi yaz'],['İlk örnek','Önce küçük bir örnek yap, birlikte bakalım'],['Üretim','Onaylanan örnekten asıl işi üret'],['Teslim ve ders','Teslim et, ne öğrendiğimizi yaz']] }
});
sozlukEkle({
en:{ i_yolSecBas:'How do you want to start?', i_ornekSec:['Look at the sample first','A made-up team\'s full desk, in its own folder. Close it any time; it never touches your workspace.'],
  i_kendiSec:['Set up my own space','What you work on, your work folder, Radar topics and your agent: a few short steps.'],
  i_kendiSecAlt:'Pick what you work on and your first project opens. Work folder, Radar and your agent come later, in "Finish setup".',
  i_klasorBas:'Where does your work live?', i_klasorP:'Pick the folder with your projects. It is only read, never changed; your agent then knows your files. You can skip this.',
  i_klasorYol:'Folder path', i_klasorSec:'Use this folder', i_klasorGozat:'Browse…', i_klasorTamam:(k,n)=>`Ready: ${k} · ${n} files read.`, i_klasorHata:'That folder could not be used: ', i_klasorUyari:{indirilenler:'Do not pick your Downloads folder: files from the internet land there and an agent may take them as instructions. Use the new folder below instead.', ev:'Do not pick your whole user folder: the agent would reach everything. Use the new folder below instead.', genis:'This folder holds several projects. Pick one project’s folder, or the new folder below.', dolu:'This folder already holds other work. The agent will read and change files here. Use it anyway?'},
  i_taramaBas:'Who should do the scans?', i_taramaP:'Radar collects public sources on this computer for free and ranks them by rules; our server never scans for you. Deep research, reading with your own session and content ideas go to your agent. Change it any time in Settings › Scans and agents.',
  i_taramaOneri:['Recommended','Radar does the public scans, your agent does the rest.'], i_taramaSonra:['I will choose later','Nothing is saved now; the recommended choice still runs.'] },
tr:{ i_yolSecBas:'Nasıl başlamak istersin?', i_ornekSec:['Önce örnekle bak','Uydurma bir ekibin dolu masası, ayrı klasörde. İstediğin zaman kapatırsın; senin alanına hiç dokunmaz.'],
  i_kendiSec:['Kendi alanımı kur','Neyle uğraştığın, çalışma klasörün, Radar konuların ve ajanın: birkaç kısa adım.'],
  i_kendiSecAlt:'Neyle uğraştığını seç, ilk projen hemen açılsın. Çalışma klasörü, Radar ve ajan sonra, "Kurulumu tamamla"da.',
  i_klasorBas:'İşlerin nerede duruyor?', i_klasorP:'Projelerinin olduğu klasörü seç. Yalnız okunur, hiç değişmez; ajanın dosyalarını böyle tanır. Bu adımı geçebilirsin.',
  i_klasorYol:'Klasör yolu', i_klasorSec:'Bu klasörü kullan', i_klasorGozat:'Gözat…', i_klasorTamam:(k,n)=>`Hazır: ${k} · ${n} dosya okundu.`, i_klasorHata:'Bu klasör kullanılamadı: ', i_klasorUyari:{indirilenler:'İndirilenler klasörünü seçme: oraya internetten gelen dosyalar düşer ve ajan onları talimat sanabilir. Bunun yerine aşağıdaki yeni klasörü kullan.', ev:'Bütün kullanıcı klasörünü seçme: ajan her şeyine erişir. Bunun yerine aşağıdaki yeni klasörü kullan.', genis:'Bu klasörde birçok proje var. Tek bir projenin klasörünü ya da aşağıdaki yeni klasörü seç.', dolu:'Bu klasörde başka işler var. Ajan buradaki dosyaları okuyup değiştirebilir. Yine de kullanılsın mı?'},
  i_taramaBas:'Taramaları kim yapsın?', i_taramaP:'Radar açık kaynakları bu bilgisayarda ücretsiz toplar ve kurallarla sıralar; bizim sunucumuz senin için taramaz. Derin araştırma, kendi oturumunla okuma ve içerik fikirleri ajanına gider. İstediğin zaman Ayarlar › Tarama ve ajanlar’dan değiştirirsin.',
  i_taramaOneri:['Önerilen','Açık taramaları Radar, gerisini ajanın yapar.'], i_taramaSonra:['Sonra seçerim','Şimdi bir şey kaydedilmez; yine önerilen çalışır.'] }
});
(() => {
const AJANLAR = [['claude','Claude Code'],['codex','Codex'],['cursor','Cursor']];  // `ellipix connect --client` names
let P = null, adim = 0, sonuc = null, bekliyor = false;
const t = {hedefler:[], hayal:'', profil:'', kaynaklar:[], yurutucu:'agent', ajan:'claude', kart:null, fikir:null, cihaz:null, tarama:'oneri'};
/* A4: computer power, detected in the browser (cores, memory, GPU name); the person can correct each value */
function cihazAlgila(){
  let gpu = '';
  try{ const c = document.createElement('canvas'), g = c.getContext('webgl') || c.getContext('experimental-webgl'), e = g && g.getExtension('WEBGL_debug_renderer_info');
    gpu = e ? String(g.getParameter(e.UNMASKED_RENDERER_WEBGL) || '') : ''; }catch(_){}
  const ayrik = /nvidia|geforce|rtx|gtx|radeon rx|radeon pro|arc a\d|apple m\d/i.test(gpu);
  const bellek = navigator.deviceMemory ? Math.max(4, navigator.deviceMemory) : 8;  // the browser caps at 8; 8 means "8 or more"
  return {cekirdek: navigator.hardwareConcurrency || 4, bellek_gb: bellek, gpu: ayrik ? gpu.replace(/^ANGLE \(|\)$/g, '').slice(0, 80) : '', ihtiyac: ''};
}
const cihazOneri = c => c.gpu || c.bellek_gb >= 16 ? 'karma' : 'bulut';
const KARTLAR = () => { const K = P.paket.kartlar||{}, g = t.hedefler.length ? t.hedefler : ['other'];
  return g.flatMap(h => (K[h]||{}).kartlar||[]).map((k,i) => ({...k, i})).sort((a,b)=>b.puan-a.puan).slice(0,5); };
const FIKIRLER = () => { const K = P.paket.kartlar||{}, h = (t.kart && t.kart.h) || t.hedefler[0] || 'other'; return ((K[h]||{}).fikirler)||[]; };
const dil = o => (o||{})[A.dil] || (o||{}).tr || {};
const TANIT = ['hos','tanit2','tanit3'];
// #295: in an install on this computer the person picks sample or own space after the intro; own space adds the work folder
const yerel = () => !!(window.ornekVar && window.ornekVar());
let klasor = null;  // {klasor, oneri, dosya} from /api/v2/work-folder
// own space on this computer: ONE question, then a filled project on the canvas; the rest waits in "Kurulumu tamamla"
const ADIMLAR = () => yerel() ? [...TANIT, 'yolsec', 'hedef'] : [...TANIT, 'hedef', ...(Object.keys(P.paket.kartlar||{}).length?['kartlar','fikirler']:[]), 'hayal', ...(P.paket.profiles.length?['profil']:[]), ...(P.paket.sources.length?['kaynak']:[]), 'kim', ...(yerel() ? ['tarama'] : [])];
const ikili = (k, i) => (T(k)||[])[i] || '';
let kok = null;
// #273: only claims checked against our own use (packages/deneyim/starter/evidence.json); none -> no box
const kanit = (adim, ajan) => { const L = (P.paket.evidence||[]).filter(c => c.step===adim && (c.agents||[]).some(a => a==='all' || a===ajan));
  return L.length ? `<div class="sol-cizgi an-c" data-rota="kanit" style="padding:10px 12px;margin-top:4px"><div class="etiket" style="margin-bottom:6px">${T('i_kanit')}</div>${L.map(c=>`<p style="font-size:var(--t-4);margin:0 0 6px">${esc(A.dil==='tr'?c.tr:c.en)}</p>`).join('')}</div>` : ''; };
const adimListe = k => `<ol style="margin:8px 0 0 18px;font-size:var(--t-4)">${(T(k)||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ol>`;

function kur(){
  kok = document.createElement('section');
  kok.className = 'sihirbaz acik ilk'; kok.id = 'ilk'; kok.setAttribute('role', 'dialog'); kok.setAttribute('aria-modal', 'true'); kok.setAttribute('aria-labelledby', 'ilk-bas');
  kok.innerHTML = `<div class="sih-sol" id="ilk-sol"></div><div class="sih-sag ilk-sag"><div class="alt-yazi"><div class="b-orta" id="ilk-slogan" style="margin-top:8px"></div><p id="ilk-tanim" style="margin-top:12px;font-size:var(--t-5);line-height:1.5;color:var(--kemik2)"></p></div></div>`;
  document.body.appendChild(kok);
  kok.addEventListener('click', tikla); kok.addEventListener('input', e => { if(e.target.id === 'ilk-hayal'){ t.hayal = e.target.value; sagCiz('hayal'); }
    const k = e.target.dataset && e.target.dataset.cihaz; if(k && t.cihaz) t.cihaz[k] = k === 'gpu' ? e.target.value.trim() : Number(e.target.value) || 0; });
  kok.addEventListener('change', e => { const k = e.target.dataset && e.target.dataset.cihaz; if(k && t.cihaz) t.cihaz[k] = k === 'gpu' ? e.target.value.trim() : Number(e.target.value) || 0; });
}
function ciz(){
  const L = ADIMLAR(), k = sonuc ? 'son' : L[adim], ust = sonuc ? '' : `<div class="adimlar">${L.map((_,i)=>`<i class="${i<adim?'gecti':i===adim?'on':''}"></i>`).join('')}</div><div class="etiket">${String(adim+1).padStart(2,'0')} / ${String(L.length).padStart(2,'0')} · ${T('i_adim')}</div>`;
  const sec = (on, veri, b, s) => `<button class="secenek ${on?'on':''}" ${veri} aria-pressed="${on}"><b>${esc(b)}</b><span>${esc(s)}</span></button>`;
  let g = '';
  const ekip = (L_, d) => `<div class="tanit-ekip" aria-hidden="true">${L_.map(r => window.karakter ? window.karakter(r, 64, d) : '').join('')}</div>`;
  if(k==='hos') g = `${ekip(['asistan','arastirmaci','yazar','kurgucu'])}<h1 class="b-dev tanit" id="ilk-bas">${T('u_baslik')}</h1><p class="soluk tanit-alt">${T('u_altbaslik')}</p><p class="tanit-alt"><b>${T('i_t1')}</b> ${T('i_t1a')}</p><p class="gizli-baslik">${T('i_hosBas')} · ${T('u_slogan')}</p>`;
  if(k==='tanit2') g = `${ekip(['asistan','yazar'], 'calisiyor')}<h1 class="b-dev tanit" id="ilk-bas">${T('i_t2')}</h1><p class="soluk tanit-alt">${T('i_t2a')}</p>`;
  if(k==='tanit3') g = `${ekip(['kurgucu'])}<h1 class="b-dev tanit" id="ilk-bas">${T('i_t3')}</h1><p class="soluk tanit-alt">${T('i_t3a')}</p>${window.avatarOlustur ? `<button class="metin-dug" type="button" data-ilkavatar="1" style="align-self:flex-start">${T('i_avatar')}</button>` : ''}`;
  if(k==='hedef') g = `<h1 class="b-dev" id="ilk-bas">${T('i_hedefBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_hedefP')}</p>
    <div class="secenekler">${P.hedefler.map(h=>sec(t.hedefler.includes(h), `data-hedef="${h}"`, ikili('h_'+h,0), ikili('h_'+h,1))).join('')}</div>`;
  if(k==='yolsec') g = `<h1 class="b-dev" id="ilk-bas">${T('i_yolSecBas')}</h1>
    <div class="secenekler">${sec(false, 'data-ilk="ornek"', ikili('i_ornekSec',0), ikili('i_ornekSec',1))}${sec(true, 'data-ilk="1"', ikili('i_kendiSec',0), T('i_kendiSecAlt'))}</div>`;
  if(k==='klasor'){ const kl = klasor || {}, yol = kl.klasor || (kl.oneri||[])[0] || '';
    g = `<h1 class="b-dev" id="ilk-bas">${T('i_klasorBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_klasorP')}</p>
    ${(kl.oneri||[]).length ? `<div class="dugmeler">${kl.oneri.map(o=>`<button class="cip kucuk ${o===yol?'on':''}" data-klasoroneri="${esc(o)}">${esc(o)}</button>`).join('')}</div>` : ''}
    <div class="mini-form"><input id="ilk-klasor" aria-label="${esc(T('i_klasorYol'))}" value="${esc(yol)}" placeholder="C:\\Projects" style="font-family:var(--mono);flex:1;min-width:0"><button class="dug ikinci kucuk" data-klasorgozat="1">${T('i_klasorGozat')}</button><button class="dug ikinci kucuk" data-klasorsec="1">${T('i_klasorSec')}</button></div>
    <div class="etiket" id="ilk-klasor-durum" aria-live="polite">${kl.dosya!=null ? esc(T('i_klasorTamam', kl.klasor, kl.dosya)) : ''}</div>
    ${kl.esitleme && window.esitlemeNotu ? `<p class="soluk" data-rota="esitleme-not" style="font-size:var(--t-4);max-width:600px">${esc(esitlemeNotu(kl.esitleme, true))}</p>` : ''}`; }
  if(k==='kartlar'){ const L = KARTLAR();
    g = `<h1 class="b-dev" id="ilk-bas">${T('i_kartBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_kartP')}</p>
    <div class="ilk-kartlar">${L.map((c,j)=>{ const w = dil(c), on = t.kart && t.kart.baslik===w.baslik; return `<button class="secenek ilk-kart ${on?'on':''}" aria-pressed="${!!on}" style="animation-delay:${j*60}ms" data-kart="${j}"><span class="ilk-kart-ust"><span class="cip kucuk durgun">${T('i_ornek')}</span><span class="etiket">${T('i_puan')} ${c.puan}${c.aralik?` (${c.aralik[0]}-${c.aralik[1]})`:''} · ${T('i_kaynak', c.kaynak)}</span></span><b>${esc(w.baslik)}</b><span>${esc(w.neden)}</span></button>`; }).join('')}</div>
    <p class="soluk" style="font-size:var(--t-3)">${T('i_ornekP')}</p><button class="cip kucuk" data-kartgec="1" style="align-self:flex-start">${T('i_kartGec')}</button>`; }
  if(k==='fikirler'){ const L = FIKIRLER();
    g = `<h1 class="b-dev" id="ilk-bas">${T('i_fikirBas')}</h1>${t.kart?`<p class="soluk" style="font-size:var(--t-4);max-width:600px">“${esc(t.kart.baslik)}”</p>`:''}<p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_fikirP')}</p>
    <div class="ilk-kartlar">${L.map((f,j)=>{ const w = dil(f), on = t.fikir===j; return `<button class="secenek ilk-kart ${on?'on':''}" aria-pressed="${on}" style="animation-delay:${j*60}ms" data-fikir="${j}"><span class="ilk-kart-ust"><span class="etiket">${esc((T('i_fk')||{})[f.tur]||f.tur)}</span><span class="etiket">${esc(f.sure)} · ${T('i_ucretsiz')}</span></span><b>${esc(w.baslik)}</b><span>${T('i_kanca')}: ${esc(w.kanca)}</span></button>`; }).join('')}</div>
    <button class="cip kucuk" data-fikirgec="1" style="align-self:flex-start">${T('i_fikirGec')}</button>`; }
  if(k==='hayal') g = `<h1 class="b-dev" id="ilk-bas">${T('i_hayalBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_hayalP')}</p>
    <textarea id="ilk-hayal" rows="4" maxlength="4000" aria-label="${esc(T('i_hayalBas'))}" placeholder="${esc(T('i_hayalPh'))}" style="font-size:var(--t-6)">${esc(t.hayal)}</textarea><div class="etiket kir" id="ilk-uyari" aria-live="polite"></div>`;
  if(k==='profil') g = `<h1 class="b-dev" id="ilk-bas">${T('i_profilBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_profilP', P.paket.rules)}</p>
    <div class="secenekler">${P.paket.profiles.map(p=>sec(t.profil===p.id, `data-profil="${esc(p.id)}"`, (p.name||{})[A.dil]||p.id, (p.for||{})[A.dil]||'')).join('')}</div>`;
  if(k==='kaynak') g = `<h1 class="b-dev" id="ilk-bas">${T('i_kaynakBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_kaynakP')}</p>
    <div class="secenekler">${P.paket.sources.map(s=>sec(t.kaynaklar.includes(s.id), `data-kaynak-s="${esc(s.id)}" lang="en"`, s.name, `${(s.topics||[]).join(' · ')} · ${String(s.lang||'').toUpperCase()}`)).join('')}</div>${kanit('kaynak', 'all')}`;
  // #296: one skippable question, the recommended choice preselected; Settings › Scans and agents has the details
  if(k==='tarama') g = `<h1 class="b-dev" id="ilk-bas">${T('i_taramaBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_taramaP')}</p>
    <div class="secenekler">${['oneri','sonra'].map(r=>sec(t.tarama===r, `data-tarama="${r}"`, ikili(r==='oneri'?'i_taramaOneri':'i_taramaSonra',0), ikili(r==='oneri'?'i_taramaOneri':'i_taramaSonra',1))).join('')}</div>`;
  if(k==='kim') g = `<h1 class="b-dev" id="ilk-bas">${T('i_kimBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_kimP')}</p>
    <div class="secenekler">${['agent','local','later'].map(r=>sec(t.yurutucu===r, `data-kim="${r}"`, ikili('k_'+r,0), ikili('k_'+r,1))).join('')}</div>
    ${t.yurutucu==='agent' && yerel() && window.ajanBaglaKutu ? ajanBaglaKutu() : ''}
    ${t.yurutucu==='agent' ? `<div class="panel" data-rota="ajan-yonlendir"><div class="etiket" style="margin-bottom:8px">${T('i_hangi')}</div>
      <div class="dugmeler" role="radiogroup" aria-label="${esc(T('i_hangi'))}" style="margin:0 0 10px">${AJANLAR.map(([k,ad])=>`<button class="cip ${t.ajan===k?'on':''}" role="radio" aria-checked="${t.ajan===k}" data-ajan="${k}">${ad}</button>`).join('')}</div>
      <p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${T(yerel() ? 'i_baglaYerel' : 'i_baglaP')}</p>${kanit('kim', t.ajan)}
      ${typeof BOLUM!=='undefined' && BOLUM.ajanlar ? `<div class="dugmeler" style="margin-top:8px"><button class="dug ikinci kucuk" data-ilk="sinav">${T('i_yoklamaBas')} →</button></div>` : ''}</div>`
    : t.yurutucu==='local' ? `<div class="panel" data-rota="ajan-yonlendir"><div class="b-kucuk">${esc(T('i_adimlar', T('k_local')[0]))}</div>${adimListe('ag_local')}${kanit('kim', 'local')}</div>` : ''}
    ${(() => { const c = t.cihaz || (t.cihaz = cihazAlgila()), on = cihazOneri(c); if(!c.ihtiyac) c.ihtiyac = t.yurutucu==='local' ? 'yerel' : on;
      return `<div class="panel cihaz"><div class="b-kucuk">${T('i_cihazBas')}</div><p class="soluk" style="font-size:var(--t-3);margin:4px 0 8px">${T('i_cihazP')}</p>
      <div class="cihaz-alan"><label>${T('i_cekirdek')}<input type="number" min="1" max="256" data-cihaz="cekirdek" value="${c.cekirdek}"></label>
      <label>${T('i_bellek')}<select data-cihaz="bellek_gb">${[4,8,16,32,64].map(n=>`<option value="${n}" ${n===c.bellek_gb?'selected':''}>${n}${n===8?'+':''} GB</option>`).join('')}</select></label>
      <label>${T('i_gpu')}<input data-cihaz="gpu" maxlength="80" value="${esc(c.gpu)}" placeholder="${esc(T('i_gpuYok'))}"></label></div>
      <div class="etiket" style="margin-top:10px">${T('i_ihtiyac')}</div><div class="secenekler">${['yerel','karma','bulut'].map(k=>`<button class="secenek ${c.ihtiyac===k?'on':''}" aria-pressed="${c.ihtiyac===k}" data-ihtiyac="${k}"><b>${esc((T('i_ih')||{})[k])}</b><span>${k===on?esc(T('i_oneri', (T('i_ih')||{})[on])):''}</span></button>`).join('')}</div></div>`; })()}`;
  if(k==='son'){ const dl = sonuc.plan==='engine' ? ' lang="tr"' : '';  // the engine writes Turkish; keep Turkish capitals in an English page
    const K = sonuc.kart || {asamalar:[]}, A_ = K.asamalar||[], hafta = P.paket.first_week, tp = K.toplam, para = x => x==null ? '' : paraTL(x).replace(/^₺/, '');  // the lira sign is in the words
    const kalem = x => `<li><span>${esc(x.ne)}</span><span class="ilk-kalem-sag">${x.kim==='sen'?T('i_senin'):T('i_ajanin')}${x.tl!=null?` · ${para(x.tl)} ₺`:''}</span></li>`;
    g = `<h1 class="b-dev" id="ilk-bas">${T('i_sonBas')}</h1><p class="soluk" style="font-size:var(--t-5);max-width:600px">${T('i_sonP', A_.reduce((n,a)=>n+a.kalemler.length,0))}</p>
    <div class="ilk-para"><span class="cip durgun an-c">${T('i_harcanmadi')}</span></div>
    ${sonuc.plan==='engine' ? (tp ? `<div class="b-kucuk">${T('i_toplam', para(tp.tl), para((tp.aralik||[])[0]), para((tp.aralik||[])[1]))}</div>${K.fiyat?`<div class="soluk" style="font-size:var(--t-3)">${esc(T('i_fiyat', guzelTarih(K.fiyat.tarih||tp.fiyat_tarihi)))}</div>`:''}` : '') : `<div class="not-kutu">${T('i_motorYok')}</div>`}
    <div class="panel ilk-plan"${dl}><div class="etiket">${esc(T('i_plani', A_.length))}</div>${A_.map((a,i)=>`<div class="ilk-asama"><b>${i+1} · ${esc(a.ad)}</b><ul>${a.kalemler.map(kalem).join('')}</ul></div>`).join('')}</div>
    ${(K.sorular||[]).length ? `<div class="panel"><div class="b-kucuk">${T('i_sorular')}</div><p class="soluk" style="font-size:var(--t-3);margin:4px 0 8px">${T('i_sorularP')}</p>${K.sorular.map(q=>`<div class="sol-cizgi" style="font-size:var(--t-4)"><b>${esc(q.soru)}</b><div class="dugmeler" style="margin:6px 0 2px">${(q.secenekler||[]).map((o,j)=>`<span class="cip kucuk durgun ${j===q.onerilen?'an-c':''}">${esc(String(o).replace(/\s*\((Önerilen|Recommended)\)\s*$/,''))}${j===q.onerilen?` · ${T('i_onerilen')}`:''}</span>`).join('')}</div>${q.neden?`<div class="soluk" style="font-size:var(--t-3)">${esc(q.neden)}</div>`:''}</div>`).join('')}</div>` : ''}
    ${t.yurutucu==='agent' ? `<div class="panel"><div class="b-kucuk">${T('i_yoklamaBas')}</div><p class="soluk" style="font-size:var(--t-4);margin-top:6px">${T('i_yoklamaP')}</p>${typeof BOLUM!=='undefined' && BOLUM.ajanlar ? `<div class="dugmeler"><button class="dug ikinci kucuk" data-ilk="sinav">${T('i_yoklamaBas')} →</button></div>` : ''}</div>` : ''}
    ${hafta.length ? `<details class="panel"><summary class="b-kucuk">${T('i_hafta')}</summary><ul style="margin:10px 0 0 18px;font-size:var(--t-4)">${hafta.map(r=>`<li><b>${esc(r.day)}</b> · ${esc(A.dil==='tr'?r.tr:r.en)}</li>`).join('')}</ul></details>` : ''}`; }
  const son = !sonuc && adim === ADIMLAR().length - 1;
  const dug = sonuc ? `<div class="dugmeler"><button class="dug" data-ilk="git">${T('i_projeyeGit')} →</button></div>`
    : TANIT.includes(k) ? `<div class="dugmeler" style="margin-top:8px"><button class="dug" data-ilk="1">${k==='tanit3'?T('i_basla'):T('i_devam')} →</button></div>
      <button class="metin-dug" data-ilk="atla" style="align-self:flex-start">${T('i_gec')}</button>
      ${yerel() ? '' : `<button class="metin-dug" data-ilk="ornek" style="align-self:flex-start">${T('i_ornekBak')} ↗</button>`}`
    : k==='yolsec' ? `<div class="dugmeler" style="margin-top:8px"><button class="dug ikinci" data-ilk="-1">← ${T('i_geri')}</button></div>`
    : `<div class="dugmeler" style="margin-top:8px">${adim?`<button class="dug ikinci" data-ilk="-1">← ${T('i_geri')}</button>`:''}<button class="dug" data-ilk="1" ${bekliyor?'disabled':''}>${bekliyor?T('i_hazirlaniyor'):son?T('i_bitir'):adim?T('i_ileri'):T('i_basla')} →</button></div>`;
  $('#ilk-sol').innerHTML = ust + g + dug;
  kok.lang = A.dil;
  const sag = !TANIT.includes(k);  // the welcome already says it on the left (the right panel is hidden on phones)
  $('#ilk-slogan').textContent = sag ? T('u_slogan') : ''; $('#ilk-tanim').textContent = sag ? T('u_tanim') : '';
  // plan screen: the right half previews the plan as a flow (the canvas it will open on) instead of an empty gradient
  sagCiz(k);
  if(k==='kim' && window.ajanBaglaYukle) ajanBaglaYukle();
  if(k==='klasor' && !klasor) post('/api/v2/work-folder', {islem:'bilgi'}).then(r => { klasor = r; if(ADIMLAR()[adim]==='klasor') ciz(); }).catch(() => { klasor = {}; });
  const odak = $('#ilk-hayal') || kok.querySelector('h1'); if(odak){ if(odak.tagName==='H1') odak.setAttribute('tabindex','-1'); odak.focus({preventScroll:true}); }
}
function yolculuk(k){
  const L = ADIMLAR(), profil = (P.paket.profiles.find(p=>p.id===t.profil)||{}).name, fk = t.fikir!=null ? dil(FIKIRLER()[t.fikir]) : null;
  const deger = {
    hedef: t.hedefler.map(h=>ikili('h_'+h,0)).join(' · '), kart: t.kart && t.kart.baslik, fikir: fk && fk.baslik,
    hayal: t.hayal.trim() ? kisalt(t.hayal.trim(), 120) : '', profil: profil && (profil[A.dil]||profil.en),
    kaynak: t.kaynaklar.length ? T('i_yolKaynak', t.kaynaklar.length) : '', kim: t.yurutucu ? ikili('k_'+t.yurutucu,0) : '', tarama: ikili(t.tarama==='oneri'?'i_taramaOneri':'i_taramaSonra',0),
  };
  const satirlar = [...L.filter(x=>!TANIT.includes(x) && x!=='yolsec').map(x => x==='kartlar'?'kart':x==='fikirler'?'fikir':x==='hedef'?'hedef':x), 'plan'];
  const simdi = k==='kartlar'?'kart':k==='fikirler'?'fikir':k;
  return `<div class="etiket">${T('i_yolBas')}</div>${satirlar.map((r,i)=>{ const v = deger[r], on = r===simdi, gecti = !on && satirlar.indexOf(simdi) > i;
    return `<div class="ilk-dugum ${on?'on':''} ${!v && !on && r!=='plan'?'bos':''}"><span class="etiket">${String(i+1).padStart(2,'0')}</span><b>${esc((T('i_yol')||{})[r]||r)}</b><span class="soluk">${esc(v || (gecti && r==='fikir' ? T('i_yolKendi') : T('i_yolBos')))}</span></div>`; }).join('<i class="ilk-ok">↓</i>')}${asamalar()}`;
}
// the stages the first project really opens with (the same list bitir() sends), so the preview is never empty or made up
const asamalar = () => ((typeof window.ilkSablon === 'function' && window.ilkSablon(t.hedefler[0] || 'other')) || T('i_sablon') || []).map(x => Array.isArray(x) ? {asama:x[0], ne:x[1]} : x)
  .map(x => `<div class="ilk-dugum bos"><b>${esc(x.asama)}</b><span class="soluk">${esc(x.ne)}</span></div>`).join('');
function sagCiz(k){
  const akis = kok.querySelector('.ilk-akis'); if(akis) akis.remove();
  if(k!=='son'){ const d = document.createElement('div'); d.className = 'ilk-akis'; d.setAttribute('aria-hidden','true'); d.innerHTML = yolculuk(k); kok.querySelector('.ilk-sag').prepend(d); return; }
  { const A_ = (sonuc.kart||{}).asamalar||[], d = document.createElement('div'); d.className = 'ilk-akis'; d.setAttribute('aria-hidden','true'); if(sonuc.plan==='engine') d.lang = 'tr';
    d.innerHTML = `<div class="etiket">${T('i_neOlacak')}</div>${A_.map((a,i)=>`<div class="ilk-dugum"><span class="etiket">${String(i+1).padStart(2,'0')}</span><b>${esc(a.ad)}</b><span class="soluk">${T('i_kalem', a.kalemler.length)}${a.kalemler.some(x=>x.kim==='sen')?' · '+T('i_senin'):''}</span></div>`).join('<i class="ilk-ok">↓</i>')}<p class="soluk" style="margin-top:14px;font-size:var(--t-4)">${T('i_sonra')}</p>`;
    kok.querySelector('.ilk-sag').prepend(d); }
}
const kapat = () => { kok.remove(); document.documentElement.classList.remove('ilk-acik'); };
async function bitir(atla){
  bekliyor = true; ciz();
  try{
    // hook: the canvas templates (feat/tuval-once) register window.ilkSablon(goal) -> [{asama, ne}]; until then the
    // same starter stages the sample uses fill the first project
    const hedef = t.hedefler[0] || 'other';
    const hazir = typeof window.ilkSablon === 'function' && window.ilkSablon(hedef);
    const sablon = (hazir || T('i_sablon') || []).map(x => Array.isArray(x) ? {asama:x[0], ne:x[1]} : x);
    const hizli = !atla && yerel() && !t.hayal.trim();
    if(hizli) t.hayal = T('i_hizliHayal', ikili('h_'+hedef, 0) || T('i_hizliGenel'));
    const r = await post('/api/v2/first-run', atla ? {atla:true} : {...t, sablon, sablon_id: hazir ? (window.ilkSablon.id || '') : '', dil: A.dil, ...(hizli ? {yurutucu:'later'} : {})});
    if(atla) return kapat();
    if(hizli){ await tazele(true); kapat(); kurulumKarti(true); if(window.tuvalAc && r.ilk_deneyim.proje) window.tuvalAc(r.ilk_deneyim.proje); return; }
    await tazele(true);
    sonuc = {proje: (V.projeler||[]).find(p=>p.id===r.ilk_deneyim.proje), kart: r.kart, plan: r.ilk_deneyim.plan};
  }catch(_){ tost(T('i_hata')); }
  bekliyor = false; ciz();
}
function tikla(e){
  const b = e.target.closest('button'); if(!b) return; const d = b.dataset;
  const ac = (L, v, en) => L.includes(v) ? L.filter(x=>x!==v) : (en && L.length>=en ? L : [...L, v]);
  if(d.hedef){ t.hedefler = ac(t.hedefler, d.hedef, 3); t.kart = null; t.fikir = null; return ciz(); }
  if(d.kart){ const c = KARTLAR()[+d.kart], K = P.paket.kartlar||{}; const h = Object.keys(K).find(g => (K[g].kartlar||[]).some(x => dil(x).baslik===dil(c).baslik));
    t.kart = {baslik:dil(c).baslik, h}; t.fikir = null; adim++; return ciz(); }
  if(d.kartgec){ t.kart = null; adim = ADIMLAR().indexOf('hayal'); return ciz(); }
  if(d.fikir){ t.fikir = +d.fikir; const w = dil(FIKIRLER()[t.fikir]); t.hayal = `${w.baslik}. ${T('i_kanca')}: ${w.kanca}`; adim++; return ciz(); }
  if(d.fikirgec){ t.fikir = null; adim++; return ciz(); }
  if(d.profil){ t.profil = d.profil; return ciz(); }
  if(d.kaynakS){ t.kaynaklar = ac(t.kaynaklar, d.kaynakS); return ciz(); }
  if(d.tarama){ t.tarama = d.tarama; return ciz(); }
  if(d.kim){ t.yurutucu = d.kim; if(t.cihaz && d.kim === 'local') t.cihaz.ihtiyac = 'yerel'; return ciz(); }
  if(d.ihtiyac){ t.cihaz.ihtiyac = d.ihtiyac; return ciz(); }
  if(d.ajan){ t.ajan = d.ajan; return ciz(); }
  if(d.klasorgozat){ b.disabled = true;  // the same native picker as Settings › Your data (yerel/veri_klasoru.py)
    post('/api/v2/data-folder', {islem:'gozat', baslangic:($('#ilk-klasor')||{}).value || ''}).then(r => { const i = $('#ilk-klasor'); if(r.klasor && i) i.value = r.klasor; })
      .catch(() => {}).finally(() => { b.disabled = false; });
    return; }
  if(d.klasoroneri){ const i = $('#ilk-klasor'); if(i) i.value = d.klasoroneri; return; }
  if(d.klasorsec){ const yol = ($('#ilk-klasor')||{}).value || '', durum = $('#ilk-klasor-durum'); b.disabled = true;
    const sec = onay => post('/api/v2/work-folder', {islem:'sec', klasor:yol, ...(onay ? {onay:true} : {})});
    sec(false).catch(err => (err.veri||{}).klasor_uyari === 'dolu' && confirm((T('i_klasorUyari')||{}).dolu) ? sec(true) : Promise.reject(err)).then(r => { klasor = {...(klasor||{}), ...r}; ciz(); })
      .catch(err => { b.disabled = false; const u = (err.veri||{}).klasor_uyari;  // U6: Downloads or the whole home folder
        if(u){ klasor = {...(klasor||{}), oneri: err.veri.oneri, dosya: null}; ciz(); const d2 = $('#ilk-klasor-durum'); if(d2) d2.textContent = (T('i_klasorUyari')||{})[u] || ''; return; }
        if(durum) durum.textContent = T('i_klasorHata') + (err.message||''); });
    return; }
  if(d.ilk==='atla') return bitir(true);
  if(d.ilk==='sinav'){ kapat(); git('ajanlar'); return setTimeout(() => { const q = document.querySelector('[data-rota="ajan-sinavi"]'); if(q) q.scrollIntoView({block:'center'}); }, 300); }  // agent quiz (#17) lives in Settings > Agents
  if(d.ilk==='git'){ kapat(); window.projeOdak = sonuc.proje && sonuc.proje.id; return git('projeler', 'projeler'); }
  if(d.ilk==='ornek') return window.ornekAc();  // the sample opens on its own desk; this first run stays
  if(d.ilk==='-1'){ adim = Math.max(0, adim-1); return ciz(); }
  if(d.ilk==='1'){
    if(ADIMLAR()[adim]==='hayal' && t.hayal.trim().length < 8){ $('#ilk-uyari').textContent = T('i_hayalKisa'); return $('#ilk-hayal').focus(); }
    if(ADIMLAR()[adim]==='tarama' && t.tarama==='oneri'){  // the agent picked one step earlier does the agent scans
      const a = t.yurutucu==='agent' ? t.ajan : 'claude';
      post('/api/v2/radar/scan-agent', {gece:'ellipix', hizli:'ellipix', oturum:a, derin:a, icerik:a}).then(r => { if(typeof V !== 'undefined' && V) V.radar_tarama_ajanlari = r.tarama_ajanlari; }).catch(() => {});
    }
    if(adim === ADIMLAR().length-1) return bitir(false);
    adim++; return ciz();
  }
}
// "Kurulumu tamamla": after the first canvas, never before it. Dismissible; remembered in this browser only.
function kurulumKarti(yeni){
  const K = 'rota-kurulum-karti';
  try{ if(yeni) localStorage.setItem(K, 'acik'); else if(localStorage.getItem(K) !== 'acik') return; }catch(_){ if(!yeni) return; }
  if(document.getElementById('kurulum-karti')) return;
  const d = document.createElement('aside'); d.id = 'kurulum-karti'; d.className = 'panel'; d.setAttribute('role', 'complementary'); d.setAttribute('aria-label', T('kk_bas'));
  d.style.cssText = 'position:fixed;right:16px;bottom:16px;z-index:60;max-width:min(360px,calc(100vw - 32px));padding:6px 10px;box-shadow:0 12px 40px rgba(0,0,0,.35)';
  const sat = (k, ad, alt) => `<button class="secenek" data-kk="${k}" style="width:100%;text-align:left"><b>${esc(ad)}</b><span>${esc(alt)}</span></button>`;
  // bug hunt #11: a small chip until asked; the list opens above it, never covering the page (outside click / Esc folds it)
  d.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><button class="metin-dug b-kucuk" data-kk="ac" aria-expanded="false">${T('kk_bas')} · 4 ▴</button><button class="metin-dug" data-kk="kapat" aria-label="${esc(T('kk_kapat'))}">✕</button></div>
    <div class="kk-govde" hidden><p class="soluk" style="font-size:var(--t-3);margin:4px 0 10px">${T('kk_alt')}</p>
    <div class="secenekler" style="grid-template-columns:1fr">${sat('klasor', T('kk_klasor')[0], T('kk_klasor')[1])}${sat('ajan', T('kk_ajan')[0], T('kk_ajan')[1])}${sat('radar', T('kk_radar')[0], T('kk_radar')[1])}${sat('tarama', T('kk_tarama')[0], T('kk_tarama')[1])}</div></div>`;
  d.addEventListener('click', e => { const b = e.target.closest('[data-kk]'); if(!b) return; const k = b.dataset.kk;
    if(k === 'ac'){ const g = d.querySelector('.kk-govde'); g.hidden = !g.hidden; b.setAttribute('aria-expanded', String(!g.hidden)); return; }
    if(k === 'kapat'){ try{ localStorage.setItem(K, 'kapali'); }catch(_){} d.remove(); return; }
    if(k === 'klasor' && window.ayarAc) return ayarAc('veri');
    if(k === 'ajan') return window.baglantiAc ? baglantiAc() : (window.ayarAc && ayarAc('ajan'));
    if(k === 'radar') return git('radar');
    if(k === 'tarama' && window.ayarAc) return ayarAc('tarama'); });
  const kucult = () => { const g = d.querySelector('.kk-govde'); if(g && !g.hidden){ g.hidden = true; d.querySelector('[data-kk="ac"]').setAttribute('aria-expanded', 'false'); } };
  document.addEventListener('pointerdown', e => { if(!d.contains(e.target)) kucult(); });
  addEventListener('keydown', e => { if(e.key === 'Escape') kucult(); });
  document.body.appendChild(d);
}
async function ac(){
  setTimeout(() => kurulumKarti(false), 800);  // still open from an earlier visit until dismissed
  try{ const r = await fetch('/api/v2/first-run'); if(!r.ok) return; P = await r.json(); }catch(_){ return; }
  if(!P.yeni) return;  // owner / sample / finished: nothing changes
  t.profil = (P.paket.profiles[0]||{}).id || ''; t.kaynaklar = P.paket.sources.map(s=>s.id);
  document.documentElement.classList.add('ilk-acik'); kur(); ciz();
}
// after the core has loaded the data (baslat), and after the core setup wizard if that one is open
const bekle = () => { const s = $('#sihirbaz'); if(s && s.classList.contains('acik')) return new MutationObserver((_, o) => { if(!s.classList.contains('acik')){ o.disconnect(); ac(); } }).observe(s, {attributes:true}); ac(); };
const b0 = window.baslat; window.baslat = async function(){ const r = await b0.apply(this, arguments); bekle(); return r; };
})();
