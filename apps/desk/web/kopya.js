/* Ellipix desk · copy strip + honest "disabled in this copy" notice.
   The server answers {kapali:true, hata:"..."} for every action that would leave this copy
   (wake an agent, run a tool, call a model, send Telegram). cekirdek.js post() calls kapaliGoster(). */
(() => {
  const M = {
    tr:{ ornek:'ÖRNEK ÇALIŞMA ALANI', ornekAlt:'Uydurma veri. Dışa giden işler (ajan, rutin, model) kapalı; değişiklikler bu örnekte kalır.',
         sahibi:'SAHİBİ KOPYASI', sahibiAlt:'Verinin salt okunur kopyasından açıldı. Asıl veriye yazılmaz; dışa giden işler kapalı.', canli:'SAHİBİ GÖRÜNÜMÜ · CANLI', canliAlt:'Asıl verin canlı gösteriliyor, salt okunur: burada yapılan hiçbir şey kaydedilmez; dışa giden işler kapalı.', kapat:'Tamam', don:'Kendi alanıma dön', arsiv:'Örneği arşivle', dene:'Kendi alanında dene →', aciliyor:'Kendi alanın açılıyor…' },
    en:{ ornek:'SAMPLE WORKSPACE', ornekAlt:'Made-up data. Outside actions (agents, routines, models) are off; changes stay in this sample.',
         sahibi:'OWNER COPY', sahibiAlt:'Opened from a read-only copy of the data. The original is never written; outside actions are off.', canli:'OWNER VIEW · LIVE', canliAlt:'Your original data, live and read-only: nothing done here is saved; outside actions are off.', kapat:'OK', don:'Back to my workspace', arsiv:'Archive the sample', dene:'Try it in your own workspace →', aciliyor:'Opening your workspace…' }
  };
  let kip = '', canli = false, yerelOrnek = false, bulutOrnek = false;  // bulutOrnek: the account's sample space in the cloud  // yerelOrnek: the sample desk the install on this computer opened
  const m = k => (M[(typeof A!=='undefined' && A.dil)==='en'?'en':'tr'])[k];
  function serit(){
    let s = document.getElementById('kopya-serit');
    if(!kip || kip === 'yerel' || kip === 'local' || kip === 'bulut') return;  // the person's own data (here or in the cloud): no copy strip
    if(!s){ s = document.createElement('div'); s.id = 'kopya-serit'; s.className = 'kopya-serit'; const sahne = document.querySelector('.sahne'); sahne.insertBefore(s, sahne.firstChild); }
    const k = canli ? 'canli' : kip === 'owner' ? 'sahibi' : 'ornek';
    s.innerHTML = `<b>${m(k)}</b><span>${m(k+'Alt')}</span>${yerelOrnek ? `<button class="dug ikinci kucuk" type="button" data-kendialan="1">${m('don')}</button>` : ''}${bulutOrnek ? `<button class="dug ikinci kucuk" type="button" data-ornekarsiv="1">${m('arsiv')}</button>` : ''}`;
  }
  window.kapaliGoster = metin => {
    let n = document.getElementById('kapali-not');
    if(!n){ n = document.createElement('div'); n.id = 'kapali-not'; n.className = 'kapali-not'; n.setAttribute('role','alert'); document.body.appendChild(n); }
    n.innerHTML = `<span>${esc(metin)}</span>${window.placeButton ? placeButton(metin, 'dug ikinci kucuk') : ''}${yerelOrnek ? `<button class="dug kucuk" type="button" data-kendialan="1">${m('dene')}</button>` : ''}<button class="dug ikinci kucuk" type="button" data-kapat="1">${m('kapat')}</button>`;
    if(window.tekBildirim) tekBildirim(n);  // Tur 3 §3.6: the 'off in this copy' card takes the one notice slot too
    window.kapaliGoster.son = metin;  // tost() skips the same words while this card is up: one notice, not two
    n.querySelector('[data-kapat]').onclick = () => n.classList.remove('on');
    n.classList.add('on'); clearTimeout(window.kapaliGoster.z); window.kapaliGoster.z = setTimeout(() => n.classList.remove('on'), 9000);
  };
  /* "Look at the sample first" / Settings › Your data: the made-up sample on its own desk (own folder, own port).
     Only the person's own install offers it; the window is opened at the click so no popup blocker stops it. */
  window.ornekVar = () => !canli && (kip === 'yerel' || kip === 'local' || kip === 'bulut');  // elsewhere the server refuses it anyway
  window.ornekAc = async () => {
    const w = window.open('about:blank', '_blank');
    try{ const j = await post('/api/v2/sample-space', {}); if(j.ayni){ if(w) w.close(); location.href = j.url; } else if(w) w.location = j.url; else location.href = j.url; }  // the cloud: one cookie, one workspace, same tab
    catch(err){ if(w) w.close(); if(typeof tost === 'function') tost(err.message || T('hata')); } };
  /* the sample desk on this computer: back to the person's own workspace (that desk opens, this one closes) */
  document.addEventListener('click', async e => { const b = e.target.closest('[data-kendialan],[data-ornekarsiv]'); if(!b) return;
    b.disabled = true; if(typeof tost === 'function') tost(m('aciliyor'));
    try{ const j = await post(b.dataset.ornekarsiv ? '/api/v2/sample-space/archive' : '/api/v2/own-space', {}); location.href = j.url; }
    catch(err){ b.disabled = false; if(typeof tost === 'function') tost(err.message || T('hata')); } });
  fetch('/api/v2/copy').then(r => r.json()).then(j => { kip = j.kip; canli = !!j.canli; yerelOrnek = !!j.yerel_ornek; bulutOrnek = !!j.bulut_ornek; serit(); }).catch(() => {});
  /* 409: the two-answers card. "See the current one" refreshes the page (what you wrote is not lost, it stays in the box);
     "Save mine again" takes the current versions and sends the same request once more. */
  const C = { tr:{ bas:'Bu kayıt başka bir yerden değişti', gor:'Güncel hali gör', yaz:'Benimkini yeniden kaydet', tamam:'Kaydedildi.' },
              en:{ bas:'This record changed somewhere else', gor:'See the current version', yaz:'Save mine again', tamam:'Saved.' } };
  const c = k => (C[(typeof A!=='undefined' && A.dil)==='en'?'en':'tr'])[k];
  window.cakismaGoster = (yol, govde, j) => {
    let n = document.getElementById('cakisma-kart');
    if(!n){ n = document.createElement('div'); n.id = 'cakisma-kart'; n.className = 'cakisma-kart'; n.setAttribute('role','alertdialog'); n.setAttribute('aria-modal','true'); n.setAttribute('aria-labelledby','cakisma-bas'); document.body.appendChild(n); }
    const once = document.activeElement;
    n.innerHTML = `<b id="cakisma-bas">${esc(c('bas'))}</b><p>${esc(j.hata||'')}</p><div class="cakisma-dug"><button class="dug ikinci kucuk" type="button" data-c="gor">${esc(c('gor'))}</button><button class="dug ikinci kucuk vurgu" type="button" data-c="yaz">${esc(c('yaz'))}</button></div>`;
    n.classList.add('on');
    const dug = [...n.querySelectorAll('button')]; dug[1].focus();
    const kapat = () => { n.classList.remove('on'); document.removeEventListener('keydown', tus, true); if(once && once.focus) once.focus(); };
    const tus = e => {  /* focus stays inside the card; Esc closes it */
      if(e.key === 'Escape'){ e.preventDefault(); kapat(); return; }
      if(e.key === 'Tab'){ const i = dug.indexOf(document.activeElement); e.preventDefault(); dug[(i + (e.shiftKey ? -1 : 1) + dug.length) % dug.length].focus(); }
    };
    document.addEventListener('keydown', tus, true);
    n.onclick = async e => { const b = e.target.closest('[data-c]'); if(!b) return; kapat();
      if(b.dataset.c === 'gor'){ await tazele(true); return; }
      if(V && j._surumler) V._surumler = j._surumler;
      try{ await post(yol, govde, true); tost(c('tamam')); await tazele(true); }catch(err){ tost(err.message || T('hata')); } };
  };
  /* Undo (uses the WS-4 notice): undoes the last write on the server with its _degisiklik id. */
  window.geriAl = async id => { const j = await post('/api/v2/undo', {degisiklik_id: id}); await tazele(true); return j; };
  const menu0 = window.menuCiz;  // redraw the strip whenever the menu redraws (language is known by then)
  if(typeof menu0 === 'function') window.menuCiz = function(){ const r = menu0.apply(this, arguments); serit(); return r; };
  const st = document.createElement('style');
  st.textContent = `.kopya-serit{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;padding:7px 16px;border-bottom:1px solid var(--cizgi);background:var(--lac2);font-size:var(--t-3);color:var(--gri2)}
  .kopya-serit .dug{margin-left:auto}
  .kopya-serit b{font:600 var(--t-2)/1.4 var(--mono);letter-spacing:.08em;color:var(--an)}
  .kapali-not{position:fixed;left:50%;bottom:72px;transform:translate(-50%,20px);opacity:0;pointer-events:none;transition:.2s;z-index:90;width:max-content;max-width:min(560px,calc(100vw - 32px));display:flex;gap:12px;align-items:center;padding:12px 14px;background:var(--lac2);border:1px solid var(--an);color:var(--kemik);font-size:var(--t-3);line-height:1.45;box-shadow:0 10px 30px rgba(0,0,0,.25)}
  .kapali-not.on{opacity:1;transform:translate(-50%,0);pointer-events:auto}
  .cakisma-kart{position:fixed;right:24px;bottom:96px;z-index:95;width:min(420px,calc(100vw - 32px));padding:16px 18px;background:var(--lac2);border:1px solid var(--an);color:var(--kemik);font-size:var(--t-3);line-height:1.45;box-shadow:0 12px 32px rgba(0,0,0,.3);display:none}
  .cakisma-kart.on{display:block}
  .cakisma-kart p{margin:6px 0 12px;color:var(--gri2)}
  .cakisma-dug{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
  .cakisma-kart .dug.vurgu{border-color:var(--an);color:var(--an)}
  @media (max-width:600px){ .cakisma-kart{right:16px;left:16px;width:auto;bottom:auto;top:16px} .kapali-not{flex-wrap:wrap} }`;  /* bug hunt O13: width:max-content above, else left:50% squeezed it to half the phone */
  document.head.appendChild(st);
})();
