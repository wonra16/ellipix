/* Ellipix desk · new version strip (A5, docs/updates.md). Shown only when the portable package finds a newer version:
   notes + one "Update" click; the updater backs the data up first and goes back by itself if the new one fails. */
(() => {
  const M = {
    tr:{ bas:'YENİ SÜRÜM', alt:'Güncellemeden önce verin yedeklenir; yeni sürüm açılmazsa eski sürüm verinle birlikte kendiliğinden geri gelir.',
         dug:'Güncelle', notlar:'Neler yeni', oldu:v=>`Güncellendi: ${v}`, kapat:'Tamam', suruyor:'Güncelleniyor… Masa kapanıp yeniden açılacak.', geri:'Yeni sürüm açılmadı; eski sürüme ve yedeğindeki verine dönüldü.', hata:'Güncelleme durdu; eski sürümün çalışmaya devam ediyor.', giris:'İndirmek için Ellipix hesabına giriş yap.', girisDug:'Giriş yap', uzun:'Hâlâ çalışıyor; yedek büyükse uzayabilir.' },
    en:{ bas:'NEW VERSION', alt:'Your data is backed up before the update; if the new version does not open, the old one comes back with your data by itself.',
         dug:'Update', notlar:'What is new', oldu:v=>`Updated to ${v}`, kapat:'Got it', suruyor:'Updating… The desk closes and opens again.', geri:'The new version did not open; you are back on the old version with your backed-up data.', hata:'The update stopped; your old version still works.', giris:'Sign in to your Ellipix account to download it.', girisDug:'Sign in', uzun:'Still working; a large backup takes longer.' }
  };
  const m = k => (M[(typeof A!=='undefined' && A.dil)==='en'?'en':'tr'])[k];
  const oku = () => fetch('/api/v2/update').then(r => r.json());
  const NOT = 'ellipix-yeni-surum-notu';
  const sakla = v => { try{ v ? localStorage.setItem(NOT, JSON.stringify(v)) : localStorage.removeItem(NOT); }catch(_){} };
  const sakli = () => { try{ return JSON.parse(localStorage.getItem(NOT) || 'null'); }catch(_){ return null; } };
  // shortcut: the note lives in this browser's storage from the Update click, so an update started elsewhere shows none; move it into surum.json when the updater writes notes there
  function neYeni(j){
    const n = sakli(); if(!n || !j || n.surum !== j.surum) return false;
    const s = document.createElement('div'); s.id = 'guncelleme-oldu'; s.className = 'kopya-serit'; s.setAttribute('role','status'); s.dataset.test = 'neler-yeni';
    s.innerHTML = `<b>${esc(m('oldu')(n.surum))}</b><span>${esc(n.notlar)}</span><button class="dug kucuk" type="button">${m('kapat')}</button>`;
    s.querySelector('button').onclick = () => { sakla(null); s.remove(); };
    const sahne = document.querySelector('.sahne') || document.body; sahne.insertBefore(s, sahne.firstChild);
    return true;
  }
  function serit(j){
    if(!j || !j.yeni) return;
    let s = document.getElementById('guncelleme-serit');
    if(!s){ s = document.createElement('div'); s.id = 'guncelleme-serit'; s.className = 'kopya-serit'; s.setAttribute('role','status');
      const sahne = document.querySelector('.sahne') || document.body; sahne.insertBefore(s, sahne.firstChild); }
    s.innerHTML = `<b>${m('bas')} · ${esc(j.surum)} → ${esc(j.yeni)}</b><span>${m('alt')}</span>`
      + (j.notlar ? `<details><summary>${m('notlar')}</summary><p>${esc(j.notlar)}</p></details>` : '')
      + (j.giris === false  // the zip needs a signed-in account: offer that first, an Update click would only stop (owner 26 Oct)
        ? `<span data-test="guncelleme-giris">${m('giris')}</span><button class="dug kucuk" type="button" data-test="guncelleme-giris-dug">${m('girisDug')}</button>`
        : `<button class="dug kucuk" type="button" data-test="guncelle">${m('dug')}</button>`);
    if(j.giris === false){ s.querySelector('button').onclick = () => { if(typeof git === 'function') git('hesap'); }; return; }
    s.querySelector('button').onclick = async () => {
      try{ await post('/api/v2/update', {}); }catch(_){ return; }
      if(j.notlar) sakla({surum: j.yeni, notlar: j.notlar});
      s.innerHTML = `<b>${m('bas')}</b><span data-test="guncelleme-suruyor">${m('suruyor')}</span>`;
      const hedef = j.yeni, bas = Date.now();
      const bekle = async () => {
        try{ const d = await oku();
          if(d.surum === hedef){ location.reload(); return; }
          if(d.durum && d.durum.asama === 'geri_donuldu'){ s.innerHTML = `<b>${m('bas')}</b><span>${m('geri')}</span>`; return; }
          if(d.durum && d.durum.asama === 'hata'){ s.innerHTML = `<b>${m('bas')}</b><span data-test="guncelleme-hata">${m('hata')}${/sign in/.test(d.durum.hata || '') ? ' ' + m('giris') : ''}</span>`; return; }  // stopped: say so, no spinning
        }catch(_){ /* the desk is restarting */ }
        // never give up silently: the strip once stayed on "updating" after 3 minutes while the update had stopped (owner 26 Oct)
        const sure = Date.now() - bas, yazi = s.querySelector('[data-test="guncelleme-suruyor"]');
        if(sure > 180000 && yazi && !yazi.dataset.uzun){ yazi.dataset.uzun = '1'; yazi.textContent += ' ' + m('uzun'); }
        if(sure < 1800000) setTimeout(bekle, sure < 180000 ? 1500 : 5000);
        else s.innerHTML = `<b>${m('bas')}</b><span data-test="guncelleme-hata">${m('hata')}</span>`;
      };
      setTimeout(bekle, 1500);
    };
  }
  oku().then(j => { neYeni(j); serit(j); }).catch(() => {});
})();
