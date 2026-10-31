/* Ellipix · NEW WORK: the first screen (Tur 23, BILGI-MIMARISI.md › First screen, yonler/a-ilk.png).
   Owner 28 Oct (PLAN-KONUSMASI-TASARIM-28EKI.md): everything stays on this page, no jump to the side panel.
   One sentence -> questions that fit the job (the person's assistant writes them when one is ready, else the kind's
   own) -> the plan sheet the desk draws (/api/v2/plan/sheet; Fix = a new version, old ones kept) -> one sentence of
   what approval does -> the project folder with the plan inside it -> the cards.
   "New work" in the rail, N, "+", an empty project and the command palette all land here. */
sozlukEkle({
en:{ b_yeni:'New job', n_yeni:'Write what you want in one sentence. Ellipix asks up to 3 questions, makes a plan, and starts only after your yes.',
  yn_kas:'You start it, Ellipix carries it to delivery', yn_bas:'What shall we do?',
  yn_adim:['Sentence','Questions','Plan','Approval','Job cards'],
  yn_ph:'Write what you want in one sentence. e.g. A 60-second trailer edit for Nosferatu.',
  yn_gonder:'Start', yn_senin:'Your sentence', yn_bekle:'Preparing the questions…',
  yn_kucuk:'Only a note, a link or a file?', yn_tur:{not:'Note', is:'Job', proje:'Empty project', link:'Web address', dosya:'File', ogret:'Teach a skill'},
  yn_taslak:'Plan outline · your answers shape it', yn_ajan:'agent’s work', yn_sen:'your approval',
  yn_iskelet:[['Intent','What you want, in one sentence'],['Questions','Up to 3, with ready choices'],['Plan','Steps, who does each, how we judge it'],['Cards','One card per job on the canvas'],['Production','The agent does the work'],['Check','The result against the measure'],['Delivery','You approve what goes out'],['Result','Did it work? One lesson kept']],
  yn_hazir:'Or start from an example', yn_closed:b=>`The ${b} method is not open on this desk; this job is planned with the general 8 steps.`,
  yn_questionsHead:'A few questions first', yn_brainAsks:'Your assistant is writing questions for this job…', yn_stepsWriting:'Your assistant is writing the steps for this very job; the sheet updates by itself…', yn_noBrain:'No helper is connected, so these are the ready questions. A connected helper writes questions for this very job.', yn_connect:'Connect a helper', yn_lockedBrain:n=>`${n} is connected, but its permission to go online is off, so it cannot answer; these are the ready questions.`, yn_mcpBrain:n=>`${n} is connected, but it works in its own window: open it there and say "check my Ellipix work". These are the ready questions.`, yn_sheet:'Plan sheet', yn_version:n=>`Version ${n}`,
  yn_download:'Export (HTML)', yn_fixPh:'What should change? e.g. make it shorter, do the pictures first.', yn_fix:'Fix (new version)',
  yn_approval:(n,k,sen)=>sen ? `If you approve this plan: the project folder opens, ${n} cards are made, and the first card is yours: “${k}”.` : `If you approve this plan: the project folder opens, ${n} cards are made, and the agent starts with: “${k}”.`,
  yn_toolNeeded:a=>`This plan needs these tools: ${a}.`, yn_notConnected:'not connected', yn_price:{free:'free', paid:'paid', not_checked:'price not checked'}, yn_toolConnect:'Connect', yn_connectAll:'Connect all', yn_toolNote:'Each one goes through the security check; nothing is connected without your click.',
  yn_clarifyHead:'Did you mean this?', yn_clSentence:'What we understood', yn_clWho:'Who it is for', yn_clOut:'What comes out at the end', yn_clYes:'Yes, this is right', yn_clSaved:'Saved. You can still change it.', yn_clNeed:'Who it is for and what comes out must be written before approval.',
  yn_stepsBy:n=>`${n} is writing the steps for this very job; the sheet updates by itself…`, yn_toolsLooking:'Your assistant is searching for tools and real examples for this plan; you can approve meanwhile.',
  yn_platformHead:'Where will you share it?', yn_platform:{reels:'Reels/TikTok', youtube:'YouTube', x:'X', diger:'Other'}, yn_platformOther:'somewhere else', yn_platformLine:'Where it goes', yn_clear:'Clear the choice',
  yn_tryAgain:'Try again', yn_changeModel:'Change the model', yn_failNote:'This is the ready plan for now. Try again or change the model.', yn_failNoteQ:'These are the ready questions for now; the plan is written after your answers.', yn_toolOptional:a=>`Suggested, not required: ${a}.`, yn_closedReady:b=>`The ${b} method is not open on this desk; this job is planned with its ready steps.`,
  yn_producerNeed:y=>`No producer is chosen for: ${y}. Choose one and the agent makes it itself.`, yn_producerPick:'Choose a producer', yn_slot:{gorsel:'image', video:'video', ses:'voice', muzik:'music'},
  yn_noIdea:'I have no idea yet, ask me', yn_startMode:{belirsiz:'I am not sure yet', mevcut:'I have existing work'}, yn_likeThis:'Should look like this (optional web address)', yn_way:{ucretsiz:'Free', karma:'Mixed', en_iyisi:'The best'}, yn_wayLabel:'Way', yn_wayNote:'The bar is the same on every way.', yn_dirs:'Pick a direction',
  yn_approve:'Approve', yn_approveNote:'Nothing is made before you approve.', yn_opened:'The project is open', yn_folder:'Project folder', yn_folderOpen:'Open folder', yn_cards:'Open the cards', yn_cardCount:n=>`${n} cards were made.`, yn_noPage:'The plan sheet could not be drawn.',
  yn_ornek:[['Short video','From script to shoot','A 30-second opening film for my cafe that makes people feel at home'],['Research report','From a question to a report','Compare the 5 best free subtitle tools for Turkish and write a one-page report'],['Product page','From an offer to a page','A one-page site for my handmade candles with prices and an order form']] },
tr:{ b_yeni:'Yeni iş', n_yeni:'Ne istediğini bir cümleyle yaz. Ellipix en çok 3 soru sorar, plan çıkarır, senin onayınla başlar.',
  yn_kas:'Sen başlatırsın, Ellipix teslime götürür', yn_bas:'Ne yapalım?',
  yn_adim:['Cümle','Sorular','Plan','Onay','İş kartları'],
  yn_ph:'Ne yapmak istediğini bir cümleyle yaz. Örnek: Nosferatu için 60 saniyelik bir fragman kurgusu.',
  yn_gonder:'Başla', yn_senin:'Senin cümlen', 
  yn_platformHead:'Nerede paylaşacaksın?', yn_platform:{reels:'Reels/TikTok', youtube:'YouTube', x:'X', diger:'Diğer'}, yn_platformOther:'başka bir yer', yn_platformLine:'Paylaşılacak yer', yn_clear:'Seçimi kaldır',
  yn_kucuk:'Yalnız bir not, bağlantı ya da dosya mı?', yn_tur:{not:'Not', is:'İş', proje:'Boş proje', link:'Web adresi', dosya:'Dosya', ogret:'Beceri öğret'},
  yn_taslak:'Plan taslağı · cevaplarınla netleşir', yn_ajan:'ajanın işi', yn_sen:'senin onayın',
  yn_iskelet:[['Niyet','Ne istediğin, bir cümleyle'],['Sorular','En çok 3, hazır seçenekli'],['Plan','Adımlar, kimin yapacağı, nasıl ölçüleceği'],['Kartlar','Her iş tuvalde bir kart'],['Üretim','İşi ajan yapar'],['Kontrol','Sonuç ölçüye göre bakılır'],['Teslim','Dışarı çıkanı sen onaylarsın'],['Sonuç','İşe yaradı mı? Bir ders kalır']],
  yn_hazir:'Ya da hazır bir başlangıç', 
  yn_approve:'Onayla', yn_approveNote:'Onay vermeden üretim başlamaz.', 
  yn_ornek:[['Kısa video','Senaryodan çekime','Kafemin açılışı için insanlara kendini evinde hissettiren 30 saniyelik bir film'],['Araştırma raporu','Sorudan rapora','Türkçe için en iyi 5 ücretsiz altyazı aracını karşılaştır, tek sayfalık rapor yaz'],['Ürün sayfası','Tekliften sayfaya','El yapımı mumlarım için fiyatları ve sipariş formu olan tek sayfalık bir site']] }
});
(() => {
"use strict";
// Tur 23 UC-BOYUT moment 1: the plan settles step by step the first time it is drawn on this page, then it stays still
let ynOlustu = false; const ynIlkKez = () => !ynOlustu && (ynOlustu = true);
sozlukEkle({en:{ yn_styleHead:'Pick a style (optional)', yn_styleSearch:'Search styles', yn_styleAdd:'Add to my sentence', yn_styleAdded:'Added', yn_styleNone:'No style matches this search.', yn_styleFail:'The styles could not be read.', yn_styleLine:'Style',
  yn_styleGroup:{film:'Film',motion:'Motion graphics',kit:'Design kit'}, yn_styleFits:'Best for', yn_styleLight:'Light', yn_styleDark:'Dark',
  yn_styleSource:{film:'Names and colours from the lemo-opuscar repo (MIT); colours measured from each style poster. Sentences are ours.',motion:'Names and colours from the mg-styles-15 repo (MIT); colours measured from each film cover. Sentences are ours.',kit:'Names and colours from the WrongStack design kits (MIT). Sentences are ours.'} }});
const Y = (k, ...x) => { const S0 = (YEREL.yeni || {}), v = (S0[A.dil] || S0.tr || {})[k] ?? (S0.tr || {})[k]; return typeof v === 'function' ? v(...x) : v; };
// who does each of the 8 steps: the agent (amber square) or you (ink dot)
const KIM = ['sen', 'sen', 'ajan', 'ajan', 'ajan', 'ajan', 'sen', 'sen'];
function plan(){ const id = window.yeniPlan; return id ? (V.planlar || []).find(x => x.id === id) : null; }
function adim(p){ if(!window.yeniCumle && !p) return 0; if(!p) return 1; if(/hazirlaniyor|soru/.test(p.durum)) return 1; if(p.durum === 'hazir') return 3; if(p.durum === 'acildi') return 4; return 2; }
const isaret = k => `<i class="${k === 'ajan' ? 'kare-i' : 'nokta-i'}" aria-hidden="true"></i>`;
const son = p => ((p.surumler || []).slice(-1)[0] || {}).kart || {};
// the sheet comes from the desk (one renderer for the page and the exported file); cached per version and language
const sayfa = {}, pageChoice = {};
const pageKey = (p, v) => [p.id, v || 0, (p.surumler || []).length, (p.sorular || []).map(q => q.cevap || '').join('|'), JSON.stringify(son(p).netlesme || {}), A.dil].join('·');
async function pageGet(p){
  const v = pageChoice[p.id] || 0, k = pageKey(p, v); if(sayfa[k]) return sayfa[k];
  const r = await fetch(`/api/v2/plan/sheet?plan_id=${encodeURIComponent(p.id)}&version=${v}&lang=${A.dil}`), j = await r.json();
  if(!r.ok) throw new Error((j.error || {}).message || Y('yn_noPage'));
  return (sayfa[k] = j.data);
}
function pageHtml(p){
  const d = sayfa[pageKey(p, pageChoice[p.id] || 0)], n = (p.surumler || []).length, id = esc(p.id);
  const surumler = n > 1 ? (p.surumler || []).map((s, i) => `<button type="button" class="cip kucuk${(d && d.version === i + 1) ? ' an-c' : ''}" data-ynsurum="${i + 1}" data-id="${id}" aria-pressed="${!!(d && d.version === i + 1)}">${esc(Y('yn_version', i + 1))}</button>`).join('') : '';
  const onay = d && d.approve, sen = onay && !onay.first_agent;
  return `<section class="yn-plan" aria-labelledby="yn-sheet-head"><div class="yn-sheet-head"><h2 class="b-kucuk" id="yn-sheet-head">${esc(Y('yn_sheet'))}</h2>${surumler || (d ? `<span class="cip kucuk durgun">${esc(Y('yn_version', d.version))}</span>` : '')}<button type="button" class="metin-dug" data-ynindir="${id}" ${d ? '' : 'disabled'}>${esc(Y('yn_download'))}</button></div>
    ${d ? `<iframe class="yn-sheet" title="${esc(Y('yn_sheet'))}" sandbox="allow-same-origin" srcdoc="${esc(d.html)}"></iframe>` : `<p class="yn-bekle panel" role="status" data-ynpafta="${id}">…</p>`}
    <div class="yn-fix"><textarea id="pl-not-${id}" rows="2" aria-label="${esc(Y('yn_fix'))}" placeholder="${esc(Y('yn_fixPh'))}"></textarea><div><button type="button" class="dug ikinci kucuk" data-plis="duzelt" data-id="${id}">${esc(Y('yn_fix'))}</button></div></div>
    ${p.steps_pending ? `<p class="yn-bekle" role="status" data-rota="yn-adim-yaziyor">${esc(p.steps_ad ? Y('yn_stepsBy', p.steps_ad) : Y('yn_stepsWriting'))}</p>` : ''}${p.tools_pending ? `<p class="yn-bekle" role="status" data-rota="yn-arac-ariyor">${esc(Y('yn_toolsLooking'))}</p>` : ''}${failHtml(p)}${onay ? `<div class="yn-approval panel"><p data-rota="yn-onay-cumle">${esc(Y('yn_approval', onay.cards, sen ? onay.first : onay.first_agent, sen))}</p>${producerHtml(onay)}${missingHtml(onay, id)}${(onay.fields_missing || []).length ? `<p class="yn-not" data-rota="yn-alan-eksik">${esc(Y('yn_clNeed'))}</p>` : ''}<button type="button" class="dug yesil" data-ynonay="${id}"${p.steps_pending || (onay.fields_missing || []).length ? ' disabled' : ''}>${esc(Y('yn_approve'))}</button><p class="soluk" style="margin:6px 0 0;font-size:var(--t-3)" data-rota="yn-onay-not">${esc(Y('yn_approveNote'))}</p></div>` : ''}</section>`;
}
// the assistant could not write the plan: said here with the reason, never a silent template (31 Oct)
function failHtml(p){
  const h = p.steps_hata; if(!h || p.steps_pending) return '';
  return `<div class="yn-not" role="alert" data-rota="yn-adim-hata"><p style="margin:0 0 6px">${esc(h.metin)} ${placeButton(h.metin)}</p><p class="soluk" style="margin:0 0 6px">${esc(Y(p.durum === 'soru' ? 'yn_failNoteQ' : 'yn_failNote'))}</p><div class="dugmeler" style="margin:0"><button type="button" class="dug kucuk" data-ynyeniden="${esc(p.id)}">${esc(Y('yn_tryAgain'))}</button><button type="button" class="dug ikinci kucuk" data-ynmodel="${esc(h.ad || '')}">${esc(Y('yn_changeModel'))}</button></div></div>`;
}
function producerHtml(onay){
  const L = onay.producer_missing || []; if(!L.length) return '';
  const ad = L.map(y => (Y('yn_slot') || {})[y] || y).join(', ');
  return `<div class="yn-araclar" data-rota="yn-uretici"><p>${esc(Y('yn_producerNeed', ad))}</p><button type="button" class="cip kucuk" data-ynuretici="1">${esc(Y('yn_producerPick'))}</button></div>`;
}
// "did you mean this?": the plan proposes, the person corrects; nobody fills a form (L19, E2)
function clarifyHtml(p){
  const n = son(p).netlesme; if(!n) return '';
  const id = esc(p.id), alan = (k, l, v) => `<label class="etiket" style="display:block;margin-top:8px" for="yn-cl-${k}">${esc(l)}</label><input id="yn-cl-${k}" data-yncl="${k}" style="width:100%" value="${esc(v || '')}">`;
  return `<section class="yn-clarify panel" data-rota="yn-netlesme" aria-labelledby="yn-cl-bas" style="padding:12px 14px;margin:10px 0"><h2 class="b-kucuk" id="yn-cl-bas">${esc(Y('yn_clarifyHead'))}</h2>
    ${alan('cumle', Y('yn_clSentence'), n.cumle || p.hayal)}${alan('kim_icin', Y('yn_clWho'), n.kim_icin)}${alan('son_cikti', Y('yn_clOut'), n.son_cikti)}
    <div class="dugmeler" style="margin:8px 0 0"><button type="button" class="dug kucuk" data-ynclevet="${id}">${esc(Y('yn_clYes'))}</button>${n.onay ? `<span class="soluk" style="align-self:center;font-size:var(--t-3)">${esc(Y('yn_clSaved'))}</span>` : ''}</div></section>`;
}
/* owner 28 Oct: the tools the plan chose that are not connected yet, named next to Approve; Connect / Connect all open
   the same security check (Connections > Bring your own tool), one row each, nothing connected without the click */
function missingHtml(onay, id){
  const L = onay.tools_missing || []; if(!L.length) return '';
  const ad = L.map(x => `${x.ad.split(' (')[0]} (${Y('yn_notConnected')} · ${(Y('yn_price') || {})[x.ucret] || x.ucret})`).join(', ');
  return `<div class="yn-araclar" data-rota="yn-araclar"><p>${esc(Y('yn_toolOptional', ad))}</p><div class="dugmeler" style="margin:4px 0">${L.map((x, i) => `<button type="button" class="cip kucuk" data-ynarac="${i}" data-id="${id}">${esc(Y('yn_toolConnect'))}: ${esc(x.ad.split(' (')[0])}</button>`).join('')}${L.length > 1 ? `<button type="button" class="dug ikinci kucuk" data-ynarac="hepsi" data-id="${id}">${esc(Y('yn_connectAll'))}</button>` : ''}</div><p class="soluk" style="font-size:var(--t-3)">${esc(Y('yn_toolNote'))}</p></div>`;
}
function folderHtml(p){
  const k = p.klasor, n = (p.kartlar || []).length + (p.olcum_kartlari || []).length;
  return `<section class="yn-folder panel" data-rota="yn-folder" aria-labelledby="yn-acildi-bas"><h2 class="b-kucuk" id="yn-acildi-bas">${esc(Y('yn_opened'))}</h2>
    ${k ? `<div class="etiket">${esc(Y('yn_folder'))}</div><div class="mono" data-rota="yn-klasor-yol">projeler/${esc(k.key)}/</div><ul>${(k.files || []).map(f => `<li>${esc(f)}</li>`).join('')}</ul>` : ''}
    <p>${esc(Y('yn_cardCount', n))}</p><div class="dugmeler" style="margin:0">${k ? `<button type="button" class="cip kucuk" data-medyaklasor2="${esc(k.key)}">${esc(Y('yn_folderOpen'))}</button>` : ''}${p.proje ? `<button type="button" class="dug kucuk" data-yntuval="${esc(p.proje)}">${esc(Y('yn_cards'))}</button>` : ''}</div></section>`;
}
let questionsTimer = null;
const waiting = p => p.questions_pending || p['sorular_bekliyor'];  // the old name, stored before Tur 25
function questionsWait(){ if(questionsTimer) return; let n = 0; questionsTimer = setInterval(async () => { const p = plan(); if(!p || !(waiting(p) || p.steps_pending || p.tools_pending) || ++n > 130 || sekme !== 'yeni'){ clearInterval(questionsTimer); questionsTimer = null; return; } await tazele(true); }, 3000); }
function stepHtml(p){ return (window.icKaynakSatir ? window.icKaynakSatir(p) : '') + stepBody(p); }
function stepBody(p){
  const kapali = son(p).closed_pack || son(p)['paket_kapali'], ust = kapali ? `<p class="yn-not" data-rota="yn-kapali">${esc(Y(kapali.hazir ? 'yn_closedReady' : 'yn_closed', kapali.baslik))}</p>` : '';
  if(p.durum === 'soru'){ if(waiting(p)) questionsWait();
    // what the helper sends late lands below the questions, and the waiting line keeps its place: nothing moves under the mouse (B4)
    return ust + `<section class="yn-questions" aria-labelledby="yn-soru-bas"><h2 class="b-kucuk" id="yn-soru-bas">${esc(Y('yn_questionsHead'))}</h2><p class="yn-bekle" role="status"${waiting(p) ? '' : ' style="visibility:hidden"'}>${esc(Y('yn_brainAsks'))}</p>${window.newBrain && !window.newBrain.ready && window.yeniPlan === p.id ? `<p class="yn-not" data-rota="yn-beyin-yok">${kilitli() ? `${esc(Y('yn_lockedBrain', window.newBrain.kurulum.ad || ''))} <button type="button" class="cip kucuk" data-ynkur="${esc(window.newBrain.kurulum.taki)}">${esc(T(window.newBrain.kurulum.yol === 'abonelik' ? 'ckKurAbonelik' : 'ckKurDisAg', window.newBrain.kurulum.ad || ''))}</button> ` : ''}${kilitli() ? '' : window.newBrain.ad ? esc(Y('yn_mcpBrain', window.newBrain.ad)) : `${esc(Y('yn_noBrain'))} <button type="button" class="cip kucuk" data-ynbagla="1">${esc(Y('yn_connect'))}</button>`}</p>` : ''}${window.planQuestions ? window.planQuestions(p) : ''}</section>` + clarifyHtml(p) + failHtml(p); }
  if(p.durum === 'hazir'){ if(p.steps_pending || p.tools_pending) questionsWait(); return clarifyHtml(p) + pageHtml(p); }  // the sheet says it itself
  if(p.durum === 'acildi') return ust + folderHtml(p);
  return ust + (window.planKart ? window.planKart(p) : '');
}
// connected, but its online permission or sign-in is off: the page says that and opens it, never "no helper"
const kilitli = () => ['abonelik', 'dis_ag'].includes(((window.newBrain || {}).kurulum || {}).yol);
// back from Connections with a helper that can answer now: the job on this page gets its own questions, no new plan
let geriZ = 0;
async function geriDon(){
  if(!window.newBrain || window.newBrain.ready || !window.yeniPlan || Date.now() - geriZ < 10000) return;
  geriZ = Date.now();
  try {
    const s = ((await (await fetch('/api/v2/assistant/brain?proje=')).json()) || {}).data?.secilen;
    if(!s || s.tur === 'mcp') return;
    await post('/api/v2/assistant/setup', {taki: s.id, plan: window.yeniPlan, dil: A.dil});
    window.newBrain = {...window.newBrain, ready: true, ad: s.ad}; await tazele(true); ciz();
  } catch(_) { /* the ready questions stay, the page says why */ }
}
// what the person picks before the sentence: how they start, the way (free / mixed / the best), a page to look like
let startMode = '', wayPick = 'karma', starters = null, starterPacks = [], starterPick = null, platformPick = [];
// the share line lives in the sentence itself (the person sees and edits it); is_tohumu.YER_SATIRI keeps it out of picking the job
const platformLine = () => new RegExp(`\\s*(${Object.values(YEREL.yeni).map(d => d.yn_platformLine).filter(Boolean).join('|')}): [^.]*\\.?`, 'g');
function platformWrite(i){
  if(!i) return;
  const base = i.value.replace(platformLine(), '').trimEnd(), L = platformPick.map(k => k === 'diger' ? Y('yn_platformOther') : Y('yn_platform')[k]);
  i.value = L.length ? `${base ? base + ' ' : ''}${Y('yn_platformLine')}: ${L.join(', ')}.` : base;
}
function pickersHtml(){
  const yon = starterPick ? `<div class="yn-turler" data-rota="yn-yonler">${(starterPick.yonler || []).length ? `<span class="soluk">${esc(Y('yn_dirs'))}</span>` : ''}${(starterPick.yonler || []).map(y => `<button type="button" class="cip kucuk" data-ynyon="${esc(y)}">${esc(y)}</button>`).join('')}<button type="button" class="metin-dug" data-ynkaldir="1">${esc(Y('yn_clear'))}</button></div>` : '';
  return `${yon}<div class="yn-turler" data-rota="yn-platform"><span class="soluk">${esc(Y('yn_platformHead'))}</span>${Object.entries(Y('yn_platform')).map(([k, t]) => `<button type="button" class="cip kucuk${platformPick.includes(k) ? ' an-c' : ''}" aria-pressed="${platformPick.includes(k)}" data-ynyer="${k}">${esc(t)}</button>`).join('')}</div>
    <div class="yn-turler" data-rota="yn-yol"><span class="soluk">${esc(Y('yn_wayLabel'))}</span>${Object.entries(Y('yn_way')).map(([k, t]) => `<button type="button" class="cip kucuk${k === wayPick ? ' an-c' : ''}" aria-pressed="${k === wayPick}" data-ynyol="${k}">${esc(t)}</button>`).join('')}<span class="soluk" style="font-size:var(--t-3)">${esc(Y('yn_wayNote'))}</span></div>
    <div class="yn-turler" data-rota="yn-baslangic"><button type="button" class="metin-dug" data-ynfikir="1">${esc(Y('yn_noIdea'))}</button>${Object.entries(Y('yn_startMode')).map(([k, t]) => `<button type="button" class="cip kucuk${k === startMode ? ' an-c' : ''}" aria-pressed="${k === startMode}" data-ynmod="${k}">${esc(t)}</button>`).join('')}</div>
    <details><summary class="etiket">${esc(Y('yn_likeThis'))}</summary><input id="yn-benzer" type="url" style="width:100%" aria-label="${esc(Y('yn_likeThis'))}" placeholder="https://"></details>`;
}
// "Start" on this page: the plan starts here (no project yet; approval opens its folder), the page shows what comes
window.newStart = async m => {
  window.yeniCumle = m; window.yeniPlan = null; if(sekme === 'yeni') ciz();
  try{ const j = await post('/api/v2/assistant/request', {metin: m, dil: A.dil, page: true, ...(startMode ? {baslangic: startMode} : {}), yol: wayPick, link: (document.getElementById('yn-benzer') || {}).value || ''}); if(!j.data) throw new Error((j.error || {}).message || T('hata'));
    window.yeniPlan = j.data.plan.id; window.newBrain = j.data.brain; await tazele(true); }
  catch(e){ window.yeniCumle = ''; if(sekme === 'yeni'){ await ciz(); const i = document.getElementById('ekle-cumle'); if(i) i.value = m; } tost(e.message || T('hata')); }  // the sentence comes back, nothing is lost
};
/* Style gallery (31 Oct): a separate block on the New job page. The data file holds names, colours and our own text. */
let styleItems = null, styleGroup = 'film', styleQuery = '', styleOpen = false;
const STYLE_GROUPS = ['film', 'motion', 'kit'];
function styleGalleryHtml(){
  return `<details class="style-gallery" data-style-gallery${styleOpen ? ' open' : ''}><summary>${esc(Y('yn_styleHead'))}</summary>
    <div class="style-tabs">${STYLE_GROUPS.map(g => `<button type="button" class="cip kucuk${g === styleGroup ? ' an-c' : ''}" aria-pressed="${g === styleGroup}" data-style-group="${g}">${esc(Y('yn_styleGroup')[g])}</button>`).join('')}<input type="search" data-style-search aria-label="${esc(Y('yn_styleSearch'))}" placeholder="${esc(Y('yn_styleSearch'))}" value="${esc(styleQuery)}"></div>
    <p class="style-source" data-style-source></p><div class="style-grid" data-style-grid></div></details>`;
}
const styleName = s => A.dil === 'en' ? s.name_en : s.name;
const styleText = s => A.dil === 'en' ? s.en : s.tr;
function stylePreview(s){
  if(s.group !== 'kit') return `<div class="style-swatch" aria-hidden="true">${s.palette.map(c => `<i style="background:${esc(c)}"></i>`).join('')}</div>`;
  const tone = (t, w) => `<span style="background:${esc(t.bg)};color:${esc(t.fg)}" title="${esc(Y(w))}">Aa<i style="background:${esc(t.primary)}"></i></span>`;
  return `<div class="style-kit" aria-hidden="true">${tone(s.light, 'yn_styleLight')}${tone(s.dark, 'yn_styleDark')}</div>`;
}
function styleDraw(kok){
  const grid = kok.querySelector('[data-style-grid]'); if(!grid) return;
  kok.querySelector('[data-style-source]').textContent = Y('yn_styleSource')[styleGroup];
  if(!styleItems){ grid.innerHTML = ''; return; }
  const q = styleQuery.trim().toLocaleLowerCase(), L = styleItems.filter(s => s.group === styleGroup && (!q || [s.name, s.name_en, styleText(s)].join(' ').toLocaleLowerCase().includes(q)));
  let last = '';
  grid.innerHTML = L.map(s => { const cat = A.dil === 'en' ? s.category_en : s.category, head = cat && cat !== last ? `<h3 class="style-group">${esc(cat)}</h3>` : ''; last = cat || last;
    return `${head}<article class="style-tile" data-style-id="${esc(s.id)}">${stylePreview(s)}<b>${esc(styleName(s))}</b><p>${esc(styleText(s))}</p>${s.fits && A.dil !== 'en' ? `<p class="style-fits">${esc(Y('yn_styleFits'))}: ${esc(s.fits)}</p>` : ''}<button type="button" class="cip kucuk" data-style-add="${esc(s.id)}">${esc(Y('yn_styleAdd'))}</button></article>`; }).join('') || `<p class="soluk">${esc(Y('yn_styleNone'))}</p>`;
}
function styleBind(kok, box){
  const g = kok.querySelector('[data-style-gallery]'); if(!g) return;
  const load = () => { if(styleItems) return styleDraw(kok);
    fetch('/api/v2/style-gallery').then(r => r.json()).then(j => { styleItems = j.items || []; styleDraw(kok); }, () => { kok.querySelector('[data-style-grid]').textContent = Y('yn_styleFail'); }); };
  g.addEventListener('toggle', () => { styleOpen = g.open; if(g.open) load(); });
  if(styleOpen) load();
  g.querySelector('[data-style-search]').addEventListener('input', e => { styleQuery = e.target.value; styleDraw(kok); });
  g.addEventListener('click', e => {
    const t = e.target.closest('[data-style-group]');
    if(t){ styleGroup = t.dataset.styleGroup; g.querySelectorAll('[data-style-group]').forEach(b => { const on = b === t; b.classList.toggle('an-c', on); b.setAttribute('aria-pressed', String(on)); }); return styleDraw(kok); }
    const a = e.target.closest('[data-style-add]'); if(!a) return;
    const s = styleItems.find(x => x.id === a.dataset.styleAdd), i = box(); if(!s || !i) return;
    const line = `${Y('yn_styleLine')}: ${styleName(s)}. ${styleText(s)}${s.ref ? ` (${s.ref})` : ''}`;  // ref: the catalog card an agent can read the style from
    if(!i.value.includes(line)) i.value = (i.value.trimEnd() ? i.value.trimEnd() + ' ' : '') + line;
    a.textContent = Y('yn_styleAdded'); setTimeout(() => { if(a.isConnected) a.textContent = Y('yn_styleAdd'); }, 1500);
  });
}
// Full view: the focus first (#508), every other starter behind More. Simple has its focus cards on the left (kip.js).
function hazirHtml(){
  const seed = s => `<button type="button" class="yn-ornek" data-ynbaslangic="${esc(s.id)}" aria-pressed="${!!starterPick && starterPick.id === s.id}"><b>${esc(s.baslik)}</b><span>${esc(s.alt)}</span></button>`;
  const seeds = (starters || []).map(seed).join(''), sade = window.kipSade && window.kipSade();
  const odak = sade ? '' : window.kipFocusCards(starterPacks).map(f => `<button type="button" class="yn-ornek" data-ynodak="${esc(f.ad)}" aria-pressed="${!!starterPick && starterPick.id === f.ad}"><b>${esc(f.baslik)}</b><span>${esc(f.ozet)}</span></button>`).join('');
  return `<section class="yn-hazir" aria-labelledby="yn-hazir-bas"><div class="etiket" id="yn-hazir-bas">${esc(Y('yn_hazir'))}</div><div class="yn-ornekler">${sade ? seeds : odak}</div>${!sade && seeds ? `<details><summary class="etiket">${esc(T('kp_more'))}</summary><div class="yn-ornekler">${seeds}</div></details>` : ''}</section>`;
}
BOLUM.yeni = {
  tip: 'calisma',
  ciz(){
    const p = plan(), n = adim(p), cumle = (p && p.hayal) || window.yeniCumle || '';
    const adimlar = `<ol class="yn-adimlar" aria-label="${esc(Y('yn_bas'))}">${Y('yn_adim').map((a, i) => `<li class="${i < n ? 'bitti' : i === n ? 'simdi' : ''}"${i === n ? ' aria-current="step"' : ''}><span class="yn-no">${i < n ? '✓' : i + 1}</span>${esc(a)}</li>`).join('')}</ol>`;
    const yaz = `<div class="yn-yaz panel"><label class="gizli-baslik" for="ekle-cumle">${esc(Y('yn_bas'))}</label>
      <textarea id="ekle-cumle" rows="3" placeholder="${esc(Y('yn_ph'))}"></textarea>
      ${p ? '' : pickersHtml()}
      ${p ? '' : styleGalleryHtml()}
      <div class="yn-yaz-alt"><div class="yn-turler"><span class="soluk">${esc(Y('yn_kucuk'))}</span>${Object.entries(Y('yn_tur')).map(([k, t]) => `<button type="button" class="metin-dug" data-ekletur="${k}">${esc(t)}</button>`).join('')}</div>
        <button type="button" class="dug" id="ekle-cumle-dug">${esc(Y('yn_gonder'))}</button></div></div>`;
    const sol = (cumle ? `<blockquote class="yn-cumle"><div class="etiket">${esc(Y('yn_senin'))}</div><p>${esc(cumle)}</p></blockquote>` : '')
      + (p ? stepHtml(p) : cumle ? `<p class="yn-bekle panel" role="status">${esc(Y('yn_bekle'))}</p>` : '')
      + (!p && !cumle && window.kipSade && window.kipSade() ? '<div data-rota="yn-paket-kartlar"></div>' : '')  // Simple view: trade pack cards, filled by kip.js
      + ((p && p.durum !== 'acildi') || (!p && cumle) ? '' : yaz) + (p || cumle ? '' : (window.planYarim ? window.planYarim() : ''));  // sent and waiting: the questions take this place, nothing else stands in it (B4)
    const sag = `<section class="yn-taslak" aria-labelledby="yn-taslak-bas"><div class="etiket" id="yn-taslak-bas">${esc(Y('yn_taslak'))}</div>
      <ol class="yn-iskelet${ynIlkKez() ? ' olusuyor' : ''}">${Y('yn_iskelet').map(([a, b], i) => `<li class="${i < 2 * n ? 'bitti' : ''}"><span class="yn-no mono">${String(i + 1).padStart(2, '0')}</span><span class="yn-ne"><b>${esc(a)}</b><span>${esc(b)}</span></span>${isaret(KIM[i])}</li>`).join('')}</ol>
      <div class="yn-anahtar soluk">${isaret('ajan')} ${esc(Y('yn_ajan'))} ${isaret('sen')} ${esc(Y('yn_sen'))}</div></section>
      ${p ? '' : hazirHtml()}`;
    return `<div class="yn-ekran"><div class="yn-sol"><div class="sayfa-kas">${isaret('ajan')} ${esc(Y('yn_kas'))}</div><h1 class="b-dev yn-h1" tabindex="-1">${esc(Y('yn_bas'))}</h1>${adimlar}${sol}</div><aside class="yn-sag">${sag}</aside></div>`;
  },
  sonra(kok){
    if(!starters) fetch('/api/v2/plan/starters').then(r => r.json()).then(j => { starters = (j.data || {}).kartlar || []; starterPacks = (j.data || {}).paketler || []; if(sekme === 'yeni') ciz(); }, () => { starters = []; });
    const kutu = () => document.getElementById('ekle-cumle'), kalsin = async fn => { const v = (kutu() || {}).value || ''; fn(); await ciz(); const i = kutu(); if(i) i.value = v; };  // the draw is async: the box is new only after it
    styleBind(kok, kutu);
    const birak = async () => { const v = (kutu() || {}).value || '', o = starterPick ? starterPick.ornek : ''; starterPick = null; await ciz(); const i = kutu(); if(!i) return; i.value = o && v.startsWith(o) ? '' : v; platformWrite(i); };
    const sec = async pick => { if(starterPick && pick && starterPick.id === pick.id) return birak(); starterPick = pick; await ciz(); const i = kutu(); if(!i || !pick) return; i.value = pick.ornek; platformWrite(i); i.focus(); i.setSelectionRange(0, pick.ornek.length); };
    kok.querySelectorAll('[data-ynbaslangic]').forEach(b => { b.onclick = () => sec((starters || []).find(s => s.id === b.dataset.ynbaslangic) || null); });
    kok.querySelectorAll('[data-ynodak]').forEach(b => { b.onclick = () => { const f = window.kipFocusCards(starterPacks).find(x => x.ad === b.dataset.ynodak); sec(f ? {id: f.ad, ornek: f.cumle, yonler: f.secenekler} : null); }; });
    kok.querySelectorAll('[data-ynkaldir]').forEach(b => { b.onclick = birak; });
    kok.querySelectorAll('[data-ynyon]').forEach(b => { b.onclick = () => { const i = kutu(); if(i && starterPick){ i.value = `${starterPick.ornek} (${b.dataset.ynyon})`; platformWrite(i); } }; });
    kok.querySelectorAll('[data-ynyer]').forEach(b => { b.onclick = async () => { const k = b.dataset.ynyer; await kalsin(() => { platformPick = platformPick.includes(k) ? platformPick.filter(x => x !== k) : [...platformPick, k]; }); platformWrite(kutu()); }; });
    kok.querySelectorAll('[data-ynyol]').forEach(b => { b.onclick = () => kalsin(() => { wayPick = b.dataset.ynyol; }); });
    kok.querySelectorAll('[data-ynmod]').forEach(b => { b.onclick = () => kalsin(() => { startMode = startMode === b.dataset.ynmod ? '' : b.dataset.ynmod; }); });
    kok.querySelectorAll('[data-ynfikir]').forEach(b => { b.onclick = () => { startMode = 'fikir_yok'; window.newStart(''); }; });
    kok.querySelectorAll('[data-ynclevet]').forEach(b => { b.onclick = async () => { b.disabled = true; const d = {plan_id: b.dataset.ynclevet}; kok.querySelectorAll('[data-yncl]').forEach(x => { d[x.dataset.yncl] = x.value; });
      try{ const j = await post('/api/v2/plan/clarify', d); if(!j.data) throw new Error((j.error || {}).message || T('hata')); await tazele(true); ciz(); }catch(e){ b.disabled = false; tost(e.message || T('hata')); } }; });
    kok.querySelectorAll('[data-ynyeniden]').forEach(b => { b.onclick = async () => { b.disabled = true; try{ const j = await post('/api/v2/plan/steps-retry', {plan_id: b.dataset.ynyeniden, dil: A.dil}); if(!j.data) throw new Error((j.error || {}).message || T('hata')); await tazele(true); ciz(); }catch(e){ b.disabled = false; tost(e.message || T('hata')); } }; });
    kok.querySelectorAll('[data-ynuretici]').forEach(b => { b.onclick = () => git('ureticiler'); });
    const f = kok.querySelector('iframe.yn-sheet');
    if(f){ const boy = () => { try{ f.style.height = f.contentDocument.documentElement.scrollHeight + 'px'; }catch(_){ } }; f.onload = boy; boy(); }
    const p = plan(), yer = kok.querySelector('[data-ynpafta]');
    if(p && yer) pageGet(p).then(() => { if(sekme === 'yeni') ciz(); }, e => { yer.textContent = e.message; });
    kok.querySelectorAll('[data-ynsurum]').forEach(b => { b.onclick = () => { pageChoice[b.dataset.id] = +b.dataset.ynsurum; ciz(); }; });
    kok.querySelectorAll('[data-ynindir]').forEach(b => { b.onclick = () => { const x = plan(), d = x && sayfa[pageKey(x, pageChoice[x.id] || 0)]; if(!d) return;
      const u = URL.createObjectURL(new Blob([d.html], {type: 'text/html'})), a = document.createElement('a'); a.href = u; a.download = `plan-sayfasi-v${d.version}.html`; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); }; });
    kok.querySelectorAll('[data-ynonay]').forEach(b => { b.onclick = async () => { b.disabled = true;
      try{ const j = await post('/api/v2/plan/approve', {plan_id: b.dataset.ynonay, dil: A.dil}); if(!j.data) throw new Error((j.error || {}).message || T('hata')); delete pageChoice[b.dataset.ynonay]; await tazele(true); }
      catch(e){ tost(e.message || T('hata')); b.disabled = false; } }; });
    kok.querySelectorAll('[data-ynarac]').forEach(b => { b.onclick = () => { const x = plan(), d = x && sayfa[pageKey(x, pageChoice[x.id] || 0)], L = ((d && d.approve) || {}).tools_missing || [];
      const sec = b.dataset.ynarac === 'hepsi' ? L : [L[+b.dataset.ynarac]].filter(Boolean); if(sec.length && window.proposalConnect) window.proposalConnect(sec); }; });
    kok.querySelectorAll('[data-ynmodel]').forEach(b => { b.onclick = () => window.ajanModelAc ? window.ajanModelAc(b.dataset.ynmodel) : git('baglantilar', 'ajanlar'); });
    kok.querySelectorAll('[data-ynbagla]').forEach(b => { b.onclick = () => git('baglantilar', 'ajanlar'); }); kok.querySelectorAll('[data-ynkur]').forEach(b => { b.onclick = async () => { b.disabled = true; try{ const j = await post('/api/v2/assistant/setup', {taki: b.dataset.ynkur, plan: window.yeniPlan, dil: A.dil}); if(!j.data) throw new Error((j.error || {}).message || T('hata')); tost(T('ckKuruldu', window.newBrain.kurulum.ad || '')); window.newBrain = {...window.newBrain, ready: true}; await tazele(true); if(window.ajanSeritTazele) window.ajanSeritTazele(); ciz(); }catch(e){ b.disabled = false; tost(e.message || T('hata')); } }; }); geriDon();
    kok.querySelectorAll('[data-yntuval]').forEach(b => { b.onclick = () => window.tuvalAc ? window.tuvalAc(b.dataset.yntuval) : git('tuval', b.dataset.yntuval); });
  }
};
})();
