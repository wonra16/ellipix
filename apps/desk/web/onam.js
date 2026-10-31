/* #227 "I read it, I understand" · the person's own consent before their agent is connected (K2 + K7, text v0.1).
   Boxes come unticked, one topic per box, TR and EN; "Approve" opens only when every box shown is ticked.
   window.onamIste() -> Promise<boolean>: true when nothing is missing or the person confirmed; false on "Cancel".
   Server side: pano_core/onam.py (GET/POST /api/v2/consent); ajan-bagla "bagla" answers ONAM_GEREKLI without it. */
(() => {
const M = {
  tr: {
    baslik: 'Okudum, anladım', alt: 'Ajanını bağlamadan önce iki şeyi ayrıca onaylamanı istiyoruz.',
    K2: ['Üç kritik madde',
      ['Çıktılar öneridir; yayınlamadan ya da para harcamadan önce kontrol etmek benim işim.',
       'Kendi ajanımdan, kendi API anahtarlarımdan ve kendi hesaplarımdan (ve o platformların kurallarına uymaktan) ben sorumluyum.',
       'İş amaçlı kullanıyorsam Ellipix\'in hafif kusurdan sorumluluğu son 12 ayda ödediğim abonelik bedeliyle sınırlıdır. Tüketiciysem kanuni haklarım saklıdır.'],
      'Bu üç maddeyi okudum, anladım ve kabul ediyorum.'],
    K7: ['Kendi ajanını bağlama',
      ['Bağladığın ajan senin talimatınla çalışır ve yaptıklarından sen sorumlusun. API anahtarın bizde şifreli durur; kendi anahtarınla yapılan işlemlerin ücreti ve kuralları o sağlayıcınındır.'],
      'Anladım, ajanımı ve anahtarımı bu koşullarla bağlıyorum.'],
    tamam: 'Onayla ve bağla', vazgec: 'Vazgeç', hata: 'Kaydedilemedi, bir daha dene.', surum: 'Metin sürümü'
  },
  en: {
    baslik: 'Read and understood', alt: 'Before you connect your agent, please confirm two things separately.',
    K2: ['Three key points',
      ['Outputs are suggestions; checking them before I publish or spend money is my job.',
       'I am responsible for my own agent, my own API keys and my own accounts (and for following those platforms\' rules).',
       'If I use Ellipix for business, Ellipix\'s liability for slight negligence is limited to the subscription fees I paid in the last 12 months. If I am a consumer, my statutory rights remain.'],
      'I have read, understood and accept these three points.'],
    K7: ['Connecting your own agent',
      ['Your connected agent acts on your instructions and you are responsible for what it does. Your API key is stored encrypted; fees and rules for operations run with your key belong to that provider.'],
      'Understood, connect my agent and key on these terms.'],
    tamam: 'Confirm and connect', vazgec: 'Cancel', hata: 'Could not save, try again.', surum: 'Text version'
  }
};
const dil = () => ((window.A && A.dil) || document.documentElement.lang || 'tr').startsWith('tr') ? 'tr' : 'en';
const e = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

window.onamIste = async () => {
  let d;
  try { d = ((await (await fetch('/api/v2/consent')).json()) || {}).data || {}; } catch (_) { return false; }
  const eksik = d.eksik || [];
  if (!eksik.length) return true;
  const m = M[dil()];
  let pen = document.getElementById('onamPen');
  if (!pen) { pen = document.createElement('dialog'); pen.id = 'onamPen'; document.body.appendChild(pen); }
  pen.setAttribute('aria-labelledby', 'onamBaslik');
  // margin:auto: ortak.css resets every margin, and a dialog is centered only by its default one
  pen.style.cssText = 'margin:auto;border:1px solid var(--cizgi2);background:var(--lac2);color:var(--kemik);width:min(560px,calc(100vw - 32px));max-height:88vh;padding:0;box-sizing:border-box';
  pen.innerHTML = `<form method="dialog" style="padding:20px 18px;overflow:auto;max-height:88vh;box-sizing:border-box">
    <h2 id="onamBaslik" style="font:650 var(--t-6)/1.1 var(--baslik);margin:0 0 6px">${e(m.baslik)}</h2>
    <p style="margin:0 0 12px;color:var(--gri2);font-size:var(--t-4)">${e(m.alt)}</p>
    ${eksik.map(k => { const [b, L, kutu] = m[k]; return `<section data-onam="${k}" style="border-top:1px solid var(--cizgi2);padding:12px 0">
      <h3 style="font:600 var(--t-4)/1.3 var(--govde);margin:0 0 6px">${e(b)}</h3>
      ${L.length > 1 ? `<ol style="margin:0 0 10px;padding-left:20px;font-size:var(--t-4);line-height:1.45">${L.map(x => `<li>${e(x)}</li>`).join('')}</ol>` : `<p style="margin:0 0 10px;font-size:var(--t-4);line-height:1.45">${e(L[0])}</p>`}
      <label style="display:flex;gap:10px;align-items:flex-start;font-size:var(--t-4);cursor:pointer"><input type="checkbox" data-onamkutu="${k}" style="margin-top:3px;width:18px;height:18px;flex:none"> <span>${e(kutu)}</span></label>
      <div style="color:var(--gri);font-size:var(--t-2);margin-top:6px">${e(m.surum)}: ${e((d.surum || {})[k] || '')}</div></section>`; }).join('')}
    <p id="onamHata" role="alert" style="color:var(--kir);font-size:var(--t-3);margin:6px 0 0" hidden></p>
    <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end;margin-top:14px">
      <button type="button" class="dug ikinci" data-onamvazgec>${e(m.vazgec)}</button>
      <button type="button" class="dug" data-onamtamam disabled>${e(m.tamam)}</button></div></form>`;
  const tamam = pen.querySelector('[data-onamtamam]');
  const kutular = [...pen.querySelectorAll('[data-onamkutu]')];
  kutular.forEach(k => k.addEventListener('change', () => { tamam.disabled = !kutular.every(x => x.checked); }));
  return new Promise(bitti => {
    const kapat = v => { pen.close(); bitti(v); };
    pen.addEventListener('cancel', () => bitti(false), { once: true });
    pen.querySelector('[data-onamvazgec]').onclick = () => kapat(false);
    tamam.onclick = async () => {
      tamam.disabled = true;
      try {
        await post('/api/v2/consent', { kodlar: eksik, surum: d.surum, cihaz: navigator.userAgent.slice(0, 200) });
        kapat(true);
      } catch (_) { const h = pen.querySelector('#onamHata'); h.textContent = m.hata; h.hidden = false; tamam.disabled = false; }
    };
    pen.showModal();
  });
};
})();
