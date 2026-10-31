/* Ellipix · CONTROL section (20 Oct):
   Requests (every request of the owner is a card, its status is tracked) · Routines (active/passive turns the real task on/off, time, scope, run now, new routine).
   Write: POST /api/v2/layout/<rutin|istek> (pano/v2/duzen_v2.py; logged; lands in the Apply package).
   Own install (28 Oct): rutin writes go to server.w_routine -> veri/rutinlerim.json, run by yerel/routines.py. */
sozlukEkle({
en:{ b_kontrol:'Requests and routines', n_kontrol:'<b>Everything you can steer, in one place.</b> Your requests and their status, every routine with on/off, time and scope. Changes go to the agent with the Apply button.',
  ko_istek:'Requests', ko_rutin:'Routines', ko_fikir:'Business ideas',
  fk_alt:'Every idea stays here; only you archive it. Tick the ones you want: they go to the agent with Apply and are worked on for sure.', fk_ne:'What', fk_para:'Who pays / evidence', fk_eksik:'What we lack', fk_iyi:'How we do it better', fk_tip:'One-off or ongoing', fk_deneme:'1 short trial',
  fkd_fikir:'idea', fkd_secildi:'chosen', fkd_isleniyor:'in progress', fkd_ise_dondu:'became a job', fkd_olmadi:'did not work', fk_sec:'☐ Choose', fk_secili:'☑ Chosen', fk_arsiv:'Archive', fk_arsivSor:'Archive this idea? (only you can; nothing is deleted)', fk_hepsi:'All', fk_acik:'Open',
  is_alt:'Every request you made stays here with its status, so you never have to explain twice.', is_yeni:'+ New request', is_ph:'What do you want? Write it plainly.', is_ekle:'Add',
  isd_bekliyor:'waiting', isd_yapiliyor:'in progress', isd_yapildi:'done', isd_iptal:'cancelled', is_yapildi:'Mark done', is_iptal:'Cancel', is_geri:'Reopen', kanit:'evidence',
  ru_alt:'On/off really switches the scheduled job. Claude routines also check this card first: when off, they do nothing.', ru_senin:'Your routines', ru_sistem:'System jobs',
  ru_xmasa:'X desk morning routine', ru_xmasaNe:'Collects the X posts of the day and prepares the drafts (Radar › X desk).', ru_xmasaAc:'Open the X desk', ru_hergun:'every day',
  ru_kuruluDegil:'not on this computer', ru_kosuyor:'Running', ru_aktif:'On', ru_pasif:'Off', ru_kapat:'Turn off', ru_ac:'Turn on', ru_simdi:'▶ Run now', ru_saat:'Time', ru_kapsam:'Scope note (what to focus on this time)', ru_kaydet:'Save',
  ru_son:'Last run', ru_sonraki:'Next', ru_gercek:'Scheduler', ru_bekliyor:'scheduler update pending (applied at next agent session)', ru_kurulacak:'will be set up by the agent', ru_yeni:'+ New routine',
  tb_bas:'Scan watchdog', tb_alt:'Measured from files every night 23:50 (tarama_bekci.py). Target: all three 0.', tb_siz:'cancelled-topic leaks', tb_hata:'routine errors (24 h)', tb_onay:'commands waiting approval', tb_klasor:'started in wrong folder', tb_yok:'Watchdog has not run yet.',
  'b_rutinler':'Routines', 'n_rutinler':'<b>Jobs that run on their own, on time.</b> Turn one on and Ellipix runs it at its time while the app is open. A run missed while Ellipix was closed runs once when you open it again.',
  ru_subLocal:'Turn a routine on and Ellipix runs it at its time while the app is open. A run missed while Ellipix was closed runs once at the next start, and the card says so. Routines from your old desk wait here paused until you turn them on.',
  ru_is:'What it runs', ru_workAgent:'A job for my agent', ru_isRadar:'Radar scan', ru_ellipix:'Ellipix, while the app is open', ru_noFrequency:'Ellipix cannot run this frequency itself (only every day at a set time, or every hour).',
  ru_haftaici:'on weekdays', ru_haftasonu:'at weekends', ru_agent:'Agent', ru_noAgent:'my agent\'s inbox', ru_folder:'Folder', ru_folderPh:'Folder (empty: your work folder)', ru_prompt:'Prompt', ru_import:'Bring my computer\'s routines', ru_importSub:'Reads your Claude Desktop scheduled tasks and your Windows scheduled tasks (nothing there is changed) and adds each here, switched off.', ru_oldOn:'The old one is still on; after it has run once in Ellipix, turn the old one off.', ru_pickTime:'Pick a time (✎) before turning it on.', ru_lastError:'The last run failed.', ru_chosenDays:'on chosen days', ru_dayShort:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'], ru_frequency:'Frequency', ru_editHint:'Edit time, frequency, scope and prompt', ru_remove:'Remove', ru_restore:'Restore', ru_removed:'Removed', ru_all:'All', ru_allSources:'All sources', ru_search:'Search routines', ru_twins:'Looks like the same job as', ru_leftOut:'What was left out and why', ru_why:{person:'you removed it', disabled:'turned off there', one_time:'ran only once', service:'background service (starts with Windows, stays there)', gone:'no longer in Claude Desktop'},
  ru_aktarilan:'Came from your old desk; paused until you turn it on.', ru_radarName:'Morning radar', ru_radarWhat:'Scans the sources of the topics you follow, scores and reports (same as Radar › Scan now).', ru_saatte:'every hour',
  ru_ad:'Name', ru_ne:'What should it do?', ru_siklik:'How often (e.g. every day)', ru_ekle:'Create', ru_sistemUyari:'This is a system job. Turning it off can stop Ellipix features (Apply, search, watcher). Sure?', ru_gecmis:'History', ru_tamam:'Saved.',
  ko_telegram:'Telegram', tg_bas:'What should reach Telegram?', tg_alt:'Everything lands in Ellipix first. Here you decide what also comes to your phone, and when. Urgent things and replies to your own messages always come.', tg_kip:'Mode', tg_bildirim:'Notification', tg_ne:'Meaning', tg_acik:'On', tg_nasil:'How', tg_anlik:'right away', tg_toplu:'in the summary', tg_kilitli:'always comes', tg_ac:'On', tg_kapali:'Off', tg_sessiz:'Quiet hours', tg_sessizAlt:'Nothing comes in quiet hours; it waits for the morning summary. Urgent can break through once a day.', tg_toplusaat:'Summary times', tg_toplusaatAlt:'comma separated, e.g. 09:00, 18:00', tg_kaydet:'Save', tg_kuyruk:'waiting for summary', tg_kim:'When you ask from the phone, who answers?', tg_kimAlt:'Local model is free and your data stays home; it never approves or decides. Cloud only if you pick it.',
  cv_bas:'Who answers', cv_on:'If the lead is away', c_yerel_usta:'Local model, lead if unsure (recommended)', c_yerel:'Local model only', c_ucretsiz:'Free cloud model', c_orta:'Mid cloud model', c_usta:'Lead (Opus)', hz_sakin:'Calm', hz_dengeli:'Balanced', hz_her_sey:'Everything', hz_ozel:'Custom', hz_sakinAlt:'Phone gets only urgent, approvals and questions; deliveries and Radar in 1-2 summaries a day.' },
tr:{ b_kontrol:'İstekler ve rutinler', n_kontrol:'<b>Yönetebildiğin her şey tek yerde.</b> İsteklerin ve durumları; her rutin açık/kapalı, saat ve kapsamıyla. Değişiklikler Uygula düğmesiyle ajana gider.',
  ko_istek:'İstekler', ko_rutin:'Rutinler', ko_fikir:'İş fikirleri',
  fk_alt:'Her fikir burada kalır; arşive yalnız sen atarsın. İstediklerini seç: Uygula ile ajana gider ve mutlaka işlenir.', fk_ne:'Ne iş', fk_para:'Kim para verir / kaynak', fk_eksik:'Bizim eksik', fk_iyi:'Nasıl daha iyi yaparız', fk_tip:'Tek seferlik mi sürekli mi', fk_deneme:'1 kısa deneme',
  fkd_fikir:'fikir', fkd_secildi:'seçildi', fkd_isleniyor:'işleniyor', fkd_ise_dondu:'işe dönüştü', fkd_olmadi:'olmadı', fk_sec:'☐ Seç', fk_secili:'☑ Seçildi', fk_arsiv:'Arşive kaldır', fk_arsivSor:'Bu fikir arşive kalksın mı? (yalnız sen yapabilirsin; silinmez)', fk_hepsi:'Hepsi', fk_acik:'Açık olanlar',
  is_alt:'Her isteğin durumuyla burada kalır; hiçbir şeyi ikinci kez anlatmazsın.', is_yeni:'+ Yeni istek', is_ph:'Ne istiyorsun? Sade yaz.', is_ekle:'Ekle',
  isd_bekliyor:'bekliyor', isd_yapiliyor:'yapılıyor', isd_yapildi:'yapıldı', isd_iptal:'iptal', is_yapildi:'Yapıldı say', is_iptal:'İptal', is_geri:'Yeniden aç', kanit:'sonuç',
  ru_alt:'Aç/kapat zamanlanmış görevi gerçekten açar/kapatır. Claude rutinleri de başlarken bu karta bakar: kapalıysa hiçbir iş yapmaz.', ru_senin:'Senin rutinlerin', ru_sistem:'Sistem görevleri',
  ru_xmasa:'X masası sabah rutini', ru_xmasaNe:'Günün X gönderilerini toplar ve taslakları hazırlar (Radar › X masası).', ru_xmasaAc:'X masasını aç', ru_hergun:'her g\u00fcn',
  ru_kuruluDegil:'bu bilgisayarda yok', ru_kosuyor:'Çalışıyor', ru_aktif:'Açık', ru_pasif:'Kapalı', ru_kapat:'Kapat', ru_ac:'Aç', ru_simdi:'▶ Şimdi çalıştır', ru_saat:'Saat', ru_kapsam:'Kapsam notu (bu sefer neye odaklansın)', ru_kaydet:'Kaydet',
  ru_son:'Son koşu', ru_sonraki:'Sonraki', ru_gercek:'Zamanlayıcı', ru_bekliyor:'zamanlayıcı güncellemesi bekliyor (ilk ajan oturumunda uygulanır)', ru_kurulacak:'ajan kuracak', ru_yeni:'+ Yeni rutin',
  tb_bas:'Tarama takipçisi', tb_alt:'Her gece 23:50 dosyalardan ölçülür (tarama_bekci.py). Hedef: üçü de 0.', tb_siz:'iptal konu sızıntısı', tb_hata:'rutin hata (24 sa)', tb_onay:'onay bekleyen komut', tb_klasor:'yanlış klasörde başlayan', tb_yok:'Takipçi henüz çalışmadı.',
  ru_haftasonu:'hafta sonu', ru_agent:'Ajan', 
  ru_saatte:'saatte bir',
  ru_ad:'Adı', ru_ne:'Ne yapsın?', ru_siklik:'Ne sıklıkla (ör. her gün)', ru_ekle:'Oluştur', ru_sistemUyari:'Bu bir sistem görevi. Kapatırsan Ellipix özellikleri durabilir (Uygula, arama, takipçi). Emin misin?', ru_gecmis:'Geçmiş', ru_tamam:'Kaydedildi.',
  ko_telegram:'Telegram', tg_bas:'Telegram\'a ne gelsin?', tg_alt:'Her şey önce Ellipix\'e düşer. Telefona da neyin, ne zaman geleceğine burada sen karar verirsin. Acil olanlar ve kendi mesajına gelen cevaplar her zaman gelir.', tg_kip:'Kip', tg_bildirim:'Bildirim', tg_ne:'Ne demek', tg_acik:'Açık', tg_nasil:'Nasıl', tg_anlik:'hemen', tg_toplu:'özette', tg_kilitli:'her zaman gelir', tg_ac:'Açık', tg_kapali:'Kapalı', tg_sessiz:'Sessiz saatler', tg_sessizAlt:'Sessiz saatte hiçbir şey gelmez, sabah özetinde bekler. Acil olan günde en çok 1 kez geçer.', tg_toplusaat:'Özet saatleri', tg_toplusaatAlt:'virgülle, ör. 09:00, 18:00', tg_kaydet:'Kaydet', tg_kuyruk:'özette bekliyor', tg_kim:'Telefondan sorunca kim cevaplasın?', tg_kimAlt:'Yerel model ücretsizdir, verin evde kalır; asla onay vermez, karar yazmaz. Bulut yalnız sen seçersen.',
  cv_bas:'Kim cevaplar', cv_on:'Ana ajan yoksa', c_yerel_usta:'Yerel model, bilemezse ana ajan (önerilen)', c_yerel:'Yalnız yerel model', c_ucretsiz:'Ücretsiz bulut model', c_orta:'Orta bulut model', c_usta:'Ana ajan (güçlü model)', hz_sakin:'Sakin', hz_dengeli:'Dengeli', hz_her_sey:'Her şey', hz_ozel:'Özel', hz_sakinAlt:'Telefona yalnız acil, onay ve soru; teslim ve Radar günde 1-2 özette.' }
});
/* 21 Oct: choosing who answers on Telegram (Today > Watch table uses it too). A change POST /api/kural (kural.cevaplayan_degistir, logged). */
window.cevaplayanSecim = tur => {
  const K = V.kural||{}, S = (K.turler||{})[tur]; if(!S) return '';
  const CV = K.cevaplayanlar||['yerel_usta','yerel','ucretsiz','orta','usta'];
  const sec = (alan, L) => `<select data-kural="${esc(tur)}" data-alan="${alan}" aria-label="${esc(T(alan==='cevaplayan'?'cv_bas':'cv_on'))}">${L.map(c=>`<option value="${c}" ${(S[alan]||(alan==='cevaplayan'?'yerel_usta':'yerel'))===c?'selected':''}>${esc(T('c_'+c))}</option>`).join('')}</select>`;
  return sec('cevaplayan', CV) + (S.cevaplayan==='usta' ? `<div class="etiket" style="margin-top:4px">${T('cv_on')}</div>${sec('on_cevaplayan', CV.filter(c=>c!=='usta'))}` : '');
};
(() => {
let isEkle = false, ruEkle = false, fkSuz = 'acik';
function fikirler(){
  const L = (V.is_fikirleri||[]).filter(x=>x.durum!=='arsiv' && (fkSuz==='hepsi' || !['ise_dondu','olmadi'].includes(x.durum)));
  const sat = (k, v) => `<div style="font-size:var(--t-3);margin-top:4px"><b>${T(k)}:</b> ${esc(v||'')}</div>`;
  return `<div class="panel"><div class="soluk" style="font-size:var(--t-4)">${T('fk_alt')}</div><div class="filtre" style="margin-top:8px"><button class="cip kucuk ${fkSuz==='acik'?'on':''}" data-fksuz="acik">${T('fk_acik')}</button><button class="cip kucuk ${fkSuz==='hepsi'?'on':''}" data-fksuz="hepsi">${T('fk_hepsi')} · ${(V.is_fikirleri||[]).filter(x=>x.durum!=='arsiv').length}</button></div></div>
    <div class="izgara">${L.map(x=>`<article class="kart"><div class="ust-sira"><span class="etiket">${esc(x.sure_tipi||'')}</span><span class="cip kucuk durgun ${x.durum==='secildi'?'an-c':x.durum==='isleniyor'?'sari-c':''}">${T('fkd_'+x.durum)}</span></div>
      <h3 style="font-size:var(--t-5)">${esc(x.baslik)}</h3>${sat('fk_ne', x.ne_is)}${sat('fk_para', x.kim_para)}${sat('fk_eksik', x.eksik)}${sat('fk_iyi', x.daha_iyi)}${sat('fk_deneme', x.deneme)}
      ${x.son_not?`<div class="sol-cizgi" style="font-size:var(--t-3);margin-top:6px">${esc(x.son_not)}</div>`:''}
      <div class="alt-sira">${x.durum==='fikir'?`<button class="cip kucuk" data-fikir="${esc(x.id)}" data-islem="sec">${T('fk_sec')}</button>`:x.durum==='secildi'?`<button class="cip kucuk an-c" data-fikir="${esc(x.id)}" data-islem="birak">${T('fk_secili')}</button>`:''}
        ${x.proje?`<button class="cip kucuk" data-projegit="${esc(x.proje)}">${T('ac')} →</button>`:''}<button class="cip kucuk" data-fikir="${esc(x.id)}" data-islem="arsiv">${T('fk_arsiv')}</button></div>
      ${typeof kartIs==='function' ? kartIs('fikir:'+x.id, x.baslik) : ''}</article>`).join('') || '<div class="bos">—</div>'}</div>`;
}
const acikKart = new Set();
// yerel/routines.py AGENTS (the agent driver's CLI list): the agent a routine starts headless
const AJANLAR = {claude_code:'Claude Code', codex:'Codex', opencode:'OpenCode'};
let ruBurada = null;  // agent apps on this computer (null: not read yet, every name is offered)
const ruKurulu = () => { if(ruBurada === null && typeof post === 'function'){ ruBurada = false; post('/api/v2/agent-connect', {islem:'liste'}).then(b => { ruBurada = b.ajanlar || false; if(ruBurada && typeof ciz === 'function') ciz(); }).catch(()=>{}); } return ruBurada; };
const ruVar = k => { const B = ruKurulu(); return !B || B.some(a => (a.kurulu||a.bagli) && a.id === (k==='claude_code'?'claude':k)); };
const agentPick = s => Object.entries(AJANLAR).map(([k,v])=>`<option value="${k}" ${s===k?'selected':''} ${ruVar(k)||s===k?'':'disabled'}>${v}${ruVar(k)?'':' · '+T('ru_kuruluDegil')}</option>`).join('') + (s===undefined?'':`<option value="" ${s?'':'selected'}>${T('ru_noAgent')}</option>`);
const isCip = d => `<span class="cip kucuk durgun ${d==='yapildi'?'an-c':d==='iptal'?'':d==='yapiliyor'?'sari-c':'kir-c'}">${T('isd_'+d)}</span>`;
function istekler(){
  const S = {yapiliyor:0, bekliyor:1, yapildi:2, iptal:3}, L = (V.istekler||[]).slice().sort((a,b)=>(S[a.durum]??9)-(S[b.durum]??9) || String(b.tarih).localeCompare(a.tarih));
  return `<div class="panel"><div class="blok-bas"><span class="soluk" style="font-size:var(--t-4)">${T('is_alt')}</span><button class="dug ikinci kucuk" data-isekle="1">${T('is_yeni')}</button></div>
    ${isEkle?`<form data-istekform="1" class="mini-form" style="margin-top:10px"><input name="metin" placeholder="${esc(T('is_ph'))}" required><button class="dug kucuk">${T('is_ekle')}</button></form>`:''}</div>
    <div class="liste">${L.map(x=>`<div class="satir"><div>${isCip(x.durum)}</div><div><div class="baslik">${esc(x.metin)}</div>
      <div class="alt">${saatTarih(x.tarih)} · ${esc(x.kaynak||'')}${x.kanit?` · ${T('kanit')}: ${esc(x.kanit)}`:''}</div></div>
      <div class="sag">${x.durum!=='yapildi'?`<button class="cip kucuk" data-istek="${esc(x.id)}" data-deger="yapildi">✓ ${T('is_yapildi')}</button>`:''}${['yapildi','iptal'].includes(x.durum)?`<button class="cip kucuk" data-istek="${esc(x.id)}" data-deger="bekliyor">${T('is_geri')}</button>`:`<button class="cip kucuk" data-istek="${esc(x.id)}" data-deger="iptal">✕ ${T('is_iptal')}</button>`}</div></div>`).join('') || '<div class="bos">—</div>'}</div>`;
}
const zaman = t => t ? saatTarih(t) : '—';
/* #457: the X desk's morning routine lives in the Radar's settings; it is listed here like any routine */
function xmasaRutin(){
  const x = V.radar_xmasa;
  if(!x || !x.kurulu) return [];
  return [{id:'xmasa', tur:'xmasa', grup:'rutin', group:'ellipix', ad:T('ru_xmasa'), ne:T('ru_xmasaNe'), siklik:T('ru_hergun'), saat:(x.ayar||{}).saat||'', aktif:!!x.rutin, son_kosu:x.saat||''}];
}
function rutinKart(r){
  if(r.tur === 'xmasa') return `<article class="kart" data-rutinkart="xmasa" style="${r.aktif?'':'opacity:.72'}">
    <div class="ust-sira"><span class="etiket">${esc(r.siklik)}${r.saat?' · '+esc(r.saat):''}</span><span class="cip kucuk durgun ${r.aktif?'an-c':'kir-c'}">${r.aktif?T('ru_aktif'):T('ru_pasif')}</span></div>
    <h3 style="font-size:var(--t-5)">${esc(r.ad)}</h3><p class="soluk" style="font-size:var(--t-3)">${esc(r.ne)}</p>
    <div style="font-size:var(--t-3)"><b>${T('ru_son')}:</b> ${zaman(r.son_kosu)}</div>
    <div class="alt-sira" style="flex-wrap:wrap;gap:6px"><button class="cip kucuk" data-ruxmasa="${r.aktif?'0':'1'}">${r.aktif?'⏸ '+T('ru_kapat'):'▶ '+T('ru_ac')}</button><button class="cip kucuk" data-ruxmasaac="1">${T('ru_xmasaAc')}</button></div>
  </article>`;
  const ac = acikKart.has(r.id), aktif = r.aktif !== false, id = esc(r.id);
  // own desk (yerel/routines.py): flags worded here, in the page's language
  if(r.hazir) r = {...r, ad:T('ru_radarName'), ne:T('ru_radarWhat')};
  if(r.aktarilan && !r.son_not) r = {...r, son_not:T('ru_aktarilan')};
  if(r.runs !== undefined && !r.gercek) r = {...r, gercek:T(r.runs?'ru_ellipix':'ru_noFrequency')};
  const gunluk = FREQS.some(([v]) => v === r.siklik && v !== 'saatte bir'), agentName = AJANLAR[r.ajan];
  const agentRow = V.own_desk && r.is !== 'radar' && !r.teklif && r.runs !== undefined;
  const twins = (r.twins||[]).map(o => esc(o.ad || o.id) + (o.group ? ` (${esc(GRUP[o.group] || o.group)})` : '')).join(', ');
  return `<article class="kart" data-rutinkart="${id}" style="${aktif?'':'opacity:.72'}">
    <div class="ust-sira"><span class="etiket">${esc(frequencyText(r))}${r.saat?' · '+esc(r.saat):''}</span><span class="cip kucuk durgun ${aktif?'an-c':'kir-c'}" data-rudurum="${aktif?'on':'off'}">${r.kosuyor?'◐ '+T('ru_kosuyor'):aktif?'● '+T('ru_aktif'):'○ '+T('ru_pasif')}</span></div>
    <h3 style="font-size:var(--t-5)">${esc(r.ad)}</h3>${r.group?`<div><span class="cip kucuk durgun" data-rugrupcip>${esc(GRUP[r.group]||r.group)}</span></div>`:''}<p class="soluk" style="font-size:var(--t-3)">${esc(r.ne||'')}</p>
    <div style="font-size:var(--t-3)"><b>${T('ru_son')}:</b> ${zaman(r.son_kosu)}${r.son_not?` · ${esc(kisalt(r.son_not,140))}`:''}</div>
    <div style="font-size:var(--t-3);margin-top:2px"><b>${T('ru_gercek')}:</b> ${esc(r.gercek||'—')}${r.sonraki?` · ${T('ru_sonraki')}: ${zaman(r.sonraki)}`:''}</div>
    ${r.durum==='bekliyor'?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:6px">${T('ru_bekliyor')}</div>`:r.durum==='kurulacak'?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:6px">${T('ru_kurulacak')}</div>`:''}
    ${agentRow?`<div class="mini-form" style="margin-top:6px" data-ruajansatir><select data-rutinajan="${id}" aria-label="${T('ru_agent')}">${agentPick(r.ajan||'')}</select><input id="rf-${id}" value="${esc(r.klasor||'')}" placeholder="${esc(T('ru_folderPh'))}" aria-label="${T('ru_folder')}"><button class="dug ikinci kucuk" data-rutinklasor="${id}">${T('ru_folder')} · ${T('ru_kaydet')}</button></div>`
      : r.runs !== undefined && r.is !== 'radar' && !r.teklif?`<div class="soluk" style="font-size:var(--t-3)"><b>${T('ru_agent')}:</b> ${esc(agentName||T('ru_noAgent'))}${r.klasor?` · <b>${T('ru_folder')}:</b> ${esc(r.klasor)}`:''}</div>`:''}
    ${r.last_status==='hata'?`<div class="sol-cizgi kir-c" style="font-size:var(--t-3);margin-top:6px">${T('ru_lastError')}</div>`:''}
    ${r.needs_time?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:6px">${T('ru_pickTime')}</div>`:''}
    ${r.old_still_on?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:6px">${T('ru_oldOn')}</div>`:''}
    ${twins?`<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-top:6px" data-rubenzer>${T('ru_twins')}: ${twins}</div>`:''}
    ${r.kapsam?`<div class="sol-cizgi an-c" style="font-size:var(--t-3);margin-top:6px">${esc(r.kapsam)}</div>`:''}
    <div class="alt-sira" style="flex-wrap:wrap;gap:6px">${r.teklif && !r.runs ? '' : `<button class="cip kucuk" data-rutin="${id}" data-islem="${aktif?'pasif':'aktif'}" data-sistem="${r.grup==='sistem'?1:''}">${aktif?'⏸ '+T('ru_kapat'):'▶ '+T('ru_ac')}</button>`}
      ${r.tur==='windows'||r.runs?`<button class="cip kucuk" data-rutin="${id}" data-islem="calistir">${T('ru_simdi')}</button>`:''}
      <button class="cip kucuk" data-rutinac="${id}" aria-label="${esc(T('ru_editHint'))}">✎</button>
      ${V.own_desk && r.removable?`<button class="cip kucuk" data-rutin="${id}" data-islem="remove">${T('ru_remove')}</button>`:''}</div>
    ${ac?`<div style="margin-top:8px">${V.own_desk && !r.teklif?`<div class="mini-form"><select id="rq-${id}" aria-label="${esc(T('ru_siklik'))}">${FREQS.map(([v,k])=>`<option value="${v}" ${r.siklik===v?'selected':''}>${T(k)}</option>`).join('')}</select>${dayPicker('rd-'+r.id, r.weekdays)}<button class="dug kucuk" data-rutinsiklik="${id}">${T('ru_frequency')} · ${T('ru_kaydet')}</button></div>`:''}
      ${gunluk||V.own_desk?`<div class="mini-form" style="margin-top:6px"><input type="time" id="rs-${id}" value="${esc(r.saat||'')}" aria-label="${T('ru_saat')}"><button class="dug kucuk" data-rutinsaat="${id}">${T('ru_saat')} · ${T('ru_kaydet')}</button></div>`:''}
      <textarea id="rk-${id}" rows="2" placeholder="${esc(T('ru_kapsam'))}" style="width:100%;box-sizing:border-box;margin-top:6px">${esc(r.kapsam||'')}</textarea><button class="dug kucuk" data-rutinkapsam="${id}" style="margin-top:4px">${T('ru_kaydet')}</button>
      ${r.istem?`<details style="margin-top:6px"><summary class="etiket">${T('ru_prompt')}</summary><div class="soluk" style="font-size:var(--t-3);white-space:pre-wrap">${esc(kisalt(r.istem,1200))}</div></details>`:''}
      ${(r.gecmis||[]).length?`<details style="margin-top:6px"><summary class="etiket">${T('ru_gecmis')}</summary>${r.gecmis.slice(-8).reverse().map(g=>`<div class="soluk" style="font-size:var(--t-3)">${zaman(g.tarih)} · ${esc(g.kim||'')} · ${esc(g.ne||'')}</div>`).join('')}</details>`:''}</div>`:''}
  </article>`;
}
// yerel/routines.py frequencies (stored words) and their plain names; "days" carries weekdays [0 = Monday]
const FREQS = [['her g\u00fcn','ru_hergun'], ['hafta i\u00e7i','ru_haftaici'], ['hafta sonu','ru_haftasonu'], ['days','ru_chosenDays'], ['saatte bir','ru_saatte']];
const GRUP = {claude_desktop:'Claude Desktop', claude_code:'Claude Code', windows:'Windows', ellipix:'Ellipix'};
const dayNames = w => (w||[]).map(d => (T('ru_dayShort')||[])[d] || d).join(', ');
function frequencyText(r){
  if(r.siklik === 'days') return dayNames(r.weekdays);
  const f = FREQS.find(([v]) => v === r.siklik);
  return f ? T(f[1]) : r.siklik || '';
}
const dayPicker = (pre, w) => `<span class="filtre" style="margin:0" role="group" aria-label="${esc(T('ru_chosenDays'))}">${(T('ru_dayShort')||[]).map((ad, d) => `<label class="cip kucuk"><input type="checkbox" name="weekdays" class="${esc(pre)}" value="${d}" ${(w||[]).includes(d)?'checked':''}> ${esc(ad)}</label>`).join('')}</span>`;
const pickedDays = pre => [...document.querySelectorAll('input.'+CSS.escape(pre)+':checked')].map(i => i.value).join(',');
let ruFilter = 'all', ruSource = '', ruSearch = '', ruReport = null;
function ruRemovedRow(r){
  const why = r.removed && r.removed.reason;
  return `<div class="satir" data-rukaldirilan="${esc(r.id)}"><div><span class="cip kucuk durgun">${esc(GRUP[r.group]||'')}</span></div><div><div class="baslik">${esc(r.ad||r.id)}</div>
    <div class="alt">${zaman(r.removed && r.removed.at)}${why?' · '+esc((T('ru_why')||{})[why]||why):''}</div></div>
    <div class="sag"><button class="cip kucuk" data-rutin="${esc(r.id)}" data-islem="restore">${T('ru_restore')}</button></div></div>`;
}
function ruGrid(){
  const R = [...(V.rutinler||[]), ...xmasaRutin()].filter(r=>r.grup!=='sistem');
  const q = ruSearch.trim().toLocaleLowerCase();
  const L = R.filter(r => (!ruSource || r.group === ruSource) && (!q || `${r.ad||''} ${r.ne||''}`.toLocaleLowerCase().includes(q)));
  const gone = L.filter(r => r.removed), live = L.filter(r => !r.removed);
  const shown = ruFilter === 'on' ? live.filter(r => r.aktif !== false) : ruFilter === 'off' ? live.filter(r => r.aktif === false) : ruFilter === 'removed' ? [] : live;
  shown.sort((a, b) => (b.aktif !== false) - (a.aktif !== false) || String(a.sonraki||'~').localeCompare(String(b.sonraki||'~')) || String(a.ad||'').localeCompare(String(b.ad||'')));
  return `${ruFilter !== 'removed' ? `<div class="izgara">${shown.map(rutinKart).join('') || '<div class="bos">—</div>'}</div>` : ''}
    ${gone.length && (ruFilter === 'all' || ruFilter === 'removed') ? `<div class="b-kucuk" style="margin:18px 0 8px" data-rukaldirilanlar>${T('ru_removed')} · ${gone.length}</div><div class="liste">${gone.map(ruRemovedRow).join('')}</div>` : ''}`;
}
function telegram(){
  const G = V.telegram_tercih;
  if(!G || G.hata) return `<div class="panel soluk">${esc((G&&G.hata)||'—')}</div>`;
  const tn = G.tanim||{}, KT = G.kategoriler||{};
  const satir = k => { const d = tn[k]||{}, c = KT[k]||{};
    return `<tr><td><b>${esc(d.ad||k)}</b></td><td class="soluk">${esc(d.aciklama||'')}</td>
      <td>${d.kilitli?`<span class="cip kucuk an-c">${T('tg_kilitli')}</span>`:`<button class="cip kucuk ${c.acik?'an-c':''}" data-tgkat="${esc(k)}" data-tgdeger="${c.acik?'0':'1'}" aria-pressed="${c.acik?'true':'false'}">${c.acik?T('tg_ac'):T('tg_kapali')}</button>`}</td>
      <td>${d.kilitli||!c.acik?'—':`<select data-tgkip="${esc(k)}" aria-label="${T('tg_nasil')}"><option value="anlik" ${c.kip==='anlik'?'selected':''}>${T('tg_anlik')}</option><option value="toplu" ${c.kip==='toplu'?'selected':''}>${T('tg_toplu')}</option></select>`}</td></tr>`; };
  const s = G.sessiz||{};
  return `<div class="panel"><div class="b-orta">${T('tg_bas')}</div><div class="soluk" style="font-size:var(--t-4);margin-top:4px">${T('tg_alt')}</div>
    <div class="filtre" style="margin-top:12px"><span class="etiket">${T('tg_kip')}:</span>${['sakin','dengeli','her_sey'].map(h=>`<button class="cip kucuk ${G.hazir===h?'on':''}" data-tghazir="${h}">${T('hz_'+h)}</button>`).join('')}${G.hazir==='ozel'?`<span class="cip kucuk durgun">${T('hz_ozel')}</span>`:''}</div>
    <div class="soluk" style="font-size:var(--t-3);margin-top:4px">${T('hz_sakinAlt')}</div>
    <div class="tablo" style="margin-top:12px"><table><tr><th>${T('tg_bildirim')}</th><th>${T('tg_ne')}</th><th>${T('tg_acik')}</th><th>${T('tg_nasil')}</th></tr>${Object.keys(tn).map(satir).join('')}</table></div>
    <div style="margin-top:14px"><b>${T('tg_sessiz')}</b> <button class="cip kucuk ${s.acik?'an-c':''}" data-tgsessiz="${s.acik?'0':'1'}">${s.acik?T('tg_ac'):T('tg_kapali')}</button>
      <div class="mini-form" style="margin-top:6px"><input type="time" id="tg-bas" value="${esc(s.bas||'23:00')}" aria-label="${T('tg_sessiz')} 1"><input type="time" id="tg-bit" value="${esc(s.bit||'08:00')}" aria-label="${T('tg_sessiz')} 2"><button class="dug kucuk" data-tgsessizsaat="1">${T('tg_kaydet')}</button></div>
      <div class="soluk" style="font-size:var(--t-3)">${T('tg_sessizAlt')}</div></div>
    <div style="margin-top:14px"><b>${T('tg_toplusaat')}</b> <span class="soluk" style="font-size:var(--t-3)">${T('tg_toplusaatAlt')}</span>${G.kuyruk?` · <span class="cip kucuk durgun">${G.kuyruk} ${T('tg_kuyruk')}</span>`:''}
      <div class="mini-form" style="margin-top:6px"><input id="tg-toplu" value="${esc((G.toplu_saatler||[]).join(', '))}" aria-label="${T('tg_toplusaat')}"><button class="dug kucuk" data-tgtoplu="1">${T('tg_kaydet')}</button></div></div></div>
  <div class="panel" style="margin-top:12px"><div class="b-kucuk">${T('tg_kim')}</div><div class="soluk" style="font-size:var(--t-3);margin-top:4px">${T('tg_kimAlt')}</div>
    <div class="tablo" style="margin-top:10px"><table>${['telegram_soru','telegram_is'].map(t=>`<tr><td class="olay-hucre"><b>${esc((T('olay')||{})[t]||t.replace(/_/g,' '))}</b></td><td>${cevaplayanSecim(t)}</td></tr>`).join('')}</table></div></div>`;
}
function bekci(){
  const B = V.tarama_bekci;
  if(!B) return `<div class="panel soluk">${T('tb_yok')}</div>`;
  const s = (n, ad) => `<span class="cip ${n?'kir-c':''}" style="margin-right:6px"><b>${n}</b> ${T(ad)}</span>`;
  return `<div class="panel"><div class="blok-bas"><b>${T('tb_bas')}</b><span class="soluk" style="font-size:var(--t-3)">${zaman(B.zaman)}</span></div>
    <div style="margin:8px 0">${s(B.sizinti,'tb_siz')}${s(B.rutin_hata,'tb_hata')}${s(B.onay_bekleyen,'tb_onay')}${(B.yanlis_klasor||[]).length?`<span class="cip kir-c">${T('tb_klasor')}: ${esc(B.yanlis_klasor.join(', '))}</span>`:''}</div>
    <div class="soluk" style="font-size:var(--t-3)">${T('tb_alt')}</div>
    ${(B.ornek||[]).length?`<details style="margin-top:6px"><summary class="etiket">…</summary>${B.ornek.map(x=>`<div class="soluk" style="font-size:var(--t-3)">${esc(x)}</div>`).join('')}</details>`:''}</div>`;
}
function rutinler(){
  const R = [...(V.rutinler||[]), ...xmasaRutin()], S = R.filter(r=>r.grup==='sistem'), M = R.filter(r=>r.grup!=='sistem');
  const live = M.filter(r=>!r.removed), on = live.filter(r=>r.aktif!==false).length, groups = [...new Set(M.map(r=>r.group).filter(Boolean))];
  const chip = (k, ad, n) => `<button class="cip kucuk ${ruFilter===k?'on':''}" data-rusuz="${k}" aria-pressed="${ruFilter===k}">${T(ad)} · ${n}</button>`;
  const left = ruReport && ruReport.left || [];
  return `<div class="panel"><div class="blok-bas"><span class="soluk" style="font-size:var(--t-4)">${T(V.own_desk?'ru_subLocal':'ru_alt')}</span><span>${V.own_desk?`<button class="dug ikinci kucuk" data-rugetir="1" title="${esc(T('ru_importSub'))}">${T('ru_import')}</button> `:''}<button class="dug ikinci kucuk" data-ruekle="1">${T('ru_yeni')}</button></span></div>
      ${ruEkle?`<form data-rutinform="1" class="ekle-form" style="margin-top:10px"><input name="ad" placeholder="${esc(T('ru_ad'))}" required><input name="ne" placeholder="${esc(T('ru_ne'))}" required>${V.own_desk?`<select name="siklik" aria-label="${esc(T('ru_siklik'))}">${FREQS.map(([v,k])=>`<option value="${v}">${T(k)}</option>`).join('')}</select>${dayPicker('ru-yeni-gun', [])}`:`<input name="siklik" placeholder="${esc(T('ru_siklik'))}" value="her gün">`}<input name="saat" type="time" aria-label="${T('ru_saat')}">${V.own_desk?`<select name="is" aria-label="${T('ru_is')}">${agentPick()}<option value="ajan">${T('ru_workAgent')}</option><option value="radar">${T('ru_isRadar')}</option></select><input name="klasor" placeholder="${esc(T('ru_folderPh'))}" aria-label="${T('ru_folder')}">`:''}<button class="dug kucuk">${T('ru_ekle')}</button></form>`:''}
      ${ruReport?`<div class="sol-cizgi an-c" role="status" data-ruozet style="margin-top:10px">${esc(ruReport.not||'')}${left.length?`<details><summary class="etiket">${T('ru_leftOut')}</summary><ul style="margin:4px 0 0 18px">${left.map(x=>`<li>${esc(x.name)} · ${esc(GRUP[x.source]||x.source)} · ${esc((T('ru_why')||{})[x.reason]||x.reason)}</li>`).join('')}</ul></details>`:''}</div>`:''}
      ${V.rutin_hata?`<div class="sol-cizgi kir-c">${esc(V.rutin_hata)}</div>`:''}</div>
    ${V.tarama_bekci||kurucuMu()?`<div style="margin-top:12px">${bekci()}</div>`:''}
    <div class="b-kucuk" style="margin:14px 0 8px">${T('ru_senin')}</div>
    <div class="filtre" data-rufiltre>${chip('all','ru_all',live.length)}${chip('on','ru_aktif',on)}${chip('off','ru_pasif',live.length-on)}${chip('removed','ru_removed',M.length-live.length)}</div>
    ${groups.length>1?`<div class="filtre"><button class="cip kucuk ${ruSource?'':'on'}" data-rugrup="">${T('ru_allSources')}</button>${groups.map(g=>`<button class="cip kucuk ${ruSource===g?'on':''}" data-rugrup="${esc(g)}">${esc(GRUP[g]||g)} · ${live.filter(r=>r.group===g).length}</button>`).join('')}</div>`:''}
    <div class="mini-form" style="margin:0 0 12px"><input id="ru-ara" placeholder="${esc(T('ru_search'))}" value="${esc(ruSearch)}" autocomplete="off" aria-label="${esc(T('ru_search'))}"></div>
    <div id="ru-izgara">${ruGrid()}</div>
    ${S.length?`<div class="b-kucuk" style="margin:18px 0 8px">${T('ru_sistem')}</div><div class="izgara">${S.map(rutinKart).join('')}</div>`:''}`;
}
async function yaz(ne, govde, then){ try{ const j = await post('/api/v2/layout/'+ne, govde); if(then) then(j); tost(j.not || T('ru_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } }
BOLUM.kontrol = {
  alt: [['istekler','ko_istek'],['fikirler','ko_fikir'],['rutinler','ko_rutin'],['telegram','ko_telegram']].filter(([k]) => k !== 'telegram' || window.TELEGRAM_ACIK),
  rozet: () => (V.istekler||[]).filter(x=>x.durum==='bekliyor').length,
  sayac: k => k==='istekler' ? (V.istekler||[]).filter(x=>['bekliyor','yapiliyor'].includes(x.durum)).length : k==='rutinler' ? (V.rutinler||[]).filter(r=>r.durum!=='uygulandi').length : 0,
  ciz(a){ return bolumBas('kontrol') + (a==='rutinler' ? rutinler() : a==='fikirler' ? fikirler() : a==='telegram' && window.TELEGRAM_ACIK ? telegram() : istekler()); },
  async tikla(e, t){
    const d = t.dataset;
    if(d.isekle){ isEkle = !isEkle; await ciz(); const i = document.querySelector('[data-istekform] input'); if(i) i.focus(); return; }
    if(d.ruekle){ ruEkle = !ruEkle; await ciz(); const i = document.querySelector('[data-rutinform] input'); if(i) i.focus(); return; }
    if(d.istek){ let n = ''; if(d.deger==='iptal'){ n = prompt((A.dil==='tr'?'Neden? (kısa yaz; ajan bundan öğrenir)':'Why? (short; the agent learns from it)')); if(!n || n.trim().length<3) return; } return yaz('istek', {islem:'durum', id:d.istek, durum:d.deger, neden:n||''}); }
    if(d.fksuz){ fkSuz = d.fksuz; return ciz(); }
    if(d.fikir){ let n = ''; if(d.islem==='arsiv'){ n = prompt(T('fk_arsivSor') + '\n' + (A.dil==='tr'?'Neden? (kısa yaz; ajan bundan öğrenir)':'Why? (short; the agent learns from it)')); if(!n || n.trim().length<3) return; } return yaz('fikir', {id:d.fikir, islem:d.islem, neden:n||''}); }
    if(d.ruxmasa){ try{ await post('/api/v2/radar/x-desk/settings', {rutin: d.ruxmasa === '1'}); tost(T('ru_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    if(d.ruxmasaac) return git('radar', 'xmasa');
    if(d.rutinac){ acikKart.has(d.rutinac) ? acikKart.delete(d.rutinac) : acikKart.add(d.rutinac); return ciz(); }
    if(d.rutin){ if(d.islem==='pasif' && d.sistem && !confirm(T('ru_sistemUyari'))) return; return yaz('rutin', {id:d.rutin, islem:d.islem}); }
    if(d.rugetir) return yaz('rutin', {islem:'getir'}, j => { ruReport = j; });
    if(d.rusuz){ ruFilter = d.rusuz; return ciz(); }
    if(d.rugrup !== undefined){ ruSource = d.rugrup; return ciz(); }
    if(d.rutinsiklik) return yaz('rutin', {id:d.rutinsiklik, islem:'frequency', siklik:(document.getElementById('rq-'+d.rutinsiklik)||{}).value||'', weekdays:pickedDays('rd-'+d.rutinsiklik)});
    if(d.rutinklasor) return yaz('rutin', {id:d.rutinklasor, islem:'klasor', deger:(document.getElementById('rf-'+d.rutinklasor)||{}).value||''});
    if(d.rutinsaat) return yaz('rutin', {id:d.rutinsaat, islem:'saat', deger:(document.getElementById('rs-'+d.rutinsaat)||{}).value||''});
    if(d.tghazir) return yaz('telegram', {alan:'hazir', deger:d.tghazir});
    if(d.tgkat) return yaz('telegram', {alan:'kat:'+d.tgkat+':acik', deger:d.tgdeger==='1'});
    if(d.tgsessiz) return yaz('telegram', {alan:'sessiz:acik', deger:d.tgsessiz==='1'});
    if(d.tgsessizsaat){ await yaz('telegram', {alan:'sessiz:bas', deger:(document.getElementById('tg-bas')||{}).value||''}); return yaz('telegram', {alan:'sessiz:bit', deger:(document.getElementById('tg-bit')||{}).value||''}); }
    if(d.tgtoplu) return yaz('telegram', {alan:'toplu_saatler', deger:(document.getElementById('tg-toplu')||{}).value||''});
    if(d.rutinkapsam) return yaz('rutin', {id:d.rutinkapsam, islem:'kapsam', deger:(document.getElementById('rk-'+d.rutinkapsam)||{}).value||''});
  },
  girdi(e){ if(e.target.id==='ru-ara'){ ruSearch = e.target.value; const g = document.getElementById('ru-izgara'); if(g) g.innerHTML = ruGrid(); } },
  async degisti(e){
    const k = e.target.closest('select[data-kural]');
    if(k){ try{ await post('/api/kural', {tur:k.dataset.kural, alan:k.dataset.alan, deger:k.value}); tost(T('ru_tamam')); await tazele(true); }catch(err){ tost(err.message||T('hata')); } return; }
    const s = e.target.closest('select[data-tgkip]');
    if(s) return yaz('telegram', {alan:'kat:'+s.dataset.tgkip+':kip', deger:s.value});
    const a = e.target.closest('select[data-rutinajan]');
    if(a) return yaz('rutin', {id:a.dataset.rutinajan, islem:'ajan', deger:a.value});
  },
  async gonder(e){
    const f = e.target;
    if(f.matches('[data-istekform]')){ isEkle = false; return yaz('istek', {islem:'ekle', metin:new FormData(f).get('metin')}); }
    if(f.matches('[data-rutinform]')){ ruEkle = false; const fd = new FormData(f); return yaz('rutin', {islem:'yeni', ...Object.fromEntries(fd.entries()), weekdays:fd.getAll('weekdays').join(',')}); }
  }
};
/* 28 Oct owner ("how do I bring my routine scans over here?"): the routines page is a tab of Radar for everyone;
   Kontrol (requests, ideas) stays in the founder view. Same cards, same writes. */
BOLUM.rutinler = { sozluk:'kontrol', ciz: () => bolumBas('rutinler') + rutinler(), tikla: BOLUM.kontrol.tikla, degisti: BOLUM.kontrol.degisti, girdi: BOLUM.kontrol.girdi, gonder: BOLUM.kontrol.gonder };
SEKME_EV.rutinler = 'radar';
SEKME_EK.radar = [...(SEKME_EK.radar||[]), [99, 'rutinler', 'b_rutinler']];
})();
