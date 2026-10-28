/* Ellipix · Bağlantılar › Ajan masası (d1, d7, d10): the one executor gate on screen (pano_core.dispatch).
   Who runs the work (your own agent app, your API key, a model on this computer), the care setting, the sign-in way
   of each agent app with the honest line about plans, the verified version, the quota bar when the app reports it,
   a live session (chat, tool calls, approval cards with Allow / Deny, Stop) and the agent cards waiting to run.
   Ends: /api/v2/yurutucu*, approvals through /api/v2/onay (the same cards as Today). */
sozlukEkle({
tr:{ y_bas:'Ajan masası', y_ne:'İşi kim yapsın? Seçtiğin ajan çalışma klasöründe çalışır. Yazma, komut ve dışarı gönderme, o bağlantının izin ayarına göre çalışır; "önce sor" olanlar burada ve Bugün\'de onay kartı olarak çıkar.',
  y_ozen:'Özen', y_oz_hizli:'Hızlı', y_oz_dengeli:'Dengeli', y_oz_en_iyisi:'En iyisi',
  y_ozNe:{hizli:'En hızlı ve ucuz yol: önce model çağrısı, en ucuz sınıf. Cevap kısa tutulur.', dengeli:'Önce kendi tam ajanın (bilgisayarındaki uygulama), yoksa anahtarın. Cevap orta boy.', en_iyisi:'Önce en güçlü yol: kendi ajanın, sonra en güçlü modelin. Cevap uzun olabilir, daha çok harcayabilir.'},
  y_takilar:'Kim çalıştırabilir', y_t_cli:'Bilgisayarındaki ajan', y_t_api:'Kendi API anahtarın', y_t_yerel:'Bu bilgisayardaki model',
  y_hazir:'hazır', y_kullan:'Bunu kullan', y_secili:'seçili', y_otomatik:'Otomatik seçim',
  y_neden:{bagla:'Önce Ajanlar sekmesinden bağla: izin ayarları ve Ellipix araçları o bağlantıyla gelir.', kimlik:'Nasıl giriş yapacağını seç: API anahtarın ya da kendi girişin.', dis_ag:'Dış ağ bu kopyada kapalı. Ayarlar\'dan açınca çalışır.', izin_kapali:'Bu bağlantıya iş vermek kapalı.', test_hata:'Son bağlantı testi başarısız.', yok:'Bulunamadı.'},
  y_surum:v=>`sürüm ${v}`, y_dogru:'doğrulanmış sürüm', y_dogruDegil:v=>v?`doğrulanmadı (doğrulanan ${v})`:'henüz gerçek denemesi yapılmadı',
  y_kimlik:'Giriş', y_k_oturum:'Kendi girişim (uygulamanın kendi oturumu)', y_k_anahtar:ad=>`API anahtarı: ${ad}`, y_k_sec:'Seç',
  y_uyariAbonelik:'Bu oturum aboneliğinden ya da Anthropic\'in ek kullanımından (extra usage) düşebilir. Kesin izinli yol API anahtarıdır.',
  y_uyariYarim:'Cevap yarım kaldı: özen ayarının cevap sınırına geldi. Daha uzun cevap için Ayarlar › Özen bölümünden "En iyisi"ni seç.',
  y_uyariFiyat:'Bu modelin fiyatını bilmiyoruz; günlük harcama sınırın bu çağrıyı sayamadı. Ajanın fiyatını Bağlantılar bölümünde yazarsan sınır onu da sayar.',
  y_uyariSaltOkur:'Bu uygulama çalışırken soru soramıyor: bağlantının "iş yap" izni "izin ver" değilse yalnız okur, dosya yazmaz.',
  y_simdi:(ad,n)=>`Şu an işi ${ad} yapar · ${n}`,
  y_nd:{istek:'senin seçimin', secim:'senin seçimin', ilk_deneyim:'ilk açılıştaki cevabın', ozen_hizli:'özen: Hızlı', ozen_dengeli:'özen: Dengeli', ozen_en_iyisi:'özen: En iyisi', yedek:'özen seviyesinin seçtiği bağlantı hazır değil, hazır olan kullanılıyor', gizli:'gizli iş: yalnız bu bilgisayar'},
  y_tarifBas:'Henüz işi yapacak kimse yok', y_tarifNe:'Üç yoldan biri yeter:',
  y_tarif:{anahtar:'API anahtarını ekle (OpenRouter, Anthropic, OpenAI ya da uyumlu bir adres). Kesin izinli ve en kolay yol.', yerel:'Ollama ya da LM Studio kur, modeli ekle. Ücretsiz; verin bilgisayardan çıkmaz.', cli:'Claude Code, Codex ya da OpenCode kuruluysa Ajanlar sekmesinden bağla.', dis_ag:'Anahtarın var ama dış ağ kapalı. Ayarlar\'dan aç.', klasor:'Önce çalışma klasörünü seç (Dosyalar sekmesi).'},
  y_git:'Oraya git',
  y_kota:'Kullanım', y_kotaPencere:{five_hour:'5 saat', seven_day:'7 gün'}, y_kotaKul:y=>`%${y} kullanıldı`, y_kotaYok:'Bu uygulama kullanım oranını bildirmiyor.', y_kotaIlk:'İlk oturumdan sonra görünür.',
  y_sohbet:'Oturum', y_istem:'Ajana ne yaptıralım?', y_istemYer:'ör. Çalışma klasöründeki notlardan bir sayfalık özet yaz', y_baslat:'Başlat', y_gonder:'Gönder', y_durdur:'Durdur', y_yeni:'Yeni oturum',
  y_herkese:'Bu iş gizli değil (dışarıya gidebilir)', y_gizliNot:'İşaretlemezsen iş gizli sayılır ve yalnız bu bilgisayardaki modelde çalışır.',
  y_d:{basliyor:'Başlıyor…', calisiyor:'Çalışıyor…', onay_bekliyor:'Senin onayını bekliyor', hazir:'Cevap verdi, devam edebilirsin', bitti:'Bitti', durdu:'Durduruldu', hata:'Hata'},
  y_sen:'Sen', y_arac:'Araç', y_onayBas:a=>`${a} için izin istiyor`, y_onayla:'İzin ver', y_reddet:'Reddet', y_redNot:'Masada reddedildi.',
  y_izinKapali:a=>`${a}: bu bağlantıda kapalı, çalışmadı.`, y_onayEvet:'İzin verildi.', y_onayRed:'Reddedildi.',
  y_sonuc:'Bitti', y_teslim:d=>d==='birakildi'?'Kart sıraya geri döndü.':d==='yarim'?'Cevap yarım kaldığı için kart teslim edilmedi, sıraya döndü. Özen ayarını yükseltip yeniden yürüt.':'Kart teslim edildi; kabul senin.', y_basla:(m,v)=>`Başladı${m?' · '+m:''}${v?' · sürüm '+v:''}`,
  y_kartlar:'Sırada bekleyen ajan işleri', y_kartYok:'Sırada ajan işi yok.', y_yurut:'Masada yürüt', y_hata:'Olmadı', y_proje:ad=>`Proje: ${ad}`, y_projeKapat:'Bütün projeler', y_projeIsYok:'Bu projede sırada ajan işi yok.' },
en:{ y_bas:'Agent desk', y_ne:'Who does the work? The agent you choose works in your work folder. Writing, commands and sending outside follow that connection\'s permission settings; anything set to "ask first" shows up here and on Today as an approval card.',
  y_ozen:'Care', y_oz_hizli:'Fast', y_oz_dengeli:'Balanced', y_oz_en_iyisi:'Best',
  y_ozNe:{hizli:'The fastest, cheapest way: a model call first, the cheapest class. Answers stay short.', dengeli:'Your own full agent first (the app on this computer), else your key. Medium-length answers.', en_iyisi:'The strongest way first: your own agent, then your strongest model. Answers can be long and may cost more.'},
  y_takilar:'Who can run it', y_t_cli:'Agent app on this computer', y_t_api:'Your own API key', y_t_yerel:'Model on this computer',
  y_hazir:'ready', y_kullan:'Use this', y_secili:'chosen', y_otomatik:'Automatic choice',
  y_neden:{bagla:'Connect it first in the Agents tab: its permission settings and Ellipix tools come with that connection.', kimlik:'Choose how it signs in: your API key or your own sign-in.', dis_ag:'Outside network is off in this copy. It works once you turn it on in Settings.', izin_kapali:'Giving work to this connection is off.', test_hata:'The last connection test failed.', yok:'Not found.'},
  y_surum:v=>`version ${v}`, y_dogru:'verified version', y_dogruDegil:v=>v?`not verified (verified: ${v})`:'no live test run yet',
  y_kimlik:'Sign-in', y_k_oturum:'My own sign-in (the app\'s own session)', y_k_anahtar:ad=>`API key: ${ad}`, y_k_sec:'Choose',
  y_uyariAbonelik:'This session may count against your plan or Anthropic\'s extra usage. The certainly allowed way is an API key.',
  y_uyariYarim:'The answer is unfinished: it reached the answer limit of your care setting. For longer answers pick "Best" in Settings › Care.',
  y_uyariFiyat:'We do not know this model\'s price, so your daily spending limit could not count this call. Enter the agent\'s price in Connections and the limit counts it too.',
  y_uyariSaltOkur:'This app cannot ask questions while it runs: unless the connection\'s "do work" is "allow", it only reads and writes no file.',
  y_simdi:(ad,n)=>`${ad} does the work now · ${n}`,
  y_nd:{istek:'your choice', secim:'your choice', ilk_deneyim:'your first-run answer', ozen_hizli:'care: Fast', ozen_dengeli:'care: Balanced', ozen_en_iyisi:'care: Best', yedek:'the connection your care level picks is not ready, so a ready one runs it', gizli:'private work: this computer only'},
  y_tarifBas:'Nobody can do the work yet', y_tarifNe:'Any one of three ways is enough:',
  y_tarif:{anahtar:'Add your API key (OpenRouter, Anthropic, OpenAI or a compatible address). Certainly allowed, and the easiest way.', yerel:'Install Ollama or LM Studio and add the model. Free; your data stays on this computer.', cli:'If Claude Code, Codex or OpenCode is installed, connect it in the Agents tab.', dis_ag:'You have a key but outside network is off. Turn it on in Settings.', klasor:'Choose your work folder first (Files tab).'},
  y_git:'Go there',
  y_kota:'Usage', y_kotaPencere:{five_hour:'5 hours', seven_day:'7 days'}, y_kotaKul:y=>`${y}% used`, y_kotaYok:'This app does not report its usage share.', y_kotaIlk:'Shows after the first session.',
  y_sohbet:'Session', y_istem:'What should the agent do?', y_istemYer:'e.g. Write a one-page summary of the notes in my work folder', y_baslat:'Start', y_gonder:'Send', y_durdur:'Stop', y_yeni:'New session',
  y_herkese:'This work is not private (it may go outside)', y_gizliNot:'Unticked, the work counts as private and runs only on a model on this computer.',
  y_d:{basliyor:'Starting…', calisiyor:'Working…', onay_bekliyor:'Waiting for your approval', hazir:'Answered; you can go on', bitti:'Done', durdu:'Stopped', hata:'Error'},
  y_sen:'You', y_arac:'Tool', y_onayBas:a=>`asks permission for ${a}`, y_onayla:'Allow', y_reddet:'Deny', y_redNot:'Denied at the desk.',
  y_izinKapali:a=>`${a}: off for this connection, it did not run.`, y_onayEvet:'Allowed.', y_onayRed:'Denied.',
  y_sonuc:'Done', y_teslim:d=>d==='birakildi'?'The card went back to the queue.':d==='yarim'?'The answer was cut, so the card was not delivered; it is back in the queue. Raise the care setting and run it again.':'The card was delivered; accepting it is yours.', y_basla:(m,v)=>`Started${m?' · '+m:''}${v?' · version '+v:''}`,
  y_kartlar:'Agent work waiting in the queue', y_kartYok:'No agent work in the queue.', y_yurut:'Run on the desk', y_hata:'That did not work', y_proje:ad=>`Project: ${ad}`, y_projeKapat:'All projects', y_projeIsYok:'No agent work queued in this project.' }
});
(() => {
const Y = (k, ...x) => { const s = YEREL.yurutucu || {}, v = (s[A.dil] || {})[k] ?? (s.en || {})[k] ?? k; return typeof v === 'function' ? v(...x) : v; };
const YN = (k, a) => { const o = Y(k); return (o && typeof o === 'object' && o[a]) || a; };
let v = null, ot = null, oturum = '', mesaj = '', tik = null, gizliDegil = false;
const yenile = () => { if(sekme === 'baglantilar' && altSecili('baglantilar') === 'masa') ciz(); };
async function zarf(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(() => ({}));
  if(!j.ok){ const e = new Error((j.error || {}).message || Y('y_hata')); e.veri = (j.error || {}).data || {}; throw e; }
  return j.data;
}
async function yukle(){ try{ v = await zarf('/api/v2/yurutucu'); }catch(e){ v = null; mesaj = e.message; } yenile(); }
async function izle(){
  if(!oturum) return;
  try{ ot = await zarf('/api/v2/yurutucu/olaylar?oturum=' + encodeURIComponent(oturum) + '&sonra=0'); }catch(_){ clearInterval(tik); tik = null; }
  if(ot && ['bitti','durdu','hata','hazir'].includes(ot.durum) && tik){ clearInterval(tik); tik = null; yukle(); }
  yenile();
  const log = document.getElementById('y-log'); if(log) log.scrollTop = log.scrollHeight;
}
const izlemeyeBasla = () => { if(tik) clearInterval(tik); tik = setInterval(izle, 700); izle(); };
const turAd = t => Y(t.tur === 'cli' ? 'y_t_cli' : t.tur === 'yerel' ? 'y_t_yerel' : 'y_t_api');
function takiSatir(t){
  const secili = v.ayar.secim === t.id, kul = t.hazir ? `<button class="dug kucuk ${secili?'':'ikinci'}" data-yrsec="${esc(t.id)}" ${secili?'disabled':''}>${Y(secili?'y_secili':'y_kullan')}</button>` : '';
  let ek = '';
  if(t.tur === 'cli'){
    ek += `<div class="soluk" style="font-size:var(--t-3);margin-top:4px">${esc(Y('y_surum', t.surum))} · <span class="cip kucuk durgun ${t.dogrulanmis?'an-c':'sari-c'}">${esc(t.dogrulanmis ? Y('y_dogru') : Y('y_dogruDegil', t.dogrulanmis_surum))}</span></div>`;
    if(t.cli !== 'opencode'){
      const anahtarlar = (v.anahtarlar || {})[t.cli] || [];
      const sec = (v.ayar.kimlik || {})[t.cli] || '';
      ek += `<label class="etiket" style="display:block;margin:8px 0 4px" for="y-k-${t.cli}">${Y('y_kimlik')}</label><select id="y-k-${t.cli}" data-yrkimlik="${t.cli}"><option value="">${Y('y_k_sec')}</option>${anahtarlar.map(a=>`<option value="${esc(a.id)}" ${(sec===a.id || (!sec && t.kimlik_ajan===a.id))?'selected':''}>${esc(Y('y_k_anahtar', a.ad))}</option>`).join('')}<option value="oturum" ${sec==='oturum'?'selected':''}>${Y('y_k_oturum')}</option></select>`;
      if(t.uyari === 'abonelik') ek += `<p class="soluk" style="font-size:var(--t-3);margin:6px 0 0" data-yruyari>${Y('y_uyariAbonelik')}</p>`;
    }
    const k = (v.kota || {})[t.cli];
    ek += `<div style="margin-top:8px"><div class="etiket" style="margin-bottom:4px">${Y('y_kota')}</div>${k && (k.pencereler||[]).length ? k.pencereler.map(p => `<div style="display:flex;gap:8px;align-items:center;font-size:var(--t-3);margin:2px 0"><span style="min-width:56px">${esc(YN('y_kotaPencere', p.id))}</span><span role="meter" aria-valuenow="${p.yuzde}" aria-valuemin="0" aria-valuemax="100" aria-label="${esc(YN('y_kotaPencere', p.id))}" style="flex:1;height:6px;background:var(--cizgi);border-radius:3px;overflow:hidden"><span style="display:block;height:100%;width:${Math.min(100, p.yuzde)}%;background:${p.yuzde>=80?'var(--kir)':'var(--an)'}"></span></span><span class="soluk">${esc(Y('y_kotaKul', Math.round(p.yuzde)))}</span></div>`).join('') : `<span class="soluk" style="font-size:var(--t-3)">${Y(t.cli === 'claude_code' ? 'y_kotaIlk' : 'y_kotaYok')}</span>`}</div>`;
  }
  const durum = t.hazir ? `<span class="cip kucuk durgun an-c" style="white-space:nowrap">${Y('y_hazir')}</span>` : `<span class="soluk" style="font-size:var(--t-3)">${esc(YN('y_neden', t.neden))}</span>`;
  return `<div class="satir" style="display:block" data-yrtaki="${esc(t.id)}"><div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><div><div class="baslik">${esc(t.ad)}${t.model?` <span class="soluk">· ${esc(t.model)}</span>`:''}</div><div class="soluk" style="font-size:var(--t-3)">${esc(turAd(t))}</div></div><div style="display:flex;gap:8px;align-items:center">${durum}${kul}</div></div>${ek}</div>`;
}
function tarif(L){
  return `<div class="panel" style="margin-top:12px" data-yrtarif><div class="baslik">${Y('y_tarifBas')}</div><p class="soluk" style="margin:4px 0 8px">${Y('y_tarifNe')}</p><ol style="margin:0;padding-left:20px">${(L||[]).map(x => `<li style="margin:4px 0">${esc(YN('y_tarif', x.yol))} ${x.yer?`<button class="metin-dug" data-git="${esc(x.yer.split('/')[0])}" ${x.yer.includes('/') ? `data-altgit="${esc(x.yer.split('/')[1])}"` : ''}>${Y('y_git')}</button>`:''}</li>`).join('')}</ol></div>`;
}
function olay(e){
  const m = s => `<div style="margin:6px 0;white-space:pre-wrap">${s}</div>`;
  switch(e.tur){
    case 'kisi': return m(`<b>${Y('y_sen')}:</b> ${esc(e.metin)}`);
    case 'basla': return m(`<span class="soluk">${esc(Y('y_basla', e.model, e.surum))}</span>`);
    case 'metin': return m(esc(e.metin));
    case 'arac': return m(`<span class="cip kucuk durgun">${Y('y_arac')}</span> <code>${esc(e.ad)}</code> <span class="soluk">${esc(e.ozet)}</span>`);
    case 'arac_sonuc': return m(`<span class="soluk" style="font-size:var(--t-3)">${e.hata?'✗':'✓'} ${esc(e.ozet).slice(0, 300)}</span>`);
    case 'onay': return m(`<span class="cip kucuk durgun sari-c">${esc(Y('y_onayBas', e.arac))}</span> <span class="soluk">${esc(e.ozet)}</span>`);
    case 'onay_sonuc': return m(`<span class="soluk">${Y(e.karar === 'evet' ? 'y_onayEvet' : 'y_onayRed')}</span>`);
    case 'izin': return e.karar === 'kapali' ? m(`<span class="soluk">${esc(Y('y_izinKapali', e.arac))}</span>`) : '';
    case 'uyari': return m(`<span class="soluk">${Y(e.kod === 'abonelik' ? 'y_uyariAbonelik' : e.kod === 'yarim' ? 'y_uyariYarim' : e.kod === 'fiyat_bilinmiyor' ? 'y_uyariFiyat' : 'y_uyariSaltOkur')}</span>`);
    case 'sonuc': return m(`<span class="cip kucuk durgun ${e.hata?'kir-c':'an-c'}">${Y(e.hata?'y_hata':'y_sonuc')}</span>${e.hata && e.metin ? ' ' + esc(e.metin) : ''}`);
    case 'hata': return m(`<span class="cip kucuk durgun kir-c">${Y('y_hata')}</span> ${esc(e.metin)}`);
    case 'teslim': return m(`<b>${esc(Y('y_teslim', e.durum))}</b>`);
    default: return '';
  }
}
function oturumPanel(){
  const calisiyor = ot && ['basliyor','calisiyor','onay_bekliyor'].includes(ot.durum), devam = ot && ot.durum === 'hazir' && ot.cli === 'claude_code';
  const onaylar = (ot && ot.onaylar || []).map(c => `<div class="satir" style="display:block" data-yronay="${esc(c.id)}"><div class="baslik">${esc(c.baslik)}</div><div class="dugmeler" style="justify-content:flex-start;margin-top:6px"><button class="dug kucuk" data-yrkarar="onayla" data-id="${esc(c.id)}">${Y('y_onayla')}</button><button class="dug kucuk ikinci" data-yrkarar="reddet" data-id="${esc(c.id)}">${Y('y_reddet')}</button></div></div>`).join('');
  const log = ot ? `<div id="y-log" aria-live="polite" style="max-height:420px;overflow:auto;border:1px solid var(--cizgi);padding:10px 12px;margin:10px 0;font-size:var(--t-4)">${(ot.olaylar||[]).map(olay).join('')}</div>` : '';
  const kutu = !ot || devam || !calisiyor ? `<label class="etiket" for="y-istem" style="display:block;margin:10px 0 6px">${Y('y_istem')}</label><textarea id="y-istem" rows="3" style="width:100%;box-sizing:border-box" placeholder="${esc(Y('y_istemYer'))}"></textarea>
    ${devam ? '' : `<label style="display:flex;gap:8px;align-items:center;margin-top:6px;font-size:var(--t-3)"><input type="checkbox" id="y-herkese" ${gizliDegil?'checked':''}> ${Y('y_herkese')}</label><p class="soluk" style="font-size:var(--t-3);margin:4px 0 0">${Y('y_gizliNot')}</p>`}` : '';
  const dug = `<div class="dugmeler" style="justify-content:flex-end">${calisiyor ? `<button class="dug kucuk ikinci" data-yrdurdur>${Y('y_durdur')}</button>` : ''}${devam ? `<button class="dug kucuk ikinci" data-yryeni>${Y('y_yeni')}</button><button class="dug kucuk" data-yrgonder>${Y('y_gonder')}</button>` : ''}${!calisiyor && !devam ? (ot ? `<button class="dug kucuk ikinci" data-yryeni>${Y('y_yeni')}</button>` : '') + `<button class="dug kucuk" data-yrbaslat>${Y('y_baslat')}</button>` : ''}</div>`;
  return `<div class="panel" style="margin-top:16px" data-yroturum><div style="display:flex;justify-content:space-between;align-items:center"><div class="etiket">${Y('y_sohbet')}</div>${ot ? `<span class="cip kucuk durgun" data-yrdurum="${esc(ot.durum)}">${esc(YN('y_d', ot.durum))}</span>` : ''}</div>${log}${onaylar ? `<div class="liste">${onaylar}</div>` : ''}${kutu}${dug}</div>`;
}
window.yurutucuCiz = () => {
  if(!v) return `<div class="panel"><p class="soluk">${esc(mesaj || '…')}</p></div>`;
  const s = v.secilen || {}, sec = (v.takilar || []).find(t => t.id === s.id);
  const ozen = `<div style="display:flex;gap:6px;flex-wrap:wrap;margin:6px 0" role="group" aria-label="${esc(Y('y_ozen'))}">${['hizli','dengeli','en_iyisi'].map(o => `<button class="dug kucuk ${v.ozen===o?'':'ikinci'}" aria-pressed="${v.ozen===o}" data-yrozen="${o}">${Y('y_oz_'+o)}</button>`).join('')}</div><p class="soluk" style="font-size:var(--t-3);margin:0">${esc(YN('y_ozNe', v.ozen))}</p>`;
  const simdi = sec ? `<p style="margin:12px 0 0" data-yrsimdi><b>${esc(Y('y_simdi', sec.ad, YN('y_nd', s.neden)))}</b>${v.ayar.secim ? ` · <button class="dug kucuk ikinci" data-yrsec="">${Y('y_otomatik')}</button>` : ''}</p>` : tarif(s.tarif || []);
  // T17: opened from a project (its page or the Assistant panel) = the same desk, that project's work, its name on top
  const pj = window.masaProje ? (V.projeler || []).find(p => p.id === window.masaProje) : null;
  const pAd = id => ((V.projeler || []).find(p => p.id === id) || {}).ad || '';
  const isler = pj ? (v.kartlar || []).filter(k => k.proje === pj.id) : (v.kartlar || []);
  const projeBas = pj ? `<div class="dugmeler" data-yrproje style="margin:0 0 var(--b-3)"><span class="cip kucuk durgun an-c">${esc(Y('y_proje', pj.ad))}</span><button class="cip kucuk" data-yrprojekapat>${Y('y_projeKapat')}</button></div>` : '';
  const kartlar = `<div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:8px">${Y('y_kartlar')}</div>${isler.length ? `<div class="liste">${isler.map(k => `<div class="satir" style="display:flex;justify-content:space-between;gap:8px;align-items:center"><span>${esc(k.baslik)}${!pj && pAd(k.proje) ? ` <span class="soluk">· ${esc(pAd(k.proje))}</span>` : ''}</span><button class="dug kucuk" data-yrkart="${esc(k.id)}" ${sec?'':'disabled'}>${Y('y_yurut')}</button></div>`).join('')}</div>` : `<p class="soluk" style="margin:0">${Y(pj ? 'y_projeIsYok' : 'y_kartYok')}</p>`}</div>`;
  return `${projeBas}<div class="panel" data-yrmasa><div class="etiket" style="margin-bottom:6px">${Y('y_bas')}</div><p class="soluk" style="margin:0 0 10px">${Y('y_ne')}</p><div class="etiket">${Y('y_ozen')}</div>${ozen}${simdi}</div>
    <div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:8px">${Y('y_takilar')}</div><div class="liste">${(v.takilar||[]).map(takiSatir).join('') || `<p class="soluk">${Y('y_neden').yok}</p>`}</div></div>
    ${oturumPanel()}${kartlar}${mesaj ? `<p class="soluk" role="status" style="margin-top:8px">${esc(mesaj)}</p>` : ''}`;
};
window.yurutucuYukle = () => { if(!v && !mesaj) yukle(); };  // sonra() runs after every draw: load once, actions refresh
window.yurutucuTikla = async (e, t) => {
  const d = t.dataset || {};
  const ayar = async b => { try{ v = await zarf('/api/v2/yurutucu/ayar', b); mesaj = ''; }catch(err){ mesaj = err.message; } yenile(); return true; };
  if(d.yrprojekapat !== undefined){ window.masaProje = ''; yenile(); return true; }
  if(d.yrozen) return ayar({ozen: d.yrozen});
  if(d.yrsec !== undefined) return ayar({secim: d.yrsec});
  const baslat = async (yol, govde) => { t.disabled = true; mesaj = '';
    try{ const r = await zarf(yol, govde); oturum = r.oturum; ot = null; izlemeyeBasla(); }
    catch(err){ mesaj = err.message; if((err.veri || {}).tarif && v) v.secilen = {id:'', tarif: err.veri.tarif}; yenile(); } return true; };
  if(d.yrbaslat !== undefined){ const i = $('#y-istem'), s = i ? i.value.trim() : ''; if(!s){ if(i) i.focus(); return true; } gizliDegil = !!($('#y-herkese') || {}).checked; return baslat('/api/v2/yurutucu/baslat', {istem: s, etiket: gizliDegil ? 'public' : 'private'}); }
  if(d.yrkart) return baslat('/api/v2/yurutucu/kart', {work_id: d.yrkart});
  if(d.yrgonder !== undefined){ const i = $('#y-istem'), s = i ? i.value.trim() : ''; if(!s) return true; t.disabled = true; try{ await zarf('/api/v2/yurutucu/gonder', {oturum, metin: s}); izlemeyeBasla(); }catch(err){ mesaj = err.message; yenile(); } return true; }
  if(d.yrdurdur !== undefined){ t.disabled = true; try{ await zarf('/api/v2/yurutucu/durdur', {oturum}); }catch(err){ mesaj = err.message; } izlemeyeBasla(); return true; }
  if(d.yryeni !== undefined){ if(ot && ot.durum === 'hazir'){ try{ await zarf('/api/v2/yurutucu/durdur', {oturum}); }catch(_){} } oturum = ''; ot = null; yenile(); return true; }
  if(d.yrkarar){ t.disabled = true; try{ await post('/api/v2/onay', d.yrkarar === 'onayla' ? {id: d.id, karar: 'onayla'} : {id: d.id, karar: 'reddet', not: Y('y_redNot')}); }catch(err){ mesaj = err.message; } izle(); return true; }
  return false;
};
window.yurutucuDegisti = async e => {
  const t = e.target; if(!t || !t.dataset || !t.dataset.yrkimlik) return false;
  try{ v = await zarf('/api/v2/yurutucu/ayar', {kimlik: {[t.dataset.yrkimlik]: t.value}}); mesaj = ''; }catch(err){ mesaj = err.message; }
  yenile(); return true;
};
})();
