/* Ellipix · Connections › Agent desk (d1, d7, d10): the one executor gate on screen (pano_core.dispatch).
   Who runs the work (your own agent app, your API key, a model on this computer), the care setting, the sign-in way
   of each agent app with the honest line about plans, the verified version, the quota bar when the app reports it,
   a live session (chat, tool calls, approval cards with Allow / Deny, Stop) and the agent cards waiting to run.
   Ends: /api/v2/executor*, approvals through /api/v2/approval (the same cards as Today). */
sozlukEkle({
tr:{ y_netAcik:'İnternet izni açık: ajanların senin girişinle dışarı çıkabilir.', y_netKapat:'İnternet iznini kapat', y_perde:'Perde arkası', y_perdeBos:'Sessiz şimdilik. Araç çağrıları burada durur, sohbetine karışmaz.' },
en:{ y_netAcik:'Internet permission is on: your agents may go online with your sign-in.', y_netKapat:'Turn internet permission off', y_perde:'Behind the scenes', y_perdeBos:'Quiet for now. Tool calls stay here, out of your conversation.', y_bas:'Agent desk', y_ne:'Who does the work? The agent you choose works in your work folder. Writing, commands and sending outside follow that connection\'s permission settings; anything set to "ask first" shows up here and on Today as an approval card.',
  y_ozen:'Care', y_oz_hizli:'Fast', y_oz_dengeli:'Balanced', y_oz_en_iyisi:'Best',
  y_ozNe:{hizli:'The fastest, cheapest way: a model call first, the cheapest class. Answers stay short.', dengeli:'Your own full agent first (the app on this computer), else your key. Medium-length answers.', en_iyisi:'The strongest way first: your own agent, then your strongest model. Answers can be long and may cost more.'},
  y_takilar:'Who can run it', y_t_cli:'Agent app on this computer', y_t_api:'Your own API key', y_t_yerel:'Model on this computer',
  y_hazir:'ready', y_kullan:'Use this', y_secili:'chosen', y_otomatik:'Automatic choice',
  y_neden:{bagla:'Connect it first in the Agents tab: its permission settings and Ellipix tools come with that connection.', kimlik:'Choose how it signs in: your API key or your own sign-in.', dis_ag:'Outside network is off in this copy. It works once you turn it on in Settings.', izin_kapali:'Giving work to this connection is off.', test_hata:'The last connection test failed.', yok:'Not found.'},
  y_surum:v=>`version ${v}`, y_dogru:'verified version', y_dogruDegil:v=>v?`not verified (verified: ${v})`:'no live test run yet',
  y_kimlik:'Sign-in', y_k_oturum:'My own sign-in (the app\'s own session)', y_k_anahtar:ad=>`API key: ${ad}`, y_k_sec:'Choose',
  y_uyariAbonelik:'This session may count against your plan or Anthropic\'s extra usage. The certainly allowed way is an API key.',
  st_all:'Stop all', st_running:n=>`${n} agent${n===1?'':'s'} working`, st_ask:n=>`${n} running agent${n===1?'':'s'} stop now. No job is lost: each card says it stopped, and you can go on from where it was.`, st_cancel:'Keep working', st_close:'Close', st_done:n=>`${n} agent${n===1?'':'s'} stopped. The jobs wait; go on when you like.`, st_stopped:n=>`${n} job${n===1?'':'s'} stopped, going on from where it was when you say`, st_goOn:'Go on', st_wentOn:'Going on from where it stopped.', st_cardLine:a=>`Stopped while ${a} was working. It goes on from where it was.`, y_teslim_stopped:'Stopped. Nothing is lost; the job goes on from where it was when you say.',
  dr_button:'Try first', dr_title:b=>`Try first: ${b}`, dr_honest:'Nothing ran and nothing changed. This list is read from the card and the rules.', dr_reading:'Reading the card…', dr_who:'Who does it', dr_nobody:'Nobody is ready yet.', dr_steps:'What it is told to do', dr_stepPlain:b=>`Do this job: ${b}. Then say what it produced and where.`, dr_done:'When it counts as done', dr_tools:'Tools', dr_locks:'What holds it', dr_locked:b=>b?`Waits for: ${b}`:'Waits for the step before it', dr_private:'Private work: runs only on a model on this computer', dr_where:'Where the files go', dr_folder:p=>`Works in: ${p}`, dr_noFolder:'No folder is chosen yet', dr_outputs:p=>`Its outputs: ${p}`, dr_delivery:p=>`The delivery: ${p}`, dr_asks:'Where you are asked', dr_askWrite:'Before it does work', dr_noWrite:'Doing work is off for this connection', dr_mayWrite:'It does work without asking', dr_noSend:'Sending outside is off for this connection', dr_askAlways:'Deleting, paying and sending outside are always asked', dr_accept:'At the end you accept or send it back', dr_none:'None written', dr_connected:'connected', dr_notConnected:'not connected', dr_notInstalled:'not installed', dr_askAgent:'Ask the agent too', dr_askNote:'The agent reads only and changes nothing here; this uses your own plan or key.', dr_asking:'The agent is writing its plan…', dr_agentPlan:"The agent's plan", dr_agentWord:'This is what the agent says it would do. Nobody checked it; a real run can go differently.', dr_noAnswer:'The agent wrote no plan.',
  y_uyariYarim:'The answer is unfinished: it reached the answer limit of your care setting. For longer answers pick "Best" in Settings › Care.',
  y_uyariFiyat:'We do not know this model\'s price, so your daily spending limit could not count this call. Enter the agent\'s price in Connections and the limit counts it too.',
y_sessiz:n=>`The agent has said nothing for ${n} min. It may be waiting on its provider; it is stopped at 15 min and told here.`, y_red_LEASE_LOST:'The delivery did not land: someone else took this card meanwhile. The files stay in the folder.', y_red_kota:'Its provider refused: the usage limit is reached. Nothing more will happen on this run. Wait for the limit to reset, or connect another agent or a key in Connections.', y_red_giris:'Its provider refused: it is not signed in or the key is wrong. Sign in to the app again, or check the key in Connections.', y_red_donmus:'It said nothing for 15 minutes, so the desk stopped it. The card is back in the queue.',
    y_uyariSaltOkur:'This app cannot ask questions while it runs: unless the connection\'s "do work" is "allow", it only reads and writes no file.',
  y_skillWarning:'This agent has no Ellipix skills, or old ones; it works from the card\'s instructions alone.',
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
  y_kartlar:'Agent work waiting in the queue', y_kartYok:'No agent work in the queue.', y_kilitli:'Waits for the step before it', y_yurut:'Run on the desk', y_hata:'That did not work', y_proje:ad=>`Project: ${ad}`, y_projeKapat:'All projects', y_projeIsYok:'No agent work queued in this project.',
  y_ayrinti:'Details', y_ozet_kart:b=>`The agent was given this job: ${b}`, y_ozet_devam:b=>`Going on from where it stopped: ${b}`, y_ozet_rutin:b=>`Routine running: ${b}`, y_ozet_genel:'The agent was given a short task.', y_ozet_olcut:s=>`We will judge it by: ${s}`, y_ozet_yer:'It puts the result in the project folder.', y_ic:'Full instructions sent to the agent (English)',
  y_arac_okudu:'Read', y_arac_yazdi:'Wrote', y_arac_komut:'Ran a command', y_arac_ellipix:'Used an Ellipix tool', y_arac_web:'Looked on the web', y_arac_diger:'Used a tool', y_arac_olmadi:'That step did not work.',
  y_tek_kota:ad=>`${ad} hit its usage limit. Your job is not lost: it stays here and goes on by itself when the limit opens.`, y_tek_giris:ad=>`${ad} needs you to sign in. Connect it again in Connections > Agents, then run the job again.`, y_tek_model:ad=>`${ad} could not find the chosen model. Pick another one in Connections > Agents.`, y_tek_ag:ad=>`${ad} could not be reached because of a network problem. The job is tried again by itself.`, y_tek_donmus:ad=>`${ad} went silent for a long time, so it was stopped. The job is tried again by itself.`, y_tek_diger:ad=>`${ad} could not finish. See the details.`,
  y_bek_baslik:'Waiting jobs', y_bek_simdi:'Try now', y_bek_vazgec:'Give up', y_bek_ne:(ad,kod)=>({kota:`${ad}: usage limit`, ag:`${ad}: network problem`, donmus:`${ad}: went silent`, kesildi:'The desk closed while it ran', giris:`${ad}: needs a sign-in`, model:`${ad}: model not found`}[kod] || `${ad}: could not finish`), y_bek_saat:s=>`it tries again at ${s}`, y_bek_sende:'it needs you: try it now, or give it up', y_bek_yedek:ad=>`${ad} takes it over`,
  y_teslim_bekliyor:'The job is waiting; nothing is lost. It goes on by itself.', y_teslim_sende:'The job is waiting for you: see Waiting jobs below.', y_teslim_kanitsiz:'No file was named as the result, so the card was not delivered; it is back in the queue.',
  y_kip:'Approval', y_kip_elle:'Manual', y_kip_otomatik:'Automatic', y_kip_ne:{elle:'Before doing work the agent asks you here. Deleting, paying and sending outside are always asked.', otomatik:'The agent does the work without stopping. Deleting, paying and sending outside are always asked.'}, y_onayOnce:ad=>`${ad} asks before it starts`, y_kesildi:'Stopped when the desk closed.' }
});
(() => {
const Y = (k, ...x) => { const s = YEREL.yurutucu || {}, v = (s[A.dil] || {})[k] ?? (s.en || {})[k] ?? k; return typeof v === 'function' ? v(...x) : v; };
const YN = (k, a) => { const o = Y(k); return (o && typeof o === 'object' && o[a]) || a; };
let v = null, ot = null, oturum = '', mesaj = '', tik = null, gizliDegil = false, otoBagli = false, perdeSecim = yerel.al('y-perde');
const perdeAcik = () => perdeSecim ? perdeSecim !== '0' : !document.documentElement.hasAttribute('data-yalniz');  // "only when needed" starts it folded; the person's own choice stands
const PERDE = new Set(['arac', 'arac_sonuc']);  // tool calls stay behind the scenes, never in the conversation
const AYRINTI = new Set();  // the 700 ms redraw rebuilds the log: a box the person opened stays open
document.addEventListener('toggle', e => { const a = e.target.dataset && e.target.dataset.yrayrinti; if(a === undefined) return; if(e.target.open) AYRINTI.add(a); else AYRINTI.delete(a); }, true);
document.addEventListener('toggle', e => { if(e.target.matches && e.target.matches('[data-yrperde]') && e.target.open !== perdeAcik()){ perdeSecim = e.target.open ? '1' : '0'; yerel.koy('y-perde', perdeSecim); } }, true);
const yenile = () => { if(sekme === 'baglantilar' && altSecili('baglantilar') === 'masa') ciz(); };
async function zarf(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(() => ({}));
  // J3: the envelope keeps these under data, beside error: read from error.data, the words and the recipe never showed
  if(!j.ok){ const w = (j.data || {}).words, e = new Error((w && w[A.dil]) || humanError((j.error || {}).message) || Y('y_hata')); e.veri = j.data || {}; throw e; }
  return j.data;
}
async function yukle(){ try{ v = await zarf('/api/v2/executor'); }catch(e){ v = null; mesaj = humanError(e.message); }
  // a reload or a return to this tab finds the latest run again, as the person left it (Y16)
  const son = v && !oturum && !otoBagli ? (v.oturumlar || []).slice(-1)[0] : null; otoBagli = otoBagli || !!v;
  if(son){ oturum = son.oturum; izlemeyeBasla(); }
  yenile(); }
async function izle(){
  if(!oturum) return;
  try{ ot = await zarf('/api/v2/executor/events?oturum=' + encodeURIComponent(oturum) + '&sonra=0'); }catch(_){ clearInterval(tik); tik = null; }
  if(ot && ['bitti','durdu','hata','hazir','kesildi'].includes(ot.durum) && tik){ clearInterval(tik); tik = null; yukle(); }
  yenile();
  for(const id of ['y-log', 'y-perde']){ const log = document.getElementById(id); if(log) log.scrollTop = log.scrollHeight; }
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
  const durum = t.hazir ? `<span class="cip kucuk durgun an-c" style="white-space:nowrap">${Y('y_hazir')}</span>` : `<span class="soluk" style="font-size:var(--t-3)">${esc(YN('y_neden', t.neden))}</span>${t.neden === 'dis_ag' ? ` <button class="dug kucuk" data-yrnet="${esc(t.id)}">${esc(T('ckKurDisAg', t.ad))}</button>` : ''}`;
  return `<div class="satir" style="display:block" data-yrtaki="${esc(t.id)}"><div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><div><div class="baslik">${esc(t.ad)}${t.model?` <span class="soluk">· ${esc(t.model)}</span>`:''}</div><div class="soluk" style="font-size:var(--t-3)">${esc(turAd(t))}</div></div><div style="display:flex;gap:8px;align-items:center">${durum}${kul}</div></div>${ek}</div>`;
}
function tarif(L){
  return `<div class="panel" style="margin-top:12px" data-yrtarif><div class="baslik">${Y('y_tarifBas')}</div><p class="soluk" style="margin:4px 0 8px">${Y('y_tarifNe')}</p><ol style="margin:0;padding-left:20px">${(L||[]).map(x => `<li style="margin:4px 0">${esc(YN('y_tarif', x.yol))} ${x.yer?`<button class="metin-dug" data-git="${esc(x.yer.split('/')[0])}" ${x.yer.includes('/') ? `data-altgit="${esc(x.yer.split('/')[1])}"` : ''}>${Y('y_git')}</button>`:''}</li>`).join('')}</ol></div>`;
}
const ayrinti = (ic, ust = Y('y_ayrinti')) => ic ? `<details style="margin-top:2px" data-yrayrinti="${esc(ic)}"${AYRINTI.has(String(ic)) ? ' open' : ''}><summary class="soluk" style="font-size:var(--t-3)">${esc(ust)}</summary><div class="soluk" style="font-size:var(--t-3);max-height:240px;overflow:auto">${esc(ic)}</div></details>` : '';
const aracFiil = ad => { const a = String(ad || '').toLowerCase();
  if(/^(read|glob|grep|list|ls)/.test(a)) return 'y_arac_okudu';
  if(/^(write|edit|multiedit|patch|apply)/.test(a)) return 'y_arac_yazdi';
  if(/^(bash|powershell|shell|command|exec)/.test(a)) return 'y_arac_komut';
  if(/^(webfetch|websearch|fetch|search)/.test(a)) return 'y_arac_web';
  return /rota|ellipix/.test(a) ? 'y_arac_ellipix' : 'y_arac_diger'; };
const jsonMu = s => { const x = String(s || '').trim(); if(!/^[{[]/.test(x)) return false; try{ JSON.parse(x); return true; }catch(_){ return false; } };
const otAd = () => (((v && v.takilar) || []).find(t => t.id === (ot || {}).taki) || {}).ad || (ot || {}).cli || '';
function olay(e){
  const m = s => `<div style="margin:6px 0;white-space:pre-wrap">${s}</div>`;
  switch(e.tur){
    case 'kisi': return m(`<b>${Y('y_sen')}:</b> ${esc(e.metin)}`);
    case 'basla': return m(`<span class="soluk">${esc(Y('y_basla', e.model, e.surum))}</span>`);
    case 'is_ozet': { const a = 'y_ozet_' + e.kod, s = Y(a, e.baslik); const alt = [(e.olcut || []).length ? Y('y_ozet_olcut', e.olcut.join(' · ')) : '', e.kod === 'kart' ? Y('y_ozet_yer') : ''].filter(Boolean).map(x => `<div class="soluk" style="font-size:var(--t-3)">${esc(x)}</div>`).join(''); return m(`<b>${esc(s === a || !e.baslik ? Y('y_ozet_genel') : s)}</b>${alt}${ayrinti(e.ic, Y('y_ic'))}`); }
    case 'metin': return jsonMu(e.metin) ? m(ayrinti(e.metin)) : m(esc(e.metin));
    case 'arac': { const f = aracFiil(e.ad), yol = /okudu|yazdi/.test(f) ? String(e.ozet || '').split(/[\\/]/).pop() : ''; return m(`<span class="soluk">${esc(Y(f))}${yol ? ': ' + esc(yol) : ''}</span>${ayrinti((e.ad || '') + (e.ozet ? ' · ' + e.ozet : ''))}`); }
    case 'arac_sonuc': return e.hata ? m(`<span class="soluk" style="font-size:var(--t-3)">✗ ${esc(Y('y_arac_olmadi'))}</span>${ayrinti(String(e.ozet || '').slice(0, 600))}`) : '';
    case 'onay': return m(`<span class="cip kucuk durgun sari-c">${esc(e.once ? Y('y_onayOnce', e.arac) : Y('y_onayBas', e.arac))}</span> <span class="soluk">${esc(e.ozet)}</span>`);
    case 'onay_sonuc': return m(`<span class="soluk">${Y(e.karar === 'evet' ? 'y_onayEvet' : 'y_onayRed')}</span>`);
    case 'izin': return e.karar === 'kapali' ? m(`<span class="soluk">${esc(Y('y_izinKapali', e.arac))}</span>`) : '';
    case 'uyari': if(e.kod === 'beceri_yok') return m(`<span class="soluk">${Y('y_skillWarning')}</span> <span data-bkyer="${esc(e.ajan)}"><button class="dug ikinci kucuk" data-bkkur="${esc(e.ajan)}">${T('sk_install')}</button></span>`);  // K8: offered once per agent app
      if(e.kod === 'sessiz') return m(`<span class="soluk">${esc(Y('y_sessiz', Math.round(e.sn / 60)))}</span>`);
      return m(`<span class="soluk">${Y(e.kod === 'abonelik' ? 'y_uyariAbonelik' : e.kod === 'yarim' ? 'y_uyariYarim' : e.kod === 'fiyat_bilinmiyor' ? 'y_uyariFiyat' : 'y_uyariSaltOkur')}</span>`);
    case 'sonuc': return m(`<span class="cip kucuk durgun ${e.hata?'kir-c':'an-c'}">${Y(e.hata?'y_hata':'y_sonuc')}</span>${e.hata ? ayrinti(e.metin) : ''}`);
    case 'hata': { const k = ['kota','giris','model','ag','donmus'].includes(e.kod) ? e.kod : 'diger', s = Y('y_tek_' + k, otAd()); return m(`<b>${esc(s)}</b> ${placeButton(s)}${ayrinti(e.metin)}`); }
    case 'teslim': return m(`<b>${esc(['bekliyor','sende','kanitsiz','stopped'].includes(e.durum) ? Y('y_teslim_' + e.durum) : Y('y_teslim', e.durum))}</b>`);
    default: return '';
  }
}
function bekleyenPanel(){
  const L = (v && v.bekleyen) || []; if(!L.length) return '';
  const saat = s => new Date(s).toLocaleTimeString(A.dil === 'tr' ? 'tr-TR' : 'en-GB', {hour:'2-digit', minute:'2-digit'});
  return `<div class="panel" style="margin-top:16px" data-yrbekleyen><div class="etiket" style="margin-bottom:8px">${Y('y_bek_baslik')}</div><div class="liste">${L.map(b => `<div class="satir" style="display:block" data-yrbek="${esc(b.kart)}"><div class="baslik">${esc(b.baslik || '')}</div><div class="soluk" style="font-size:var(--t-3);margin:2px 0 6px">${b.kod === 'stopped' ? esc(Y('st_cardLine', b.ad)) : `${esc(Y('y_bek_ne', b.ad, b.kod))} · ${esc(b.yedek ? Y('y_bek_yedek', b.yedek) : b.durum === 'bekliyor' && b.sonraki ? Y('y_bek_saat', saat(b.sonraki)) : Y('y_bek_sende'))}`}</div><div class="dugmeler" style="justify-content:flex-start"><button class="dug kucuk" data-yrbekis="simdi" data-kart="${esc(b.kart)}">${Y(b.kod === 'stopped' ? 'st_goOn' : 'y_bek_simdi')}</button><button class="dug kucuk ikinci" data-yrbekis="vazgec" data-kart="${esc(b.kart)}">${Y('y_bek_vazgec')}</button></div></div>`).join('')}</div></div>`;
}
function oturumPanel(){
  const calisiyor = ot && ['basliyor','calisiyor','onay_bekliyor'].includes(ot.durum), devam = ot && ot.durum === 'hazir' && ot.cli === 'claude_code';
  const onaylar = (ot && ot.onaylar || []).map(c => `<div class="satir" style="display:block" data-yronay="${esc(c.id)}"><div class="baslik">${esc(c.baslik)}</div><div class="dugmeler" style="justify-content:flex-start;margin-top:6px"><button class="dug kucuk" data-yrkarar="onayla" data-id="${esc(c.id)}">${Y('y_onayla')}</button><button class="dug kucuk ikinci" data-yrkarar="reddet" data-id="${esc(c.id)}">${Y('y_reddet')}</button></div></div>`).join('');
  const OL = ot && ot.olaylar || [], perde = OL.filter(e => PERDE.has(e.tur)).map(olay).filter(Boolean), adim = OL.filter(e => e.tur === 'arac').length;
  const log = ot ? `<div class="y-iki"><div id="y-log" aria-live="polite" style="max-height:420px;overflow:auto;border:1px solid var(--cizgi);padding:10px 12px;font-size:var(--t-4)">${OL.filter(e => !PERDE.has(e.tur)).map(olay).join('')}</div><details class="y-perde" data-yrperde${perdeAcik() ? ' open' : ''}><summary class="etiket">${esc(Y('y_perde'))}${adim ? ' · ' + adim : ''}</summary><div id="y-perde" style="max-height:380px;overflow:auto;font-size:var(--t-3)">${perde.join('') || `<p class="soluk" style="margin:6px 0">${esc(Y('y_perdeBos'))}</p>`}</div></details></div>` : '';
  const kutu = !ot || devam || !calisiyor ? `<label class="etiket" for="y-istem" style="display:block;margin:10px 0 6px">${Y('y_istem')}</label><textarea id="y-istem" rows="3" style="width:100%;box-sizing:border-box" placeholder="${esc(Y('y_istemYer'))}"></textarea>
    ${devam ? '' : `<label style="display:flex;gap:8px;align-items:center;margin-top:6px;font-size:var(--t-3)"><input type="checkbox" id="y-herkese" ${gizliDegil?'checked':''}> ${Y('y_herkese')}</label><p class="soluk" style="font-size:var(--t-3);margin:4px 0 0">${Y('y_gizliNot')}</p>`}` : '';
  const dug = `<div class="dugmeler" style="justify-content:flex-end">${calisiyor ? `<button class="dug kucuk ikinci" data-yrdurdur>${Y('y_durdur')}</button>` : ''}${devam ? `<button class="dug kucuk ikinci" data-yryeni>${Y('y_yeni')}</button><button class="dug kucuk" data-yrgonder>${Y('y_gonder')}</button>` : ''}${!calisiyor && !devam ? (ot ? `<button class="dug kucuk ikinci" data-yryeni>${Y('y_yeni')}</button>` : '') + `<button class="dug kucuk" data-yrbaslat>${Y('y_baslat')}</button>` : ''}</div>`;
  return `<div class="panel" style="margin-top:16px" data-yroturum><div style="display:flex;justify-content:space-between;align-items:center"><div class="etiket">${Y('y_sohbet')}</div>${ot ? `<span class="cip kucuk durgun" data-yrdurum="${esc(ot.durum)}">${esc(ot.durum === 'kesildi' ? Y('y_kesildi') : YN('y_d', ot.durum))}</span>` : ''}</div>${log}${onaylar ? `<div class="liste">${onaylar}</div>` : ''}${kutu}${dug}</div>`;
}
window.yurutucuCiz = () => {
  if(!v) return `<div class="panel"><p class="soluk">${esc(mesaj || '…')}</p></div>`;
  const s = v.secilen || {}, sec = (v.takilar || []).find(t => t.id === s.id);
  const ozen = `<div style="display:flex;gap:6px;flex-wrap:wrap;margin:6px 0" role="group" aria-label="${esc(Y('y_ozen'))}">${['hizli','dengeli','en_iyisi'].map(o => `<button class="dug kucuk ${v.ozen===o?'':'ikinci'}" aria-pressed="${v.ozen===o}" data-yrozen="${o}">${Y('y_oz_'+o)}</button>`).join('')}</div><p class="soluk" style="font-size:var(--t-3);margin:0">${esc(YN('y_ozNe', v.ozen))}</p>`;
  const kip = `<div class="etiket" style="margin-top:12px">${Y('y_kip')}</div><div style="display:flex;gap:6px;flex-wrap:wrap;margin:6px 0" role="group" aria-label="${esc(Y('y_kip'))}">${['elle','otomatik'].map(o => `<button class="dug kucuk ${v.onay_kipi===o?'':'ikinci'}" aria-pressed="${v.onay_kipi===o}" data-yrkip="${o}">${Y('y_kip_'+o)}</button>`).join('')}</div><p class="soluk" style="font-size:var(--t-3);margin:0" data-yrkipne>${esc(YN('y_kip_ne', v.onay_kipi))}</p>`;
  const simdi = sec ? `<p style="margin:12px 0 0" data-yrsimdi><b>${esc(Y('y_simdi', sec.ad, YN('y_nd', s.neden)))}</b>${v.ayar.secim ? ` · <button class="dug kucuk ikinci" data-yrsec="">${Y('y_otomatik')}</button>` : ''}</p>` : tarif(s.tarif || []);
  // T17: opened from a project (its page or the Assistant panel) = the same desk, that project's work, its name on top
  const pj = window.masaProje ? (V.projeler || []).find(p => p.id === window.masaProje) : null;
  const pAd = id => ((V.projeler || []).find(p => p.id === id) || {}).ad || '';
  const isler = pj ? (v.kartlar || []).filter(k => k.proje === pj.id) : (v.kartlar || []);
  const projeBas = pj ? `<div class="dugmeler" data-yrproje style="margin:0 0 var(--b-3)"><span class="cip kucuk durgun an-c">${esc(Y('y_proje', pj.ad))}</span><button class="cip kucuk" data-yrprojekapat>${Y('y_projeKapat')}</button></div>` : '';
  const kartlar = `<div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:8px">${Y('y_kartlar')}</div>${isler.length ? `<div class="liste">${isler.map(k => `<div class="satir" style="display:flex;justify-content:space-between;gap:8px;align-items:center"><span>${esc(k.baslik)}${!pj && pAd(k.proje) ? ` <span class="soluk">· ${esc(pAd(k.proje))}</span>` : ''}</span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;align-items:center"><button class="dug kucuk ikinci" data-dryrun="${esc(k.id)}">${Y('dr_button')}</button>${k.durum === 'kilitli' ? `<span class="soluk">${Y('y_kilitli')}</span>` : `<button class="dug kucuk" data-yrkart="${esc(k.id)}" ${sec?'':'disabled'}>${Y('y_yurut')}</button>`}</span></div>`).join('')}</div>` : `<p class="soluk" style="margin:0">${Y(pj ? 'y_projeIsYok' : 'y_kartYok')}</p>`}</div>`;
  return `${projeBas}<div data-stopyer>${liveStrip()}</div><div class="panel" data-yrmasa><div class="etiket" style="margin-bottom:6px">${Y('y_bas')}</div><p class="soluk" style="margin:0 0 10px">${Y('y_ne')}</p><div class="etiket">${Y('y_ozen')}</div>${ozen}${kip}${simdi}</div>
    <div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:8px">${Y('y_takilar')}</div><div class="liste">${(v.takilar||[]).map(takiSatir).join('') || `<p class="soluk">${Y('y_neden').yok}</p>`}</div>${v.dis_ag ? `<p class="soluk" style="margin:10px 0 0;font-size:var(--t-3)" data-yrnetsatir>${esc(Y('y_netAcik'))} <button class="metin-dug" data-yrnetkapat>${esc(Y('y_netKapat'))}</button></p>` : ''}</div>
    ${bekleyenPanel()}${oturumPanel()}${kartlar}${mesaj ? `<p class="soluk" role="status" style="margin-top:8px">${esc(mesaj)} ${placeButton(mesaj)}</p>` : ''}`;
};
window.yurutucuYukle = () => { if(!v && !mesaj) yukle(); liveLoad(); };  // sonra() runs after every draw: load once, actions refresh
/* One window for the dry run and for the one approval of "stop all". */
function sheet(id, html){
  let d = document.getElementById(id);
  if(!d){ d = document.createElement('div'); d.id = id; d.className = 'ekle-pen genis-pen'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); kapanir(d, () => { d.classList.remove('acik'); clearInterval(d._timer); }); document.body.appendChild(d); }
  d.innerHTML = `<div class="kutu">${html}</div>`; d.classList.add('acik'); return d;
}
/* ---- J5b stop all: one approval, the process ends, the card stays and goes on ---- */
let liveNow = null;
const liveStrip = () => { const r = (liveNow || {}).running || [], s = (liveNow || {}).stopped || [];
  return (r.length ? `<div class="panel" data-stoprun style="display:flex;gap:8px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin-bottom:12px"><span>${esc(Y('st_running', r.length))}</span><button class="dug kucuk ikinci" data-stopall>${esc(Y('st_all'))}</button></div>` : '')
    + (s.length ? `<div class="panel" data-stopped style="display:flex;gap:8px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin-bottom:12px"><span>${esc(Y('st_stopped', s.length))}</span><button class="dug kucuk" data-goonall>${esc(Y('st_goOn'))}</button></div>` : ''); };
const liveFill = () => document.querySelectorAll('[data-stopyer]').forEach(x => { x.innerHTML = liveStrip(); });
async function liveLoad(){ try{ liveNow = await zarf('/api/v2/executor/live'); }catch(_){ liveNow = null; } liveFill(); }
window.liveLoad = liveLoad;
setInterval(() => { if(document.querySelector('[data-stopyer]') && !document.hidden) liveLoad(); }, 5000);
window.hepsiniDurdur = () => { const n = ((liveNow || {}).running || []).length;
  sheet('stop-pen', `<h2 class="b-kucuk" style="margin:0">${esc(Y('st_all'))}</h2><p style="margin:0">${esc(Y('st_ask', n))}</p>
    <div class="dugmeler"><button class="dug kucuk" data-stopyes>${esc(Y('st_all'))}</button><button class="dug kucuk ikinci" data-penkapat="1">${esc(Y('st_cancel'))}</button></div>`); };
async function stopNow(){ document.getElementById('stop-pen')._kapat();
  try{ liveNow = await zarf('/api/v2/executor/stop-all', {}); liveFill(); tost(Y('st_done', liveNow.count)); }catch(err){ tost(err.message); }
  if(sekme === 'baglantilar'){ v = null; yukle(); if(oturum) izle(); }
  if(typeof tazele === 'function') tazele(true); }
async function goOnAll(){ for(const s of (liveNow || {}).stopped || []){ try{ v = await zarf('/api/v2/executor/waiting', {kart: s.kart, islem: 'simdi'}); }catch(err){ tost(err.message); } }
  await liveLoad(); tost(Y('st_wentOn')); if(sekme === 'baglantilar') yenile(); }
/* ---- J5a dry run: the rules' list first (no model, nothing written); the agent's own plan only when asked, called that (K5) ---- */
const lines = L => L.length ? `<ul style="margin:2px 0 0;padding-left:18px">${L.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : `<div class="soluk">${esc(Y('dr_none'))}</div>`;
const drRow = (head, html) => `<div data-drrow><div class="etiket">${esc(head)}</div>${html}</div>`;
function drAsks(d){ const iz = d.onay.izin || {}, L = [];
  if(iz.yaz === 'sor') L.push(Y('dr_askWrite')); else if(iz.yaz === 'kapali') L.push(Y('dr_noWrite')); else if(iz.yaz === 'izin') L.push(Y('dr_mayWrite'));
  if(iz.dis === 'kapali') L.push(Y('dr_noSend'));
  L.push(Y('dr_askAlways')); L.push(Y('dr_accept')); return L; }
function drBody(d){ const who = d.kim.yok ? `<div>${esc((d.kim.words || {})[A.dil] || Y('dr_nobody'))} ${placeButton((d.kim.words || {})[A.dil] || '')}</div>` : `<div>${esc(d.kim.ad)}</div>`;
  const tools = d.araclar.map(a => `${a.ad} (${Y(a.bagli ? 'dr_connected' : a.kurulu === false ? 'dr_notInstalled' : 'dr_notConnected')})`);
  const lock = [d.kilit.kilitli ? Y('dr_locked', d.kilit.waits_for) : '', d.kilit.gizli ? Y('dr_private') : ''].filter(Boolean);
  const place = [d.yer.klasor ? Y('dr_folder', d.yer.klasor) : Y('dr_noFolder'), d.yer.cikti ? Y('dr_outputs', d.yer.cikti) : '', d.yer.teslim ? Y('dr_delivery', d.yer.teslim) : ''].filter(Boolean);
  return `<h2 class="b-kucuk" style="margin:0;overflow-wrap:anywhere">${esc(Y('dr_title', d.baslik))}</h2>
    <p class="soluk" style="margin:0" data-drhonest>${esc(Y('dr_honest'))}</p>
    ${drRow(Y('dr_who'), who)}${drRow(Y('dr_steps'), lines(d.adimlar.length ? d.adimlar : [Y('dr_stepPlain', d.baslik)]))}${drRow(Y('dr_done'), lines(d.olcutler))}${drRow(Y('dr_tools'), lines(tools))}
    ${lock.length ? drRow(Y('dr_locks'), lines(lock)) : ''}${drRow(Y('dr_where'), `<div style="overflow-wrap:anywhere">${lines(place)}</div>`)}${drRow(Y('dr_asks'), lines(drAsks(d)))}
    <div data-dragent></div>
    <div class="dugmeler">${d.kim.yok ? '' : `<button class="dug kucuk ikinci" data-dryask="${esc(d.id)}">${esc(Y('dr_askAgent'))}</button>`}<button class="dug kucuk ikinci" data-penkapat="1">${esc(Y('st_close'))}</button></div>
    ${d.kim.yok ? '' : `<p class="soluk" style="margin:0;font-size:var(--t-3)">${esc(Y('dr_askNote'))}</p>`}`; }
window.dryRunOpen = async wid => { const d0 = sheet('dry-pen', `<p class="soluk" role="status" style="margin:0">${esc(Y('dr_reading'))}</p><div class="dugmeler"><button class="dug kucuk ikinci" data-penkapat="1">${esc(Y('st_close'))}</button></div>`);
  try{ const d = await zarf('/api/v2/executor/dry-run?work_id=' + encodeURIComponent(wid)); sheet('dry-pen', drBody(d)); }
  catch(err){ d0.querySelector('[role=status]').innerHTML = `${esc(err.message)} ${placeButton(err.message)}`; } };
async function dryAsk(wid, btn){ btn.disabled = true; const box = document.querySelector('[data-dragent]'), pen = document.getElementById('dry-pen');
  const say = (head, body) => { box.innerHTML = `<div class="panel"><div class="etiket">${esc(Y('dr_agentPlan'))}</div><p class="soluk" style="margin:2px 0 6px;font-size:var(--t-3)" data-drword>${esc(Y('dr_agentWord'))}</p>${head ? `<p class="soluk" role="status" style="margin:0">${esc(head)}</p>` : ''}<div style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(body)}</div></div>`; };
  say(Y('dr_asking'), '');
  try{ const r = await zarf('/api/v2/executor/dry-run', {work_id: wid, dil: A.dil}); clearInterval(pen._timer);
    const look = async () => { const o = await zarf('/api/v2/executor/events?oturum=' + encodeURIComponent(r.oturum) + '&sonra=0'), bitti = !['basliyor','calisiyor','onay_bekliyor','hazir'].includes(o.durum);
      const text = (o.olaylar || []).filter(e => e.tur === 'metin').map(e => e.metin).join('\n').trim(), fail = (o.olaylar || []).find(e => e.tur === 'hata');
      say(bitti ? '' : Y('dr_asking'), text || (bitti ? (fail ? Y('y_tek_' + (['kota','giris','model','ag','donmus'].includes(fail.kod) ? fail.kod : 'diger'), r.ad) : Y('dr_noAnswer')) : '')); if(bitti) clearInterval(pen._timer); };
    pen._timer = setInterval(() => look().catch(() => clearInterval(pen._timer)), 800); await look(); }
  catch(err){ say('', err.message); btn.disabled = false; } }
document.addEventListener('click', e => { const t = e.target.closest && e.target.closest('[data-dryrun],[data-dryask],[data-stopall],[data-stopyes],[data-goonall],[data-yrnet],[data-yrnetkapat]'); if(!t) return;
  const d = t.dataset;
  if(d.yrnetkapat !== undefined){ t.disabled = true; return post('/api/v2/executor/settings', {dis_ag:false}).then(yukle).catch(err => { tost(err.message); t.disabled = false; }); }
  if(d.yrnet){ t.disabled = true; return post('/api/v2/assistant/setup', {taki: d.yrnet}).then(yukle).catch(err => { tost(err.message); t.disabled = false; }); }  // the words send the person here: the switch must be here
  if(d.dryrun) return window.dryRunOpen(d.dryrun);
  if(d.dryask) return dryAsk(d.dryask, t);
  if(d.stopall !== undefined) return window.hepsiniDurdur();
  if(d.stopyes !== undefined) return stopNow();
  if(d.goonall !== undefined){ t.disabled = true; return goOnAll(); } });
window.yurutucuTikla = async (e, t) => {
  const d = t.dataset || {};
  const ayar = async b => { try{ v = await zarf('/api/v2/executor/settings', b); mesaj = ''; }catch(err){ mesaj = err.message; } yenile(); return true; };
  if(d.yrprojekapat !== undefined){ window.masaProje = ''; yenile(); return true; }
  if(d.yrozen) return ayar({ozen: d.yrozen});
  if(d.yrkip) return ayar({onay_kipi: d.yrkip});
  if(d.yrbekis){ t.disabled = true; try{ v = await zarf('/api/v2/executor/waiting', {kart: d.kart, islem: d.yrbekis}); mesaj = ''; }catch(err){ mesaj = err.message; } yenile(); return true; }
  if(d.yrsec !== undefined) return ayar({secim: d.yrsec});
  const baslat = async (yol, govde) => { t.disabled = true; mesaj = '';
    try{ const r = await zarf(yol, govde); oturum = r.oturum; ot = null; izlemeyeBasla(); }
    catch(err){ mesaj = err.message; if((err.veri || {}).tarif && v) v.secilen = {id:'', tarif: err.veri.tarif}; yenile(); } return true; };
  if(d.yrbaslat !== undefined){ const i = $('#y-istem'), s = i ? i.value.trim() : ''; if(!s){ if(i) i.focus(); return true; } gizliDegil = !!($('#y-herkese') || {}).checked; return baslat('/api/v2/executor/start', {istem: s, etiket: gizliDegil ? 'public' : 'private'}); }
  if(d.yrkart) return baslat('/api/v2/executor/card', {work_id: d.yrkart});
  if(d.yrgonder !== undefined){ const i = $('#y-istem'), s = i ? i.value.trim() : ''; if(!s) return true; t.disabled = true; try{ await zarf('/api/v2/executor/send', {oturum, metin: s}); izlemeyeBasla(); }catch(err){ mesaj = err.message; yenile(); } return true; }
  if(d.yrdurdur !== undefined){ t.disabled = true; try{ await zarf('/api/v2/executor/stop', {oturum}); }catch(err){ mesaj = err.message; } izlemeyeBasla(); return true; }
  if(d.yryeni !== undefined){ if(ot && ot.durum === 'hazir'){ try{ await zarf('/api/v2/executor/stop', {oturum}); }catch(_){} } oturum = ''; ot = null; yenile(); return true; }
  if(d.yrkarar){ t.disabled = true; try{ await post('/api/v2/approval', d.yrkarar === 'onayla' ? {id: d.id, karar: 'onayla'} : {id: d.id, karar: 'reddet', not: Y('y_redNot')}); }catch(err){ mesaj = err.message; } izle(); return true; }
  return false;
};
window.yurutucuDegisti = async e => {
  const t = e.target; if(!t || !t.dataset || !t.dataset.yrkimlik) return false;
  try{ v = await zarf('/api/v2/executor/settings', {kimlik: {[t.dataset.yrkimlik]: t.value}}); mesaj = ''; }catch(err){ mesaj = err.message; }
  yenile(); return true;
};
})();
