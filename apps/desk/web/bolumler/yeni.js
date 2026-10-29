/* Ellipix · NEW WORK: the first screen (Tur 23, BILGI-MIMARISI.md › First screen, yonler/a-ilk.png).
   Owner 28 Oct (PLAN-KONUSMASI-TASARIM-28EKI.md): everything stays on this page, no jump to the side panel.
   One sentence -> questions that fit the job (the person's assistant writes them when one is ready, else the kind's
   own) -> the plan sheet the desk draws (/api/v2/plan/sheet; Fix = a new version, old ones kept) -> one sentence of
   what approval does -> the project folder with the plan inside it -> the cards.
   "New work" in the rail, N, "+", an empty project and the command palette all land here. */
sozlukEkle({
en:{ b_yeni:'New job', n_yeni:'Write what you want in one sentence. Ellipix asks up to 3 questions, makes a plan, and starts only after your yes.',
  yn_kas:'You start it, Ellipix carries it to delivery', yn_bas:'What shall we do today?',
  yn_adim:['Sentence','Questions','Plan','Approval','Job cards'],
  yn_ph:'Write what you want in one sentence. e.g. A 60-second trailer edit for Nosferatu.',
  yn_gonder:'Start', yn_senin:'Your sentence', yn_bekle:'Preparing the questions…',
  yn_kucuk:'Only a note, a link or a file?', yn_tur:{not:'Note', is:'Job', proje:'Empty project', link:'Web address', dosya:'File', ogret:'Teach a skill'},
  yn_taslak:'Plan outline · your answers shape it', yn_ajan:'agent’s work', yn_sen:'your approval',
  yn_iskelet:[['Intent','What you want, in one sentence'],['Questions','Up to 3, with ready choices'],['Plan','Steps, who does each, how we judge it'],['Cards','One card per job on the canvas'],['Production','The agent does the work'],['Check','The result against the measure'],['Delivery','You approve what goes out'],['Result','Did it work? One lesson kept']],
  yn_hazir:'Or start from an example', yn_closed:b=>`The ${b} method is not open on this desk; this job is planned with the general 8 steps.`,
  yn_questionsHead:'A few questions first', yn_brainAsks:'Your assistant is writing questions for this job…', yn_noBrain:'No helper is connected, so these are the ready questions. A connected helper writes questions for this very job.', yn_connect:'Connect a helper', yn_sheet:'Plan sheet', yn_version:n=>`Version ${n}`,
  yn_download:'Export (HTML)', yn_fixPh:'What should change? e.g. make it shorter, do the pictures first.', yn_fix:'Fix (new version)',
  yn_approval:(n,k,sen)=>sen ? `If you approve this plan: the project folder opens, ${n} cards are made, and the first card is yours: “${k}”.` : `If you approve this plan: the project folder opens, ${n} cards are made, and the agent starts with: “${k}”.`,
  yn_toolNeeded:a=>`This plan needs these tools: ${a}.`, yn_notConnected:'not connected', yn_price:{free:'free', paid:'paid', not_checked:'price not checked'}, yn_toolConnect:'Connect', yn_connectAll:'Connect all', yn_toolNote:'Each one goes through the security check; nothing is connected without your click.',
  yn_approve:'Approve', yn_opened:'The project is open', yn_folder:'Project folder', yn_folderOpen:'Open folder', yn_cards:'Open the cards', yn_cardCount:n=>`${n} cards were made.`, yn_noPage:'The plan sheet could not be drawn.',
  yn_ornek:[['Short video','From script to shoot','A 30-second opening film for my cafe that makes people feel at home'],['Research report','From a question to a report','Compare the 5 best free subtitle tools for Turkish and write a one-page report'],['Product page','From an offer to a page','A one-page site for my handmade candles with prices and an order form']] },
tr:{ b_yeni:'Yeni iş', n_yeni:'Ne istediğini bir cümleyle yaz. Ellipix en çok 3 soru sorar, plan çıkarır, senin onayınla başlar.',
  yn_kas:'Sen başlatırsın, Ellipix teslime götürür', yn_bas:'Bugün ne yapalım?',
  yn_adim:['Cümle','Sorular','Plan','Onay','İş kartları'],
  yn_ph:'Ne yapmak istediğini bir cümleyle yaz. Örnek: Nosferatu için 60 saniyelik bir fragman kurgusu.',
  yn_gonder:'Başla', yn_senin:'Senin cümlen', 
  yn_kucuk:'Yalnız bir not, bağlantı ya da dosya mı?', yn_tur:{not:'Not', is:'İş', proje:'Boş proje', link:'Web adresi', dosya:'Dosya', ogret:'Beceri öğret'},
  yn_taslak:'Plan taslağı · cevaplarınla netleşir', yn_ajan:'ajanın işi', yn_sen:'senin onayın',
  yn_iskelet:[['Niyet','Ne istediğin, bir cümleyle'],['Sorular','En çok 3, hazır seçenekli'],['Plan','Adımlar, kimin yapacağı, nasıl ölçüleceği'],['Kartlar','Her iş tuvalde bir kart'],['Üretim','İşi ajan yapar'],['Kontrol','Sonuç ölçüye göre bakılır'],['Teslim','Dışarı çıkanı sen onaylarsın'],['Sonuç','İşe yaradı mı? Bir ders kalır']],
  yn_hazir:'Ya da hazır bir başlangıç', 
  yn_approve:'Onayla', 
  yn_ornek:[['Kısa video','Senaryodan çekime','Kafemin açılışı için insanlara kendini evinde hissettiren 30 saniyelik bir film'],['Araştırma raporu','Sorudan rapora','Türkçe için en iyi 5 ücretsiz altyazı aracını karşılaştır, tek sayfalık rapor yaz'],['Ürün sayfası','Tekliften sayfaya','El yapımı mumlarım için fiyatları ve sipariş formu olan tek sayfalık bir site']] }
});
(() => {
"use strict";
// Tur 23 UC-BOYUT moment 1: the plan settles step by step the first time it is drawn on this page, then it stays still
let ynOlustu = false; const ynIlkKez = () => !ynOlustu && (ynOlustu = true);
const Y = (k, ...x) => { const S0 = (YEREL.yeni || {}), v = (S0[A.dil] || S0.tr || {})[k] ?? (S0.tr || {})[k]; return typeof v === 'function' ? v(...x) : v; };
// who does each of the 8 steps: the agent (amber square) or you (ink dot)
const KIM = ['sen', 'sen', 'ajan', 'ajan', 'ajan', 'ajan', 'sen', 'sen'];
function plan(){ const id = window.yeniPlan; return id ? (V.planlar || []).find(x => x.id === id) : null; }
function adim(p){ if(!window.yeniCumle && !p) return 0; if(!p) return 1; if(/hazirlaniyor|soru/.test(p.durum)) return 1; if(p.durum === 'hazir') return 3; if(p.durum === 'acildi') return 4; return 2; }
const isaret = k => `<i class="${k === 'ajan' ? 'kare-i' : 'nokta-i'}" aria-hidden="true"></i>`;
const son = p => ((p.surumler || []).slice(-1)[0] || {}).kart || {};
// the sheet comes from the desk (one renderer for the page and the exported file); cached per version and language
const sayfa = {}, pageChoice = {};
const pageKey = (p, v) => [p.id, v || 0, (p.surumler || []).length, (p.sorular || []).map(q => q.cevap || '').join('|'), A.dil].join('·');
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
    ${onay ? `<div class="yn-approval panel"><p data-rota="yn-onay-cumle">${esc(Y('yn_approval', onay.cards, sen ? onay.first : onay.first_agent, sen))}</p>${missingHtml(onay, id)}<button type="button" class="dug yesil" data-ynonay="${id}">${esc(Y('yn_approve'))}</button></div>` : ''}</section>`;
}
/* owner 28 Oct: the tools the plan chose that are not connected yet, named next to Approve; Connect / Connect all open
   the same security check (Connections > Bring your own tool), one row each, nothing connected without the click */
function missingHtml(onay, id){
  const L = onay.tools_missing || []; if(!L.length) return '';
  const ad = L.map(x => `${x.ad.split(' (')[0]} (${Y('yn_notConnected')} · ${(Y('yn_price') || {})[x.ucret] || x.ucret})`).join(', ');
  return `<div class="yn-araclar" data-rota="yn-araclar"><p>${esc(Y('yn_toolNeeded', ad))}</p><div class="dugmeler" style="margin:4px 0">${L.map((x, i) => `<button type="button" class="cip kucuk" data-ynarac="${i}" data-id="${id}">${esc(Y('yn_toolConnect'))}: ${esc(x.ad.split(' (')[0])}</button>`).join('')}${L.length > 1 ? `<button type="button" class="dug ikinci kucuk" data-ynarac="hepsi" data-id="${id}">${esc(Y('yn_connectAll'))}</button>` : ''}</div><p class="soluk" style="font-size:var(--t-3)">${esc(Y('yn_toolNote'))}</p></div>`;
}
function folderHtml(p){
  const k = p.klasor, n = (p.kartlar || []).length + (p.olcum_kartlari || []).length;
  return `<section class="yn-folder panel" data-rota="yn-folder" aria-labelledby="yn-acildi-bas"><h2 class="b-kucuk" id="yn-acildi-bas">${esc(Y('yn_opened'))}</h2>
    ${k ? `<div class="etiket">${esc(Y('yn_folder'))}</div><div class="mono" data-rota="yn-klasor-yol">projeler/${esc(k.key)}/</div><ul>${(k.files || []).map(f => `<li>${esc(f)}</li>`).join('')}</ul>` : ''}
    <p>${esc(Y('yn_cardCount', n))}</p><div class="dugmeler" style="margin:0">${k ? `<button type="button" class="cip kucuk" data-medyaklasor2="${esc(k.key)}">${esc(Y('yn_folderOpen'))}</button>` : ''}${p.proje ? `<button type="button" class="dug kucuk" data-yntuval="${esc(p.proje)}">${esc(Y('yn_cards'))}</button>` : ''}</div></section>`;
}
let questionsTimer = null;
const waiting = p => p.questions_pending || p['sorular_bekliyor'];  // the old name, stored before Tur 25
function questionsWait(){ if(questionsTimer) return; let n = 0; questionsTimer = setInterval(async () => { const p = plan(); if(!p || !waiting(p) || ++n > 45 || sekme !== 'yeni'){ clearInterval(questionsTimer); questionsTimer = null; return; } await tazele(true); }, 3000); }
function stepHtml(p){
  const kapali = son(p).closed_pack || son(p)['paket_kapali'], ust = kapali ? `<p class="yn-not" data-rota="yn-kapali">${esc(Y('yn_closed', kapali.baslik))}</p>` : '';
  if(p.durum === 'soru'){ if(waiting(p)) questionsWait();
    return ust + `<section class="yn-questions" aria-labelledby="yn-soru-bas"><h2 class="b-kucuk" id="yn-soru-bas">${esc(Y('yn_questionsHead'))}</h2>${waiting(p) ? `<p class="yn-bekle" role="status">${esc(Y('yn_brainAsks'))}</p>` : ''}${window.newBrain && !window.newBrain.ready && window.yeniPlan === p.id ? `<p class="yn-not" data-rota="yn-beyin-yok">${esc(Y('yn_noBrain'))} <button type="button" class="cip kucuk" data-ynbagla="1">${esc(Y('yn_connect'))}</button></p>` : ''}${window.planQuestions ? window.planQuestions(p) : ''}</section>`; }
  if(p.durum === 'hazir') return pageHtml(p);  // the sheet says it itself
  if(p.durum === 'acildi') return ust + folderHtml(p);
  return ust + (window.planKart ? window.planKart(p) : '');
}
// "Start" on this page: the plan starts here (no project yet; approval opens its folder), the page shows what comes
window.newStart = async m => {
  window.yeniCumle = m; window.yeniPlan = null; if(sekme === 'yeni') ciz();
  try{ const j = await post('/api/v2/assistant/request', {metin: m, dil: A.dil, page: true}); if(!j.data) throw new Error((j.error || {}).message || T('hata'));
    window.yeniPlan = j.data.plan.id; window.newBrain = j.data.brain; await tazele(true); }
  catch(e){ tost(e.message || T('hata')); }
};
BOLUM.yeni = {
  tip: 'calisma',
  ciz(){
    const p = plan(), n = adim(p), cumle = (p && p.hayal) || window.yeniCumle || '';
    const adimlar = `<ol class="yn-adimlar" aria-label="${esc(Y('yn_bas'))}">${Y('yn_adim').map((a, i) => `<li class="${i < n ? 'bitti' : i === n ? 'simdi' : ''}"${i === n ? ' aria-current="step"' : ''}><span class="yn-no">${i < n ? '✓' : i + 1}</span>${esc(a)}</li>`).join('')}</ol>`;
    const yaz = `<div class="yn-yaz panel"><label class="gizli-baslik" for="ekle-cumle">${esc(Y('yn_bas'))}</label>
      <textarea id="ekle-cumle" rows="3" placeholder="${esc(Y('yn_ph'))}"></textarea>
      <div class="yn-yaz-alt"><div class="yn-turler"><span class="soluk">${esc(Y('yn_kucuk'))}</span>${Object.entries(Y('yn_tur')).map(([k, t]) => `<button type="button" class="metin-dug" data-ekletur="${k}">${esc(t)}</button>`).join('')}</div>
        <button type="button" class="dug" id="ekle-cumle-dug">${esc(Y('yn_gonder'))}</button></div></div>`;
    const sol = (cumle ? `<blockquote class="yn-cumle"><div class="etiket">${esc(Y('yn_senin'))}</div><p>${esc(cumle)}</p></blockquote>` : '')
      + (p ? stepHtml(p) : cumle ? `<p class="yn-bekle panel" role="status">${esc(Y('yn_bekle'))}</p>` : '')
      + (p && p.durum !== 'acildi' ? '' : yaz);
    const sag = `<section class="yn-taslak" aria-labelledby="yn-taslak-bas"><div class="etiket" id="yn-taslak-bas">${esc(Y('yn_taslak'))}</div>
      <ol class="yn-iskelet${ynIlkKez() ? ' olusuyor' : ''}">${Y('yn_iskelet').map(([a, b], i) => `<li class="${i < 2 * n ? 'bitti' : ''}"><span class="yn-no mono">${String(i + 1).padStart(2, '0')}</span><span class="yn-ne"><b>${esc(a)}</b><span>${esc(b)}</span></span>${isaret(KIM[i])}</li>`).join('')}</ol>
      <div class="yn-anahtar soluk">${isaret('ajan')} ${esc(Y('yn_ajan'))} ${isaret('sen')} ${esc(Y('yn_sen'))}</div></section>
      ${p ? '' : `<section class="yn-hazir" aria-labelledby="yn-hazir-bas"><div class="etiket" id="yn-hazir-bas">${esc(Y('yn_hazir'))}</div><div class="yn-ornekler">${Y('yn_ornek').map(([a, b, c], i) => `<button type="button" class="yn-ornek" data-ynornek="${i}"><b>${esc(a)}</b><span>${esc(b)}</span></button>`).join('')}</div></section>`}`;
    return `<div class="yn-ekran"><div class="yn-sol"><div class="sayfa-kas">${isaret('ajan')} ${esc(Y('yn_kas'))}</div><h1 class="b-dev yn-h1" tabindex="-1">${esc(Y('yn_bas'))}</h1>${adimlar}${sol}</div><aside class="yn-sag">${sag}</aside></div>`;
  },
  sonra(kok){
    kok.querySelectorAll('[data-ynornek]').forEach(b => { b.onclick = () => { const i = document.getElementById('ekle-cumle'); if(!i) return; i.value = Y('yn_ornek')[+b.dataset.ynornek][2]; i.focus(); i.select(); }; });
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
    kok.querySelectorAll('[data-ynbagla]').forEach(b => { b.onclick = () => git('baglantilar', 'ajanlar'); });
    kok.querySelectorAll('[data-yntuval]').forEach(b => { b.onclick = () => window.tuvalAc ? window.tuvalAc(b.dataset.yntuval) : git('tuval', b.dataset.yntuval); });
  }
};
})();
