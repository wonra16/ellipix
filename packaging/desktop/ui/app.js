/* Ellipix desktop app: splash -> (first run) component chooser -> the desk. Settings reopens the chooser at #bilesenler.
   The Rust side (src-tauri/src/main.rs) runs app/masaustu/masaustu.py; everything set up happens there. */
(() => {
const invoke = (cmd, args) => window.__TAURI__.core.invoke(cmd, args);
const $ = id => document.getElementById(id);
const RENK = { masa:'var(--vurgu)', kopru:'#6F4FF7', acilis:'#FF5FA8' };
const SEKIL = { masa:'asistan', kopru:'kurgucu', acilis:'asistan' };
const KONTROL = [['lisans','Lisans'], ['kaynak','Kaynak'], ['surum','Sürüm ve sha256'], ['guvenlik','Güvenlik taraması'], ['test','Son testimiz']];
const ayarModu = location.hash === '#bilesenler';
let bilesenler = [], secim = {};

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const mb = b => b >= 1e6 ? `${(b / 1e6).toFixed(b >= 1e8 ? 0 : 1)} MB` : b > 0 ? `${Math.max(1, Math.round(b / 1e3))} KB` : 'Dosya yok';
const kar = (rol, boy, durum = '', renk = '') => window.karakter ? window.karakter(rol, boy, durum, renk) : '';

function hata(msg){
  $('acilis').hidden = false; $('secici').hidden = true;
  $('durum').textContent = 'Masa açılamadı';
  $('maskot').innerHTML = kar('asistan', 96, 'uyuyor');
  $('hata').hidden = false; $('hata').textContent = String(msg).slice(-900);
}

async function masayaGec(){
  $('acilis').hidden = false; $('secici').hidden = true;
  $('durum').textContent = 'Masan hazırlanıyor';
  try {
    const r = JSON.parse(await invoke('ac'));
    if(r.sorun){ onarim(r); return; }
    if(r.url){ $('durum').textContent = 'Hazır'; location.replace(r.url); return; }
    goster(r.bilesenler, null);
  } catch(e){ hata(e); }
}

// the data folder cannot open (a half-finished import): a plain sentence, and "Put it back" when a whole copy is there
function onarim(r){
  hata(r.sorun);
  if(!r.onarilabilir) return;
  const b = document.createElement('button');
  b.className = 'dug'; b.textContent = 'Geri koy';
  b.onclick = async () => {
    b.disabled = true; $('durum').textContent = 'Geri koyuluyor';
    try {
      const s = JSON.parse(await invoke('onar'));
      if(s.sorun){ b.remove(); onarim(s); return; }
      if(s.url){ location.replace(s.url); }
    } catch(e){ b.remove(); hata(e); }
  };
  $('hata').after(b);
}

function ayrinti(k){
  return `<dl class="ayrinti">${KONTROL.map(([id, ad]) => {
    const c = k[id]; if(!c) return '';
    const isaret = c.durum === 'gecti' ? '✓' : c.durum === 'uygulanmaz' ? '–' : '✗';
    const ek = id === 'surum' && c.sha256 ? `<br><code>sha256 ${esc(c.sha256.slice(0, 16))}…</code>` : id === 'test' && c.tarih ? ` · ${esc(c.tarih)}` : '';
    return `<dt>${isaret} ${ad}</dt><dd>${esc(c.ayrinti)}${ek}</dd>`;
  }).join('')}</dl>`;
}

function kartHtml(b){
  const acik = !!secim[b.id], k = b.kontroller || {};
  const rozet = b.tur === 'ayar' ? ''
    : b.dogrulandi ? `<button class="cip dogru" data-ac="${b.id}" aria-expanded="false">✓ Doğrulandı · neye bakıldı?</button>`
    : `<span class="cip uyari">⚠ Doğrulanmadı · kendi riskinle aç</span>`;
  const ipucu = b.id === 'kopru' && acik ? `<p class="ipucu">Hangi ajanı bağlayacağını masada seçersin: ne yazılacağını gösterir, sorar, istediğin zaman geri alırsın.</p>` : '';
  return `<li class="kart${acik ? ' acik' : ''}" style="--renk:${RENK[b.id] || 'var(--vurgu)'}">
    <div class="kart-ust">
      ${kar(SEKIL[b.id] || 'asistan', 44, acik ? 'sevinc' : '', RENK[b.id])}
      <div class="bilgi"><h2>${esc(b.ad)}</h2><p>${esc(b.amac)}</p>
        <div class="cipler">${b.zorunlu ? '<span class="cip zorunlu">Zorunlu</span>' : b.onerilen ? '<span class="cip onerilen">Önerilen</span>' : ''}<span class="cip boyut">${mb(b.boyut || 0)}</span>${rozet}</div>
        <div data-detay="${b.id}" hidden>${ayrinti(k)}</div>${ipucu}
      </div>
      <label class="anahtar" title="${b.zorunlu ? 'Masa her zaman kurulur' : 'Aç / kapat'}"><input type="checkbox" data-id="${b.id}" ${acik ? 'checked' : ''} ${b.zorunlu ? 'disabled' : ''} aria-label="${esc(b.ad)}"><span></span></label>
    </div></li>`;
}

function ciz(){
  $('liste').innerHTML = bilesenler.map(kartHtml).join('');
  const toplam = bilesenler.filter(b => secim[b.id]).reduce((t, b) => t + (b.boyut || 0), 0);
  $('toplam').textContent = `Seçilenler: ${mb(toplam)} · ${bilesenler.filter(b => secim[b.id]).length} / ${bilesenler.length} parça`;
}

function goster(liste, onceki){
  bilesenler = liste;
  // first run: verified parts on, unverified parts off (with a warning), start at login off; Settings: what was chosen
  secim = onceki ? { ...onceki } : Object.fromEntries(liste.map(b => [b.id, b.zorunlu || (b.tur !== 'ayar' && !!b.dogrulandi && b.onerilen !== false)]));
  secim.masa = true;
  // header: its own character and colour, never one of the cards' below (Masa, bridge, start at login)
  $('ust-maskot').innerHTML = kar('yazar', 64, 'sevinc', '#FF7059');
  if(ayarModu){ $('baslik').textContent = 'Uygulama bileşenleri'; $('altbaslik').textContent = 'Açtığın parça kurulur, kapattığın kaldırılır. Verin hiç silinmez.'; $('kur').textContent = 'Kaydet ve masaya dön'; $('vazgec').hidden = false; }
  $('acilis').hidden = true; $('secici').hidden = false;
  ciz();
}

$('liste').addEventListener('change', e => {
  const id = e.target.dataset.id; if(!id) return;
  secim[id] = e.target.checked; ciz();
});
$('liste').addEventListener('click', e => {
  const ac = e.target.closest('[data-ac]');
  if(ac){ const d = document.querySelector(`[data-detay="${ac.dataset.ac}"]`); d.hidden = !d.hidden; ac.setAttribute('aria-expanded', String(!d.hidden)); }
});
$('kur').addEventListener('click', async () => {
  $('kur').disabled = true;
  try { await invoke('kaydet', { secim: JSON.stringify(secim) }); await masayaGec(); }
  catch(e){ hata(e); }
});
$('vazgec').addEventListener('click', () => masayaGec());

$('maskot').innerHTML = kar('asistan', 112, 'calisiyor');
requestAnimationFrame(() => requestAnimationFrame(() => invoke('hazir').catch(() => {})));
if(ayarModu){
  invoke('bilesenler').then(s => { const r = JSON.parse(s); goster(r.bilesenler, r.secim); }).catch(hata);
} else masayaGec();
})();
