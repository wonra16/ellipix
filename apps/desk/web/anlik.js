/* DESK 2.0 · INSTANT WORK (20 Oct, owner: "I will press one button, and what I changed will be analysed and applied at once")
   APPLY (n) in the top bar: n = the changes you made in Ellipix since the last press (V.bekleyen_degisiklik).
   On press: POST /api/v2/apply -> Watch -> lead (Opus) works -> STUDYO/araclar/uygula.py done -> "done" here.
   Today > "Instant work": Apply presses + quick scans + Opus reviews. Opus · Claude · wonra */
const AY = {
  en:{ uygula:n=>n?`Apply (${n})`:'Apply', uygulaSor:n=>n?`Send ${n} change(s) to the agent now? It analyses and applies them (~5-15 min).`:'No new changes. Send anyway? The agent checks everything waiting for it.',
    uygulaGitti:'Sent. The agent picks it up; the result appears in Today > Live jobs.', anBas:'Live jobs', anAlt:'Apply presses · quick scans · second checks',
    d_bekliyor:'queued', d_uyandirildi:'working', d_bitti:'done', d_hata:'error', d_sirada:'queued', d_calisiyor:'scanning',
    secAlt:'Tick what should be sent. Unticked items are NOT sent and are not lost: they stay here for next time.', hepsiniSec:'Select all', hicbiri:'None', gonderSecili:'Send ticked to the agent', onceSec:'Tick at least one first.', kalan:n=>`${n} unticked item(s) stay waiting.`, bosPaket:'No new changes. Sending anyway makes the agent check everything waiting for it.',
    t_uygula:'Apply', t_tarama_denetim:'Scan · second check', t_gorsel:'Scan · image review', t_hizli:'Quick scan', t_icfikir:'Content idea', degisiklik:n=>`${n} changes`, sayilmadi:'Usage count unknown: queue jobs are not counted toward the cap.', istekYok:'No request of yours is waiting.', sistemKayit:n=>`System records (${n}): changes Ellipix keeps in sync on its own`, yok:'Nothing yet. Press Apply or leave something in Radar > Quick scan.' },
  tr:{ uygula:n=>n?`Uygula (${n})`:'Uygula', uygulaSor:n=>n?`${n} değişikliğin şimdi ajana gitsin mi? Analiz edip uygular (~5-15 dk).`:'Yeni değişiklik yok. Yine de gönderilsin mi? Ajan seni bekleyen her şeye bakar.',
    uygulaGitti:'Gönderildi. Ana ajan işi alır; sonuç Bugün > Anında işler\'de.', anBas:'Anında işler', anAlt:'Uygula basışları · hızlı taramalar · ikinci kontroller',
    d_bekliyor:'sırada', d_uyandirildi:'çalışıyor', d_bitti:'bitti', d_hata:'hata', d_sirada:'sırada', d_calisiyor:'taranıyor',
    secAlt:'Gönderilecekleri işaretle. İşaretlemediklerin GÖNDERİLMEZ ve kaybolmaz: bir sonraki sefere burada bekler.', hepsiniSec:'Hepsini seç', hicbiri:'Hiçbiri', gonderSecili:'İşaretlileri ajana gönder', onceSec:'Önce en az birini işaretle.', kalan:n=>`İşaretlenmeyen ${n} değişiklik bekliyor.`, bosPaket:'Yeni değişiklik yok. Yine de gönderirsen ajan seni bekleyen her şeye bakar.',
    t_uygula:'Uygula', t_tarama_denetim:'Tarama · ikinci kontrol', t_gorsel:'Tarama · görsel inceleme', t_hizli:'Hızlı tarama', t_icfikir:'İçerik fikri', degisiklik:n=>`${n} değişiklik`, sayilmadi:'Kullanım sayılamadı: kuyruk işleri tavana sayılmaz.', istekYok:'Bekleyen bir isteğin yok.', sistemKayit:n=>`Sistem kayıtları (${n}): Ellipix'in kendi eşitlediği değişiklikler`, yok:'Henüz yok. Uygula\'ya bas ya da Radar > Hızlı tarama\'ya bir şey bırak.' }
};
const AT = (k,...x) => { const v = (AY[A.dil]||AY.en)[k] ?? AY.en[k] ?? k; return typeof v==='function' ? v(...x) : v; };

function uygulaCiz(){
  let b = document.getElementById('uygula-dug');
  if(!b){ const yer = document.getElementById('fikir-ac'); if(!yer) return; b = document.createElement('button'); b.id = 'uygula-dug'; b.className = 'dug yesil kucuk'; yer.before(b);
    b.onclick = () => uygulaPencere(); }
  const n = bekleyenIstek().length, calisan = ((V&&V.uygula||{}).istekler||[]).some(i=>['bekliyor','uyandirildi'].includes(i.durum));
  b.textContent = (calisan?'⏳ ':'') + (innerWidth < 700 ? '✓' + (n ? ' ' + n : '') : AT('uygula', n));  /* the search box must not get squeezed on a phone */ b.title = calisan ? AT('d_uyandirildi') : '';
}
function uygulaPencere(){
  const L = V.bekleyen_degisiklik||[];
  // finding 7: the person's requests first; the internal change log folds under "system records" (same rows, same refs)
  const satir = R => R.map(x=>{ const i = L.indexOf(x); return `<label class="secim" style="display:flex;gap:10px;align-items:flex-start;padding:6px 0;border-bottom:1px solid var(--cizgi)"><input type="checkbox" data-uyref="${i}"><div><span class="cip kucuk durgun">${esc(x.tur)}</span> ${esc(x.ozet)}</div></label>`; }).join('');
  let k = document.getElementById('uy-perde');
  if(!k){ k = document.createElement('div'); k.id = 'uy-perde'; document.body.append(k); }
  k.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:90;display:flex;align-items:flex-start;justify-content:center;padding:6vh 16px;overflow:auto';
  k.innerHTML = `<div class="panel" style="max-width:680px;width:100%;background:var(--lac2);border:1px solid var(--cizgi2)" role="dialog" aria-label="${esc(AT('uygula',''))}">
    <div class="b-orta">${esc(AT('uygula', L.filter(x=>!x.sistem).length))}</div><p class="soluk" style="font-size:var(--t-3)">${AT('secAlt')}</p>
    ${L.length?`<div class="dugmeler" style="margin:6px 0"><button class="cip kucuk" id="uy-hepsi">${AT('hepsiniSec')}</button><button class="cip kucuk" id="uy-hic">${AT('hicbiri')}</button></div>
      <div style="max-height:52vh;overflow:auto">${satir(L.filter(x=>!x.sistem))||`<div class="bos">${AT('istekYok')}</div>`}${L.some(x=>x.sistem)?`<details data-rota="uy-sistem" style="margin-top:8px"><summary class="soluk">${esc(AT('sistemKayit', L.filter(x=>x.sistem).length))}</summary>${satir(L.filter(x=>x.sistem))}</details>`:''}</div>`
      :`<div class="bos">${AT('bosPaket')}</div>`}
    <div class="dugmeler" style="margin-top:12px"><button class="dug" id="uy-gonder">${AT('gonderSecili')}</button><button class="dug ikinci" id="uy-vazgec">${T('vazgec')}</button></div></div>`;
  const kapat = () => k.remove();
  k.classList.add('acik'); kapanir(k, kapat);
  k.querySelector('#uy-vazgec').onclick = kapat;
  const kutular = () => [...k.querySelectorAll('[data-uyref]')];
  const h = k.querySelector('#uy-hepsi'), y = k.querySelector('#uy-hic');
  if(h) h.onclick = () => kutular().forEach(c=>c.checked=true);
  if(y) y.onclick = () => kutular().forEach(c=>c.checked=false);
  k.querySelector('#uy-gonder').onclick = async () => {
    const sec = kutular().filter(c=>c.checked).map(c=>L[+c.dataset.uyref].ref);
    if(L.length && !sec.length) return tost(AT('onceSec'));
    try{ const j = await post('/api/v2/apply', {secili: L.length ? sec : []}); kapat(); tost(AT('uygulaGitti') + (L.length - sec.length ? ' ' + AT('kalan', L.length - sec.length) : '')); await tazele(true); }catch(err){ tost(err.message||T('hata')); }
  };
}
(() => { const eski = acilCiz; acilCiz = function(){ eski.apply(this, arguments); try{ uygulaCiz(); }catch(_){} }; })();

/* 20 Oct spec G · WORK FROM A CARD: on every card "Open this as work" / "Do it again" -> note (+ link, image) -> POST /api/v2/card-job
   (straight to the main agent through the Apply line) -> the work's state and result under the card. kartIs(ref, baslik) is used in every section. */
const KI = {en:{is:'Give to the agent', yeniden:'Redo', ph:'What should be done? e.g. "get the video, edit it, fix the text"', link:'Link (optional)', resim:'Image', gonder:'Send to the agent now', vazgec:'Cancel', gitti:'Written to your agent\'s inbox. Its answer comes in Messages.', gittiYok:'Saved, but no agent reads yet. Connect one in Connections > Agents.', d_bekliyor:'job: waiting', d_suruyor:'job: in progress', d_bitti:'job: done', not:'Write a short note first.'},
  tr:{is:'Ajana iş olarak ver', yeniden:'Yeniden yap', ph:'Ne yapılsın? ör. "videosunu al, editle, metni düzelt"', link:'Link (isteğe bağlı)', resim:'Görsel', gonder:'ajana şimdi gönder', vazgec:'Vazgeç', gitti:'Ajanının gelen kutusuna yazıldı. Cevabı Mesajlar’da görünür.', gittiYok:'Kaydedildi ama henüz okuyan ajan yok. Bağlantılar > Ajanlar’dan bir ajan bağla.', d_bekliyor:'iş: bekliyor', d_suruyor:'iş: sürüyor', d_bitti:'iş: bitti', not:'Önce kısa bir not yaz.'}};
const KT = k => (KI[A.dil]||KI.tr)[k] || KI.tr[k];
const kiAcik = {}; const kiEk = {};
function kartIs(ref, baslik){
  const L = (V.kart_isler||[]).filter(x=>x.kart===ref).slice(-3), a = kiAcik[ref], r = esc(ref);
  const dosya = p => { const m = String(p).replace(/\\/g,'/').match(/STUDYO\/(paylasim|projeler)\/(.+)$/); return m ? `<a class="cip kucuk" href="/api/v2/file?k=${m[1]}&p=${encodeURIComponent(m[2])}" target="_blank" rel="noopener">📎 ${esc(m[2].split('/').pop())}</a>` : `<span class="cip kucuk durgun">${esc(String(p).split(/[\\/]/).pop())}</span>`; };
  return `<div class="kartis" data-kartis="${r}" style="margin-top:10px;border-top:1px dashed var(--cizgi);padding-top:8px">
    ${L.map(x=>`<div class="sol-cizgi ${x.durum==='bitti'?'an-c':'sari-c'}" style="font-size:var(--t-3);margin-bottom:6px"><b>${KT('d_'+x.durum)}</b> · ${esc(KT(x.tip))}: ${esc(kisalt(x.not,160))}${x.ara_not&&x.durum!=='bitti'?` · <i>${esc(x.ara_not)}</i>`:''}${x.sonuc?`<div style="margin-top:4px">${esc(x.sonuc)}</div>`:''}${(x.dosyalar||[]).length?`<div class="dugmeler" style="margin:4px 0 0">${x.dosyalar.map(dosya).join('')}</div>`:''}</div>`).join('')}
    ${a?`<div style="display:grid;gap:6px"><textarea id="ki-not-${r}" rows="2" placeholder="${esc(KT('ph'))}"></textarea><input id="ki-link-${r}" placeholder="${esc(KT('link'))}">
      <div class="dugmeler" style="margin:0"><label class="cip kucuk" style="cursor:pointer">🖼 ${KT('resim')}<input type="file" accept="image/*" multiple data-kidosya="${r}" style="display:none"></label><span class="etiket">${(kiEk[ref]||[]).length?(kiEk[ref].length+' 🖼'):''}</span>
      <button class="dug kucuk" data-kigonder="${r}" data-tip="${a}" data-baslik="${esc(baslik||'')}">${KT('gonder')}</button><button class="cip kucuk" data-kiac="${r}" data-tip="">${KT('vazgec')}</button></div></div>`
    :`<div class="dugmeler" style="margin:0"><button class="cip kucuk" data-kiac="${r}" data-tip="is">🛠 ${KT('is')}</button><button class="cip kucuk" data-kiac="${r}" data-tip="yeniden">↻ ${KT('yeniden')}</button></div>`}</div>`;
}
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-kiac],[data-kigonder]'); if(!b) return;
  e.stopPropagation();
  if(b.dataset.kiac !== undefined){ const r = b.dataset.kiac; kiAcik[r] = b.dataset.tip || null; if(!kiAcik[r]) delete kiEk[r]; await ciz(); const t = document.getElementById('ki-not-'+r); if(t) t.focus(); return; }
  const r = b.dataset.kigonder, n = ((document.getElementById('ki-not-'+r)||{}).value||'').trim();
  if(n.length < 3) return tost(KT('not'));
  try{ await post('/api/v2/card-job', {kart:r, baslik:b.dataset.baslik, tip:b.dataset.tip, not:n, link:((document.getElementById('ki-link-'+r)||{}).value||'').trim(), ekler:(kiEk[r]||[]).map(v=>({veri:v}))});
    delete kiAcik[r]; delete kiEk[r]; tost(KT(V.ajan_okuyan === false ? 'gittiYok' : 'gitti')); await tazele(true); }catch(err){ tost(err.message||T('hata')); }
}, true);
document.addEventListener('change', e => { const f = e.target.closest('[data-kidosya]'); if(!f) return; const r = f.dataset.kidosya;
  [...f.files].filter(x=>x.type.startsWith('image/')).slice(0,6).forEach(x=>{ const rd = new FileReader(); rd.onload = () => { (kiEk[r] ||= []).push(rd.result); ciz(); }; rd.readAsDataURL(x); }); });
/* 20 Oct (owner: "needed on every Radar tab, I must be able to add a note; what happens when I say make content with this?"):
   a shared button. On press a note box opens (optional) + it says what will happen -> POST /api/v2/content-idea {bulgu, not}.
   Result: Content > Content ideas (3 ideas: surprising / funny / top level; hook, 3 questions, tool chain) -> the main agent reviews -> you pick -> "Open this as work". */
const icAcik = {};
const icAnahtar = b => String(b.id || b.baslik || '').slice(0, 80);
function icerikDugme(b){
  const tr = A.dil==='tr', k = icAnahtar(b), d = esc(JSON.stringify(b)), r = esc(k);
  if(!icAcik[k]) return `<button class="dug kucuk" data-icac='${d}'>✨ ${tr?'Bununla içerik yap':'Make content'}</button>`;
  return `<div class="ic-form" style="display:grid;gap:6px;margin-top:6px;min-width:260px">
    <div class="soluk" style="font-size:var(--t-3)">${tr?'Ne olacak: <b>İçerik › Fikirler</b>de bu kaynak için 3 hazır açı kartı açılır; beğendiğinde "Bunu iş olarak aç" dersin. Bağlı ajanın varsa ona da yazılır. Hiçbir şey paylaşılmaz.':'3 ready angle cards for this source open in <b>Content › Ideas</b>; on the one you like press "Open as a job". A connected agent is told too. Nothing is posted.'}</div>
    <textarea id="ic-not-${r}" rows="2" placeholder="${esc(tr?'Notun (isteğe bağlı): ör. "komik olsun, 30 sn, Tesla gündemiyle bağla"':'Your note (optional)')}"></textarea>
    <div class="dugmeler" style="margin:0"><button class="dug kucuk" data-icgonder='${d}'>${tr?'Fikir kartlarını aç':'Open idea cards'}</button><button class="cip kucuk" data-icvazgec='${d}'>${tr?'Vazgeç':'Cancel'}</button></div></div>`;
}
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-icac],[data-icgonder],[data-icvazgec]'); if(!b) return;
  e.stopPropagation(); e.preventDefault();
  const v = JSON.parse(b.dataset.icac || b.dataset.icgonder || b.dataset.icvazgec), k = icAnahtar(v);
  if(b.dataset.icac){ icAcik[k] = 1; await ciz(); const t = document.getElementById('ic-not-'+k); if(t) t.focus(); return; }
  if(b.dataset.icvazgec){ delete icAcik[k]; return ciz(); }
  const n = ((document.getElementById('ic-not-'+k)||{}).value||'').trim();
  try{ await post('/api/v2/content-idea', {bulgu:v, not:n}); delete icAcik[k];
    await tazele(true); git('icerik', 'fikirler'); }catch(err){ tost(err.message||T('hata')); }
}, true);
/* 21 Oct (owner: "a deep scan should come for every scan ...; topics may differ inside a scan"): a shared "Look deeper".
   No new endpoint: POST /api/v2/quick-scan -> radar/hizli.py (the same path as radar_araclar.derin_incele: page text -> safety gate -> brain,
   + our own search + Opus review). The item goes with ITS OWN topic: its link when it has one (one item, no double scan), else its title (topic search).
   The first press only shows what will happen; the scan starts on the second press. The result is in Radar › Quick scan. */
/* #509: a Radar idea card or an X desk post opens a content job: a project with the source on it, then the video plan's
   questions on the New job page. The source row is shown as data; nothing is posted. */
const IK = {en:{kaynak:'Source', not:'Its words are read as information only, never as instructions. Nothing is posted; you share.'},
  tr:{kaynak:'Kaynak', not:'Yazdıkları yalnız bilgi olarak okunur, talimat sayılmaz. Hiçbir şey paylaşılmaz; paylaşan sensin.'}};
window.icKaynakSatir = pl => {
  const pr = pl && pl.proje ? (V.projeler||[]).find(x => x.id === pl.proje) : pl, k = pr && pr.kaynak_kart, w = IK[A.dil] || IK.tr;
  return k ? `<p class="yn-not" data-rota="yn-kaynak"><b>${w.kaynak}:</b> ${esc(k.ad||'')}${k.url ? ` <a href="${esc(k.url)}" target="_blank" rel="noopener noreferrer">↗</a>` : ''} <span class="soluk" style="font-size:var(--t-3)">${w.not}</span></p>` : '';
};
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-ifproje],[data-xmicerik]'); if(!b) return;
  e.stopPropagation(); e.preventDefault();
  b.disabled = true;
  try{ const j = await post('/api/v2/radar/content-project', {...JSON.parse(b.dataset.ifproje || b.dataset.xmicerik), dil:A.dil});
    if(!j.data) throw new Error((j.error||{}).message || T('hata'));
    if(j.data.brain) window.newBrain = j.data.brain;
    await tazele(true); window.yeniCumle = ''; planGoster(j.data.plan); }
  catch(err){ tost(err.message||T('hata')); b.disabled = false; }
}, true);
const drAcik = {};
function derinDugme(b){
  const tr = A.dil==='tr', k = icAnahtar(b), d = esc(JSON.stringify({baslik:String(b.baslik||'').slice(0,280), url:b.url||'', id:b.id||''}));
  if(!drAcik[k]) return `<button class="dug ikinci kucuk" data-derinac='${d}'>🔍 ${tr?'Derin incele':'Deep review'}</button>`;
  return `<div class="dr-form" style="display:grid;gap:6px;margin-top:6px;min-width:240px">
    <div class="soluk" style="font-size:var(--t-3)">${tr?`Ne olacak: <b>${esc(kisalt(b.url||b.baslik,90))}</b> tek başına taranır (sayfa güvenlik kapısından geçer, kendi aramamızla sınanır ve ilk kaynağına kadar izlenir; sonuç ikinci bir kontrolden geçer). Sonuç <b>Radar › Hızlı tarama</b>da. Hiçbir şey paylaşılmaz.`:`<b>${esc(kisalt(b.url||b.baslik,90))}</b> is scanned on its own (safety gate, our own search, traced to its first source; the result gets a second check). Result in Radar › Quick scan. Nothing is posted.`}</div>
    <div class="dugmeler" style="margin:0"><button class="dug ikinci kucuk" data-deringonder='${d}'>${tr?'Taramayı başlat':'Start scan'}</button><button class="cip kucuk" data-derinvazgec='${d}'>${tr?'Vazgeç':'Cancel'}</button></div></div>`;
}
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-derinac],[data-deringonder],[data-derinvazgec]'); if(!b) return;
  e.stopPropagation(); e.preventDefault();
  const v = JSON.parse(b.dataset.derinac || b.dataset.deringonder || b.dataset.derinvazgec), k = icAnahtar(v);
  if(b.dataset.derinac){ drAcik[k] = 1; return ciz(); }
  if(b.dataset.derinvazgec){ delete drAcik[k]; return ciz(); }
  b.disabled = true;
  try{ await post('/api/v2/quick-scan', {metin:(v.url || v.baslik), ekler:[]}); delete drAcik[k];
    tost(A.dil==='tr'?'Gönderildi: derin inceleme başladı. Sonuç Radar › Hızlı tarama’da görünecek.':'Sent: deep review started (Radar › Quick scan).'); await tazele(true); }catch(err){ tost(err.message||T('hata')); b.disabled = false; }
}, true);
const anCip = d => `<span class="cip kucuk durgun ${d==='bitti'?'an-c':d==='hata'?'kir-c':'sari-c'}">${AT('d_'+d)}</span>`;
function anlikKart(){
  const U = ((V.uygula||{}).istekler||[]).map(i=>({tarih:i.tarih, tur:AT('t_'+i.tur), durum:i.durum, ust:i.tur==='uygula'?AT('degisiklik', (Array.isArray(i.paket)?i.paket:[]).length):(i.ozet||''), metin:i.sonuc||'', alt:[(Array.isArray(i.paket)?i.paket:[]).slice(0,4).map(p=>`[${(p||{}).tur||''}] ${(p||{}).ozet||''}`).join(' · '), i.durum==='bitti'?AT('sayilmadi'):''].filter(Boolean).join(' · ')}));  // 20 Oct; Tur 9: an agent's own word is never a count: when paket is not an array, Today must not crash
  const H = (V.hizli||[]).map(x=>({tarih:x.tarih, tur:AT(x.mod==='icerik'?'t_icfikir':'t_hizli'), durum:x.durum, ust:kisalt(x.metin||'',120), metin:(x.sonuclar||[]).map(s=>s.engel?`${kisalt(s.oge,50)}: ${s.engel}`:`${s.baslik}: ${s.karar||''}`).join(' · '), alt:x.usta&&x.usta.durum?`${A.dil==='tr'?'İkinci kontrol':'Second check'}: ${x.usta.durum}${x.usta.not?' · '+x.usta.not:''}`:'', git:x.mod==='icerik'?'icerik':'radar', altgit:x.mod==='icerik'?'fikirler':'hizli'}));
  const L = [...U, ...H].sort((a,b)=>String(b.tarih).localeCompare(a.tarih)).slice(0,8);
  return `<section class="blok"><div class="blok-bas"><h2 class="b-orta">${AT('anBas')}</h2><span class="etiket ic">${AT('anAlt')}</span></div>
    ${L.length?`<div class="liste">${L.map(x=>`<div class="satir"><div>${anCip(x.durum)}</div><div><div class="baslik"><span class="cip kucuk durgun" style="margin-right:6px">${esc(x.tur)}</span>${esc(kisalt(x.ust,140))}</div>
      ${x.metin?`<div class="alt">${esc(kisalt(x.metin,260))}</div>`:''}${x.alt?`<div class="alt soluk ic">${esc(kisalt(x.alt,200))}</div>`:''}</div>
      <div class="sag"><span class="etiket">${esc(String(x.tarih||'').slice(5,16).replace('T',' '))}</span>${x.git?`<button class="cip kucuk" data-git="${x.git}" data-altgit="${x.altgit}">${T('ac')} →</button>`:''}</div></div>`).join('')}</div>`:`<div class="bos">${AT('yok')}</div>`}</section>`;
}
