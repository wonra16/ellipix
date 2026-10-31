/* Ellipix · ACCOUNT section (WS-7, 21 Oct 2026): linking the getrotahq account (account, passkey, role and membership in the cloud: WS-5),
   importing the work folder, take / restore a backup, the agent connection path, the Radar profile.
   Endpoints: apps/desk/hesap/routes.py (/api/v2/account/*). Only the person at the computer writes; a secret is never written to the URL or browser storage. */
sozlukEkle({
en:{ b_hesap:'Account', n_hesap:'<b>Your account and your data.</b> Sign in with your Ellipix account, bring in your work folder or a backup, connect your agent, and set how Radar works for you.',
  h_ozet:'My account', h_klasor:'Work folder', h_yedek:'Backup', h_ajan:'Agent', h_radar:'Radar profile',
  hb_bas:'Sign in with your Ellipix account', hb_alt:'Your account, passkey, role and membership live in your Ellipix account. This computer only shows them; your data stays here.',
  hb_gir:'Sign in', hb_kod:'Code on the sign-in page', hb_ac:'Open the sign-in page', hb_bekle:'Waiting for your approval…',
  hb_nasil:['Press Sign in: an Ellipix page opens.', 'Sign in there with your passkey (fingerprint, face or phone).', 'Check the code matches the one here and press Approve.'], hb_cikti:'Your name, role and membership appear here.', hb_takil:'If the page did not open, press "Open the sign-in page".',
  hb_rol:'Role', hb_uyelik:'Membership', hb_suresiz:'no end date', hb_bitis:d=>`until ${d}`, hb_yok:'none: free on this computer', hb_salt:'read-only (plan ended)',
  hb_yenile:'Refresh', hb_kes:'Sign out on this computer', hb_kesSor:'Sign out this computer from your account? Your data stays here.', hb_panel:'Open the admin panel', hb_son:'updated',
  hb_arkadas:'Invite a friend (20 % off)', hb_red:'The sign-in was denied.', hb_sure:'The code expired; press Sign in again.', hb_bagli:'Signed in.',
  r_founder:'Admin', r_member:'Member',
  plan_trial:'Trial', plan_platform:'Platform', plan_personal:'Personal', plan_founder:'Founding member', plan_gift:'Gift membership',
  hf_bas:'Bring in your work folder', hf_alt:'Pick the folder where your work lives. Your desk work always comes in: projects, steps, notes, decisions. Tick anything else you want copied too. Your folder is only read, never changed.',
  hf_ne:'What comes in', hf_pano:'Desk work: projects, steps, notes, decisions (always)', hf_radar:'Radar: profile, sources, findings, followed topics', hf_notlar:'Notes: knowledge, lessons, rules, ledgers, documents', hf_raporlar:'Old reports',
  hk_bas:'Link an old folder to a project', hk_alt:'The folder stays where it is: nothing is copied or indexed. The project keeps its path and reads a file from it only when needed.', hk_proje:'Project', hk_yol:'Old folder', hk_bagla:'Link as a read-only source', hk_tamam:'Linked. An agent reads a file from it only when the work needs it (the source_read tool, each read in the change log); a sensitive project’s folder only by a model on this computer.', hk_bagli:'Linked folders', hk_kaldir:'Unlink', hk_kaldirildi:'Unlinked. The folder itself was not touched.', hk_projeYok:'Open a project first.',
  hf_yol:'Folder', hf_aktar:'Bring it in', hf_suruyor:'Reading your folder…', hf_once:'What is on this desk now is moved aside first (nothing is deleted).',
  hf_son:'Last import', hf_degismedi:'Your folder was not changed (SHA-256 checked before and after).', hf_degisti:n=>`Another program wrote ${n} file(s) during the import. Run it once more for the latest state.`,
  hf_turetilmis:'Live views (routines, topics, Radar picks) came from the desk running on this computer.', hf_turetilmisYok:'Live views were not available; they fill in when the desk on this computer is open.',
  hf_atlanan:'Skipped (outside the folder)', hf_yedekYol:'Or restore a backup', hf_dosya:'files',
  say_projeler:'Projects', say_adimlar:'Steps', say_notlar:'Notes', say_kararlar:'Decisions', say_karar_izi:'Decision trail', say_karar_defteri:'Decision logs', say_radar_raporlari:'Radar reports', say_radar_bulgulari:'Radar findings', say_takip_konulari:'Followed topics', say_radar_profili:'Radar profile', say_radar_kaynaklari:'Radar sources', say_bilgi_merkezi:'Knowledge items', say_bilgi_bolumleri:'Knowledge sections', say_icerik:'Content', say_dersler:'Lessons', say_kurallar:'Rules', say_zanaat:'Craft notes', say_rutinler:'Routines', say_telegram_tercihleri:'Telegram choices', say_degisiklik_defteri:'Change log',
  hy_bas:'Back up', hy_alt:'One file with all your data and settings. Secrets (sign-in, agent keys) stay out. Keep it on a USB stick or your cloud drive.', hy_sifre:'Password (optional, encrypts the file)', hy_al:'Download backup', hy_sifreYok:'Encryption is not available in this install.',
  hy_geri:'Restore from backup', hy_geriAlt:'Moving to a new computer? Pick your backup file. What is here now is moved aside first.', hy_dosya:'Backup file', hy_geriYukle:'Restore', hy_tamam:n=>`Restored: ${n} files.`,
  hy_eksik:(n,ad)=>`${n} big file did not fit in this backup: ${ad}. Move it out of the data folder and the next backup holds everything.`,
  hy_oto:'Daily backups (newest 7)', hy_otoYok:'No daily backup yet. While Ellipix is open it takes one by itself once a day (not in the sample workspace).', hy_klasor:'Folder',
  ha_bas:'Connect your agent', ha_alt:'Your own agent (Claude Code, Codex, Cursor) works on this desk through Ellipix\'s tools. It can add notes and do steps; deciding stays with you.',
  ha_komut:'Connect your agent', ha_nasil:['Press Connect next to your agent.', 'Look at what will be written, then say Yes.', 'Restart your agent; it now sees Ellipix\'s tools.'], ha_cikti:'Your agent can read your plan and do its steps.', ha_takil:'No Connect button: turn on the agent bridge in the desktop app components.',
  hr_bas:'Radar profile', hr_alt:'How Radar scans for you: language, how often, which areas. Your sources come with your folder.', hr_yok:'No Radar profile yet. Bring in your work folder, or save one here.',
  hr_dil:'Language', hr_siklik:'How often', hr_saat:'Time', hr_kota:'Radar care', hr_beyin:'Thinking', hr_ilgi:'Interests', hr_ilgiEk:'Add your own, comma separated (e.g. family law, night photography)', hr_kaynak:'Sources', hr_kaydet:'Save', hr_tamam:'Radar profile saved.',
  sk_gunluk:'daily', sk_2gunde1:'every 2 days', sk_haftalik:'weekly', sk_elle:'by hand', sk_kapali:'off', kt_koru:'Quick', kt_normal:'Balanced', kt_bol:'Best', bm_otomatik:'automatic (local model if on)', bm_bulut:'cloud (not wired yet)', bm_yerel:'local',
  kopyala:'Copy', h_kisi:'Only the person at this computer can do this. Reload the page once.'
},
tr:{ b_hesap:'Hesap', n_hesap:'<b>Hesabın ve verin.</b> Ellipix hesabınla gir, çalışma klasörünü ya da yedeğini getir, ajanını bağla, Radar\'ın senin için nasıl çalışacağını seç.',
  h_ozet:'Hesabım', h_klasor:'Çalışma klasörü', h_yedek:'Yedek', h_ajan:'Ajan', h_radar:'Radar profili',
  hb_bas:'Ellipix hesabınla gir', hb_alt:'Hesabın, geçiş anahtarın, rolün ve üyeliğin Ellipix hesabında durur. Bu bilgisayar yalnız gösterir; verin burada kalır.',
  hb_gir:'Giriş yap', hb_kod:'Giriş sayfasındaki kod', hb_ac:'Giriş sayfasını aç', hb_bekle:'Onayın bekleniyor…',
  hb_nasil:['Giriş yap\'a bas: bir Ellipix sayfası açılır.', 'Orada geçiş anahtarınla gir (parmak izi, yüz ya da telefon).', 'Koddaki harflerin buradakiyle aynı olduğuna bak, Onayla\'ya bas.'], hb_cikti:'Adın, rolün ve üyeliğin burada görünür.', hb_takil:'Sayfa açılmadıysa "Giriş sayfasını aç"a bas.',
  hb_rol:'Rol', hb_uyelik:'Üyelik', hb_suresiz:'süresiz', hb_bitis:d=>`${d} tarihine kadar`, hb_yok:'yok: bu bilgisayarda ücretsiz', hb_salt:'salt okunur (plan bitti)',
  hb_yenile:'Yenile', hb_kes:'Bu bilgisayardan çıkış yap', hb_kesSor:'Bu bilgisayar hesabından çıksın mı? Verin burada kalır.', hb_panel:'Yönetici panelini aç', hb_son:'güncellendi',
  hb_arkadas:'Arkadaşını davet et (%20 indirim)', hb_red:'Giriş reddedildi.', hb_sure:'Kodun süresi doldu; yeniden Giriş yap\'a bas.', hb_bagli:'Giriş yapıldı.',
  r_founder:'Yönetici', r_member:'Üye',
  plan_trial:'Deneme', plan_platform:'Platform', plan_personal:'Kişisel', plan_founder:'Kurucu üye', plan_gift:'Hediye üyelik',
  hf_bas:'Çalışma klasörünü getir', hf_alt:'İşlerinin durduğu klasörü seç. Masa işlerin her zaman gelir: projeler, adımlar, notlar, kararlar. Başka ne kopyalansın istiyorsan işaretle. Klasörün yalnız okunur, hiç değişmez.',
  hf_ne:'Ne gelsin', hf_pano:'Masa işleri: projeler, adımlar, notlar, kararlar (her zaman)', hf_radar:'Radar: profil, kaynaklar, bulgular, takip edilen konular', hf_notlar:'Notlar: Bilgi Merkezi, dersler, kurallar, defterler, belgeler', hf_raporlar:'Eski raporlar',
  hk_bas:'Eski bir klasörü projeye bağla', hk_alt:'Klasör yerinde kalır: hiçbir şey kopyalanmaz, dizinlenmez. Proje yolunu tutar ve gerektiğinde ondan bir dosya okur.', hk_proje:'Proje', hk_yol:'Eski klasör', hk_bagla:'Salt okunur kaynak olarak bağla', hk_tamam:'Bağlandı. Ajan buradan yalnız iş gerektirince bir dosya okur (source_read aracı, her okuma değişiklik defterinde); hassas projenin klasörünü yalnız bu bilgisayardaki model okur.', hk_bagli:'Bağlı klasörler', hk_kaldir:'Bağı kaldır', hk_kaldirildi:'Bağ kaldırıldı. Klasörün kendisine dokunulmadı.', hk_projeYok:'Önce bir proje aç.',
  hf_yol:'Klasör', hf_aktar:'İçe aktar', hf_suruyor:'Klasörün okunuyor…', hf_once:'Bu masada şu an olan önce kenara taşınır (hiçbir şey silinmez).',
  hf_son:'Son aktarma', hf_degismedi:'Klasörün değişmedi (SHA-256 önce ve sonra karşılaştırıldı).', hf_degisti:n=>`Aktarma sırasında başka bir program ${n} dosyaya yazdı. En son hali için bir kez daha çalıştır.`,
  hf_turetilmis:'Canlı görünümler (rutinler, konular, Radar seçkisi) bu bilgisayarda açık olan masadan geldi.', hf_turetilmisYok:'Canlı görünümler alınamadı; bu bilgisayardaki masa açıkken dolar.',
  hf_atlanan:'Atlananlar (klasörün dışında)', hf_yedekYol:'Ya da yedekten geri yükle', hf_dosya:'dosya',
  say_projeler:'Projeler', say_adimlar:'Adımlar', say_notlar:'Notlar', say_kararlar:'Kararlar', say_karar_izi:'Karar izi', say_karar_defteri:'Karar defterleri', say_radar_raporlari:'Radar raporları', say_radar_bulgulari:'Radar bulguları', say_takip_konulari:'Takip edilen konular', say_radar_profili:'Radar profili', say_radar_kaynaklari:'Radar kaynakları', say_bilgi_merkezi:'Bilgi kayıtları', say_bilgi_bolumleri:'Bilgi bölümleri', say_icerik:'İçerik', say_dersler:'Dersler', say_kurallar:'Kurallar', say_zanaat:'Zanaat notları', say_rutinler:'Rutinler', say_telegram_tercihleri:'Telegram tercihleri', say_degisiklik_defteri:'Değişiklik defteri',
  hy_bas:'Yedekle', hy_alt:'Bütün verin ve ayarların tek dosyada. Sırlar (giriş, ajan anahtarları) dışarıda kalır. USB belleğe ya da bulut sürücüne koy.', hy_sifre:'Şifre (isteğe bağlı, dosyayı şifreler)', hy_al:'Yedeği indir', hy_sifreYok:'Bu kurulumda şifreleme yok.',
  hy_geri:'Yedekten geri yükle', hy_geriAlt:'Yeni bilgisayara mı geçtin? Yedek dosyanı seç. Burada şu an olan önce kenara taşınır.', hy_dosya:'Yedek dosyası', hy_geriYukle:'Geri yükle', hy_tamam:n=>`Geri yüklendi: ${n} dosya.`,
  hy_eksik:(n,ad)=>`Bu yedeğe sığmayan ${n} büyük dosya: ${ad}. Veri klasörünün dışına taşırsan sonraki yedek hepsini alır.`,
  hy_oto:'Günlük yedekler (son 7)', hy_otoYok:'Henüz günlük yedek yok. Ellipix açıkken günde bir kez kendiliğinden alınır (örnek alanda alınmaz).', hy_klasor:'Klasör',
  ha_bas:'Ajanını bağla', ha_alt:'Kendi ajanın (Claude Code, Codex, Cursor) bu masada Ellipix araçlarıyla çalışır. Not ekler, adım yapar; karar her zaman sende kalır.',
  ha_komut:'Ajanını bağla', ha_nasil:['Ajanının yanındaki Bağla düğmesine bas.', 'Ne yazılacağına bak, Evet de.', 'Ajanını yeniden başlat; artık Ellipix araçlarını görür.'], ha_cikti:'Ajanın planını okur ve adımlarını yapar.', ha_takil:'Bağla düğmesi yok: masaüstü uygulamasının bileşenlerinden ajan köprüsünü aç.',
  hr_bas:'Radar profili', hr_alt:'Radar senin için nasıl tarar: dil, sıklık, hangi alanlar. Kaynakların klasörünle gelir.', hr_yok:'Henüz Radar profili yok. Çalışma klasörünü getir ya da burada kaydet.',
  hr_dil:'Dil', hr_siklik:'Sıklık', hr_saat:'Saat', hr_kota:'Radar özeni', hr_beyin:'Düşünme', hr_ilgi:'İlgi alanları', hr_ilgiEk:'Kendi ilgini yaz, virgülle ayır (ör. aile hukuku, gece fotoğrafı)', hr_kaynak:'Kaynaklar', hr_kaydet:'Kaydet', hr_tamam:'Radar profili kaydedildi.',
  sk_gunluk:'her gün', sk_2gunde1:'2 günde bir', sk_haftalik:'haftalık', sk_elle:'elle', sk_kapali:'kapalı', kt_koru:'Hızlı', kt_normal:'Dengeli', kt_bol:'En iyisi', bm_otomatik:'otomatik (yerel model açıksa)', bm_bulut:'bulut (henüz bağlı değil)', bm_yerel:'yerel',
  kopyala:'Kopyala', h_kisi:'Bunu yalnız bilgisayarın başındaki kişi yapabilir. Sayfayı bir kez yenile.'
}});
(() => {
const yol = s => '/api/v2/account/' + s;
const arg = k => new URLSearchParams(location.search).get(k) || '';
let H = null, ek = {}, bekleZ = null;  // H: /hesap/ben (cloud link); extra: tab data
window.HESAP = () => H;
async function al(u){ const r = await fetch(u, {credentials:'same-origin'}); const j = await r.json().catch(()=>({})); if(!r.ok) throw new Error(j.hata || T('hata')); return j; }
let yerel = false;  // /hesap/ben answered: the local desk (in the cloud the server checks the role itself)
async function yukle(){ try{ H = await al(yol('ben')); yerel = true; }catch(_){ H = {insan:false, bulut:{bagli:false}}; } return H; }
const rehber = (adim, cikti, takil) => typeof rehberKutu==='function' ? rehberKutu({nasil:adim, cikti, zorluk:takil, yer:'-'}) : '';
const planAd = u => { const c = u && u.current; if(!c) return u && u.read_only ? T('hb_salt') : T('hb_yok');
  return (T('plan_'+c.plan) !== 'plan_'+c.plan ? T('plan_'+c.plan) : c.plan) + ' · ' + (c.ends_at ? T('hb_bitis', guzelTarih(c.ends_at)) : T('hb_suresiz')); };

async function bekle(){
  clearTimeout(bekleZ);
  try{
    const j = await post(yol('bulut/bekle'), {});
    if(j.durum === 'bekliyor'){ bekleZ = setTimeout(bekle, 2500); return; }
    if(j.durum === 'reddedildi') tost(T('hb_red'));
    if(j.durum === 'suresi_doldu') tost(T('hb_sure'));
    if(j.durum === 'bagli') tost(T('hb_bagli'));
    await yukle(); yonetimAyarla(); if(sekme === 'hesap') ciz();
  }catch(e){ tost(e.message); }
}

function ozetCiz(){
  const b = H.bulut || {};
  if(b.bagli && b.hesap){ const h = b.hesap, kur = h.rol === 'founder';
    return `<div class="panel" data-test="bulut-hesap"><div class="blok-bas"><span class="etiket">${T('h_ozet')}</span><span class="dugmeler" style="margin:0"><button class="dug ikinci kucuk" data-hb="yenile">${T('hb_yenile')}</button><button class="dug ikinci kucuk" data-hb="kes">${T('hb_kes')}</button></span></div>
      <div style="font-size:var(--t-6);font-weight:600">${esc(h.ad||'')}</div><div class="soluk" style="font-size:var(--t-3);font-family:var(--mono);overflow-wrap:anywhere">${esc(b.url)}</div>
      <dl class="ozet" style="margin-top:14px"><dt>${T('hb_rol')}</dt><dd><span class="cip kucuk durgun ${kur?'an-c':''}" data-test="rol">${T('r_'+(kur?'founder':'member'))}</span></dd>
      <dt>${T('hb_uyelik')}</dt><dd data-test="uyelik">${esc(planAd(b.uyelik))}</dd></dl>
      <p class="soluk" style="font-size:var(--t-2);margin:10px 0 0">${T('hb_son')} ${saatTarih(b.guncellendi)}</p>
      <div class="dugmeler">${kur ? `<a class="dug kucuk" href="${esc(b.url)}/v2#yonetim" target="_blank" rel="noopener">${T('hb_panel')}</a>` : ''}<a class="dug ikinci kucuk" href="${esc(b.url)}/davet-et" target="_blank" rel="noopener" data-test="arkadas-davet">${T('hb_arkadas')}</a></div></div>`; }
  const p = b.bekleyen;
  return `<div class="panel" style="max-width:640px"><div class="etiket kir" style="margin-bottom:8px">${T('hb_bas')}</div><p class="soluk" style="margin:0 0 14px">${T('hb_alt')}</p>
    ${p ? `<div data-test="bulut-bekleyen" style="margin-bottom:12px"><div class="etiket">${T('hb_kod')}</div><div style="font:600 var(--t-7)/1.3 var(--mono);letter-spacing:.12em">${esc(p.user_code)}</div>
      <p class="soluk" style="font-size:var(--t-3)">${T('hb_bekle')}</p><div class="dugmeler"><a class="dug ikinci kucuk" href="${esc(p.verification_uri_complete)}" target="_blank" rel="noopener" data-test="bulut-ac">${T('hb_ac')}</a></div></div>`
      : `<button class="dug" data-hb="baglan">${T('hb_gir')}</button>`}
    ${rehber(T('hb_nasil'), T('hb_cikti'), T('hb_takil'))}</div>`;
}
function sayimCiz(s){
  return `<div class="tablo"><table data-test="sayim"><tbody>${Object.entries(s||{}).map(([k,v])=>`<tr><th style="font-weight:500">${T('say_'+k)}</th><td style="text-align:right;font-family:var(--mono)" data-say="${esc(k)}">${esc(v)}</td></tr>`).join('')}</tbody></table></div>`;
}
function klasorCiz(){
  const v = ek.klasor || {}, s = v.son, oneri = (s && s.kok) || '';  // #427: only a folder the person picked before
  const son = s ? `<div class="panel" style="margin-top:16px" data-test="aktarma"><div class="blok-bas"><span class="etiket">${T('hf_son')} · ${saatTarih(s.zaman)}</span><span class="cip kucuk durgun">${esc(s.dosya)} ${T('hf_dosya')}</span></div>
      <div data-test="yol" style="font-family:var(--mono);font-size:var(--t-3);overflow-wrap:anywhere;margin-bottom:10px">${esc(s.kok)}</div>
      <div class="${s.kaynak_degismedi?'':'uyari-kutu'}" style="font-size:var(--t-4);margin-bottom:10px">${s.kaynak_degismedi ? '✓ ' + T('hf_degismedi') + ` <span class="soluk" style="font-family:var(--mono);font-size:var(--t-2);overflow-wrap:anywhere">${esc(String(s.kaynak_sha_sonra).slice(0,16))}</span>` : T('hf_degisti', (s.baskasi_yazdi||[]).length)}</div>
      <p class="soluk" style="font-size:var(--t-3);margin:0 0 12px">${T(s.turetilmis==='canli'?'hf_turetilmis':'hf_turetilmisYok')}</p>
      ${sayimCiz(s.sayim)}
      ${(s.atlanan||[]).length ? `<details style="margin-top:10px"><summary class="etiket" style="cursor:pointer">${T('hf_atlanan')} · ${s.atlanan.length}</summary><ul style="font-size:var(--t-3)">${s.atlanan.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}</div>` : '';
  return `<form class="panel" data-hform="klasor"><div class="etiket kir" style="margin-bottom:8px">${T('hf_bas')}</div><p class="soluk" style="margin:0 0 14px">${T('hf_alt')}</p>
      <label class="etiket" for="h-kok">${T('hf_yol')}</label><input id="h-kok" value="${esc(oneri)}" required style="font-family:var(--mono)">
      <fieldset style="border:0;padding:0;margin:12px 0 0" data-test="aktarma-secim"><legend class="etiket">${T('hf_ne')}</legend>
        <label style="display:block"><input type="checkbox" checked disabled> ${T('hf_pano')}</label>
        ${['radar','notlar','raporlar'].map(k => `<label style="display:block"><input type="checkbox" name="h-secim" value="${k}" id="h-sec-${k}"> ${T('hf_'+k)}</label>`).join('')}</fieldset>
      <p class="soluk" style="font-size:var(--t-3);margin:8px 0 0">${T('hf_once')}</p>
      <div class="dugmeler" style="justify-content:space-between"><button type="button" class="cip" data-altsekme="yedek">${T('hf_yedekYol')}</button><button class="dug kucuk" type="submit" id="h-aktar">${T('hf_aktar')}</button></div></form>` + kaynakCiz() + son;
}
// #427: an old folder linked to a project as a read-only source (not copied, not indexed, read when needed)
function kaynakCiz(){
  const L = ((typeof V !== 'undefined' && V && V.projeler) || []).filter(p => p && p.id);
  const bagli = L.flatMap(p => (p.kaynak_klasorler || []).filter(x => x && x.yol).map(x => [p, x]));
  return `<form class="panel" data-hform="kaynak" data-test="kaynak-bagla" style="margin-top:16px"><div class="etiket" style="margin-bottom:8px">${T('hk_bas')}</div><p class="soluk" style="margin:0 0 14px">${T('hk_alt')}</p>
      ${L.length ? `<label class="etiket" for="h-kproje">${T('hk_proje')}</label><select id="h-kproje">${L.map(p => `<option value="${esc(p.id)}">${esc(p.ad || p.id)}</option>`).join('')}</select>
      <label class="etiket" for="h-kyol">${T('hk_yol')}</label><input id="h-kyol" required style="font-family:var(--mono)">
      <div class="dugmeler"><button class="dug ikinci kucuk" type="submit">${T('hk_bagla')}</button></div>` : `<p class="soluk">${T('hk_projeYok')}</p>`}
      ${bagli.length ? `<div class="etiket" style="margin:16px 0 8px">${T('hk_bagli')}</div><ul data-test="kaynak-liste" style="margin:0;padding:0;list-style:none">${bagli.map(([p,x]) => `<li style="display:flex;gap:8px;align-items:center;justify-content:space-between;margin-bottom:6px"><span style="overflow-wrap:anywhere"><b>${esc(p.ad || p.id)}</b> · <span style="font-family:var(--mono)">${esc(x.yol)}</span></span><button type="button" class="cip" data-hb="kaynak-kaldir" data-proje="${esc(p.id)}" data-yol="${esc(x.yol)}">${T('hk_kaldir')}</button></li>`).join('')}</ul>` : ''}</form>`;
}
function yedekCiz(){
  const v = ek.yedek || {liste:[]};
  return `<div class="iki"><form class="panel" data-hform="yedekal"><div class="etiket kir" style="margin-bottom:8px">${T('hy_bas')}</div><p class="soluk" style="margin:0 0 14px">${T('hy_alt')}</p>
      ${v.sifreleme ? `<label class="etiket" for="h-ysifre">${T('hy_sifre')}</label><input id="h-ysifre" type="password" autocomplete="new-password">` : `<p class="soluk" style="font-size:var(--t-3)">${T('hy_sifreYok')}</p>`}
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" type="submit">${T('hy_al')}</button></div></form>
    <form class="panel" data-hform="yedekyukle"><div class="etiket" style="margin-bottom:8px">${T('hy_geri')}</div><p class="soluk" style="margin:0 0 14px">${T('hy_geriAlt')}</p>
      <label class="etiket" for="h-ydosya">${T('hy_dosya')}</label><input id="h-ydosya" type="file" accept=".ellipix" required style="width:100%;max-width:100%">
      <label class="etiket" for="h-ygsifre" style="display:block;margin-top:12px">${T('hy_sifre')}</label><input id="h-ygsifre" type="password" autocomplete="current-password">
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug ikinci kucuk" type="submit">${T('hy_geriYukle')}</button></div></form></div>
    <div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:10px">${T('hy_oto')} · ${v.liste.length}</div>
      ${v.liste.length ? `<div class="liste">${v.liste.map(b=>`<div class="satir iki"><div class="baslik" style="font-family:var(--mono);font-size:var(--t-3)">${esc(b.ad)}</div><span class="soluk" style="font-size:var(--t-3)">${saatTarih(b.zaman)} · ${Math.round(b.boyut/1024)} KB</span></div>${(b.disarida||[]).length ? `<div class="soluk" data-test="yedek-eksik" style="font-size:var(--t-3);padding:0 0 8px">${esc(T('hy_eksik', b.disarida.length, b.disarida.slice(0,3).map(y=>y.split('/').pop()).join(', ')))}</div>` : ''}`).join('')}</div>` : `<div class="bos">${T('hy_otoYok')}</div>`}
      <p data-test="yol" class="soluk" style="font-size:var(--t-2);margin:10px 0 0;font-family:var(--mono);overflow-wrap:anywhere">${T('hy_klasor')}: ${esc(v.klasor||'')}</p></div>`;
}
function ajanCiz(){
  return `<div class="panel"><div class="etiket kir" style="margin-bottom:8px">${T('ha_bas')}</div><p class="soluk" style="margin:0 0 12px">${T('ha_alt')}</p>
    ${window.baglantilarLink ? baglantilarLink() : ''}
    ${rehber(T('ha_nasil'), T('ha_cikti'), T('ha_takil'))}</div>`;
}
function radarCiz(){
  const v = ek.radar; if(!v) return '';
  const p = v.profil || {}, on = {siklik:'sk_', kota_modu:'kt_', beyin_modu:'bm_'};
  const lbl = (k, x) => k==='dil' ? (x==='tr' ? 'Türkçe' : 'English') : T(on[k]+x);
  const sec = (k, baslik, L) => `<label class="etiket" for="hr-${k}" style="display:block;margin:12px 0 6px">${T(baslik)}</label><select id="hr-${k}">${L.map(x=>`<option value="${x}" ${p[k]===x?'selected':''}>${esc(lbl(k, x))}</option>`).join('')}</select>`;
  return `<form class="panel" data-hform="radar" data-test="radar-profil"><div class="etiket kir" style="margin-bottom:8px">${T('hr_bas')}</div><p class="soluk" style="margin:0 0 6px">${T('hr_alt')}</p>
      ${v.var ? '' : `<div class="bos" style="margin:10px 0">${T('hr_yok')}</div>`}
      <div class="iki" style="gap:16px"><div>${sec('dil','hr_dil',v.secenek.dil)}${sec('siklik','hr_siklik',v.secenek.siklik)}
        <label class="etiket" for="hr-saat" style="display:block;margin:12px 0 6px">${T('hr_saat')}</label><input id="hr-saat" value="${esc(p.saat||'07:30')}" inputmode="numeric"></div>
      <div>${sec('kota_modu','hr_kota',v.secenek.kota_modu)}${sec('beyin_modu','hr_beyin',v.secenek.beyin_modu)}</div></div>
      <div class="etiket" style="margin:16px 0 8px">${T('hr_ilgi')}</div><div style="display:flex;flex-wrap:wrap;gap:8px">${v.ilgi_secenek.map(i=>`<label class="cip"><input type="checkbox" name="hr-ilgi" value="${esc(i)}" ${(p.ilgi||[]).includes(i)?'checked':''}> ${/^[a-z0-9_]+$/.test(i)&&T('ig_'+i)!=='ig_'+i?T('ig_'+i):esc(i)}</label>`).join('')}</div><input id="hr-ilgi-ek" aria-label="${T('hr_ilgiEk')}" placeholder="${T('hr_ilgiEk')}" style="margin-top:8px;width:100%">
      ${Object.keys(v.kaynaklar||{}).length ? `<div class="etiket" style="margin:16px 0 8px">${T('hr_kaynak')}</div><div style="display:flex;flex-wrap:wrap;gap:6px" data-test="kaynaklar">${Object.entries(v.kaynaklar).map(([k,n])=>`<span class="cip kucuk durgun">${esc(k.replace(/_/g,' '))} · ${n}</span>`).join('')}</div>` : ''}
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" type="submit">${T('hr_kaydet')}</button></div></form>`;
}
async function sekmeVeri(a){
  try{
    if(a==='klasor') ek.klasor = await al(yol('klasor'));
    if(a==='yedek') ek.yedek = await al(yol('yedek'));
    if(a==='radar') ek.radar = await al(yol('radar-profil'));
  }catch(e){ tost(e.message); }
}
function yonetimAyarla(){  // Admin only for the admin (the role comes from the cloud account); the server checks it on every endpoint too
  if(!yerel) return;
  const kur = H && H.bulut && H.bulut.bagli && (H.bulut.hesap||{}).rol === 'founder';
  if(!kur && BOLUM.yonetim){ BOLUM._yonetim = BOLUM.yonetim; delete BOLUM.yonetim; }
  if(kur && !BOLUM.yonetim && BOLUM._yonetim) BOLUM.yonetim = BOLUM._yonetim;
  if(typeof menuCiz==='function') menuCiz();
}

BOLUM.hesap = {
  alt: [['ozet','h_ozet'],['klasor','h_klasor'],['yedek','h_yedek'],['ajan','h_ajan'],['radar','h_radar']],
  async ciz(a){
    if(!H) await yukle();
    if(!H.insan) return bolumBas('hesap') + `<div><div class="uyari-kutu">${T('h_kisi')}</div></div>`;
    if(['klasor','yedek','radar'].includes(a) && !ek[a]) await sekmeVeri(a);
    return bolumBas('hesap') + `<div>${({ozet:ozetCiz, klasor:klasorCiz, yedek:yedekCiz, ajan:ajanCiz, radar:radarCiz}[a] || ozetCiz)()}</div>`;
  },
  async tikla(e, t){
    try{
      if(t.dataset.hb==='baglan'){ const j = await post(yol('bulut/baglan'), {}); H.bulut = j; ciz(); if(j.bekleyen) window.open(j.bekleyen.verification_uri_complete, '_blank', 'noopener'); bekleZ = setTimeout(bekle, 2500); return; }
      if(t.dataset.hb==='yenile'){ H.bulut = await post(yol('bulut/yenile'), {}); yonetimAyarla(); return ciz(); }
      if(t.dataset.hb==='kaynak-kaldir'){ await post(yol('kaynak/kaldir'), {proje:t.dataset.proje, yol:t.dataset.yol}); tost(T('hk_kaldirildi')); if(typeof tazele==='function') await tazele(true); return ciz(); }
      if(t.dataset.hb==='kes'){ if(!confirm(T('hb_kesSor'))) return; H.bulut = await post(yol('bulut/kes'), {}); yonetimAyarla(); return ciz(); }
    }catch(err){ tost(err.message || T('hata')); }
  },
  async gonder(e){
    const f = e.target.dataset.hform, v = id => ($('#'+id)||{}).value || '';
    try{
      if(f==='klasor'){ const d = $('#h-aktar'); d.disabled = true; d.textContent = T('hf_suruyor');
        const secim = [...document.querySelectorAll('[name=h-secim]:checked')].map(x => x.value);
        try{ await post(yol('klasor'), {kok:v('h-kok'), secim}); delete ek.klasor; if(typeof tazele==='function') await tazele(true); }
        finally{ d.disabled = false; } return ciz(); }
      if(f==='kaynak'){ await post(yol('kaynak'), {proje:v('h-kproje'), yol:v('h-kyol')}); tost(T('hk_tamam')); if(typeof tazele==='function') await tazele(true); return ciz(); }
      if(f==='radar'){ await post(yol('radar-profil'), {dil:v('hr-dil'), siklik:v('hr-siklik'), saat:v('hr-saat'), kota_modu:v('hr-kota_modu'), beyin_modu:v('hr-beyin_modu'), ilgi:[...document.querySelectorAll('[name=hr-ilgi]:checked')].map(x=>x.value).concat(v('hr-ilgi-ek').split(',').map(x=>x.trim()).filter(Boolean))}); delete ek.radar; tost(T('hr_tamam')); return ciz(); }
      if(f==='yedekal'){ const r = await fetch(yol('yedek/al'), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({sifre:v('h-ysifre')})});
        if(!r.ok){ const j = await r.json().catch(()=>({})); throw new Error(j.hata || T('hata')); }
        const ad = ((r.headers.get('Content-Disposition')||'').match(/filename="([^"]+)"/)||[])[1] || 'ellipix.ellipix', u = URL.createObjectURL(await r.blob());
        const a = document.createElement('a'); a.href = u; a.download = ad; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(u), 4000); return; }
      if(f==='yedekyukle'){ const dosya = $('#h-ydosya').files[0]; if(!dosya) return;
        const r = await fetch(yol('yedek/yukle'), {method:'POST', headers:{'Content-Type':'application/octet-stream', 'X-Rota-Sifre': v('h-ygsifre')}, body: dosya}), j = await r.json().catch(()=>({}));
        if(!r.ok) throw new Error(j.hata || T('hata')); tost(T('hy_tamam', j.dosya)); if(typeof tazele==='function') await tazele(true); delete ek.yedek; return ciz(); }
    }catch(err){ tost(err.message || T('hata')); }
  }
};
if(typeof SIRA!=='undefined' && !SIRA.includes('hesap')) SIRA.splice(Math.max(0, SIRA.indexOf('yonetim')), 0, 'hesap');
yukle().then(h => {
  yonetimAyarla();
  if(h.bulut && h.bulut.bekleyen) bekleZ = setTimeout(bekle, 1500);
  if(arg('hesap')) git('hesap', arg('hesap'));
});
})();
