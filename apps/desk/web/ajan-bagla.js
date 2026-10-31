/* Ellipix · CONNECT YOUR AGENT (#295): first run's "who runs your plan" step and Settings › Setup › Connections use this one box.
   Which agent apps are on this computer, exactly what connecting writes (shown first), connect only after a yes, undo any
   time (only our "rota" entry goes; a backup of every changed file is kept). Bundled skills are optional, with our own
   check badge; unverified ones start unticked with a warning. Works only in an install on the person's own computer:
   anywhere else the server says "off" and this box draws nothing. Server side: yerel/ajan_bagla.py. */
sozlukEkle({
en:{ ab_bas:'Connect your agent', ab_alt:'Your agent works with your own subscription or key. The cloud is only for your account, your phone and your team. No AI cost from us.',
  ab_bulundu:'On this computer', ab_yok:'Not found on this computer', ab_bagli:'Connected', ab_kuruldu:'Set up · not checked yet', ab_saglik:'Health', ab_bagla:'Connect', ab_geriAl:'Undo',
  ab_vazgec:'Cancel', ab_digerleri:'Not found here (connect anyway)',
  ab_beceri:n=>`Also add our ${n} skills to this agent`, ab_beceriA:'Each skill is a folder in the agent\'s skills folder. When you undo, you choose whether they go too.',
  ab_dogru:'✓ Checked', ab_dogruA:'Our own check, nobody else\'s approval', ab_dogrulanmadi:'⚠ Not checked: added at your own risk',
  ab_geriSor:'Remove Ellipix from this agent? Its connection is removed and a copy of the file is kept. Your skills stay unless you tick the box.', ab_geriSorTam:'Remove Ellipix from this agent? Its connection and the skills I set up are removed; a copy of your old files is kept.', ab_beceriGeri:'Take the skills back out too',
  ab_tamam:'Connected. If your agent is open, restart it once. Then just say "check my Ellipix work".', ab_tamamSur:'Connected. One step left: its first answer.', ab_geriTamam:'Removed. Your agent can no longer reach Ellipix. A copy of your old files is kept.',
  ab_kopruKapali:'Ellipix\'s agent connection is off right now, so I can\'t connect.', ab_hata:'That failed; I undid my changes. Your settings are as they were.',
  ab_temas:w=>`last contact ${w}`, ab_temasYok:'not reached yet: open your agent and say "check my Ellipix work"', ab_temasYokSur:'no answer yet: press "Test the connection"',
  ab_kur:n=>`Here's what I'll set up in ${n}`, ab_kur1:'<b>Connection:</b> so it can see your work in Ellipix.', ab_kur2:'<b>Work skills:</b> teaches it how to take work and leave its result in Ellipix.',
  ab_kur3:'<b>Helper roles:</b> lets it split work like research and checking.', ab_kur4:'<b>Reminder and guard:</b> in your Ellipix work it remembers you and your waiting task, and asks before installing anything.',
  ab_kurAlt:'I keep a copy of your old files. You can undo it with "Undo", any time.', ab_evetKur:'Yes, set it up', ab_ayrinti:'Details',
  ab_dene:'Test the connection', ab_deniyor:'Testing…', ab_a1:'Installed on this computer', ab_a2:'Connection setting in place', ab_a3:'Ellipix answers', ab_a4:n=>`${n} reached Ellipix`, ab_a4Sur:'Its first answer',
  ab_k1:n=>`${n} was not found on this computer.`, ab_k2:'The connection setting was removed or is out of date.', ab_k3:'Ellipix\'s agent connection is not answering.',
  ab_k4:n=>`Everything is set, but ${n} has not reached us yet. Close ${n} and open it again, then say "check my Ellipix work".`, ab_kZaman:'No answer (10 s).',
  ab_oRehber:'How do I install it?', ab_rehber:n=>`Install ${n} from its own website, open it once, then come back here and press "Test the connection".`, ab_oOnar:'Repair', ab_oYeniden:'Restart', ab_oTekrar:'Try again',
  ab_yesil:n=>`${n} is connected.`, ab_sari:'Ready, waiting for the agent.', ab_sariSur:'Connected. One step left.',
  ab_ilkNe:n=>`${n} writes one short answer with its own model. You don't need to open anything.`, ab_ilkDug:'Get the first answer', ab_ilkAbone:n=>`Get the first answer with my ${n} subscription`, ab_ilkNot:'This lets the agent go online with your own sign-in or key; a subscription counts it as its own use. You can turn it off in Settings.',
  ab_ilkBekle:n=>`${n} is writing its first answer…`, ab_ilkGeldi:'Its first answer', ab_ilkOlmadi:n=>`${n} did not answer. It may need a model or a sign-in: choose a model below, or sign in once in ${n}, then try again.`, ab_modelGecti:m=>`The model's free allowance had run out, so I moved to the free ${m}. You can change it below.`, ab_beceriOrtak:n=>`The skills are already in the folder ${n} reads: it uses them too, nothing new is written.`, ab_cevap:n=>`Let ${n} answer: it writes a short first answer right away`, ab_ilkDon:'Back to your job', ab_ilkKota:'This model\'s free allowance is used up. Choose another model below, then try again.', ab_ilkSonra:'Start a job', ab_model:'Which model works', ab_modelKendi:'Its own choice', ab_ucretsizM:'free', ab_modelOldu:'Saved. The next job uses this model.', ab_modelNot:'The free models come first in this list. Pick one, then go back and press Try again.', ab_modelNotYok:'No free model is on this list now. Sign in once in the agent, or connect another agent.', ab_planaDon:'Back to my plan',
  ab_git:'Go to Connections', ab_bakiyor:'Looking at the tools on your computer…', ab_kapali:'Ellipix can\'t be reached right now; your connections are kept and show again when it answers.', ab_yeniden:'Restart',
  ab_bos:'Connect a helper and let it do the work for you.', ab_bagla1:n=>`Connect ${n}`, ab_bulunamadi:'We couldn\'t find a helper on your computer. We can connect a free model instead.', ab_ucretsiz:'Add a free model',
  ab_ccNe:'Writes code, edits your files and does the work for you.', ab_onar:'Repair', ab_eski:'Needs one repair: Ellipix now gives its agents a private local key.', ab_simdi:'just now', ab_dk:n=>`${n} min ago`, ab_sa:n=>`${n} h ago`, ab_gun:n=>`${n} days ago`,
  ab_ne:'What it may do', ab_s_oku:'Read', ab_s_yaz:'Do work', ab_s_dis:'Send outside', ab_l_izin:'Allow', ab_l_sor:'Ask first', ab_l_kapali:'Off',
  ab_sNot:{oku:'Your work, cards and Radar.', yaz:'Writes drafts, takes work, delivers it.', dis:'Sends or spends outside Ellipix (nothing uses this yet).'},
  ab_gordugu:'Projects it sees', ab_hepsi:'All projects', ab_sonIs:'Recent work', ab_sonYok:'Nothing yet.', ab_sonraki:n=>`${n} sees the new list the next time it opens; until then what you turned off is refused.`,
  ab_c:{aldi:b=>`took the work '${b}'`, adim:b=>`finished a step of '${b}'`, teslim:b=>`delivered '${b}'`, devir:b=>`handed back '${b}'`, not:()=>'wrote a note', yeni:b=>`opened a draft: '${b}'`, guncelle:b=>`updated '${b}'`, sordu:()=>'asked you a question', oneri:()=>'left a proposal on the canvas', red:()=>'tried something you turned off; it was refused', izin_istedi:()=>'asked for your permission', plan_sordu:b=>`asked you to approve its plan for '${b}'`},
  ab_bugun:'today', ab_dun:'yesterday',
  ab_cd_hata:'Error', ab_cd_kapali:'Off: you turned off what it may do', ab_hataAsama:n=>`stopped at stage ${n}; press "Test the connection"`,
  ab_dogrulanmadiB:'Not checked yet: press "Test the connection"', ab_kTest:'Connection test', ab_kTestA:'all 4 stages passed',
  ab_claudeAcik:'Claude Code is open, so I wrote nothing (it would write over my change). Close Claude Code, then press Connect again.',
  bk_teklif:n=>`Install Ellipix's skills in this agent (${n} skills, text only)`, sk_install:'Install', sk_update:'Update', bk_kuruyor:'Installing…',
  sk_installed:v=>`Skills: installed ${v}`, sk_old:v=>`Skills: old (${v})`, sk_none:'Skills: none', sk_receipt:(k,a)=>`Installed: ${k} · Skipped: ${a}`, sk_agents:n=>`Sub-agents: ${n}`, ab_now:'Now:', ab_c2:{looked:b=>b ? `looked at '${b}'` : 'looked at your work', changed:b=>b ? `changed something in '${b}'` : 'changed something', outside:b=>b ? `reached outside for '${b}'` : 'reached outside'}, mcp_title:n=>`MCP servers: ${n}`, mcp_command:'program', mcp_url:'address', mcp_inCatalog:'in the Ellipix catalog', mcp_note:'Read from the settings of this agent app. Only names are shown, never keys.', sk_kept:n=>`Old ones kept (the new pack has no twin): ${n}`,
  sk_why:{same:'already the same', 'seen-elsewhere':'already in another folder this agent reads', equivalent:'one of your own skills does this job', changed:'you changed it, so I left it'},
  sk_plugin:'Installed as a Claude Code plugin.', sk_error:'Could not install; nothing was left half done.' },
tr:{ ab_bas:'Ajanını bağla', ab_alt:'Ajanın senin aboneliğinle ya da kendi anahtarınla çalışır. Bulut yalnız hesabın, telefonun ve ekibin içindir. Bizden yapay zekâ ücreti yok.',
  ab_bulundu:'Bu bilgisayarda var', ab_yok:'Bu bilgisayarda bulunamadı', ab_bagli:'Bağlı', ab_kuruldu:'Kuruldu · henüz doğrulanmadı', ab_saglik:'Sağlık', ab_bagla:'Bağla', ab_geriAl:'Geri al',
  ab_vazgec:'Vazgeç', ab_digerleri:'Burada bulunamayanlar (yine de bağla)',
  ab_beceri:n=>`Becerilerimizden ${n} tanesini de bu ajana ekle`, ab_beceriA:'Her beceri ajanın beceri klasörüne bir klasör olarak gider. Geri alırken bunları da çıkarıp çıkarmayacağını sen seçersin.',
  ab_dogru:'✓ Doğrulandı', ab_dogruA:'Bizim kendi kontrolümüz, başka birinin onayı değil', ab_dogrulanmadi:'⚠ Doğrulanmadı: kendi riskinle ekle',
  ab_geriSor:'Ellipix bu ajandan çıkarılsın mı? Bağlantısı kaldırılır, dosyanın bir kopyası saklanır. Kutuyu işaretlemezsen becerilerin yerinde kalır.', ab_geriSorTam:'Ellipix bu ajandan çıkarılsın mı? Bağlantısı ve kurduğum beceriler kaldırılır; eski dosyalarının kopyası saklanır.', ab_beceriGeri:'Becerileri de geri al',
  ab_tamam:'Bağlandı. Ajanın açıksa bir kez kapatıp aç. Sonra ona "Ellipix\'teki işime bak" demen yeter.', ab_tamamSur:'Bağlandı. Tek adım kaldı: ilk cevabı.', ab_geriTamam:'Kaldırıldı. Ajanın artık Ellipix\'e ulaşamaz. Eski dosyalarının kopyası saklandı.',
  ab_kopruKapali:'Ellipix\'in ajan bağlantısı şu an kapalı, o yüzden bağlayamıyorum.', ab_hata:'Olmadı; yaptığım değişiklikleri geri aldım. Senin ayarların eskisi gibi.',
  ab_temas:w=>`son temas ${w}`, ab_temasYok:'henüz ulaşmadı: ajanını aç ve "Ellipix\'teki işime bak" de', ab_temasYokSur:'henüz cevap vermedi: "Bağlantıyı dene"ye bas',
  ab_kur:n=>`${ek(n,'e')} şunları kuracağım`, ab_kur1:'<b>Bağlantı:</b> Ellipix\'teki işlerini görebilsin.', ab_kur2:'<b>Çalışma becerileri:</b> Ellipix\'te nasıl iş alınır, sonuç nasıl bırakılır, onu öğretir.',
  ab_kur3:'<b>Yardımcı roller:</b> araştırma, kontrol gibi işleri kendi içinde bölüştürür.', ab_kur4:'<b>Hatırlatıcı ve koruyucu:</b> Ellipix işlerinde seni ve bekleyen işini hatırlar; bir şey kurmadan önce sana sorar.',
  ab_kurAlt:'Eski dosyalarının kopyasını saklarım. İstediğin an "Geri al" ile kaldırabilirsin.', ab_evetKur:'Evet, kur', ab_ayrinti:'Ayrıntı',
  ab_dene:'Bağlantıyı dene', ab_deniyor:'Deniyorum…', ab_a1:'Bu bilgisayarda kurulu', ab_a2:'Bağlantı ayarı yerinde', ab_a3:'Ellipix cevap veriyor', ab_a4:n=>`${n} Ellipix\'e ulaştı`, ab_a4Sur:'İlk cevabı',
  ab_k1:n=>`${n} bu bilgisayarda bulunamadı.`, ab_k2:'Bağlantı ayarı silinmiş ya da eskimiş.', ab_k3:'Ellipix\'in ajan bağlantısı cevap vermiyor.',
  ab_k4:n=>`Ayar doğru ama ${n} henüz bize ulaşmadı. ${ek(n,'i')} kapatıp yeniden aç, sonra ona "Ellipix'teki işime bak" de.`, ab_kZaman:'Cevap gelmedi (10 sn).',
  ab_oRehber:'Nasıl kurulur?', ab_rehber:n=>`${ek(n,'i')} kendi sitesinden kur, bir kez aç, sonra buraya dönüp "Bağlantıyı dene"ye bas.`, ab_oOnar:'Onar', ab_oYeniden:'Yeniden başlat', ab_oTekrar:'Tekrar dene',
  ab_yesil:n=>`${n} bağlı.`, ab_sari:'Hazır, ajan bekleniyor.', ab_sariSur:'Bağlandı. Tek adım kaldı.',
  ab_ilkNe:n=>`${n} kendi modeliyle kısa bir cevap yazar. Hiçbir şey açman gerekmez.`, ab_ilkDug:'İlk cevabı al', ab_ilkAbone:n=>`${n} aboneliğimle ilk cevabı al`, ab_ilkNot:'Bu, ajanın senin girişinle ya da anahtarınla internete çıkmasına izin verir; aboneliğin varsa oradan sayılır. Ayarlar\'dan kapatabilirsin.',
  ab_ilkBekle:n=>`${n} ilk cevabını yazıyor…`, ab_ilkGeldi:'İlk cevabı', ab_ilkOlmadi:n=>`${n} cevap vermedi. Bir modele ya da girişe ihtiyacı olabilir: aşağıdan bir model seç ya da ${ek(n,'de')} bir kez giriş yap, sonra yeniden dene.`, ab_modelGecti:m=>`Modelin ücretsiz hakkı dolmuştu, ücretsiz ${m} modeline geçtim. Aşağıdan değiştirebilirsin.`, ab_beceriOrtak:n=>`Beceriler ${n}'nın okuduğu klasörde zaten var: o da kullanır, yeni bir şey yazılmaz.`, ab_cevap:n=>`${n} cevap verebilsin: hemen kısa bir ilk cevap yazar`, ab_ilkDon:'İşine dön', ab_ilkKota:'Bu modelin ücretsiz hakkı doldu. Aşağıdan başka bir model seç, sonra yeniden dene.', ab_ilkSonra:'Bir iş başlat', ab_model:'Hangi model çalışsın', ab_modelKendi:'Kendi seçimi', ab_ucretsizM:'ücretsiz', ab_modelOldu:'Kaydedildi. Sonraki iş bu modelle çalışır.', ab_modelNot:'Ücretsiz modeller bu listede en üstte. Birini seç, sonra plana dönüp Yeniden dene’ye bas.', ab_modelNotYok:'Bu listede şu an ücretsiz model yok. Ajana bir kez giriş yap ya da başka bir ajan bağla.', ab_planaDon:'Planıma dön',
  ab_git:'Bağlantılar\'a git', ab_bakiyor:'Bilgisayarındaki araçlara bakıyorum…', ab_kapali:'Ellipix\'e şu an ulaşılamıyor; bağlantıların yerinde, cevap verince yeniden görünür.', ab_yeniden:'Yeniden başlat',
  ab_bos:'Bir yardımcı bağla, işlerini senin yerine yapsın.', ab_bagla1:n=>`${ek(n,'i')} bağla`, ab_bulunamadi:'Bilgisayarında bir yardımcı bulamadık. İstersen ücretsiz bir model bağlayalım.', ab_ucretsiz:'Ücretsiz model ekle',
  ab_ccNe:'Kod yazar, dosyalarını düzenler, işleri senin yerine yapar.', ab_onar:'Onar', ab_eski:'Bir kez onarılmalı: Ellipix artık ajanlarına özel bir yerel anahtar veriyor.', ab_simdi:'az önce', ab_dk:n=>`${n} dk önce`, ab_sa:n=>`${n} sa önce`, ab_gun:n=>`${n} gün önce`,
  ab_ne:'Ne yapabilir', ab_s_oku:'Okusun', ab_s_yaz:'İş yapsın', ab_s_dis:'Dışarı göndersin', ab_l_izin:'İzin ver', ab_l_sor:'Önce sor', ab_l_kapali:'Kapalı',
  ab_sNot:{oku:'İşlerin, kartların ve Radar.', yaz:'Taslak yazar, iş alır, teslim eder.', dis:'Ellipix dışına bir şey gönderir ya da harcar (bugün bunu kullanan yok).'},
  ab_gordugu:'Gördüğü projeler', ab_hepsi:'Bütün projeler', ab_sonIs:'Son işler', ab_sonYok:'Henüz bir şey yok.', ab_sonraki:n=>`${n} yeni listeyi bir sonraki açılışta görür; o zamana kadar kapattıkların reddedilir.`,
  ab_c:{aldi:b=>`'${b}' işini aldı`, adim:b=>`'${b}' işinde bir adımı bitirdi`, teslim:b=>`'${b}' işini teslim etti`, devir:b=>`'${b}' işini geri bıraktı`, not:()=>'not yazdı', yeni:b=>`yeni iş taslağı açtı: '${b}'`, guncelle:b=>`'${b}' işini güncelledi`, sordu:()=>'sana bir soru sordu', oneri:()=>'tuvale öneri bıraktı', red:()=>'kapattığın bir şeyi yapmak istedi, reddedildi', izin_istedi:()=>'senden izin istedi', plan_sordu:b=>`'${b}' işi için planını onaylamanı istedi`},
  ab_bugun:'bugün', ab_dun:'dün',
  ab_cd_hata:'Hata', ab_cd_kapali:'Kapalı: ne yapabileceğini kapattın', ab_hataAsama:n=>`${n}. aşamada kaldı; "Bağlantıyı dene"ye bas`,
  ab_dogrulanmadiB:'Henüz doğrulanmadı: "Bağlantıyı dene"ye bas', ab_kTest:'Bağlantı testi', ab_kTestA:'4 aşamanın hepsi geçti',
  ab_claudeAcik:'Claude Code açık, o yüzden hiçbir şey yazmadım (yazdığımın üstüne yazardı). Claude Code\'u kapat, sonra yeniden Bağla\'ya bas.',
  sk_install:'Kur', bk_kuruyor:'Kuruyorum…',
  sk_installed:v=>`Beceriler: kurulu ${v}`, sk_old:v=>`Beceriler: eski (${v})`, sk_none:'Beceriler: yok', 
  sk_plugin:'Claude Code eklentisi olarak kuruldu.'}
});
(() => {
let veri = null, acik = '', beceri = {}, kutu = null, onar = false, dene = {}, deniyor = '', rehber = '';
let cevap = {}, ilk = {}, modeller = null, modelSecim = {};  // the first answer per agent, OpenCode's models and the pick
let son = {}, degisti = {}, makbuz = {}, mcp = [];  // mcp: the MCP servers the agent apps here list (names only)  // Tur 2b step 11: recent work per connection, and which card just changed its permissions
let sayfa = false, yukleniyor = false, gec = false, hata = false, kapaliMetin = '';  // page mode (#baglantilar/ajanlar): 4 states
const esc_ = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// the desk's own post() (version header, retry on a busy lock); an error comes back as {ok:false, hata}
// a copy that does not connect agents (web beta, sample desk) answers with its own sentence: kapali, no Restart button
const istek = async body => { try { return {ok:true, ...(await post('/api/v2/agent-connect', body))}; } catch(e){ return {ok:false, hata:e.message, kapali:/yalnız kendi bilgisayarındaki|only in an install on your own|Örnek alanda kapalı|Off in the sample workspace/.test(e.message)}; } };

function rozet(){
  const d = (veri && veri.dogrulama) || {}, k = d.kontroller || {};
  if(!d.id) return `<span class="cip kucuk sari-c" title="${esc_(T('ab_dogruA'))}">${T('ab_dogrulanmadi')}</span>`;
  if(!d.dogrulandi) return `<span class="cip kucuk sari-c">${T('ab_dogrulanmadi')}</span>`;
  const sat = Object.entries(k).map(([ad, c]) => `<li><b>${esc_(ad)}</b>: ${esc_(c.ayrinti)}${c.tarih ? ` · ${esc_(c.tarih)}` : ''}${c.sha256 ? ` · <code>${esc_(c.sha256.slice(0, 12))}…</code>` : ''}</li>`).join('');
  return `<details style="display:inline-block"><summary class="cip kucuk an-c" title="${esc_(T('ab_dogruA'))}">${T('ab_dogru')}</summary><ul style="margin:6px 0 0 18px;font-size:var(--t-3)">${sat}</ul><div class="soluk" style="font-size:var(--t-2)">${T('ab_dogruA')}</div></details>`;
}

// Tur 7 item 9 / #292: one live state per connection (connected / last seen / error / off) and the badge that lists
// only the checks that really ran (the connection test with its date, then the package's own checks)
const testPassed = a => !!(dene[a.id] && dene[a.id].sonuc === 'yesil');  // the 4 checks just passed on this screen
const temasYok = a => T(a.taki ? 'ab_temasYokSur' : 'ab_temasYok');
const canliMetin = a => { const c = a.canli; if(testPassed(a) && !(c && c.son_gorulme)) return T('ab_temas', T('ab_simdi'));
  if(!c) return a.eski ? T('ab_eski') : a.temas ? T('ab_temas', once(a.temas)) : veri && veri.temas_bilinir ? temasYok(a) : '';
  if(c.durum === 'kapali') return T('ab_cd_kapali');
  if(c.durum === 'hata') return a.eski ? T('ab_eski') : T('ab_cd_hata') + (c.hata_asama ? ' · ' + T('ab_hataAsama', c.hata_asama) : '');
  return c.son_gorulme ? T('ab_temas', once(c.son_gorulme)) : temasYok(a); };
function rozetBag(a){
  const d = a.dogrulama; if(!d) return '';
  if(!d.dogrulandi) return testPassed(a) || !(a.canli && a.canli.son_gorulme) ? '' :  /* never seen: the health line already says it */ ` <span class="cip kucuk sari-c" data-abrozet="0">${T('ab_dogrulanmadiB')}</span>`;
  const k = d.kontroller || {}, t = k.baglanti_testi || {};
  const sat = `<li><b>${T('ab_kTest')}</b>: ${T('ab_kTestA')}${t.tarih ? ' · ' + esc_(String(t.tarih).replace('T', ' ').slice(0, 16)) : ''}</li>`
    + Object.entries(k).filter(([n]) => n !== 'baglanti_testi').map(([ad, c]) => `<li><b>${esc_(ad)}</b>: ${esc_(c.ayrinti)}${c.tarih ? ` · ${esc_(c.tarih)}` : ''}${c.sha256 ? ` · <code>${esc_(c.sha256.slice(0, 12))}…</code>` : ''}</li>`).join('');
  return ` <details data-abrozet="1" style="display:inline-block"><summary class="cip kucuk an-c" title="${esc_(T('ab_dogruA'))}">${T('ab_dogru')}</summary><ul style="margin:6px 0 0 18px;font-size:var(--t-3)">${sat}</ul><div class="soluk" style="font-size:var(--t-2)">${T('ab_dogruA')}</div></details>`;
}

const ONAR = {rehber:'ab_oRehber', onar:'ab_oOnar', yeniden_baslat:'ab_oYeniden', tekrar:'ab_oTekrar'};
function asamalar(a){
  if(deniyor === a.id) return `<div class="soluk" role="status" style="margin-top:8px">${T('ab_deniyor')}</div>`;
  const r = dene[a.id]; if(!r) return '';
  const ad = a.ad, isim = [T('ab_a1'), T('ab_a2'), T('ab_a3'), r.taki ? T('ab_a4Sur') : T('ab_a4', ad)];
  const neden = {1:T('ab_k1', ad), 2:T('ab_k2'), 3:T('ab_k3'), 4:T('ab_k4', ad)};
  const isaret = {yesil:'✓', kirmizi:'✕', zaman:'✕', bekliyor:'…'};
  const ic = ilk[a.id], surulen = r.taki && r.sonuc === 'sari';  // the desk starts this agent itself: no "open it again"
  const satirlar = r.asamalar.map(s => `<li data-asama="${s.asama}" data-durum="${esc_(s.durum)}"><span aria-hidden="true">${isaret[s.durum] || ''}</span> ${esc_(isim[s.asama - 1])}${s.durum === 'yesil' ? '' : surulen ? ilkBlok(a, ic) : `<div class="soluk" style="font-size:var(--t-3)">${esc_(s.durum === 'zaman' ? T('ab_kZaman') : neden[s.asama])}</div>
    <button class="dug kucuk" style="margin-top:6px" data-abfix="${esc_(s.onar)}" data-abfixid="${esc_(a.id)}">${T(ONAR[s.onar] || 'ab_oTekrar')}</button>`}</li>`).join('');
  const sonuc = r.sonuc === 'yesil' ? `<div class="baslik an-c" data-sonuc="yesil">✓ ${esc_(T('ab_yesil', ad))}</div>${ic && ic.metin ? `<p style="margin:6px 0" data-abilkmetin><span class="etiket">${T('ab_ilkGeldi')}:</span> “${esc_(ic.metin)}”</p>${ic.gecti ? `<p class="soluk" style="margin:0 0 6px;font-size:var(--t-3)" data-abgecti>${esc_(T('ab_modelGecti', ic.gecti))}</p>` : ''}<button class="dug kucuk" data-git="yeni">${T(window.yeniPlan ? 'ab_ilkDon' : 'ab_ilkSonra')}</button>` : ''}` : r.sonuc === 'sari' ? `<div class="baslik sari-c" data-sonuc="sari">${T(surulen ? 'ab_sariSur' : 'ab_sari')}</div>` : '';
  return `<div style="margin-top:10px" data-abdenesonuc="${esc_(a.id)}">${sonuc}<ul style="list-style:none;margin:6px 0 0;padding:0;display:grid;gap:6px">${satirlar}</ul>${r.hata ? `<p class="sari-c" role="alert" style="font-size:var(--t-3)" data-abhata>${esc_(r.hata)}</p>` : ''}${rehber === a.id ? `<p class="soluk" style="font-size:var(--t-3)">${esc_(T('ab_rehber', ad))}</p>` : ''}</div>`;
}

// stage 4 of an agent the desk starts itself: one button, the desk runs it and shows what it said
function ilkBlok(a, ic){
  if(ic && ic.bekliyor) return `<div class="soluk" role="status" style="font-size:var(--t-3)" data-abilkbekle>⏳ ${esc_(T('ab_ilkBekle', a.ad))}</div>`;
  return `<div class="soluk" style="font-size:var(--t-3)">${esc_(ic && ic.kota ? T('ab_ilkKota') : ic && ic.olmadi ? T('ab_ilkOlmadi', a.ad) : T('ab_ilkNe', a.ad))}</div>
    <button class="dug kucuk" style="margin-top:6px" data-abilk="${esc_(a.id)}">${esc_((dene[a.id] || {}).abone ? T('ab_ilkAbone', a.ad) : T('ab_ilkDug'))}</button>
    <div class="soluk" style="font-size:var(--t-2);margin-top:4px">${T('ab_ilkNot')}</div>`;
}
// BAG-61: one OpenCode reaches many models with one sign-in; free ones first
function modelBlok(a){
  if(a.id !== 'opencode' || !a.bagli || !sayfa) return '';
  const secili = modelSecim[a.id] || '', bedava = bedavaMi, L = [...(modeller || [])].sort((x, y) => bedava(y) - bedava(x));
  const geldi = modelIcin === a.id;  // came here from a plan its model could not write: says why, and the way back
  return `${geldi ? `<p class="soluk" style="font-size:var(--t-3);margin:8px 0 0" data-abmodelnot>${esc_(T(L.some(bedava) ? 'ab_modelNot' : 'ab_modelNotYok'))}</p>` : ''}<label style="display:grid;gap:2px;margin-top:8px" data-abmodelyer><span class="etiket">${T('ab_model')}</span><select style="width:100%;min-width:0;box-sizing:border-box" data-abmodel="opencode"><option value="">${T('ab_modelKendi')}</option>${L.map(m => `<option value="${esc_(m)}" ${m === secili ? 'selected' : ''}>${esc_(m)}${bedava(m) ? ' · ' + T('ab_ucretsizM') : ''}</option>`).join('')}</select></label>${geldi && window.yeniPlan ? `<div class="dugmeler" style="margin:6px 0 0"><button type="button" class="dug ikinci kucuk" data-abplandon="1">${esc_(T('ab_planaDon'))}</button></div>` : ''}`;
}

// Tur 2b step 11 (b.6): what it may do (allow / ask first / off), which projects it sees, what it did lately
function izinBlok(a){
  const iz = a.izin || {oku:'izin', yaz:'izin', dis:'sor'}, P = ((typeof V !== 'undefined' && V && V.projeler) || []).filter(p => p.durum !== 'arsiv');
  const sec = s => `<label style="display:grid;gap:2px;min-width:0"><span class="etiket">${T('ab_s_' + s)}</span>
    <select style="width:100%;min-width:0;box-sizing:border-box" data-abizin="${esc_(a.baglanti)}" data-sinif="${s}" title="${esc_(T('ab_sNot')[s])}">${['izin','sor','kapali'].map(l => `<option value="${l}" ${iz[s] === l ? 'selected' : ''}>${T('ab_l_' + l)}</option>`).join('')}</select></label>`;
  const er = (a.erisim || {}).projeler, tek = Array.isArray(er) ? er[0] : '';
  const gor = `<label style="display:grid;gap:2px;margin-top:8px"><span class="etiket">${T('ab_gordugu')}</span><select style="width:100%;min-width:0;box-sizing:border-box" data-aberisim="${esc_(a.baglanti)}"><option value="">${T('ab_hepsi')}</option>${P.map(p => `<option value="${esc_(p.id)}" ${tek === p.id ? 'selected' : ''}>${esc_(p.ad || p.id)}</option>`).join('')}</select></label>`;
  const zaman = t => { const d = new Date(t), g = new Date(), saat = d.toTimeString().slice(0, 5), gun = Math.round((new Date(g.toDateString()) - new Date(d.toDateString())) / 864e5);
    return `${gun === 0 ? T('ab_bugun') : gun === 1 ? T('ab_dun') : d.toLocaleDateString(A.dil === 'en' ? 'en-GB' : 'tr-TR')} ${saat}`; };
  const L = son[a.baglanti] || [], C = {...T('ab_c'), ...T('ab_c2')};
  const simdi = L[0] && (Date.now() - new Date(L[0].tarih)) < 120000 ? `<p style="margin:4px 0 0;font-size:var(--t-3)" data-absimdi><b>${T('ab_now')}</b> ${esc_((C[L[0].cumle] || (() => ''))(L[0].baslik))}</p>` : '';
  const isler = L.length ? `<ul style="margin:4px 0 0;padding-left:18px;font-size:var(--t-3)">${L.map(r => `<li>${esc_(zaman(r.tarih))} · ${esc_((C[r.cumle] || (() => ''))(r.baslik))}</li>`).join('')}</ul>` : `<div class="soluk" style="font-size:var(--t-3)">${T('ab_sonYok')}</div>`;
  return `<div data-abizinblok="${esc_(a.baglanti)}" style="grid-column:1/-1;min-width:0;padding-top:10px;border-top:1px solid var(--cizgi)"><div class="etiket" style="margin-bottom:4px">${T('ab_ne')}</div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px">${['oku','yaz','dis'].map(sec).join('')}</div>${gor}
    ${degisti[a.baglanti] ? `<p class="soluk" role="status" style="font-size:var(--t-3);margin:6px 0 0">${esc_(T('ab_sonraki', a.ad))}</p>` : ''}
    <div class="etiket" style="margin-top:10px">${T('ab_sonIs')}</div>${simdi}${isler}</div>`;
}

const once = s => { const m = Math.round((Date.now() - new Date(s)) / 60000); return m < 1 ? T('ab_simdi') : m < 60 ? T('ab_dk', m) : m < 1440 ? T('ab_sa', Math.round(m / 60)) : T('ab_gun', Math.round(m / 1440)); };
// Tur 3 right panel (B) on Connections: health, what each connected agent may do, recent work. Nothing connected, no panel.
let yanSon = '';
const yanKartlar = () => { if(!sayfa || !veri) return []; const B = veri.ajanlar.filter(a => a.bagli); if(!B.length) return [];
  const bas = k => '<div class="b-kucuk">' + T(k) + '</div>', satir_ = (d, v) => '<dt>' + esc_(d) + '</dt><dd>' + esc_(v) + '</dd>';
  const durum = a => canliMetin(a) || T('ab_bagli');
  const saglik = bas('ab_saglik') + '<dl class="kunye">' + B.map(a => satir_(a.ad, durum(a))).join('') + '</dl>';
  const izin = bas('ab_ne') + B.filter(a => a.baglanti).map(a => { const iz = a.izin || {oku:'izin', yaz:'izin', dis:'sor'};
    return (B.length > 1 ? '<div class="etiket">' + esc_(a.ad) + '</div>' : '') + '<dl class="kunye">' + ['oku','yaz','dis'].map(s => satir_(T('ab_s_' + s), T('ab_l_' + iz[s]))).join('') + '</dl>'; }).join('');
  const C = {...T('ab_c'), ...T('ab_c2')}, S = B.flatMap(a => (son[a.baglanti] || []).map(r => [a.ad, r])).sort((x, y) => String(y[1].tarih).localeCompare(String(x[1].tarih))).slice(0, 3);
  const isler = S.length ? bas('ab_sonIs') + '<ul class="yan-liste">' + S.map(([ad, r]) => '<li>' + esc_(ad + ' · ' + (C[r.cumle] || (() => ''))(r.baslik)) + '</li>').join('') + '</ul>' : '';
  return [saglik, izin, isler]; };
const yanTazele = () => { if(!sayfa || !kutu || !kutu.isConnected || typeof yanYenile !== 'function') return;
  const k = yanKartlar(), s = k.join(''), var_ = !!document.querySelector('#icerik > .sayfa-govde');
  if(s !== yanSon || var_ !== !!s){ yanSon = s; yanYenile(k); } };
window.ajanBaglaYan = () => { const k = yanKartlar(); yanSon = k.join(''); return k; };

// K8: the skills chip on a row that has them or is connected, one consent line when they are missing, the receipt
const skReceipt = r => !r ? '' : !r.ok ? `<div class="soluk" role="status" style="font-size:var(--t-3);margin-top:4px" data-bkmakbuz="hata">${T('sk_error')}</div>`
  : `<div style="font-size:var(--t-3);margin-top:4px" role="status" data-bkmakbuz="tamam">${esc_(T('sk_receipt', r.kuruldu.length, r.atlandi.length))}${(r.agents||[]).length ? ` · <span data-bkajanlar>${esc_(T('sk_agents', r.agents.length))}</span> (${esc_(r.agents.join(', '))})` : ''}${(r.kept||[]).length ? ` · ${esc_(T('sk_kept', r.kept.join(', ')))}` : ''}${r.plugin ? ' · ' + T('sk_plugin') : ''}
    ${r.atlandi.length ? `<details><summary class="etiket">${T('ab_ayrinti')}</summary><ul style="margin:4px 0 0 18px">${r.atlandi.map(x => `<li>${esc_(x.id.replace(/^skill-/, ''))}: ${esc_((T('sk_why') || {})[x.neden.split(':')[0]] || x.neden)}</li>`).join('')}</ul></details>` : ''}</div>`;
function skillsBlock(a){
  const b = a.beceri || {};
  if(!b.durum || !(a.bagli || a.kurulu || b.durum !== 'yok')) return '';
  const cip = b.durum === 'kurulu' ? `<span class="cip kucuk an-c" data-bkcip="kurulu">${esc_(T('sk_installed', b.surum))}</span>`
    : b.durum === 'eski' ? `<span class="cip kucuk sari-c" data-bkcip="eski">${esc_(T('sk_old', b.surum))}</span> <button class="dug ikinci kucuk" data-bkkur="${esc_(a.id)}">${T('sk_update')}</button>`
    : `<span class="cip kucuk durgun" data-bkcip="yok">${T('sk_none')}</span>`;
  const teklif = b.durum === 'yok' && a.bagli ? `<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px" data-bkteklif><span>${esc_(T('bk_teklif', b.sayi))}</span><button class="dug ikinci kucuk" data-bkkur="${esc_(a.id)}">${T('sk_install')}</button></div>` : '';
  return `<div style="margin-top:6px" data-bkyer="${esc_(a.id)}">${cip}${teklif}${skReceipt(makbuz[a.id])}</div>`;
}
const dogruBagli = a => !!(a.bagli && ((a.canli && a.canli.durum === 'bagli') || (a.dogrulama && a.dogrulama.dogrulandi) || (dene[a.id] && dene[a.id].sonuc === 'yesil')));
// owner 29 Oct: the MCP servers each agent app already has, read from its own files (name, kind, where; never a value)
function mcpBlock(a){
  const L = mcp.filter(r => r.agent === a.id); if(!sayfa || !L.length) return '';
  const li = r => `<li data-abmcpad="${esc_(r.name)}"><b>${esc_(r.name)}</b> <span class="cip kucuk durgun">${T(r.kind === 'url' ? 'mcp_url' : 'mcp_command')}</span>${r.where ? ` <span class="soluk">· ${esc_(r.where)}</span>` : ''}${r.catalog_id ? ` · <a href="#" data-git="bilgi" data-altgit="kaynaklar" data-depoara="${esc_(r.catalog_name || r.name)}">${T('mcp_inCatalog')}</a>` : ''}</li>`;
  return `<details style="margin-top:6px" data-abmcp="${esc_(a.id)}"><summary class="etiket">${esc_(T('mcp_title', L.length))}</summary><ul style="margin:4px 0 0 18px;font-size:var(--t-3);display:grid;gap:2px">${L.map(li).join('')}</ul><div class="soluk" style="font-size:var(--t-2)">${T('mcp_note')}</div></details>`;
}
function satir(a){
  // finding 8: "Connected" only after a verified round trip; before that the badge says what is missing
  const durum = dogruBagli(a) ? `<span class="cip kucuk an-c" data-abrozetbag="bagli">${T('ab_bagli')}</span>` : a.bagli ? `<span class="cip kucuk sari-c" data-abrozetbag="kuruldu">${T('ab_kuruldu')}</span>` : `<span class="cip kucuk durgun">${T(a.kurulu ? 'ab_bulundu' : 'ab_yok')}</span>`;
  // #327 health: when it last reached Ellipix; connected but never seen -> one click "Repair" writes the entry again
  const bilinir = !!(veri && veri.temas_bilinir), cm = a.bagli ? canliMetin(a) : '', kotu = a.canli && ['hata', 'kapali'].includes(a.canli.durum);
  const saglik = dene[a.id] && dene[a.id].taki ? '' : (cm ? `<span class="${kotu ? 'cip kucuk sari-c' : 'etiket'}" style="margin-left:6px" data-abcanli="${esc_((a.canli || {}).durum || '')}">${esc_(cm)}</span>` : '') + (a.bagli ? rozetBag(a) : '');
  const dug = a.bagli ? `${(a.temas || !bilinir) && !a.eski ? '' : `<button class="dug kucuk" data-abac="${esc_(a.id)}" data-abonar="1">${T('ab_onar')}</button> `}<button class="dug ikinci kucuk" data-abdene="${esc_(a.id)}" ${deniyor === a.id ? 'disabled aria-busy="true"' : ''}>${deniyor === a.id ? '⏳ ' : ''}${T('ab_dene')}</button> <button class="dug ikinci kucuk" data-abgeri="${esc_(a.id)}">${T('ab_geriAl')}</button>` : `<button class="dug kucuk" data-abac="${esc_(a.id)}">${T('ab_bagla')}</button>`;
  let ic = '';
  if(acik === a.id && (!a.bagli || onar)){
    // the person reads what happens; the exact lines wait under Details (31 Oct: raw "only mcp.rota = {...}" came first)
    const tam = a.id === 'claude', B = tam ? [] : a.beceriler.filter(b => !String(b.durum).startsWith('skip:'));
    const ham = a.yazilacak + (beceri[a.id] && B.length ? '\n' + B.map(b => `${A.dil === 'tr' ? b.tr : b.en} → ${b.hedef}`).join('\n') : '');
    ic = `<div style="margin-top:10px" data-abkur><div class="baslik">${esc_(T('ab_kur', a.ad))}</div><ul style="margin:8px 0 0 18px;display:grid;gap:4px">${(tam ? ['ab_kur1','ab_kur2','ab_kur3','ab_kur4'] : ['ab_kur1']).map(k => `<li>${T(k)}</li>`).join('')}</ul>
      ${ortakBeceri(a) ? `<p class="soluk" style="font-size:var(--t-3);margin:8px 0" data-abortak>${esc_(T('ab_beceriOrtak', a.ad))}</p>` : ''}
      ${B.length ? `<label style="display:flex;gap:8px;align-items:flex-start;margin:8px 0"><input type="checkbox" data-abbeceri="${esc_(a.id)}" ${beceri[a.id] ? 'checked' : ''}><span>${T('ab_beceri', B.length)} ${rozet()}<br><span class="soluk" style="font-size:var(--t-3)">${T('ab_beceriA')}</span></span></label>` : ''}
      ${a.taki ? `<label style="display:flex;gap:8px;align-items:flex-start;margin:8px 0"><input type="checkbox" data-abcevap="${esc_(a.id)}" ${cevap[a.id] === false ? '' : 'checked'}><span>${esc_(T('ab_cevap', a.ad))}<br><span class="soluk" style="font-size:var(--t-3)">${T('ab_ilkNot')}</span></span></label>` : ''}
      <p class="soluk" style="font-size:var(--t-3);margin:8px 0">${T('ab_kurAlt')}</p>
      <details><summary class="etiket">${T('ab_ayrinti')}</summary><pre style="white-space:pre-wrap;word-break:break-all;font-size:var(--t-3);margin:6px 0">${esc_(ham)}</pre></details>
      <div class="dugmeler"><button class="dug kucuk" data-abevet="${esc_(a.id)}">${T('ab_evetKur')}</button><button class="dug ikinci kucuk" data-abvazgec="1">${T('ab_vazgec')}</button></div></div>`;
  }
  if(acik === a.id && a.bagli){
    ic = `<div style="margin-top:10px"><p style="margin:0 0 8px">${T(a.id === 'claude' ? 'ab_geriSorTam' : 'ab_geriSor')}</p>${a.beceriler.length && a.id !== 'claude' ? `<label style="display:flex;gap:8px"><input type="checkbox" data-abgeribeceri="1"> ${T('ab_beceriGeri')}</label>` : ''}
      <div class="dugmeler"><button class="dug kucuk" data-abgerievet="${esc_(a.id)}">${T('ab_geriAl')}</button><button class="dug ikinci kucuk" data-abvazgec="1">${T('ab_vazgec')}</button></div></div>`;
  }
  const ne = a.id === 'claude' && sayfa ? `<div class="soluk" style="font-size:var(--t-3)">${T('ab_ccNe')}</div>` : '';
  const bk = acik === a.id ? '' : skillsBlock(a);
  return `<div class="satir" data-abajan="${esc_(a.id)}" style="grid-template-columns:minmax(0,1fr) auto;display:grid;gap:10px"><div><div class="baslik">${esc_(a.ad)} ${durum}${saglik}</div>${a.bagli && a.baglanti ? `<div data-effectof="${esc_(a.baglanti)}">${window.effectHtml ? effectHtml(a.baglanti) : ''}</div>` : ''}${ne}${ic}${acik === a.id ? '' : asamalar(a)}${bk}${acik === a.id ? '' : mcpBlock(a) + modelBlok(a)}</div><div class="sag" style="display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end">${acik === a.id ? '' : dug}</div>${sayfa && a.bagli && a.baglanti && !a.eski && acik !== a.id ? izinBlok(a) : ''}</div>`;
}

function ciz(){
  if(!kutu || !kutu.isConnected) return;
  kutu.dataset.durum = yukleniyor ? 'yukleniyor' : hata ? 'hata' : !veri ? '' : veri.ajanlar.some(a => a.bagli) ? 'dolu' : 'bos';
  if(sayfa && yukleniyor && !deniyor){  // a reload never hides a test that is running (finding 9)
    kutu.innerHTML = `<div class="liste" aria-busy="true">${[1,2,3].map(() => '<div class="satir iskelet" style="height:52px;opacity:.35;background:var(--cizgi)"></div>').join('')}</div>${gec ? `<p class="soluk" role="status" style="font-size:var(--t-3)">${T('ab_bakiyor')}</p>` : ''}`;
    return;
  }
  const serit = sayfa && hata ? `<div class="serit" role="alert" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:10px"><span>${kapaliMetin ? esc_(kapaliMetin) : T('ab_kapali')}</span>${kapaliMetin ? '' : `<button class="dug kucuk" data-abyeniden="1">${T('ab_yeniden')}</button>`}</div>` : '';
  if(serit && (kapaliMetin || !veri)){ kutu.innerHTML = serit; return; }
  if(!veri){ kutu.innerHTML = ''; return; }
  const var_ = veri.ajanlar.filter(a => a.kurulu || a.bagli), yok = veri.ajanlar.filter(a => !a.kurulu && !a.bagli);
  // empty (nothing connected yet): one big card, one main button for the first tool found here (§b.1)
  const ilk = var_.find(a => a.id === 'claude') || var_[0];
  const bos = sayfa && !veri.ajanlar.some(a => a.bagli) && !acik ? `<div class="panel" data-bos style="margin-bottom:12px"><div class="b-orta">${T('ab_bos')}</div>
    ${ilk ? `<button class="dug" style="margin-top:10px" data-abac="${esc_(ilk.id)}">${esc_(T('ab_bagla1', ilk.ad))}</button>` : `<p class="soluk" style="margin:8px 0">${T('ab_bulunamadi')}</p><button class="dug" data-git="ajanlar">${T('ab_ucretsiz')}</button>`}</div>` : '';
  kutu.innerHTML = `${serit}${sayfa ? '' : `<div class="b-kucuk">${T('ab_bas')}</div>`}<p class="soluk" style="font-size:var(--t-3);margin:4px 0 10px">${T('ab_alt')}</p>${bos}
    <div class="liste">${var_.map(satir).join('')}</div>
    ${yok.length ? `<details style="margin-top:8px" ${yok.some(a => a.id === acik) ? 'open' : ''}><summary class="etiket">${T('ab_digerleri')}</summary><div class="liste">${yok.map(satir).join('')}</div></details>` : ''}
    <div class="soluk" id="ab-durum" role="status" style="font-size:var(--t-3);margin-top:8px"></div>`;
  yanTazele();
  // the page asks again when it opens and draws anew: the picker keeps the focus until the person moves on
  const odak = modelOdak && kutu.querySelector(`[data-abajan="${CSS.escape(modelIcin)}"] [data-abmodel]`);
  if(odak){ odak.scrollIntoView({block:'center'}); odak.focus(); }
}

const durumYaz = m => { const d = document.getElementById('ab-durum'); if(d) d.textContent = m; };

async function yukle(el){
  kutu = el; sayfa = !!(el && el.hasAttribute('data-sayfa'));
  yukleniyor = true; gec = false; hata = false;
  if(sayfa){ el.hidden = false; ciz(); setTimeout(() => { gec = true; if(yukleniyor) ciz(); }, 1500); }
  const r = await istek({islem:'liste'});
  yukleniyor = false;
  veri = r.ok ? r : r.kapali ? null : veri;  // refused (web beta, a sample copy): empty; a desk out of reach keeps the last list in sight (28 Oct)
  hata = !r.ok;  // the page says so with one button; a small box elsewhere just stays hidden
  kapaliMetin = r.kapali ? r.hata : '';
  if(r.kapali){ const n = document.getElementById('kapali-not'); if(n) n.classList.remove('on'); }  // loading the list is not an action: the box already says it, no second notice
  if(veri && !beceri.__ilk){ beceri.__ilk = 1; for(const a of veri.ajanlar) beceri[a.id] = !!(veri.dogrulama && veri.dogrulama.dogrulandi); }
  if(el) el.hidden = !veri && !sayfa;
  ciz();
  if(sayfa && veri){
    try { mcp = ((await (await fetch('/api/v2/agents/mcp-servers')).json()) || {}).data || []; } catch(_) { mcp = []; }
    if(veri.ajanlar.some(a => a.id === 'opencode' && a.bagli) && !modeller){
      const m = await istek({islem:'modeller'}); modeller = (m.ok && m.modeller) || [];
      try { modelSecim = (((await (await fetch('/api/v2/yurutucu')).json()).data || {}).ayar || {}).model || {}; } catch(_) { /* the list stays on its own choice */ }
    }
    // after F5 the page has no test result: an agent the desk starts itself would lose its "first answer" button
    await Promise.all(veri.ajanlar.filter(a => a.bagli && a.taki && !dene[a.id] && !ilk[a.id]).map(a => deneYap(a.id)));
    await Promise.all(veri.ajanlar.filter(a => a.bagli && a.baglanti).map(async a => {
      try { const j = await (await fetch('/api/v2/connections/last?id=' + encodeURIComponent(a.baglanti))).json(); son[a.baglanti] = ((j && j.data) || {}).isler || []; } catch(_) { son[a.baglanti] = []; }
    }));
    ciz();
  }
}

document.addEventListener('change', async e => {
  const b = e.target.closest('[data-abbeceri]'); if(b){ beceri[b.dataset.abbeceri] = b.checked; ciz(); return; }
  const ce = e.target.closest('[data-abcevap]'); if(ce){ cevap[ce.dataset.abcevap] = ce.checked; return; }
  const mo = e.target.closest('[data-abmodel]'); if(mo){ try { await post('/api/v2/yurutucu/ayar', {model:{opencode: mo.value}}); modelSecim.opencode = mo.value; durumYaz(T('ab_modelOldu')); } catch(err){ durumYaz(err.message); } return; }
  const z = e.target.closest('[data-abizin],[data-aberisim]'); if(!z || !kutuBagla(z)) return;
  const id = z.dataset.abizin || z.dataset.aberisim, a = (veri && veri.ajanlar || []).find(x => x.baglanti === id);
  const govde = z.dataset.abizin ? {id, izin:{[z.dataset.sinif]: z.value}} : {id, erisim:{projeler: z.value ? [z.value] : 'hepsi'}};
  try { const r = await post('/api/v2/connections/settings', govde); const d = (r && r.data) || {}; if(a){ a.izin = d.izin || a.izin; a.erisim = d.erisim || a.erisim; } degisti[id] = 1; }
  catch(err){ durumYaz(err.message); }
  ciz();
});
// finding 9 root cause: the page draws a new box on every refresh; a click in it must rebind, not be ignored
function kutuBagla(el){ const k = el.closest('[data-ajanbagla]'); if(!k) return false; if(k !== kutu){ kutu = k; sayfa = k.hasAttribute('data-sayfa'); } return true; }
async function deneYap(id, islem){
  deniyor = id; rehber = ''; ciz();
  const r = await istek({islem: islem || 'dene', ajan: id});
  deniyor = '';
  dene[id] = r.ok && r.asamalar ? r : {asamalar:[{asama:3, durum:'kirmizi', onar:'yeniden_baslat'}], sonuc:'kirmizi', hata:r.hata || T('ab_hata')};
  if(r.taki) try {  // a sign-in is what is missing: the button says "my subscription" before the click
    const k = (((await (await fetch('/api/v2/asistan/beyin')).json()) || {}).data || {}).kurulum || {};
    dene[id].abone = k.taki === r.taki && k.yol === 'abonelik';
  } catch(_) { /* the plain button */ }
  ciz();
}

// "Get the first answer": the desk runs the agent itself; the contact it leaves turns stage 4 green
const ILK_SN = 240;  // a free model can queue for minutes; past this the row says so and the person may try again
async function tekCevap(taki){
  let oturum = '', metin = '', kota = false;
  try {
    oturum = (await post('/api/v2/asistan/first-answer', {taki, dil:A.dil})).data.oturum;
    for(let n = 0; n < ILK_SN / 2; n++){
      await new Promise(f => setTimeout(f, 2000));
      const v = ((await (await fetch('/api/v2/yurutucu/olaylar?oturum=' + encodeURIComponent(oturum) + '&sonra=999999')).json()) || {}).data || {};
      const so = v.sonuc || {};
      if(so.hata){ kota = /usage limit|rate.?limit|quota|\b429\b/i.test(so.metin || ''); break; }
      // OpenCode reports a result after every step, the tool call included: the answer is the one at the end ("hazir": a chat session waiting)
      if(['bitti','hata','durdu','hazir'].includes(v.durum)){ metin = String(so.metin || '').trim(); break; }
    }
  } catch(_) { metin = ''; }
  if(oturum) post('/api/v2/yurutucu/durdur', {oturum}).catch(() => {});  // a chat session stays open after its answer
  return {metin, kota};
}
// another agent's skills already sit in the folder this one reads (Y30): connecting writes nothing new, it only
// counts this agent in, so undoing the other one does not empty the folder under it.
// shortcut: a pack with some new skills asks with the box and an unticked box counts nothing, fine until packs differ per agent
const ortakBeceri = a => a.id !== 'claude' && a.beceriler.length && a.beceriler.every(b => String(b.durum).startsWith('skip:')) && a.beceriler.some(b => b.durum === 'skip:exists');
const bedavaMi = m => /-free$|:free$/.test(m);
async function ilkCevap(id){
  const r = dene[id]; if(!r) return;
  ilk[id] = {bekliyor:true}; ciz();
  let c = await tekCevap(r.taki), gecti = '';
  // a free allowance ran out (31 Oct: OpenCode's own default did, for a new person): another free model costs nothing.
  // A model the person pays for is never left without asking.
  const secili = modelSecim[id] || '', sira = id === 'opencode' && (!secili || bedavaMi(secili)) ? (modeller || []).filter(m => bedavaMi(m) && m !== secili) : [];
  for(const m of sira.slice(0, 4)){
    if(!c.kota) break;
    try { await post('/api/v2/yurutucu/ayar', {model:{opencode:m}}); } catch(_) { break; }
    modelSecim.opencode = gecti = m; ciz();
    c = await tekCevap(r.taki);
  }
  ilk[id] = c.metin ? {metin:c.metin.slice(0, 300), gecti} : {olmadi:true, kota:c.kota};
  await deneYap(id);
  if(typeof tazele === 'function') tazele(true);
  if(window.ajanSeritTazele) window.ajanSeritTazele();
}

document.addEventListener('click', async e => {
  const t = e.target.closest('[data-abac],[data-abgeri],[data-abevet],[data-abvazgec],[data-abgerievet],[data-abdene],[data-abfix],[data-abyeniden],[data-abilk]'); if(!t || !kutuBagla(t)) return;
  const d = t.dataset;
  if(d.abilk) return ilkCevap(d.abilk);
  if(d.abyeniden){ t.disabled = true; await istek({islem:'yeniden_baslat', ajan:'claude'}); return yukle(kutu); }
  if(d.abdene) return deneYap(d.abdene);
  if(d.abfix === 'rehber'){ rehber = d.abfixid; return ciz(); }
  if(d.abfix === 'onar'){ acik = d.abfixid; onar = true; delete dene[d.abfixid]; return ciz(); }
  if(d.abfix) return deneYap(d.abfixid, d.abfix === 'yeniden_baslat' ? 'yeniden_baslat' : 'dene');
  if(d.abac || d.abgeri){ acik = d.abac || d.abgeri; onar = !!d.abonar; return ciz(); }
  if(d.abvazgec){ acik = ''; return ciz(); }
  if(d.abevet && window.onamIste && !(await window.onamIste())) return;  // #227: 'read and understood' comes first
  t.disabled = true;
  try {
    const r = d.abevet ? await istek({islem:'bagla', ajan:d.abevet, beceriler:!!beceri[d.abevet] || !!ortakBeceri(veri.ajanlar.find(x => x.id === d.abevet))})
      : await istek({islem:'geri_al', ajan:d.abgerievet, beceriler:!!(kutu.querySelector('[data-abgeribeceri]') || {}).checked});
    acik = ''; onar = false;
    await yukle(kutu);
    durumYaz(r.ok ? T(d.abevet ? ((veri.ajanlar.find(a => a.id === d.abevet) || {}).taki ? 'ab_tamamSur' : 'ab_tamam') : 'ab_geriTamam') : r.sebep === 'claude_acik' ? T('ab_claudeAcik') : r.hata === 'kopru_kapali' ? T('ab_kopruKapali') : T('ab_hata'));
    if(r.ok && d.abevet){  // screen 3: the test runs right after connecting; the same yes lets it answer
      await deneYap(d.abevet);
      if(window.ajanSeritTazele) window.ajanSeritTazele();
      if((dene[d.abevet] || {}).sonuc === 'sari' && dene[d.abevet].taki && cevap[d.abevet] !== false) await ilkCevap(d.abevet);
    }
    if(d.abgerievet){ delete dene[d.abgerievet]; delete ilk[d.abgerievet]; }
  } catch(_) { t.disabled = false; durumYaz(T('ab_hata')); }
});

// K8 [Install] / [Update]: here and on an agent session's screen (yurutucu.js); nothing installs without this click
document.addEventListener('click', async e => {
  const t = e.target.closest('[data-bkkur]'); if(!t) return;
  const id = t.dataset.bkkur, yer = t.closest('[data-bkyer]');
  t.disabled = true; t.setAttribute('aria-busy', 'true'); t.textContent = T('bk_kuruyor');
  let r;
  try { r = await post('/api/v2/agent-connect', {islem:'beceri_kur', ajan:id}); } catch(_) { r = {ok:false}; }
  makbuz[id] = r;
  const a = veri && veri.ajanlar.find(x => x.id === id); if(a && r.durum) a.beceri = r.durum;
  if(kutu && kutu.isConnected && kutu.contains(t)) return ciz();
  if(yer) yer.innerHTML = skReceipt(r);
});

// "Change the model" on a plan that failed: the row of the agent that failed, its picker in focus, once the list has come
let modelIcin = '', modelOdak = false;
for(const o of ['pointerdown', 'keydown']) document.addEventListener(o, () => { modelOdak = false; }, true);
window.ajanModelAc = ad => {
  git('baglantilar', 'ajanlar');
  let n = 0;
  const t = setInterval(() => {
    const L = (veri && veri.ajanlar) || [], a = L.find(x => x.bagli && ad && (ad === x.ad || ad.startsWith(x.ad))) || L.find(x => x.bagli && x.id === 'opencode');
    if(++n > 80){ clearInterval(t); return; }
    if(yukleniyor || !a || (a.id === 'opencode' && !modeller)) return;
    clearInterval(t); modelIcin = a.id; modelOdak = true; ciz();
    const row = kutu && kutu.querySelector(`[data-abajan="${CSS.escape(a.id)}"]`);
    if(row && !row.querySelector('[data-abmodel]')) row.scrollIntoView({block:'center'});
  }, 150);
};
document.addEventListener('click', e => { if(e.target.closest('[data-abplandon]')){ modelIcin = ''; git('yeni'); } });

window.ajanBaglaKutu = kip => kip === 'sayfa' ? '<div data-ajanbagla data-sayfa></div>' : '<div class="panel" data-ajanbagla hidden></div>';
// call after the box is in the page: the page always asks again (fresh state); a small box reuses the last answer
window.ajanBaglaYukle = () => { const el = document.querySelector('[data-ajanbagla]'); if(!el) return; if(veri && !el.hasAttribute('data-sayfa')){ kutu = el; sayfa = false; el.hidden = false; ciz(); } else yukle(el); };
// Settings › Agents, Account › Agent, Setup › Connect: one place for one job (Tur 2a step 6) - a link, not a second box
window.baglantilarLink = () => `<div class="panel" data-baglantilar-link><div class="b-kucuk">${T('ab_bas')}</div><p class="soluk" style="font-size:var(--t-3);margin:4px 0 10px">${T('ab_alt')}</p>
  <button class="dug ikinci kucuk" data-git="baglantilar" data-altgit="ajanlar">${T('ab_git')} →</button></div>`;
})();
