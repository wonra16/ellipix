/* Ellipix Radar extension · the "Save to Radar" button. It adds a button only to an item already visible on screen; on click it sends
   that item's link, its counts and the outside links inside it. NO automatic scrolling, tab opening or bulk reading (not in the code). */
(() => {
  const tost = (metin, iyi) => {
    const d = document.createElement('div');
    d.textContent = metin;
    d.style.cssText = 'position:fixed;z-index:2147483647;bottom:24px;left:50%;transform:translateX(-50%);padding:10px 16px;' +
      'border-radius:8px;font:14px system-ui,sans-serif;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.3);background:' + (iyi ? '#1f7a4d' : '#a33');
    document.body.appendChild(d);
    setTimeout(() => d.remove(), 3200);
  };
  const gonder = (oge, dug) => {
    dug.disabled = true;
    chrome.runtime.sendMessage({ tur: 'kaydet', oge }, (c) => {
      dug.disabled = false;
      if (c && c.ok) { dug.textContent = '✓ Radar'; tost(c.mesaj, true); } else { tost((c && c.hata) || 'Kaydedilemedi', false); }
    });
  };
  const dugme = (stil) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = "Radar'a kaydet";
    b.setAttribute('data-ellipix', '1');
    b.style.cssText = 'cursor:pointer;font:600 12px system-ui,sans-serif;padding:4px 10px;border-radius:999px;border:1px solid #888;' +
      'background:#111;color:#fff;' + (stil || '');
    return b;
  };
  const sayi = (s) => {
    const m = String(s || '').replace(/[.,](?=\d{3}\b)/g, '').match(/(\d+(?:[.,]\d+)?)\s*(K|M|B|bin|Mn)?/i);
    if (!m) return 0;
    const n = parseFloat(m[1].replace(',', '.'));
    const k = (m[2] || '').toLowerCase();
    return Math.round(n * (k === 'k' || k === 'bin' ? 1e3 : k === 'm' || k === 'mn' ? 1e6 : k === 'b' ? 1e9 : 1));
  };

  const host = location.hostname.replace(/^www\./, '');
  /* Passive summary (starts off): only the single post/video/repo page the person opened, once per page, without scrolling. */
  const pasif = () => {
    const tekil = /^\/[^/]+\/status\/\d+/.test(location.pathname) || location.pathname === '/watch' || (host === 'github.com' && /^\/[^/]+\/[^/]+\/?$/.test(location.pathname));
    const anahtar = 'ellipix-pasif:' + location.pathname + location.search;
    if (!tekil || sessionStorage.getItem(anahtar)) return;
    sessionStorage.setItem(anahtar, '1');
    const aciklama = (document.querySelector('meta[name="description"]') || {}).content || '';
    const metin = ((document.querySelector('article [data-testid="tweetText"]') || {}).innerText || aciklama) + String.fromCharCode(10) + [...document.querySelectorAll('article a[title^="http"]')].map((a) => a.title).join(String.fromCharCode(10));
    chrome.runtime.sendMessage({ tur: 'kaydet', oge: { url: location.href.split('?')[0].split('#')[0], baslik: host === 'x.com' || host === 'twitter.com' ? '' : document.title, metin, sayim: {}, pasif: true } }, () => {});
  };
  chrome.storage && chrome.storage.local && chrome.storage.local.get(['pasif'], (v) => { if (v && v.pasif === true) setTimeout(pasif, 3000); });
  if (host === 'x.com' || host === 'twitter.com') {
    const isle = (art) => {
      if (art.querySelector('[data-ellipix]')) return;
      const zaman = art.querySelector('a[href*="/status/"] time');
      const link = zaman && zaman.closest('a');
      if (!link) return;
      const b = dugme('margin:6px 0 0 0');
      b.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        const metin = (art.querySelector('[data-testid="tweetText"]') || {}).innerText || '';
        const dis = [...art.querySelectorAll('a[href^="https://t.co/"], a[title^="http"]')].map((a) => a.title || a.href);
        const sayim = {};
        for (const [ad, test] of [['yanit', 'reply'], ['yeniden', 'retweet'], ['begeni', 'like']]) {
          const el = art.querySelector('[data-testid="' + test + '"]');
          if (el) sayim[ad] = sayi(el.getAttribute('aria-label'));
        }
        gonder({ url: link.href.split('?')[0], metin: metin + '\n' + dis.join('\n'), sayim }, b);
      });
      (art.querySelector('[role="group"]') || art).insertAdjacentElement('afterend', b);
    };
    const bak = () => document.querySelectorAll('article[data-testid="tweet"]').forEach(isle);
    new MutationObserver(bak).observe(document.body, { childList: true, subtree: true });
    bak();
  } else {
    /* YouTube and GitHub: the open page itself (title, description, page link) */
    const b = dugme('position:fixed;right:18px;bottom:18px;z-index:2147483647;padding:8px 14px;font-size:13px');
    b.addEventListener('click', () => {
      const aciklama = (document.querySelector('meta[name="description"]') || {}).content || '';
      gonder({ url: location.href.split('#')[0], baslik: document.title, metin: aciklama, sayim: {} }, b);
    });
    document.body.appendChild(b);
  }
})();
