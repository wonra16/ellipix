/* Ellipix · SETTINGS › SCANS AND AGENTS (#296): who runs which scan, API keys, free models.
   One place: Radar's "Who runs which scan" moved here. For every scan a choice: the agent on this computer
   (the one Connect your agent found), a local model (only when it answers), a cloud API (with your own key). With no choice
   the suggested one runs (server: apps/radar/session.py scan_agents). The key is never kept on the page: it goes to the server once,
   is written to the operating system's key vault (pano_core/ajanlar.py), and the box empties at once. */
sozlukEkle({
en:{ sd_ayTarama:'Scans and agents', ta_kimBas:'Who does which scan?', ta_kimAlt:'Your agent or model works with your own subscription or key; no AI cost from us. If a choice is missing, the recommended one runs.',
  ta_is:{gece:'Night scan of public sources', hizli:'Quick scan (a topic or link you leave)', oturum:'Reading with your own session (X)', derin:'Deep research', icerik:'Content idea card'},
  ta_bagliDegil:'not connected', ta_onerilen:'recommended', ta_radar:'Radar on this computer (free, ranks by rules)', ta_ne:a=>`Radar collects open sources (GitHub, news, RSS) and ranks them by your topics' rules, for free, on this computer. The smart summary and score use ${a}.`, ta_neYok:'nothing yet: pick an agent or model below', ta_son:(t,n,y)=>`Last real scan: ${t} · ${n} collected · ${y} new finds`, ta_sonYok:'No scan has run yet.', ta_kaynak:'These options come from what you connected: add a key below or press “Use it” on a local model, and they appear here.', ta_grBurada:'Agents on this computer', ta_grYerel:'Local model', ta_grBulut:'Cloud API (your own key)',
  ta_kapali:'Radar is not running on this desk, so these cannot be changed here; the recommended choices are shown.', ta_kaydedildi:'Saved.',
  ta_yerelBulundu:a=>`${a} answers on this computer.`, ta_yerelEkle:'Use it', ta_yerelYok:'No local model app answers right now (Ollama or LM Studio).',
  ta_anahtarBas:'API keys', ta_anahtarAlt:'Keys stay only on this device, in the system key store (Windows Credential Manager). They are never written to the data folder, logs or the cloud. This box empties after saving.',
  ta_var:'key saved', ta_yok:'no key', ta_kaydet:'Save', ta_dene:'Test', ta_adres:'Base URL', ta_adresYer:'https://…/v1',
  ta_ok:'Works.', ta_e0:'No answer at that address (the app is closed or there is no internet).', ta_e401:'The key was not accepted. Check that you copied all of it.',
  ta_e404:'The address looks wrong (it usually ends in /v1).', ta_e429:'Quota or rate limit reached; try again later.', ta_eDiger:'Did not work: ',
  ta_ucBas:'Scan with free models (your own accounts)', ta_ucAlt:'FreeLLMAPI (MIT) runs on your own computer with your own provider keys and gives one OpenAI-compatible address. Ellipix only talks to that address; it never runs on our servers or with our keys.',
  ta_ucNot1:'Some free tiers may use your data for training. Check each provider\'s terms.', ta_ucNot2:'Free quotas run out; the gateway then switches to another model, and quality may differ.',
  ta_ucNasil:'How to install', ta_ucAdim:['Download the Windows installer from the project\'s Releases page on GitHub (or run it with Docker).','Open http://localhost:3001 and add your own provider keys on the Keys page.','Copy the unified key (freellmapi-…) from the top of the Keys page, paste it below and press Connect.'],
  ta_webBas:'The whole web', ta_webAlt:'A connected agent researches a question with its own tools. Without one, Radar searches the whole web through a SearXNG of yours: run docker run -d -p 8080:8080 searxng/searxng, turn on the json format in its settings, and write its address here.', ta_webAdres:'SearXNG address', ta_arBas:'Sources behind a sign-in (Agent Reach)', ta_arAlt:'Reads X, Reddit and TikTok with your own session on this computer: pip install git+https://github.com/Panniantong/Agent-Reach, then agent-reach login twitter.', ta_arVar:'Installed on this computer.', ta_arYok:'Not installed on this computer yet.', ta_okBas:'Pages that need a sign-in', ta_okAlt:'When on, Radar opens pages that need a sign-in (Instagram, X, TikTok…) on this computer with your own browser session, read only. Your session never leaves this computer and never reaches us or the cloud. No posts, likes, follows or messages; human speed; personal data is filtered out; LinkedIn is never opened. One click turns it off.', ta_okTarayici:'Browser',
  ta_ucKur:'Set up on this computer', ta_ucKuruluyor:'Setting up… (the first time it downloads the app)',
  ta_ucCalisiyor:a=>`Running at ${a}. Add your own provider keys on its Keys page, then paste the unified key below.`, ta_ucSayfa:'Open its page',
  ta_ucBasliyor:'Started. Press the button again shortly.', ta_ucElle:'Docker is not available here, so the installer is the way: download it from the official Releases page and run it.',
  ta_ucIndir:'Open the Releases page', ta_ucOlmadi:'Setup did not work: ',
  ta_ucKesif:'New free models', ta_ucKesifAlt:'From the AI makers’ own public model lists: their own free tiers. The gateway moves to the next one when a quota runs out.',
  ta_ucYeniSay:n=>`${n} new since the last look`, ta_ucIlk:'First look: this list is the starting point; next time new ones are marked.', ta_ucYeni:'new', ta_ucHicYok:'No list could be read right now.',
  ta_ucAnahtar:'Unified key', ta_baglan:'Connect', ta_bagli:'Connected', ta_dogru:'✓ Checked', ta_dogrulanmadi:'⚠ Not checked: use at your own risk' },
tr:{ sd_ayTarama:'Tarama ve ajanlar', ta_kimBas:'Taramaları kim yapsın?', ta_kimAlt:'Ajanın ya da modelin senin aboneliğinle ya da kendi anahtarınla çalışır; bizden yapay zekâ ücreti yok. Seçim yoksa önerilen çalışır.',
  ta_is:{gece:'Açık kaynakların gece taraması', hizli:'Hızlı tarama (bıraktığın konu ya da link)', oturum:'Kendi oturumunla okuma (X)', derin:'Derin araştırma', icerik:'İçerik fikri kartı'},
  ta_bagliDegil:'bağlı değil', ta_onerilen:'önerilen', ta_radar:'Bu bilgisayarda Radar (ücretsiz, kurallarla sıralar)', ta_ne:a=>`Radar açık kaynakları (GitHub, haber, RSS) bu bilgisayarda ücretsiz toplar ve konularının kurallarıyla sıralar. Akıllı özet ve puan için ${a} kullanılır.`, ta_neYok:'henüz yok: aşağıdan bir ajan ya da model seç', ta_son:(t,n,y)=>`Son gerçek tarama: ${t} · ${n} toplandı · ${y} yeni bulgu`, ta_sonYok:'Henüz tarama olmadı.', ta_kaynak:'Buradaki seçenekler bağladıklarından gelir: aşağıya anahtar ekle ya da yerel modelde “Kullan”a bas, burada görünür.', ta_grBurada:'Bu bilgisayardaki ajanlar', ta_grYerel:'Yerel model', ta_grBulut:'Bulut API (kendi anahtarın)',
  ta_kapali:'Radar bu masada çalışmıyor, bu yüzden buradan değiştirilemez; önerilen seçimler gösteriliyor.', ta_kaydedildi:'Kaydedildi.',
  ta_yerelBulundu:a=>`${a} bu bilgisayarda cevap veriyor.`, ta_yerelEkle:'Kullan', ta_yerelYok:'Şu an cevap veren yerel model uygulaması yok (Ollama ya da LM Studio).',
  ta_anahtarBas:'API anahtarları', ta_anahtarAlt:'Anahtarlar yalnız bu cihazda, sistemin anahtar kasasında (Windows Kimlik Bilgisi Yöneticisi) durur. Veri klasörüne, kayıtlara ya da buluta hiç yazılmaz. Kaydedince kutu boşalır.',
  ta_var:'anahtar kayıtlı', ta_yok:'anahtar yok', ta_kaydet:'Kaydet', ta_dene:'Dene', ta_adres:'Adres', ta_adresYer:'https://…/v1',
  ta_ok:'Çalışıyor.', ta_e0:'Bu adresten cevap gelmedi (uygulama kapalı ya da internet yok).', ta_e401:'Anahtar kabul edilmedi. Tamamını kopyaladığından emin ol.',
  ta_e404:'Adres yanlış görünüyor (genelde /v1 ile biter).', ta_e429:'Kota ya da hız sınırı doldu; biraz sonra yeniden dene.', ta_eDiger:'Olmadı: ',
  ta_ucBas:'Ücretsiz modellerle tara (kendi hesaplarınla)', ta_ucAlt:'FreeLLMAPI (MIT) senin bilgisayarında, senin sağlayıcı anahtarlarınla çalışır ve tek bir OpenAI uyumlu adres verir. Ellipix yalnız o adresle konuşur; bizim sunucumuzda ya da bizim anahtarlarımızla asla çalışmaz.',
  ta_ucNot1:'Bazı ücretsiz katmanlar verini model eğitiminde kullanabilir. Her sağlayıcının koşullarına bak.', ta_ucNot2:'Ücretsiz kotalar biter; o zaman ağ geçidi başka bir modele geçer ve kalite değişebilir.',
  ta_ucNasil:'Nasıl kurulur', ta_ucAdim:['Projenin GitHub’daki Releases sayfasından Windows kurulum dosyasını indir (ya da Docker ile çalıştır).','http://localhost:3001 adresini aç, Keys sayfasında kendi sağlayıcı anahtarlarını ekle.','Keys sayfasının üstündeki birleşik anahtarı (freellmapi-…) kopyala, aşağıya yapıştır ve Bağlan’a bas.'],
  ta_webBas:'Tüm web', ta_webAlt:'Bağlı ajanın bir soruyu kendi araçlarıyla araştırır. Ajan yoksa Radar tüm webde senin SearXNG’inle arar: docker run -d -p 8080:8080 searxng/searxng çalıştır, ayarında json biçimini aç, adresini buraya yaz.', ta_webAdres:'SearXNG adresi', ta_arBas:'Giriş isteyen kaynaklar (Agent Reach)', ta_arAlt:'X, Reddit ve TikTok’u bu bilgisayarda kendi oturumunla okur: pip install git+https://github.com/Panniantong/Agent-Reach, sonra agent-reach login twitter.', ta_arVar:'Bu bilgisayarda kurulu.', ta_arYok:'Bu bilgisayarda henüz kurulu değil.', ta_okBas:'Giriş isteyen sayfalar', ta_okAlt:'Açarsan Radar, giriş isteyen sayfaları (Instagram, X, TikTok…) bu bilgisayarda kendi tarayıcı oturumunla, yalnız okuyarak açar. Oturum bilgin bu bilgisayardan çıkmaz, bize ya da buluta gelmez. Gönderi, beğeni, takip, mesaj yok; insan hızında; kişisel veriler süzülür; LinkedIn hiç açılmaz. Tek tıkla kapatırsın.', ta_okTarayici:'Tarayıcı',
  ta_ucKur:'Bu bilgisayara kur', ta_ucKuruluyor:'Kuruluyor… (ilk seferde uygulamayı indirir)',
  ta_ucCalisiyor:a=>`${a} adresinde çalışıyor. Keys sayfasında kendi sağlayıcı anahtarlarını ekle, sonra birleşik anahtarı aşağıya yapıştır.`, ta_ucSayfa:'Sayfasını aç',
  ta_ucBasliyor:'Başlatıldı. Az sonra düğmeye yeniden bas.', ta_ucElle:'Burada Docker yok, bu yüzden kurulum dosyasıyla kurulur: resmi Releases sayfasından indir ve çalıştır.',
  ta_ucIndir:'Releases sayfasını aç', ta_ucOlmadi:'Kurulum olmadı: ',
  ta_ucKesif:'Yeni ücretsiz modeller', ta_ucKesifAlt:'Yapay zekâ üreticilerinin kendi herkese açık model listelerinden: kendi ücretsiz katmanları. Bir kota bitince ağ geçidi sıradakine geçer.',
  ta_ucYeniSay:n=>`Son bakıştan beri ${n} yeni`, ta_ucIlk:'İlk bakış: bu liste başlangıç; bir dahaki sefere yeniler işaretlenir.', ta_ucYeni:'yeni', ta_ucHicYok:'Şu an hiçbir liste okunamadı.',
  ta_ucAnahtar:'Birleşik anahtar', ta_baglan:'Bağlan', ta_bagli:'Bağlı', ta_dogru:'✓ Doğrulandı', ta_dogrulanmadi:'⚠ Doğrulanmadı: kendi riskinle kullan' }
});
(() => {
const ISLER = ['gece','hizli','oturum','derin','icerik'];
const ONERI = {gece:'ellipix', hizli:'ellipix', oturum:'claude', derin:'claude', icerik:'claude'};  // = session.SCAN_AGENTS
const YALNIZ = ['gece','hizli'];  // where Radar works alone
const AJAN_AD = {claude:'Claude Code', 'claude-desktop':'Claude Desktop', codex:'Codex', cursor:'Cursor', opencode:'OpenCode'};
const SAG = [['google','Gemini'],['openai','OpenAI'],['anthropic','Anthropic'],['openrouter','OpenRouter'],['uyumlu','OpenAI uyumlu adres']];
const UC = 'agt_freellmapi', UC_ADRES = 'http://127.0.0.1:3001/v1';
let kutu = null, ajanlar = [], burada = null, yerel = [], ucRozet = {}, ucAcik = null, sonuc = {}, ucKur = null, ucKesif = null;
const tarama = () => (typeof V !== 'undefined' && V && V.radar_tarama_ajanlari) || null;  // V: the core's data (a let, not on window)
const e_ = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function api(yol, govde){  // pano_core envelope {ok, data | error}; the message comes back in plain words
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json', 'X-Rota-Surum':JSON.stringify(typeof surumler === 'function' ? surumler() : {})}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(() => ({}));
  if(!j.ok) throw new Error((j.error || {}).message || j.hata || T('hata'));
  return j.data;
}
const sohbet = y => (y.modeller || []).filter(m => !/embed/i.test(m));  // an embedding model cannot write a scan
const hataYaz = d => d.ok ? T('ta_ok') : d.status === 0 ? T('ta_e0') : [401,403].includes(d.status) ? T('ta_e401') : d.status === 404 ? T('ta_e404') : d.status === 429 ? T('ta_e429') : T('ta_eDiger') + (d.error || d.status);

function secenekler(is, simdi){
  const ad = T('ta_onerilen'), yok = v => burada && AJAN_AD[v] && !burada.some(a => a.id === v && a.bagli),
    o = (v, metin) => `<option value="${e_(v)}" ${simdi === v ? 'selected' : ''}>${e_(metin)}${yok(v) ? ' · ' + T('ta_bagliDegil') : ONERI[is] === v ? ' · ' + ad : ''}</option>`;
  const here = burada ? burada.filter(a => a.kurulu || a.bagli).map(a => a.id) : Object.keys(AJAN_AD);
  if(AJAN_AD[simdi] && !here.includes(simdi)) here.push(simdi);
  const yerelOk = ajanlar.filter(a => a.saglayici === 'yerel' && yerel.some(y => String(a.uc || '').startsWith(y.uc)));
  const bulut = ajanlar.filter(a => a.saglayici !== 'yerel' && SAG.some(s => s[0] === a.saglayici) && (a.anahtar_var || a.id === UC) && a.durum !== 'hata');
  const grup = (baslik, L) => L.length ? `<optgroup label="${e_(baslik)}">${L.join('')}</optgroup>` : '';
  const h = (YALNIZ.includes(is) ? o('ellipix', T('ta_radar')) : '')
    + grup(T('ta_grBurada'), here.filter(id => AJAN_AD[id]).map(id => o(id, AJAN_AD[id])))
    + grup(T('ta_grYerel'), yerelOk.map(a => o('model:' + a.id, `${a.ad}${a.model ? ' · ' + a.model : ''}`)))
    + grup(T('ta_grBulut'), bulut.map(a => o('model:' + a.id, a.ad)));
  // a saved model that is gone or not answering: show the recommended one, which is what the routing falls back to
  return / selected>/.test(h) || simdi === ONERI[is] ? h : secenekler(is, ONERI[is]);
}

function kimPanel(){
  const S = tarama(), is = T('ta_is') || {};
  const satir = k => `<label class="ay-sat"><span>${e_(is[k] || k)}</span><select data-takim="${k}" ${S ? '' : 'disabled'}>${secenekler(k, (S || ONERI)[k])}</select></label>`;
  const bos = yerel.filter(y => !ajanlar.some(a => a.saglayici === 'yerel' && String(a.uc || '').startsWith(y.uc)));
  // finding 17-19: what Radar itself really does, the last real scan, and where the options come from
  const st = ((typeof V !== 'undefined' && V && V.konular) || {}).son_tarama || {}, ozet = ((S || ONERI).derin || '').replace(/^model:/, '');
  const ozetAd = AJAN_AD[ozet] || (ajanlar.find(a => a.id === ozet) || {}).ad || '';
  const ne = `<p class="soluk" data-rota="ta-radar-ne" style="font-size:var(--t-3);margin:4px 0">${e_(T('ta_ne', ozetAd || T('ta_neYok')))}<br>${e_(st.tarih ? T('ta_son', st.tarih, st.toplanan || '0', st.yeni || '0') : T('ta_sonYok'))}</p>`;
  return `<p class="soluk" style="margin:0 0 4px">${T('ta_kimAlt')}</p>${S ? '' : `<p class="soluk">${T('ta_kapali')}</p>`}${ne}<p class="soluk" data-rota="ta-kaynak" style="font-size:var(--t-3);margin:4px 0 8px">${e_(T('ta_kaynak'))}</p>${ISLER.map(satir).join('')}
    ${bos.map(y => `<div class="ay-sat"><span>${e_(T('ta_yerelBulundu', y.ad))}${sohbet(y)[0] ? ` <code>${e_(sohbet(y)[0])}</code>` : ''}</span><button class="dug ikinci kucuk" data-tayerel="${e_(y.uc)}">${T('ta_yerelEkle')}</button></div>`).join('')}
    ${yerel.length ? '' : `<p class="soluk" style="font-size:var(--t-3)">${T('ta_yerelYok')}</p>`}`;
}

function anahtarPanel(){
  return `<h3 style="margin:18px 0 4px">${T('ta_anahtarBas')}</h3><p class="soluk" style="font-size:var(--t-3);margin:0">${T('ta_anahtarAlt')}</p>
    ${SAG.map(([k, ad]) => { const a = ajanlar.find(x => x.id === 'agt_key_' + k) || {};
      return `<div class="ay-sat" data-tasatir="${k}"><span><b>${e_(ad)}</b> <span class="cip kucuk durgun">${T(a.anahtar_var ? 'ta_var' : 'ta_yok')}</span>${sonuc[k] ? `<br><span class="soluk" role="status" style="font-size:var(--t-3)">${e_(sonuc[k])}</span>` : ''}</span>
        <span style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">${k === 'uyumlu' ? `<input data-taadres="${k}" aria-label="${e_(T('ta_adres'))}" placeholder="${e_(T('ta_adresYer'))}" value="${e_(a.uc || '')}" inputmode="url" style="width:190px">` : ''}
          <input type="password" data-taanahtar="${k}" aria-label="${e_(ad)} API" autocomplete="new-password" spellcheck="false" style="width:170px">
          <button class="dug ikinci kucuk" data-takaydet="${k}">${T('ta_kaydet')}</button><button class="dug kucuk" data-tadene="${k}" ${a.id ? '' : 'disabled'}>${T('ta_dene')}</button></span></div>`; }).join('')}`;
}

function ucPanel(){
  const a = ajanlar.find(x => x.id === UC), acik = ucAcik ?? !!a, rozet = ucRozet && ucRozet.dogrulandi
    ? `<span class="cip kucuk an-c">${T('ta_dogru')}</span>` : `<span class="cip kucuk sari-c">${T('ta_dogrulanmadi')}</span>`;
  return `<h3 style="margin:18px 0 4px">${T('ta_ucBas')}</h3>
    <label class="anahtar"><input type="checkbox" data-tauc="1" ${acik ? 'checked' : ''}><span>${T('ta_ucAlt')}</span></label>
    ${acik ? `<div class="panel" style="margin-top:8px">${rozet} ${a && a.durum === 'bagli' ? `<span class="cip kucuk an-c">${T('ta_bagli')}</span>` : ''}
      <ul style="margin:8px 0 0 18px;font-size:var(--t-3)"><li>${T('ta_ucNot1')}</li><li>${T('ta_ucNot2')}</li></ul>
      <div class="dugmeler" style="margin-top:8px"><button class="dug kucuk" data-tauckur="1">${T('ta_ucKur')}</button>
        <button class="dug ikinci kucuk" data-tauckesif="1">${T('ta_ucKesif')}</button></div>
      ${kurYaz()}${kesifYaz()}
      <details style="margin-top:8px"><summary>${T('ta_ucNasil')}</summary><ol style="font-size:var(--t-3)">${T('ta_ucAdim').map(s => `<li>${e_(s)}</li>`).join('')}</ol>
        <a href="https://github.com/tashfeenahmed/freellmapi" target="_blank" rel="noopener noreferrer">github.com/tashfeenahmed/freellmapi</a></details>
      <div class="dugmeler" style="margin-top:8px;align-items:center"><input type="password" data-taucanahtar="1" aria-label="${e_(T('ta_ucAnahtar'))}" placeholder="freellmapi-…" autocomplete="new-password" spellcheck="false" style="flex:1;min-width:0">
        <button class="dug kucuk" data-taucbaglan="1">${T('ta_baglan')}</button></div>
      ${sonuc.uc ? `<div class="soluk" role="status" style="font-size:var(--t-3);margin-top:6px">${e_(sonuc.uc)}</div>` : ''}</div>` : ''}`;
}

function webPanel(){
  const E = (typeof V !== 'undefined' && V && V.radar_erisim) || null;
  if(!E) return '';
  return `<h3 style="margin:18px 0 4px">${T('ta_webBas')}</h3><div class="soluk" style="font-size:var(--t-3)">${T('ta_webAlt')}</div>
    <label class="ay-sat" data-rota="searxng"><span>${T('ta_webAdres')}</span><input data-tasearx="1" type="url" placeholder="http://127.0.0.1:8080" value="${e_(E.searxng||'')}"></label>
    <h3 style="margin:18px 0 4px">${T('ta_arBas')}</h3><div class="soluk" style="font-size:var(--t-3)" data-rota="agent-reach">${T('ta_arAlt')} ${T(E.ar_var?'ta_arVar':'ta_arYok')}</div>`;
}

function oturumPanel(){  // #410: the session-copy switch; apps/radar/erisim.py enforces the rules, not this page
  const E = (typeof V !== 'undefined' && V && V.radar_erisim) || null;
  if(!E) return '';
  const o = b => `<option value="${b}" ${E.tarayici === b ? 'selected' : ''}>${b[0].toUpperCase() + b.slice(1)}</option>`;
  return `<h3 style="margin:18px 0 4px">${T('ta_okBas')}</h3>
    <label class="anahtar"><input type="checkbox" data-taoturum="1" ${E.oturum_kopyasi ? 'checked' : ''}><span>${T('ta_okAlt')}</span></label>
    ${E.oturum_kopyasi ? `<label class="ay-sat"><span>${T('ta_okTarayici')}</span><select data-tatarayici="1">${['chrome','edge','firefox','brave'].map(o).join('')}</select></label>` : ''}`;
}

async function erisimYaz(degisen){
  try{ const r = await post('/api/v2/radar/access', degisen); V.radar_erisim = r.erisim; tost(T('ta_kaydedildi')); }
  catch(err){ tost(err.message || T('hata')); }
  ciz();
}

// #407 one-click setup: the desk answers with the state; links are opened by the person, never by the desk
function kurYaz(){
  const k = ucKur; if(!k) return '';
  const link = (u, t) => `<a href="${e_(u)}" target="_blank" rel="noopener noreferrer">${T(t)}</a>`;
  const m = k.state === 'kuruluyor' ? T('ta_ucKuruluyor') : k.state === 'running' ? `${e_(T('ta_ucCalisiyor')(k.address))} ${link(k.page, 'ta_ucSayfa')}`
    : k.state === 'starting' ? T('ta_ucBasliyor') : k.state === 'manual' ? `${T('ta_ucElle')} ${link(k.url, 'ta_ucIndir')}` : e_(T('ta_ucOlmadi') + (k.reason || k.hata || ''));
  return `<div class="soluk" role="status" data-rota="ucretsiz-kur" style="font-size:var(--t-3);margin-top:6px">${m}</div>`;
}
function kesifYaz(){
  const d = ucKesif; if(!d) return '';
  if(!d.sources || !d.sources.some(s => s.ok)) return `<div class="soluk" role="status" style="font-size:var(--t-3);margin-top:6px">${T('ta_ucHicYok')}</div>`;
  const satir = d.models.slice(0, 30).map(m => `<li>${m.new ? `<span class="cip kucuk an-c">${T('ta_ucYeni')}</span> ` : ''}${e_(m.name)} <span class="soluk">· ${e_(m.source)}</span></li>`).join('');
  return `<div class="panel" data-rota="ucretsiz-kesif" style="margin-top:8px"><div class="soluk" style="font-size:var(--t-3)">${T('ta_ucKesifAlt')}</div>
    <div style="font-size:var(--t-3);margin-top:4px">${d.first ? T('ta_ucIlk') : T('ta_ucYeniSay')(d.new_count)}</div>
    <ul style="margin:6px 0 0 18px;font-size:var(--t-3);max-height:220px;overflow:auto">${satir}</ul></div>`;
}

function ciz(){
  if(!kutu || !kutu.isConnected) return;
  kutu.innerHTML = `<h3 style="margin:0 0 4px">${T('ta_kimBas')}</h3>` + kimPanel() + webPanel() + oturumPanel() + anahtarPanel() + ucPanel();
}

async function yukle(el){
  kutu = el; ciz();
  const [a, b, y] = await Promise.allSettled([api('/api/v2/agents'), typeof post === 'function' ? post('/api/v2/agent-connect', {islem:'liste'}) : Promise.reject(), api('/api/v2/agents/local')]);
  ajanlar = a.status === 'fulfilled' ? a.value.agents || [] : [];
  burada = b.status === 'fulfilled' ? b.value.ajanlar : null;  // not a local install: every agent name is offered
  ucRozet = b.status === 'fulfilled' ? b.value.freellmapi || {} : {};  // no manifest entry -> "not checked"
  yerel = y.status === 'fulfilled' ? y.value.yerel || [] : [];
  ciz();
}

async function secimYaz(degisen){
  try{ const r = await post('/api/v2/radar/scan-agent', degisen); V.radar_tarama_ajanlari = r.tarama_ajanlari; tost(T('ta_kaydedildi')); }
  catch(err){ tost(err.message || T('hata')); }
  ciz();
}

async function dene(id, k){
  try{ const d = await api('/api/v2/agents/test', {id, dene:true}); sonuc[k] = hataYaz(d); }catch(err){ sonuc[k] = err.message; }
}

document.addEventListener('change', e => {
  if(!kutu || !kutu.contains(e.target)) return;
  const s = e.target.closest('[data-takim]'); if(s) return secimYaz({[s.dataset.takim]: s.value});
  if(e.target.matches('[data-tasearx]')) return erisimYaz({searxng: e.target.value});
  if(e.target.matches('[data-taoturum]')) return erisimYaz({oturum_kopyasi: e.target.checked});
  if(e.target.matches('[data-tatarayici]')) return erisimYaz({tarayici: e.target.value});
  if(e.target.matches('[data-tauc]')){ ucAcik = e.target.checked;
    // off: scans that used the free gateway go back to the recommended choice
    const S = tarama() || {}, geri = Object.fromEntries(ISLER.filter(k => S[k] === 'model:' + UC).map(k => [k, ONERI[k]]));
    if(!ucAcik && Object.keys(geri).length) return secimYaz(geri);
    ciz(); }
});
document.addEventListener('click', async e => {
  const u = e.target.closest('[data-tauckur],[data-tauckesif]');
  if(u && kutu && kutu.contains(u)){ const kur = !!u.dataset.tauckur; u.disabled = true;
    if(kur){ ucKur = {state:'kuruluyor'}; ciz(); }
    try{ const r = await post('/api/v2/agent-connect', {islem:'ucretsiz', alt: kur ? 'kur' : 'kesif'}); if(kur) ucKur = r; else ucKesif = r; }
    catch(err){ if(kur) ucKur = {state:'failed', hata: err.message}; else tost(err.message || T('hata')); }
    return ciz(); }
  const b = e.target.closest('[data-takaydet],[data-tadene],[data-tayerel],[data-taucbaglan]'); if(!b || !kutu || !kutu.contains(b)) return;
  const d = b.dataset; b.disabled = true;
  if(d.takaydet){ const k = d.takaydet, kut = kutu.querySelector(`[data-taanahtar="${k}"]`), adr = kutu.querySelector(`[data-taadres="${k}"]`);
    const g = {id:'agt_key_' + k, saglayici:k, ad:SAG.find(s => s[0] === k)[1], uc:adr ? adr.value.trim() : ''};
    if(kut.value) g.anahtar = kut.value;
    kut.value = '';  // the key leaves the page right away
    try{ await api('/api/v2/agents', g); await dene(g.id, k); }catch(err){ sonuc[k] = err.message; }
  }
  if(d.tadene) await dene('agt_key_' + d.tadene, d.tadene);
  if(d.tayerel){ const y = yerel.find(x => x.uc === d.tayerel) || {};
    try{ await api('/api/v2/agents', {id:'agt_yerel_' + String(y.ad || 'yerel').toLowerCase().replace(/[^a-z0-9]/g, ''), saglayici:'yerel', ad:y.ad, uc:y.uc, model:sohbet(y)[0] || ''}); }catch(err){ tost(err.message); }
  }
  if(d.taucbaglan){ const kut = kutu.querySelector('[data-taucanahtar]'), g = {id:UC, saglayici:'uyumlu', ad:'FreeLLMAPI', uc:UC_ADRES};
    if(kut && kut.value) g.anahtar = kut.value;
    if(kut) kut.value = '';
    try{ await api('/api/v2/agents', g); await dene(UC, 'uc'); }catch(err){ sonuc.uc = err.message; }
  }
  await yukle(kutu);
});

window.taramaAjanHtml = () => '<div data-taramaajan></div>';
window.taramaAjanYukle = () => { const el = document.querySelector('[data-taramaajan]'); if(el) yukle(el); };
})();
