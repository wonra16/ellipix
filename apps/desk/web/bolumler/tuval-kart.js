/* Ellipix · Canvas first (ledger #298-#301): the room's top tabs (Draft + open projects, switcher, old projects), the work
   card's right-click menu and detail panel (input | work | output), multi-select bar, groups, sticky notes, paste at the
   cursor, editable columns and project-type templates, the "Side by side" notebook and "Turn into a project".
   Every feature traces to research: radar/raporlar/tuval-n8n-kullanim.md (§4 card spec, §6 top 10),
   projeler/studyo/vizyon/IS-AKISI-TUVALI.md, radar/raporlar/vizyon-15-excalidraw-tersine.md.
   Rule (#301): a button that cannot work now is not drawn. */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
sozlukEkle({ en: {
  ck_olcumler: 'Measurements', ck_sure: 'Length', ck_t6: 'How often something new appears', ck_t12: 'How lively the picture is',
  ck_donuk_sn: 'Flow, no frozen stretches', ck_ilk_hareket_sn: 'How fast it opens', ck_ilk3_hareket: 'How lively the first 3 seconds are',
  ck_ses_var: 'Sound', ck_lufs: 'Loudness', ck_tepe_dbtp: 'Clean sound, no distortion',
} });
/* first run (ilk-deneyim.js) asks window.ilkSablon(goal) -> [{asama, ne}]: the matching project-type template's cards,
   each with its column. Loaded once here so the answer is ready when the first run ends; null = the first run's own. */
(() => {
  const ESLE = { video: 'kisa-video-serisi', content: 'kisa-video-serisi', research: 'arastirma-raporu', software: 'tuval-yazilim',
    business: 'musteri-teklif', design: 'musteri-teklif', learning: 'tuval-kisisel', other: 'tuval-kisisel' };
  let L = null; fetch('/api/v2/templates').then(r => r.ok ? r.json() : null).then(j => { L = (j && j.hazir) || []; }).catch(() => { L = []; });
  window.ilkSablon = hedef => { const t = (L || []).find(x => x.id === ESLE[hedef]); window.ilkSablon.id = t ? t.id : ''; if (!t) return null;
    const x = t[typeof A !== 'undefined' && A.dil === 'en' ? 'en' : 'tr'] || t.tr; return (x.kartlar || []).map(k => ({ asama: x.sutunlar[k.s], ne: k.m })); };
})();
TUVAL_MODUL.push(ns => {
"use strict";
const {S,V,UYE,KAYNAK,ASAMA,TURLER,KOK,ODA,MASA,$,tl,esc,uye,dug,gelen,giden,baglaDene,ciz,toast,NW,NH,UST,LW} = ns;
const yerel = { al: k => { try { return localStorage.getItem(k); } catch (_) { return null; } }, koy: (k, v) => { try { localStorage.setItem(k, v); } catch (_) {} } };
const ik = (d, b = 14) => `<svg width="${b}" height="${b}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
const IK = { ac: 'M14 4h6v6M20 4l-9 9M18 14v6H4V6h6', ata: 'M9 11a3 3 0 100-6 3 3 0 000 6zM3 19a6 6 0 0112 0M18 8v6M15 11h6', devral: 'M7 7h11l-3-3M17 17H6l3 3',
  bag: 'M10 14a4 4 0 006 0l3-3a4 4 0 00-6-6l-1 1M14 10a4 4 0 00-6 0l-3 3a4 4 0 006 6l1-1', kaynak: 'M7 3h7l4 4v14H7zM14 3v4h4M10 12h5M10 16h5', pin: 'M9 4h6l-1 6 3 3H7l3-3zM12 13v7',
  cogalt: 'M8 8h11v11H8zM5 16V5h11', ad: 'M4 20l4-1 11-11-3-3L5 16z', arsiv: 'M4 5h16v4H4zM6 9v10h12V9M10 13h4', sor: 'M12 3l2.4 5.4 5.6.6-4.2 3.8 1.2 5.6L12 15.6 7 18.4l1.2-5.6L4 9l5.6-.6z',
  tel: 'M8 3h8v18H8zM11 18h2', ajan: 'M6 9h12v9H6zM12 5v4M9 13h.01M15 13h.01', iki: 'M5 6h6v12H5zM13 6h6v12h-6z', kayit: 'M8 5v14l11-7z', atla: 'M5 6l7 6-7 6M13 6l7 6-7 6',
  arti: 'M12 5v14M5 12h14', asagi: 'M6 9l6 6 6-6', kalem: 'M4 20l4-1 11-11-3-3L5 16z', ara: 'M11 4a7 7 0 100 14 7 7 0 000-14zM20 20l-4-4', ay: 'M20 14A8 8 0 0110 4a8 8 0 1010 10z',
  grup: 'M4 4h7v7H4zM13 13h7v7h-7zM13 4h7v7h-7z', eski: 'M4 12a8 8 0 108-8 8 8 0 00-6 3M4 4v4h4', kapat: 'M6 6l12 12M18 6L6 18' };
const ayir = '<hr>';
const kisalt = (t, n) => { t = String(t || ''); return t.length > n ? t.slice(0, n - 1) + '…' : t; };
const projeler = () => ((MASA.veri() || {}).projeler || []);
const acikProje = p => p && !['arsiv', 'tuttu', 'tutmadi', 'durduruldu'].includes(p.durum) && !p.gelen && p.id !== 'p-gelen';
const pRenk = id => window.projeRenk ? window.projeRenk(id) : 'var(--an)';
const insanlar = () => UYE.filter(u => u.tur === 'insan'), ajanlar = () => UYE.filter(u => u.tur === 'ajan');
async function post(yol, govde) { const j = await ns.istek(yol, govde); if (!j || j.ok === false || j._kod >= 400) throw new Error((j && (j.hata || j.message)) || 'hata'); return j; }
const yenileMasa = async () => { try { if (typeof tazele === 'function') await tazele(true); } catch (_) {} };

/* ================================================================ top tabs (option A): Taslak + open projects, like browser tabs */
const SEKME = 'ellipix-sekmeler';
const sekmeler = () => { let L = []; try { L = JSON.parse(yerel.al(SEKME) || '[]'); } catch (_) {} const P = projeler(); return L.filter(id => P.some(p => p.id === id && acikProje(p))); };
const sekmeKoy = L => yerel.koy(SEKME, JSON.stringify([...new Set(L)].slice(0, 8)));
const sonlar = () => { let L = []; try { L = JSON.parse(yerel.al('ellipix-son-acilan') || '[]'); } catch (_) {} return L; };
function sonEkle(id) { if (id === 'taslak' || id === 'ornek') return; yerel.koy('ellipix-son-acilan', JSON.stringify([id, ...sonlar().filter(x => x !== id)].slice(0, 12))); }
function sekmeCiz() {
  const pid = ns.PID(), yer = $('#tvSekmeler'); if (!yer) return;
  if (pid && pid !== 'taslak' && pid !== 'ornek') { const L = sekmeler(); if (!L.includes(pid)) sekmeKoy([...L, pid]); sonEkle(pid); }
  const P = projeler(), L = sekmeler(), say = S.dugumler.filter(d => d.tur !== 'not').length;
  const sek = (id, ad, ek, kapat) => `<div class="sekme ${id === pid ? 'on' : ''} ${id === 'taslak' ? 'taslak' : ''}" role="tab" aria-selected="${id === pid}">
    <button type="button" class="sekme-ac" data-tvsekme="${esc(id)}" title="${esc(ad)}">${id === 'taslak' ? ik(IK.kalem, 14) : id === 'ornek' ? '◇' : `<i class="dot" style="background:${pRenk(id)}"></i>`}<span>${esc(ad)}</span>${ek ? `<em>${ek}</em>` : ''}</button>
    ${kapat ? `<button type="button" class="x" data-tvkapat="${esc(id)}" title="Sekmeyi kapat (proje durur)" aria-label="Sekmeyi kapat">×</button>` : ''}</div>`;
  yer.innerHTML = sek('taslak', 'Taslak', pid === 'taslak' && say ? `${say} kart` : '', false)
    + (pid === 'ornek' ? sek('ornek', MASA.T('tv_ornek'), '', false) : '')
    + L.map(id => { const p = P.find(x => x.id === id); return sek(id, p ? p.ad : id, '', true); }).join('')
    + `<button type="button" class="sekme-ek" id="sekmeEkle" aria-haspopup="menu" title="${ns.TS("yeniProjeSonAcilanlar")}">${ik(IK.arti, 15)}${ik(IK.asagi, 12)}</button>
    <span class="bosluk"></span><button type="button" class="ara-dug" id="sekmeAra" title="Bu projede ve her yerde ara (Ctrl K)">${ik(IK.ara, 14)}<span>${ns.TS("araAcKomutVer")}</span><kbd>Ctrl K</kbd></button>
    <button type="button" class="sekme-ek" id="sekmeTema" title="${ns.TS("geceGunduz")}" aria-label="${ns.TS("geceGunduz")}">${ik(IK.ay, 16)}</button>`;
}
KOK.addEventListener('click', e => {
  const a = e.target.closest('[data-tvsekme]'), x = e.target.closest('[data-tvkapat]');
  if (x) { e.stopPropagation(); const id = x.dataset.tvkapat, L = sekmeler(), i = L.indexOf(id); sekmeKoy(L.filter(k => k !== id));
    if (id === ns.PID()) { const kalan = sekmeler(); ac(kalan[Math.max(0, i - 1)] || 'taslak'); } else sekmeCiz(); return; }
  if (a) { if (a.dataset.tvsekme !== ns.PID()) ac(a.dataset.tvsekme); return; }
  if (e.target.closest('#sekmeEkle')) return seciciAc(e.target.closest('#sekmeEkle'));
  if (e.target.closest('#sekmeAra')) return ns.araAc();
  if (e.target.closest('#sekmeTema')) { const t = $('#temaDug'); if (t) t.click(); return; }
  if (e.target.closest('#projeCevir,[data-cevir]')) return sablonAc({ cevir: true });
  if (e.target.closest('#panelDug')) return panelAc(!V.panelAcik);
  if (e.target.closest('#yanDug')) return yanYana(!V.yanyana);
  if (e.target.closest('[data-sutunduzenle]')) return sutunAc();
});
// switching is a hash change on the desk (same room, new data): no reload
function ac(pid) { yerel.koy('ellipix-tuval-son', pid); if (window.tuvalAc && pid !== 'taslak' && pid !== 'ornek') return window.tuvalAc(pid); MASA.git('tuval', pid); }
// waits for the project really to be on screen (however slow the connection), not a fixed few seconds
function acBekle(pid) { const b = ns.acildi(pid); ac(pid); return b; }

/* switcher: "New project", the 4 most recent (keys 1-4), the other open projects, "Load an old one" */
function menuAcYer(m, x, y) { KOK.appendChild(m); const r = m.getBoundingClientRect(); m.style.left = Math.max(8, Math.min(x, innerWidth - r.width - 10)) + 'px'; m.style.top = Math.max(8, Math.min(y, innerHeight - r.height - 10)) + 'px'; }
function seciciAc(btn) {
  ns.menuKapat(); const r = btn.getBoundingClientRect(), m = document.createElement('div'); m.className = 'menu tv-secici'; m.id = 'tvMenu'; m.setAttribute('role', 'menu');
  const P = projeler().filter(acikProje), son = [...sonlar().map(id => P.find(p => p.id === id)).filter(Boolean), ...P].filter((p, i, a) => a.indexOf(p) === i && p.id !== ns.PID());
  const satir = (p, i) => `<button role="menuitem" class="pr" data-pac="${esc(p.id)}"><i class="dot" style="background:${pRenk(p.id)}"></i><span>${esc(kisalt(p.ad, 34))}</span><small>${(p.adimlar || []).length} ${ns.TS("is2")}</small>${i < 4 ? `<kbd>${i + 1}</kbd>` : ''}</button>`;
  const ciz_ = q => { const L = son.filter(p => !q || p.ad.toLocaleLowerCase('tr').includes(q)); return `<button role="menuitem" data-yeni="1">${ik(IK.arti)}<span>Yeni proje</span><small>${ns.TS("sablonla")}</small></button>
    ${L.length ? `<div class="baslik">${ns.TS("sonAcilanlar")}</div>${L.slice(0, 8).map(satir).join('')}` : `<div class="baslik">${ns.TS("baskaAcikProjeYok")}</div>`}${ayir}
    <button role="menuitem" data-eski="1">${ik(IK.eski)}<span>${ns.TS("eskiyiYukle")}</span><small>${ns.TS("arsivYedek")}</small></button>`; };
  m.innerHTML = `<input class="tv-ara" placeholder="Proje ara" aria-label="Proje ara" autocomplete="off"><div class="liste">${ciz_('')}</div>`;
  menuAcYer(m, r.left, r.bottom + 6);
  const g = m.querySelector('input'), liste = m.querySelector('.liste'); g.focus();
  g.addEventListener('input', () => { liste.innerHTML = ciz_(g.value.trim().toLocaleLowerCase('tr')); });
  g.addEventListener('keydown', e => { if (!g.value && /^[1-4]$/.test(e.key)) { const p = son[+e.key - 1]; if (p) { e.preventDefault(); ns.menuKapat(); ac(p.id); } } if (e.key === 'Escape') ns.menuKapat(); if (e.key === 'Enter') { const b = liste.querySelector('[data-pac]'); if (b) b.click(); } });
  m.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; ns.menuKapat();
    if (b.dataset.pac) return ac(b.dataset.pac); if (b.dataset.yeni) return sablonAc({}); if (b.dataset.eski) return eskiAc(); });
}

/* ================================================================ templates: "New project" and "Turn into a project" */
let SB = null;
async function sablonlar() { if (!SB) { try { const r = await fetch('/api/v2/templates'); SB = r.ok ? await r.json() : null; } catch (_) { SB = null; } } return ((SB && SB.hazir) || []).filter(t => (t.tr || {}).sutunlar); }
function pencere(id, html) { kapatPen(); const d = document.createElement('div'); d.className = 'tv-pen'; d.id = id; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
  d.innerHTML = `<div class="tv-pen-ic">${html}</div>`; KOK.querySelector('.tv-oda').appendChild(d);
  d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-penkapat]')) kapatPen(); });
  d.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); kapatPen(); } }); return d; }
function kapatPen() { KOK.querySelectorAll('.tv-pen').forEach(x => x.remove()); }
async function sablonAc({ cevir }) {
  const L = await sablonlar(), dil = MASA.dil() === 'en' ? 'en' : 'tr';
  const kart = t => { const x = t[dil] || t.tr; return `<button type="button" class="sb-kart" data-sb="${esc(t.id)}" aria-pressed="false" style="--rc:var(--p-${t.renk || 5})">
    <b>${esc(x.ad)}</b><span>${esc(x.amac)}</span><span class="sb-sut">${x.sutunlar.map(c => `<i>${esc(c)}</i>`).join('')}</span><small>${x.kartlar.length} ${ns.TS("baslangicKarti1Ipucu")}</small></button>`; };
  const usta = L.filter(t => t.ustalik), genel = L.filter(t => !t.ustalik);
  const ad0 = cevir ? (S.dugumler.find(d => d.tur !== 'not') || {}).baslik || '' : '';
  const d = pencere('sablonPen', `<header><h2>${cevir ? ns.TS("taslagiProjeyeCevir") : 'Yeni proje'}</h2><button type="button" class="x" data-penkapat aria-label="Kapat">${ik(IK.kapat, 16)}</button></header>
    <p class="soluk">${cevir ? ns.TS("kartlarinVeCiziminYeni") : ns.TS("birProjeTuruSec")}</p>
    <label class="pen-alan"><span>${ns.TS("projeAdi")}</span><input id="sbAd" maxlength="90" placeholder="Örn: Mavi Kare web sitesi" value="${esc(kisalt(ad0, 60))}"></label>
    ${usta.length ? `<h3 class="sb-grup">${ns.TS("sbUstaliklarin")}</h3><div class="sb-izgara">${usta.map(kart).join('')}</div><h3 class="sb-grup">${ns.TS("sbGenel")}</h3>` : ''}
    <div class="sb-izgara">${genel.map(kart).join('')}<button type="button" class="sb-kart bos" data-sb="" aria-pressed="false"><b>${ns.TS("bosProje")}</b><span>${ns.TS("sutunlar")} ${ns.VARSAYILAN_SUTUN.join(', ')}. ${ns.TS("sbKartlariSen")}</span></button></div>
    <div id="sbEksik" class="sb-eksik" role="status" hidden></div>
    <footer><span class="soluk" id="sbKaynak"></span><span class="bosluk"></span><button type="button" class="dug2" data-penkapat>${ns.TS("vazgec")}</button><button type="button" class="dug2 ana-dug" id="sbTamam" disabled>${cevir ? ns.TS("projeyeCevir") : ns.TS("olustur")}</button></footer>`);
  let sec = null;
  d.addEventListener('click', e => { const b = e.target.closest('.sb-izgara [data-sb]'); if (!b) return; sec = b.dataset.sb;
    d.querySelectorAll('[data-sb]').forEach(x => x.setAttribute('aria-pressed', x === b)); const t = L.find(x => x.id === sec);
    d.querySelector('#sbKaynak').textContent = t ? ((t[dil] || t.tr).neden || '') : ''; d.querySelector('#sbTamam').disabled = false;
    const a = d.querySelector('#sbAd'); if (!a.value.trim() && t) a.value = (t[dil] || t.tr).ad; eksikGoster(d, t, dil); });
  d.querySelector('#sbTamam').onclick = () => projeOlustur(sec, d.querySelector('#sbAd').value.trim(), !!cevir);
  setTimeout(() => d.querySelector('#sbAd').focus(), 0);
}
/* COMFY-DERS A4: a template that wants a connection says so before it opens ("this template wants X; set it up?").
   Nothing is installed from here: the button takes the person to Connections, the project still opens without it. */
async function eksikGoster(d, t, dil) {
  const kutu = d.querySelector('#sbEksik'); kutu.hidden = true; if (!t || !(t.gerekir || []).length) return;
  let rows = []; try { const r = await fetch('/api/v2/connections'); rows = r.ok ? (((await r.json()).data || {}).baglantilar || []) : []; } catch (_) { rows = []; }
  const var_ = g => rows.some(k => k.durum !== 'kaldirildi' && (k.saglayici === g.id || k.tur === g.id || k.id === g.id));
  const eksik = t.gerekir.filter(g => !var_(g)); if (!eksik.length || d.querySelector('[aria-pressed="true"]')?.dataset.sb !== t.id) return;
  kutu.innerHTML = `<p>${ns.TS("sbIstiyor").replace("{n}", eksik.length)} <b>${eksik.map(g => esc(g[dil] || g.tr)).join(', ')}</b>. ${ns.TS("sbKurayimMi")}</p>
    <div class="dugmeler"><button type="button" class="dug2" data-sbkur>${ns.TS("sbKur")}</button><button type="button" class="dug2" data-sbsonra>${ns.TS("sbSonra")}</button></div>`;
  kutu.hidden = false;
  kutu.querySelector('[data-sbkur]').onclick = () => { kapatPen(); if (window.git) window.git('baglantilar'); };
  kutu.querySelector('[data-sbsonra]').onclick = () => { kutu.hidden = true; };
}
async function projeOlustur(tid, ad, cevir) {
  const btn = $('#sbTamam'); if (btn) btn.disabled = true;
  const t = (await sablonlar()).find(x => x.id === tid), dil = MASA.dil() === 'en' ? 'en' : 'tr';
  ad = ad || (t ? (t[dil] || t.tr).ad : 'Yeni proje');
  // the Taslak's cards and drawing travel with it (read before the project opens)
  const tasi = cevir ? { dugumler: JSON.parse(JSON.stringify(S.dugumler)), kenarlar: JSON.parse(JSON.stringify(S.kenarlar)), gruplar: JSON.parse(JSON.stringify(S.gruplar || [])) } : null;
  let cizim = null, dosya = null; if (cevir) { await ns.kaydet(); const j = await ns.istek('/api/v2/canvas/status?proje=taslak'); cizim = j && j.cizim; dosya = j && j.cizim_dosya; }
  let pid;
  try { pid = tid ? (await post('/api/v2/templates', { islem: 'ac', id: tid, ad, dil })).proje : (await post('/api/ekle', { liste: 'projeler', alanlar: { ad } })).id; }
  catch (err) { toast('Proje açılamadı: ' + err.message, true); if (btn) btn.disabled = false; return; }
  kapatPen(); await yenileMasa(); sekmeKoy([...sekmeler(), pid]);
  if (!await acBekle(pid)) { toast(ns.TS(cevir ? "cevirAcilmadi" : "projeAcilmadi"), true); return; }  // never a silent half
  if (!tid && !S.sutunlar) { S.sutunlar = [...ns.VARSAYILAN_SUTUN]; ns.sutunUygula(); }
  if (tasi && tasi.dugumler.length) {
    const yeni = {}, alt = Math.max(UST, ...S.dugumler.map(d => (d.oy ?? UST) + NH)) + 80;
    // the Taslak's cards start in the first column, below the template's cards (their order kept): ideas before the flow
    [...tasi.dugumler].sort((a, b) => (a.asama - b.asama) || ((a.oy ?? 0) - (b.oy ?? 0))).forEach((d, i) => { const id = 'n' + (S.sayac++); yeni[d.id] = id; S.dugumler.push({ ...d, id, adim: undefined, kart: undefined, asama: 0, asama_kaynak: 'kisi', ox: 24, oy: alt + i * (NH + 30) }); });
    tasi.kenarlar.forEach(([a, b]) => { if (yeni[a] && yeni[b]) baglaDene(yeni[a], yeni[b]); });
    S.gruplar = [...(S.gruplar || []), ...tasi.gruplar.map(g => ({ ...g, id: 'g' + Date.now().toString(36) + g.id, ids: g.ids.map(i => yeni[i]).filter(Boolean) }))];
  }
  ciz(); await ns.kaydet();
  if (cizim) await ns.parcaKaydet('cizim', cizim);
  if (cizim && dosya && Object.keys(dosya).length) await ns.parcaKaydet('cizim_dosya', dosya);  // the pictures move with it
  if (cevir) { // the Taslak starts clean (its old content is now the project's)
    const j = await ns.istek('/api/v2/canvas/status?proje=taslak');
    await ns.istek('/api/v2/canvas/save', { proje: 'taslak', surum: (j && j.surum) || 0, durum: { dugumler: [], kenarlar: [], gizlenen: [], sayac: 1 } });
    const j2 = await ns.istek('/api/v2/canvas/status?proje=taslak'); await ns.istek('/api/v2/canvas/save', { proje: 'taslak', surum: (j2 && j2.surum) || 0, parca: 'cizim', veri: null });
    if (cizim && ns.cizimYukle) ns.cizimYukle(cizim, true, dosya);
  }
  toast(cevir ? `Projeye çevrildi: ${ad}` : `Proje açıldı: ${ad}`);
}

/* old projects: archived / finished / stopped ones come back through the desk's own paths; kept versions through /api/v2/restore */
async function eskiAc() {
  const P = projeler().filter(p => !acikProje(p) && !p.gelen && p.id !== 'p-gelen');
  const durumAd = { arsiv: 'arşivde', tuttu: 'bitti · tuttu', tutmadi: 'bitti · tutmadı', durduruldu: 'durduruldu' };
  let yedek = []; try { const r = await fetch('/api/v2/history?ad=projeler'); yedek = r.ok ? ((await r.json()).eski || []).slice(0, 8) : []; } catch (_) {}
  const zaman = s => new Date(s * 1000).toLocaleString('tr-TR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  const d = pencere('eskiPen', `<header><h2>${ns.TS("eskiyiYukle2")}</h2><button type="button" class="x" data-penkapat aria-label="Kapat">${ik(IK.kapat, 16)}</button></header>
    <h3>${ns.TS("arsivdekiVeBitenProjeler")}</h3>${P.length ? `<div class="eski-liste">${P.map(p => `<div class="eski-sat"><i class="dot" style="background:${pRenk(p.id)}"></i><b>${esc(p.ad)}</b><small>${durumAd[p.durum] || p.durum} · ${(p.adimlar || []).length} ${ns.TS("is2")}</small><button type="button" class="dug2" data-geri="${esc(p.id)}">Geri getir ve aç</button></div>`).join('')}</div>` : '<p class="soluk">'+ns.TS("arsivdeProjeYok")+'</p>'}
    <h3>${ns.TS("yedeklerProjelerListesininSa")}</h3>${yedek.length ? `<div class="eski-liste">${yedek.map(y => `<div class="eski-sat"><b>${zaman(y.zaman)}</b><small>${ns.TS("surum")} ${y.surum} · ${Math.max(1, Math.round(y.boyut / 1024))} KB</small><button type="button" class="dug2" data-yedek="${y.surum}">Bu yedeği yükle</button></div>`).join('')}</div><p class="soluk">${ns.TS("yedekYukleninceBugunkuListe")}</p>` : '<p class="soluk">'+ns.TS("henuzSaklananYedekYok")+'</p>'}`);
  d.addEventListener('click', async e => { const g = e.target.closest('[data-geri]'), y = e.target.closest('[data-yedek]');
    try {
      if (g) { const p = P.find(x => x.id === g.dataset.geri); g.disabled = true;
        if (p.durum === 'durduruldu') await post('/api/proje-durum', { id: p.id, islem: 'devam' }); else await post('/api/kaydet', { liste: 'projeler', id: p.id, alanlar: { durum: 'yapiliyor' } });
        kapatPen(); await yenileMasa(); sekmeKoy([...sekmeler(), p.id]); toast(`Geri geldi: ${p.ad}`); ac(p.id); }
      if (y) { if (!confirm('Bu yedek yüklensin mi? Bugünkü proje listesi de saklanır.')) return; await post('/api/v2/restore', { ad: 'projeler', surum: +y.dataset.yedek }); kapatPen(); await yenileMasa(); sekmeCiz(); toast(ns.TS("yedekYuklendi")); }
    } catch (err) { toast('Olmadı: ' + err.message, true); } });
}

/* ================================================================ columns ("Edit columns") + the template chip on the canvas */
function sutunAc() {
  const say = i => S.dugumler.filter(d => d.asama === i).length;
  let L = ASAMA.map((ad, i) => ({ ad, eski: i }));
  const d = pencere('sutunPen', `<header><h2>${ns.TS("sutunlariDuzenle")}</h2><button type="button" class="x" data-penkapat aria-label="Kapat">${ik(IK.kapat, 16)}</button></header>
    <p class="soluk">${ns.TS("sutunlarIsinAsamalariSoldan")}</p><div class="sutun-liste" id="sutunListe"></div>
    <button type="button" class="dug2" id="sutunEkle">${ik(IK.arti)} ${ns.TS("sutunEkle")}</button>
    <footer><span class="bosluk"></span><button type="button" class="dug2" data-penkapat>${ns.TS("vazgec")}</button><button type="button" class="dug2 ana-dug" id="sutunKaydet">Kaydet</button></footer>`);
  const liste = d.querySelector('#sutunListe');
  const yaz = () => { liste.innerHTML = L.map((c, i) => `<div class="sutun-sat"><span class="no">${i + 1}</span><input value="${esc(c.ad)}" data-si="${i}" maxlength="40" aria-label="Sütun ${i + 1} adı">
    ${i > 0 ? `<button type="button" data-yukari="${i}" title="Sola al" aria-label="Sola al">←</button>` : ''}${i < L.length - 1 ? `<button type="button" data-asagi="${i}" title="Sağa al" aria-label="Sağa al">→</button>` : ''}
    ${c.eski == null || !say(c.eski) ? (L.length > 1 ? `<button type="button" data-sil="${i}" title="Sütunu kaldır" aria-label="Sütunu kaldır">×</button>` : '') : `<small>${say(c.eski)} ${ns.TS("is2")}</small>`}</div>`).join('');
    d.querySelector('#sutunEkle').hidden = L.length >= 12; };
  yaz();
  liste.addEventListener('input', e => { const i = e.target.dataset.si; if (i != null) L[+i].ad = e.target.value; });
  liste.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const i = +(b.dataset.yukari ?? b.dataset.asagi ?? b.dataset.sil);
    if (b.dataset.yukari) [L[i - 1], L[i]] = [L[i], L[i - 1]]; else if (b.dataset.asagi) [L[i + 1], L[i]] = [L[i], L[i + 1]]; else if (b.dataset.sil) L.splice(i, 1); yaz(); });
  d.querySelector('#sutunEkle').onclick = () => { L.push({ ad: ns.TS("yeniSutun"), eski: null }); yaz(); const s = liste.querySelector('input:last-of-type'); const all = liste.querySelectorAll('input'); all[all.length - 1].select(); };
  d.querySelector('#sutunKaydet').onclick = () => { const temiz = L.map(c => ({ ...c, ad: c.ad.trim() || ns.TS("sutun") })), harita = {};
    temiz.forEach((c, i) => { if (c.eski != null) harita[c.eski] = i; });
    S.dugumler.forEach(n => { if (harita[n.asama] != null) n.asama = harita[n.asama]; });
    S.sutunlar = temiz.map(c => c.ad); S.lw = null; ns.sutunUygula(); kapatPen(); ciz(); ns.sigdir(); toast(ns.TS("sutunlarKaydedildi")); };
}

/* ================================================================ the card's right-click menu (tuval-n8n-kullanim §4: n8n's context menu, our words) */
function sagMenu(id, x, y) {
  ns.menuKapat(); ayrintiKapat(); const d = dug(id); if (!d) return; // one floating thing at a time: the menu closes the panel
  const coklu = V.coklu && V.coklu.size > 1 && V.coklu.has(id);
  const m = document.createElement('div'); m.className = 'menu sag-menu'; m.id = 'tvMenu'; m.setAttribute('role', 'menu');
  const s = (k, ikon, ad, kbd) => `<button role="menuitem" data-m="${k}">${ik(ikon)}<span>${ad}</span>${kbd ? `<kbd>${kbd}</kbd>` : ''}</button>`;
  if (coklu) {
    m.innerHTML = `<div class="baslik">${V.coklu.size} ${ns.TS("isSecili")}</div>${s('ata', IK.ata, 'Ata…')}${s('zincir', IK.bag, 'Sırayla bağla')}${s('grupla', IK.grup, 'Grupla', 'Ctrl G')}${ayir}${s('carsiv', IK.arsiv, 'Arşive taşı')}`;
  } else {
    const L = ns.araclar(d), kil = ns.kilitli(d), not = d.tur === 'not';
    m.innerHTML = (not ? '' : s('ac', IK.ac, 'Aç', 'Enter'))
      + (!kil && !not && (!d.kart || !['bitti', 'arsiv'].includes(d.kart_durum)) ? s('ata', IK.ata, 'Ata…') : '')
      + (L.includes('devral') ? s('devral', IK.devral, 'Devral') : '')
      + (!kil && !not ? s('bagla', IK.bag, 'Bağla') : '')
      + ayir
      + (!kil && !not ? s('kaynak', IK.kaynak, 'Kaynak ekle') : '')
      + (!not ? s('sabit', IK.pin, d.sabit ? ns.TS("sabitlemeyiKaldir") : 'Sonucu sabitle', 'P') : '')
      + (!kil ? s('cogalt', IK.cogalt, 'Çoğalt', 'Ctrl D') : '')
      + (!kil && !d.kart ? s('ad', IK.ad, 'Yeniden adlandır', 'F2') : '')
      + (!not ? ayir + s('sor', IK.sor, 'Asistana sor') + (!kil ? s('parlat', IK.sor, ns.TS('hkAsistanlaParlat')) + (ns.bayrak && ns.bayrak('prova') ? s('secenek', IK.iki, ns.TS('hkSecenekGoster')) : '') : '') + s('telefon', IK.tel, 'Telefonda önizle')
        + (!ns.ajanOf(d) && !kil && !d.kart && !['bitti', 'atlandi'].includes(d.durum) && d.tur !== 'karar' && ajanlar().length ? s('ajan', IK.ajan, 'Ajana yardım ettir') : '')
        + (d.tur === 'is' && !d.kart && d.durum !== 'bitti' && ajanlar().length ? s('yanyana', IK.iki, 'İki ajanla dene') : '')
        + (d.durum === 'bitti' && d.kanit ? s('kayit', IK.kayit, 'Kaydı izle') : '')
        + (!kil && !d.kart && d.durum !== 'bitti' ? s('atla', IK.atla, d.durum === 'atlandi' ? ns.TS("atlamayiGeriAl") : ns.TS("atlaAkisSursun")) : '') : '')
      + (!kil ? ayir + s('arsiv', IK.arsiv, 'Arşive taşı') : '');
  }
  menuAcYer(m, x, y);
  m.addEventListener('click', e => { const b = e.target.closest('[data-m]'); if (!b) return; const k = b.dataset.m;
    if (k === 'ata') return ataMenu(coklu ? [...V.coklu] : [id], b.getBoundingClientRect());
    ns.menuKapat(); menuEylem(k, d); });
}
function menuEylem(k, d) {
  if (k === 'ac') return ayrintiAc(d.id);
  if (k === 'parlat' || k === 'secenek') return ns.cagir(k, d.id);
  if (k === 'devral' || k === 'sor' || k === 'telefon' || k === 'ajan' || k === 'yanyana' || k === 'kayit' || k === 'arsiv') return ns.eylem(d, k);
  if (k === 'bagla') { V.baglaModu = d.id; ns.kap.classList.add('bagla-modu'); return toast(`'${kisalt(d.baslik, 30)}' sonrasına bağlanacak işe tıkla · Esc bırakır`); }
  if (k === 'kaynak') return ayrintiAc(d.id, { kaynak: true });
  if (k === 'sabit') return sabitle(d);
  if (k === 'cogalt') return cogalt([d.id]);
  if (k === 'ad') return yenidenAdlandir(d.id);
  if (k === 'atla') { d.durum = d.durum === 'atlandi' ? 'sirada' : 'atlandi'; toast(d.durum === 'atlandi' ? ns.TS("atlandiAkisBuIsi") : ns.TS("yenidenSirada")); return ciz(); }
  if (k === 'zincir') return zincir([...V.coklu]);
  if (k === 'grupla') return grupla([...V.coklu]);
  if (k === 'carsiv') { const L = [...V.coklu].map(dug).filter(x => x && !ns.kilitli(x)); S.arsiv = (S.arsiv || []).concat(L); S.dugumler.splice(0, S.dugumler.length, ...S.dugumler.filter(x => !L.includes(x)));
    S.kenarlar.splice(0, S.kenarlar.length, ...S.kenarlar.filter(([a, b]) => !L.some(x => x.id === a || x.id === b))); V.coklu = null; V.secili = null; toast(`${L.length} ${ns.TS("isArsiveTasindiCtrl")}`); return ciz(); }
}
// "Ata…": the owner is a person, an agent only helps (owner feedback 22 Oct)
/* Tur 2a step 8 · a work card goes to the person or to one connected agent ("Assign › Claude Code"): the same list
   Connections › Agents shows; only that connection sees the card in its queue and its session hook names it. */
async function kartAta(d, r) {
  ns.menuKapat(); const m = document.createElement('div'); m.className = 'menu ata-menu'; m.id = 'tvMenu'; m.setAttribute('role', 'menu'); m.dataset.kartata = d.id;
  const ciz_ = L => { m.innerHTML = `<button role="menuitem" data-ben="1">${ns.kisiAv(ns.benUye(), 18)}<span>${ns.TS("benYaparim")}</span></button>${ayir}<div class="baslik">Ajana ata</div>`
    + (L === null ? '<div class="soluk" style="padding:6px 10px">'+ns.TS("bakiliyor")+'</div>'
      : L.length ? L.map(a => `<button role="menuitem" data-bag="${esc(a.baglanti)}" data-ad="${esc(a.ad)}">${ik(IK.ajan || IK.ata)}<span>${esc(a.ad)}</span></button>`).join('')
      : `<button role="menuitem" data-git="baglantilar" data-altgit="ajanlar">${ik(IK.ata)}<span>${ns.TS("birAjanBagla")}</span></button>`); };
  ciz_(null); menuAcYer(m, r.right + 4, r.top);
  let L = [];
  try { const j = await ns.istek('/api/v2/agent-connect', { islem: 'liste' }); L = ((j && j.ajanlar) || []).filter(a => a.bagli && a.baglanti && !a.eski); } catch (_) {}
  if (document.getElementById('tvMenu') === m) ciz_(L);
  m.addEventListener('click', async e => { const b = e.target.closest('button'); if (!b) return; ns.menuKapat();
    if (b.dataset.ben) {  // "I will do it": the person takes it; the card gets its "How do I do this?" box (rule: every owner step has one)
      const j = await ns.istek('/api/v2/card/assign', { work_id: d.id, kim: 'sahip' });
      if (j && j.ok !== false && !(j._kod >= 400)) { toast(ns.TS("buIsArtikSende")); await ns.durumAl(ns.PID(), true); ayrintiAc(d.id); }
      return;
    }
    if (!b.dataset.bag) return;  // "Connect an agent" goes on to Connections
    const j = await ns.istek('/api/v2/card/assign', { work_id: d.id, kim: 'ajan', baglanti: b.dataset.bag });
    if (j && j.ok !== false && !(j._kod >= 400)) { toast(`${ns.TS("atandi")} ${b.dataset.ad}. Ajanı aç, iş onu bekliyor.`); await ns.durumAl(ns.PID(), true); } });
}
function ataMenu(ids, r) {
  if (ids.length === 1 && dug(ids[0]) && dug(ids[0]).kart) return kartAta(dug(ids[0]), r);
  ns.menuKapat(); const m = document.createElement('div'); m.className = 'menu ata-menu'; m.id = 'tvMenu'; m.setAttribute('role', 'menu');
  const tek = ids.length === 1 ? dug(ids[0]) : null;
  m.innerHTML = `<div class="baslik">${ns.TS("yapanKisi")}</div>${insanlar().map(u => `<button role="menuitem" data-sahip="${esc(u.id)}">${ns.kisiAv(u, 18)}<span>${esc(u.ad)}</span>${tek && ns.sahipOf(tek).id === u.id ? '<small>'+ns.TS("simdi")+'</small>' : ''}</button>`).join('')}
    ${ajanlar().length ? `${ayir}<div class="baslik">${ns.TS("yardimciIstegeBagli")}</div>${ajanlar().map(u => `<button role="menuitem" data-yard="${esc(u.id)}">${ns.kisiAv(u, 18)}<span>${esc(u.ad)}</span>${tek && ns.ajanOf(tek) && ns.ajanOf(tek).id === u.id ? '<small>'+ns.TS("simdi")+'</small>' : ''}</button>`).join('')}` : ''}
    ${ids.some(i => dug(i) && ns.ajanOf(dug(i))) ? `<button role="menuitem" data-yard="">${ik(IK.kapat)}<span>${ns.TS("yardimciyiKaldir")}</span></button>` : ''}`;
  menuAcYer(m, r.right + 4, r.top);
  m.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; ns.menuKapat();
    ids.map(dug).filter(d => d && !ns.kilitli(d) && !d.kart).forEach(d => {
      if (b.dataset.sahip != null) { if (ns.ajanOf(d)) d.sahip = b.dataset.sahip; else { d.yapan = b.dataset.sahip; d.sahip = b.dataset.sahip; } }
      else if (b.dataset.yard != null) { const sh = ns.sahipOf(d).id; if (b.dataset.yard) { d.sahip = sh; d.yapan = b.dataset.yard; } else { d.yapan = sh; d.sahip = sh; if (['calisiyor', 'devralindi'].includes(d.durum)) d.durum = 'sirada'; } } });
    toast(b.dataset.sahip != null ? `Yapan: ${uye(b.dataset.sahip).ad}` : b.dataset.yard ? `Yardımcı: ${uye(b.dataset.yard).ad}` : ns.TS("yardimciKaldirildi")); ciz(); ayrintiTazele(); });
}
function sabitle(d) { d.sabit = !d.sabit; toast(d.sabit ? `Sonuç sabitlendi: sonraki işler bu sonuçla ilerler, '${kisalt(d.baslik, 30)}' yeniden çalışmaz` : ns.TS("sabitlemeKaldirildi")); ciz(); ayrintiTazele(); }
function cogalt(ids) {
  const yeni = ids.map(dug).filter(Boolean).map(d => { const c = JSON.parse(JSON.stringify(d)); ['adim', 'kart', '_y', 'kart_durum', 'secenekler'].forEach(k => delete c[k]);
    Object.assign(c, { id: 'n' + (S.sayac++), baslik: (d.baslik + ' (kopya)').slice(0, 300), durum: d.tur === 'not' ? d.durum : 'sirada', kanit: false, sabit: false, oy: (d.oy ?? UST) + NH + 26, ox: (d.ox ?? 24) + 20 }); S.dugumler.push(c); return c; });
  V.coklu = yeni.length > 1 ? new Set(yeni.map(c => c.id)) : null; V.secili = yeni.length === 1 ? yeni[0].id : null; toast(`${yeni.length} ${ns.TS("kartCogaltildi")}`); ciz();
}
function yenidenAdlandir(id) {
  const d = dug(id), el = KOK.querySelector(`#dunya .dugum[data-id="${id}"] h4`); if (!d || !el) return;
  el.contentEditable = 'true'; el.classList.add('adlandir'); el.focus(); const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r);
  const bitir = kaydet => { el.contentEditable = 'false'; el.classList.remove('adlandir'); const t = el.textContent.trim(); if (kaydet && t && t !== d.baslik) { d.baslik = t.slice(0, 300); d.yazan = 'insan'; toast(ns.TS("yenidenAdlandirildi")); } ciz(); };
  el.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter') { e.preventDefault(); bitir(true); } if (e.key === 'Escape') { e.preventDefault(); bitir(false); } });
  el.addEventListener('blur', () => bitir(true), { once: true });
}
function zincir(ids) { const L = ids.map(dug).filter(d => d && d.tur !== 'not').sort((a, b) => a.asama - b.asama || a.x - b.x || a.y - b.y); let n = 0;
  for (let i = 1; i < L.length; i++) if (baglaDene(L[i - 1].id, L[i].id) === 'tamam') n++; toast(n ? `${n} bağlantı: soldan sağa sırayla` : ns.TS("yeniBaglantiYokZaten")); ciz(); }
function grupla(ids) { ids = ids.filter(dug); if (!ids.length) return toast(ns.TS("gruplamakIcinIsleriSec"));
  S.gruplar = (S.gruplar || []).map(g => ({ ...g, ids: g.ids.filter(i => !ids.includes(i)) })).filter(g => g.ids.length);
  const g = { id: 'g' + Date.now().toString(36), ad: `${(S.gruplar.length || 0) + 1}. grup`, ids }; S.gruplar.push(g); toast(`Grup: ${ids.length} ${ns.TS("isAdinaCiftTikla")}`); ciz(); }
function grupAdlandir(gid) { const g = (S.gruplar || []).find(x => x.id === gid), el = KOK.querySelector(`[data-grupad="${gid}"]`); if (!g || !el) return;
  el.contentEditable = 'true'; el.focus(); const r = document.createRange(); r.selectNodeContents(el); getSelection().removeAllRanges(); getSelection().addRange(r);
  const bitir = k => { el.contentEditable = 'false'; const t = el.textContent.trim(); if (k && t) g.ad = t.slice(0, 60); ciz(); };
  el.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter') { e.preventDefault(); bitir(true); } if (e.key === 'Escape') bitir(false); });
  el.addEventListener('blur', () => bitir(true), { once: true }); }

/* ================================================================ detail panel: input | work | output (n8n's INPUT · PARAMETERS · OUTPUT, our words) */
let AY = null; // open panel's card id
function ayrintiKapat() { const p = $('#ayrinti'); if (!p) return false; p.remove(); AY = null; return true; }
/* 28 Oct (owner): a click outside the panel closes it. On the dimmed canvas that click does only that (no card under
   it opens); anywhere else (the menu rail, the top bar) it also does its own job, so no click is ever swallowed there. */
document.addEventListener('pointerdown', e => {
  const p = $('#ayrinti');
  if (!p || p.contains(e.target) || e.target.closest('dialog, .menu, [role="dialog"], [role="alertdialog"]')) return;
  ayrintiKapat();
  // a right-click gives no click to eat: arming the eater swallowed the next menu pick (Open) within 600 ms (a CI canvas spec)
  // a button in the room's top bar does what it says: only a click on the work itself is eaten (it would select a card)
  if (e.button !== 0 || !e.target.closest('.tv-oda') || e.target.closest('.ust')) return;
  e.stopPropagation(); e.preventDefault();
  const yut = ev => { ev.stopPropagation(); ev.preventDefault(); };
  document.addEventListener('click', yut, { capture: true, once: true });
  setTimeout(() => document.removeEventListener('click', yut, true), 600);  // a drag gives no click: never eat a later one
}, true);
/* Tur 2a step 9 · the delivery sits on the card: the agent's one readable line, each criterion with its results, then
   Accept / Fix. A criterion without a result: Accept stays closed and says why; Fix goes back to the same agent. */
/* Tur 9 · the card's own contract (only the person sets it): outside connections it needs and its longest run.
   An agent claiming it waits for the person's yes on those connections (pano_core/baglantilar.plan_kapisi). */
async function sozlesmeDoldur(d) {
  let k = null;
  try { const r = await fetch('/api/v2/card/bring?detail=full&id=' + encodeURIComponent(d.id)); k = ((await r.json()) || {}).data; } catch (_) { return; }
  const kutu = $('#ayrinti [data-sozlesme]'); if (!kutu || AY !== d.id || !k || ['bitti', 'arsiv'].includes(k.status)) return;
  const E = ns.TS('szErisim') || {};
  const satir = (c = {}) => `<div class="alt-sira" data-szsatir style="gap:6px;flex-wrap:wrap;margin-bottom:4px"><input data-szad maxlength="40" aria-label="${esc(ns.TS('szAd'))}" placeholder="${esc(ns.TS('szAd'))}" value="${esc(c.name || '')}" style="flex:1;min-width:120px">
    <select data-szerisim aria-label="${esc(ns.TS('szAd'))}">${['read', 'write', 'send'].map(a => `<option value="${a}" ${c.access === a ? 'selected' : ''}>${esc(E[a] || a)}</option>`).join('')}</select>
    <input data-szne maxlength="120" aria-label="${esc(ns.TS('szNe2'))}" placeholder="${esc(ns.TS('szNe2'))}" value="${esc(c.what || '')}" style="flex:2;min-width:120px"></div>`;
  const ciz_ = (L, mesaj) => { kutu.innerHTML = `<h4 style="margin:0 0 4px">${esc(ns.TS('szBas'))}</h4><p class="soluk" style="margin:0 0 8px;font-size:var(--t-3)">${esc(ns.TS('szNe'))}</p>
    <div data-szliste>${L.map(satir).join('')}</div><button type="button" class="dug2" data-szekle>${esc(ns.TS('szEkle'))}</button>
    <label class="etiket" for="szSure" style="display:block;margin:10px 0 4px">${esc(ns.TS('szSure'))}</label><input id="szSure" type="number" min="1" max="720" inputmode="numeric" value="${k.max_minutes || ''}" style="width:120px">
    <p class="soluk" style="margin:2px 0 8px;font-size:var(--t-3)">${esc(ns.TS('szSureNe'))}</p>
    <button type="button" class="dug2 on" data-szkaydet>${esc(ns.TS('szKaydet'))}</button> <span class="soluk" role="status" style="font-size:var(--t-3)">${esc(mesaj || '')}</span>`; kutu.hidden = false; };
  ciz_(k.connections || [], '');
  const o = k.suggested || {}, yeni = (o.connections || []).filter(c => !(k.connections || []).some(x => x.name === c.name && x.access === c.access));
  if (yeni.length || (o.eksik || []).length) kutu.insertAdjacentHTML('afterbegin', `<div data-oneri style="margin-bottom:10px"><b style="font-size:var(--t-3)">${esc(ns.TS('onerBas'))}</b>
    ${yeni.length ? `<p style="margin:2px 0 6px;font-size:var(--t-3)" data-onericumle>${esc(oneriCumle(yeni))}</p><button type="button" class="dug2" data-onerekle>${esc(ns.TS('onerEkle'))}</button>` : ''}
    ${(o.eksik || []).length ? `<p class="soluk" style="margin:4px 0 0;font-size:var(--t-3)">${esc(ns.TS('onerEksik'))} ${esc(o.eksik.map(y => (ns.TS('onerYetenek') || {})[y] || y).join(', '))}</p>` : ''}</div>`);
  kutu.addEventListener('click', async e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.onerekle != null) { const liste = kutu.querySelector('[data-szliste]'); yeni.forEach(c => liste.insertAdjacentHTML('beforeend', satir(c))); b.remove(); return; }
    if (b.dataset.szekle != null) { kutu.querySelector('[data-szliste]').insertAdjacentHTML('beforeend', satir()); return; }
    if (b.dataset.szkaydet == null) return;
    const L = [...kutu.querySelectorAll('[data-szsatir]')].map(r => ({ name: r.querySelector('[data-szad]').value.trim(), access: r.querySelector('[data-szerisim]').value, what: r.querySelector('[data-szne]').value.trim() })).filter(c => c.name);
    const v = parseInt(($('#szSure') || {}).value || '', 10);
    const j = await ns.istek('/api/v2/card/contract', { work_id: d.id, baglantilar: L, sure_dk: v > 0 ? v : null });
    if (j && j.ok !== false && !(j._kod >= 400)) { k.connections = L; k.max_minutes = v > 0 ? v : null; ciz_(L, ns.TS('szKaydedildi')); }
  });
}
/* #386 · the desk's rule-based proposal in one sentence ("This job will read files with Drive and make sound with ElevenLabs.") */
function oneriCumle(L) {
  const en = MASA.dil() === 'en', ne = ns.TS('onerNe') || {};
  return `${ns.TS('onerIs')} ${L.map(c => en ? `${ne[c.what] || c.what} with ${c.name}` : `${c.name} ile ${c.what}`).join(', ')}.`;
}
const para = k => k == null ? '' : `${(k / 100).toLocaleString(MASA.dil() === 'en' ? 'en-GB' : 'tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} \u20ba`;
/* #386 · "How this job was done": every connection or tool called for this job, when, how it ended, the spend if known */
async function izDoldur(d) {
  let k = null;
  try { const r = await fetch('/api/v2/card/bring?detail=full&id=' + encodeURIComponent(d.id)); k = ((await r.json()) || {}).data; } catch (_) { return; }
  const kutu = $('#ayrinti [data-iz]'); if (!kutu || AY !== d.id || !k) return;
  const L = k.trace || [], U = k.production || [], D = ns.TS('izDurum') || {};
  const loc = MASA.dil() === 'en' ? 'en-GB' : 'tr-TR', saat = t => { try { return new Date(t).toLocaleString(loc, { dateStyle: 'short', timeStyle: 'short' }); } catch (_) { return t; } };
  const bilinen = L.filter(r => Number.isInteger(r.harcama_kurus)).reduce((a, r) => a + r.harcama_kurus, 0);
  kutu.innerHTML = `<h4 style="margin:0 0 6px">${esc(ns.TS('izBas'))}</h4>
    ${L.length ? `<ol style="margin:0;padding-left:18px;display:grid;gap:4px;font-size:var(--t-3)">${L.map(r => `<li data-izsatir><b>${esc(r.baglanti)}</b> · <code>${esc(r.arac)}</code> · ${esc(D[r.durum] || r.durum)} · <span class="soluk">${esc(saat(r.tarih))}</span>${r.harcama_kurus != null ? ` · ${esc(para(r.harcama_kurus))}` : ''}${r.kaynak === 'ajan' ? ` <span class="soluk">(${esc(ns.TS('izAjan'))})</span>` : ''}</li>`).join('')}</ol>` : `<p class="soluk" style="margin:0;font-size:var(--t-3)">${esc(ns.TS('izYok'))}</p>`}
    ${bilinen ? `<p style="margin:6px 0 0;font-size:var(--t-3)">${esc(ns.TS('izToplam'))} ${esc(para(bilinen))}</p>` : ''}
    ${U.length ? `<div style="margin-top:8px;font-size:var(--t-3)"><b>${esc(ns.TS('izUretim'))}</b>${U.map(j => `<div data-uretim style="display:flex;gap:8px;align-items:center;margin-top:4px">${/\.(png|jpe?g|webp)$/i.test(j.dosya || '') ? `<img data-uretim-resim="${esc(j.id)}" alt="${esc(ns.TS('izDosya'))}" style="width:96px;height:96px;object-fit:cover;border-radius:8px" hidden>` : ''}<span>${esc(j.ad)} · ${esc(D[{ bitti: 'ok', hata: 'hata', calisiyor: 'bekliyor' }[j.durum]] || '')}${j.dosya ? ` · ${esc(ns.TS('izDosya'))}` : ''}</span></div>`).join('')}</div>` : ''}`;
  kutu.querySelectorAll('[data-uretim-resim]').forEach(async im => { try { const r = await (await fetch('/api/v2/producers/preview?id=' + encodeURIComponent(im.dataset.uretimResim))).json(); if (r.data && r.data.resim) { im.src = r.data.resim; im.hidden = false; } } catch (_) { /* the row still says the file is there */ } });
  kutu.hidden = false;
}
/* V4: this card's role and stage, and who does what on the whole job. All words come ready from the server
   (pano_core.hat.ekran); a job with no production line shows nothing. */
async function orkestraDoldur(d) {
  let k = null;
  try { const r = await fetch('/api/v2/card/bring?id=' + encodeURIComponent(d.id)); k = ((await r.json()) || {}).data; } catch (_) { return; }
  const kutu = $('#ayrinti [data-orkestra]'), O = k && k.work_rules && k.work_rules.orkestra;
  if (!kutu || AY !== d.id || !O) return;
  const dl = x => (x && (MASA.dil() === 'en' ? x.en : x.tr)) || '';
  kutu.innerHTML = `<div style="font-size:var(--t-3);padding:12px 24px;border-bottom:1px solid var(--cizgi-a)">
    <p style="margin:0" data-orkrol="${esc(O.rol_kod)}"><b>${esc(dl(O.rol))}</b> · <span data-orkasama>${esc(dl(O.satir))}: ${esc(dl(O.asama))}</span></p>
    <p class="soluk" style="margin:2px 0 0">${esc(dl(O.ne))}</p>
    ${(O.ekip || []).length > 1 ? `<details data-orkekip style="margin-top:6px"><summary class="soluk">${esc(dl(O.ekip_baslik))}</summary><ul style="margin:6px 0 0;padding-left:18px">${O.ekip.map(e => `<li data-orksatir="${esc(e.id)}"><b style="font-weight:600">${esc(dl(e.rol))}</b>: ${esc(e.baslik)} <span class="soluk">· ${esc(dl(e.durum))}${e.kisi ? ` · ${esc(dl(O.sen))}` : e.yapan ? ` · ${esc(e.yapan)}` : ''}</span></li>`).join('')}</ul></details>` : ''}</div>`;
  kutu.hidden = false;
}
/* Y1: the job's measured bar on the card; a delivered film stands beside it. All words come ready from the server
   (pano_core.ring.ekran). */
async function citaDoldur(d) {
  let k = null;
  try { const r = await fetch('/api/v2/card/bring?detail=full&id=' + encodeURIComponent(d.id)); k = ((await r.json()) || {}).data; } catch (_) { return; }
  const kutu = $('#ayrinti [data-citakutu]'), R = k && k.work_rules && k.work_rules.bar && k.work_rules.bar.ring;
  if (!kutu || AY !== d.id || !R || !R.goster) return;
  const dl = x => (x && (MASA.dil() === 'en' ? x.en : x.tr)) || '';
  const ikon = { icinde: '✓', disinda: '!', alt: '✕', bilgi: '·', olculmedi: '–' };
  const renk = { icinde: 'var(--vurgu-yazi)', disinda: 'var(--sari, #c9a227)', alt: 'var(--kir)' };
  const Te = (R.teslim || [])[(R.teslim || []).length - 1];
  const satir = s => { const x = Te && Te.satirlar.find(y => y.kod === s.kod);
    return `<tr data-citasatir="${esc(s.kod)}" ${x ? `data-citadurum="${esc(x.durum)}"` : ''} title="${esc(dl(s.nedir))}"><td style="padding:3px 10px 3px 0">${esc(dl(s.ad))}</td><td style="padding:3px 10px 3px 0">${esc(dl(s.cita))}</td>${x ? `<td style="padding:3px 0;color:${renk[x.durum] || 'inherit'}"><span aria-hidden="true">${ikon[x.durum] || ''}</span> ${esc(dl(x.deger))}</td>` : (Te ? '<td></td>' : '')}</tr>`; };
  const kisi = Te ? Te.satirlar.filter(x => x.durum !== 'bilgi') : [];
  const olcumler = (R.satirlar || []).length ? `<details data-citaolcum style="margin-top:8px"><summary class="soluk">${esc(T('ck_olcumler'))}</summary><div style="overflow-x:auto;margin-top:6px"><table style="border-collapse:collapse;width:100%"><thead><tr class="soluk" style="text-align:left"><th style="font-weight:500;padding:0 10px 3px 0">${esc(dl(R.sutun.olcu))}</th><th style="font-weight:500;padding:0 10px 3px 0">${esc(dl(R.sutun.cita))}</th>${Te ? `<th style="font-weight:500;padding:0 0 3px">${esc(dl(R.sutun.teslim))}</th>` : ''}</tr></thead><tbody>${R.satirlar.map(satir).join('')}</tbody></table></div>
    <p class="soluk" data-citanot style="margin:8px 0 0">${esc(dl(R.olcum_not))}</p>
    ${(R.gozle || []).length ? `<ul class="soluk" data-citagozle style="margin:8px 0 0;padding-left:18px">${R.gozle.map(g => `<li title="${esc(dl(g.neden))}">${esc(dl(g.ad))}: ${esc(dl(g.cita))}</li>`).join('')}</ul>` : ''}
    ${(R.ornekler || []).length ? `<p class="soluk" style="margin:8px 0 2px">${esc(dl(R.ornekler_baslik))}</p><ul style="margin:0;padding-left:18px">${R.ornekler.map(e => `<li data-citaornek>${e.link ? `<a href="${esc(e.link)}" target="_blank" rel="noopener">${esc(e.ad)}</a>` : esc(e.ad)}${e.yapan ? ` · ${esc(e.yapan)}` : ''}${e.tarih ? ` · ${esc(e.tarih)}` : ''}</li>`).join('')}</ul>` : ''}</details>` : '';
  kutu.innerHTML = `<div data-cita-kart="${esc(String(R.tur))}" data-citadolu="${R.dolu ? 1 : 0}" style="font-size:var(--t-3);padding:12px 24px;border-bottom:1px solid var(--cizgi-a)"><h4 style="margin:0 0 4px">${esc(dl(R.baslik))}</h4>
    ${Te ? `<p data-citaozet style="margin:0 0 6px;font-weight:600;overflow-wrap:anywhere">${esc(dl(Te.ozet))}</p>
    <ul data-citakisi style="margin:0;padding:0;list-style:none">${kisi.map(x => `<li data-citakisisatir="${esc(x.kod)}" style="padding:2px 0">${esc(T('ck_' + x.kod) === 'ck_' + x.kod ? dl(x.ad) : T('ck_' + x.kod))}: <b style="font-weight:600;color:${renk[x.durum] || 'inherit'}">${esc(dl(R.durum_ad[x.durum]))}</b></li>`).join('')}</ul>` : `<p class="soluk" style="margin:0">${esc(dl(R.alt))}</p>`}
    ${olcumler}</div>`;
  kutu.hidden = false;
}
async function teslimDoldur(d) {
  let k = null;
  try { const r = await fetch('/api/v2/card/bring?detail=full&id=' + encodeURIComponent(d.id)); k = ((await r.json()) || {}).data; } catch (_) { return; }
  const kutu = $('#ayrinti [data-teslim]'), t = k && k.delivery;
  if (kutu && AY === d.id && k && k.measure_state) return olcumDoldur(kutu, d, k);
  if (kutu && AY === d.id && k && k.pick && k.pick.secilen && k.status === 'bitti') { kutu.innerHTML = `<p data-secilen style="margin:0">${esc(ns.TS('pickDone'))} <b>${esc(String(k.pick.secilen.dosya).split('/').pop())}</b></p>${pickMedia(k, k.pick.tur, k.pick.secilen.dosya)}`; kutu.hidden = false; return; }
  if (kutu && AY === d.id && k && k.owner === 'sahip' && k.guide && ['hazir', 'calisiyor', 'review_pending'].includes(k.status)) return rehberDoldur(kutu, d, k.guide, k);
  if (!kutu || AY !== d.id || !t || !['kabul_bekliyor', 'review_pending', 'bitti'].includes(k.status)) return;
  /* the panel opened from an older canvas read ("working" on a delivered card): the card's own word decides, the canvas reads again */
  if (d.kart_durum !== k.status) { d.kart_durum = k.status; d.durum = k.status === 'bitti' ? 'bitti' : 'bekliyor'; const y = $('#ayrinti .ay-durum'); if (y) { y.dataset.d = d.durum; y.textContent = ns.DURUM[d.durum]; } ns.durumAl(ns.PID(), true); }
  const ev = k.evidence || [], eksik = t.eksik || [], bitti = k.status === 'bitti';
  /* one counter for the person (31 Oct jury: "2/2" beside "8/9"): the card's items plus what the desk measured on the last film */
  const sayac = () => {
    const sat = (((((k.work_rules || {}).bar || {}).ring || {}).teslim || []).slice(-1)[0] || {}).satirlar || [];
    const olc = sat.filter(x => ['icinde', 'disinda', 'alt'].includes(x.durum));
    const kirmizi = (t.kontrol || []).filter(c => !c.ring_olcum).reduce((n, c) => n + (c.kirmizi || 0), 0);  // a film's reds are its rows already
    const tam = (k.criteria || []).length - eksik.length - (t.karsilanmayan || []).length + olc.filter(x => x.durum === 'icinde').length, top = (k.criteria || []).length + olc.length + kirmizi;
    return ns.TS('tekSayac', tam, top) + (bitti || eksik.length || bekle ? '' : ', ' + ns.TS('karariBekliyor'));
  };
  const en = MASA.dil() === 'en', dl = x => (x && (en ? x.en : x.tr)) || '';
  const hk = t.hakem || [], rv = k.review || {};
  const lookCheck = t.look_check || t['gorsel_kapi'] || [];
  /* K4: the server's one accept rule. The person is no reviewer: they see where the check stands, try again or write why */
  const bekle = !bitti && !!rv.bekliyor, kapali = !bitti && !!rv.kabul_kapali;
  const reviewHtml = rv.satir || rv.birlestirme ? `<div data-bagimsiz="${esc(String(rv.durum || ''))}" class="uyari" style="margin:0 0 8px">${rv.yapilamadi ? `<div data-yapilamadi><b>${esc(dl(rv.yapilamadi))}</b></div>` : ''}${rv.satir ? `<div data-hakemsatir>${esc(dl(rv.satir))}</div>` : ''}${rv.birlestirme ? `<div data-birlesme>${esc(dl(rv.birlestirme))}</div>` : ''}
    ${!bitti && rv.tekrar ? `<div style="margin-top:6px"><button type="button" class="dug2" data-hakemtekrar>${esc(dl(rv.tekrar))}</button></div>` : ''}</div>` : '';
  const lookHtml = lookCheck.length ? `<div data-gorselkapi style="margin:0 0 8px;font-size:var(--t-3)"><b>${esc(ns.TS('lookCheckTitle'))}</b>${lookCheck.map(i => `<div data-gmadde="${esc(i.kod)}" data-durum="${esc(i.durum)}">${i.durum === 'kirmizi' ? '✕' : i.durum === 'temiz' ? '✓' : '·'} ${esc(MASA.dil() === 'en' ? i.en : i.tr)}</div>`).join('')}</div>` : '';
  const dzUrl = v => '/api/v2/file?k=projeler&p=' + encodeURIComponent(((ns.PROJE() || {}).klasor || ns.PID()) + '/' + v);  // the folder the desk wrote to
  /* one verdict, one look: the badge reads the same sonuc as the report (teslim_dene._kapat / rapor_yaz) */
  const rozet = (r, n) => `<span class="dn-rozet" data-rozet="${r === 'gecti' ? 'hazir' : r === 'kaldi' ? 'kirmizi' : r === 'yapilamadi' || (r === 'eksik' && !n) ? 'gri' : 'sari'}">${r === 'gecti' ? '✓' : r === 'kaldi' ? '✕' : '!'} ${esc(ns.TS('dnRozet', r, n))}</span>`;
  const kare = v => `<button type="button" class="dn-kare" aria-label="${esc(ns.TS('dnBuyut') + ': ' + ns.TS('kanitAd', v))}"><img data-buyut src="${dzUrl(v)}" alt="${esc(ns.TS('kanitAd', v))}" loading="lazy"><span>${esc(ns.TS('kanitAd', v))}</span></button>`;
  const onde = v => /(masaustu|telefon)\.png$/.test(v) ? 0 : 1; // desktop and phone first, side by side
  const kontrolHtml = (t.kontrol || []).length || hk.length ? `<section data-kontrol class="dn"><h5>${esc(ns.TS('kontrolBas'))}</h5>
    ${(t.kontrol || []).map(c => { const n = (c.maddeler || []).length, r = c.sonuc || (c.durum === 'yapilamadi' ? 'yapilamadi' : c.kirmizi ? 'kaldi' : n ? 'uyarili' : 'gecti');
      const pngs = (c.kanitlar || []).filter(v => /\.png$/i.test(v)).sort((x, y) => onde(x) - onde(y)).slice(0, 8);
      return `<div data-kdosya="${esc(c.dosya)}" class="dn-dosya"><div class="dn-bas">${rozet(r, n)}<code>${esc(c.dosya)}</code>${c.durum === 'yapilamadi' ? `<span class="soluk" data-kyapilamadi>${esc(dl(c.neden))}</span>` : `<span class="soluk">${esc(ns.TS('kontrolOlcu', c.sure, c.boyut, c.lufs))}</span>`}</div>
      ${pngs.length ? `<div data-kkanit class="dn-kareler">${pngs.map(kare).join('')}</div>` : ''}
      ${(c.komutlar || []).length ? `<div class="soluk" data-kkomut>${esc(ns.TS('denemeKomut'))} <code>${c.komutlar.map(esc).join(' · ')}</code></div>` : ''}
      ${n ? `<ul class="dn-maddeler">${c.maddeler.map(i => `<li data-kmadde="${esc(i.kod)}" data-seviye="${esc(i.seviye)}"><span class="dn-ikon" aria-hidden="true">${i.seviye === 'kirmizi' ? '✕' : '!'}</span><span class="dn-sorun">${esc(en ? i.en : i.tr)}</span>${dl(i.duzelt) ? `<span class="dn-duzelt"><b>${esc(ns.TS('dnNasil'))}</b> ${esc(dl(i.duzelt))}</span>` : ''}</li>`).join('')}</ul>` : c.durum === 'olculdu' ? `<div class="soluk">${esc(ns.TS('kontrolTemiz'))}</div>` : ''}</div>`; }).join('')}
    ${hk.map(h => `<div data-hakem="${esc(h.karar)}" style="margin-top:4px">${esc(ns.TS('hakemNot'))} <b>${esc(h.kim_ad || h.kim)}</b>: ${esc(h.karar === 'gecti' ? ns.TS('hakemGecti') : ns.TS('hakemKaldi'))}${h.yeni_oturum ? ` <span class="soluk" data-hakemyeni>(${esc(dl(rv.yeni_oturum))})</span>` : ''}${h.not && h.not !== '-' ? ` · ${esc(h.not)}` : ''}
      ${(h.kanit || []).length ? `<ul data-hakemkanit style="margin:4px 0 0;padding-left:18px">${h.kanit.map(x => `<li data-hakemolcut="${esc(x.criterion_id)}" data-sonuc="${esc(x.sonuc)}">${x.sonuc === 'OK' ? '✓' : '✕'} ${esc(x.olcut)}<div class="soluk" style="overflow-wrap:anywhere">${esc(dl(rv.dosya_ad))}: <a href="${dzUrl(x.dosya)}" target="_blank" rel="noopener">${esc(ns.TS('kanitAd', x.dosya))}</a>${x.gorulen ? ` · ${esc(x.gorulen)}` : ''}</div></li>`).join('')}</ul>` : ''}</div>`).join('')}
    ${t.gecis ? `<div data-gecis style="margin-top:4px">${esc(ns.TS('gecisGerekce'))} ${esc(t.gecis.gerekce)}</div>` : ''}</section>` : '';
  /* d3 + d14 "Teslimi dene": the desk opens and uses the delivery (watch: the same window on screen); a reference
     example puts the output beside it with a difference list, at most 3 rounds */
  const dn = k.check_report || null, ct = dn && dn.cita;
  const dnN = dn ? (dn.kirmizi || 0) + (dn.sari || 0) : 0;
  const ikiKare = (v, a) => `<button type="button" class="dn-kare" aria-label="${esc(ns.TS('dnBuyut') + ': ' + ns.TS(a))}"><img data-buyut src="${dzUrl(v)}" alt="${esc(ns.TS(a))}" loading="lazy"><span>${esc(ns.TS(a))}</span></button>`;
  const denemeHtml = `<section data-deneme class="dn dn-deneme"><div class="dn-bas dn-ust">${dn ? rozet(dn.sonuc, dnN) : ''}<div><h5>${esc(ns.TS('denemeBas'))}</h5>
    ${dn ? `<span class="soluk" data-deneme-sonuc="${esc(dn.sonuc)}">${esc(String(dn.kanit))} ${esc(ns.TS('dnKanit'))} · <a href="${dzUrl(dn.rapor)}" target="_blank" rel="noopener">${esc(ns.TS('denemeRapor'))}</a></span>` : `<span class="soluk">${esc(ns.TS('denemeYok'))}</span>`}</div></div>
    ${ct ? `<div data-cita="${esc(String(ct.tur))}" class="dn-cita"><div class="soluk">${esc(ns.TS('citaTur', ct.tur, ct.en_cok, ct.fark, ct.yazan))}${ct.bitti ? ` <b>${esc(ns.TS('citaBitti'))}</b>` : ''}</div>
      ${ct.bizim && ct.ornek_gorsel ? `<div class="dn-iki">${ikiKare(ct.bizim, 'citaBizim')}${ikiKare(ct.ornek_gorsel, 'citaOrnek')}</div>`
        : ct.yan_yana ? `<div class="dn-iki dn-tek">${ikiKare(ct.yan_yana, 'citaYanYana')}</div>` : ''}
      ${(ct.farklar || []).length ? `<ol class="dn-maddeler dn-farklar">${ct.farklar.map(f => `<li data-citafark data-seviye="fark"><span class="dn-ikon" aria-hidden="true">≠</span><span class="dn-sorun">${esc(en && f.fark_en ? f.fark_en : f.fark)}</span>${f.duzelt ? `<span class="dn-duzelt"><b>${esc(ns.TS('dnNasil'))}</b> ${esc(f.duzelt)}</span>` : ''}</li>`).join('')}</ol>` : ''}</div>` : ''}
    ${bitti ? '' : `<div class="dn-form">
      <input id="dnCita" maxlength="300" aria-label="${esc(ns.TS('citaYer'))}" placeholder="${esc(ns.TS('citaYer'))}" value="${esc((ct && ct.ornek) || '')}">
      <select id="dnOzen" aria-label="${esc(ns.TS('ozenAd'))}" title="${esc(ns.TS('ozenAciklama'))}">${['hizli', 'dengeli', 'en_iyisi'].map(o => `<option value="${o}" ${o === ((k.ozen || {}).level || 'dengeli') ? 'selected' : ''}>${esc(ns.TS('ozen_' + o))}</option>`).join('')}</select>
      <label><input type="checkbox" id="dnIzle"> ${esc(ns.TS('denemeIzle'))}</label>
      <button type="button" class="dug2 dn-dene" data-dndene>${esc(ns.TS('denemeDugme'))}</button></div>`}</section>`;
  /* U2 "Fix by showing": the delivered pictures and videos; a click marks the spot (time, point, screenshot) */
  const gorsel = [...new Set(ev.filter(x => ['file', 'frame', 'screenshot'].includes(x.type)).map(x => String(x.value)))]
    .filter(v => /\.(png|jpe?g|webp|mp4|webm|mov)$/i.test(v) && !/^(https?:|\/|\.\.)/.test(v))
    .filter(v => !(k.preview_stale && /(^|\/)onizleme\.mp4$/.test(v))).slice(0, 4); // a stale cut is not shown
  const dzHtml = bitti || !gorsel.length ? '' : `<div data-dz style="margin:0 0 10px;font-size:var(--t-3)"><b>${esc(ns.TS('dzBas'))}</b> <span class="soluk">${esc(ns.TS('dzAlt'))}</span>
    <div style="display:flex;flex-wrap:wrap;gap:var(--b-2, 8px);margin-top:6px">${gorsel.map(v => /\.(mp4|webm|mov)$/i.test(v)
      ? `<video data-dzhedef="${esc(v)}" src="${dzUrl(v)}" controls muted preload="metadata" style="width:320px;max-width:100%;cursor:crosshair"></video>`
      : `<img data-dzhedef="${esc(v)}" src="${dzUrl(v)}" alt="${esc(v)}" style="width:160px;max-width:100%;cursor:crosshair">`).join('')}</div>
    <div data-dzform hidden style="margin-top:8px"><div data-dzyer class="soluk" style="margin-bottom:4px"></div>
      ${(k.shots || []).length ? `<select id="dzPlan" aria-label="${esc(ns.TS('dzCekim'))}" style="width:100%;margin-bottom:6px"></select>` : ''}
      <input id="dzOge" maxlength="80" aria-label="${esc(ns.TS('dzOge'))}" placeholder="${esc(ns.TS('dzOge'))}" style="width:100%;margin-bottom:6px">
      <textarea id="dzNot" rows="2" maxlength="500" aria-label="${esc(ns.TS('dzNot'))}" placeholder="${esc(ns.TS('dzNot'))}" style="width:100%;margin-bottom:6px"></textarea>
      <button type="button" class="dug2 on" data-dzgonder>${esc(ns.TS('dzGonder'))}</button></div></div>`;
  let dz = null;
  const deger = x => /^https?:\/\//.test(String(x.value)) ? `<a href="${esc(x.value)}" target="_blank" rel="noopener">${esc(kisalt(x.value, 70))}</a>` : esc(kisalt(x.value, 240));
  kutu.innerHTML = `${window.studyo && window.studyo.hasOutput(k) ? `<button type="button" class="dug kucuk" data-studio-open="${esc(d.id)}" style="margin:0 0 8px">${esc(MASA.T('st_open'))}</button>` : ''}${bitti ? '' : `<p data-teslimne style="margin:0 0 6px;font-weight:600">${esc(ns.TS('deliveryWhatNext'))}</p>`}<h4 style="margin:0 0 6px">${bitti ? 'Teslim · kabul edildi' : ns.TS("teslimSeninKararin")}</h4>
    ${t.ozet ? `<p style="margin:0 0 8px">${t.ajan_ad ? `<b data-ozetkim>${esc(t.ajan_ad)}</b>: ` : ''}<span data-ozet>${esc(t.ozet)}</span> <span class="soluk" data-ozetsay>${esc(sayac())}</span></p>` : ''}
    ${k.usage && k.usage.source === 'unknown' ? `<p class="soluk" style="margin:0 0 8px;font-size:var(--t-3)" data-isjeton="yok">${esc(ns.TS('isJetonYok'))}</p>` : k.usage && k.usage.tokens != null ? `<p class="soluk" style="margin:0 0 8px;font-size:var(--t-3)" data-isjeton title="${esc((ns.TS('isJetonKaynak') || {})[k.usage.source] || '')}">${esc(ns.TS('isJeton', Number(k.usage.tokens).toLocaleString(MASA.dil() === 'en' ? 'en-GB' : 'tr-TR'), k.usage.share_of_plan))}</p>` : ''}
    ${t.yazi_kontrol ? `<p class="soluk" style="margin:0 0 8px;font-size:var(--t-3)" data-yazikontrol="${esc(String(t.yazi_kontrol.puan))}" title="${esc((t.yazi_kontrol.ornek || []).join(' · '))}">${esc(ns.TS('yaziKontrol', t.yazi_kontrol.puan, t.yazi_kontrol.bulgu))} ${t.yazi_kontrol.neden ? `<b>${esc(ns.TS('yaziNeden'))}:</b> <span data-yazineden>${esc(t.yazi_kontrol.neden)}</span>` : esc(ns.TS('yaziNedenYok'))}</p>` : ''}
    ${reviewHtml}${lookHtml}${kontrolHtml}${denemeHtml}${dzHtml}
    <ul style="margin:0;padding-left:18px;display:grid;gap:6px">${(k.criteria || []).map(o => { const e = ev.filter(x => x.criterion_id === o.id);
      return `<li data-olcut="${esc(o.id)}" data-sonucvar="${e.length ? 1 : 0}"><b>${!e.length || e.some(x => x.state === 'not_met') ? '✗' : e.every(x => x.state === 'not_applicable') ? '–' : '✓'}</b> ${esc(o.metin)}${e.map(x => `<div class="soluk" style="font-size:var(--t-3);overflow-wrap:anywhere"${x.state && x.state !== 'met' ? ` data-kanitdurum="${esc(x.state)}"` : ''}>${x.state === 'not_met' ? esc(ns.TS('olcutKarsilanmadi')) + ' ' : x.state === 'not_applicable' ? esc(ns.TS('olcutUygulanmaz')) + ' ' : ''}${deger(x)}${x.kopya && x.kopya.from ? `<div data-kopya>${esc(ns.TS('copyArrived', x.kopya.from))}</div>` : ''}</div>`).join('')}</li>`; }).join('')}</ul>
    ${extraNoteHtml(k)}${folderHtml(k)}
    ${bitti ? '' : `${eksik.length ? `<div class="uyari" role="alert" data-eksik style="margin-top:8px">${eksik.length} ${ns.TS("olcutunSonucuYokBu")}</div>` : ''}
    <div class="dugmeler" style="margin:10px 0 0;gap:8px"><button type="button" class="dug2 on" ${bekle ? '' : 'data-kabulhazir style="background:var(--murekkep);color:var(--murekkep-ustu);border-color:var(--murekkep)"'} data-tkabul ${bekle && !kapali ? 'data-bekle' : ''} ${eksik.length || kapali ? 'disabled' : ''}>${kapali ? esc(ns.TS('kontrolBekliyor')) : bekle ? esc(ns.TS('yineDeKabul')) : 'Kabul et'}</button><button type="button" class="dug2" data-tduzelt>${ns.TS("duzelt")}</button></div>
    <div data-tgerekce hidden style="margin-top:8px">${rv.gerekce ? `<p class="soluk" data-hakemgerekce style="margin:0 0 6px">${esc(dl(rv.gerekce))}</p>` : ''}<textarea id="tGerekce" rows="2" aria-label="${esc(ns.TS('kontrolGerekce'))}" placeholder="${esc(ns.TS('kontrolGerekce'))}" style="width:100%;margin-bottom:6px"></textarea><button type="button" class="dug2" data-tgecis>${esc(ns.TS('gerekceyleKabul'))}</button></div>
    <div data-tnot hidden style="margin-top:8px"><textarea id="tNot" rows="2" aria-label="${ns.TS("neDuzelmeli")}" placeholder="${ns.TS("neDuzelmeliAjanBunu")}" style="width:100%;margin-bottom:6px"></textarea><button type="button" class="dug2" data-tgonder>${ns.TS("ajanaGeriGonder")}</button></div>`}`;
  kutu.hidden = false;
  if (kapali) { // the note lands by itself: the card turns when the reviewer has written it
    const izle = async () => {
      if (AY !== d.id || !kutu.isConnected) return;
      let v = null;
      try { const r = await fetch('/api/v2/card/bring?detail=full&id=' + encodeURIComponent(d.id)); v = ((await r.json()) || {}).data; } catch (_) { /* tried again below */ }
      if (v && v.review && !v.review.kabul_kapali) return ayrintiTazele();
      setTimeout(izle, 4000);
    };
    setTimeout(izle, 4000);
  }
  kutu.addEventListener('click', async e => {
    const kb = e.target.closest('.dn-kare'); // the house enlarger (cekirdek.js [data-buyut]) opens on the picture; a key on the frame too
    if (kb) { if (!e.target.closest('img')) kb.querySelector('img').click(); return; }
    const hedef = e.target.closest('[data-dzhedef]');
    if (hedef) {
      const r = hedef.getBoundingClientRect(), x = (e.clientX - r.left) / (r.width || 1), y = (e.clientY - r.top) / (r.height || 1);
      const vid = hedef.tagName === 'VIDEO'; if (vid && y > 0.85) return; // the player's own controls
      if (vid) hedef.pause();
      const w = hedef.videoWidth || hedef.naturalWidth || 1, h = hedef.videoHeight || hedef.naturalHeight || 1;
      let kare = null;
      try { // the frame as the person saw it, with their spot circled (Scrawl's idea; our code)
        const c = document.createElement('canvas'), s = Math.min(1, 960 / w), g = c.getContext('2d');
        c.width = Math.max(1, Math.round(w * s)); c.height = Math.max(1, Math.round(h * s));
        g.drawImage(hedef, 0, 0, c.width, c.height);
        g.strokeStyle = 'red'; g.lineWidth = Math.max(2, c.width / 160);
        g.beginPath(); g.arc(x * c.width, y * c.height, Math.max(6, c.width / 24), 0, 2 * Math.PI); g.stroke();
        kare = c.toDataURL('image/png');
      } catch (_) { kare = null; }
      dz = { dosya: hedef.dataset.dzhedef, zaman: vid ? Math.round(hedef.currentTime * 1000) / 1000 : null,
        nokta: { x: Math.min(1, Math.max(0, +x.toFixed(3))), y: Math.min(1, Math.max(0, +y.toFixed(3))) }, kare };
      const f = kutu.querySelector('[data-dzform]'); f.hidden = false;
      f.querySelector('[data-dzyer]').textContent = ns.TS('dzYer', dz.dosya, dz.zaman);
      const sec = $('#dzPlan'); // the shot: a shot's own frame names it; only the preview maps a second to it; else ask
      if (sec) { const kendi = (k.shots || []).find(s => s.frame === dz.dosya), onz = /(^|\/)onizleme\.mp4$/.test(dz.dosya);
        sec.innerHTML = (onz ? `<option value="">${esc(ns.TS('dzOtomatik'))}</option>` : kendi ? '' : `<option value="" disabled>${esc(ns.TS('dzCekimSec'))}</option>`)
          + (k.shots || []).map(s => `<option value="${esc(s.id)}">${esc(ns.TS('dzCekimAd', s.id, s.no))}</option>`).join('');
        sec.value = kendi ? kendi.id : ''; }
      return $('#dzNot').focus();
    }
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.dzgonder != null) {
      const not = ($('#dzNot').value || '').trim(); if (!dz) return; if (not.length < 3) return toast(ns.TS('dzKisa'));
      const sec = $('#dzPlan'), plan = sec ? sec.value : '';
      if (sec && !plan && !/(^|\/)onizleme\.mp4$/.test(dz.dosya)) return toast(ns.TS('dzCekimSec'));
      b.disabled = true;
      const j = await ns.istek('/api/v2/card/fix', { work_id: d.id, not, oge: ($('#dzOge').value || '').trim(), ...dz, ...(plan ? { plan } : {}) });
      if (j && j.ok !== false && !(j._kod >= 400)) { const v = j.data || {}; toast(ns.TS('dzGitti', v.plan, (v.locked || []).length)); await ns.durumAl(ns.PID(), true); ayrintiTazele(); } else b.disabled = false;
      return;
    }
    if (b.dataset.dndene != null) {
      const cita = ($('#dnCita').value || '').trim(); b.disabled = true; toast(ns.TS('denemeSuruyor'));
      const j = await ns.istek('/api/v2/card/delivery-check', { work_id: d.id, watch: !!$('#dnIzle').checked, ozen: $('#dnOzen').value, ...(cita ? { reference: cita } : {}), reason: 'person: check the delivery' });
      if (j && j.ok !== false && !(j._kod >= 400)) { toast(ns.TS('denemeBitti', (j.data || {}).result)); ayrintiTazele(); } else b.disabled = false;
      return;
    }
    if (b.dataset.hakemtekrar != null) {
      b.disabled = true;
      const j = await ns.istek('/api/v2/yurutucu/review', { work_id: d.id });
      const soz = ((j || {}).data || {}).words;  // Y4: the try always says what it came to
      if (soz) toast(MASA.dil() === 'en' ? soz.en : soz.tr);
      if (j && j.ok !== false && !(j._kod >= 400)) ayrintiTazele(); else b.disabled = false;
      return;
    }
    if (b.dataset.tduzelt != null) { kutu.querySelector('[data-tnot]').hidden = false; return $('#tNot').focus(); }
    if (b.dataset.bekle != null) { kutu.querySelector('[data-tgerekce]').hidden = false; return $('#tGerekce').focus(); }
    const gecis = b.dataset.tgecis != null, gerekce = gecis ? ($('#tGerekce').value || '').trim() : '';
    if (gecis && gerekce.length < 5) return toast(ns.TS('gerekceKisa'));
    const geri = b.dataset.tgonder != null; if (!geri && !gecis && b.dataset.tkabul == null) return;
    const not = geri ? ($('#tNot').value || '').trim() : ''; if (geri && !not) return toast(ns.TS("neDuzelmeliBirCumle"));
    b.disabled = true;
    const j = await ns.istek('/api/v2/card/accept', { work_id: d.id, karar: geri ? 'geri' : 'kabul', not, ...(gecis ? { gerekce } : {}) });
    if (j && j.ok !== false && !(j._kod >= 400)) { toast(geri ? ns.TS("duzeltmeAjanaGeriGitti") : 'Kabul edildi'); await ns.durumAl(ns.PID(), true); ayrintiTazele(); } else b.disabled = false;
  });
}
/* "I will do it" · the person's own work: the "How do I do this?" box (steps, what comes out) and I'm done closes it */
/* where this work's files go (28 Oct, Nosferatu: the frames sat in the project root, never picked up): one
   "Open folder" on the incoming folder and a plain line for files left outside it (listed only, never moved) */
function folderHtml(k) {
  const pf = k && k.project_folder; if (!pf || !pf.key) return '';
  const dis = pf.outside_incoming || [];
  return `<div data-tklasorkutu style="margin:8px 0 0;font-size:var(--t-3)"><button type="button" class="dug2" data-tklasor="${esc(pf.key + '/teslim/gelen')}">${esc(ns.TS('openFolder'))}</button>${dis.length ? `<p data-gelendisi class="soluk" style="margin:6px 0 0;overflow-wrap:anywhere">${esc(ns.TS('outsideIncoming', dis.join(', ')))}</p>` : ''}</div>`;
}
/* dated notes the agent added to a delivery waiting for acceptance (delivery_note_add): appended, never rewritten */
function extraNoteHtml(k) {
  const L = (k && k.delivery_notes) || []; if (!L.length) return '';
  return `<div data-eknotlar style="margin-top:8px;font-size:var(--t-3)"><b>${esc(ns.TS('extraNoteHead'))}</b>${L.map(n => `<div data-eknot style="margin-top:4px"><span class="soluk">${esc(String(n.tarih || '').slice(0, 16).replace('T', ' '))} · ${esc(n.ad || n.kim || '')}</span> ${esc(n.metin || '')}</div>`).join('')}</div>`;
}
document.addEventListener('click', async e => {
  const b = e.target.closest('#ayrinti [data-tklasor]'); if (!b) return;
  const j = await ns.istek('/api/v2/klasor-ac', { k: 'projeler', p: b.dataset.tklasor });
  if (!j || j.ok === false || j._kod >= 400) toast(ns.TS('folderOpenFailed'));
});
/* a "did it work" card: Studio's own form, or a plain word about when it opens; it never has a Bitirdim to fail */
function olcumDoldur(kutu, d, k) {
  const son = (k.measure || {}).sonuc;
  kutu.innerHTML = k.status === 'bitti' && son ? window.studyo.resultClosed(son) : window.studyo.resultCard(k.measure_state);
  kutu.hidden = false;
  const form = kutu.querySelector('[data-sonuc-form]'); if (!form) return;
  form.addEventListener('submit', async e => { e.preventDefault();
    const v = await window.studyo.saveResult(ns.istek, form, ns.PID(), { work_id: d.id });
    if (v) { toast(ns.TS("bittiIsKapandi")); await ns.durumAl(ns.PID(), true); ayrintiTazele(); } });
}
/* what the earlier cards made, on the card that asks to pick: through the guarded file route, as Studio reads it */
function pickMedia(k, tur, rel) {
  const u = '/api/v2/file?k=projeler&p=' + encodeURIComponent(((k.project_folder || {}).key || ns.PID()) + '/' + rel);
  return tur === 'ses' ? `<audio data-secim-ses src="${u}" controls preload="metadata" style="width:100%;margin-top:4px"></audio>` : `<img data-buyut src="${u}" alt="${esc(rel)}" loading="lazy" style="width:160px;max-width:100%;margin-top:4px">`;
}
function pickHtml(k) {
  const P = k.pick; if (!P) return '';
  if (!P.dosyalar.length) return `<p data-secim-yok class="uyari" style="margin:0">${esc(ns.TS('pickNone', P.tur))}</p>`;
  return `<div data-secim="${esc(P.tur)}" role="radiogroup" aria-label="${esc(ns.TS('pickHead', P.tur))}" style="margin:10px 0 0;display:grid;gap:10px"><b>${esc(ns.TS('pickHead', P.tur))}</b>
    ${P.dosyalar.map(f => `<div data-secenek="${esc(f.rel)}"><label style="display:flex;gap:6px;align-items:center;overflow-wrap:anywhere"><input type="radio" name="tSecim" value="${esc(f.rel)}" style="width:auto;flex:none"> ${esc(f.ad)}</label>${pickMedia(k, P.tur, f.rel)}</div>`).join('')}
    <textarea id="tSecimNot" rows="2" maxlength="500" aria-label="${esc(ns.TS('pickNote'))}" placeholder="${esc(ns.TS('pickNote'))}" style="width:100%"></textarea></div>`;
}
function rehberDoldur(kutu, d, g, k) {
  const bos = k.pick && !k.pick.dosyalar.length;  // nothing was made: the steps that say "listen" would be untrue
  kutu.innerHTML = `<h4 style="margin:0 0 6px">${ns.TS("nasilYaparim")}</h4>
    ${bos ? '' : `<ol data-rehber style="margin:0;padding-left:20px;display:grid;gap:4px">${(g.nasil || []).map(x => `<li>${esc(x)}</li>`).join('')}</ol>`}${pickHtml(k)}
    ${g.cikti ? `<p class="soluk" style="margin:8px 0 0;font-size:var(--t-3)">${ns.TS("neCikacak")} ${esc(g.cikti)}</p>` : ''}
    <div class="dugmeler" style="margin:10px 0 0"><button type="button" class="dug2 on" data-tbitir>Bitirdim</button></div>${folderHtml(k)}`;
  kutu.hidden = false;
  kutu.querySelector('[data-tbitir]').addEventListener('click', async e => { const b = e.currentTarget;
    const pick = kutu.querySelector('[name="tSecim"]:checked');
    if (k.pick && k.pick.dosyalar.length && !pick) return toast(ns.TS('pickNeed'));
    b.disabled = true;
    const j = await ns.istek('/api/v2/card/accept', { work_id: d.id, karar: 'kabul', ...(pick ? { secim: pick.value, not: ($('#tSecimNot').value || '').trim() } : {}) });
    if (j && j.ok !== false && !(j._kod >= 400)) { toast(ns.TS("bittiIsKapandi")); await ns.durumAl(ns.PID(), true); ayrintiTazele(); } else b.disabled = false; });
}
function ayrintiTazele() { if (AY && dug(AY)) ayrintiAc(AY, { koru: true }); else ayrintiKapat(); }
function ayrintiAc(id, o = {}) {
  const d = dug(id); if (!d || d.tur === 'not') return;
  ns.menuKapat(); // and the panel closes any menu
  const eski = $('#ayrinti'), odak = eski && document.activeElement && eski.contains(document.activeElement) ? document.activeElement.id : null; if (eski) eski.remove();
  AY = id; const sh = ns.sahipOf(d), aj = ns.ajanOf(d), kil = ns.kilitli(d), once = gelen(d.id).map(dug).filter(Boolean), ks = ns.kayOf(d), bos = Object.keys(KAYNAK).filter(k => !(d.kay || []).includes(k));
  const sende = d.durum !== 'bitti' && d.durum !== 'atlandi' && (d.durum === 'devralindi' || d.durum === 'bekliyor' || d.tur === 'karar');
  const ciktiT = typeof d.kanit === 'string' ? d.kanit : '';
  const secenek = (d.secenekler || d.secim || []);
  const p = document.createElement('section'); p.className = 'ayrinti'; p.id = 'ayrinti'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'İş ayrıntısı: ' + d.baslik);
  /* Tur 23 (yonler/a-detay.png, owner finding 14): two columns. Left: what to do, done when, built on, what gets delivered.
     Right: who does it, approval, step, history. Footer: skip on the left, the one action on the right. Whole texts, no cutting. */
  const TSa = k => ns.TS(k), turAd = d.tur === 'is' ? T('tv_tur_is') : ((ns.TURLER || {})[d.tur] || {}).ad || '';
  const girdi = `${once.map(x => `<button type="button" class="ay-kay" data-aygit="${esc(x.id)}">${ik(IK.devral, 13)}<span>${esc(x.baslik)}</span><span class="say">${x.durum === 'bitti' ? '✓' : ns.DURUM[x.durum] || ''}</span></button>`).join('')}
    ${ks.map(k => { const x = ns.kayBul(k); return x.link && !x.rapor ? `<a class="ay-kay" href="${esc(x.link)}" target="_blank" rel="noopener">${ik(IK.bag, 13)}<span>${esc(x.ad)}</span></a>` : `<button type="button" class="ay-kay" data-aykay="${esc(k)}" title="${esc(x.tur)}">${ik(IK.kaynak, 13)}<span>${esc(x.ad)}</span><span class="say">${esc(x.tur)}</span></button>`; }).join('')}
    ${!once.length && !ks.length ? `<p class="soluk">${d.asama > 0 && ns.ODA.pid !== 'taslak' ? TSa("buIsBirOnceki") : TSa("henuzGirdiYok")}</p>` : ''}
    ${kil ? '' : `<button type="button" class="ay-kay ekle" id="ayKaynakEkle" aria-expanded="${!!o.kaynak}">${ik(IK.arti, 13)}<span>Kaynak ekle</span></button>
    <div class="kay-sec" id="ayKaySec" ${o.kaynak ? '' : 'hidden'}>${bos.length ? `<select id="ayKaySel" aria-label="${TSa("projeAlanindanKaynak")}"><option value="">${TSa("projeAlanindanSec")}</option>${bos.map(k => `<option value="${esc(k)}">${esc(KAYNAK[k].tur)} · ${esc(kisalt(KAYNAK[k].ad, 46))}</option>`).join('')}</select>` : ''}
     <div class="iki-sat"><input id="ayKayUrl" type="url" placeholder="${TSa("yaDaBaglantiYapistir")}" aria-label="${TSa("kaynakBaglantisi")}"><button type="button" class="dug ikinci" id="ayKayUrlEkle">Ekle</button></div></div>`}`;
  const cikti = `${ciktiT ? `<div class="ay-kay cikti">${ik(IK.kaynak, 13)}<span>${esc(ciktiT)}</span>${d.sabit ? '<span class="say">sabit</span>' : ''}</div>` : d.durum === 'bitti' ? `<div class="ay-kay cikti">${ik(IK.kaynak, 13)}<span>Bitti${ks.length ? ` · ${ks.length} kaynak` : ''}</span></div>` : ''}
    ${kil ? '' : `<input id="aySonuc" placeholder="${TSa("sonucBaglantiYaDa")}" value="" aria-label="${TSa("sonucEkle")}">`}
    <p class="soluk">${d.sabit ? TSa("sonucSabitSonrakiIsler2") : aj && d.durum !== 'bitti' ? TSa("bitinceSeninOnayinaDuser") : d.durum === 'bitti' ? TSa("bittiYenidenAcabilirsin") : 'Bitince sonucu buraya yaz.'}</p>`;
  const kim = `${insanlar().length > 1 ? `<label class="ay-satir"><span class="gizli-baslik">${esc(T('gc_kimin'))}</span><i class="nokta-i" aria-hidden="true"></i><select id="aySahip" ${kil || d.kart ? 'disabled' : ''}>${insanlar().map(u => `<option value="${esc(u.id)}" ${u.id === sh.id ? 'selected' : ''}>${esc(u.ad)}</option>`).join('')}</select></label>`
      : `<div class="ay-satir" data-test="kart-kisi"><i class="nokta-i" aria-hidden="true"></i><b>${esc(sh.ad)}</b></div>`}
    ${aj ? `<div class="ay-satir"><i class="kare-i" aria-hidden="true"></i><b>${esc(TSa("ayAjan"))} · ${esc(aj.ad)}</b></div>` : ''}
    ${ajanlar().length ? `<label class="ay-satir"><span>${TSa("yardimci")}</span><select id="ayYard" ${kil || d.kart ? 'disabled' : ''}><option value="">${TSa("yokAjanIstegeBagli")}</option>${ajanlar().map(u => `<option value="${esc(u.id)}" ${aj && u.id === aj.id ? 'selected' : ''}>${esc(u.ad)}</option>`).join('')}</select></label>` : ''}
    ${aj ? ns.modelSat(d) : ''}`;
  const karar = d.tur === 'karar' && sende && secenek.length && !kil;
  p.innerHTML = `<header><div class="ay-bas"><div class="ay-ust"><i class="${aj ? 'kare-i' : 'nokta-i'}" aria-hidden="true"></i><span>${esc(turAd)} · ${esc(ASAMA[d.asama] || '')}</span><b class="ay-durum" data-d="${esc(d.durum || '')}">${esc(ns.DURUM[d.durum] || '')}</b>${d.kart ? '<span>· iş motorunun kartı</span>' : ''}</div><input id="ayBas" value="${esc(d.baslik)}" aria-label="Başlık" ${kil || d.kart ? 'disabled' : ''}></div><button type="button" class="x" id="ayKapat" aria-label="Kapat">${ik(IK.kapat, 16)}</button></header>
  ${d.ajan_bekliyor ? `<div class="uyari" role="alert" data-test="ajan-bekliyor">${esc(window.ajanBekCumle(d.ajan_bekliyor))} ${d.ajan_bekliyor.kod === 'izin' ? '' : `<a class="metin-dug" href="#baglantilar/ajanlar">${esc(TSa("ajanBekSec"))}</a>`}</div>` : ''}
  ${d.bag_uyari ? `<div class="uyari" role="alert" data-test="bag-uyari">${esc(TSa("zincirGeriUyari", d.bag_uyari.baslik))}</div>` : ''}
  ${d.kanitsiz && d.durum !== 'bitti' ? `<div class="uyari" role="alert" data-test="kanitsiz">${esc(TSa("kanitsizTeslim") + ' ' + d.kanitsiz.join(' · '))}</div>` : ''}
  ${d.kart ? '<div class="ay-teslim" data-orkestra hidden></div><div class="ay-teslim" data-teslim hidden></div><div class="ay-teslim" data-skillbox hidden></div><div class="ay-teslim" data-citakutu hidden></div><div class="ay-teslim" data-sozlesme hidden></div><div class="ay-teslim" data-iz hidden></div>' : ''}
  <div class="ay-iki">
   <div class="ay-ana">
    <label class="ay-alan"><span class="ay-ad">${esc(TSa("ayNe"))}</span><textarea id="ayNot" rows="3" placeholder="Ne yapılacak? Kısa ve açık yaz." ${kil ? 'disabled' : ''}>${esc(d.not || '')}</textarea></label>
    <label class="ay-alan"><span class="ay-ad">${esc(TSa("bittiSayilirEger"))}</span><input id="ayOlcut" value="${esc(d.olcut || '')}" placeholder="Kabul ölçütü" ${kil ? 'disabled' : ''}></label>
    <div class="ay-cift">
     <div class="ay-girdi"><h4 class="ay-ad">${esc(TSa("ayDayanir"))}</h4>${girdi}</div>
     <div class="ay-cikti"><h4 class="ay-ad">${esc(TSa("ayTeslim"))}</h4>${cikti}</div>
    </div>
   </div>
   <aside class="ay-yan">
    <div class="ay-blok"><h4 class="ay-ad">${esc(TSa("ayKim"))}</h4>${kim}</div>
    <div class="ay-blok"><h4 class="ay-ad">${esc(TSa("ayOnayKim"))}</h4><div class="ay-satir"><i class="nokta-i" aria-hidden="true"></i><b>${esc(sh.ad)}${aj ? ', ' + esc(TSa("ayBitince")) : ''}</b></div>${d.tur === 'butce' ? `<p class="soluk ay-onay">${TSa("onayKapisiAjanBuyuk")}</p>` : ''}</div>
    <div class="ay-blok"><h4 class="ay-ad">${esc(TSa("ayAsama"))}</h4><b>${esc(ASAMA[d.asama] || '')}</b></div>
    <div class="ay-blok ay-gecmis"><button type="button" class="metin-dug" id="ayGecmis">${esc(T('gc_bas'))}</button><button type="button" class="metin-dug" id="ayTum" title="${TSa("yanPaneldeButunAlanlar")}">${TSa("tumAlanlar")}</button></div>
   </aside>
  </div>
  <footer class="ay-alt">${!kil && !d.kart && d.durum !== 'bitti' ? `<button type="button" class="metin-dug" id="ayAtla">${d.durum === 'atlandi' ? TSa("atlamayiGeriAl") : TSa("atlaAkisSursun")}</button>` : '<span></span>'}
   <div class="ay-dug son">${kil ? '' : karar ? secenek.slice(0, 4).map((c, i) => `<button type="button" class="dug${i ? ' ikinci' : ''}" data-aysec="${esc(c)}">${esc(c)}</button>`).join('')
      : d.durum === 'bitti' ? (d.kart ? '' : `<button type="button" class="dug ikinci" id="ayAc">${TSa("yenidenAc")}</button>`)
      : d.kart ? '' : `${d.tur !== 'karar' && (sende || d.durum === 'calisiyor') ? `<button type="button" class="dug ikinci" id="ayGeri">Geri ver</button>` : ''}<button type="button" class="dug" id="ayOnay">Onayla</button>`}</div>
  </footer>`;
  KOK.querySelector('.tv-oda').appendChild(p);
  const $p = s => p.querySelector(s), on = (s, ev, f) => { const e = $p(s); if (e) e.addEventListener(ev, f); };
  on('#ayKapat', 'click', ayrintiKapat);
  if (d.kart) { orkestraDoldur(d); teslimDoldur(d); citaDoldur(d); sozlesmeDoldur(d); izDoldur(d); window.skillCardFill(d.id, $('#ayrinti [data-skillbox]')); }
  p.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); ayrintiKapat(); } });
  on('#ayBas', 'change', e => { d.baslik = e.target.value.trim() || d.baslik; d.yazan = 'insan'; ciz(); });
  on('#ayNot', 'change', e => { d.not = e.target.value; ciz(); });
  on('#ayOlcut', 'change', e => { d.olcut = e.target.value.trim(); ciz(); });
  on('#ayGecmis', 'click', () => ns.gunlukAc(d));
  on('#aySahip', 'change', e => { if (ns.ajanOf(d)) d.sahip = e.target.value; else { d.yapan = e.target.value; d.sahip = e.target.value; } ciz(); ayrintiTazele(); });
  on('#ayYard', 'change', e => { const sh2 = ns.sahipOf(d).id; if (e.target.value) { d.sahip = sh2; d.yapan = e.target.value; } else { d.yapan = sh2; d.sahip = sh2; } ciz(); ayrintiTazele(); });
  on('#ayMal', 'change', e => { d.maliyet = Math.max(0, parseFloat(e.target.value) || 0); ciz(); ayrintiTazele(); });
  on('#ayKaynakEkle', 'click', () => { const k = $p('#ayKaySec'); k.hidden = !k.hidden; $p('#ayKaynakEkle').setAttribute('aria-expanded', !k.hidden); if (!k.hidden) ($p('#ayKaySel') || $p('#ayKayUrl')).focus(); });
  on('#ayKaySel', 'change', e => { const k = e.target.value; if (!k) return; d.kay = [...new Set([...(d.kay || []), k])]; toast(`Kaynak eklendi: ${KAYNAK[k].ad}`); ciz(); ayrintiTazele(); });
  const urlEkle = () => { const v = $p('#ayKayUrl').value.trim(); if (!/^https?:\/\/\S+$/.test(v)) return toast(ns.TS("baglantiHttpsIleBaslamali")); d.kay = [...new Set([...(d.kay || []), v])]; toast('Kaynak eklendi'); ciz(); ayrintiTazele(); };
  on('#ayKayUrlEkle', 'click', urlEkle); on('#ayKayUrl', 'keydown', e => { if (e.key === 'Enter') urlEkle(); });
  on('#aySonuc', 'keydown', e => { if (e.key === 'Enter' && e.target.value.trim()) { d.kanit = e.target.value.trim().slice(0, 2000); toast(ns.TS("sonucEklendi")); ciz(); ayrintiTazele(); } });
  on('#ayAtla', 'click', () => menuEylem('atla', d) || ayrintiTazele());
  on('#ayTum', 'click', () => { panelAc(true); V.secili = d.id; V.kaynak = null; ciz(); });
  on('#ayOnay', 'click', () => { const v = ($p('#aySonuc') || {}).value; if (v && v.trim()) d.kanit = v.trim().slice(0, 2000); else if (!d.kanit && ns.kayOf(d).length) d.kanit = true;
    d.durum = 'bitti'; ns.V.yeniMuhur = d.id; ns.kuralCalistir(d, 'bitti'); toast(d.kanit ? `Onaylandı, kaynaklı: '${kisalt(d.baslik, 30)}'` : `Onaylandı: '${kisalt(d.baslik, 30)}' · kaynak eklemedin`); ciz(); ayrintiTazele(); });
  on('#ayGeri', 'click', () => { d.durum = ns.ajanOf(d) ? 'calisiyor' : 'sirada'; toast(ns.ajanOf(d) ? ns.TS("geriVerildiYardimciSurduruyo") : ns.TS("geriVerildiSirada")); ciz(); ayrintiTazele(); });
  on('#ayAc', 'click', () => { d.durum = 'sirada'; toast(ns.TS("yenidenAcildi")); ciz(); ayrintiTazele(); });
  p.querySelectorAll('[data-aysec]').forEach(b => b.addEventListener('click', async () => { const c = b.dataset.aysec;
    if (d.adim && d.secenekler) { const j = await ns.istek('/api/adim', { id: ns.PID(), adim: d.adim, cevap: c }); if (j && j.ok !== false) { toast(`Karar verildi: ${c}`); await ns.durumAl(ns.PID(), true); ayrintiTazele(); } return; }
    if (d.secim && ns.yerelKarar) { ns.yerelKarar(d, c); return ayrintiTazele(); } // "Try with two agents": the other try goes to the archive
    d.cevap = c; d.durum = 'bitti'; d.kanit = 'seçildi: ' + c; toast(`Karar verildi: ${c}`); ciz(); ayrintiTazele(); }));
  p.querySelectorAll('[data-aygit]').forEach(b => b.addEventListener('click', () => { V.secili = b.dataset.aygit; ciz(); ns.gorunurYap(dug(V.secili)); ayrintiAc(V.secili); }));
  p.querySelectorAll('[data-aykay]').forEach(b => b.addEventListener('click', () => { panelAc(true); V.kaynak = d.id; V.secili = d.id; ciz(); }));
  if (odak && $p('#' + odak)) $p('#' + odak).focus(); else if (!o.koru) (o.kaynak ? ($p('#ayKaySel') || $p('#ayKayUrl')) : $p('#ayKapat')).focus();
}

/* ================================================================ side panel and "Side by side" (option B's split: notebook beside the canvas) */
function panelAc(ac_) { V.panelAcik = !!ac_; yerel.koy('ellipix-tuval-panel', V.panelAcik ? '1' : '0'); /* remembered in this browser only */ const g = $('#govde'); g.classList.toggle('panel-acik', V.panelAcik); const b = $('#panelDug'); if (b) b.setAttribute('aria-pressed', V.panelAcik); requestAnimationFrame(() => { if (V.g === 'tuval') ns.sigdir(); }); }
function yanYana(ac_) { V.yanyana = !!ac_; yerel.koy('ellipix-yanyana-' + ns.PID(), V.yanyana ? '1' : '0'); ns.gorunumSec('tuval');
  const b = $('#yanDug'); if (b) b.setAttribute('aria-pressed', V.yanyana); }

/* ================================================================ after every draw: multi-select bar, template chip, Taslak hint, counters */
function cizSonra() {
  const kap = ns.kap; if (!kap) return;
  kap.querySelectorAll('.coklu-bar,.sablon-cip,.taslak-ipucu').forEach(x => x.remove());
  const say = $('#panelSay'); if (say) say.textContent = (V.oneriAcik ? ns.oneriler().length : 0) + (V.hayalet ? 1 : 0); // a waiting proposal counts: it is decided in this panel
  const yb = $('#yanDug'); if (yb) { yb.setAttribute('aria-pressed', !!V.yanyana); yb.classList.toggle('on', !!V.yanyana); }
  if (V.g !== 'tuval') return;
  const pid = ns.PID();
  const c = document.createElement('div'); c.className = 'sablon-cip';
  c.innerHTML = `${ik(IK.grup, 14)}<span>${pid === 'taslak' ? ns.TS("taslakSutunlari") : ns.TS("sablon")}: <b>${esc(S.sablon || (pid === 'taslak' ? ASAMA.length + ' sütun' : ns.TS("varsayilan")))}</b></span><span class="ayr"></span><button type="button" data-sutunduzenle="1">${ns.TS("sutunlariDuzenle")}</button>`;
  kap.appendChild(c);
  if (pid === 'taslak') { const t = document.createElement('div'); t.className = 'taslak-ipucu';
    t.innerHTML = `${ik(IK.kalem, 14)}<b>Taslak</b><span>: ${V.yanyana ? ns.TS("soldaCizSagdaIs") : ns.TS("isKartiEkleN")} ${ns.TS("hazirOlunca")}</span><button type="button" data-cevir="1">${ns.TS("projeyeCevir")}</button>`; kap.appendChild(t); }
  const n = V.coklu ? [...V.coklu].filter(dug).length : 0;
  if (n > 1) { const b = document.createElement('div'); b.className = 'coklu-bar'; b.setAttribute('role', 'toolbar'); b.setAttribute('aria-label', ns.TS("seciliIsler"));
    b.innerHTML = `<b>${n} ${ns.TS("is3")}</b><button type="button" data-cb="ata">${ik(IK.ata, 14)} ata</button><button type="button" data-cb="zincir">${ik(IK.bag, 14)} ${ns.TS("bagla")}</button><button type="button" data-cb="grupla">${ik(IK.grup, 14)} grupla</button><button type="button" data-cb="birak" title="${ns.TS("secimiBirakEsc")}" aria-label="${ns.TS("secimiBirak")}">×</button>`;
    b.addEventListener('click', e => { const x = e.target.closest('[data-cb]'); if (!x) return; const k = x.dataset.cb;
      if (k === 'ata') return ataMenu([...V.coklu], x.getBoundingClientRect()); if (k === 'birak') { V.coklu = null; return ciz(); } menuEylem(k, null); });
    kap.appendChild(b); }
  if (AY && !dug(AY)) ayrintiKapat();
}

/* ================================================================ keys (called from the room's key handler) and paste at the cursor */
let PANO = null;
function seciliIds() { return V.coklu && V.coklu.size ? [...V.coklu].filter(dug) : V.secili && dug(V.secili) ? [V.secili] : []; }
function imlecNokta() { if (V.imlec) return V.imlec; const r = ns.kap.getBoundingClientRect(); return ns.dunyaNokta(r.left + r.width / 2, r.top + r.height / 2); }
function notEkle() { const [wx, wy] = imlecNokta(); const y = ns.yeniDugum('not', { wx: wx - NW / 2, wy, sessiz: true }); toast(ns.TS("yapiskanNotEklendiCift")); setTimeout(() => yenidenAdlandir(y.id), 30); return y; }
function kisayol(e, k) {
  const ctrl = e.ctrlKey || e.metaKey;
  if (ctrl && k === 'g') { e.preventDefault(); grupla(seciliIds()); return true; }
  if (ctrl && k === 'a') { e.preventDefault(); V.coklu = new Set(S.dugumler.filter(d => !d._gizli).map(d => d.id)); V.secili = null; ciz(); toast(`${V.coklu.size} ${ns.TS("kartSecildi")}`); return true; }
  if (ctrl && k === 'c') { const L = seciliIds(); if (!L.length) return false; PANO = { kartlar: L.map(dug).map(d => JSON.parse(JSON.stringify(d))), metin: L.map(dug).map(d => d.baslik).join('\n') };
    try { navigator.clipboard.writeText(PANO.metin); } catch (_) {} toast(`${L.length} ${ns.TS("kartKopyalandiImlecinYerine")}`); return true; }
  if (ctrl && k === 'd') { const L = seciliIds(); if (!L.length) return false; e.preventDefault(); cogalt(L); return true; }
  if (ctrl) return false;
  if (k === 's' && e.shiftKey) { e.preventDefault(); notEkle(); return true; }
  if (e.key === 'F2') { if (!V.secili) return false; e.preventDefault(); yenidenAdlandir(V.secili); return true; }
  if (k === 'p' && !e.shiftKey && V.secili && dug(V.secili)) { sabitle(dug(V.secili)); return true; }
  if (e.key === 'Enter' && V.secili && dug(V.secili) && !e.target.closest('button')) { e.preventDefault(); ayrintiAc(V.secili); return true; }
  return false;
}
function yapistir(kartlar, metin) {
  const [wx, wy] = imlecNokta(); let L;
  if (kartlar) { const x0 = Math.min(...kartlar.map(d => d.x ?? 0)), y0 = Math.min(...kartlar.map(d => d.y ?? 0)), ids = {};
    L = kartlar.map(d => { const c = JSON.parse(JSON.stringify(d)); ['adim', 'kart', '_y', 'kart_durum', 'secenekler'].forEach(k => delete c[k]); c.id = 'n' + (S.sayac++); ids[d.id] = c.id;
      const x = wx + ((d.x ?? 0) - x0), y = wy + ((d.y ?? 0) - y0), as = asamaBul(x + NW / 2); return Object.assign(c, { asama: as, asama_kaynak: 'kisi', ox: Math.max(8, x - ns.LX[as]), oy: Math.max(64, y), durum: d.tur === 'not' ? d.durum : 'sirada', kanit: false, sabit: false }); });
    S.dugumler.push(...L); kartlar.forEach(a => giden(a.id).forEach(b => { if (ids[b]) baglaDene(ids[a.id], ids[b]); })); }
  else { const satir = metin.split(/\r?\n/).map(t => t.trim()).filter(Boolean).slice(0, 20); if (!satir.length) return;
    L = satir.map((t, i) => { const as = asamaBul(wx + NW / 2); const v = ns.tipVeri('is'); return Object.assign({ id: 'n' + (S.sayac++), asama: as, asama_kaynak: 'kisi', ox: Math.max(8, wx - ns.LX[as]), oy: Math.max(64, wy + i * (NH + 22)) }, v, { baslik: t.slice(0, 300), yapan: ns.benUye().id }); });
    S.dugumler.push(...L); }
  V.coklu = L.length > 1 ? new Set(L.map(d => d.id)) : null; V.secili = L.length === 1 ? L[0].id : null; toast(`${L.length} ${ns.TS("kartImlecinYerineYapistirild")}`); ciz();
}
const asamaBul = cx => { for (let i = ASAMA.length - 1; i >= 0; i--) if (cx >= ns.LX[i]) return i; return 0; };
document.addEventListener('paste', e => {
  if (!ODA.acik || V.g !== 'tuval' || KOK.hidden) return; const t = e.target; if (t && t.closest && t.closest('input,textarea,[contenteditable="true"],#cizim,.ayrinti')) return;
  const metin = (e.clipboardData && e.clipboardData.getData('text/plain')) || '';
  if (PANO && metin === PANO.metin) { e.preventDefault(); return yapistir(PANO.kartlar); }
  if (metin.startsWith('{"type":"excalidraw/clipboard"')) { e.preventDefault(); let els = []; try { els = JSON.parse(metin).elements || []; } catch (_) { /* broken copy: falls to the toast below */ } return ns.cizimdenIs(els); }
  if (metin.trim() && !/^(graph|flowchart)\s/i.test(metin.trim())) { e.preventDefault(); yapistir(null, metin); }
});
// the Taslak opens with the notebook beside the canvas (#298: plan first, then turn it into work)
addEventListener('hashchange', () => { if (!ODA.acik) kapatPen(); });
const yanIlk = pid => { const s = yerel.al('ellipix-yanyana-' + pid); return s == null ? pid === 'taslak' : s === '1'; };
let sonPid = null;
const izle = () => { const pid = ns.PID(); if (pid && pid !== sonPid) { if (sonPid === null) V.panelAcik = yerel.al('ellipix-tuval-panel') === '1'; sonPid = pid; ayrintiKapat(); V.coklu = null; V.yanyana = yanIlk(pid) && innerWidth >= 1000; if (V.g === 'tuval') ns.gorunumSec('tuval'); } };
const cs0 = cizSonra;

return { sekmeCiz, sagMenu, ataMenu, ayrintiAc, ayrintiKapat, yenidenAdlandir, grupAdlandir, kisayol, cizSonra: () => { izle(); cs0(); }, sutunAc, sablonAc, eskiAc, panelAc, yanYanaAc: yanYana, notEkle, yapistir };
});
