/* Ellipix · SOUND LIBRARY · the existing /ses page (listen, star, note, smart search) runs embedded; the same data (ses_yildiz). */
sozlukEkle({
en:{ b_ses:'Sound library', n_ses:'<b>Every sound effect we have, searchable in plain words.</b> Listen, star the good ones, leave a note; the agent learns your taste.', yeniSekme:'Open in a new tab ↗' },
tr:{ b_ses:'Sesler', n_ses:'<b>Elimizdeki bütün ses efektleri, sade sözle aranabilir.</b> Dinle, iyileri yıldızla, not bırak; ajan zevkini öğrenir.', yeniSekme:'Yeni sekmede aç ↗' }
});
// 20 Oct: the product package has no classic /ses and /toplanti pages -> a short note instead of an empty 404 frame (A.klasik === false)
sozlukEkle({ en:{ betadaYok:'Not part of this beta yet. It will come in a later version.' }, tr:{ betadaYok:'Bu betada henüz yok; sonraki sürümlerde gelecek.' } });
// K28: its body is also the Sounds tab of Knowledge; the old address opens that tab (core MOVED)
// owner 29 Oct (0.3.5): Sounds was empty. "Link my sound library" points the desk at the person's own folder (a link,
// nothing copied); a library found near the work folder is named with one button. Nothing links without a click.
let soundLib = null, soundLoading = false;
async function soundLoad(){ soundLoading = true; try{ const r = await fetch('/api/v2/sounds/library'); soundLib = r.ok ? (((await r.json()) || {}).data || {}) : {off:true}; }catch(_){ soundLib = {off:true}; } soundLoading = false; }
const soundLink = async path => { try{ const r = await post('/api/v2/sounds/library', {path}); if(r.ok === false) return tost(r.hata || T('hata')); tost(T('sl_linked', r.linked.count)); soundLib = null; await ciz(); }catch(err){ tost(err.message || T('hata')); } };
function soundEmpty(){
  const f = soundLib.found;
  return `<div class="panel" data-sesbos><div class="b-orta">${T('sl_title')}</div><p class="soluk" style="font-size:var(--t-3);margin:6px 0 10px">${T('sl_what')}</p>
    ${f ? `<div class="sol-cizgi an-c" style="margin-bottom:10px" data-sesbulundu><span>${esc(T('sl_found', f.count))} <code style="overflow-wrap:anywhere">${esc(f.path)}</code></span> <button class="dug kucuk" data-seslink="${esc(f.path)}">${T('sl_link')}</button></div>` : ''}
    <form class="mini-form" data-sesform style="margin:0"><input name="path" placeholder="${esc(T('sl_pathPh'))}" aria-label="${esc(T('sl_title'))}" required spellcheck="false" autocomplete="off"><button class="dug ikinci kucuk">${T('sl_link')}</button></form></div>`;
}
BOLUM.ses = { govde(){ if(A.klasik === false) return `<div class="panel">${T('betadaYok')}</div>`;
    if(!soundLib){ if(!soundLoading) soundLoad().then(() => ciz()); return `<div class="bos">${T('yukleniyor')}</div>`; }
    if(!soundLib.off && !soundLib.linked && !soundLib.count) return soundEmpty();
    const bagli = soundLib.linked ? `<span class="etiket" data-sesbagli style="margin-right:auto;overflow-wrap:anywhere">${esc(T('sl_linkedTo', soundLib.linked.count))} <code>${esc(soundLib.linked.path)}</code></span><button class="cip kucuk" data-sesunlink="1">${T('sl_unlink')}</button>` : '';
    return `<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:flex-end;margin:0 0 8px">${bagli}<a class="cip" href="/ses" target="_blank" rel="noopener">${T('yeniSekme')}</a></div><iframe class="gomulu" src="/ses" title="${esc(T('b_ses'))}"></iframe>`; },
  ciz(){ return bolumBas('ses') + this.govde(); },
  async tikla(e, t){ if(t.dataset.seslink) return soundLink(t.dataset.seslink);
    if(t.dataset.sesunlink){ try{ await post('/api/v2/sounds/library', {action:'unlink'}); }catch(_){ tost(T('hata')); } soundLib = null; return ciz(); } },
  async gonder(e){ const f = e.target.closest('[data-sesform]'); if(!f) return; e.preventDefault(); return soundLink(new FormData(f).get('path')); } };
sozlukEkle({ en:{ sl_title:'Link your sound library', sl_what:'Pick the folder that holds your katalog.json. Ellipix reads the sounds from there; nothing is copied and nothing in that folder changes. Your stars and notes stay in Ellipix.',
  sl_found:n=>`Found ${n} sounds on your computer:`, sl_link:'Link', sl_pathPh:'Folder of your sound library', sl_linked:n=>`Sound library linked: ${n} sounds`,
  sl_linkedTo:n=>`Your library · ${n} sounds:`, sl_unlink:'Unlink' } });
