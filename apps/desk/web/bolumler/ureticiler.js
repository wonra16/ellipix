/* Ellipix · PRODUCERS (#500): who makes the image, the video, the voice. A tab of Connections. Each slot lists who fills
   it, in order, with the last result; an empty slot offers what can be connected, one click away. The agent only asks
   for the slot; a broken producer hands the request to the next, and the recipe card is the last resort. */
sozlukEkle({
tr:{ b_ureticiler:'Üreticiler', n_ureticiler:'Görseli, videoyu, sesi kim üretsin? Sen seçersin. Ajan yalnız "görsel lazım" der, işi seçtiğin üretici yapar, dosya işin içine gelir.',
  ur_y:{gorsel:'Görsel', video:'Video', ses:'Ses', muzik:'Müzik', '3d':'3D'},
  ur_hazir:'Hazır', ur_yok:'Üretici yok', ur_oneri:'Bağlı olandan önerdim',
  ur_bosNe:'Burada henüz kimse üretmiyor. Bir iş bunu isteyince ajan önce sana bunu bağlamanı söyler; bağlamazsan elle yapman için bir tarif yazar.',
  ur_bosArac:'Buna uygun hazır bir hizmet henüz yok. Kendi aracın varsa Ajanlar sekmesinden getir, burada önerilir. Yoksa ajan elle yapman için bir tarif yazar.',
  ur_sira:'Sıradaki yedek: biri bozulursa iş kendiliğinden sonrakine geçer.',
  ur_bagla:'Bağla', ur_baglaBas:'Şunlardan birini bağla', ur_ekleBas:'Başka bir üretici ekle', ur_kendiBas:'Kendi araçlarından', ur_koy:'Buna koy',
  ur_ucretli:'Hesabından ücretlendirilir', ur_yerel:'Bu bilgisayarda, ücretsiz', ur_adres:'Adresi', ur_model:'Model adı', ur_modelNe:'Hizmetin kendi sayfasında yazar.', ur_anahtar:'Anahtarın',
  ur_anahtarNe:'Hizmetin sitesinde hesabına gir, "API keys" bölümünden bir anahtar oluştur, buraya yapıştır. Yalnız bu bilgisayarın şifre kasasında durur.',
  ur_paraBas:'Para sınırı (isteğe bağlı)', ur_paraNe:'Boş bırakırsan her ücretli iş önce Bugün\'de senin onayını ister.', ur_tavan:'Bir ayda en çok (₺)', ur_birim:'Bir iş kaç ₺', ur_birimGerek:'Sınır koyacaksan bir işin kaç ₺ olduğunu da yaz; bilinmeyen bedelde iş durur.',
  ur_dene:'Dene', ur_deneNe:'Küçük bir görsel üretir. Ücretli hizmette hesabından düşer.', ur_deneIstem:'Beyaz masada duran kırmızı bir elma', ur_deniyor:'Üretiyor…', ur_vazgec:'Vazgeç', ur_yukari:'Yukarı al', ur_asagi:'Aşağı al', ur_kaldir:'Çıkar',
  ur_son:{bitti:'Son iş tamam', hata:'Son iş olmadı', calisiyor:'Çalışıyor'}, ur_olmadi:'Olmadı. Anahtarını ya da adresini kontrol et, hizmet açık mı bak.', ur_reddetti:'Hizmet bu isteği reddetti.', ur_bugun:'Bu iş senin onayını bekliyor: Bugün sayfasına bak.', ur_cikti:'Son çıktı', ur_dosyaVar:'Dosya hazır',
  ur_tarBas:'Anahtarın yoksa: Gemini\'yi kendi hesabınla kullan', ur_tarAd:'Gemini, kendi hesabınla', ur_tarNe:'API anahtarı gerekmez. Ajan kendi tarayıcı alanında Gemini\'yi açar, görseli senin hesabının hakkıyla üretir, dosyayı işin içine indirir. Bunun için tarayıcısı olan bir ajan gerekir.',
  ur_tarRisk:['Hesaba sen girersin. Ajan şifreni görmez, sormaz.','Ajan senin hesabında iş yapar. Sitenin kuralları bunu kısıtlayabilir; hesabın sınırlanırsa sorumluluk sende.','Hakkın bitince ajan durur ve sana sorar. Ödeme yapmaz, yeni hesap açmaz.','İzin yalnız bu site için. İstediğin an Çıkar ile kapatırsın.'],
  ur_tarOnay:'Bunları okudum, kabul ediyorum', ur_tarAc:'Aç',
  ur_kiyas:'Yan yana dene', ur_kiyasNe:'Aynı isteği ilk iki üreticiye gönderir, sonuçlara bakıp seçersin. Ücretli hizmette hesabından düşer.', ur_kiyasIstem:'Ne üretilsin?', ur_kiyasUret:'Üret', ur_sec:'Bunu seç', ur_secildi:'Seçimin kaydedildi. Bundan sonra önce bu üretir.' },
en:{ b_ureticiler:'Producers', n_ureticiler:'Who makes the image, the video, the voice? You choose. The agent only says "I need an image"; the producer you chose makes it and the file comes into the job.',
  ur_y:{gorsel:'Image', video:'Video', ses:'Voice', muzik:'Music', '3d':'3D'},
  ur_hazir:'Ready', ur_yok:'No producer', ur_oneri:'Suggested from what is connected',
  ur_bosNe:'Nobody makes this here yet. When a job needs it, the agent first asks you to connect one; if you do not, it writes a recipe for you to make it by hand.',
  ur_bosArac:'No ready service fits this yet. If you have your own tool, bring it in the Agents tab and it is suggested here. If not, the agent writes a recipe for you to make it by hand.',
  ur_sira:'In order: if one breaks, the job moves on to the next by itself.',
  ur_bagla:'Connect', ur_baglaBas:'Connect one of these', ur_ekleBas:'Add another producer', ur_kendiBas:'From your own tools', ur_koy:'Use for this',
  ur_ucretli:'Billed to your account', ur_yerel:'On this computer, free', ur_adres:'Address', ur_model:'Model name', ur_modelNe:'The service\'s own page shows it.', ur_anahtar:'Your key',
  ur_anahtarNe:'Sign in on the service\'s site, create a key under "API keys" and paste it here. It stays only in this computer\'s password store.',
  ur_paraBas:'Money limit (optional)', ur_paraNe:'Left empty, every paid job first asks your yes on Today.', ur_tavan:'At most in a month (₺)', ur_birim:'Price of one job (₺)', ur_birimGerek:'With a limit, also give the price of one job; a job of unknown price stops.',
  ur_dene:'Try', ur_deneNe:'Makes one small picture. A paid service bills your account.', ur_deneIstem:'A red apple on a white table', ur_deniyor:'Making…', ur_vazgec:'Cancel', ur_yukari:'Move up', ur_asagi:'Move down', ur_kaldir:'Remove',
  ur_son:{bitti:'Last job done', hata:'Last job failed', calisiyor:'Running'}, ur_olmadi:'That did not work. Check your key or address, and that the service is up.', ur_reddetti:'The service refused this request.', ur_bugun:'This job waits for your yes: see Today.', ur_cikti:'Last result', ur_dosyaVar:'File ready',
  ur_tarBas:'No key? Use Gemini with your own account', ur_tarAd:'Gemini, your own account', ur_tarNe:'No API key needed. The agent opens Gemini in its own browser area, makes the picture on your account\'s allowance and downloads the file into the job. This needs an agent that has a browser.',
  ur_tarRisk:['You sign in yourself. The agent never sees or asks for your password.','The agent works on your account. The site\'s rules may limit this; if your account is limited, that is on you.','When your allowance runs out the agent stops and asks you. It never pays or opens a new account.','This yes is for this site only. Close it any time with Remove.'],
  ur_tarOnay:'I have read this and accept it', ur_tarAc:'Open',
  ur_kiyas:'Try side by side', ur_kiyasNe:'Sends the same request to the first two producers; you look and pick. A paid service bills your account.', ur_kiyasIstem:'What should be made?', ur_kiyasUret:'Make', ur_sec:'Pick this', ur_secildi:'Your pick is saved. From now on this one goes first.' }
});
SEKME_EV.ureticiler = 'baglantilar';
SEKME_EK.baglantilar = [[1, 'ureticiler', 'b_ureticiler']];
(() => {
let D = null, acik = '', mesaj = {}, deniyor = '', riskOk = {}, K = null;
const tarayiciMi = u => u.id.startsWith('tarayici:');
const resim = {};
async function al(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(() => ({}));
  if(!j.ok){ const e = new Error(window.humanError((j.error || {}).message || '')); e.kod = (j.error || {}).code; e.alan = (j.error || {}).field; throw e; }
  return j.data;
}
const yenile = () => { if(sekme === 'ureticiler') ciz(); };
const kurus = v => { const x = String(v || '').trim().replace(/\./g, '').replace(',', '.'); return x === '' ? null : Math.round(parseFloat(x) * 100); };
const v = id => (document.getElementById(id) || {}).value || '';
async function resimAl(jid){
  if(!jid || jid in resim) return;
  resim[jid] = '';
  try{ resim[jid] = (await al('/api/v2/producers/preview?id=' + encodeURIComponent(jid))).resim || ''; yenile(); }catch(_){}
}
async function yukle(){
  try{ D = await al('/api/v2/producers'); }catch(_){ D = {yuvalar:[]}; }
  yenile();
  D.yuvalar.forEach(y => y.ureticiler.forEach(u => { if(u.son.dosya_var) resimAl(u.son.id); }));
}
const anahtari = u => u.id + '|' + (u.arac || '');
function ureticiSatir(y, u, i, n){
  const k = anahtari(u), S = T('ur_son') || {}, j = u.son || {}, img = j.id && resim[j.id];
  const durum = deniyor === k ? T('ur_deniyor') : mesaj[k] || (j.durum ? (j.red ? T('ur_reddetti') : S[j.durum] || '') : '');
  const dug = (d, ad, kapali) => `<button class="dug ikinci kucuk" data-ur="${d}" data-yuva="${y.id}" data-sira="${i}"${kapali ? ' disabled' : ''}>${esc(ad)}</button>`;
  return `<div class="satir" data-uretici="${esc(k)}" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">
    ${n > 1 ? `<span class="soluk" style="min-width:1.2em">${i + 1}</span>` : ''}
    ${img ? `<img src="${esc(img)}" alt="${esc(T('ur_cikti'))}" data-urresim style="width:56px;height:56px;object-fit:cover;border-radius:8px">` : ''}
    <div style="flex:1 1 180px;min-width:0"><div class="baslik">${esc(tarayiciMi(u) ? T('ur_tarAd') : u.ad)}${u.arac ? ` <span class="soluk">· ${esc(u.arac)}</span>` : ''}</div>
      <div class="soluk" role="status" style="font-size:var(--t-3)">${esc(durum)}${j.dosya_var && !img ? ' · ' + esc(T('ur_dosyaVar')) : ''}${placeButton(durum)}</div>
      <div data-effectof="${esc(k)}">${window.effectHtml ? effectHtml(k) : ''}</div></div>
    <div class="dugmeler" style="margin:0">${tarayiciMi(u) ? '' : dug('dene', T('ur_dene'), deniyor === k)}${n > 1 ? dug('yukari', T('ur_yukari'), i === 0) + dug('asagi', T('ur_asagi'), i === n - 1) : ''}${dug('kaldir', T('ur_kaldir'))}</div></div>`;
}
function form(y, b){
  const i = 'ur-' + y.id + '-' + b.katalog;
  const alan = (id, et, tip, ek = '', not = '') => `<label class="etiket" for="${i}-${id}" style="display:block;margin:8px 0 2px">${esc(et)}</label><input id="${i}-${id}" type="${tip}" ${tip === 'password' ? 'autocomplete="off"' : ''} ${ek} style="width:100%;box-sizing:border-box">${not ? `<div class="soluk" style="font-size:var(--t-3);margin-top:2px">${esc(not)}</div>` : ''}`;
  const anahtarGerek = b.ucretli && !b.yerel;
  return `<div data-urform="${esc(b.katalog)}" style="margin-top:8px">
    ${b.uc_ister || b.yerel ? alan('u', T('ur_adres'), 'url', `value="${b.yerel ? 'http://127.0.0.1:8188' : ''}"`) : ''}
    ${b.model_ister ? alan('m', T('ur_model'), 'text', '', T('ur_modelNe')) : ''}
    ${anahtarGerek ? alan('k', T('ur_anahtar'), 'password', '', T('ur_anahtarNe')) : ''}
    ${anahtarGerek ? `<details style="margin-top:8px"><summary>${esc(T('ur_paraBas'))}</summary><p class="soluk" style="font-size:var(--t-3);margin:4px 0">${esc(T('ur_paraNe'))}</p>${alan('t', T('ur_tavan'), 'text', 'inputmode="decimal"')}${alan('b', T('ur_birim'), 'text', 'inputmode="decimal"')}</details>` : ''}
    <div class="dugmeler" style="margin-top:8px"><button class="dug kucuk" data-ur="bagla" data-yuva="${y.id}" data-katalog="${esc(b.katalog)}">${esc(T('ur_bagla'))}</button><button class="dug ikinci kucuk" data-ur="vazgec">${esc(T('ur_vazgec'))}</button></div>
    <div class="soluk" role="status" style="font-size:var(--t-3)">${esc(mesaj[i] || '')}</div></div>`;
}
/* #502: closed until the person reads the risk and says yes, one site at a time */
function tarayiciKapi(y){
  return (y.tarayici || []).filter(t => !t.acik).map(t => `<details data-urtarayici="${esc(t.site)}" style="margin-top:12px"${riskOk[t.site] ? ' open' : ''}><summary>${esc(T('ur_tarBas'))}</summary>
    <p class="soluk" style="font-size:var(--t-3);margin:6px 0">${esc(T('ur_tarNe'))}</p>
    <ul style="font-size:var(--t-3);margin:0 0 8px;padding-left:18px">${(T('ur_tarRisk') || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul>
    <label style="display:flex;gap:6px;align-items:center;font-size:var(--t-3)"><input type="checkbox" data-ur="tarOnay" data-site="${esc(t.site)}"${riskOk[t.site] ? ' checked' : ''}>${esc(T('ur_tarOnay'))}</label>
    <div class="dugmeler" style="margin-top:8px"><button class="dug kucuk" data-ur="tarAc" data-site="${esc(t.site)}"${riskOk[t.site] ? '' : ' disabled'}>${esc(T('ur_tarAc'))}</button></div></details>`).join('');
}
/* side by side: the same request to the first two, the person's pick goes first and stays on record */
const kiyasUyeler = y => y.ureticiler.filter(u => !tarayiciMi(u)).slice(0, 2);
function kiyasKutu(y){
  if(kiyasUyeler(y).length < 2) return '';
  if(!K || K.yuva !== y.id) return `<div class="dugmeler" style="margin-top:8px"><button class="dug ikinci kucuk" data-ur="kiyasAc" data-yuva="${y.id}">${esc(T('ur_kiyas'))}</button></div>`;
  if(K.bitti) return `<p class="soluk" role="status" style="font-size:var(--t-3);margin:8px 0 0">${esc(T('ur_secildi'))}</p>`;
  return `<div data-urkiyas style="margin-top:8px"><label class="etiket" for="ur-kiyas" style="display:block;margin-bottom:2px">${esc(T('ur_kiyasIstem'))}</label>
    <input id="ur-kiyas" type="text" value="${esc(K.istem)}" style="width:100%;box-sizing:border-box"><p class="soluk" style="font-size:var(--t-3);margin:4px 0">${esc(T('ur_kiyasNe'))}</p>
    <div class="dugmeler"><button class="dug kucuk" data-ur="kiyasUret" data-yuva="${y.id}"${K.calisiyor ? ' disabled' : ''}>${esc(K.calisiyor ? T('ur_deniyor') : T('ur_kiyasUret'))}</button><button class="dug ikinci kucuk" data-ur="kiyasKapa">${esc(T('ur_vazgec'))}</button></div>
    ${K.sonuc.length ? `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:10px">${K.sonuc.map((r, i) => `<div data-urkiyassonuc>${r.resim ? `<img src="${esc(r.resim)}" alt="${esc(r.u.ad)}" style="width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px">` : `<p class="soluk" style="font-size:var(--t-3)">${esc(r.mesaj || T('ur_olmadi'))}</p>`}<div class="baslik" style="margin:4px 0">${esc(r.u.ad)}</div>${r.resim ? `<button class="dug kucuk" data-ur="kiyasSec" data-yuva="${y.id}" data-sira="${i}">${esc(T('ur_sec'))}</button>` : ''}</div>`).join('')}</div>` : ''}</div>`;
}
function yuvaKart(y){
  const n = y.ureticiler.length, bos = !n, Y = T('ur_y') || {};
  const durum = bos ? `<span class="cip kucuk sari-c">${esc(T('ur_yok'))}</span>` : `<span class="cip kucuk an-c">${esc(T('ur_hazir'))}</span>${y.secili ? '' : ` <span class="cip kucuk durgun">${esc(T('ur_oneri'))}</span>`}`;
  const sec = y.bagla.filter(b => !y.ureticiler.some(u => u.id === 'mcp_' + b.katalog));
  const dug = b => { const on = acik === y.id + '|' + b.katalog;
    return `<button class="cip" data-ur="ac" data-yuva="${y.id}" data-katalog="${esc(b.katalog)}" aria-expanded="${on}" title="${esc(T(b.yerel ? 'ur_yerel' : b.ucretli ? 'ur_ucretli' : 'ur_yerel'))}">${esc(b.ad)}</button>`; };
  const acikB = sec.find(b => acik === y.id + '|' + b.katalog);
  const kendi = y.kendi.filter(k => !y.ureticiler.some(u => u.id === k.id && u.arac === k.arac));
  return `<section class="panel" data-yuva-kart="${y.id}" style="margin-top:12px">
    <h2 style="margin:0 0 4px;font-size:var(--t-2);display:flex;gap:8px;align-items:center;flex-wrap:wrap">${esc(Y[y.id] || y.id)} ${durum}</h2>
    ${bos ? `<p class="soluk" style="font-size:var(--t-3);margin:0 0 8px">${esc(T(y.bagla.length || y.kendi.length ? 'ur_bosNe' : 'ur_bosArac'))}</p>` : `<div class="liste">${y.ureticiler.map((u, i) => ureticiSatir(y, u, i, n)).join('')}</div>${n > 1 ? `<p class="soluk" style="font-size:var(--t-3);margin:6px 0 0">${esc(T('ur_sira'))}</p>` : ''}${kiyasKutu(y)}`}
    ${sec.length ? `<div class="etiket" style="margin:10px 0 4px">${esc(T(bos ? 'ur_baglaBas' : 'ur_ekleBas'))}</div><div style="display:flex;gap:6px;flex-wrap:wrap">${sec.map(dug).join('')}</div>` : ''}
    ${acikB ? form(y, acikB) : ''}
    ${tarayiciKapi(y)}
    ${kendi.length ? `<div class="etiket" style="margin:10px 0 4px">${esc(T('ur_kendiBas'))}</div>${kendi.map(k => `<div class="satir" style="display:flex;gap:8px;align-items:center"><div style="flex:1;min-width:0">${esc(k.ad)} <span class="soluk">· ${esc(k.arac)}</span></div><button class="dug ikinci kucuk" data-ur="koy" data-yuva="${y.id}" data-id="${esc(k.id)}" data-arac="${esc(k.arac)}">${esc(T('ur_koy'))}</button></div>`).join('')}` : ''}
  </section>`;
}
function ciz_(){
  if(!D) return `<p class="soluk">…</p>`;
  return D.yuvalar.map(yuvaKart).join('');
}
const sira = y => y.ureticiler.map(u => u.arac ? {id:u.id, arac:u.arac} : {id:u.id});
async function uret(u, prompt){
  let j = await al('/api/v2/producers/try', {id:u.id, prompt, ...(u.arac ? {arac:u.arac} : {})});
  for(let i = 0; j.durum === 'calisiyor' && i < 120; i++){ await new Promise(z => setTimeout(z, 2000)); j = await al('/api/v2/uretim/durum?id=' + encodeURIComponent(j.id)); }
  return j;
}
const uretHata = e => e.kod === 'PENDING' ? T('ur_bugun') : T('ur_olmadi');
async function dene(u){
  const k = anahtari(u); deniyor = k; delete mesaj[k]; yenile();
  try{
    const j = await uret(u, T('ur_deneIstem'));
    if(j.red) mesaj[k] = T('ur_reddetti'); else if(j.durum === 'hata') mesaj[k] = T('ur_olmadi');
  }catch(e){ mesaj[k] = uretHata(e); }
  deniyor = ''; await yukle();
}
async function kiyasla(y){
  K.istem = v('ur-kiyas').trim() || K.istem; K.calisiyor = true; K.sonuc = []; yenile();
  K.sonuc = await Promise.all(kiyasUyeler(y).map(async u => {
    try{
      const j = await uret(u, K.istem);
      if(j.red) return {u, mesaj:T('ur_reddetti')};
      if(j.durum !== 'bitti') return {u};
      return {u, resim:(await al('/api/v2/producers/preview?id=' + encodeURIComponent(j.id))).resim || ''};
    }catch(e){ return {u, mesaj:uretHata(e)}; }
  }));
  K.calisiyor = false; yenile();
}
BOLUM.ureticiler = {
  ciz(){ return bolumBas('ureticiler') + sayfaGovde(ciz_()); },
  sonra(){ if(!D){ yukle(); if(window.effectsLoad) effectsLoad(); } },
  degisti(e){ const t = e.target; if(t.dataset.ur === 'tarOnay'){ riskOk[t.dataset.site] = t.checked; yenile(); } },
  async tikla(e, t){
    const a = t.dataset.ur; if(!a) return;
    const y = D && D.yuvalar.find(x => x.id === t.dataset.yuva);
    if(a === 'ac'){ const k = y.id + '|' + t.dataset.katalog; acik = acik === k ? '' : k; return yenile(); }
    if(a === 'vazgec'){ acik = ''; return yenile(); }
    if(a === 'dene') return dene(y.ureticiler[+t.dataset.sira]);
    if(a === 'tarAc' || (a === 'kaldir' && tarayiciMi(y.ureticiler[+t.dataset.sira]))){
      const site = t.dataset.site || y.ureticiler[+t.dataset.sira].id.split(':')[1];
      t.disabled = true;
      try{ D = await al('/api/v2/producers/browser-session', a === 'tarAc' ? {site, acik:true, risk_okundu:true} : {site, acik:false}); delete riskOk[site]; }catch(err){ tost(err.message); }
      return yenile();
    }
    if(a === 'kiyasAc'){ K = {yuva:y.id, istem:T('ur_deneIstem'), sonuc:[]}; return yenile(); }
    if(a === 'kiyasKapa'){ K = null; return yenile(); }
    if(a === 'kiyasUret') return kiyasla(y);
    if(a === 'kiyasSec'){
      const r = K.sonuc[+t.dataset.sira], rakip = K.sonuc.filter(x => x !== r).map(x => x.u.ad);
      t.disabled = true;
      try{ D = await al('/api/v2/producers/pick', {yuva:y.id, id:r.u.id, ...(r.u.arac ? {arac:r.u.arac} : {}), rakip}); K = {yuva:y.id, bitti:true}; }catch(err){ tost(err.message); }
      return yenile();
    }
    if(a === 'bagla'){
      const b = y.bagla.find(x => x.katalog === t.dataset.katalog), i = 'ur-' + y.id + '-' + b.katalog;
      const tavan = kurus(v(i + '-t')), birim = kurus(v(i + '-b'));
      if(tavan != null && birim == null){ mesaj[i] = T('ur_birimGerek'); return yenile(); }
      const govde = {katalog:b.katalog, yuva:y.id, ...(v(i + '-u') ? {uc:v(i + '-u').trim()} : {}), ...(v(i + '-m') ? {model:v(i + '-m').trim()} : {}), ...(v(i + '-k') ? {anahtar:v(i + '-k').trim()} : {}), ...(tavan != null ? {tavan_kurus:tavan, birim_kurus:birim} : {})};
      t.disabled = true;
      try{ D = await al('/api/v2/producers/connect', govde); acik = ''; delete mesaj[i]; }
      catch(err){ mesaj[i] = err.message; }
      return yenile();
    }
    let yeni = sira(y);
    const s = +t.dataset.sira;
    if(a === 'koy') yeni = [...yeni, {id:t.dataset.id, arac:t.dataset.arac}];
    if(a === 'kaldir') yeni.splice(s, 1);
    if(a === 'yukari') yeni.splice(s - 1, 0, yeni.splice(s, 1)[0]);
    if(a === 'asagi') yeni.splice(s + 1, 0, yeni.splice(s, 1)[0]);
    t.disabled = true;
    try{ D = await al('/api/v2/producers/slot', {yuva:y.id, sira:yeni}); }catch(err){ tost(err.message); }
    yenile();
  }
};
})();
