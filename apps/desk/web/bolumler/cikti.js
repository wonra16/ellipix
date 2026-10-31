/* Ellipix: Studio layer (31 Oct): a job has three layers. Chat says the job, Canvas holds the cards, Studio shows the
   output itself: a delivered video plays, a picture opens full size, a PDF or text opens, sound plays. Next to it, who
   made it and which bar it met, from the card's own record. No output yet: the one card it waits for, and a way there.
   The canvas keeps working as it did; this file only adds a view beside it and the work panel on the project page.
   Files come through the desk's own guarded route /api/v2/file. Turkish words: words-tr.js. */
sozlukEkle({
en:{ st_chat:'Chat', st_canvas:'Canvas', st_studio:'Studio', st_layers:'Layers of this job', st_open:'Open in Studio',
  st_noOutput:'No output yet', st_waitingFor:t=>`This card is next: ${t}`, st_openCard:'Open the card', st_noCards:'This job has no cards yet.', st_toCanvas:'Go to the canvas',
  st_who:'Made by', st_bar:'Bar', st_you:'You', st_criteria:(a,b)=>`${a} of ${b} criteria met`, st_card:'Card',
  st_noPlay:'This file does not play here. It is in the project folder.', st_noShow:'This kind of file does not open here. It is in the project folder.', st_openFolder:'Open folder', st_newTab:'Open in a new tab',
  st_panel:'Work panel', st_changes:'Changes', st_tasks:'Tasks', st_agents:'Agents', st_activity:'Activity',
  st_noChanges:'No delivered files yet.', st_noTasks:'No cards yet. They appear here once the plan is approved.', st_noAgents:'No agent is working on this job right now.', st_person:'You', st_personWait:n=>`${n} things wait for you`,
  st_loadFail:'This could not be read. Try again in a moment.',
  st_actNone:'No agent has moved on this job yet.', st_actFile:(a,f,o,y)=>`${a}: ${f} (${[o?o+' reads':'',y?y+' writes':''].filter(Boolean).join(', ')})`, st_actBusy:(a,t)=>`${a}: ${t}`,
  st_barHead:'Measured bar', st_barWait:'Measuring this film.', st_barFrom:n=>`The bar comes from ${n} measured example films.`, st_barFromSome:n=>`The bars without a note come from ${n} measured example films.`, st_barTarget:'This bar is the target we set for this kind of job, not from example films.', st_barNone:'No measured example film for this kind of job yet: these are only this film\'s numbers.', st_barRow:'Bar', st_noBar:'nothing to compare with', st_notMeasured:'not measured',
  st_src:{ sert_kesim_sn:'ffmpeg counted the places where the picture changes at once.', ilk3_hareket:'ffmpeg compared the frames of the first 3 seconds.', lufs:'ffmpeg measured the film\'s average loudness.' },
  st_srcAll:'The desk measured this very file itself.',
  st_copies:'Platform copies', st_copiesWhat:'From this one film: Reels/TikTok, YouTube, square, a cover and a short text. Nothing is shared; the files stay with you.', st_copiesMake:'Make the copies', st_copiesAgain:'Make them again', st_copiesBusy:'Making the copies. You can keep working.',
  st_copyKind:{ dikey:'Reels / TikTok 9:16', yatay:'YouTube 16:9', kare:'Square 1:1', kapak:'Cover', aciklama:'Text file' },
  st_descHead:'Short text', st_descNote:'From your job\'s sentence. Change it before you paste it.', st_descCopy:'Copy the text', st_descCopied:'Copied',
  st_edit:'Editable delivery', st_editWhat:'Change a text and make a new version. The old film stays.', st_editMake:'Make a new version', st_editBusy:'Making the new version. You can keep working.', st_version:n=>`Version ${n}`,
  st_result:'Did it work?', st_resultWhat:'Only you know this. It is kept with the job and shows on this project\'s next plan.', st_resultWhere:'Where you shared it', st_resultLink:'Link', st_resultViews:'Views (the number you see)', st_resultSave:'Save', st_resultFail:'This was not saved. A link starts with https:// and views is a whole number.', st_resultRow:(y,n)=>n==null?y:`${y}: ${n} views`,
  st_resultHappened:'What happened', st_resultVerdict:'Did it work?', st_resultYes:'It worked', st_resultNo:'It did not work', st_resultDue:'Its measure card is due: saving this closes it.', st_resultWait:d=>`The measure card opens on ${d}. On that day you write the result here or on the card, and the card closes. There is nothing to do for now; what you save before then stays with the job.`, st_resultNoDate:'The measure card gets its date when the film is delivered. There is nothing to do for now.', st_resultClosed:(g,y)=>`${g} · ${y ? 'It worked' : 'It did not work'}`,
  st_err:{ ffmpeg_yok:'ffmpeg was not found on this computer. Install it (ffmpeg.org) and add it to PATH, or set its path in ROTA_FFMPEG, then try again.', ffmpeg_hata:'ffmpeg could not make this file.', olculemedi:'ffmpeg could not read this film, so it was not measured.', npx_yok:'npx was not found on this computer. Install Node.js (nodejs.org), then try again.', render_hata:'The new version could not be rendered. The old film is untouched.', olmadi:'That did not work. Your files are untouched.' },
  st_state:{ hazir:'ready', calisiyor:'in progress', kilitli:'waiting for another card', takildi:'stuck', review_pending:'missing evidence', kabul_bekliyor:'waits for your decision', bitti:'done', working:'working', needs_you:'needs you', stuck:'stuck', idle:'idle', finished:'finished' }
}});
(() => {
const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = '/v2/bolumler/studyo.css' + (window.vSurum ? vSurum() : ''); document.head.append(css);
const W = (k, ...x) => { const y = YEREL.cikti || {}, v = (y[A.dil] || {})[k] ?? (y.en || {})[k] ?? k; return typeof v === 'function' ? v(...x) : v; };
const KINDS = { video: /\.(mp4|webm|mov|m4v)$/i, image: /\.(png|jpe?g|webp|gif)$/i, audio: /\.(wav|mp3|m4a|ogg|flac|aac)$/i, pdf: /\.pdf$/i, text: /\.(md|txt|json)$/i };
const ORDER = ['video', 'image', 'audio', 'pdf', 'text', 'other'];
const DELIVERED = ['kabul_bekliyor', 'review_pending', 'bitti'];
const kindOf = f => Object.keys(KINDS).find(k => KINDS[k].test(f)) || 'other';
const folderKey = pid => String(pid).replace(/^p-/, '').replace(/[^a-z0-9-]/g, '');  // medya.folder_key
const fileUrl = (pid, rel) => '/api/v2/file?k=projeler&p=' + encodeURIComponent(folderKey(pid) + '/' + rel);
const baseName = f => String(f).split('/').pop();
const getData = async url => { const r = await fetch(url); const j = await r.json().catch(() => ({})); if(!r.ok || !j.data) throw new Error(String(r.status)); return j.data; };

/* A card's files: what it delivered, never the desk's own check pictures; a stale preview cut is not an output. */
function cardFiles(k){
  const seen = new Set();
  return (k.evidence || []).filter(x => ['file', 'frame', 'screenshot'].includes(x.type)).map(x => String(x.value))
    .filter(v => !/^(https?:|\/|\.\.)/.test(v) && !/^kontrol\//.test(v) && !(k.preview_stale && /(^|\/)onizleme\.mp4$/.test(v)))
    .filter(v => !seen.has(v) && seen.add(v));
}
/* The job as the layers read it. Sharing one read keeps Studio and the panel saying the same thing. */
async function readJob(pid){
  const url = '/api/v2/project/view?limit=60&project_id=' + encodeURIComponent(pid), view = await getData(url);
  for(let at = view.next_cursor; at;){ const more = await getData(url + '&cursor=' + encodeURIComponent(at)); view.cards.push(...more.cards); at = more.next_cursor; }
  const done = view.cards.filter(c => DELIVERED.includes(c.status));
  const full = await Promise.all(done.map(c => getData('/api/v2/card/bring?detail=full&id=' + encodeURIComponent(c.work_id)).catch(() => null)));
  const files = [];
  full.filter(Boolean).forEach(k => cardFiles(k).forEach(rel => files.push({ rel, name: baseName(rel), kind: kindOf(rel), card: k })));
  ((view.delivery || {}).files || []).filter(f => !f.name.endsWith('.json')).forEach(f => { const rel = 'teslim/' + f.name; if(!files.some(x => x.rel === rel)) files.push({ rel, name: f.name, kind: kindOf(rel), card: null }); });
  // within a kind the latest delivery first; the real film before a code step's preview cut or a research card's clip
  const when = f => String(((f.card || {}).delivery || {}).tarih || '');
  const aside = f => f.card && (/(^|\/)onizleme\.mp4$/.test(f.rel) || ((f.card.work_rules || {}).kind || 'making') !== 'making') ? 1 : 0;
  files.sort((a, b) => ORDER.indexOf(a.kind) - ORDER.indexOf(b.kind) || aside(a) - aside(b) || when(b).localeCompare(when(a)));
  return { view, files };
}
const nextCard = view => view.cards.find(c => !['bitti', 'arsiv'].includes(c.status));
const stateWord = s => (W('st_state') || {})[s] || s;

function whoLine(file){
  const k = file.card; if(!k) return '';
  const d = k.delivery || {}, who = k.owner === 'sahip' ? W('st_you') : d.ajan_ad || k.assigned_to || '';
  const dl = x => (x && (A.dil === 'en' ? x.en : x.tr)) || '';
  const R = ((k.work_rules || {}).bar || {}).ring;
  const total = (k.criteria || []).length, bar = file.kind === 'video' ? '' : R && R.goster ? dl(R.baslik) : total ? W('st_criteria', total - new Set([...(d.eksik || []), ...(d.karsilanmayan || []).map(x => x.id)]).size, total) : '';
  return `<p class="studio-who" data-studio-who>${who ? `<span><b>${esc(W('st_who'))}:</b> ${esc(who)}</span>` : ''}${bar ? `<span><b>${esc(W('st_bar'))}:</b> ${esc(bar)}</span>` : ''}<span><b>${esc(W('st_card'))}:</b> <button type="button" class="metin-dug" data-studio-card="${esc(k.id || k.work_id || '')}">${esc(k.title || '')}</button></span></p>`;
}
function stageHtml(pid, file){
  const u = fileUrl(pid, file.rel), alt = esc(file.name);
  if(file.kind === 'video') return `<video class="studio-media" data-studio-video src="${u}" controls playsinline preload="metadata"></video>`;
  if(file.kind === 'image') return `<img class="studio-media" src="${u}" alt="${alt}">`;
  if(file.kind === 'audio') return `<audio class="studio-audio" src="${u}" controls preload="metadata"></audio>`;
  if(file.kind === 'pdf') return `<iframe class="studio-doc" src="${u}" title="${alt}"></iframe>`;
  if(file.kind === 'text') return '<pre class="studio-text" data-studio-text></pre>';
  return noShow(pid, 'st_noShow');
}
const noShow = (pid, key) => `<div class="studio-empty"><p>${esc(W(key))}</p><button type="button" class="dug ikinci kucuk" data-studio-folder="${esc(folderKey(pid) + '/teslim')}">${esc(W('st_openFolder'))}</button></div>`;
function emptyHtml(view){
  const c = view && nextCard(view);
  return `<div class="studio-empty" data-studio-empty><h2 class="b-kucuk">${esc(W('st_noOutput'))}</h2>${c
    ? `<p>${esc(W('st_waitingFor', c.title))}</p><button type="button" class="dug kucuk" data-studio-card="${esc(c.work_id)}">${esc(W('st_openCard'))}</button>`
    : `<p>${esc(W('st_noCards'))}</p><button type="button" class="dug kucuk" data-studio-layer="canvas">${esc(W('st_toCanvas'))}</button>`}</div>`;
}
/* The stage wires itself after drawing: a text file is read here, a video starts at once and falls back to silent
   when the browser refuses sound without a fresh click. */
function wireStage(root, pid, file){
  const v = root.querySelector('[data-studio-video]');
  if(v){ v.addEventListener('error', () => { v.outerHTML = noShow(pid, 'st_noPlay'); }, { once: true });
    v.play().catch(() => { v.muted = true; v.play().catch(() => {}); }); }
  const pre = root.querySelector('[data-studio-text]');
  if(pre) fetch(fileUrl(pid, file.rel)).then(r => r.text()).then(t => { pre.textContent = t; }, () => { pre.textContent = W('st_loadFail'); });
}

/* ---------- the delivery desk beside and under a film: all numbers and files come from pano_core.teslim_masa ---------- */
const dlw = x => (x && (A.dil === 'en' ? x.en : x.tr)) || '';
const errWord = i => i.kod ? `<p class="uyari" data-desk-error="${esc(i.kod)}">${esc((W('st_err') || {})[i.kod] || (W('st_err') || {}).olmadi)}${i.detay ? ` <span class="soluk">${esc(i.detay)}</span>` : ''}</p>` : '';
function barHtml(o){
  const row = x => {
    const word = x.ham == null ? W('st_notMeasured') : !x.citasi_var ? W('st_noBar') : dlw((o.durum_ad || {})[x.durum]);
    return `<div class="studio-olcu" data-olcu="${esc(x.kod)}" data-durum="${esc(x.ham == null ? 'olculmedi' : x.durum)}"><span>${esc(dlw(x.ad))}</span><b>${esc(x.ham == null ? W('st_notMeasured') : dlw(x.deger))}</b>
      ${x.ham == null ? '' : `<span class="studio-olcu-durum">${esc(word)}${x.citasi_var ? ` · ${esc(W('st_barRow'))}: ${esc(dlw(x.cita))}` : ''}</span>`}<small>${esc((W('st_src') || {})[x.kod] || '')}${x.hedef && x.citasi_var ? ' ' + esc(W('st_barTarget')) : ''}</small></div>`; };
  return `<h3>${esc(W('st_barHead'))}</h3>${o.durum === 'olculuyor' ? `<p class="soluk" data-bar-wait>${esc(W('st_barWait'))}</p>` : ''}${errWord({ kod: o.kod })}${o.satirlar.map(row).join('')}
    <p class="soluk studio-olcu-not">${esc(o.durum === 'olculdu' ? W('st_srcAll') + ' ' : '')}${esc(!o.ornek ? W('st_barNone') : o.satirlar.some(x => x.hedef) ? W('st_barFromSome', o.ornek) : W('st_barFrom', o.ornek))}</p>`;
}
function copiesHtml(pid, c){
  const busy = (c.is || {}).durum === 'calisiyor', files = c.dosyalar || [], cover = files.find(f => f.tur === 'kapak');
  return `<h3>${esc(W('st_copies'))}</h3><p class="soluk">${esc(W('st_copiesWhat'))}</p>
    <button type="button" class="dug kucuk" data-kopya-yap ${busy ? 'disabled' : ''}>${esc(W(files.length ? 'st_copiesAgain' : 'st_copiesMake'))}</button>${busy ? ` <span class="soluk" data-kopya-bekle role="status">${esc(W('st_copiesBusy'))}</span>` : ''}${errWord(c.is || {})}
    ${files.length ? `<div class="studio-copies">${cover ? `<img src="${fileUrl(pid, cover.rel)}" alt="${esc((W('st_copyKind') || {}).kapak)}">` : ''}<ul class="work-list">${files.map(f => `<li data-kopya="${esc(f.tur)}"><a class="work-row" href="${fileUrl(pid, f.rel)}" download="${esc(f.ad)}"><b>${esc((W('st_copyKind') || {})[f.tur] || f.ad)}</b><span class="soluk">${esc(f.ad)}</span></a></li>`).join('')}</ul></div>
    <button type="button" class="metin-dug" data-studio-folder="${esc(folderKey(pid) + '/teslim/kopyalar')}">${esc(W('st_openFolder'))}</button>` : ''}
    ${c.aciklama ? `<label class="studio-alan"><span>${esc(W('st_descHead'))}</span><textarea rows="3" data-kopya-metin>${esc(c.aciklama)}</textarea></label><p class="soluk">${esc(W('st_descNote'))}</p><button type="button" class="dug ikinci kucuk" data-kopya-al>${esc(W('st_descCopy'))}</button>` : ''}`;
}
function editHtml(d){
  const busy = (d.is || {}).durum === 'calisiyor';
  return `<h3>${esc(W('st_edit'))}</h3><p class="soluk">${esc(W('st_editWhat'))}</p>${d.degiskenler.map(v => `<label class="studio-alan"><span>${esc(v.ad)}</span><input data-degisken="${esc(v.id)}" value="${esc(v.deger)}" maxlength="500" ${busy ? 'disabled' : ''}></label>`).join('')}
    <button type="button" class="dug kucuk" data-surum-yap ${busy ? 'disabled' : ''}>${esc(W('st_editMake'))}</button>${busy ? ` <span class="soluk" data-surum-bekle role="status">${esc(W('st_editBusy'))}</span>` : ''}${errWord(d.is || {})}
    ${(d.surumler || []).length ? `<ul class="work-list">${d.surumler.map(s => `<li><button type="button" class="work-row" data-studio-file="${esc(s.rel)}"><b>${esc(W('st_version', s.no))}</b><span class="soluk">${esc(s.ad)}</span></button></li>`).join('')}</ul>` : ''}`;
}
const dayWord = s => new Date(s + 'T00:00').toLocaleDateString(A.dil === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long' });
/* The measure card's state in one line (pano_core.olcum.ozet): nothing is a failure before its day. */
const cardLine = c => !c ? '' : c.vakti ? `<p data-sonuc-kart="vakti"><b>${esc(W('st_resultDue'))}</b></p>`
  : `<p class="soluk" data-sonuc-kart="bekliyor">${esc(c.tarih ? W('st_resultWait', dayWord(c.tarih)) : W('st_resultNoDate'))}</p>`;
/* The ONE result form, in Studio and on the measure card: both post to teslim_masa.sonuc, which closes the due card. */
function formHtml(c){
  const due = !!(c && c.vakti);
  return `<form data-sonuc-form class="studio-sonuc">
    <label class="studio-alan"><span>${esc(W('st_resultWhere'))}</span><input name="yer" required maxlength="80"></label>
    <label class="studio-alan"><span>${esc(W('st_resultLink'))}</span><input name="link" type="url" maxlength="500"></label>
    <label class="studio-alan"><span>${esc(W('st_resultViews'))}</span><input name="izlenme" type="number" min="0" step="1"></label>
    ${due ? `<label class="studio-alan"><span>${esc(c.ne || W('st_resultHappened'))}</span><input name="gercek" maxlength="200"></label>
    <div role="radiogroup" aria-label="${esc(W('st_resultVerdict'))}" data-sonuc-karar style="display:flex;flex-wrap:wrap;gap:var(--b-3,12px)"><label style="display:flex;gap:6px;align-items:center"><input type="radio" name="tuttu" value="1" required style="width:auto;flex:none"> ${esc(W('st_resultYes'))}</label><label style="display:flex;gap:6px;align-items:center"><input type="radio" name="tuttu" value="0" required style="width:auto;flex:none"> ${esc(W('st_resultNo'))}</label></div>` : ''}
    <button type="submit" class="dug ikinci kucuk">${esc(W('st_resultSave'))}</button></form><p class="uyari" data-sonuc-hata hidden>${esc(W('st_resultFail'))}</p>`;
}
const rowWord = r => r.izlenme == null && r.gercek ? `${r.yer}: ${r.gercek}` : W('st_resultRow', r.yer, r.izlenme);
function resultHtml(rows, c){
  return `<h3>${esc(W('st_result'))}</h3><p class="soluk">${esc(W('st_resultWhat'))}</p>${cardLine(c)}${formHtml(c)}
    ${rows.length ? `<ul class="work-list">${rows.slice().reverse().map(r => `<li data-sonuc><span class="work-row">${/^https?:\/\//.test(r.link || '') ? `<a href="${esc(r.link)}" target="_blank" rel="noopener">${esc(rowWord(r))}</a>` : esc(rowWord(r))}</span></li>`).join('')}</ul>` : ''}`;
}
/* The form's fields as the route wants them; a save says whether it held. */
async function saveResult(istek, form, pid, extra){
  const g = new FormData(form), t = g.get('tuttu');
  const r = await istek('/api/v2/teslim-masa/sonuc', { project_id: pid, yer: g.get('yer'), link: g.get('link'), izlenme: g.get('izlenme'), gercek: g.get('gercek') || '', ...(t == null ? {} : { tuttu: t === '1' }), ...extra });
  const bad = !r || r.ok === false || r._kod >= 400, note = form.parentElement.querySelector('[data-sonuc-hata]'); if(note) note.hidden = !bad;
  return bad ? null : r.data || {};
}
let deskRun = 0, desk = null;
/* Only a part whose words changed is redrawn: the film keeps playing and a half-typed field stays. */
function deskOpen(host, pid, file){
  const run = ++deskRun, last = {};
  const put = (sel, html) => { const el = host.querySelector(sel); if(!el) return; el.hidden = !html; if(last[sel] !== html){ last[sel] = html; el.innerHTML = html; } };
  const url = '/api/v2/teslim-masa?project_id=' + encodeURIComponent(pid) + '&dosya=' + encodeURIComponent(file.rel);
  const read = async () => {
    if(run !== deskRun || !host.isConnected) return;
    let d; try{ d = await getData(url); }catch(_){ if(run === deskRun) put('[data-studio-bar]', `<p class="soluk">${esc(W('st_loadFail'))}</p>`); return; }
    if(run !== deskRun) return;
    put('[data-studio-bar]', barHtml(d.olcum));
    put('[data-desk-copies]', copiesHtml(pid, d.kopyalar));
    put('[data-desk-edit]', d.duzenle ? editHtml(d.duzenle) : '');
    put('[data-desk-result]', resultHtml(d.sonuclar, d.olcum_karti));
    if(d.olcum.durum === 'olculuyor' || (d.kopyalar.is || {}).durum === 'calisiyor' || ((d.duzenle || {}).is || {}).durum === 'calisiyor') setTimeout(read, 1500);
  };
  desk = { pid, file, read };
  read();
}
const deskBlocks = '<div class="studio-blocks"><section class="studio-block" data-desk-copies></section><section class="studio-block" data-desk-edit hidden></section><section class="studio-block" data-desk-result></section></div>';

/* The Activity tab: what the agents on this job really did, from the session events the agent panel reads. */
window.perdeArkasi = async (el, pid) => {
  let rows = [];
  try{ rows = (await getData('/api/v2/agent-panel')).agents.filter(a => a.project === pid); }catch(_){ if(el.isConnected) el.innerHTML = `<p class="soluk">${esc(W('st_loadFail'))}</p>`; return; }
  if(!el.isConnected) return;
  const lines = rows.flatMap(a => { const files = (a.files || []).filter(f => f.read || f.wrote).slice(0, 8);
    return files.length ? files.map(f => W('st_actFile', a.name, f.file, f.read, f.wrote)) : a.title ? [W('st_actBusy', a.name, a.title)] : []; });
  el.innerHTML = lines.length ? `<ul class="work-list" data-work-activity-list>${lines.map(t => `<li><span class="work-row">${esc(t)}</span></li>`).join('')}</ul>` : `<p class="soluk">${esc(W('st_actNone'))}</p>`;
};

/* ---------- the work panel: Changes, Tasks, Agents, Activity ---------- */
const openTab = {};
async function agentsHtml(pid, job){
  let rows = [];
  try{ rows = (await getData('/api/v2/agent-panel')).agents.filter(a => a.project === pid && a.group !== 'finished'); }catch(_){ return `<p class="soluk">${esc(W('st_loadFail'))}</p>`; }
  const waits = job.view.waiting_for_person.length;
  const person = waits ? `<li><span class="work-row"><b>${esc(W('st_person'))}</b><span class="soluk">${esc(W('st_personWait', waits))}</span></span></li>` : '';
  if(!rows.length && !person) return `<p class="soluk">${esc(W('st_noAgents'))}</p>`;
  return `<ul class="work-list">${person}${rows.map(a => `<li><button type="button" class="work-row" ${a.card ? `data-work-card="${esc(a.card)}"` : ''}><b>${esc(a.name || a.title)}</b><span class="soluk">${esc(stateWord(a.group))}${a.title ? ' · ' + esc(a.title) : ''}</span></button></li>`).join('')}</ul>`;
}
function changesHtml(job){
  return job.files.length ? `<ul class="work-list">${job.files.map(f => `<li><button type="button" class="work-row" data-work-file="${esc(f.rel)}"><b>${esc(f.name)}</b><span class="soluk">${esc(f.card ? f.card.title || '' : f.rel)}</span></button></li>`).join('')}</ul>`
    : `<p class="soluk">${esc(W('st_noChanges'))}</p>`;
}
function tasksHtml(job){
  return job.view.cards.length ? `<ul class="work-list">${job.view.cards.map(c => `<li><button type="button" class="work-row" data-work-card="${esc(c.work_id)}"><b>${esc(c.title)}</b><span class="soluk">${esc(stateWord(c.status))}</span></button></li>`).join('')}</ul>`
    : `<p class="soluk">${esc(W('st_noTasks'))}</p>`;
}
/* box: where the panel goes. act: {file(rel), card(id)} decides what a row opens on this screen. */
async function drawPanel(box, pid, act, shared){
  if(!box) return;
  const hasActivity = typeof window.perdeArkasi === 'function';
  const tabs = [['changes', W('st_changes')], ['tasks', W('st_tasks')], ['agents', W('st_agents')], ...(hasActivity ? [['activity', W('st_activity')]] : [])];
  let tab = openTab[pid] || 'changes'; if(!tabs.some(t => t[0] === tab)) tab = 'changes';
  let job = shared;
  if(!job){ try{ job = await readJob(pid); }catch(_){ if(box.isConnected) box.innerHTML = `<p class="soluk">${esc(W('st_loadFail'))}</p>`; return; } }
  if(!box.isConnected) return;
  const body = tab === 'changes' ? changesHtml(job) : tab === 'tasks' ? tasksHtml(job) : tab === 'agents' ? await agentsHtml(pid, job) : '<div data-work-activity></div>';
  if(!box.isConnected) return;
  box.innerHTML = `<div class="work-tabs" role="tablist" aria-label="${esc(W('st_panel'))}">${tabs.map(([k, t]) => `<button type="button" role="tab" aria-selected="${k === tab}" class="${k === tab ? 'on' : ''}" data-work-tab="${k}">${esc(t)}</button>`).join('')}</div><div class="work-body" role="tabpanel">${body}</div>`;
  const place = box.querySelector('[data-work-activity]'); if(place) window.perdeArkasi(place, pid);
  box.onclick = e => {
    const t = e.target.closest('[data-work-tab]'); if(t){ openTab[pid] = t.dataset.workTab; return drawPanel(box, pid, act, job); }
    const f = e.target.closest('[data-work-file]'); if(f) return act.file(f.dataset.workFile);
    const c = e.target.closest('[data-work-card]'); if(c) return act.card(c.dataset.workCard);
  };
}
/* From anywhere: go to this job's Studio (or a card) in the canvas room. */
function enterRoom(pid, then){
  const room = window.TV, open = room && room.PID && room.PID() === pid, kok = document.getElementById('tvk');
  if(open && kok && !kok.hidden) return then(room);
  pendingEntry = { pid, then };
  if(open) room.V.g = 'studio';  // same project reopened: the room redraws the view it remembers
  window.studioWanted = pid;  // a different project: the room opens this view first
  git('tuval', pid);
}
let pendingEntry = null;
window.studyo = {
  layerBar(pid){ return `<nav class="studio-layers" aria-label="${esc(W('st_layers'))}" data-studio-layers="${esc(pid)}"><button type="button" data-studio-go="chat">${esc(W('st_chat'))}</button><button type="button" data-studio-go="canvas">${esc(W('st_canvas'))}</button><button type="button" data-studio-go="studio">${esc(W('st_studio'))}</button></nav>`; },
  /* the project page's panel (proje.js) */
  mount(box, pid){
    const go = (extra) => enterRoom(pid, r => r.studioShow(extra));
    box.innerHTML = this.layerBar(pid) + '<div data-work-panel-inner></div>';
    box.querySelector('[data-studio-layers]').onclick = e => { const b = e.target.closest('[data-studio-go]'); if(!b) return;
      if(b.dataset.studioGo === 'chat') return window.asistanPanel ? window.asistanPanel() : cekmeceAc();
      if(b.dataset.studioGo === 'canvas') return git('tuval', pid);
      go({}); };
    drawPanel(box.querySelector('[data-work-panel-inner]'), pid, { file: rel => go({ file: rel }), card: id => enterRoom(pid, r => r.studioToCard(id)) });
  },
  hasOutput: k => cardFiles(k).length > 0,
  /* the measure card's own panel (tuval-kart.js): the same words and the same form */
  resultCard(c){ return `<h4 style="margin:0 0 6px">${esc(W('st_result'))}</h4>${cardLine(c)}${c.vakti ? formHtml(c) : ''}`; },
  resultClosed(s){ return `<h4 style="margin:0 0 6px">${esc(W('st_result'))}</h4><p data-sonuc-kapandi style="margin:0">${esc(W('st_resultClosed', s.gercek, s.tuttu))}</p>`; },
  saveResult
};

/* ---------- the view inside the canvas room ---------- */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
  const { KOK, $, V } = ns;
  const stage = document.createElement('section'); stage.id = 'studio'; stage.setAttribute('aria-label', W('st_studio'));
  stage.innerHTML = '<div class="studio-stage" data-studio-stage></div><aside class="studio-side work-panel" data-studio-panel aria-label="' + esc(W('st_panel')) + '"></aside>';
  $('#govde').appendChild(stage);
  const bar = document.createElement('span'); bar.className = 'seg studio-seg'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', W('st_layers'));
  bar.innerHTML = [['chat', 'st_chat'], ['canvas', 'st_canvas'], ['studio', 'st_studio']].map(([k, w]) => `<button type="button" class="dug2" data-studio-go="${k}" aria-pressed="${k === 'canvas'}"><span>${esc(W(w))}</span></button>`).join('');
  KOK.querySelector('.tv-baslik').appendChild(bar);  // beside the job's name: the top row keeps its measured fit
  const canvasView = () => innerWidth < 760 ? 'liste' : 'tuval';
  let current = { file: null }, lastRel = '';
  async function draw(){
    const pid = ns.PID(), host = stage.querySelector('[data-studio-stage]');
    let job = null;
    try{ job = await readJob(pid); }catch(_){ /* a draft canvas has no job behind it: shown as an empty stage */ }
    if(V.g !== 'studio' || ns.PID() !== pid) return;
    const files = job ? job.files : [];
    // a new version or a copy is nobody's card yet, and still plays here
    const made = current.file && /^teslim\/(surumler|kopyalar)\//.test(current.file) && kindOf(current.file) === 'video' ? { rel: current.file, name: baseName(current.file), kind: 'video', card: null } : null;
    const file = files.find(f => f.rel === current.file) || made || (current.card && files.find(f => f.card && (f.card.id === current.card || f.card.work_id === current.card))) || files[0];
    deskRun++; desk = null;
    if(!file){ host.innerHTML = emptyHtml(job && job.view); stage.querySelector('[data-studio-panel]').innerHTML = ''; }
    else {
      host.innerHTML = `<header class="studio-head"><h2 class="b-kucuk">${esc(file.name)}</h2>${file.kind === 'pdf' ? `<a class="metin-dug" href="${fileUrl(pid, file.rel)}" target="_blank" rel="noopener">${esc(W('st_newTab'))}</a>` : ''}</header>${file.kind === 'video' ? `<div class="studio-film"><div class="studio-frame">${stageHtml(pid, file)}</div><aside class="studio-bar" data-studio-bar aria-label="${esc(W('st_barHead'))}"></aside></div>` : `<div class="studio-frame">${stageHtml(pid, file)}</div>`}${whoLine(file)}${file.kind === 'video' ? deskBlocks : ''}`;
      if(file.rel !== lastRel){ lastRel = file.rel; host.scrollTop = 0; }  // another film starts from its top
      wireStage(host, pid, file);
      if(file.kind === 'video') deskOpen(host, pid, file);
    }
    if(job) drawPanel(stage.querySelector('[data-studio-panel]'), pid, { file: rel => show({ file: rel }), card: toCard }, job);
  }
  function show(what){ current = { file: null, ...what }; if(ns.ayrintiKapat) ns.ayrintiKapat(); if(V.g === 'studio') draw(); else ns.gorunumSec('studio', true); }
  function toCard(id){ stage.querySelectorAll('video,audio').forEach(m => m.pause()); ns.gorunumSec(canvasView(), true); if(ns.ayrintiAc && ns.dug(id)) ns.ayrintiAc(id); }
  bar.addEventListener('click', e => { const b = e.target.closest('[data-studio-go]'); if(!b) return;
    if(b.dataset.studioGo === 'chat') return KOK.querySelector('#tvAsistan').click();
    if(b.dataset.studioGo === 'canvas') return ns.gorunumSec(canvasView(), true);
    show({}); });
  stage.addEventListener('click', async e => {
    const c = e.target.closest('[data-studio-card]'); if(c) return toCard(c.dataset.studioCard);
    const l = e.target.closest('[data-studio-layer]'); if(l) return ns.gorunumSec(canvasView(), true);
    const f = e.target.closest('[data-studio-folder]'); if(f) return ns.istek('/api/v2/klasor-ac', { k: 'projeler', p: f.dataset.studioFolder });
    const v = e.target.closest('[data-studio-file]'); if(v) return show({ file: v.dataset.studioFile });
    if(!desk) return;
    if(e.target.closest('[data-kopya-yap]')){ await ns.istek('/api/v2/teslim-masa/kopya', { project_id: desk.pid, dosya: desk.file.rel }); return desk.read(); }
    const al = e.target.closest('[data-kopya-al]');
    if(al){ const t = stage.querySelector('[data-kopya-metin]');
      try{ await navigator.clipboard.writeText(t.value); al.textContent = W('st_descCopied'); }catch(_){ t.select(); }
      return; }
    if(e.target.closest('[data-surum-yap]')){ const degerler = {}; stage.querySelectorAll('[data-degisken]').forEach(i => { degerler[i.dataset.degisken] = i.value; });
      await ns.istek('/api/v2/teslim-masa/surum', { project_id: desk.pid, degerler }); return desk.read(); }
  });
  stage.addEventListener('submit', async e => { const form = e.target.closest('[data-sonuc-form]'); if(!form || !desk) return; e.preventDefault();
    const d = await saveResult(ns.istek, form, desk.pid, { dosya: desk.file.rel });
    if(d){ if(d.kapanan) ns.durumAl(desk.pid, true); desk.read(); } });
  // the "Open in Studio" button on a delivered card
  KOK.addEventListener('click', e => { const b = e.target.closest('[data-studio-open]'); if(b) show({ card: b.dataset.studioOpen }); });
  return {
    studioSync(g){  // called by the room whenever the view changes
      bar.querySelectorAll('[data-studio-go]').forEach(b => { const k = b.dataset.studioGo; b.setAttribute('aria-pressed', String(k === 'studio' ? g === 'studio' : k === 'canvas' && g !== 'studio')); });
      if(g === 'studio'){ draw(); if(pendingEntry && pendingEntry.pid === ns.PID()){ const p = pendingEntry; pendingEntry = null; p.then(window.TV || ns); } }
      else { deskRun++; stage.querySelectorAll('video,audio').forEach(m => m.pause()); }
    },
    studioShow: show, studioToCard: toCard
  };
});
})();
