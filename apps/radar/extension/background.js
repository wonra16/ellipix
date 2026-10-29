/* Ellipix Radar extension · one job: forwards the ONE item the content script sent to the Ellipix desk on your own computer.
   It opens no page or tab by itself and does no timed reading. The address and key come from the Options page. */
chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (!msg || msg.tur !== 'kaydet') return false;
  chrome.storage.local.get(['adres', 'anahtar'], async ({ adres, anahtar }) => {
    const taban = (adres || 'http://127.0.0.1:7798').replace(/\/+$/, '');
    if (!/^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(taban)) {
      reply({ ok: false, hata: 'Masa adresi yalnız bu bilgisayar olabilir (127.0.0.1)' });
      return;
    }
    try {
      const r = await fetch(taban + '/api/v2/radar/gozlem', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + (anahtar || '') },
        body: JSON.stringify(msg.oge)
      });
      const j = await r.json().catch(() => ({}));
      reply(r.ok ? { ok: true, mesaj: j.mesaj || "Radar'a kaydedildi" } : { ok: false, hata: j.hata || ('HTTP ' + r.status) });
    } catch (e) {
      reply({ ok: false, hata: 'Ellipix masası açık değil (' + taban + ')' });
    }
  });
  return true;
});
