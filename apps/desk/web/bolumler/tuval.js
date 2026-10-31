/* Ellipix · CANVAS: a project's full-screen work room (n8n-style canvas).
   Entry: a project's "Open in canvas" ([data-tuval-ac="<id>"] anywhere, or #tuval/<id>); the rail's Canvas item opens the last
   project. While the room is open the desk's side menu becomes a thin icon strip and the room takes the whole screen.
   Views: Canvas · Drawing · Board · Kanban · List · Calendar, one data set (the project's steps + the canvas layer kept by
   pano_core/tuval.py: stage, position, links, doers, notes, drawing, board). Every change is saved to the project.
   Files: this one = room, data, canvas core; bolumler/{asistan,kanban,takvim,cizim,tahta}.js register with TUVAL_MODUL;
   tuval.css = the room's look (scoped to #tvk); vendor/excalidraw = Excalidraw 0.17.6 + React, loaded only for Drawing.
   Rule: the assistant and the canvas's own suggestions only propose (dashed "ghost"); a person applies. */
sozlukEkle({
en:{ b_tuval:'Canvas', n_tuval:'<b>Plan the work as a flow.</b>', tv_geri:'Back to the project', tv_ornek:'Sample work flow', tv_yuk:'Opening the canvas…', tv_yok:'This project could not be opened.', tv_seninki:'The latest version is open. Ctrl+Z brings yours back.', tv_tur_is:'Work', tv_sen:'You' },
tr:{ b_tuval:'Tuval', n_tuval:'<b>İşi akış olarak planla.</b>', tv_geri:'Projeye dön', tv_ornek:'Örnek iş akışı', tv_yuk:'Tuval açılıyor…', tv_yok:'Bu proje açılamadı.', tv_seninki:'Son hal açıldı. Seninki Ctrl+Z ile geri gelir.', tv_tur_is:'İş', tv_sen:'Sen' }
});
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
(() => {
"use strict";
// the desk's own globals, seen from here (inside the room "V", "S", "$" mean the canvas's)
const MASA = { veri: () => V, git: (b, a) => git(b, a), bolumler: () => gorunenBolumler(), T: (k, ...x) => T(k, ...x),
  alt: () => alt, tema: () => document.documentElement.dataset.tema === 'gunduz' ? 'gunduz' : 'gece',
  surumler: () => { try { return surumler(); } catch (_) { return (V && V._surumler) || {}; } },
  surumKoy: x => { if (V) V._surumler = window.surumBirlestir ? window.surumBirlestir(V._surumler, x) : { ...(V._surumler || {}), ...x }; },
  dil: () => (typeof A !== 'undefined' && A.dil) || 'tr',
  ad: () => AD(), ek: (ad, tur) => ek(ad, tur), // the desk's agent name and Turkish suffix helper (one rule for every screen)
  md: t => md(t), ara: () => { try { return aramaHavuzu(); } catch (_) { return []; } }, kucult: t => kucult(t),
  ac: x => { if (x.rapor) window.raporSecili = x.rapor; if (x.kd) window.kdSecili = x.kd; if (x.sef) return cekmeceAc(); if (x.git) return git(x.git, x.altgit); if (x.link) open(x.link, '_blank', 'noopener'); } };
// the room's words (wording round): bolumler/tuval-sozluk.js, loaded before this file; TS("key") in the desk's language
const SOZ = () => (typeof YEREL !== 'undefined' && YEREL['tuval-sozluk']) || {};
const TS = (k, ...x) => { const y = SOZ(), v = (y[MASA.dil()] || {})[k] ?? (y.tr || {})[k] ?? k; return typeof v === 'function' ? v(...x) : v; };
const ODA = { acik: false, pid: null, kuruldu: false };
let KOK = null, CEKIRDEK = null;
const MODULLER = ['asistan', 'kanban', 'takvim', 'cizim', 'cizim-anla', 'tahta', 'tuval-kart', 'tuval-yeni']; // canvas card: tabs, card menu, detail panel, columns, templates (#298-#301)
const betik = s => new Promise((ok, no) => { const e = document.createElement('script'); e.src = s; e.async = false; e.onload = ok; e.onerror = no; document.head.appendChild(e); });
const hazir = (async () => {
  const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/v2/tuval.css' + (window.vSurum ? vSurum() : '');
  const css = new Promise(r => { l.onload = r; l.onerror = r; }); document.head.appendChild(l);
  // Tur 23: the tokens file stays last, so the room reads the same sizes and colours as every other screen
  const k = document.createElement('link'); k.rel = 'stylesheet'; k.href = '/v2/kabuk.css' + (window.vSurum ? vSurum() : ''); document.head.appendChild(k);
  const o = document.createElement('link'); o.rel = 'stylesheet'; o.href = '/v2/olcu.css' + (window.vSurum ? vSurum() : ''); document.head.appendChild(o);
  await Promise.all(MODULLER.map(m => betik('/v2/bolumler/' + m + '.js' + (window.vSurum ? vSurum() : '')))); await css;
})();
const sonProje = () => { try { return localStorage.getItem('ellipix-tuval-son') || ''; } catch (_) { return ''; } };
function hedefProje(){
  const a = (MASA.alt() || {}).tuval, L = (MASA.veri() || {}).projeler || [];
  const serbest = x => x === 'ornek' || x === 'taslak';
  if (serbest(a) || L.some(p => p.id === a)) return a;
  const s = sonProje(); if (serbest(s) || L.some(p => p.id === s)) return s;
  const ilk = L.find(p => !['arsiv', 'tuttu', 'tutmadi'].includes(p.durum) && (p.adimlar || []).length);
  return ilk ? ilk.id : 'taslak'; // #298: no project = the Taslak, never an empty page
}
BOLUM.tuval = {
  ciz(){ return `<div id="tv-yer" class="tv-yer"><p class="bos">${MASA.T('tv_yuk')}</p></div>`; },
  async sonra(){ await hazir; odaAc(hedefProje()); }
};
// "Open in canvas" from anywhere (project cards, project page): <button data-tuval-ac="p-id">
document.addEventListener('click', e => { const b = e.target.closest('[data-tuval-ac]'); if (!b) return; e.preventDefault(); MASA.git('tuval', b.dataset.tuvalAc); }, true);
// leaving the section (the desk drew another one into #icerik) closes the room
new MutationObserver(() => { if (ODA.acik && !document.getElementById('tv-yer')) odaKapat(); }).observe(document.getElementById('icerik') || document.body, { childList: true });

const IKON = { bugun: 'M12 4v2M12 18v2M4 12h2M18 12h2M6.3 6.3l1.4 1.4M16.3 16.3l1.4 1.4M6.3 17.7l1.4-1.4M16.3 7.7l1.4-1.4M12 8a4 4 0 100 8 4 4 0 000-8z',
  projeler: 'M4 6h6l2 2h8v10H4z', tuval: 'M5 7h5v4H5zM14 13h5v4h-5zM10 9h2v6h2', radar: 'M12 12l6-6M12 3a9 9 0 109 9M12 7a5 5 0 105 5',
  bilgi: 'M5 5h6a2 2 0 012 2v12a2 2 0 00-2-2H5zM19 5h-6a2 2 0 00-2 2v12a2 2 0 012-2h6z', icerik: 'M4 6h16v12H4zM10 9l5 3-5 3z',
  kontrol: 'M4 18a8 8 0 1116 0M12 18l4-6', lonca: 'M12 4v16M5 8h14M7 8l-3 6h6zM17 8l-3 6h6z', ses: 'M5 10v4h3l4 4V6L8 10zM16 9a4 4 0 010 6',
  belgeler: 'M7 3h7l4 4v14H7zM14 3v4h4', kurulum: 'M14 6a4 4 0 00-5 5l-5 5 3 3 5-5a4 4 0 005-5l-2 2-3-3z', yonetim: 'M9 11a3 3 0 100-6 3 3 0 000 6zM3 19a6 6 0 0112 0M17 11a3 3 0 100-6M21 19a6 6 0 00-4-5.6',
  arsiv: 'M4 5h16v4H4zM6 9v10h12V9M10 13h4' };
function seritCiz(){
  // simple desk (#280): the strip shows the same five main items as the menu, each with its icon; a section without an
  // icon or a name is never drawn (the old list showed "b_lonca" and three blank squares)
  const IK = { ...IKON, ...(window.MENU_IKON || {}) };
  const L = ['bugun', 'calisma', 'radar', 'arsiv', 'ayarlar'].filter(b => BOLUM[b] && IK[b] && MASA.T('b_' + b) !== 'b_' + b);
  const ik = b => `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${IK[b]}"/></svg>`;
  KOK.querySelector('.tv-serit').innerHTML = `<button type="button" class="tv-logo" data-tvgeri title="${esc(MASA.T('tv_geri'))}" aria-label="${esc(MASA.T('tv_geri'))}"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 3l9 18h3L5 3z" fill="#FF4655"/><path d="M13 3l9 0-6 12h-3l4-8h-6z" fill="currentColor"/></svg></button>
    <button type="button" class="tv-geri" data-tvgeri title="${esc(MASA.T('tv_geri'))}" aria-label="${esc(MASA.T('tv_geri'))}">←</button>
    ${L.map(b => `<button type="button" data-tvb="${b}" title="${esc(MASA.T('b_' + b))}" aria-label="${esc(MASA.T('b_' + b))}">${ik(b)}</button>`).join('')}`;
}
// view tab icons (the approved mock-up's set): one stroke style, 14 px
const gik = d => `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
const GIK = { tuval: gik('M4 6h5v4H4zM15 14h5v4h-5zM9 8h3v8h3'), cizim: gik('M4 20l4-1 11-11-3-3L5 16z'), pano: gik('M4 5h16v11H4zM8 20h8M12 16v4'),
  kanban: gik('M4 4h4v16H4zM10 4h4v10h-4zM16 4h4v13h-4z'), liste: gik('M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01'), takvim: gik('M4 6h16v14H4zM4 10h16M8 3v4M16 3v4'),
  yan: gik('M4 5h16v14H4zM12 5v14') };
function odaKur(){
  KOK = document.createElement('div'); KOK.id = 'tvk'; KOK.setAttribute('role', 'region'); KOK.setAttribute('aria-label', 'Tuval');
  KOK.innerHTML = `<nav class="tv-serit" aria-label="Bölümler"></nav><div class="tv-oda"><nav class="tv-sekmeler" id="tvSekmeler" aria-label="Açık sekmeler"></nav><header class="ust sayfa-bas">
  <div class="tv-baslik"><h1 class="proje-h1"><button class="proje" id="projeSec" type="button" aria-haspopup="listbox" title="Başka bir projenin tuvaline geç"><span class="p-ik" id="projeIk" aria-hidden="true"></span><b id="projeAd">—</b><small id="kayitDurum"><i></i><span>kaydedildi</span></small></button></h1><p class="tv-ozet" id="tvOzet"></p></div>
  <div class="gorunum" role="group" aria-label="Görünüm">
    <span class="seg" role="tablist" aria-label="Görünüm"><button data-g="tuval" class="on" aria-label="Tuval">${GIK.tuval}<span class="g-ad">Tuval</span></button><button data-g="liste" aria-label="Liste">${GIK.liste}<span class="g-ad">Liste</span></button><button data-g="takvim" aria-label="Takvim">${GIK.takvim}<span class="g-ad">Takvim</span></button><button data-g="kanban" aria-label="Kanban">${GIK.kanban}<span class="g-ad">Kanban</span></button></span>
    <span class="ayir" aria-hidden="true"></span><span class="g-grup" role="group" aria-label="Çiz"><button data-g="cizim" aria-label="Çizim">${GIK.cizim}<span class="g-ad">Çizim</span></button><button data-g="pano" aria-label="Tahta">${GIK.pano}<span class="g-ad">Tahta</span></button></span><span class="ayir" aria-hidden="true"></span><button type="button" id="yanDug" class="yan-dug" aria-pressed="false" aria-label="Çizimle yan yana" title="Çizim ve tuval yan yana">${GIK.yan}</button>
  </div>
  <span class="bosluk"></span>
  <button class="dug2 tam-dug" id="odakDug" title="Tam ekran: yalnız tuval kalır (F) · Esc ile çık" aria-keyshortcuts="F"><span aria-hidden="true">⛶</span> <span class="tam-yazi">Tam ekran</span> <kbd>F</kbd></button>
  <button class="dug2" id="canliDug" aria-expanded="false" aria-controls="canliBilgi" aria-describedby="canliBilgi"><span class="kisiler" id="kisiler"></span><span class="yazi" id="canliYazi">Canlı</span></button><div class="canli-bilgi" id="canliBilgi" role="tooltip" hidden></div>
  <details class="ust-daha" id="ustDaha"><summary title="Proje alanı, kritik yol, ajanlar, gece" aria-label="Daha fazla seçenek">⋯</summary><div class="ust-daha-ic">
  <button class="dug2" id="alanDug" title="Bu işle ilgili her şey: raporlar, kaynaklar, notlar, proje notu">Proje alanı · 0</button>
  <label class="bakan" title="Ekip olunca: kimin gözünden bakıyorsun"><span class="etiket" style="margin-right:6px">Bakan</span><select id="bakan"></select></label>
  <button class="dug2 on" id="oneriDug" title="Tuvalin önerilerini göster ya da gizle">Tuval düşünüyor <span class="say" id="oneriSay">0</span></button>
  <button class="dug2 yol-dug" id="yolDug" title="Teslime giden en uzun yolu vurgula">Kritik yol</button>
  <button class="dug2" id="ajanDug" title="Ajanlar ve modeller: ekle, test et, varsayılanlar">⚙ Ajanlar</button>
  <button class="dug2" id="temaDug" aria-pressed="false" title="Gündüz ya da gece (tercihin hatırlanır)">◑ Gece</button>
  <button class="dug2" id="yeniGorDug" type="button" aria-pressed="false"></button>
  </div></details>
  <button class="dug2" id="panelDug" type="button" aria-pressed="false" aria-controls="tvPanel" title="Tuval asistanı, tuvalin önerileri ve seçili işin bütün alanları" aria-label="Öneriler"><span class="yazi">Öneriler</span> <span class="oneri-say" id="panelSay">0</span></button>
  <button class="dug2 metin2" id="tvPaylas" type="button">Paylaş</button><button class="dug2" id="tvAsistan" type="button" aria-controls="cekmece" aria-label="Asistan">✦ <span class="yazi">Asistan</span></button>
  <button class="dug2 ana-dug" id="projeCevir" type="button" hidden title="Bu taslağı bir projeye çevir: şablon seç, kartlar ve çizim yeni projeye taşınır">Projeye çevir</button>
</header>
<div class="tv-iskelet" id="tvIskelet"></div>
<main class="govde" id="govde">
  <section id="tuvalKap" aria-label="İş akışı tuvali">
    <div id="dunya"><svg id="kenarlar"></svg></div><div class="serit-bas" id="seritBas"></div>
    <div class="yakin-ipucu" role="toolbar" aria-label="Tuval araçları">
      <span class="tg" role="group" aria-labelledby="tgGor"><span class="tg-ad" id="tgGor">${TS("tgYakinlik")}</span><button id="uzakDug" aria-label="Uzaklaştır">−</button><span class="yuzde mono" id="yuzde">100%</span><button id="yakinDug" aria-label="Yakınlaştır">+</button><button class="genis" id="sigdir">Sığdır</button></span>
      <span class="tg" role="group" aria-labelledby="tgDuz"><span class="tg-ad" id="tgDuz">${TS("tgDuzen")}</span><button class="genis" id="duzenle" title="Kartları aşamalarına göre yeniden dizer">Otomatik diz</button></span>
      <span class="tg" role="group" aria-labelledby="tgIs"><span class="tg-ad" id="tgIs">İşler</span><button class="genis" id="ekleDug" title="İş ya da uygulama ekle">+ Ekle</button><button class="genis" id="gunlukDug" title="Bu projede ne oldu: adımlar, kararlar, ajan çalışmaları">Günlük</button><button class="genis gd-dug" id="gosterDug" aria-pressed="false" title="${TS("gdIpucu")}">${TS("gdDug")}</button></span>
    </div>
    <div class="palet sag-serit" id="palet" aria-label="Palet: tuvale sürükle ya da tıkla"><button class="igne" id="igneDug" title="Paleti açık sabitle" aria-label="Paleti sabitle" aria-pressed="false">📌</button><div id="paletOge"></div><div class="ayrac"></div>
      <div class="pal-bas">Tuval</div><div class="palet-alt"><button id="geriDug" title="Geri al (Ctrl+Z)" aria-label="Geri al"><span class="ikon" aria-hidden="true">↶</span><span class="ad">Geri al</span></button><button id="ileriDug" title="Yinele (Ctrl+Y)" aria-label="Yinele"><span class="ikon" aria-hidden="true">↷</span><span class="ad">Yinele</span></button><button id="haritaDug" title="Mini harita (M)" aria-label="Harita"><span class="ikon" aria-hidden="true">▣</span><span class="ad">Harita</span></button><button id="kisaDug" title="Kısayollar (?)" aria-label="Kısayollar"><span class="ikon" aria-hidden="true">?</span><span class="ad">Kısayollar</span></button></div></div>
    <div class="harita" id="harita" hidden title="Mini harita: tıkla, oraya git"><svg id="haritaSvg" aria-hidden="true"></svg></div>
    <div class="ekip" id="ekip" aria-label="Ekip: rozeti bir işin üstüne sürükle"><span class="etiket">Sürükle, ata</span></div>
  </section>
  <section id="cizim" aria-label="Çizim alanı">
    <div class="cz-bar"><span class="etiket">Çizim · Excalidraw (MIT)</span>
      <button class="dug2 ana" id="czIs" title="${TS("caDugmeIpucu")}">${TS("caBaslik")}</button>
      <button class="dug2" id="czDok" title="Tuvaldeki işleri ve bağlantıları çizime çevir">Tuvali çizime dök</button>
      <button class="dug2" id="czNot" title="Sarı yapışkan not: iş sayılmaz, asistan bağlam olarak okur">+ Yapışkan not</button>
      <button class="dug2" id="czOrnek">Örnek çizim</button><button class="dug2" id="czTablo" title="3 sütunlu tablo şablonu">▦ Tablo</button><button class="dug2" id="czYazi" aria-pressed="false" title="Kalemle dokununca yazı kutusu açılır; cihazının el yazısı tanıması metne çevirir">✍ Yazı</button><button class="dug2" id="czOku" title="Seçili el yazısını yerel model okur, mor hayalet metin olarak gelir">✍→Aa</button>
      <button class="dug2" id="czSekil" aria-pressed="true" title="${TS("sekilDuzeltIpucu")}">${TS("sekilDuzeltAcik")}</button>
      <span class="bosluk"></span>
      <button class="dug2" id="czDavet" title="Çizime ekip arkadaşı çağır">Davet et</button></div>
    <div id="czDavetKut"></div>
    <div id="czAlan"></div>
  </section>
  <section id="pano" aria-label="Sonsuz tahta"></section>
  <section id="kanban" aria-label="Kanban görünümü"></section>
  <section id="liste" aria-label="Liste görünümü"></section>
  <section id="takvim" aria-label="Takvim görünümü"></section>
  <aside class="panel" id="tvPanel"><div class="blok devir" id="devir" hidden></div>
    <div class="blok soyle" id="soyleBlok"><span class="etiket">Tuval asistanı</span><h2>Kim yardım etsin?</h2>
      <div class="asistan-sec" id="asistanSec" role="radiogroup" aria-label="Asistan seç"></div>
      <div id="baglamYer"></div><div class="sohbet" id="sohbet"></div>
      <form id="soyleForm"><input id="soyleGir" placeholder="Örn: Reels kapağını ajan yapsın, ben onaylayayım" aria-label="Tuval asistanına yaz"><button type="submit">Öner</button></form>
      <div id="soyleSonuc"></div><details class="ornek-kut" id="ornekKut" open><summary class="etiket">Örnek cümleler</summary><div class="ornekler" id="ornekler"></div></details>
      <p class="maket-not" id="asistanNot">Asistan tuvali kendisi değiştirmez: önce hayalet gösterir, sen uygularsın. Gizli iş yalnız yerel modele gider.</p></div>
    <div class="blok" id="oneriBlok"></div>
    <div class="blok" id="secBlok"></div>
  </aside>
</main>
<div class="kisayol" id="kisayol" hidden><div role="dialog" aria-label="Klavye kısayolları"><h2>Kısayollar</h2><dl>
  <dt><kbd>N</kbd></dt><dd>Arama paletini aç (seçili işin sonrasına ekler)</dd>
  <dt><kbd>/</kbd></dt><dd>Tuval asistanına yaz</dd>
  <dt><kbd>Ctrl Z</kbd> · <kbd>Ctrl Y</kbd></dt><dd>Geri al · yinele</dd>
  <dt><kbd>Del</kbd></dt><dd>Seçili bağlantıyı kaldır ya da işi arşive kaldır</dd>
  <dt><kbd>Oklar</kbd></dt><dd>Seçili işi kaydır (Shift ile büyük adım)</dd>
  <dt><kbd>1</kbd> · <kbd>0</kbd></dt><dd>Sığdır · %100</dd>
  <dt><kbd>+</kbd> · <kbd>−</kbd></dt><dd>Yakınlaş · uzaklaş</dd>
  <dt><kbd>F</kbd> · <kbd>Esc</kbd></dt><dd>Tam ekran: yalnız tuval · çık</dd>
  <dt><kbd>Ctrl K</kbd></dt><dd>Her şeyde ara · yeni işi şimdi yap, kuyruğa ekle ya da önce planla</dd>
  <dt><kbd>M</kbd></dt><dd>Mini haritayı aç/kapat</dd>
  <dt><kbd>Boşluk</kbd>+sürükle · orta tuş</dt><dd>Tuvali kaydır (işin üstünde de)</dd>
  <dt><kbd>Alt</kbd>+tık</dt><dd>Bağlantıyı kaldır</dd>
  <dt>Girişi tut, sürükle</dt><dd>Bağlantıyı başka işe taşı ya da boşlukta kaldır</dd>
  <dt><kbd>Esc</kbd></dt><dd>Seçimi bırak, pencereyi kapat</dd>
</dl><button class="dug2" style="margin-top:14px" id="kisaKapat">Kapat</button></div></div>
<dialog class="pencere" id="ajanPen" aria-label="Ajanlar ve modeller"><div class="pen-ic" id="ajanIc"></div></dialog>
</div>`;
  document.body.appendChild(KOK);
  KOK.querySelector('.tv-serit').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tvb === 'calisma' && window.sonProje && window.sonProje()) return window.tuvalAc(window.sonProje().id);
    if (b.dataset.tvb) return MASA.git(b.dataset.tvb);
    if (b.dataset.tvgeri) return ODA.pid && ODA.pid !== 'ornek' && BOLUM.proje ? MASA.git('proje', ODA.pid) : MASA.git('projeler');
  });
  CEKIRDEK = kur();
  ODA.kuruldu = true;
  KOK.dataset.tip = 'calisma'; // page type (TUR3 §3.1): the canvas is always full width
  const ust = KOK.querySelector('.ust'), ro = new ResizeObserver(() => requestAnimationFrame(ustSigdir));
  ro.observe(ust); [...ust.children].forEach(c => ro.observe(c));
}
/* Tur 3 PR 7 · the top bar never cuts a word ("Side b", 1440 TR). When it does not fit it steps down, one level at a
   time: 1 lighter buttons, 2 view tabs keep only their icon (the active one keeps its word), 3 Share moves into "...",
   4 every tab an icon and the side buttons only their sign. Measured, so it holds for TR and EN alike. Not on a phone,
   where the tabs have their own scrolling row (§3.10). */
const SIK = ['sik1', 'sik2', 'sik3', 'sik4'];
function ustSigdir(){
  const u = KOK && KOK.querySelector('.ust'); if (!u || KOK.hidden) return;
  const g = u.querySelector('.gorunum'), p = KOK.querySelector('#tvPaylas'), ic = KOK.querySelector('.ust-daha-ic');
  const tasar = () => u.scrollWidth > u.clientWidth + 1 || (g && g.scrollWidth > g.clientWidth + 1);
  u.classList.remove(...SIK); if (KOK.classList.contains('tv-yeni')) return; if (p && p.parentElement === ic) u.insertBefore(p, KOK.querySelector('#tvAsistan'));
  if (innerWidth < 600) return;
  for (const k of SIK) { if (!tasar()) break; u.classList.add(k); if (k === 'sik3' && p && ic) ic.appendChild(p); }
}
function odaAc(pid){
  if (!ODA.kuruldu) odaKur();
  const ilk = !ODA.acik;
  ODA.acik = true; KOK.hidden = false; document.body.classList.add('tv-tam'); seritCiz();
  try { localStorage.setItem('ellipix-tuval-son', pid); } catch (_) {}
  if (pid !== ODA.pid) CEKIRDEK.ac(pid); else CEKIRDEK.tazele(ilk);
}
function odaKapat(){ ODA.acik = false; if (KOK) KOK.hidden = true; document.body.classList.remove('tv-tam'); if (window.tamEkran && document.documentElement.classList.contains('odak')) window.tamEkran(false); }

/* ================================================================ canvas core (from the 21 Oct mock-up, every behaviour kept) */
function kur(){
const ns = {};
window.TV = ns; // read-only window for the e2e checks (the mouse-test steps run against these names)
const yerine = (o, y) => { Object.keys(o).forEach(k => delete o[k]); Object.assign(o, y); };
const ORNEK = () => ODA.pid === 'ornek';
// columns: the project's own (template or "Edit columns", saved as S.sutunlar); one array object, changed in place
const VARSAYILAN_SUTUN=["Araştırma","Fırsat","Plan","İşler","Teslim","Ders"],TASLAK_SUTUN=["Fikir","Plan","Yapım","Teslim"];
const ASAMA=[...VARSAYILAN_SUTUN];
function sutunUygula(){const c=Array.isArray(S.sutunlar)&&S.sutunlar.length?S.sutunlar:ODA.pid==="taslak"?TASLAK_SUTUN:VARSAYILAN_SUTUN;
  ASAMA.splice(0,ASAMA.length,...c);S.dugumler.forEach(d=>{if(d.asama>=ASAMA.length)d.asama=ASAMA.length-1;});}
const ORNEK_EKIP=[
  {id:"deniz",ad:"Deniz",tur:"insan",rol:"Sen · yönetici",bec:["karar","plan","test","teslim"]},
  {id:"ece",ad:"Ece",tur:"insan",rol:"Misafir · yalnız İşler",bec:["kurgu","test"],izin:[3]},
  {id:"arastirmaci",ad:"Araştırmacı",tur:"ajan",rol:"G2 · kaynaklı",bec:["arastirma","ders"]},
  {id:"yazar",ad:"Yazar",tur:"ajan",rol:"G1 · gözetimli",bec:["yazi","plan"]},
  {id:"kurgucu",ad:"Kurgucu",tur:"ajan",rol:"G1 · gözetimli",bec:["kurgu","gorsel","ses"]},
];
/* Project space: everything about this work in one place (Radar, research, source image) */
const ORNEK_KAYNAK={
  r1:{tur:"Radar raporu",ad:"Reels kanca eğilimleri · 21 Eki",ozet:"Son 30 günde en çok kaydedilen ürün Reels'lerinin 7/10'u ilk 2 saniyede soru soruyor. Ortalama süre 14 sn. 4 kaynak, tarihli."},
  r2:{tur:"Radar raporu",ad:"Rakip reklamları · 20 Eki",ozet:"3 rakip hesap aynı müziği kullanıyor; yorumlarda 'yine bu şarkı' şikâyeti var. Fırsat: özgün ses."},
  a1:{tur:"Araştırma",ad:"Rakip hesap taraması (12 gönderi)",ozet:"Kapakta yüz olan gönderiler %38 daha çok tıklanmış. Metin en çok 7 kelime. Kaynak: 12 ekran görüntüsü."},
  k1:{tur:"Taslak",ad:"3 kanca seçeneği",ozet:"A) 'Bunu 10 saniyede nasıl yaptık?' B) 'Kimse bunu söylemiyor ama…' C) Sessiz açılış + tek kelime. Yazar ajanı önerisi: A."},
  g1:{tur:"Kaynak görsel",ad:"Ürün çekimleri (14 görsel)",ozet:"Google Drive klasörü bağlı. 14 görsel, 3'ü dikey 9:16. Kapak için 2 aday işaretli."},
};
const TURLER={not:{ad:"Not",ik:"✎"},is:{ad:"İş",ik:"■"},karar:{ad:"Karar",ik:"◆"},uygulama:{ad:"Uygulama",ik:"⇄"},kanit:{ad:"Kaynak",ik:"✓"},butce:{ad:"Onay kapısı",ik:"◈"}};
const ajanBekCumle=b=>`${b.ad||""} ${TS("ajanBek_"+(["kota","giris","model","ag","donmus","kesildi","izin","stopped"].includes(b.kod)?b.kod:"diger"))}`.trim();window.ajanBekCumle=ajanBekCumle;
const DURUM={bitti:"Bitti",calisiyor:"Çalışıyor",bekliyor:"Karar bekliyor",sirada:"Sırada",devralindi:"Devralındı",atlandi:"Atlandı"};
const UYE=[],KAYNAK={}; // the open canvas's team and project area (filled on load, changed in place)
function ilkVeri(){return{tavan:25,ekip:JSON.parse(JSON.stringify(ORNEK_EKIP)),kaynak:JSON.parse(JSON.stringify(ORNEK_KAYNAK)),
 dugumler:[
  {id:"n1",asama:0,tur:"is",baslik:"Radar: Reels kanca eğilimleri",yapan:"arastirmaci",durum:"bitti",maliyet:.42,gun:1,bec:"arastirma",kanit:true,kay:["r1","r2"]},
  {id:"n2",asama:0,tur:"is",baslik:"Rakip hesap taraması",yapan:"arastirmaci",durum:"bitti",maliyet:.31,gun:1,bec:"arastirma",kanit:true,kay:["a1"]},
  {id:"n3",asama:1,tur:"karar",baslik:"İçerik planı onayı",yapan:"deniz",durum:"bitti",maliyet:0,gun:.5,bec:"karar",kanit:true,kay:["r1","a1"]},
  {id:"n4",asama:1,tur:"is",baslik:"3 kanca seçeneği yaz",yapan:"yazar",durum:"bitti",maliyet:.18,gun:.5,bec:"yazi",kanit:true,kay:["k1"]},
  {id:"n5",asama:2,tur:"karar",baslik:"Kanca seçimi",yapan:"deniz",durum:"bekliyor",maliyet:0,gun:.5,bec:"karar",kay:["k1","r1"],yap:"3 kanca hazır. Birini seç; 2 iş aynı anda başlar."},
  {id:"n6",asama:3,tur:"butce",baslik:"Kapak ve görsel üretim (8 kare)",yapan:"deniz",durum:"sirada",maliyet:14,tavan:10,gun:1,bec:"gorsel",kay:["g1"],gizli:true},
  {id:"n7",asama:3,tur:"is",baslik:"Metin ve altyazı",yapan:"yazar",durum:"sirada",maliyet:.22,gun:.5,bec:"yazi",kay:["k1"]},
  {id:"n9",asama:3,tur:"uygulama",baslik:"Google Drive · kaynak görseller",yapan:null,durum:"bitti",maliyet:0,gun:0,bec:"",uyg:"Drive",kay:["g1"]},
  {id:"n10",asama:3,tur:"is",baslik:"Reels kurgusu (15 sn)",yapan:"kurgucu",durum:"sirada",maliyet:1.10,gun:1,bec:"kurgu"},
  {id:"n8",asama:3,tur:"is",baslik:"Müzik ve ses lisansı",yapan:null,durum:"sirada",maliyet:0,gun:.5,bec:"ses",kay:["r2"],not:"Rakiplerin kullandığı şarkı **olmasın** (Radar r2). Telifsiz ya da lisanslı, 15 sn."},
  {id:"n11",asama:4,tur:"kanit",baslik:"Telefonda önizleme kontrolü",yapan:"deniz",durum:"sirada",maliyet:0,gun:.5,bec:"test"},
  {id:"n12",asama:4,tur:"is",baslik:"Yayına hazır paket (yayını sen yaparsın)",yapan:"deniz",durum:"sirada",maliyet:0,gun:.5,bec:"teslim"},
  {id:"n13",asama:5,tur:"is",baslik:"Ders notu",yapan:"arastirmaci",durum:"sirada",maliyet:.05,gun:.5,bec:"ders"},
 ],
 kenarlar:[["n1","n3"],["n2","n3"],["n3","n4"],["n4","n5"],["n5","n6"],["n5","n7"],["n6","n10"],["n7","n10"],["n9","n10"],["n10","n11"],["n11","n12"],["n12","n13"]],
 gizlenen:[], sayac:14
};}

const S={dugumler:[],kenarlar:[],gizlenen:[],sayac:1};
const V={g:"tuval",olcek:1,tx:40,ty:20,secili:null,oneriAcik:true,yol:false,yeniMuhur:null,bakan:"deniz",kaynak:null,ac:new Set(),kenar:null,hayalet:null};
const LW=300,NW=264,NH=136,BOS=26,UST=104; // work card 264x136: three title lines, the height the layout really counts on
const $=s=>KOK.querySelector(s);
const tl=n=>n.toLocaleString("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2})+" ₺"; // the amount, then the currency sign (house style)
const uye=id=>UYE.find(u=>u.id===id);
const dug=id=>S.dugumler.find(d=>d.id===id);
/* owner and helper (owner feedback 22 Oct): the owner is always a person: the card's own person, else the
   profile user; an agent is shown apart as "Helper" and only when one is attached. Fields kept: yapan (doer, may be
   an agent, as before) + sahip (the person when an agent does the work). */
function profil(){try{return (window.profilAl&&window.profilAl())||{};}catch(_){return{};}}
function insanAdi(){const me=UYE.find(u=>u.id==="sen"),ad=String(profil().ad||"").trim();if(me&&ad)me.ad=ad.slice(0,40);}
function benUye(){return uye("sen")||uye(V.bakan)||UYE.find(u=>u.tur==="insan")||{id:"sen",ad:profil().ad||"Sen",tur:"insan"};}
function sahipOf(d){const a=uye(d.sahip),b=uye(d.yapan);return a&&a.tur==="insan"?a:b&&b.tur==="insan"?b:benUye();}
function ajanOf(d){const b=uye(d.yapan);return b&&b.tur==="ajan"?b:null;}
function kisiAv(u,boy){if(!u)return"";if(u.tur==="ajan")return window.karakter?window.karakter(window.rolBul?window.rolBul(u.ad+" "+(u.rol||"")):"asistan",boy):`<span class="av">${esc(u.ad[0])}</span>`;
  const p=u.id==="sen"?profil():{};return window.avatar?window.avatar({...p,ad:u.ad},boy):`<span class="av">${esc(u.ad[0])}</span>`;}
const gelen=id=>S.kenarlar.filter(k=>k[1]===id).map(k=>k[0]);
const giden=id=>S.kenarlar.filter(k=>k[0]===id).map(k=>k[1]);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
// one span: the desk wraps a Latin agent name in <span lang=en>; inside a flex button the gap would sit before the suffix ("Chief 'e")
const sorDug=()=>{const ad=MASA.ad();return `<span>${esc(MASA.dil()==="en"?`Ask ${ad} about this`:`Bunu ${MASA.ek(ad,"e")} sor`)}</span>`;};

/* ---------- graph logic ---------- */
function ulasir(a,b){ // is there a path from a to b (cycle guard)
  const g=[a],gor=new Set();
  while(g.length){const x=g.pop();if(x===b)return true;if(gor.has(x))continue;gor.add(x);g.push(...giden(x));}
  return false;
}
function baglaDene(a,b){
  if(a===b||S.kenarlar.some(k=>k[0]===a&&k[1]===b))return "var";
  if(ulasir(b,a))return "dongu";
  S.kenarlar.push([a,b]);return "tamam";
}
function sirali(){ // topological order
  const derece={},sira=[];S.dugumler.forEach(d=>derece[d.id]=gelen(d.id).length);
  const q=S.dugumler.filter(d=>!derece[d.id]).map(d=>d.id);
  while(q.length){const x=q.shift();sira.push(x);giden(x).forEach(y=>{if(--derece[y]===0)q.push(y);});}
  return sira;
}
function zaman(){ // earliest start, critical path
  const es={},ef={},onc={};
  sirali().forEach(id=>{const d=dug(id),kalan=d.durum==="bitti"?0:d.gun;let m=+d.plan_gun||0,p=null;
    gelen(id).forEach(g=>{if(ef[g]>m||p===null&&ef[g]>=m){m=ef[g];p=g;}});es[id]=m;ef[id]=m+kalan;onc[id]=p;});
  let son=null;Object.keys(ef).forEach(id=>{if(son===null||ef[id]>ef[son])son=id;});
  const yol=new Set();for(let x=son;x;x=onc[x])yol.add(x);
  return{es,ef,yol,toplam:son?ef[son]:0};
}
function asagi(id,gor=new Set()){giden(id).forEach(y=>{if(!gor.has(y)){gor.add(y);asagi(y,gor);}});return gor;}
function darbogaz(){let en=null,s=0;S.dugumler.forEach(d=>{if(d.durum==="bitti")return;const c=[...asagi(d.id)].filter(x=>dug(x).durum!=="bitti").length;
  const bekleyen=gelen(d.id).some(g=>dug(g).durum!=="bitti");if(!bekleyen&&c>s){s=c;en=d.id;}});return s>=3?{id:en,sayi:s}:null;}
const UYARI_AD={get Kimsesiz(){return TS("yapaniYok");},get Girdisiz(){return TS("girdisiYok");}};  // shown words (docs/SOZLUK.md); the keys stay the code names
function uyarilar(d){
  const u=[];const g=gelen(d.id);if(d.tur==="not"||d.durum==="atlandi")return u; // a sticky note is not work; skipped work does not stop the flow
  // every card has an owner (the person, #301 owner feedback): "no doer" is gone; an agent is optional (#300)
  if(d.asama>0&&d.tur!=="uygulama"&&!g.length&&ODA.pid!=="taslak"&&d.durum!=="bitti")u.push({t:"gri",k:"Girdisiz",m:TS("istersenOncekiBirIse")});  // 23 Eki #6: a hint, not a fault (a first or standalone job is fine)
  if(d.ajan_bekliyor)u.push({t:"hata",k:TS("ajanBekBaslik"),m:ajanBekCumle(d.ajan_bekliyor)});
  if(d.kanitsiz&&d.durum!=="bitti")u.push({t:"hata",k:"Kanıtsız",m:TS("kanitsizTeslim")+" "+d.kanitsiz.join(" · ")});
  const bekl=g.filter(x=>dug(x).durum!=="bitti");
  if(bekl.length&&d.durum!=="bitti"){
    if(d.durum==="calisiyor")u.push({t:"hata",k:"Sırası gelmedi",m:"Başladı ama "+bekl.map(x=>"'"+dug(x).baslik+"'").join(", ")+" bitmedi."});
    else u.push({t:"gri",k:"Bekliyor",m:"Bekliyor: "+bekl.map(x=>dug(x).baslik).join(", ")});
  }
  if(d.durum==="bitti"&&!d.kanit&&d.tur!=="uygulama")u.push({t:"sari",k:"Kaynak bekleniyor",m:"Teslim edildi, kaynak yok."});
  return u;
}
function yuk(id){return S.dugumler.filter(d=>d.yapan===id&&d.durum!=="bitti").length;}
// permission: an area the manager gave no rights to is not touched (in the product version the server refuses too)
function kilitli(d){const b=uye(V.bakan);return !!(b&&b.izin&&!b.izin.includes(d.asama));}
// "You are here": the first open work in front of the viewer
function burada(){
  const acik=d=>d.tur!=="not"&&d.durum!=="bitti"&&d.durum!=="calisiyor"&&!kilitli(d)&&gelen(d.id).every(g=>dug(g).durum==="bitti");
  const sira=sirali().map(dug);
  return sira.find(d=>acik(d)&&d.yapan===V.bakan)||sira.find(d=>acik(d)&&!d.yapan)||null;
}
// a role name from the sample team (deniz, yazar, kurgucu ...) -> a member of the open canvas's real team
function esle(id,bec){if(!id||uye(id))return id||null;if(id==="deniz")return V.bakan;const aj=UYE.filter(u=>u.tur==="ajan");const iyi=aj.find(u=>u.bec.includes(bec))||aj[0];return iyi?iyi.id:V.bakan;}
// sources a card really points at (a key whose item is gone from the project area is not counted)
const URL_RE=/^https?:\/\/\S+$/;
const kayOf=d=>d?(d.kay||[]).filter(k=>KAYNAK[k]||URL_RE.test(k)):[];
const kayBul=k=>KAYNAK[k]||(URL_RE.test(k)?{tur:"Bağlantı",ad:k.replace(/^https?:\/\//,"").slice(0,60),link:k}:null); // a source the person pasted as an address
// "Linked items": everything this card is tied to, both ways (sources, works before/after, board cards, drawing shapes)
function bagliCiz(d){const once=gelen(d.id).map(dug).filter(Boolean),sonra=giden(d.id).map(dug).filter(Boolean),kart=ns.tahtaBagli?ns.tahtaBagli(d.id):[],sekil=ns.cizimBagli?ns.cizimBagli(d.id):0;
  const bos=Object.keys(KAYNAK).filter(k=>!(d.kay||[]).includes(k)),r=(t,L)=>L.length?`<div class="bg-sat"><span class="etiket">${t}</span>${L.join("")}</div>`:"";
  return`<div class="bagli"><span class="etiket">${TS("bagliOlanlar")}</span>`+
    r("Kaynak",kayOf(d).map(k=>`<button class="cip kay" data-kay="${d.id}" title="${esc(kayBul(k).tur)}">${esc(kayBul(k).ad.slice(0,34))}</button>`))+
    r("Önce",once.map(x=>`<button class="cip" data-git="${esc(x.id)}">${esc(x.baslik.slice(0,30))}</button>`))+
    r("Sonra",sonra.map(x=>`<button class="cip" data-git="${esc(x.id)}">${esc(x.baslik.slice(0,30))}</button>`))+
    r("Tahta",kart.map(k=>`<button class="cip" data-gor="pano|${esc(k.id)}">${esc(String(k.baslik).slice(0,30))}</button>`))+
    r("Çizim",sekil?[`<button class="cip" data-gor="cizim|${esc(d.id)}" title="Çizimdeki kutusunu göster ve yak">◎ Çizimde göster</button>`]:[])+
    r(TS("caMalzeme"),(d.malzeme||[]).filter(u=>/^\/api\/ek\?ad=[\w.-]+$/.test(u)).map(u=>`<a class="ca-mal" href="${esc(u)}" target="_blank" rel="noopener"><img src="${esc(u)}" alt="${TS("caMalzeme")}" loading="lazy"></a>`))+
    (bos.length?`<select id="fKay" aria-label="${TS("kaynakBagla2")}"><option value="">${TS("kaynakBagla")}</option>${bos.map(k=>`<option value="${esc(k)}">${esc(MASA.dil()==="en"?enCevir(KAYNAK[k].tur):KAYNAK[k].tur)} · ${esc(KAYNAK[k].ad.slice(0,50))}</option>`).join("")}</select>`:"")+`</div>`;}
function enIyiAjan(d){return UYE.filter(u=>u.tur==="ajan").sort((a,b)=>(b.bec.includes(d.bec)-a.bec.includes(d.bec))||(yuk(a.id)-yuk(b.id)))[0];}
/* The canvas thinks: makes suggestions from rules (in the product version an agent adds suggestions too) */
function oneriler(){
  const o=[];
  S.dugumler.forEach(d=>{
    if(d.tur==="uygulama"||d.tur==="not"||d.kart)return; // a work card: its plan said the order
    if(d.asama>0&&!gelen(d.id).length){
      const once=S.dugumler.filter(x=>x.asama<d.asama&&x.id!==d.id&&!ulasir(d.id,x.id));
      const karar=once.filter(x=>x.tur==="karar").sort((a,b)=>b.asama-a.asama)[0];
      const kom=karar||once.sort((a,b)=>b.asama-a.asama||Math.abs(a.y-d.y)-Math.abs(b.y-d.y))[0];
      if(kom)o.push({id:"in-"+d.id+"-"+kom.id,tur:"kenar",a:kom.id,b:d.id,metin:`<b>${esc(d.baslik)}</b> ${TS("neyiBekledigiBelliDegil3")} <b>${esc(kom.baslik)}</b> ${TS("sonrasinaBagla")}`});
    }
    if(d.asama<ASAMA.length-1&&!giden(d.id).length&&d.durum!=="bitti"){
      const ad=S.dugumler.filter(x=>x.id!==d.id&&x.asama>=d.asama&&x.tur!=="uygulama"&&x.durum!=="bitti"&&!ulasir(x.id,d.id)&&(x.asama>d.asama||gelen(x.id).length))
        .sort((a,b)=>(a.asama-b.asama)||(gelen(b.id).length-gelen(a.id).length))[0];
      if(ad)o.push({id:"out-"+d.id+"-"+ad.id,tur:"kenar",a:d.id,b:ad.id,metin:`<b>${esc(ad.baslik)}</b>, <b>${esc(d.baslik)}</b> ${TS("bitmedenBaslarsaGeriDonus")}`});
    }
  });
  const girdisiz=S.dugumler.filter(d=>d.asama>0&&d.tur!=="uygulama"&&d.tur!=="not"&&d.adim&&!gelen(d.id).length&&d.durum!=="bitti");
  if(girdisiz.length>=4){const sira=S.dugumler.filter(d=>d.adim&&d.tur!=="not"&&d.tur!=="uygulama"),ek=[];
    for(let i=1;i<sira.length;i++){const a=sira[i-1],b=sira[i];if(!S.kenarlar.some(k=>k[0]===a.id&&k[1]===b.id)&&!ulasir(b.id,a.id))ek.push([a.id,b.id]);}
    if(ek.length)o.unshift({id:"sira-"+ek.length,tur:"sira",a:sira[0].id,ek,metin:`Bu projenin <strong>${sira.length} ${TS("adimi")}</strong> ${TS("listedeSiraylaDuruyorAma")} <strong>${TS("hepsiniListeSirasiylaBagla")}</strong> (${ek.length} bağlantı).`});}
  const gec=S.gecT||{},hafta=Date.now()-7*864e5;
  return o.filter(x=>!(S.gizlenen.includes(x.id)&&(!gec[x.id]||gec[x.id]>hafta))&&!kilitli(dug(x.a))&&!(x.b&&kilitli(dug(x.b))));
}
function oneriUygula(o){
  if(o.tur==="sira"){o.ek.forEach(([a,b])=>baglaDene(a,b));return;}
  if(o.tur==="kenar")baglaDene(o.a,o.b);
  else if(o.tur==="ata")dug(o.a).yapan=o.uye;
  else if(o.tur==="kare"){const d=dug(o.a);d.kare=true;d.maliyet=.4;d.baslik="Görsel üretim · önce 1 kare";}
}

/* ---------- layout (dagre-like: stage lanes + barycentre order) ---------- */
let LX=[],LWS=[];const KW=128,BOSW=180;
// a finished stage folds (compactness): click to open
const katli=i=>{const s=S.dugumler.filter(d=>d.asama===i);return s.length>0&&s.every(d=>d.durum==="bitti")&&!V.ac.has(i);}; // lane start and width: a merge point moves to a second column in the same stage
function seritHesap(){
  const sira=sirali();S.dugumler.forEach(d=>d._r=0);
  sira.forEach(id=>{const d=dug(id);gelen(id).map(dug).forEach(p=>{if(p.asama===d.asama)d._r=Math.max(d._r,p._r+1);});});
  let x=0;ASAMA.forEach((_,i)=>{const m=Math.max(0,...S.dugumler.filter(d=>d.asama===i).map(d=>d._c??d._r));LX[i]=x;const bos=!S.dugumler.some(d=>d.asama===i),taban=S.lw&&S.lw[i]&&(bos||S.lw[i]>BOSW)?S.lw[i]:bos?BOSW:LW*(m+1); /* an empty column is narrow so the cards stay readable at fit */LWS[i]=katli(i)?KW:i===ASAMA.length-1?Math.max(taban,...S.dugumler.filter(d=>d.asama===i).map(d=>(d.ox??24)+NW+12)):taban; /* only the last lane grows; the middle ones stay fixed so the other lanes do not shift */x+=LWS[i];});
}
const toplamW=()=>LX[ASAMA.length-1]+LWS[ASAMA.length-1];
const asamaBul=cx=>{for(let i=ASAMA.length-1;i>=0;i--)if(cx>=LX[i])return i;return 0;};
const SAT=8;
function planDar(){const D=S.dugumler.filter(d=>d.tur!=="not"&&d.tur!=="uygulama"),g=kap.getBoundingClientRect().width;return g>0&&D.length>0&&D.every(d=>d.kart)&&toplamW()*.63>g-(($("#palet")||{}).offsetWidth||46)-54;}
function yerlestir(){S.dugumler.forEach(d=>{delete d._c;});
  S.lw=null;let yig=null;
  for(let tur=0;tur<2;tur++){
    seritHesap();if(yig===null)yig=planDar(); // PROG-13: a plan too wide for the window stacks a column's cards, no column stays off screen
    ASAMA.forEach((_,i)=>{
      const sut=S.dugumler.filter(d=>d.asama===i);
      sut.forEach((d,j)=>{const g=gelen(d.id).map(dug).filter(x=>x.asama<i||x._r<d._r);d._m=g.length?g.reduce((s,x)=>s+(x.y||0),0)/g.length:(d.y??j*999);});
      const kat={},mr=Math.max(0,...sut.map(d=>d._r));sut.sort((a,b)=>(yig?a._r-b._r:0)||a._m-b._m).forEach(d=>{const r=yig?0:d._r,j=kat[r]=(kat[r]??-1)+1;d._c=r+Math.floor(j/SAT)*(yig?1:mr+1);d.x=LX[i]+d._c*LW+24;d.y=UST+(j%SAT)*(NH+BOS);});
      // a merge node sits in the middle of the work that feeds it
      if(!yig)sut.filter(d=>d._r>0).forEach(d=>{const g=gelen(d.id).map(dug);d.y=Math.max(UST,g.reduce((s,x)=>s+x.y,0)/g.length);});
      // two merge nodes with the same feeders share a spot: each takes the next free one (PROG-13, cards on top of each other)
      const kol={};sut.forEach(d=>(kol[d._c]=kol[d._c]||[]).push(d));Object.values(kol).forEach(L=>{L.sort((a,b)=>a.y-b.y);L.forEach((d,j)=>{if(j&&d.y<L[j-1].y+NH+BOS)d.y=L[j-1].y+NH+BOS;});});
      sut.forEach(d=>{d.ox=d.x-LX[i];d.oy=d.y;}); // the position is stored relative to the lane: when the lane widens the work moves with it
    });
  }
  S.lw=ASAMA.map((_,i)=>S.dugumler.some(d=>d.asama===i)?LW*(Math.max(0,...S.dugumler.filter(d=>d.asama===i).map(d=>d._c??d._r))+1):BOSW); // the base width is pinned; an empty column stays narrow
}
// free position: work stays relative to its lane start (ox) at its own height (oy); automatic layout only with "Arrange"
function konumla(){S.dugumler.forEach(d=>{if(katli(d.asama)){d.x=LX[d.asama]+KW-10-NW;d.y=UST;}else{d.x=LX[d.asama]+(d.ox??24);d.y=d.oy??UST;}});}
function bosYer(as,ox,oy){const c=S.dugumler.filter(d=>d.asama===as);let y=oy;
  while(c.some(d=>Math.abs((d.ox??24)-ox)<NW&&Math.abs((d.oy??UST)-y)<NH+12))y+=NH+30;return y;}

/* ---------- drawing ---------- */
// 23 Eki #28: removing a focused card fires its blur, whose handler drew again inside this draw ("Failed to execute
// 'remove'"); a draw asked for during a draw now runs right after it instead
let cizde=false,cizTekrar=false;
const UZAK=.6; // below this scale each phase is one block: big name + count, no card text (TUR3 §3.11)
// the phase titles follow their column sideways and stay at the top edge when the canvas moves down
function seritBasKonum(){const k=$("#seritBas");if(!k)return;k.querySelectorAll(".sb-i").forEach(h=>{const i=+h.dataset.i;h.style.left=V.tx+LX[i]*V.olcek+"px";const w=LWS[i]*V.olcek;h.style.width=w+"px";h.classList.toggle("dar",w<130);});} // a folded column: smaller words, never cut
function ciz(){if(cizde){cizTekrar=true;return;}cizde=true;try{ciz0();basCiz();}finally{cizde=false;}if(cizTekrar){cizTekrar=false;ciz();}}
/* Tur 23 (yonler/a-tuval.png): under the project name one line says what it is for and where it stands:
   amber square = jobs the agent has, ink dot = approvals waiting for you, done of all; the 8-step strip sits under it */
function basCiz(){const oz=$("#tvOzet"),is=$("#tvIskelet");if(!oz||!is)return;
  const D=S.dugumler.filter(d=>d.tur!=="not"&&d.tur!=="uygulama"),bit=D.filter(d=>d.durum==="bitti").length,acik=D.filter(d=>d.durum!=="bitti");
  const ajan=acik.filter(d=>(uye(d.yapan)||{}).tur==="ajan").length,onay=acik.filter(d=>d.tur==="karar"||d.tur==="butce"||d.durum==="bekliyor").length;const sen=acik.filter(d=>d.yapan===benUye().id&&d.tur!=="karar"&&d.tur!=="butce"&&d.durum!=="bekliyor"&&d.durum!=="atlandi").length;
  const en=MASA.dil()==="en",P=Object.assign({},((MASA.veri()||{}).projeler||[]).find(x=>x.id===PID),PROJE),amac=P.amac||""; /* the room's copy may lack the aim; the desk list has it */
  oz.innerHTML=(amac?`<span class="tv-amac">${esc(amac)}</span>`:"")+`<span class="tv-say"><span><i class="kare-i" aria-hidden="true"></i>${en?`${ajan} with the agent`:`${ajan} iş ajanda`}</span><span data-rota="tv-sende"><i class="nokta-i" aria-hidden="true"></i>${en?`${sen} job${sen===1?"":"s"} for you`:`${sen} iş sende`}</span><span><i class="nokta-i" aria-hidden="true"></i>${en?`${onay} approval${onay===1?"":"s"} for you`:`${onay} onay sende`}</span><span class="mono">${bit}/${D.length} ${en?"done":"bitti"}</span></span>`;
  const vars=ASAMA.join()===VARSAYILAN_SUTUN.join(); /* a lane means a plan step only on the default columns */
  is.innerHTML=window.iskeletSerit?window.iskeletSerit(P,{bitti:bit,toplam:D.length,kartlar:D.filter(d=>d.kart).map(d=>({sutun:vars?d.asama:null,durum:d.kart_durum,bekler:d.kart_bekler}))}):"";}
function ciz0(){
  seritHesap();konumla();
  // bug hunt O12: a link suggestion whose card sits folded in a finished phase has no place to show its chip
  const z=zaman(),db=darbogaz(),hepOn=V.oneriAcik?oneriler():[],on=hepOn.filter(o=>o.tur!=="kenar"||!katli(dug(o.a).asama)&&!katli(dug(o.b).asama)).slice(0,4),bu=burada();V.oneriToplam=hepOn.length; // at most 4 on screen
  const dunya=$("#dunya");
  dunya.querySelectorAll(".dugum,.serit,.ozet,.bos-sutun,.kabul,.katli,.kenar-dug,.kenar-tik,.dugum-arac,.bos-tuval,.grup").forEach(e=>e.remove());
  const hay=hayaletKonum(),maxY=Math.max(...S.dugumler.concat(hay?hay.ds:[]).map(d=>d.y+NH+60),1600); // columns run to the bottom of the screen
  // stage lanes and far-view summaries; titles in a top layer independent of the zoom (Tur 3 PR 7: sticky)
  let bas="";
  ASAMA.forEach((a,i)=>{
    const sut=S.dugumler.filter(d=>d.asama===i),bit=sut.filter(d=>d.durum==="bitti").length,sor=sut.filter(d=>uyarilar(d).some(u=>u.t==="hata")).length;
    const s=document.createElement("div");s.className="serit";s.dataset.i=i;s.style.cssText=`left:${LX[i]}px;width:${LWS[i]}px;height:${maxY}px`;
    const tik=db&&dug(db.id)&&dug(db.id).asama===i&&!(bu&&bu.id===db.id); // the bottleneck lives in its column header, never on a card title
    bas+=`<h3 class="sb-i" data-i="${i}">${a}<small>${bit}/${sut.length} bitti${sor?" · "+sor+" sorun":""}</small>${tik?`<span class="darbogaz" title="${esc(dug(db.id).baslik)}">Tıkanma · ${db.sayi} ${TS("isBekliyor")}</span>`:""}</h3>`;dunya.appendChild(s);
    if(!sut.length&&S.dugumler.length){const b=document.createElement("div");b.className="bos-sutun";b.style.cssText=`left:${LX[i]+24}px;top:${UST}px;width:${Math.min(NW,LWS[i]-48)}px`; // an empty column says what goes there
      b.setAttribute("role","note");b.setAttribute("aria-label",TS(i?"bosSutun":"bosSutunIlk"));dunya.appendChild(b);} /* METIN.md: an empty column is a faint line, no text on screen */
    if(katli(i)){const k=document.createElement("button");k.className="katli";k.dataset.ac=i;k.style.cssText=`left:${LX[i]+10}px;top:${UST}px;width:${KW-20}px`;
      k.innerHTML=`<span class="etiket">${TS("bittiKaynakli")}</span><b>${sut.length} ${TS("is2")}</b><span class="mono">${tlv(sut.reduce((t,d)=>t+d.maliyet,0))}</span><span class="ac">${TS("ac")}</span>`;k.title=a+" aşaması bitti; açmak için tıkla";dunya.appendChild(k);}
    const o=document.createElement("div");o.className="ozet ozet-blok";o.dataset.i=i;o.style.width=LWS[i]-40+"px";const sen=sut.filter(d=>d.durum!=="bitti"&&d.durum!=="atlandi"&&(d.durum==="devralindi"||d.durum==="bekliyor"||d.tur==="karar")).length;o.style.cssText=`left:${LX[i]+20}px;top:${UST+40}px`;
    o.innerHTML=`<span class="etiket">${TS("asama")} ${i+1}</span><b title="${esc(a)}">${a}</b><div class="sayi">${bit}/${sut.length} bitti${sen?" · "+TS("nSende",sen):""}${sor?` · <span style="color:var(--nefes)">${sor} sorun</span>`:""}</div><div class="cubuk"><i style="width:${sut.length?bit/sut.length*100:0}%"></i></div>`;
    dunya.appendChild(o);
  });
  $("#seritBas").innerHTML=bas;seritBasKonum();
  // nodes: the work card (tuval-n8n-kullanim §4): 264x112, 3 rows = kind · column + cost / title / owner (+ helper agent) + state
  grupCiz(dunya);
  S.dugumler.forEach(d=>{
    if(katli(d.asama))return;
    const u=uyarilar(d),aj=ajanOf(d),sh=sahipOf(d),el=document.createElement("div");
    const hata=u.some(x=>x.t==="hata"),kil=kilitli(d),ks=kayOf(d).length+(d.kanit?1:0);
    const sende=d.durum!=="bitti"&&d.durum!=="atlandi"&&(d.durum==="devralindi"||d.durum==="bekliyor"||d.tur==="karar");
    const sec=V.secili===d.id||(V.coklu&&V.coklu.has(d.id));
    el.className="dugum"+(d.yazan==="ajan"?" murekkep-ajan":"")+(d.tur==="not"?" notk":"")+(V.canli&&V.canli.id===d.id?" canli":"")+(kil?" kilitli":"")+(bu&&bu.id===d.id?" burada":"")+(aj?" ajan":"")+(hata?" sorun hata":"")+(sec?" secili":"")+(d.durum==="bitti"?" bitti":"")+(d.durum==="bitti"&&ks?" muhurlu":"")+(d.durum==="atlandi"?" atlandi":"")+(sende&&!hata?" sende":"")+(d.durum==="calisiyor"?" calisiyor":"")+(d.kart_durum==="kilitli"?" sira-bekler":"")+(d.sabit?" sabit":"")+(V.yol&&z.yol.has(d.id)?" yol":"");
    el.dataset.id=d.id;el.style.left=d.x+"px";el.style.top=d.y+"px";el.tabIndex=0;
    if(d.tur==="not"){el.innerHTML=`<h4 title="${esc(d.baslik)}">${esc(d.baslik)}</h4>${d.not?`<small>${esc(String(d.not).slice(0,80))}</small>`:""}`;dunya.appendChild(el);return;}
    const isK=d.tip==="is"&&!aj,turAd=d.tur==="is"?MASA.T("tv_tur_is"):TURLER[d.tur].ad; /* #359: the kind is "Work" whoever does it; the doer row names them */ // owner #359: a "Work" card stays "Work", its doer reads "You"
    const shAd=isK&&sh.id===benUye().id?MASA.T("tv_sen"):sh.ad;
    const durumY=d.durum==="bitti"?(ks?`Bitti · ${ks} kaynak`:"Bitti"):d.durum==="atlandi"?TS("atlandi"):d.tur==="karar"&&sende?"Sende · onay bekliyor":d.durum==="devralindi"?"Sende · ajan bekliyor":d.ajan_bekliyor?TS("ajanBekBaslik"):d.durum==="calisiyor"?esc(d.adim_yazi||TS("calisiyor2")):d.kanitsiz?TS("dosyaGelmedi"):d.kart_durum==="kilitli"?TS("kilitliKart"):u.some(x=>x.k==="Bekliyor")?"Bekliyor":DURUM[d.durum]||TS("sirada");
    let h=`<div class="tur"><span class="ikon">${TURLER[d.tur].ik}</span><span class="tur-ad">${turAd} · ${esc(ASAMA[d.asama]||"")}</span>${d.gizli?'<span class="tv-gizli" title="'+TS("gizliIsYalnizYerel")+'">· gizli</span>':""}${d.sabit?'<span class="sabit-cip" title="'+TS("sonucSabitSonrakiIsler")+'">sabit</span>':""}${d.not?'<span class="not-cip" title="'+TS("notuVarAsistanBaglam")+'">✎ Not</span>':""}<span class="mal mono">${d.tur==="uygulama"?TS("bagli"):tlv(d.maliyet)}</span></div>`;
    if(d.kart_kare){el.classList.add("kareli");h=`<img class="kart-kare" alt="" draggable="false" loading="lazy" src="/api/v2/file?k=projeler&p=${encodeURIComponent(((PROJE||{}).klasor||PID)+"/"+d.kart_kare)}">`+h;}
    h+=`<h4 title="${esc(d.baslik)}">${esc(d.baslik)}</h4><div class="alt">${d.kart&&aj?"":`<span class="kim" title="Yapan: ${esc(sh.ad)}">${kisiAv(sh,20)}<span class="kim-ad">${esc(shAd)}</span></span>`}${aj?(m=>`<span class="yardimci${m?" model-sat":""}" title="${d.kart?"Yapan":"Yardımcı"}: ${esc(aj.ad)}${m?` · ${esc(m.model)}: ${esc(m.neden)}`:""}">${kisiAv(aj,16)}${esc(aj.ad)}</span>`)(modelNeden(d)):""}`; /* PROG-13: a plan's card has one doer, the agent or the person; a card drawn by hand keeps its owner + helper (#300) */
    const durumH=`<i aria-hidden="true"></i>${durumY}`;
    if(d.tur==="karar"&&sende&&!kil)h+=`<button class="durum karar-dug" data-k="karar" title="${TS("karariVer")}">${durumH}</button>`;
    else if(kayOf(d).length&&!kil)h+=`<button class="durum cip kay" data-kay="${d.id}" title="İlgili kaynakları aç">${durumH}</button>`;
    else h+=`<span class="durum">${durumH}</span>`;
    h+=`</div>`;
    // one badge on the top edge: error, skipped or done with sources (state language: colour + words)
    if(d.durum==="atlandi")h+=`<span class="rozet-ust atla">${TS("atlandiAkisSurdu2")}</span>`;
    else if(d.durum==="bitti"&&ks)h+=`<span class="muhur rozet-ust bitti ${V.yeniMuhur===d.id?"yeni":""}" title="${esc(typeof d.kanit==="string"?"Kaynak: "+d.kanit:TS("kaynakli"))}" aria-label="Bitti, kaynaklı">✓</span>`;
    if(d.durum==="calisiyor")h+=`<div class="ilerleme"><i></i></div>`;
    if(bu&&bu.id===d.id&&db&&db.id===d.id)h+=`<span class="pin">${db.sayi} iş seni bekliyor</span>`; /* METIN.md: no "you are here" badge, the strip marks the step */
    if(V.canli&&V.canli.id===d.id)h+=`<span class="canli-rozet">${V.canli.kim} ${TS("duzenliyor")}</span>`;
    h+=`<span class="port giris"></span>`;
    if(!kil)h+=`<span class="port cikis" title="${TS("surukleyipBirIseBirak")}"></span><button class="arti" data-k="arti" title="${TS("sonrasinaIsYaDa")}">+</button>`;
    else h+=`<span class="kilit" title="Bu alana yetkin yok">⊘</span>`;
    el.innerHTML=h;dunya.appendChild(el);
  });
  V.yeniMuhur=null;kenarTik(dunya);aracCiz(dunya);
  $("#tuvalKap").querySelectorAll(":scope>.bos-tuval").forEach(e=>e.remove());
  if(!S.dugumler.length){const b=document.createElement("div");b.className="bos-tuval";b.innerHTML=bosHtml();$("#tuvalKap").appendChild(b);}
  // edges
  const svg=$("#kenarlar");
  svg.setAttribute("width",toplamW());svg.setAttribute("height",maxY);
  const mk=(id,r,w)=>`<marker id="${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="${w}" markerHeight="${w}" orient="auto"><path d="M0,0L10,5L0,10z" style="fill:var(${r})"/></marker>`;
  let p=`<defs>${mk("ok","--ok",7)}${mk("okK","--hata",7)}${mk("okY","--yazi",6)}${mk("okO","--oneri",7)}${mk("okA","--an",7)}</defs>`;
  S.kenarlar.forEach(([a,b])=>{
    const A=dug(a),B=dug(b),yol=V.yol&&z.yol.has(a)&&z.yol.has(b);
    const bekle=A.durum!=="bitti"&&B.durum==="calisiyor",gizle=katli(A.asama)&&A.asama===B.asama,sec=V.kenar&&V.kenar[0]===a&&V.kenar[1]===b;
    p+=`<path class="ince" style="${gizle?"display:none;":""}stroke:var(${sec?"--an":yol?"--yazi":bekle?"--hata":"--kenar"})" d="${yolCiz(A,B)}" fill="none" stroke-width="${yol||sec?3.5:1.6}" marker-end="url(#${sec?"okA":yol?"okY":bekle?"okK":"ok"})"/>`;
  });
  on.filter(o=>o.tur==="kenar").forEach(o=>{p+=`<path class="ince" style="stroke:var(--oneri)" d="${yolCiz(dug(o.a),dug(o.b))}" fill="none" stroke-width="1.8" stroke-dasharray="6 5" marker-end="url(#okO)"/>`;});
  if(hay)hay.ks.forEach(([i,j])=>{const A=typeof i==="string"?dug(i):i<0?dug(hay.anc):hay.ds[i],B=typeof j==="string"?dug(j):hay.ds[j];if(A&&B)p+=`<path class="hay" style="stroke:var(--oneri)" d="${yolCiz(A,B)}" fill="none" stroke-width="1.8" stroke-dasharray="3 4" marker-end="url(#okO)"/>`;});
  if(hay)hay.ops.filter(o=>o.tur==="bagla"&&o.ok&&dug(o.a)&&dug(o.b)).forEach(o=>{p+=`<path class="hay" style="stroke:var(--oneri)" d="${yolCiz(dug(o.a),dug(o.b))}" fill="none" stroke-width="1.8" stroke-dasharray="3 4" marker-end="url(#okO)"/>`;});
  S.kenarlar.forEach(([a,b])=>{if(!(katli(dug(a).asama)&&dug(a).asama===dug(b).asama))p+=`<path class="vur" data-a="${a}" data-b="${b}" d="${yolCiz(dug(a),dug(b))}"/>`;});
  // arrows between stages in the far view
  for(let i=0;i<ASAMA.length-1;i++)p+=`<path class="kalin" d="M${LX[i]+244},${UST+110} L${LX[i+1]+16},${UST+110}" stroke-width="3" marker-end="url(#ok)" style="stroke:var(--ok);display:${V.olcek<UZAK?"block":"none"}"/>`;
  svg.innerHTML=p+(V.gecici||"");
  if(hay)hay.ds.forEach((h,hi)=>{const el=document.createElement("div");el.className="dugum hayal";el.dataset.hay=hi;el.title=TS("hayTut");el.style.left=h.x+"px";el.style.top=h.y+"px";const y=uye(h.yapan),t=TIP[h.tip];
    el.innerHTML=`<div class="tur"><span class="ikon">${t.ik}</span>Öneri · ${h.tip==="is"||h.tip==="ajan"||h.tip==="insan"?(y?(y.tur==="ajan"?TS("ajanIsi"):TS("insanIsi")):TS("is")):t.ad}${h.tur==="uygulama"?`<span class="mal">${TS("baglanti")}</span>`:""}</div><h4>${esc(h.baslik)}</h4><div class="alt">${y?`<span class="rozet hayalet"><span class="av">${y.ad[0]}</span>${y.ad}</span>`:""}<span class="cip hay-gun">${h.gun?(h.gun===.5?TS("hkYarimGun"):h.gun.toLocaleString(MASA.dil()==="en"?"en-GB":"tr-TR")+" "+TS("hkGun")):TS("aninda")}</span></div><div class="hay-dug"><button type="button" class="hay-ok" data-hayok="1">${TS("hayEkle")}</button><button type="button" class="hay-no" data-hayno="1" aria-label="${TS("vazgec")}">✕</button></div>`;dunya.appendChild(el);});
  if(hay)hayaletIsaretle(hay,dunya);
  if(V.kenar&&dug(V.kenar[0])&&dug(V.kenar[1])){const m=orta(dug(V.kenar[0]),dug(V.kenar[1])),k=document.createElement("div");k.className="kenar-dug";k.style.left=m[0]+"px";k.style.top=m[1]+"px";
    k.innerHTML=`<button data-kekle="1" title="${TS("arayaIsEkle")}" aria-label="${TS("arayaIsEkle")}">+</button><button class="sil" data-ksil="1" title="${TS("baglantiyiKaldirDel")}" aria-label="${TS("baglantiyiKaldir")}">✕</button>`;dunya.appendChild(k);}
  on.filter(o=>o.tur==="kenar").forEach(o=>{const m=orta(dug(o.a),dug(o.b));const b=document.createElement("button");b.className="kabul";b.dataset.o=o.id;
    b.style.left=m[0]+"px";b.style.top=m[1]+"px";b.textContent=TS("bagla2");b.title=TS("tuvalOnerisiTekTikla");dunya.appendChild(b);});
  dunya.classList.toggle("uzak",V.olcek<UZAK);
  panelCiz(on,z,db);nefesCiz();ns.soyleCiz();
  {const p=$(".panel"),acik=!!(V.secili||V.kaynak);p.classList.toggle("secimde",acik);const sk=(V.secili||"")+"|"+(V.kaynak||"");if(sk!==V._sk){V._sk=sk;if(acik)p.scrollTop=0;}} // a selected card's back comes first in the side panel
  if(V.g==="kanban")ns.kanbanCiz();if(V.g==="liste")listeCiz(z);if(V.g==="takvim")ns.takvimCiz(z);
  haritaCiz();gecmis();if(ns.cizSonra)ns.cizSonra();if(ns.cizimDurum)ns.cizimDurum();if(ns.yeniCiz)ns.yeniCiz();
}
function uclar(A,B){
  if(B.x>A.x+NW-4)return[[A.x+NW+8,A.y+NH/2],[B.x-8,B.y+NH/2],"y"];
  if(B.x+NW<A.x)return[[A.x+NW/2,A.y+NH+2],[B.x+NW/2,B.y+NH+2],"g"]; // back to an earlier column: under the cards, never over their text
  return B.y>A.y?[[A.x+NW/2,A.y+NH+2],[B.x+NW/2,B.y-2],"d"]:[[A.x+NW/2,A.y-2],[B.x+NW/2,B.y+NH+2],"d"];
}
function yolCiz(A,B){const[s,e,t]=uclar(A,B);
  if(t==="g"){const a=Math.max(s[1],e[1])+BOS*.8;return`M${s[0]},${s[1]} C${s[0]},${a} ${e[0]},${a} ${e[0]},${e[1]}`;}
  if(t==="y"){const c=Math.max(40,(e[0]-s[0])/2);return`M${s[0]},${s[1]} C${s[0]+c},${s[1]} ${e[0]-c},${e[1]} ${e[0]},${e[1]}`;}
  if(Math.abs(s[0]-e[0])<2){const k=48;return`M${s[0]},${s[1]} C${s[0]+k},${s[1]+(e[1]-s[1])*.3} ${e[0]+k},${e[1]-(e[1]-s[1])*.3} ${e[0]},${e[1]}`;}
  const c=(e[1]-s[1])/2;return`M${s[0]},${s[1]} C${s[0]},${s[1]+c} ${e[0]},${e[1]-c} ${e[0]},${e[1]}`;}
function orta(A,B){const[s,e,t]=uclar(A,B),m=[(s[0]+e[0])/2+(t==="d"&&Math.abs(s[0]-e[0])<2?36:0),t==="g"?Math.max(s[1],e[1])+BOS*.6:(s[1]+e[1])/2],ust=S.dugumler.find(d=>m[0]>d.x&&m[0]<d.x+NW&&m[1]>d.y&&m[1]<d.y+NH);if(ust)m[1]=ust.y+NH+BOS/2;return m;} /* a link's button never sits on a card's text */

function panelCiz(on,z,db){
  const hep=V.oneriAcik?oneriler():[],ob=$("#oneriBlok");$("#oneriSay").textContent=hep.length;
  const k=hep.filter(o=>o.tur==="kenar").length,a=hep.filter(o=>o.tur==="ata").length,b=hep.filter(o=>o.tur==="kare").length;
  const ozet=[k&&`${k} bağımlılık eksik`,a&&`${a} iş kimsesiz`].filter(Boolean).join(", ");
  let h=`<span class="etiket">${TS("tuvalDusunuyor")}</span><h2>${on.length?"Bu akışta "+ozet:TS("akisSaglam")}</h2>`;
  if(!V.oneriAcik)h+=`<p>${TS("onerilerGizliUsttekiDugmeyle")}</p>`;
  else if(!on.length)h+=`<p class="bos"><span class="cip an">✓</span>${TS("eksikBagimlilikYaDa")}</p>`;
  else{h+=`<p style="margin-bottom:6px">${TS("kesikMorCizgilerOneri")}</p>`;
    on.forEach(o=>{h+=`<div class="oneri"><span class="ik">${o.tur==="sira"?"⇉":o.tur==="kenar"?"→":o.tur==="ata"?"@":"◈"}</span><div class="metin">${o.metin}<div class="dugler"><button class="kab" data-o="${o.id}">Kabul et</button><button class="gec" data-g="${o.id}">Geç</button></div></div></div>`;});
    if(hep.length>on.length)h+=`<p class="mono" style="margin-top:8px;font-size:var(--t-2);color:var(--gri2)">+${hep.length-on.length} ${TS("oneriDahaBunlariKabul")}</p>`;
    if(hep.length>1)h+=`<button class="dug2" style="margin-top:10px" id="hepsi">Hepsini kabul et (${hep.length})</button>`;}
  h+=`<div class="lejant"><span><i></i>${TS("bagimlilik")}</span><span><i class="o"></i>${TS("tuvalOnerisi")}</span><span><i class="k"></i>${TS("sirasiGelmedi")}</span><span><i class="y"></i>Kritik yol</span><span><b class="ink-g">Aa</b>${TS("oneridenGri")}</span><span><b class="ink-k">Aa</b>Senin kararın · %${onayYuzde()} ${TS("insanOnayli")}</span></div>`;
  if(db)h+=`<p class="mono" style="margin-top:10px;font-size:var(--t-2);color:var(--gri2)">Darboğaz: ${esc(dug(db.id).baslik)}</p>`;
  ob.innerHTML=h;
  const sb=$("#secBlok"),d=dug(V.secili),bu=burada();
  if(V.kaynak){const hep=V.kaynak==="*",nd=dug(V.kaynak),ks=hep?Object.keys(KAYNAK):kayOf(nd);
    const isler=k=>S.dugumler.filter(x=>(x.kay||[]).includes(k));
    sb.innerHTML=`<span class="etiket">${hep?TS("projeAlani"):"Kaynaklar · "+esc(nd.baslik)}</span><h2>${hep?TS("buIsleIlgiliHer2"):TS("ilgiliRaporVeArastirma")}</h2>`+
      ks.map(k=>{const x=kayBul(k),b=isler(k);return`<div class="kaynak" data-kk="${esc(k)}"><span class="etiket">${esc(x.tur)}</span><b>${esc(x.ad)}</b>${x.ozet?`<div class="kay-oz">${x.rapor?MASA.md(x.ozet.replace(/^#.*/,"").slice(0,1200)):esc(x.ozet)}</div>`:""}
        <div class="kay-dug">${x.rapor?`<button class="cip" data-tamac="${esc(x.rapor)}">Tam aç</button>`:""}${x.link?`<a class="cip" href="${esc(x.link)}" target="_blank" rel="noopener">Bağlantıyı aç</a>`:""}${!hep?`<button class="cip" data-kaysok="${esc(k)}" title="Bu işle bağını kaldır (kaynak durur)">Bağı kaldır</button>`:""}</div>
        ${hep&&b.length?`<div class="kay-is"><span class="etiket">${TS("bagliIsler")}</span>${b.map(y=>`<button class="cip" data-git="${esc(y.id)}">${esc(y.baslik.slice(0,40))}</button>`).join("")}</div>`:""}</div>`;}).join("")+
      (ks.length?"":`<p>${hep?TS("buProjeyeBagliRapor"):TS("buIseBagliKaynak")}</p>`)+
      (hep?`<div class="alan"><label class="etiket" for="fNot">Proje notu · Markdown · asistan okur</label><textarea id="fNot" rows="4" placeholder="${TS("ornTonSamimiYuz")}">${esc(S.projeNot||"")}</textarea><span class="not-gor" id="notGor"></span></div>`:"")+
      (hep?kuralBlok():"")+`<button class="dug2" style="margin-top:12px" id="kayKapat">Kapat</button>`;
    $("#kayKapat").onclick=()=>{V.kaynak=null;ciz();};
    sb.onclick=e=>{const b=e.target.closest("button");if(!b)return;
      if(b.dataset.tamac){window.raporSecili=b.dataset.tamac;MASA.git("bilgi","raporlar");}
      else if(b.dataset.git){V.kaynak=null;V.secili=b.dataset.git;ciz();}
      else if(b.dataset.kaysok&&nd){nd.kay=(nd.kay||[]).filter(k=>k!==b.dataset.kaysok);toast(TS("bagKaldirildiKaynakProje"));ciz();}};
    if(hep){kuralBagla(sb);ns.notBagla(S,"projeNot",false,"proje");}return;}
  if(!d){const b=uye(V.bakan)||{ad:"",izin:null};
    sb.innerHTML=(bu?`<span class="etiket">${b.ad} ${TS("suAnBuradasin2")}</span><h2>${esc(bu.baslik)}</h2><div class="yap"><span class="etiket">Yapman gereken</span><div>${esc(bu.yap||(bu.yapan?TS("buIsiBitirKaynagini"):TS("buIsKimsesizKendin")))}</div></div><button class="dug2" style="margin-top:10px" id="orayaGit">Oraya git</button>${yolCizHtml(bu)}`
      :`<span class="etiket">${b.ad}</span><h2>${TS("onundeAcikIsYok")}</h2><p>${TS("ajanlarCalisiyorYaDa")}</p>`)+
      (b.izin?`<div class="uyarilar"><div class="uyari gri">Yönetici sana yalnız <b>${b.izin.map(i=>ASAMA[i]).join(", ")}</b> aşamasında yetki verdi. Diğer işler kilitli görünür.</div></div>`:"")+
      (ddAl()[0]?`<div class="ders-tasi" data-test="ders-devri"><span class="etiket">${esc(T("dd_bas"))}</span><p>${esc(ddAl()[0].baslik)}</p><ul>${ddAl()[0].maddeler.slice(0,3).map(m=>`<li>${esc(m.slice(0,160))}</li>`).join("")}</ul><button type="button" class="cip" data-ddtv="al">${esc(T("dd_al"))}</button> <button type="button" class="cip" data-ddtv="gec">${esc(T("dd_gec"))}</button></div>`
        :sonDers()?`<div class="ders-tasi"><span class="etiket">${TS("oncekiIstenDers")}</span><p>${esc(sonDers().ad)}</p><button type="button" class="cip" data-dersac="1">${TS("ac2")}</button></div>`:"")+
      `<p style="margin-top:12px;font-size:var(--t-3)">${TS("birIseTiklaTek")}</p>`;
    const g=$("#orayaGit");if(g)g.onclick=()=>{V.secili=bu.id;ciz();};
    sb.onclick=async e=>{const y=e.target.closest("[data-yol]");if(y&&bu)yolSec(bu,y.dataset.yol);const k=e.target.closest("[data-dersac]");if(k){V.kaynak="*";ciz();}
      const dd=e.target.closest("[data-ddtv]");if(dd&&DD.L[0]){await istek("/api/v2/lesson-handoff",{proje:PID,ders:DD.L[0].ad,karar:dd.dataset.ddtv});toast(T(dd.dataset.ddtv==="al"?"dd_alindi":"dd_gecildi"));DD.L.shift();ciz();}};return;}
  const u=uyarilar(d);
  if(V.canli&&V.canli.id===d.id){sb.innerHTML=`<span class="etiket">${TS("seciliIsCanli")}</span><h2>${esc(d.baslik)}</h2><div class="uyarilar"><div class="uyari" style="border-color:#E8590C">${V.canli.kim} ${TS("suAnBunuDuzenliyor3")}</div></div>`;return;}
  if(kilitli(d)){sb.innerHTML=`<span class="etiket">${TS("seciliIsKilitli")}</span><h2>${esc(d.baslik)}</h2><div class="uyarilar"><div class="uyari gri">${TS("buAlanaYetkinYok3")}</div></div>`;return;}
  const ajan=enIyiAjan(d),yapanAjan=uye(d.yapan)&&uye(d.yapan).tur==="ajan";
  // card back, one column without scrolling (Trello lesson): what, who, when, money, done-when + proof, links, then tools
  const kanT=typeof d.kanit==="string"?d.kanit:"";
  sb.innerHTML=`<span class="etiket">Seçili iş · ${TURLER[d.tur].ad}${d.asama_kaynak==="tahmin"?" · aşaması tahmin":""}</span>
   <div class="alan" style="margin-top:6px"><label class="etiket" for="fBas">${TS("baslik")}</label><input id="fBas" value="${esc(d.baslik)}"></div>
   <div class="iki"><div class="alan"><label class="etiket" for="fYap">Yapan</label><select id="fYap"><option value="">Kimse</option>${UYE.map(x=>`<option value="${x.id}" ${x.id===d.yapan?"selected":""}>${esc(x.ad)} · ${x.tur==="ajan"?"ajan":"insan"}</option>`).join("")}</select></div>
   <div class="alan"><label class="etiket" for="fDur">Durum</label><select id="fDur">${Object.entries(DURUM).map(([k,v])=>`<option value="${k}" ${k===d.durum?"selected":""}>${v}</option>`).join("")}</select></div></div>
   ${modelSat(d)}
   <div class="iki"><div class="alan"><label class="etiket" for="fAs">${TS("asama")}</label><select id="fAs">${ASAMA.map((a,i)=>`<option value="${i}" ${i===d.asama?"selected":""}>${a}</option>`).join("")}</select></div>
   </div>
   <div class="iki"><div class="alan"><label class="etiket" for="fGiz"><input type="checkbox" id="fGiz" ${d.gizli?"checked":""} style="width:auto;margin-right:6px">Gizli iş</label><span class="mono" style="font-size:var(--t-2);color:var(--gri2)">${TS("yalnizYerelModel")}</span></div></div>
   <div class="iki"><div class="alan"><label class="etiket" for="fOlc">${TS("bittiSayilirEger")}</label><textarea id="fOlc" rows="2" placeholder="${TS("kabulOlcutu")}">${esc(d.olcut||"")}</textarea></div>
   <div class="alan"><label class="etiket" for="fKan"><input type="checkbox" id="fKan" ${d.kanit?"checked":""} style="width:auto;margin-right:6px">Kaynak eklendi</label><textarea id="fKanT" rows="2" placeholder="${TS("linkYaDaNe")}">${esc(kanT)}</textarea></div></div>
   <div class="uyarilar">${u.map(x=>`<div class="uyari ${x.t==="hata"?"":x.t}">${esc(x.m)}</div>`).join("")||`<div class="uyari gri" style="border-color:var(--an)">Sorun yok.</div>`}</div>
   ${yolCizHtml(d)}
   ${d.yazan==="ajan"?`<div class="murekkep"><span>${TS("buKartOneridenGeldi")}</span><button type="button" class="dug2" id="fOnay">${TS("onaylaBenimKararim")}</button></div>`:""}
   ${uye(d.yapan)&&uye(d.yapan).tur==="ajan"&&["calisiyor","devralindi"].includes(d.durum)?`<div class="devral-serit"><span class="nokta"></span><span>${esc(uye(d.yapan).ad)} · ${d.durum==="devralindi"?TS("durduIsSende"):esc(d.adim_yazi||TS("calisiyor"))}</span><button type="button" class="dug2" data-arac="devral">${d.durum==="devralindi"?"↺ Geri ver":"⏸ Devral"}</button></div>`:""}
   ${bagliCiz(d)}
   <div class="alan"><label class="etiket" for="fNot">Not · Markdown · ${d.gizli?TS("yalnizYerelModelOkur"):"asistan okur"}</label><textarea id="fNot" rows="3" placeholder="${TS("ornMuzikTelifsizOlsun")}">${esc(d.not||"")}</textarea><span class="not-gor" id="notGor"></span></div>
   ${d.tur==="not"?"":`<div class="alan"><label class="etiket" for="fModel">${TS("buIsteAsistan")}</label>${ns.modelSelect(d)}</div>`}
   <div class="kart-dug">${d.tur!=="uygulama"&&d.tur!=="karar"&&!yapanAjan&&d.durum!=="bitti"&&ajan?`<button class="dug2" id="devret"><span>${esc(ajan.ad)} ${TS("ajaninaDevret")}</span> <span class="mono" style="color:var(--gri)">${ajan.bec.includes(d.bec)?"bu beceride iyi":TS("yukuAz")}</span></button>`:""}
   <button class="dug2" style="border-color:var(--oneri);color:var(--oneri)" id="sefeSor" title="${TS("sohbetBuIsinBaglamiyla")}">${sorDug()}</button>
   ${kayOf(d).length?`<button class="dug2" data-kay="${d.id}">İlgili kaynaklar · ${kayOf(d).length}</button>`:""}
   <button class="dug2" id="telOn" title="${TS("ciktiyiTelefondakiGibiGor")}">${TS("telefondaOnizle")}</button><button class="dug2" id="fBag">${TS("baglantilariKaldir")}</button><button class="dug2" id="fArs">${TS("arsiveKaldir")}</button></div>`;
  const bag=(id,f)=>{const e=$(id);if(e)e.addEventListener("change",f);}; // a field that is not drawn (no sources to link) is skipped
  if(d.kart){["#fBas","#fYap","#fDur"].forEach(s=>{const e=$(s);if(e)e.disabled=true;});const u=$("#secBlok .uyarilar");if(u)u.insertAdjacentHTML("afterbegin",`<div class="uyari gri">${TS("isMotorununKartiBasligi")}</div>`);}
  {const o=$("#fOnay");if(o)o.onclick=()=>{d.yazan="insan";toast(TS("onaylandiArtikSeninKararin"));ciz();};}
  {const v=$("#secBlok [data-arac]");if(v)v.onclick=()=>aracTik(v);}
  bag("#fKay",e=>{const k=e.target.value;if(!k)return;d.kay=[...new Set([...(d.kay||[]),k])];toast(`${TS("baglandi")} ${KAYNAK[k].ad}`);ciz();});
  sb.onclick=e=>{const y=e.target.closest("[data-yol]");if(y)return yolSec(d,y.dataset.yol);if(e.target.closest("#telOn"))return telefonAc(d);const b=e.target.closest("[data-git],[data-gor]");if(!b)return;if(b.dataset.git){V.secili=b.dataset.git;ciz();gorunurYap(dug(V.secili));}else{const [g,id]=b.dataset.gor.split("|");if(g==="cizim"&&id&&V.yanyana&&ns.cizimGoster)return ns.cizimGoster(id);gorunumSec(g);if(g==="pano"&&ns.tahtaSec)ns.tahtaSec(id);if(g==="cizim"&&id&&ns.cizimGoster)ns.cizimGoster(id);}};
  $("#fBas").addEventListener("input",e=>{d.baslik=e.target.value||TS("adsizIs");const h=document.querySelector(`.dugum[data-id="${d.id}"] h4`);if(h)h.textContent=d.baslik;});
  $("#fBas").addEventListener("change",()=>{d.yazan="insan";ciz();}); // a person's own words: dark ink
  bag("#fYap",e=>{d.yapan=e.target.value||null;ciz();});
  bag("#fDur",e=>{d.durum=e.target.value;if(d.durum==="bitti"&&d.kanit)V.yeniMuhur=d.id;kuralCalistir(d,ns.kolOf(d));ciz();});
  bag("#fMal",e=>{d.maliyet=Math.max(0,parseFloat(e.target.value)||0);ciz();});
  bag("#fAs",e=>{d.asama=+e.target.value;d.asama_kaynak="kisi";d.ox=24;d.oy=bosYer(d.asama,24,UST);ciz();});
  bag("#fGiz",e=>{d.gizli=e.target.checked;if(d.gizli&&d.model&&!ns.ASISTAN[d.model]?.yerel)d.model="yerel";ciz();});
  bag("#fKan",e=>{d.kanit=e.target.checked?($("#fKanT").value.trim()||true):false;if(d.kanit&&d.durum==="bitti")V.yeniMuhur=d.id;ciz();});
  bag("#fKanT",e=>{const t=e.target.value.trim();d.kanit=t||($("#fKan").checked?true:false);if(d.kanit&&d.durum==="bitti")V.yeniMuhur=d.id;ciz();});
  bag("#fOlc",e=>{d.olcut=e.target.value.trim();ciz();});
  $("#sefeSor").onclick=()=>ns.sefeSor(d.id);ns.notBagla(d,"not",!!d.gizli,d.id);
  const fm=$("#fModel");if(fm)fm.onchange=e=>{d.model=e.target.value;toast(`${TS("buIsArtik")} ${ns.ASISTAN[d.model].ad} ${TS("ileDusunulur")}`);};
  const dv=$("#devret");if(dv)dv.onclick=()=>{d.yapan=ajan.id;if(d.durum==="sirada"&&gelen(d.id).every(g=>dug(g).durum==="bitti")){d.durum="calisiyor";d.adim_yazi="ajana verildi";}toast(`Devredildi: '${d.baslik}' → ${ajan.ad}. Sahibi yine sensin.`);ciz();};
  $("#fBag").onclick=()=>{S.kenarlar=S.kenarlar.filter(k=>k[0]!==d.id&&k[1]!==d.id);ciz();};
  $("#fArs").onclick=()=>{S.arsiv=(S.arsiv||[]).concat(d);S.dugumler=S.dugumler.filter(x=>x!==d);S.kenarlar=S.kenarlar.filter(k=>k[0]!==d.id&&k[1]!==d.id);V.secili=null;ciz();};
}
// 23 Oct #4 (decision #345): no money shown unless something really costs; a zero amount everywhere said nothing
const tlv=v=>v?tl(v):"";
// Tur 1 (#345): the money strip left the screen; the amounts stay in the canvas data (hesap()) for later
function nefesCiz(){}
// budget breath from the cards themselves: spent = finished cards (their real amount if known), planned = all cards
function hesap(){const plan=S.dugumler.reduce((s,d)=>s+(+d.maliyet||0),0),harcanan=S.dugumler.filter(d=>d.durum==="bitti").reduce((s,d)=>s+(d.harcanan!=null?+d.harcanan:+d.maliyet||0),0);return{plan,harcanan,tavan:S.tavan??null};}
const tavan=()=>S.tavan??null;

// the empty project: the desk's one empty-state pattern (Tur 3 §3.5), on the canvas and in the list
const bosHtml=()=>window.bosDurum?bosDurum({cumle:TS("buProjedeHenuzIs"),eylem:`<div class="bos-cumle" data-rota="bos-cumle" style="display:flex;gap:6px;flex-wrap:wrap;justify-content:center"><input data-boscumle="1" aria-label="${esc(TS("bosCumleBas"))}" placeholder="${esc(TS("bosCumleBas"))}" style="min-width:min(320px,100%)"><button type="button" class="dug kucuk" data-boscumlegit="1">${TS("bosCumleDug")}</button><button type="button" class="dug ikinci kucuk" data-bosekle="1">${TS("ilkIsiEkle")}</button></div>`,yardim:TS("sagdakiPalettenSurukleN2")}):`<b>${TS("buProjedeHenuzIs")}</b><span>${TS("sagdakiPalettenSurukleN2")}</span>`;
function listeCiz(z){
  if(!S.dugumler.length){$("#liste").innerHTML=bosHtml();return;}
  const bu=burada();let h="";ASAMA.forEach((a,i)=>{const sut=S.dugumler.filter(d=>d.asama===i).sort((x,y)=>x.y-y.y);if(!sut.length)return;
    h+=`<div class="asama-grup"><h3>${a}<small>${sut.filter(d=>d.durum==="bitti").length}/${sut.length} bitti</small></h3>`;
    sut.forEach(d=>{const u=uyarilar(d);
      h+=`<div class="satir ${u.some(x=>x.t==="hata")?"sorun":""} ${bu&&bu.id===d.id?"burada":""} ${kilitli(d)?"kilitli":""}" data-id="${d.id}" tabindex="0" style="cursor:pointer"><span class="bas">${bu&&bu.id===d.id?`<span class="pin-l">${TS("suAnBuradasin3")} ${esc(d.yap||TS("siraSende"))}</span>`:""}${esc(d.baslik)}<br><span class="etiket">${TURLER[d.tur].ad}${z.yol.has(d.id)?" · "+TS("kritikYol"):""}</span></span>
      <span class="durh cip">${d.kart_durum==="kilitli"?TS("kilitliKart"):d.kart&&d.kart_durum==="hazir"?TS("hazirKart"):DURUM[d.durum]}</span>
      <span class="kimh">${d.kart?(k=>!["bitti","arsiv"].includes(d.kart_durum)?`<button type="button" class="cip ata-cip" data-lata="${d.id}" aria-label="${TS("ata2")} ${esc(k.ad)}" title="${TS("ata2")}">${kisiAv(k,16)}<span>${esc(k.ad)}</span><span aria-hidden="true">▾</span></button>`:`<span class="cip ata-cip">${kisiAv(k,16)}<span>${esc(k.ad)}</span></span>`)(ajanOf(d)||sahipOf(d)):d.tur==="uygulama"?'<span class="cip">'+TS("bagliUygulama")+'</span>':`<select data-ata="${d.id}" aria-label="Yapan"><option value="">Kimse</option>${UYE.map(x=>`<option value="${x.id}" ${x.id===d.yapan?"selected":""}>${x.ad}</option>`).join("")}</select>`}</span>
      <span class="uyh">${u.map(x=>`<span class="cip ${x.t==="hata"?"hata":x.t==="sari"?"sari":""}">${esc(UYARI_AD[x.k]||x.k)}</span>`).join(" ")}</span>
      <span class="sag mono">${tlv(d.maliyet)}${uye(d.yapan)&&uye(d.yapan).tur==="ajan"&&["calisiyor","devralindi"].includes(d.durum)?`<button type="button" class="cip" data-ldevral="${d.id}">${d.durum==="devralindi"?"Geri ver":"Devral"}</button>`:""}</span></div>`;});
    h+=`</div>`;});
  $("#liste").innerHTML=h;
}

/* ---------- interaction ---------- */
const kap=$("#tuvalKap"),dunyaEl=$("#dunya");
function donustur(){dunyaEl.style.transform=`translate(${V.tx}px,${V.ty}px) scale(${V.olcek})`;dunyaEl.style.setProperty("--olcek",V.olcek);$("#yuzde").textContent=Math.round(V.olcek*100)+"%";seritBasKonum();
  const uz=V.olcek<UZAK;if(uz!==dunyaEl.classList.contains("uzak"))ciz();else haritaCiz();}
function dunyaNokta(cx,cy){const r=kap.getBoundingClientRect();return[(cx-r.left-V.tx)/V.olcek,(cy-r.top-V.ty)/V.olcek];}
function yakinlas(k,cx,cy){const r=kap.getBoundingClientRect();cx??=r.left+r.width/2;cy??=r.top+r.height/2;
  const[wx,wy]=dunyaNokta(cx,cy);V.olcek=Math.min(1.8,Math.max(.3,V.olcek*k));V.tx=cx-r.left-wx*V.olcek;V.ty=cy-r.top-wy*V.olcek;donustur();}
function hayalGor(r=kap.getBoundingClientRect(),sag=70){const hay=hayaletKonum();if(!hay||!hay.ds.length)return; // a board too wide to fit left the proposal under the palette: it waits on screen, never past the edge (owner 26 Oct)
  const g0=Math.min(...hay.ds.map(d=>d.x)),g1=Math.max(...hay.ds.map(d=>d.x+NW)),gor=r.width-sag-20;
  if(V.tx+g1*V.olcek>gor)V.tx=Math.max(gor-g1*V.olcek,10-g0*V.olcek);
  const y0=Math.min(...hay.ds.map(d=>d.y)),y1=Math.max(...hay.ds.map(d=>d.y+NH)),alt=r.height-110; // the zoom bar sits on the bottom
  if(V.ty+y1*V.olcek>alt)V.ty=Math.max(alt-y1*V.olcek,40-y0*V.olcek);}
function sigdir(){const r=kap.getBoundingClientRect(),hay=hayaletKonum(),hep=S.dugumler.concat(hay?hay.ds:[]),w=Math.max(toplamW(),...hep.map(d=>d.x+NW+20)),h=Math.max(400,...hep.map(d=>d.y+NH))+90,sag=(($("#palet")||{}).offsetWidth||46)+24; // the palette is on the right, cards never sit under it
  V.olcek=Math.min(1.15,Math.max(.63,Math.min((r.width-sag-30)/w,(r.height-90)/h))); /* below .63 is the far view; fit always shows the work */V.tx=Math.max(10,(r.width-sag-w*V.olcek)/2);V.ty=10;
  hayalGor(r,sag);
  donustur();}
// inertia: on release it glides at the last speed and stops with friction (the Excalidraw/Miro/tldraw feel). When other code changes the view (Fit, a click on the map) it stops by itself.
function atalet(iz,al,ver,t1){ // t1 = the release event's timeStamp: a busy main thread at release must not eat the glide
  if(iz.length<2||matchMedia("(prefers-reduced-motion: reduce)").matches)return null;
  const s=iz[iz.length-1],o=iz.find(q=>s.t-q.t<=90)||iz[0],dt=s.t-o.t;if(dt<=0||(t1||performance.now())-s.t>70)return null; // no glide when released after stopping
  let vx=(s.x-o.x)/dt,vy=(s.y-o.y)/dt;const h=Math.hypot(vx,vy);if(h<.15)return null;if(h>4){vx*=4/h;vy*=4/h;}
  let[x,y]=al(),onc=performance.now(),id=0;const a={canli:true,dur(){cancelAnimationFrame(id);a.canli=false;}};
  const kare=t=>{const[cx,cy]=al();if(Math.abs(cx-x)>.5||Math.abs(cy-y)>.5){a.canli=false;return;}
    const d=Math.min(48,Math.max(0,t-onc));onc=t;x+=vx*d;y+=vy*d;const f=Math.pow(.94,d/16);vx*=f;vy*=f;ver(x,y);
    if(Math.hypot(vx,vy)<.02){a.canli=false;return;}id=requestAnimationFrame(kare);};
  id=requestAnimationFrame(kare);return a;}
const izEkle=(iz,e)=>{iz.push({x:e.clientX,y:e.clientY,t:e.timeStamp});if(iz.length>8)iz.shift();};
// wheel: the mouse wheel zooms step by step; on a touchpad two fingers (horizontal part) or Shift+wheel scroll; pinch (Ctrl+wheel) zooms smoothly
function tekerlek(e){if(!e.ctrlKey&&(e.shiftKey||e.deltaX))return{kay:e.deltaX||e.deltaY,kayY:e.shiftKey?0:e.deltaY};
  return{k:e.ctrlKey?Math.exp(-Math.max(-50,Math.min(50,e.deltaY))*.006):(e.deltaY<0?1.1:1/1.1)};}
kap.addEventListener("wheel",e=>{if(e.target.closest(".palet"))return; /* the palette scrolls inside itself */e.preventDefault();if(V.atalet)V.atalet.dur();
  const t=tekerlek(e);if(t.kay!==undefined){V.tx-=t.kay;V.ty-=t.kayY;donustur();return;}yakinlas(t.k,e.clientX,e.clientY);},{passive:false});

let is=null; // active drag
/* Drag rules (21 Oct, real mouse lesson):
   - text selection and the browser's own drag and drop are off on the canvas: the faded "ghost copy" and the double title came from them
   - pressing on a piece of work moves only that work; the canvas pans only on empty space, with the middle button or Space+drag
   - movement runs once per frame with requestAnimationFrame; the layout is never recomputed during a drag
   - on release the work stays inside its lane; other lanes and work do not move */
let bosluk=false;
addEventListener("keydown",e=>{if(!ODA.acik||V.g!=="tuval")return;if(e.code==="Space"&&!e.repeat&&!(e.target.matches&&e.target.matches("input,select,textarea,button,.dugum"))){bosluk=true;kap.classList.add("bosluk-tus");e.preventDefault();}});
addEventListener("keyup",e=>{if(!ODA.acik)return;if(e.code==="Space"){bosluk=false;kap.classList.remove("bosluk-tus");}});
kap.addEventListener("dragstart",e=>e.preventDefault());
kap.addEventListener("selectstart",e=>e.preventDefault());
kap.addEventListener("auxclick",e=>{if(e.button===1)e.preventDefault();});
const MIKNATIS=40; // screen pixels: a thread end this close to an input snaps to it
kap.addEventListener("pointerdown",e=>{
  {const a=document.activeElement;if(a&&a!==document.body&&a.closest&&a.closest("#cizim"))a.blur();} // "Side by side": a click on the canvas takes the keys back from the notebook
  if(V.atalet){V.atalet.dur();V.atalet=null;} // a touch while gliding stops it
  if(is)surukBitir(e,true); // clean up if the previous drag was left half done
  if(e.target.closest(".bos-tuval,.yakin-ipucu,.ekip,.menu,.palet,.harita,.dugum-arac,.grup-ad,.sablon-cip,.coklu-bar,.ayrinti"))return;
  if(e.button===1||(e.button===0&&bosluk)){e.preventDefault();is={t:"kaydir",sx:e.clientX,sy:e.clientY,tx:V.tx,ty:V.ty,oynadi:true};kap.classList.add("suruk");try{kap.setPointerCapture(e.pointerId);}catch(_){}return;}
  if(e.button!==0)return;
  if(e.target.closest("button"))return;
  e.preventDefault();
  const vur=e.target.closest(".vur");
  if(vur){if(e.altKey){S.kenarlar=S.kenarlar.filter(k=>!(k[0]===vur.dataset.a&&k[1]===vur.dataset.b));V.kenar=null;toast(TS("baglantiKaldirildiAltTik"));ciz();return;}
    V.kenar=[vur.dataset.a,vur.dataset.b];V.secili=null;V.kaynak=null;ciz();return;}
  const cik=e.target.closest(".port.cikis"),gir=e.target.closest(".port.giris"),el=e.target.closest(".dugum:not(.hayal)");
  // "Link" from the right-click menu or the multi-select bar: the next card clicked is linked after the chosen one
  if(V.baglaModu&&el){const a=V.baglaModu;V.baglaModu=null;kap.classList.remove("bagla-modu");const r=baglaDene(a,el.dataset.id);toast(r==="tamam"?`Bağlandı: '${dug(el.dataset.id).baslik}' artık '${dug(a).baslik}' işini bekliyor`:r==="dongu"?TS("baglanmadiBuBaglantiDongu"):TS("buBaglantiZatenVar"));ciz();return;}
  if(V.baglaModu&&!el){V.baglaModu=null;kap.classList.remove("bagla-modu");toast(TS("baglamaBirakildi"));}
  // multi-select (tuval-n8n-kullanim §6 #7): Shift+click adds or removes a card; Shift+drag on empty space draws a box
  if(el&&e.shiftKey&&!cik&&!gir){const id=el.dataset.id;V.coklu=V.coklu||new Set();if(V.secili&&!V.coklu.size)V.coklu.add(V.secili);V.coklu.has(id)?V.coklu.delete(id):V.coklu.add(id);V.secili=V.coklu.size===1?[...V.coklu][0]:null;ciz();return;}
  if(!el&&e.shiftKey&&!e.target.closest(".vur")){const[wx,wy]=dunyaNokta(e.clientX,e.clientY);is={t:"kutu",wx,wy,sx:e.clientX,sy:e.clientY,oynadi:false};try{kap.setPointerCapture(e.pointerId);}catch(_){}return;}
  if(el&&kilitli(dug(el.dataset.id))){V.secili=el.dataset.id;ciz();toast("Bu alana yetkin yok: kilitli");return;}
  if(el&&V.canli&&V.canli.id===el.dataset.id){V.secili=el.dataset.id;ciz();toast(`${V.canli.kim} ${TS("suAnBunuDuzenliyor")}`);return;}
  if(cik)is={t:"bagla",a:el.dataset.id};
  else if(gir&&gelen(el.dataset.id).length){ // grab the end of an existing link: it comes off, move it to another input
    const a=gelen(el.dataset.id).slice(-1)[0],b=el.dataset.id;S.kenarlar=S.kenarlar.filter(k=>!(k[0]===a&&k[1]===b));
    is={t:"bagla",a,koptu:[a,b]};ciz();}
  else if(gir)is={t:"bagla",a:null,ters:el.dataset.id}; // a thread backwards from an empty input: dropped on an output, it connects
  else if(el){const d=dug(el.dataset.id),[wx,wy]=dunyaNokta(e.clientX,e.clientY);is={t:"tasi",d,el,dx:wx-d.x,dy:wy-d.y,sx:e.clientX,sy:e.clientY,oynadi:false,on:V.oneriAcik?oneriler():[]};}
  else{is={t:"kaydir",sx:e.clientX,sy:e.clientY,tx:V.tx,ty:V.ty,oynadi:false};kap.classList.add("suruk");}
  if(is&&is.t==="bagla"){is.on=V.oneriAcik?oneriler():[];is.sx=e.clientX;is.sy=e.clientY;is.oynadi=false;}
  try{kap.setPointerCapture(e.pointerId);}catch(_){}
});
function mikn(i){document.querySelectorAll(".serit").forEach(s=>s.classList.toggle("mikn",+s.dataset.i===i));}
// the input nearest the thread end (magnet) or the work under the pointer
function girisBul(cx,cy,haric){
  const[wx,wy]=dunyaNokta(cx,cy);let en=null,ed=MIKNATIS/V.olcek;
  S.dugumler.forEach(d=>{if(d.id===haric||d.tur==="not"||katli(d.asama)||kilitli(d))return;const px=d.x-1,py=d.y+NH/2,u=Math.hypot(px-wx,py-wy);if(u<ed){ed=u;en=d;}});
  if(en)return{id:en.id,yakala:true};
  const h=altindaki(cx,cy);return h&&h!==haric?{id:h,yakala:false}:null;}
function cikisBul(cx,cy,haric){const[wx,wy]=dunyaNokta(cx,cy);let en=null,ed=MIKNATIS/V.olcek;
  S.dugumler.forEach(d=>{if(d.id===haric||d.tur==="not"||katli(d.asama)||kilitli(d))return;const u=Math.hypot(d.x+NW+1-wx,d.y+NH/2-wy);if(u<ed){ed=u;en=d;}});return en&&en.id;}
function adim(){if(!is)return;is.raf=0;const e=is.son;if(!e)return;
  if(is.t==="kutu"){const[wx,wy]=dunyaNokta(e.x,e.y);let k=$("#secKutu");if(!k){k=document.createElement("div");k.id="secKutu";k.className="sec-kutu";$("#dunya").appendChild(k);}
    is.x0=Math.min(is.wx,wx);is.y0=Math.min(is.wy,wy);is.x1=Math.max(is.wx,wx);is.y1=Math.max(is.wy,wy);k.style.cssText=`left:${is.x0}px;top:${is.y0}px;width:${is.x1-is.x0}px;height:${is.y1-is.y0}px`;return;}
  if(is.t==="kaydir"){V.tx=is.tx+e.x-is.sx;V.ty=is.ty+e.y-is.sy;donustur();}
  else if(is.t==="tasi"){KOK.querySelectorAll(".dugum-arac,.kenar-tik").forEach(x=>x.style.display="none");const[wx,wy]=dunyaNokta(e.x,e.y);is.d.x=wx-is.dx;is.d.y=wy-is.dy;is.el.style.left=is.d.x+"px";is.el.style.top=is.d.y+"px";mikn(asamaBul(is.d.x+NW/2));kenarYenile(is.on);}
  else if(is.t==="bagla"){const[wx,wy]=dunyaNokta(e.x,e.y);let sx,sy,ex=wx,ey=wy;
    document.querySelectorAll(".port.giris.parla").forEach(p=>p.classList.remove("parla"));temizHedef();
    if(is.ters){const B=dug(is.ters),c=cikisBul(e.x,e.y,is.ters);is.hedef=c;if(c){const A=dug(c);sx=A.x+NW+1;sy=A.y+NH/2;}else{sx=wx;sy=wy;}ex=B.x-1;ey=B.y+NH/2;}
    else{const A=dug(is.a);sx=A.x+NW+1;sy=A.y+NH/2;const h=girisBul(e.x,e.y,is.a);is.hedef=h&&h.id;
      if(h){const B=dug(h.id),el=document.querySelector(`.dugum[data-id="${h.id}"]`);if(el){el.classList.add("hedef");const pg=el.querySelector(".port.giris");if(pg)pg.classList.add("parla");}ex=B.x-1;ey=B.y+NH/2;}}
    const c=Math.max(40,Math.abs(ex-sx)/2);
    V.gecici=`<path d="M${sx},${sy} C${sx+c},${sy} ${ex-c},${ey} ${ex},${ey}" fill="none" style="stroke:var(--an)" stroke-width="2.5"/><circle cx="${ex}" cy="${ey}" r="4" style="fill:var(--an)"/>`;
    kenarYenile(is.on);}}
kap.addEventListener("pointermove",e=>{V.imlec=dunyaNokta(e.clientX,e.clientY);if(is&&is.t==="kutu"){if(!is.oynadi&&Math.abs(e.clientX-is.sx)+Math.abs(e.clientY-is.sy)>4)is.oynadi=true;is.son={x:e.clientX,y:e.clientY};if(!is.raf)is.raf=requestAnimationFrame(adim);return;}
  if(!is)return;
  if(!is.oynadi&&Math.abs(e.clientX-is.sx)+Math.abs(e.clientY-is.sy)>4)is.oynadi=true;
  if(is.t!=="bagla"&&!is.oynadi)return;
  is.son={x:e.clientX,y:e.clientY};if(is.t==="kaydir")izEkle(is.iz||(is.iz=[]),e);if(!is.raf)is.raf=requestAnimationFrame(adim);
});
function surukBitir(e,iptal){
  if(!is)return;const s=is;if(s.raf){cancelAnimationFrame(s.raf);s.raf=0;}if(!iptal&&s.son&&(s.t!=="kaydir"||s.oynadi))adim();is=null;kap.classList.remove("suruk");mikn(-1);
  document.querySelectorAll(".port.giris.parla").forEach(p=>p.classList.remove("parla"));temizHedef();V.gecici="";
  if(s.t==="kutu"){const k=$("#secKutu");if(k)k.remove();if(iptal||!s.oynadi)return;
    const L=S.dugumler.filter(d=>!katli(d.asama)&&d.x<s.x1&&d.x+NW>s.x0&&d.y<s.y1&&d.y+NH>s.y0).map(d=>d.id);V.coklu=new Set([...(V.coklu||[]),...L]);V.secili=V.coklu.size===1?L[0]:null;ciz();return;}
  if(iptal){if(s.koptu)S.kenarlar.push(s.koptu);ciz();return;}
  if(s.t==="kaydir"&&!s.oynadi&&(V.kenar||V.secili||(V.coklu&&V.coklu.size))){V.kenar=null;V.secili=null;V.coklu=null;ciz();}
  if(s.t==="kaydir"&&s.oynadi&&s.iz)V.atalet=atalet(s.iz,()=>[V.tx,V.ty],(x,y)=>{V.tx=x;V.ty=y;donustur();},e.timeStamp);
  if(s.t==="tasi"){if(!s.oynadi){V.secili=s.d.id;V.coklu=null;V.kenar=null;V.kaynak=null;ciz();
      // a second click on the same card within 450 ms = double-click (the redraw after the first click replaces the element,
      // so the browser's own dblclick never fires): detail panel, on a note = rename
      const t=performance.now(),cift=V.sonTik&&V.sonTik.id===s.d.id&&t-V.sonTik.t<450;V.sonTik=cift?null:{id:s.d.id,t};
      if(cift){if(s.d.tur==="not"){if(ns.yenidenAdlandir)ns.yenidenAdlandir(s.d.id);}else if(ns.ayrintiAc)ns.ayrintiAc(s.d.id);}}else{
      // work stays exactly where it is dropped (it may overflow the lane edge; the lane width does not change); within 10px of a column it aligns
      const yeni=asamaBul(s.d.x+NW/2);let ox=s.d.x-LX[yeni];
      const kol=Math.round((ox-24)/LW);if(kol>=0&&Math.abs(ox-(24+kol*LW))<10)ox=24+kol*LW;
      if(yeni!==s.d.asama)toast(`'${s.d.baslik}' artık ${ASAMA[yeni]} ${TS("asamasinda")}`);
      s.d.asama=yeni;s.d.asama_kaynak="kisi";s.d.ox=ox;s.d.oy=Math.max(64,s.d.y);ciz();}}
  if(s.t==="bagla"){
    if(s.ters){if(s.hedef){const r=baglaDene(s.hedef,s.ters);toast(r==="tamam"?`Bağlandı: '${dug(s.ters).baslik}' artık '${dug(s.hedef).baslik}' işini bekliyor`:r==="dongu"?TS("baglanmadiDonguOlur"):TS("buBaglantiZatenVar"));}ciz();return;}
    const h=s.hedef;
    if(h&&kilitli(dug(h)))toast(TS("baglanmadiHedefIsKilitli"));
    else if(h&&h!==s.a){const r=baglaDene(s.a,h);if(r!=="tamam"&&s.koptu)S.kenarlar.push(s.koptu);
      toast(r==="tamam"?(s.koptu&&s.koptu[1]!==h?`Bağlantı taşındı: '${dug(h).baslik}'`:`Bağlandı: '${dug(h).baslik}' artık '${dug(s.a).baslik}' işini bekliyor`):r==="dongu"?TS("baglanmadiBuBaglantiDongu"):TS("buBaglantiZatenVar"));}
    ciz();
    if(!h&&s.koptu){toast(TS("baglantiKaldirildiCtrlZ"));return;}
    // dropped on empty space: the search palette opens right there, and the chosen work arrives linked there
    if(!h&&s.son&&s.oynadi){const[wx,wy]=dunyaNokta(s.son.x,s.son.y);menuAc(s.son.x+10,s.son.y-24,dug(s.a),{wx,wy});}}
}
kap.addEventListener("pointerup",e=>surukBitir(e,false));
kap.addEventListener("pointerover",e=>{if(is)return;const el=e.target.closest(".dugum:not(.hayal):not(.notk),.dugum-arac");uzerine(el?el.dataset.id:null);});
kap.addEventListener("pointerleave",()=>uzerine(null));
// double-click = detail panel (input | work | output), on a note or a group name = rename; right-click = the card menu (n8n click language)
kap.addEventListener("dblclick",e=>{const g=e.target.closest("[data-grupad]");if(g)return ns.grupAdlandir&&ns.grupAdlandir(g.dataset.grupad);});
kap.addEventListener("contextmenu",e=>{if(e.target.closest(".menu,.ayrinti"))return;e.preventDefault();const el=e.target.closest(".dugum:not(.hayal)");
  if(el){if(!(V.coklu&&V.coklu.has(el.dataset.id))){V.secili=el.dataset.id;V.coklu=null;ciz();}return ns.sagMenu&&ns.sagMenu(el.dataset.id,e.clientX,e.clientY);}
  const[wx,wy]=dunyaNokta(e.clientX,e.clientY);menuAc(e.clientX,e.clientY,null,{wx:wx-NW/2,wy});});
kap.addEventListener("pointercancel",e=>surukBitir(e,true));
function kenarYenile(onH){ // while dragging only redraw the lines (the suggestion list is computed once at drag start)
  const svg=$("#kenarlar");const on=onH||(V.oneriAcik?oneriler():[]);
  const paths=svg.querySelectorAll("path.ince");let i=0;
  S.kenarlar.forEach(([a,b])=>{if(paths[i])paths[i].setAttribute("d",yolCiz(dug(a),dug(b)));i++;});
  on.filter(o=>o.tur==="kenar").forEach(o=>{if(paths[i]&&dug(o.a)&&dug(o.b))paths[i].setAttribute("d",yolCiz(dug(o.a),dug(o.b)));i++;});
  svg.querySelectorAll("path.vur").forEach(p=>{const A=dug(p.dataset.a),B=dug(p.dataset.b);if(A&&B)p.setAttribute("d",yolCiz(A,B));});
  svg.querySelectorAll(".gec").forEach(p=>p.remove());
  if(V.gecici)svg.insertAdjacentHTML("beforeend",V.gecici.replace(/<(path|circle)/g,'<$1 class="gec"'));
  document.querySelectorAll(".kabul").forEach(b=>{const o=on.find(x=>x.id===b.dataset.o);if(o&&dug(o.a)&&dug(o.b)){const m=orta(dug(o.a),dug(o.b));b.style.left=m[0]+"px";b.style.top=m[1]+"px";}});
  const kd=document.querySelector(".kenar-dug");if(kd&&V.kenar&&dug(V.kenar[0])&&dug(V.kenar[1])){const m=orta(dug(V.kenar[0]),dug(V.kenar[1]));kd.style.left=m[0]+"px";kd.style.top=m[1]+"px";}
}
function altindaki(x,y){const el=document.elementFromPoint(x,y);const d=el&&el.closest(".dugum");return d?d.dataset.id:null;}
function hedefIsaretle(x,y,haric){temizHedef();const h=altindaki(x,y);if(h&&h!==haric)document.querySelector(`.dugum[data-id="${h}"]`).classList.add("hedef");}
function temizHedef(){document.querySelectorAll(".dugum.hedef").forEach(e=>e.classList.remove("hedef"));}

// buttons inside a node and accepting a suggestion
KOK.addEventListener("click",e=>{
  const b=e.target.closest("button");if(!b||b.closest("#cizim,#kanban,#pano,.gorunum,.ust-daha-ic"))return;
  const el=b.closest(".dugum"),d=el&&dug(el.dataset.id);
  if(b.dataset.k==="karar"&&ns.ayrintiAc){V.secili=d.id;ciz();return ns.ayrintiAc(d.id);} // the card's "Yours · waiting for approval" opens the decision in the panel; a click never decides by accident
  if(b.dataset.k==="karar"){if((d.secenekler&&d.secenekler.length)||(d.secim&&d.secim.length)){kararMenu(b,d);return;}d.durum="bitti";d.kanit=true;V.yeniMuhur=d.id;toast(`Karar verildi: ${d.baslik}. Bekleyen işler açıldı.`);ciz();}
  else if(b.dataset.k==="devral"){d.durum=d.durum==="devralindi"?"calisiyor":"devralindi";toast(d.durum==="devralindi"?TS("ajanDurduIsSende"):TS("ajanSeninDuzeltmenleSuruyor"));ciz();}
  else if(b.dataset.k==="arti"){const r=b.getBoundingClientRect();menuAc(r.right+6,r.top,d);}
  else if(b.dataset.ac){V.ac.add(+b.dataset.ac);ciz();sigdir();}
  else if(b.dataset.arac)aracTik(b);
  else if(b.dataset.grupcoz){S.gruplar=(S.gruplar||[]).filter(g=>g.id!==b.dataset.grupcoz);toast(TS("grupCozulduIslerYerinde"));ciz();}
  else if(b.dataset.ksil){S.kenarlar=S.kenarlar.filter(k=>!(k[0]===V.kenar[0]&&k[1]===V.kenar[1]));V.kenar=null;toast(TS("baglantiKaldirildiCtrlZ"));ciz();}
  else if(b.dataset.kekle){const r=b.getBoundingClientRect();menuAc(r.right+8,r.top,null,{araya:V.kenar});}
  else if(b.dataset.kay){V.kaynak=b.dataset.kay;V.secili=b.dataset.kay;ciz();}
  else if(b.dataset.o){const o=oneriler().find(x=>x.id===b.dataset.o);if(o){oneriUygula(o);toast(TS("oneriUygulandi"));ciz();}}
  else if(b.dataset.g){S.gizlenen.push(b.dataset.g);(S.gecT=S.gecT||{})[b.dataset.g]=Date.now();toast(TS("gecildiBirHaftaBu"));ciz();}
  else if(b.id==="hepsi"){oneriler().forEach(oneriUygula);toast(TS("butunOnerilerUygulandi"));ciz();}
});
/* node kinds: the palette, the search palette and "Tell the canvas" share one list */
const TIP={
  is:{ad:"İş",ik:"■",ac:"genel görev",ara:"is gorev task"},
  ajan:{ad:"Ajan işi",ik:"◇",ac:"ajan yapar",ara:"ajan ai yz yapay zeka bot otomatik"},
  insan:{ad:"İnsan işi",ik:"●",ac:"bir kişi yapar",ara:"insan kisi ekip ben"},
  karar:{ad:"Karar",ik:"◆",ac:"onay sende",ara:"karar onay secim if dal"},
  kanit:{ad:"Kaynak",ik:"✓",ac:"ekran görüntüsü",ara:"kanit test kontrol dogrula"},
  butce:{ad:"Onay kapısı",ik:"◈",ac:"sormadan başlamaz",ara:"onay kapi izin sor buyuk geri alinamaz butce"},
  Drive:{ad:"Google Drive",ik:"⇄",ac:"uygulama",ara:"drive google dosya klasor",uyg:1},
  GitHub:{ad:"GitHub",ik:"⇄",ac:"uygulama",ara:"github git kod depo",uyg:1},
  Takvim:{ad:"Takvim",ik:"⇄",ac:"uygulama",ara:"takvim calendar gun tarih",uyg:1},
  not:{ad:"Yapışkan not",ik:"✎",ac:"asistan okur",ara:"not yapiskan memo hatirlatma"},
  Instagram:{ad:"Instagram planı",ik:"⇄",ac:"taslak, yayını sen",ara:"instagram ig reels paylasim plan sosyal",uyg:1},
};
const trk=t=>t.toLocaleLowerCase("tr").replace(/ı/g,"i").replace(/ğ/g,"g").replace(/ü/g,"u").replace(/ş/g,"s").replace(/ö/g,"o").replace(/ç/g,"c");
function tipVeri(k){const t=TIP[k],uyg=t.uyg?k:null;
  if(k==="not")return{tur:"not",baslik:"Not: buraya yaz",not:"",yapan:null,durum:"sirada",maliyet:0,gun:0,bec:""};
  return{tur:uyg?"uygulama":k==="ajan"||k==="insan"?"is":k,uyg,...(k==="is"?{tip:"is"}:{}),
    baslik:uyg?(k==="Instagram"?TS("instagramPlaniTaslakYayini"):t.ad+" · bağlantı"):k==="karar"?"Yeni karar":k==="kanit"?TS("kaynakEkranGoruntusu"):k==="butce"?TS("onayKapisi"):k==="ajan"?TS("yeniAjanIsi"):k==="insan"?TS("yeniInsanIsi"):TS("yeniGorev"),
    yapan:k==="ajan"?esle("yazar","yazi"):uyg?null:benUye().id, // a new card belongs to the person (owner feedback 22 Oct)
    sahip:uyg?undefined:benUye().id,durum:uyg?"bitti":"sirada",maliyet:k==="ajan"?.2:0,gun:uyg?0:1,bec:k==="kanit"?"test":k==="ajan"?"yazi":""};}
// new node: at a point (wx,wy), after a piece of work (source) or in the middle of a link (between)
function yeniDugum(k,o={}){
  const v=tipVeri(k);let as,ox,oy;
  if(o.araya){const A=dug(o.araya[0]),B=dug(o.araya[1]);o.wx=(A.x+B.x+NW)/2-NW/2;o.wy=(A.y+B.y)/2+NH/2;}
  if(o.wx!=null){as=asamaBul(o.wx+NW/2);ox=Math.max(8,o.wx-LX[as]);oy=Math.max(64,o.wy-NH/2);}
  else if(o.kaynak){as=Math.min(ASAMA.length-1,o.kaynak.asama+(o.kaynak.asama<3?1:0));ox=as===o.kaynak.asama?(o.kaynak.ox??24)+LW:24;oy=bosYer(as,ox,o.kaynak.oy??UST);}
  else{const r=kap.getBoundingClientRect(),[cx]=dunyaNokta(r.left+r.width/2,r.top+r.height/2);as=Math.min(asamaBul(cx),ASAMA.length-1);ox=24;oy=bosYer(as,24,UST);} // where the person is looking
  const yeni={id:"n"+(S.sayac++),asama:as,ox,oy,...v};S.dugumler.push(yeni);
  if(o.araya){S.kenarlar=S.kenarlar.filter(x=>!(x[0]===o.araya[0]&&x[1]===o.araya[1]));baglaDene(o.araya[0],yeni.id);baglaDene(yeni.id,o.araya[1]);V.kenar=null;}
  else if(o.kaynak)baglaDene(o.kaynak.id,yeni.id);
  V.secili=yeni.id;V.kaynak=null;menuKapat();ciz();
  // bug hunt O3: the new card comes into view and its title is ready to type (on the card when no panel is open)
  gorunurYap(yeni);if(!o.sessiz)setTimeout(()=>{const i=$("#fBas");if(i&&i.getClientRects().length){i.focus();i.select();}else if(ns.yenidenAdlandir)ns.yenidenAdlandir(yeni.id);},0);
  return yeni;
}
function menuAc(x,y,kaynak,o={}){
  menuKapat();if(ns.ayrintiKapat)ns.ayrintiKapat();const m=document.createElement("div");m.className="menu";m.id="tvMenu";
  const on=(S.menu||[]).filter(k=>TIP[k]),sec=[...on,...Object.keys(TIP).filter(k=>!on.includes(k))];if(kaynak&&!o.araya&&o.wx==null)sec.unshift("dal"); // the template's kinds first
  m.innerHTML=`<div class="etiket" style="padding:6px 10px">${o.araya?"Araya ekle":kaynak?"Sonrasına ekle · "+esc(kaynak.baslik.slice(0,22)):"Tuvale ekle"}</div><input id="menuAra" placeholder="Ara: ajan, karar, drive, github…" aria-label="${TS("dugumAra")}" autocomplete="off"><div class="liste" role="listbox"></div>`;
  const liste=m.querySelector(".liste"),ara=m.querySelector("input");
  const doldur=()=>{const q=trk(ara.value.trim());
    const g=sec.filter(k=>k==="dal"?!q||"dal paralel alternatif".includes(q):!q||trk(TIP[k].ad).includes(q)||TIP[k].ara.split(" ").some(w=>w.startsWith(q)));
    liste.innerHTML=g.map((k,i)=>k==="dal"?`<button data-ekle="dal" class="${i?"":"ilk"}"><span class="ikon">⑂</span>${TS("yaninaDalAc")}<small>${TS("birlesir")}</small></button>`
      :`<button data-ekle="${k}" class="${TIP[k].uyg?"uyg ":""}${i?"":"ilk"}"><span class="ikon">${TIP[k].ik}</span>${TIP[k].ad}<small>${TIP[k].ac}</small></button>`).join("")||`<div class="bos-sonuc">${TS("sonucYokAjanKarar")}${ara.value.trim().length>2?`<div class="dugmeler" style="margin-top:6px"><button type="button" class="dug kucuk" data-menuis="1">${TS("isOlarakBaslat")}</button><button type="button" class="dug ikinci kucuk" data-menusor="1">${TS("asistanaSor")}</button></div>`:""}</div>`;};
  doldur();ara.addEventListener("input",doldur);
  ara.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();const b=liste.querySelector("[data-ekle]");if(b)b.click();}if(e.key==="Escape")menuKapat();});
  KOK.appendChild(m);const r=m.getBoundingClientRect();m.style.left=Math.max(8,Math.min(x,innerWidth-r.width-10))+"px";m.style.top=Math.max(8,Math.min(y,innerHeight-r.height-10))+"px";
  ara.focus(); // at once: an Enter typed right after N must reach the list
  m.addEventListener("click",e=>{const q=ara.value.trim(); // finding 4: no result is never a dead end
    if(e.target.closest("[data-menusor]")){menuKapat();return asistanaCumle(q);}
    if(e.target.closest("[data-menuis]")){const y=yeniDugum("is",{kaynak,wx:o.wx,wy:o.wy,araya:o.araya,sessiz:true});y.baslik=q.slice(0,120);ciz();return;}
    const b=e.target.closest("[data-ekle]");if(!b)return;
    if(b.dataset.ekle==="dal"){ // parallel branch: waits for the same work, links to the same place
      const yeni={id:"n"+(S.sayac++),asama:kaynak.asama,ox:kaynak.ox??24,oy:bosYer(kaynak.asama,kaynak.ox??24,kaynak.oy??UST),tur:"is",baslik:"Yeni dal: "+kaynak.baslik.split(" ")[0]+" alternatifi",yapan:null,durum:"sirada",maliyet:0,gun:kaynak.gun||1,bec:kaynak.bec};
      S.dugumler.push(yeni);gelen(kaynak.id).forEach(g=>baglaDene(g,yeni.id));giden(kaynak.id).forEach(g=>baglaDene(yeni.id,g));
      V.secili=yeni.id;menuKapat();ciz();toast(TS("yeniDalAcildiAyni"));return;}
    yeniDugum(b.dataset.ekle,{kaynak,wx:o.wx,wy:o.wy,araya:o.araya});});
}
function menuKapat(){const m=$("#tvMenu");if(m)m.remove();}
KOK.addEventListener("pointerdown",e=>{if(!e.target.closest(".menu,[data-k=arti],#ekleDug,[data-kekle],.karar-dug"))menuKapat();});

// team shelf: drag a badge, drop it on a piece of work
const ekip=$("#ekip");
function ekipCiz(){ekip.innerHTML=`<span class="etiket">${TS("surukleAta")}</span>`;UYE.forEach(u=>{const r=document.createElement("span");r.className="rozet "+u.tur;r.dataset.uye=u.id;r.title=`${u.ad}: bir işin üstüne sürükle`;
  r.innerHTML=`<span class="av">${esc(u.ad[0])}</span>${esc(u.ad)}${u.rol.split(" ")[0]!==u.ad?` <small>${esc(u.rol.split(" ")[0])}</small>`:""}`; /* "You You" read as a stutter */ekip.appendChild(r);});}
let ucan=null;
ekip.addEventListener("pointerdown",e=>{const r=e.target.closest(".rozet");if(!r)return;e.preventDefault();
  ucan={uye:r.dataset.uye,el:r.cloneNode(true)};ucan.el.classList.add("ucan");KOK.appendChild(ucan.el);ucanTasi(e);try{ekip.setPointerCapture(e.pointerId);}catch(_){}});
ekip.addEventListener("pointermove",e=>{if(ucan){ucanTasi(e);hedefIsaretle(e.clientX,e.clientY);}});
ekip.addEventListener("pointerup",e=>{if(!ucan)return;const h=altindaki(e.clientX,e.clientY);temizHedef();ucan.el.remove();
  if(h){const d=dug(h);if(kilitli(d))toast(TS("atanmadiBuAlanaYetkin"));else if(d.tur==="uygulama")toast(TS("uygulamayaKisiAtanmaz"));else{d.yapan=ucan.uye;toast(`${uye(ucan.uye).ad} → '${d.baslik}'`);}ciz();}ucan=null;});
function ucanTasi(e){ucan.el.style.left=e.clientX-20+"px";ucan.el.style.top=e.clientY-14+"px";}

// top bar
KOK.querySelectorAll(".gorunum button[data-g], .ust-daha-ic button[data-g]").forEach(b=>b.onclick=()=>{gorunumSec(b.dataset.g);const d=$("#ustDaha");if(d&&d.contains(b))d.open=false;});
$("#ustDaha").addEventListener("toggle",e=>{const m=e.target.querySelector(".ust-daha-ic");m.style.left=m.style.right="";if(e.target.open&&m.getBoundingClientRect().left<KOK.getBoundingClientRect().left){m.style.left="0";m.style.right="auto";}});  // a narrow window wraps the bar: opening leftward would go under the side menu
// oto: the room picked the view itself (opening, a phone's list): it is shown, never saved as the person's choice
function gorunumSec(g,oto){V.g=g;if(g!=="tuval"){const ip=$("#tamIpucu");if(ip)ip.remove();} // the full-screen hint belongs to the canvas view; shown again next time until closed
KOK.querySelectorAll(".gorunum button[data-g], .ust-daha-ic button[data-g]").forEach(x=>x.classList.toggle("on",x.dataset.g===g));
  $("#govde").className="govde gorunum-"+g+(V.panelAcik?" panel-acik":"")+(V.yanyana&&g==="tuval"?" yanyana":"");if(V.yanyana&&g==="tuval")ns.cizimAc();if(!oto)try{localStorage.setItem("ellipix-tuval-gor",g);}catch(_){}ciz();if(g==="tuval")requestAnimationFrame(sigdir);if(g==="cizim")ns.cizimAc();if(g==="pano")ns.panoAc();if(ns.studioSync)ns.studioSync(g);}
$("#liste").addEventListener("change",e=>{const s=e.target.closest("[data-ata]");if(s){dug(s.dataset.ata).yapan=s.value||null;ciz();}});
$("#liste").addEventListener("click",e=>{const a=e.target.closest("[data-lata]");if(a&&ns.ataMenu)return ns.ataMenu([a.dataset.lata],a.getBoundingClientRect()); /* phone: a work card's Assign (I will do it / an agent) */const v=e.target.closest("[data-ldevral]");if(v){const d=dug(v.dataset.ldevral);d.durum=d.durum==="devralindi"?"calisiyor":"devralindi";toast(d.durum==="devralindi"?TS("ajanDurduIsSende2"):TS("ajanSuruyor"));ciz();return;}const r=e.target.closest(".satir");if(r&&!e.target.closest("select,button,a")){const id=r.dataset.id;V.secili=id;ciz();if(ns.ayrintiAc&&dug(id).tur!=="not")ns.ayrintiAc(id);}}); /* Y17: a row opens the card, as a double click does on the canvas */
$("#liste").addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.classList&&e.target.classList.contains("satir")){e.preventDefault();e.target.click();}});
$("#alanDug").onclick=()=>{V.kaynak="*";ciz();};
$("#bakan").onchange=e=>{V.bakan=e.target.value;V.secili=null;V.kaynak=null;const b=uye(V.bakan);toast(b&&b.izin?`${b.ad} gözünden: yalnız ${b.izin.map(i=>ASAMA[i]).join(", ")} aşaması açık`:TS("yoneticiGorunumu"));ciz();};
$("#oneriDug").onclick=()=>{V.oneriAcik=!V.oneriAcik;$("#oneriDug").classList.toggle("on",V.oneriAcik);ciz();};
$("#yolDug").onclick=()=>{V.yol=!V.yol;$("#yolDug").classList.toggle("on",V.yol);ciz();};
$("#yakinDug").onclick=()=>yakinlas(1.2);$("#uzakDug").onclick=()=>yakinlas(1/1.2);$("#sigdir").onclick=sigdir;
$("#gunlukDug").onclick=gunlukAc;$("#odakDug").onclick=()=>odak();addEventListener("tamekran",e=>{if(e.detail)tamIpucuKapat();if(ODA.acik)requestAnimationFrame(sigdir);});
$("#duzenle").onclick=()=>{yerlestir();ciz();sigdir();toast(TS("otomatikYerlesimCizgilerKesi"));};
$("#ekleDug").onclick=e=>{const r=e.target.getBoundingClientRect();menuAc(r.left,r.top-300,dug(V.secili));};
// finding 4: the empty project's first box takes a sentence; the Assistant opens the plan's questions in this project
function asistanaCumle(m){m=String(m||"").trim();if(m.length<3)return;const L=(MASA.veri()||{}).projeler||[];if(window.asistanOner)window.asistanOner(m,L.some(p=>p.id===PID)?PID:"");}
[$("#tuvalKap"),$("#liste")].forEach(k=>k.addEventListener("keydown",e=>{const i=e.target.closest("[data-boscumle]");if(i&&e.key==="Enter"){e.preventDefault();asistanaCumle(i.value);}}));
[$("#tuvalKap"),$("#liste")].forEach(k=>k.addEventListener("click",e=>{const g=e.target.closest("[data-boscumlegit]");if(g){const i=g.parentElement.querySelector("[data-boscumle]");return asistanaCumle(i&&i.value);}const b=e.target.closest("[data-bosekle]");if(!b)return;const r=b.getBoundingClientRect();menuAc(r.left,r.bottom+6,null);}));
/* full screen (F, Esc, the exit button): one layer for the whole desk, window.tamEkran in urun.js; it works in every view */
/* keyboard: n8n's good shortcuts + ours (we leave Tab alone: focus navigation stays for accessibility) */
addEventListener("keydown",e=>{if(!ODA.acik)return;
  const ctrl=e.ctrlKey||e.metaKey,k=e.key.toLowerCase();
  if(e.key==="/"&&V.g==="tuval"&&!(e.target.matches&&e.target.matches("input,select,textarea")))e.stopImmediatePropagation(); // the room's "/" = assistant, not the desk search
  if(V.g==="cizim"||V.g==="pano"||e.target.closest&&e.target.closest("dialog,#cizim,.ayrinti,.tv-pen"))return; // in the drawing (side by side too) Excalidraw's own undo works
  if(ctrl&&k==="z"&&!e.shiftKey&&!(e.target.matches&&e.target.matches("input,textarea"))){e.preventDefault();geriAl();return;}
  if(ctrl&&(k==="y"||(k==="z"&&e.shiftKey))&&!(e.target.matches&&e.target.matches("input,textarea"))){e.preventDefault();yinele();return;}
  if(e.key==="Escape"){if(!$("#kisayol").hidden){$("#kisayol").hidden=true;return;}if(ns.ayrintiKapat&&ns.ayrintiKapat())return;if(V.baglaModu){V.baglaModu=null;kap.classList.remove("bagla-modu");return;}if(V.hayalet){V.hayalet=null;ciz();return;}V.secili=null;V.coklu=null;V.kenar=null;menuKapat();ciz();return;}
  const yaz=e.target.matches&&e.target.matches("input,select,textarea,[contenteditable]");
  // n8n's keys (tuval-n8n-kullanim §1, §4): Ctrl+G group, Ctrl+A all, Ctrl+C copy, Ctrl+D duplicate, Shift+S sticky note, F2 rename, P pin, Enter open
  if(ctrl&&!yaz&&V.g==="tuval"&&ns.kisayol&&ns.kisayol(e,k))return;
  if(!ctrl&&!e.altKey&&!yaz&&V.g==="tuval"&&ns.kisayol&&ns.kisayol(e,k))return;
  if(yaz||ctrl||e.altKey||V.g!=="tuval")return;
  const d=dug(V.secili);
  if(k==="n"){e.preventDefault();const r=kap.getBoundingClientRect();menuAc(r.left+r.width/2-120,r.top+120,d||null);}
  else if(e.key==="/"){e.preventDefault();$("#soyleGir").focus();}
  else if(e.key==="?"){$("#kisayol").hidden=!$("#kisayol").hidden;}
  else if(e.key==="1"||e.key==="!")sigdir();
  else if(e.key==="0"){yakinlas(1/V.olcek);}
  else if(e.key==="+"||e.key==="=")yakinlas(1.2);
  else if(e.key==="-")yakinlas(1/1.2);
  else if(k==="m")haritaAc();
  else if(e.key==="Delete"||e.key==="Backspace"){
    if(V.kenar){S.kenarlar=S.kenarlar.filter(x=>!(x[0]===V.kenar[0]&&x[1]===V.kenar[1]));V.kenar=null;toast(TS("baglantiKaldirildiCtrlZ"));ciz();}
    else if(d&&!kilitli(d)){S.arsiv=(S.arsiv||[]).concat(d);S.dugumler=S.dugumler.filter(x=>x!==d);S.kenarlar=S.kenarlar.filter(x=>x[0]!==d.id&&x[1]!==d.id);V.secili=null;toast(`Arşive kaldırıldı: '${d.baslik}' · Ctrl+Z geri getirir`);ciz();}}
  else if(e.key.startsWith("Arrow")&&d&&!kilitli(d)&&!katli(d.asama)){e.preventDefault();const a=e.shiftKey?40:8;
    if(e.key==="ArrowLeft")d.ox=Math.max(8,(d.ox??24)-a);if(e.key==="ArrowRight")d.ox=(d.ox??24)+a;if(e.key==="ArrowUp")d.oy=Math.max(64,(d.oy??UST)-a);if(e.key==="ArrowDown")d.oy=(d.oy??UST)+a;ciz();}
  else if((e.key==="Enter"||e.key===" ")&&e.target.classList.contains("dugum")){V.secili=e.target.dataset.id;ciz();}
},true);
$("#kisaDug").onclick=()=>{$("#kisayol").hidden=false;};$("#kisaKapat").onclick=()=>{$("#kisayol").hidden=true;};
$("#kisayol").addEventListener("click",e=>{if(e.target.id==="kisayol")e.target.hidden=true;});

/* ---------- undo / redo: the previous state is kept on every draw where the state changed ---------- */
let GERI=[],ILERI=[],SON=null;
function gecmis(){const j=JSON.stringify(S);if(SON!==null&&j!==SON){GERI.push(SON);if(GERI.length>100)GERI.shift();ILERI=[];kaydetPlanla();}SON=j;
  $("#geriDug").disabled=!GERI.length;$("#ileriDug").disabled=!ILERI.length;}
function durumYukle(j){SON=j;const sy=S.sayac||1;yerine(S,JSON.parse(j));S.sayac=Math.max(sy,S.sayac||1); /* an id is never handed out twice (the undone card's step stays archived) */S.ekip=UYE;S.kaynak=KAYNAK;sutunUygula();kaydetPlanla();if(!dug(V.secili))V.secili=null;if(V.kaynak&&V.kaynak!=="*"&&!dug(V.kaynak))V.kaynak=null;V.kenar=null;menuKapat();ciz();}
function geriAl(){if(!GERI.length){toast(TS("geriAlinacakBirSey"));return;}ILERI.push(SON);const j=GERI.pop(),il=ILERI;durumYukle(j);ILERI=il;gecmisDug();toast(TS("geriAlindi"));}
function yinele(){if(!ILERI.length){toast(TS("yinelenecekBirSeyYok"));return;}GERI.push(SON);const j=ILERI.pop(),il=ILERI;durumYukle(j);ILERI=il;gecmisDug();toast("Yinelendi");}
function gecmisDug(){$("#geriDug").disabled=!GERI.length;$("#ileriDug").disabled=!ILERI.length;}
$("#geriDug").onclick=geriAl;$("#ileriDug").onclick=yinele;

/* ---------- palette: click (after the selected work) or drag and drop onto the canvas ---------- */
// Tur 23: labelled groups instead of bare icons (SORUNLAR #18): "Add a job" and "Connect an app", every item with its name
$("#paletOge").innerHTML=[...Object.keys(TIP).filter(k=>!TIP[k].uyg),...Object.keys(TIP).filter(k=>TIP[k].uyg)].map((k,i,L)=>(i===0?'<div class="pal-bas">'+TS("isEkleSurukle")+'</div>':k===L.find(x=>TIP[x].uyg)?'<div class="pal-bas">Uygulama bağla</div>':"")+`<button class="pal-oge ${TIP[k].uyg?"uyg":""}" data-tip="${k}" title="${TIP[k].ad}: tuvale sürükle ya da tıkla" aria-label="${TIP[k].ad}" data-ipucu="${TIP[k].ad}"><span class="ikon">${TIP[k].ik}</span><span class="ad">${TIP[k].ad}</span></button>`).join("");
let palS=null;
$("#paletOge").addEventListener("pointerdown",e=>{const b=e.target.closest(".pal-oge");if(!b||e.button!==0)return;e.preventDefault();
  palS={tip:b.dataset.tip,sx:e.clientX,sy:e.clientY,oynadi:false,el:null};try{b.setPointerCapture(e.pointerId);}catch(_){}});
$("#paletOge").addEventListener("pointermove",e=>{if(!palS)return;
  if(!palS.oynadi&&Math.abs(e.clientX-palS.sx)+Math.abs(e.clientY-palS.sy)>5){palS.oynadi=true;palS.el=document.createElement("div");palS.el.className="ucan pal";palS.el.textContent=TIP[palS.tip].ik+" "+TIP[palS.tip].ad;document.body.appendChild(palS.el);}
  if(palS.el){palS.el.style.left=e.clientX-20+"px";palS.el.style.top=e.clientY-14+"px";hedefIsaretle(e.clientX,e.clientY);}});
$("#paletOge").addEventListener("pointerup",e=>{if(!palS)return;const s=palS;palS=null;if(s.el)s.el.remove();temizHedef();
  if(!s.oynadi){const y=yeniDugum(s.tip,{kaynak:dug(V.secili)&&!kilitli(dug(V.secili))?dug(V.secili):null,sessiz:true});gorunurYap(y);toast(`${TIP[s.tip].ad} eklendi · ${ASAMA[y.asama]} ${TS("asamasindaSecili")}`);return;}
  const r=kap.getBoundingClientRect(),ust=document.elementFromPoint(e.clientX,e.clientY);
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom||(ust&&ust.closest(".palet,.harita,.ekip,.yakin-ipucu")))return;
  const h=altindaki(e.clientX,e.clientY);
  if(h&&!kilitli(dug(h))){yeniDugum(s.tip,{kaynak:dug(h)});toast(`${TIP[s.tip].ad}, '${dug(h).baslik}' sonrasına bağlandı`);return;}
  const[wx,wy]=dunyaNokta(e.clientX,e.clientY);yeniDugum(s.tip,{wx:wx-NW/2,wy});});

/* ---------- mini harita ---------- */
function haritaCiz(){const kut=$("#harita"),svg=$("#haritaSvg");if(!kut||kut.hidden||V.g!=="tuval"||innerWidth<900)return; // never drawn on a narrow screen
  const W=Math.max(toplamW(),...S.dugumler.map(d=>d.x+NW))+40,H=Math.max(400,...S.dugumler.map(d=>d.y+NH))+60,hy=Math.max(60,Math.min(100,200*H/W)); /* never as tall as the palette's free corner (empty columns made the board narrow) */
  svg.setAttribute("viewBox",`0 0 ${W} ${H}`);svg.style.height=hy+"px";svg.setAttribute("preserveAspectRatio","none");V.hb={W,H};
  const r=kap.getBoundingClientRect(),hay=hayaletKonum();
  svg.innerHTML=ASAMA.map((_,i)=>`<rect class="h-serit ${i%2?"t":""}" x="${LX[i]}" y="0" width="${LWS[i]}" height="${H}"/>`).join("")+
    S.dugumler.map(d=>`<rect class="h-d ${uyarilar(d).some(u=>u.t==="hata")?"s":d.durum==="bitti"?"b":""}" x="${d.x}" y="${d.y}" width="${NW}" height="${NH}"/>`).join("")+
    (hay?hay.ds.map(d=>`<rect class="h-d h" x="${d.x}" y="${d.y}" width="${NW}" height="${NH}"/>`).join(""):"")+
    `<rect class="h-v" x="${-V.tx/V.olcek}" y="${-V.ty/V.olcek}" width="${r.width/V.olcek}" height="${r.height/V.olcek}"/>`;}
function haritaGit(e){const b=$("#haritaSvg").getBoundingClientRect(),r=kap.getBoundingClientRect();
  const wx=(e.clientX-b.left)/b.width*V.hb.W,wy=(e.clientY-b.top)/b.height*V.hb.H;V.tx=r.width/2-wx*V.olcek;V.ty=r.height/2-wy*V.olcek;donustur();}
let haritaS=false;
$("#harita").addEventListener("pointerdown",e=>{haritaS=true;haritaGit(e);try{$("#harita").setPointerCapture(e.pointerId);}catch(_){}});
$("#harita").addEventListener("pointermove",e=>{if(haritaS)haritaGit(e);});
$("#harita").addEventListener("pointerup",()=>{haritaS=false;});
function gorunurYap(d){const r=kap.getBoundingClientRect(),sx=V.tx+d.x*V.olcek,sy=V.ty+d.y*V.olcek;
  if(sx<20||sy<20||sx+NW*V.olcek>r.width-80||sy+NH*V.olcek>r.height-80){V.tx=r.width/2-(d.x+NW/2)*V.olcek;V.ty=r.height/2-(d.y+NH/2)*V.olcek;donustur();}}
(()=>{const p=$("#palet"),b=$("#igneDug");let sab=false;try{sab=localStorage.getItem("ellipix-palet")==="1";}catch(_){}
  const uygula=()=>{p.classList.toggle("sabit",sab);b.setAttribute("aria-pressed",sab);b.title=sab?TS("sabitlemeyiKaldir"):TS("paletiAcikSabitle");};uygula();
  b.onclick=()=>{sab=!sab;uygula();try{localStorage.setItem("ellipix-palet",sab?"1":"0");}catch(_){}};})();
// the mini map is closed until the person opens it; the choice is kept in the settings (ayarlar_v2.harita)
function haritaAc(ac){const h=$("#harita"),kaydet=typeof ac!=="boolean";h.hidden=kaydet?!h.hidden:!ac;$("#haritaDug").setAttribute("aria-pressed",!h.hidden);haritaCiz();
  if(kaydet&&typeof A!=="undefined"&&A){A.harita=!h.hidden;if(typeof post==="function")post("/api/v2/settings",{harita:A.harita}).catch(()=>{});}}
$("#haritaDug").onclick=()=>haritaAc();haritaAc(!!(typeof A!=="undefined"&&A&&A.harita));


/* ---------- Live co-working (mock-up): Ece's pointer arrives, edits the work, the work locks to her ---------- */
V.canli=null;
function canliBaslat(){if(!ORNEK()){const n=UYE.filter(u=>u.tur==="insan").length;toast(n>1?TS("ekiptenSuAnBaska"):TS("suAnBuTuvalde"));return;}
  if(V.canli||$("#eceImlec"))return;if(V.g!=="tuval")gorunumSec("tuval");const d=dug("n10");if(!d)return;
  const im=document.createElement("div");im.className="imlec";im.id="eceImlec";im.innerHTML=`<svg width="16" height="20" viewBox="0 0 16 20"><path d="M1 1l13 11-6 1-3 6z" fill="#E8590C" stroke="#fff" stroke-width="1.2"/></svg><span>Ece</span>`;
  const r=kap.getBoundingClientRect();im.style.left=(r.width-160-V.tx)/V.olcek+"px";im.style.top=(30-V.ty)/V.olcek+"px";dunyaEl.appendChild(im);
  requestAnimationFrame(()=>requestAnimationFrame(()=>{im.style.left=d.x+NW*.62+"px";im.style.top=d.y+34+"px";}));
  setTimeout(()=>{V.canli={id:"n10",kim:"Ece"};toast(TS("ornekEkipEceReels"));ciz();},1150);
  clearTimeout(V.canliT);V.canliT=setTimeout(canliBitir,9000);}
function canliBitir(){V.canli=null;const im=$("#eceImlec");if(im)im.remove();toast(TS("eceBiraktiIsAcildi"));ciz();}
/* the Live button says what it is at every width (owner did not see "Live" on a narrow screen): label + count,
   hover/focus/tap opens a short note: who is looking at this canvas, who is editing which step */
const INGL=()=>MASA.dil()==="en";
function canliYaz(){const n=UYE.filter(u=>u.tur==="insan").length;$("#canliYazi").textContent=INGL()?`Live · ${n}`:`Canlı · ${n} kişi`;$("#odakDug .tam-yazi").textContent=INGL()?"Full screen":"Tam ekran";}
function canliBilgiCiz(){const b=$("#canliBilgi"),insan=UYE.filter(u=>u.tur==="insan"),d=V.canli&&dug(V.canli.id);
  const bakan=insan.map(u=>`<li><b>${esc(u.ad)}</b> · ${esc(INGL()?"looking at this canvas":TS("buTuvaleBakiyor"))}</li>`).join("")||`<li>${INGL()?"Only you":TS("yalnizSen")}</li>`;
  const duz=d?`${esc(V.canli.kim)}: “${esc(d.baslik)}” ${INGL()?"(locked to them while they edit)":TS("isiniDuzenliyorOBitirene")}`:(INGL()?"Nobody is editing a step right now.":TS("suAnKimseBir"));
  b.innerHTML=`<b class="cb-bas">${INGL()?"Live: your team on this canvas":TS("canliEkibinBuTuvalde")}</b><p>${INGL()?"Who is looking and who edits which step, as it happens. A step someone edits is locked to them.":TS("kimBakiyorKimHangi")}</p>
    <div class="etiket">${INGL()?"Looking":TS("bakiyor")}</div><ul>${bakan}</ul><div class="etiket">${INGL()?"Editing":TS("duzenliyor2")}</div><p>${duz}</p>
    ${ORNEK()?`<button type="button" class="dug2" id="canliOrnek">${INGL()?"Show the sample":TS("ornekCanlandirmayiGoster")}</button>`:""}`;
  const o=$("#canliOrnek");if(o)o.onclick=()=>{canliKapat(true);canliBaslat();};}
let canliSabit=false;
function canliGoster(){const b=$("#canliBilgi"),r=$("#canliDug").getBoundingClientRect();canliBilgiCiz();b.hidden=false;$("#canliDug").setAttribute("aria-expanded","true");
  const w=Math.min(300,innerWidth-24);b.style.width=w+"px";b.style.left=Math.max(12,Math.min(r.left,innerWidth-w-12))+"px";b.style.top=r.bottom+6+"px";}
function canliKapat(zorla){if(canliSabit&&!zorla)return;canliSabit=false;$("#canliBilgi").hidden=true;$("#canliDug").setAttribute("aria-expanded","false");}
$("#canliDug").onclick=()=>{if(ORNEK()){canliKapat(true);canliBaslat();return;} // sample canvas: the click plays the sample (hover still explains)
  if(canliSabit){canliKapat(true);return;}canliSabit=true;canliGoster();};
$("#canliDug").onmouseenter=canliGoster;$("#canliDug").onfocus=canliGoster;
$("#canliDug").onmouseleave=()=>canliKapat();$("#canliDug").onblur=()=>setTimeout(()=>{if(!$("#canliBilgi").contains(document.activeElement))canliKapat();},0);
addEventListener("keydown",e=>{if(e.key==="Escape"&&!$("#canliBilgi").hidden)canliKapat(true);});
addEventListener("pointerdown",e=>{if(canliSabit&&!e.target.closest("#canliDug,#canliBilgi"))canliKapat(true);});
/* full screen is easy to miss: one small hint the first time the canvas opens; closed once = never again */
const IPUCU="ellipix-tuval-tam-ipucu";
function tamIpucu(){return; /* Tur 3 §3.6: a tip is not a notice; #odakDug title carries it */let gordu=false;try{gordu=localStorage.getItem(IPUCU)==="1";}catch(_){}
  if(gordu||V.g!=="tuval"||$("#tamIpucu"))return;const r=$("#odakDug").getBoundingClientRect(),t=document.createElement("div");
  t.className="tam-ipucu";t.id="tamIpucu";t.setAttribute("role","status");
  t.innerHTML=`<span>${INGL()?"<kbd>F</kbd> for full screen, <kbd>Esc</kbd> to leave":"<kbd>F</kbd> ile tam ekran, <kbd>Esc</kbd> ile çık"}</span><button type="button" id="tamIpucuKapat" aria-label="${INGL()?"Close the hint":TS("ipucunuKapat")}">×</button>`;
  KOK.appendChild(t);t.style.top=r.bottom+10+"px";t.style.left=Math.max(12,Math.min(r.left+r.width/2-130,innerWidth-272))+"px";
  $("#tamIpucuKapat").onclick=tamIpucuKapat;}
function tamIpucuKapat(){const t=$("#tamIpucu");if(t)t.remove();try{localStorage.setItem(IPUCU,"1");}catch(_){}}
let tId;function toast(m,hata){ // hata: a real failure (not saved) is the one red message (#268)
  if(typeof window.tost==="function"){if(hata)window.tost.sonHata=m;window.tost(m);return;} // Tur 3 §3.6: one notice for the whole desk; it stays until closed when it is an error
  let t=$("#toast");if(!t){t=document.createElement("div");t.id="toast";t.setAttribute("role","status");
  t.style.cssText="position:fixed;left:50%;bottom:var(--bildirim-alt,28px);transform:translateX(-50%);border-radius:10px;background:var(--yazi);color:var(--ters);padding:9px 14px;font:500 var(--t-3)/1.3 Inter,system-ui;z-index:100;max-width:90vw";KOK.appendChild(t);}
  t.textContent=m;t.classList.toggle("hata",!!hata);t.setAttribute("role",hata?"alert":"status");t.style.background=hata?"var(--hata)":"var(--yazi)";t.style.color=hata?"#fff":"var(--ters)";if(window.tekBildirim)tekBildirim(t);t.style.display="block";clearTimeout(tId);tId=setTimeout(()=>t.style.display="none",2600);}

/* ---------- self-test: broken logic drops an error in the console ---------- */
function ozTest(){
  const yedek=JSON.stringify(S);
  try{
    const ilk=oneriler();
    console.assert(ilk.length===4,"Başlangıçta 4 öneri beklenir, bulunan: "+ilk.length);
    console.assert(["in-n8-n5","out-n8-n10","ata-n8-kurgucu","kare-n6"].every(id=>ilk.some(o=>o.id===id)),"Beklenen öneriler eksik: "+ilk.map(o=>o.id));
    console.assert(burada()&&burada().id==="n5","Şu an buradasın = Kanca seçimi olmalı");
    console.assert(baglaDene("n13","n1")==="dongu","Döngü engellenmeli");
    V.bakan="ece";console.assert(kilitli(dug("n5"))&&!kilitli(dug("n10")),"Ece yalnız İşler'e dokunabilmeli");V.bakan="deniz";
    ilk.forEach(oneriUygula);
    console.assert(oneriler().length===0,"Öneriler kabul edilince liste boşalmalı");
    console.assert(!S.dugumler.some(d=>uyarilar(d).some(u=>u.k==="Kimsesiz"||u.k==="Girdisiz")),"Kabulden sonra kimsesiz/girdisiz kalmamalı");
    console.assert(zaman().yol.has("n12"),"Kritik yol teslimden geçmeli");
    console.log("ÖZ-TEST tamam");
  }catch(err){console.error("ÖZ-TEST HATA",err);}
  yerine(S,JSON.parse(yedek));
}


/* ---------- ghost changes on the canvas (assistant, drawing, board): drawn by the core, applied only by a person ---------- */
function hayaletKonum(){const h=V.hayalet;if(!h)return null;h.ds.forEach(d=>{d.yapan=d.tur==="uygulama"?null:esle(d.yapan,d.bec);d.x=LX[d.as??h.as]+d.ox;d.y=d.oy;});return h;}
// a proposed card answers on itself (owner 26 Oct: "I can't click it, can't drag it"): drag places it in any column,
// ✓ adds just it, ✕ drops just it, a plain click brings the panel's Apply / Edit / Cancel into view
kap.addEventListener("pointerdown",e=>{const el=e.target.closest(".dugum.hayal[data-hay]");if(!el||e.button!==0)return;
  e.stopPropagation();const i=+el.dataset.hay,b=e.target.closest("[data-hayok],[data-hayno]");
  if(b){e.preventDefault();ns.tekOge("d",i,!!b.dataset.hayok);return;}
  const h=V.hayalet,d=h&&h.ds[i];if(!d)return;e.preventDefault();
  const sx=e.clientX,sy=e.clientY,x0=d.x,y0=d.y;let oyn=false;try{el.setPointerCapture(e.pointerId);}catch(_){}
  const yer=ev=>[x0+(ev.clientX-sx)/V.olcek,y0+(ev.clientY-sy)/V.olcek];
  const mv=ev=>{const[x,y]=yer(ev);if(!oyn&&Math.hypot(x-x0,y-y0)<4)return;oyn=true;el.classList.add("suruk");el.style.left=x+"px";el.style.top=y+"px";};
  const up=ev=>{el.removeEventListener("pointermove",mv);el.removeEventListener("pointerup",up);el.removeEventListener("pointercancel",up);
    if(!oyn){if(ns.panelAc)ns.panelAc(true);requestAnimationFrame(()=>{const k=$("#hayKabul");if(k){k.scrollIntoView({block:"center",behavior:"smooth"});k.focus({preventScroll:true});}});return;}
    const[x,y]=yer(ev),k=asamaBul(x+NW/2);d.as=k;d.ox=Math.max(BOS,x-LX[k]);d.oy=Math.max(UST,y);ciz();hayalGor();donustur();};
  el.addEventListener("pointermove",mv);el.addEventListener("pointerup",up);el.addEventListener("pointercancel",up);},true);
function hayaletIsaretle(h,dunya){h.ops.forEach(o=>{const el=dunya.querySelector(`.dugum[data-id="${o.id||o.b}"]`);if(!el||o.tur==="bagla")return;
  if(!o.ok){el.classList.add("hay-red");return;}
  if(o.tur==="kaldir")el.classList.add("hay-sil");
  if(o.tur==="adlandir"){el.classList.add("hay-ata");const t=el.querySelector("h4");if(t){t.title=dug(o.id).baslik;t.textContent=o.baslik;}}
  if(o.tur==="ata"){el.classList.add("hay-ata");el.querySelectorAll(".rozet.hayalet").forEach(x=>x.remove());const u=uye(o.yapan),r=document.createElement("span");r.className="rozet hayalet hay-rozet";r.innerHTML=`<span class="av">${esc(u.ad[0])}</span>→ ${esc(u.ad)}`;el.querySelector(".alt").appendChild(r);}
  if(o.tur==="tasi"){el.classList.add("hay-eski");const k=document.createElement("div");k.className="dugum hayal hay-tasi";k.style.left=LX[o.asama]+24+"px";k.style.top=bosYer(o.asama,24,UST)+"px";
    k.innerHTML=`<div class="tur"><span class="ikon">↦</span>Taşınacak · ${ASAMA[o.asama]}</div><h4>${esc(dug(o.id).baslik)}</h4>`;dunya.appendChild(k);}});}

/* ---------- Work room layer (defter #142): the room thinks (3 ways + cost, you choose), one sample first, phone preview,
   two inks (grey = suggested by an agent or the rules, dark = a person's decision), one-sentence morning hand-over,
   the last lesson carried to the next work. Same room, same data; nothing changes until a person applies it. ---------- */
function ucYol(d){if(!d||d.durum==="bitti"||["not","uygulama","karar"].includes(d.tur)||kilitli(d))return[];
  const ajan=enIyiAjan(d),g=+d.gun||.5,m=+d.maliyet||0,ben=uye(V.bakan);
  const L=[{k:"ben",ad:"Kendin yap",kim:ben?ben.ad:"Sen",mal:0,gun:g,ne:"Bilgisi sende.",ops:[{tur:"ata",id:d.id,yapan:V.bakan}],ds:[]}];
  if(ajan){const am=m||.2;L.push({k:"ajan",ad:`${ajan.ad} yapsın`,kim:ajan.ad,mal:am,gun:Math.max(.25,g/2),ne:TS("senYalnizSonucuOnaylarsin"),ops:[{tur:"ata",id:d.id,yapan:ajan.id}],ds:[]});
    L.push({k:"kare",ad:TS("onceTekOrnek"),kim:ajan.ad,mal:.4+am,gun:Math.max(.25,g/2)+.25,ne:TS("once1OrnekBegenirsen"),ops:[{tur:"ata",id:d.id,yapan:ajan.id}],
      ds:[{tip:"ajan",baslik:"Önce 1 örnek: "+d.baslik.slice(0,40),yapan:ajan.id,maliyet:.4,gun:.25,bec:d.bec||"",kol:0,sat:0}],ks:[[0,d.id]]});}
  return L.filter(y=>y.k==="kare"||y.ops[0].yapan!==d.yapan);} // the way it is already done is not offered
function yolCizHtml(d){const L=ucYol(d);if(!L.length)return"";
  return`<div class="oda-yol"><span class="etiket">Oda düşünüyor · ${L.length} yol</span>${L.map(y=>`<button class="yol" data-yol="${y.k}"><b>${esc(y.ad)}</b><span class="mono">${esc(y.kim)}</span><small>${esc(y.ne)}</small></button>`).join("")}</div>`;}
function yolSec(d,k){const y=ucYol(d).find(x=>x.k===k);if(!y)return;
  const ds=y.ds.map(x=>{const v=tipVeri(x.tip);return Object.assign({},x,{tur:v.tur,durum:"sirada",ox:Math.max(8,(d.ox??24)),oy:bosYer(d.asama,Math.max(8,(d.ox??24)),(d.oy??UST)+NH+40)});}); // a free spot: a card on top of another hides it from the pointer
  const ops=y.ops.filter(o=>!(o.tur==="ata"&&d.yapan===o.yapan)).map(o=>Object.assign({},o));ops.forEach(o=>{o.neden=ns.dogrula(o);o.ok=!o.neden;});
  V.hayalet={ad:`Yol: ${y.ad}`,metin:y.ad,anc:null,as:d.asama,ds,ks:y.ks||[],ops,asistan:V.asistan,cagri:[TS("odaDusunurKuralliBu")]};V.geriSon=null;
  V.sohbet.push({kim:"Oda",metin:`${y.ad}. Uygula'ya basınca olur.`});ciz();}
// phone preview of a card's output (its evidence link or a picture in the project): what the person will see on a phone
function telefonAc(d){const k=typeof d.kanit==="string"?d.kanit.trim():"",u=/^(https?:|\/api\/)/.test(k)?k:"",resim=/\.(png|jpe?g|webp|gif)(\?|$)/i.test(u)||/^\/api\/ek\?/.test(u),video=/\.(mp4|webm|mov)(\?|$)/i.test(u);
  const p=document.createElement("div");p.className="telefon-pen";p.id="telefonPen";p.setAttribute("role","dialog");p.setAttribute("aria-label",TS("telefondaOnizleme"));
  p.innerHTML=`<div class="telefon"><div class="tel-ust"><span class="etiket">${TS("telefondaOnizleme375812")}</span><button type="button" id="telKapat" aria-label="Kapat">✕</button></div><div class="tel-ekran">${
    resim?`<img src="${esc(u)}" alt="${esc(d.baslik)}">`:video?`<video src="${esc(u)}" controls playsinline></video>`:u?`<p>${TS("buBaglantiTelefondaAcilir")}</p><a href="${esc(u)}" target="_blank" rel="noopener">${esc(u)}</a>`:
    `<b>${esc(d.baslik)}</b><p>${esc(k||TS("henuzKaynakYaDa"))}</p>`}</div></div>`;
  KOK.appendChild(p);p.addEventListener("click",e=>{if(e.target===p||e.target.id==="telKapat")p.remove();});}
// morning hand-over: one sentence on the first open of the day, from the project's own cards
function devirCumle(){const dun=new Date(Date.now()-864e5).toISOString().slice(0,10),bit=S.dugumler.filter(d=>d.durum==="bitti"&&String(d.bitis||"").slice(0,10)===dun).length;
  const kar=S.dugumler.filter(d=>d.tur==="karar"&&d.durum!=="bitti"),bu=burada(),ag=S.dugumler.filter(d=>d.durum==="calisiyor"&&uye(d.yapan)&&uye(d.yapan).tur==="ajan").length;
  const p=[`Dün ${bit} iş bitti`];if(ag)p.push(`${ag} iş ajanda sürüyor`);if(kar.length)p.push(`${kar.length} karar seni bekliyor`);
  if(MASA.dil()==="en"){const e=[`Yesterday ${bit} done`];if(ag)e.push(`${ag} running with agents`);if(kar.length)e.push(`${kar.length} decisions wait for you`);return e.join(", ")+"."+(bu?` Next: '${bu.baslik.slice(0,60)}'.`:"");}
  return p.join(", ")+"."+(bu?` Sıradaki: '${bu.baslik.slice(0,60)}'.`:"");}
function devirCiz(){const yer=$("#devir");if(!yer)return;const key="ellipix-devir-"+PID+"-"+new Date().toISOString().slice(0,10);let kapali=false;try{kapali=localStorage.getItem(key)==="1";}catch(_){}
  if(kapali||ORNEK()||!S.dugumler.length){yer.hidden=true;return;}yer.hidden=false;yer.innerHTML=`<span class="etiket">${TS("gunaydinDevir")}</span><p>${esc(devirCumle())}</p><button type="button" class="dug2" id="devirTamam">Tamam</button>`;
  $("#devirTamam").onclick=()=>{try{localStorage.setItem(key,"1");}catch(_){}yer.hidden=true;};}
// the last lesson (Ders) of earlier work, carried to this one
// #142/#383: lessons of a similar closed job, offered while this job is near its start (GET /api/v2/lesson-handoff)
const DD={pid:"",L:[]};
function ddAl(){if(DD.pid!==PID&&PID&&!["ornek","taslak"].includes(PID)){DD.pid=PID;DD.L=[];istek("/api/v2/lesson-handoff?proje="+encodeURIComponent(PID)).then(j=>{DD.L=(j&&j.dersler)||[];if(DD.L.length)ciz();});}return DD.L;}
const sonDers=()=>Object.entries(KAYNAK).filter(([k,x])=>x.tur==="Ders").map(([k,x])=>Object.assign({k},x))[0]||null;

/* ---------- uyum audit 22 Oct: node toolbar, run log + ticks on passed links, approve turns grey ink dark, take-over strip,
   "card goes to X → do Y" rules (5 ready + one written in words) ---------- */
/* hover toolbar (tuval-n8n-kullanim §4 + §6 #2): over any card after 120 ms, 4 actions: Start · Take over · Stop · ... More.
   Only an action that can work now is drawn (#301: no dead buttons). A work-engine card goes to its own endpoints
   (/api/v2/card/receive claim|release, /api/v2/card/take-over); a project step or a free card is saved at once (/api/v2/canvas/save). */
const ARAC_IK={baslat:'<path d="M8 5v14l11-7z"/>',devral:'<path d="M7 7h11l-3-3M17 17H6l3 3"/>',durdur:'<rect x="7" y="7" width="10" height="10" rx="1.5"/>',diger:'<circle cx="5" cy="12" r="1.6" fill="currentColor"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/><circle cx="19" cy="12" r="1.6" fill="currentColor"/>'};
const ARAC_AD={baslat:["Başlat","İşi başlat: durumu Çalışıyor olur"],devral:["Devral","Ajanı durdur, iş sende: düzeltip yeniden başlatırsın"],durdur:["Durdur","İşi durdur: Sırada'ya döner"],diger:["Diğer","Diğer: aç, ata, bağla, kaynak ekle, sabitle, çoğalt… (sağ tık menüsü)"]};
function araclar(d){if(!d||d.tur==="not")return[];const L=[];if(kilitli(d)||d.tur==="uygulama")return["diger"];
  if(!["bitti","calisiyor","atlandi"].includes(d.durum)&&d.tur!=="karar"&&d.kart_durum!=="kilitli")L.push("baslat");
  if(ajanOf(d)&&d.durum==="calisiyor")L.push("devral");
  if(d.durum==="calisiyor"||d.durum==="devralindi")L.push("durdur");
  L.push("diger");return L;}
function aracCiz(dunya){const d=dug(V.uzerinde);if(!d||katli(d.asama)||V.g!=="tuval"||is)return;const L=araclar(d);if(!L.length)return;
  const t=document.createElement("div");t.className="dugum-arac";t.dataset.id=d.id;t.setAttribute("role","toolbar");t.setAttribute("aria-label",TS("isAraclari"));t.style.left=(d.x+NW/2)+"px";t.style.top=(d.y-44)+"px";
  t.innerHTML=L.map(k=>`<button type="button" data-arac="${k}" title="${ARAC_AD[k][1]}" aria-label="${ARAC_AD[k][0]}"><svg width="15" height="15" viewBox="0 0 24 24" fill="${k==="baslat"?"currentColor":"none"}" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ARAC_IK[k]}</svg>${k==="diger"?"":`<span>${ARAC_AD[k][0]}</span>`}</button>`).join("");
  dunya.appendChild(t);}
let uzT=0;
function uzerine(id){clearTimeout(uzT);if(V.uzerinde===id)return;uzT=setTimeout(()=>{V.uzerinde=id;KOK.querySelectorAll("#dunya .dugum-arac").forEach(x=>x.remove());if(id)aracCiz($("#dunya"));},id?120:260);}
async function kartIstek(yol,govde,ok){const j=await istek(yol,govde);if(j&&j.ok!==false&&!(j._kod>=400)){toast(ok);await durumAl(PID,true);return true;}return false;}
async function eylem(d,k){if(!d)return;const kart=!!d.kart;menuKapat();
  if(k==="diger"){const el=KOK.querySelector(`#dunya .dugum[data-id="${d.id}"]`),r=el?el.getBoundingClientRect():{right:innerWidth/2,top:innerHeight/2};return ns.sagMenu&&ns.sagMenu(d.id,r.right+6,r.top);}
  if(k==="baslat"){if(kart&&ajanOf(d))return kartIstek("/api/v2/executor/card",{work_id:d.id},`${ajanOf(d).ad}: '${d.baslik}' ${TS("ajanBasladi")}`);  // tam tur 29 Oct (B A1): Start on an agent card claimed it for the person and said "agent working"
    if(kart)return kartIstek("/api/v2/card/receive",{work_id:d.id,action:"claim"},`Başladı: '${d.baslik}'`);
    const bekl=gelen(d.id).filter(g=>dug(g).durum!=="bitti");d.durum="calisiyor";d.adim_yazi=ajanOf(d)?TS("ajanCalisiyor"):"";
    kuralCalistir(d,"ajanda");toast(bekl.length?`Başladı, ama önceki iş bitmedi: '${dug(bekl[0]).baslik}'`:`Başladı: '${d.baslik}'`);}
  else if(k==="devral"){if(kart)return kartIstek("/api/v2/card/take-over",{work_id:d.id},"Devraldın: ajan durdu, iş sende");
    d.durum="devralindi";if(!d.sahip)d.sahip=sahipOf(d).id;toast(TS("ajanDurduIsSende3"));}
  else if(k==="durdur"){if(kart)return kartIstek("/api/v2/card/receive",{work_id:d.id,action:"release"},"Durdu: kart sıraya döndü");
    d.durum="sirada";d.adim_yazi="";toast(`Durdu: '${d.baslik}' sıraya döndü`);}
  else if(k==="ajan"){const a=enIyiAjan(d);if(!a)return toast(TS("bagliAjanYokAyarlar"));if(!d.sahip)d.sahip=sahipOf(d).id;d.yapan=a.id;if(gelen(d.id).every(g=>dug(g).durum==="bitti")&&d.durum==="sirada"){d.durum="calisiyor";d.adim_yazi="ajana verildi";}kuralCalistir(d,"ajanda");toast(`Yardımcı: '${d.baslik}' → ${a.ad}. Sahibi yine sensin.`);}
  else if(k==="kayit")return kayitBandi(d);else if(k==="yanyana")return yanYana(d);
  else if(k==="sor")return ns.sefeSor(d.id);else if(k==="telefon")return telefonAc(d);
  else if(k==="arsiv"){S.arsiv=(S.arsiv||[]).concat(d);S.dugumler=S.dugumler.filter(x=>x!==d);S.kenarlar=S.kenarlar.filter(x=>x[0]!==d.id&&x[1]!==d.id);if(V.secili===d.id)V.secili=null;toast(`Arşive taşındı: '${d.baslik}' · Ctrl+Z geri getirir`);}
  ciz();if(["baslat","devral","durdur","ajan"].includes(k)){clearTimeout(kayitT);kuyruk=kuyruk.then(()=>kaydet());}}
function aracTik(b){const t=b.closest("[data-id]"),d=dug(t?t.dataset.id:V.secili);if(d)eylem(d,b.dataset.arac);}
// a link carries what passed along it (n8n's "1 item", Make's bubble; tuval-n8n-kullanim §6 #4): "N sources" when the work
// before it is done, "running" while it runs
function kenarTik(dunya){const yer=[];S.kenarlar.forEach(([a,b])=>{const A=dug(a),B=dug(b);if(!A||!B||katli(A.asama)&&katli(B.asama))return;
  let m=null,c="";if(A.durum==="bitti"){const n=kayOf(A).length+(A.kanit?1:0);m=`${n} kaynak`;c="akan";}else if(A.durum==="calisiyor"){m="çalışıyor";c="calisan";}
  if(!m)return;const o=etiketYeri(orta(A,B),m.length*6.6+24,20,yer),t=document.createElement("span");t.className="kenar-tik bag-etk "+c;t.title=c==="akan"?TS("oncekiIsBittiSonucu"):TS("oncekiIsSuruyor");t.textContent=m;t.style.left=o[0]+"px";t.style.top=o[1]+"px";dunya.appendChild(t);});}
// a label sits at the link's midpoint unless that covers a card or another label: then the nearest free spot up/down/sideways
function etiketYeri([x,y],w,h,yer){const kutu=(cx,cy)=>({l:cx-w/2-4,r:cx+w/2+4,t:cy-h/2-4,b:cy+h/2+4}),cakis=k=>S.dugumler.some(d=>!katli(d.asama)&&d.x!=null&&k.l<d.x+NW&&k.r>d.x&&k.t<d.y+NH&&k.b>d.y)||yer.some(q=>k.l<q.r&&k.r>q.l&&k.t<q.b&&k.b>q.t);
  for(const [dx,dy] of [[0,0],[0,-26],[0,26],[0,-52],[0,52],[-40,0],[40,0],[0,-78],[0,78],[-80,-26],[80,26],[0,-104],[0,104]]){const k=kutu(x+dx,y+dy);if(!cakis(k)){yer.push(k);return[x+dx,y+dy];}}
  yer.push(kutu(x,y));return[x,y];}
// group frames (Ctrl+G, n8n): a dashed frame around its cards with a name and a count; double-click the name = rename
function grupCiz(dunya){(S.gruplar||[]).forEach(g=>{const L=g.ids.map(dug).filter(d=>d&&!katli(d.asama));if(!L.length)return;
  const x0=Math.min(...L.map(d=>d.x))-18,y0=Math.min(...L.map(d=>d.y))-34,x1=Math.max(...L.map(d=>d.x+NW))+18,y1=Math.max(...L.map(d=>d.y+NH))+18;
  const e=document.createElement("div");e.className="grup";e.dataset.grup=g.id;e.style.cssText=`left:${x0}px;top:${y0}px;width:${x1-x0}px;height:${y1-y0}px`;
  e.innerHTML=`<span class="grup-ad"><b data-grupad="${esc(g.id)}" title="Çift tıkla: yeniden adlandır">${esc(g.ad)}</b><em>${L.length} ${TS("is2")}</em><button type="button" data-grupcoz="${esc(g.id)}" title="Grubu çöz (işler yerinde kalır)" aria-label="Grubu çöz">×</button></span>`;dunya.appendChild(e);});}
// run log: what happened in this project (steps, notes, decisions, agent runs, proposals), newest first, with the gap between
async function gunlukAc(d){const kd=d&&d.baslik?d:null;let p=$("#gunlukPen");if(p){p.remove();if(!kd)return;}p=document.createElement("div");const kap=$("#tuvalKap"),gor=kap&&kap.getClientRects().length;p.className="gunluk-pen"+(gor?"":" gunluk-sabit");p.id="gunlukPen";(gor?kap:document.getElementById("tvk")).appendChild(p);  // list/board/phone views hide the canvas box: float the panel over the room instead
  const kapat=()=>{p.remove();const b=$("#gunlukDug");if(b)b.focus();};p.onkeydown=e=>{if(e.key==="Escape")kapat();};
  // #413/7: the same history as the project page (gecmis.js): what changed, moved up, stopped, finished, half done; per card when one is given
  if(window.gecmis){await window.gecmis.ac(p,PID,{kart:kd&&kd.kart||"",anahtar:kd&&!kd.kart?kd.baslik:"",baslik:kd?kd.baslik:"",kapat});const h=p.querySelector("h2");if(h)h.focus();}}
// two inks: a person approving an agent's text turns it dark; the share of human-approved cards is shown
function onayYuzde(){const L=S.dugumler.filter(d=>d.tur!=="not");return L.length?Math.round(L.filter(d=>d.yazan!=="ajan").length/L.length*100):100;}
// rules: when a card moves to a column, do something (5 ready, one click; one written in words, previewed before it runs)
const KURAL_HAZIR={
  "bitti-sonraki":{ad:"Bitti'ye gidince: sıradaki ajan işini başlat",ne:"bitti",yap:"baslat"},
  "takilan-not":{ad:"Takılan'a düşünce: projeye not düş",ne:"takilan",yap:"not"},
  "ajanda-ata":{ad:"Ajanlarda'ya gidince: kimsesizse en uygun ajana ver",ne:"ajanda",yap:"ajan"},
  "teslim-onizle":{ad:"Teslim'e gelince: telefonda önizleme adımı ekle",ne:"teslim",yap:"onizle"},
  "sende-hatirla":{ad:"Sende'ye gelince: sabah devrinde hatırlat",ne:"sende",yap:"hatirla"}};
const kurallar=()=>(S.kurallar=S.kurallar||["ajanda-ata"]);
const kuralTanim=id=>KURAL_HAZIR[id]||(S.kuralYaz||{})[id];
// the note goes through the save queue: sent beside a waiting canvas save it moved the project version under it (CI 40322957980: a false conflict)
function kuralCalistir(d,ne){const yapilan=[];kurallar().map(id=>[id,kuralTanim(id)]).filter(([,k])=>k&&k.ne===ne).forEach(([id,k])=>{
  if(k.yap==="baslat"){giden(d.id).map(dug).filter(x=>x&&x.durum==="sirada"&&uye(x.yapan)&&uye(x.yapan).tur==="ajan"&&gelen(x.id).every(g=>dug(g).durum==="bitti")).forEach(x=>{x.durum="calisiyor";x.adim_yazi="kuralla başladı";yapilan.push(`'${x.baslik.slice(0,30)}' başladı`);});}
  else if(k.yap==="not"){const pid=PID,metin=`Takıldı: ${d.baslik}`;kuyruk=kuyruk.then(()=>istek("/api/not",{liste:"projeler",id:pid,metin}));yapilan.push("projeye not düştü");}
  else if(k.yap==="ajan"&&!d.yapan){const a=enIyiAjan(d);if(a){d.yapan=a.id;yapilan.push(`${MASA.ek(a.ad,'e')} verildi`);}}
  else if(k.yap==="onizle"&&!giden(d.id).some(x=>/önizleme/i.test(dug(x).baslik))){const y=yeniDugum("kanit",{kaynak:d,sessiz:true});y.baslik="Telefonda önizleme: "+d.baslik.slice(0,30);y.yazan="ajan";yapilan.push("önizleme adımı eklendi");}
  else if(k.yap==="hatirla"){try{localStorage.removeItem("ellipix-devir-"+PID+"-"+new Date().toISOString().slice(0,10));}catch(_){}yapilan.push("sabah devrinde hatırlatılacak");}});
  if(yapilan.length)toast("Kural: "+yapilan.join(", "));return yapilan;}
function kuralOku(t){const m=trk(t),ne=/bitt/.test(m)?"bitti":/takil/.test(m)?"takilan":/ajan(lar|da)/.test(m)?"ajanda":/teslim/.test(m)?"teslim":/sende/.test(m)?"sende":/sira/.test(m)?"sirada":null;
  const yap=/basla/.test(m)?"baslat":/not/.test(m)?"not":/ajan.*(ver|ata)|(ver|ata).*ajan/.test(m)?"ajan":/onizle|telefon/.test(m)?"onizle":/hatirla|devir/.test(m)?"hatirla":null;
  if(!ne||!yap||!/gid|gel|dus|ol/.test(m))return null;const ad={bitti:"Bitti'ye",takilan:"Takılan'a",ajanda:"Ajanlarda'ya",teslim:"Teslim'e",sende:"Sende'ye",sirada:"Sırada'ya"}[ne]+" gidince: "+{baslat:"sıradaki ajan işini başlat",not:"projeye not düş",ajan:"kimsesizse en uygun ajana ver",onizle:"telefonda önizleme adımı ekle",hatirla:"sabah devrinde hatırlat"}[yap];return{ne,yap,ad};}
function kuralBlok(){const aktif=new Set(kurallar()),yaz=S.kuralYaz||{};
  return`<div class="kurallar"><span class="etiket">${TS("kurallarKartBirSutuna")}</span>${Object.entries(Object.assign({},KURAL_HAZIR,yaz)).map(([id,k])=>`<label class="kural"><input type="checkbox" data-kural="${esc(id)}" ${aktif.has(id)?"checked":""}> ${esc(k.ad)}</label>`).join("")}
    <div class="kural-yaz"><input id="kuralGir" placeholder="${TS("kendinYazTakilanA")}" aria-label="Kural yaz"><button type="button" class="dug2" id="kuralOnizle">${TS("onizle")}</button></div><div id="kuralSonuc"></div></div>`;}
function kuralBagla(sb){sb.querySelectorAll("[data-kural]").forEach(c=>c.onchange=()=>{const L=new Set(kurallar());c.checked?L.add(c.dataset.kural):L.delete(c.dataset.kural);S.kurallar=[...L];ciz();});
  const b=sb.querySelector("#kuralOnizle");if(b)b.onclick=()=>{const k=kuralOku(sb.querySelector("#kuralGir").value),y=sb.querySelector("#kuralSonuc");
    if(!k){y.innerHTML=`<p class="uyari gri">${TS("anlayamadimOrnekBittiYe")}</p>`;return;}
    y.innerHTML=`<div class="kural-on"><b>Bu kural:</b> ${esc(k.ad)}. Henüz çalışmıyor.<button type="button" class="dug2 ana" id="kuralEkle">${TS("kuraliEkle")}</button></div>`;
    y.querySelector("#kuralEkle").onclick=()=>{const id="yaz-"+Date.now().toString(36);S.kuralYaz=Object.assign({},S.kuralYaz,{[id]:k});S.kurallar=[...kurallar(),id];toast("Kural eklendi: "+k.ad);ciz();};};}

/* ---------- #269: which model did this step and why; three wow moments (Tell the queue, Record strip, Side-by-side delivery);
   #268: focus mode (F) ---------- */
// the agent and the reason: the person's own choice for this work, the private rule, or the default for its kind of work
function modelNeden(d){const y=uye(d.yapan);if(!y||y.tur!=="ajan")return null;const A=ns.ASISTAN||{},ad=k=>(A[k]&&A[k].ad)||k;
  if(d.model&&A[d.model])return{model:ad(d.model),neden:TS("buIsteSeninSecimin")};
  if(d.gizli){const k=(V.varsay||{}).gizli||"yerel";return{model:ad(k),neden:TS("gizliIsYalnizYerel3")};}
  const rol=/arastir|ders/.test(d.bec||"")?"arastirma":/gorsel|kurgu|ses/.test(d.bec||"")?"gorsel":"yazi",k=(V.varsay||{})[rol];
  const rolAd={arastirma:"araştırma",gorsel:"kurgu ve görsel",yazi:"yazı"}[rol];
  return{model:k?ad(k):y.ad,neden:k?`${rolAd} işi: Ajanlar › varsayılan`:`${y.ad} bu işin yapanı`};}
const modelSat=d=>{const m=modelNeden(d);return m?`<div class="model-sat" title="${TS("buAdimiHangiModel")}">◆ ${esc(m.model)} · <span>${esc(m.neden)}</span></div>`:"";};
// Tell the queue: what you type in Ctrl+K can run now, wait in the queue, or get a plan first
function kuyrukDugmeleri(m,metin){const s=m.querySelector(".kuyruk");if(!s)return;s.hidden=!metin.trim();s.dataset.metin=metin.trim();}
function kuyrukYap(ne,metin){menuKapat();if(!metin)return;
  if(ne==="simdi"){gorunumSec("tuval");ns.soyle(metin);return;}
  if(ne==="kuyruk"){const d=yeniDugum("is",{sessiz:true});d.baslik=metin.slice(0,120);d.durum="sirada";d.yazan="insan";ciz();toast(`Kuyruğa eklendi: '${d.baslik.slice(0,40)}' · ${ASAMA[d.asama]}, sırada`);return;}
  if(ne==="plan"){const d=yeniDugum("karar",{sessiz:true});d.baslik=("Plan: "+metin).slice(0,120);d.asama=2;d.ox=24;d.oy=bosYer(2,24,UST);d.yazan="insan";ciz();gorunumSec("tuval");ns.soyle("Önce plan: "+metin);toast(TS("oncePlanPlanAsamasina"));}}
// Record strip: a proven job replayed in 20 seconds, from what really happened to it
async function kayitBandi(d){if(!d)return;const J=await istek("/api/v2/canvas/log?proje="+encodeURIComponent(PID)),anahtar=d.baslik.slice(0,24).toLocaleLowerCase("tr");
  const olay=[];const y=uye(d.yapan);gelen(d.id).map(dug).filter(Boolean).forEach(g=>olay.push({ne:`Önce: '${g.baslik.slice(0,40)}' ${g.durum==="bitti"?"bitti":"bekleniyor"}`}));
  olay.push({ne:`Yapan: ${y?y.ad:"kimse"}${modelNeden(d)?` · ${modelNeden(d).model}`:""}`});
  ((J&&J.gunluk)||[]).filter(r=>String(r.ayrinti||"").toLocaleLowerCase("tr").includes(anahtar)).reverse().forEach(r=>olay.push({ne:`${String(r.zaman).slice(5,16).replace("T"," ")} · ${r.kim||""} · ${r.ne||""}`}));
  if(d.kanit)olay.push({ne:`Kaynak: ${typeof d.kanit==="string"?d.kanit.slice(0,80):"eklendi"}`});olay.push({ne:d.durum==="bitti"?`Bitti${d.bitis?" · "+String(d.bitis).slice(0,10):""}`:`Şu an: ${DURUM[d.durum]||d.durum}`});
  let b=$("#kayitBand");if(b)b.remove();b=document.createElement("div");b.className="kayit-band";b.id="kayitBand";b.setAttribute("role","region");b.setAttribute("aria-label",TS("kayitBandi"));
  b.innerHTML=`<div class="kb-ust"><span class="etiket">Kayıt bandı · ${esc(d.baslik.slice(0,50))}</span><button type="button" id="kbKapat2" aria-label="Kapat">✕</button></div><div class="kb-cubuk"><i></i></div><ol>${olay.map(o=>`<li>${esc(o.ne)}</li>`).join("")}</ol>`;
  $("#tuvalKap").appendChild(b);V.secili=d.id;ciz();gorunurYap(d);const L=[...b.querySelectorAll("li")],sure=20000,t0=performance.now(),az=matchMedia("(prefers-reduced-motion: reduce)").matches;
  const kapat=()=>{cancelAnimationFrame(b._raf);b.remove();};$("#kbKapat2").onclick=kapat;
  if(az){L.forEach(l=>l.classList.add("on"));b.querySelector(".kb-cubuk i").style.width="100%";return;}
  const adim=t=>{if(!b.isConnected)return;const u=Math.min(1,(t-t0)/sure);b.querySelector(".kb-cubuk i").style.width=u*100+"%";L.forEach((l,i)=>l.classList.toggle("on",i<=Math.floor(u*L.length)));b.dataset.ilerleme=u.toFixed(3);if(u<1)b._raf=requestAnimationFrame(adim);};b._raf=requestAnimationFrame(adim);}
// Side-by-side delivery: two cheap agents try the same work, a decision card lets the person keep the better one
function yanYana(d){if(!d||d.durum==="bitti")return;const aj=UYE.filter(u=>u.tur==="ajan").sort((a,b)=>yuk(a.id)-yuk(b.id));if(!aj.length)return toast(TS("bagliAjanYokOnce"));
  const a1=aj[0],a2=aj[1]||aj[0],kisa=d.baslik.slice(0,40),oy=bosYer(d.asama,d.ox??24,(d.oy??UST)+NH+40);
  const ds=[{tip:"ajan",baslik:`A: ${kisa}`,yapan:a1.id,maliyet:.2,gun:.5,bec:d.bec||"",kol:0,sat:0},{tip:"ajan",baslik:`B: ${kisa}${a2===a1?" (başka yoldan)":""}`,yapan:a2.id,maliyet:.2,gun:.5,bec:d.bec||"",kol:0,sat:1},
    {tip:"karar",baslik:`İyisini seç: ${kisa}`,yapan:V.bakan,maliyet:0,gun:.25,bec:"karar",kol:1,sat:.5}].map(x=>{const v=tipVeri(x.tip);return Object.assign(x,{tur:v.tur,durum:"sirada",ox:(d.ox??24)+x.kol*LW,oy:oy+x.sat*(NH+40)});});
  ds[2].secim=[ds[0].baslik,ds[1].baslik]; // canvas-only options (a step's own options come from the project)
  V.hayalet={ad:"Yan yana teslim",metin:"Yan yana: "+kisa,anc:null,as:d.asama,ds,ks:[[0,2],[1,2],[2,d.id]],ops:[],asistan:V.asistan,cagri:[`Yan yana teslim · ${a1.ad} ve ${a2.ad} · en ucuz iki ajan`]};V.geriSon=null;
  V.sohbet.push({kim:"Oda",metin:`İki ajan aynı işi yapacak (${a1.ad}, ${a2.ad}); bitince iyisini sen seçersin. Uygula'ya basınca olur.`});ciz();sigdir();}
// a canvas-only decision (Side by side): the chosen option stays, the other one goes to the archive
function yerelKarar(d,cevap){d.cevap=cevap;d.durum="bitti";d.kanit="seçildi: "+cevap;const diger=(d.secim||[]).filter(s=>s!==cevap);
  diger.forEach(t=>{const x=S.dugumler.find(n=>n.baslik===t);if(x){S.arsiv=(S.arsiv||[]).concat(x);S.dugumler=S.dugumler.filter(n=>n!==x);S.kenarlar=S.kenarlar.filter(k=>k[0]!==x.id&&k[1]!==x.id);}});
  V.yeniMuhur=d.id;toast(`${TS("secildi")} ${cevap}. Öteki arşive kaldırıldı.`);ciz();}
// focus mode (#268 B): only the canvas, F or the button toggles, Esc leaves
function odak(ac){if(window.tamEkran)return window.tamEkran(ac);const on=document.documentElement.classList.toggle("odak",ac??!document.documentElement.classList.contains("odak"));if(on)tamIpucuKapat();requestAnimationFrame(sigdir);return on;}

/* ---------- a decision step with options: the person picks one (the desk's own decision rules run on the server) ---------- */
function kararMenu(b,d){if(!d.adim){const r=b.getBoundingClientRect();menuKapat();const m=document.createElement("div");m.className="menu";m.id="tvMenu";
    m.innerHTML=`<div class="etiket" style="padding:6px 10px">Karar · ${esc(d.baslik.slice(0,40))}</div>`+d.secim.map((s,i)=>`<button data-sec="${i}"><span class="ikon">◆</span>${esc(s)}</button>`).join("");KOK.appendChild(m);
    m.style.left=Math.max(8,Math.min(r.left,innerWidth-m.offsetWidth-10))+"px";m.style.top=Math.max(8,Math.min(r.bottom+4,innerHeight-m.offsetHeight-10))+"px";
    m.addEventListener("click",e=>{const s=e.target.closest("[data-sec]");if(s){menuKapat();yerelKarar(d,d.secim[+s.dataset.sec]);}});return;}menuKapat();const r=b.getBoundingClientRect(),m=document.createElement("div");m.className="menu";m.id="tvMenu";
  m.innerHTML=`<div class="etiket" style="padding:6px 10px">Karar · ${esc(d.baslik.slice(0,40))}</div>`+d.secenekler.map((s,i)=>`<button data-sec="${i}"><span class="ikon">◆</span>${esc(s)}</button>`).join("")+
    `<div class="ayrac"></div><input id="kararKendi" placeholder="${TS("kendiCevabin")}" aria-label="${TS("kendiCevabin2")}" autocomplete="off">`;
  KOK.appendChild(m);m.style.left=Math.max(8,Math.min(r.left,innerWidth-m.offsetWidth-10))+"px";m.style.top=Math.max(8,Math.min(r.bottom+4,innerHeight-m.offsetHeight-10))+"px";
  const ver=async cevap=>{menuKapat();if(!cevap)return;const j=await istek("/api/adim",{id:PID,adim:d.adim,cevap});if(j&&j.ok!==false){toast(`Karar verildi: ${cevap}`);await durumAl(PID,true);}};
  m.addEventListener("click",e=>{const s=e.target.closest("[data-sec]");if(s)ver(d.secenekler[+s.dataset.sec]);});
  m.querySelector("#kararKendi").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();ver(e.target.value.trim());}});}

/* ---------- the open canvas: load from the project, save every change back ---------- */
let PID=null,SURUM=0,YUKLENIYOR=false,kayitT=0,planli=false,bekleyen=0,kuyruk=Promise.resolve(),PROJE=null,KOPUK=false;
// every write names the versions it read (the desk's version lock, X-Rota-Surum); answers bring the new versions back
async function istek(yol,govde,tekrar){try{const r=await fetch(yol,govde===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Rota-Surum":JSON.stringify(MASA.surumler())},body:JSON.stringify(govde)});
  const j=await r.json().catch(()=>({}));j._kod=r.status;KOPUK=false;
  if(j._surum)MASA.surumKoy(j._surum);
  if(r.status===428&&j._surumler&&!tekrar){MASA.surumKoy(j._surumler);return istek(yol,govde,true);}
  const ne=j.hata||(govde!==undefined&&(((j.data||{}).words||{})[MASA.dil()]||(j.error||{}).message)); /* the envelope's error too: a card's Start with no agent said nothing at all (31 Oct) */
  if(!r.ok&&r.status!==409&&ne)toast(ne,true);return j;}catch(_){if(!KOPUK)toast(TS("sunucuyaUlasilamadiDegisikli"),true);KOPUK=true;return null;}} // one note per outage, not one per retry
const TEMIZ=new Set(["x","y","_r","_m","secenekler"]);
const kayitDurumu=()=>JSON.parse(JSON.stringify(S,(k,v)=>TEMIZ.has(k)?undefined:v));
// "_y": a step card's title, doer and state as the canvas loaded them; only what the person changes goes to the step
const yuklenen=()=>S.dugumler.forEach(d=>{if(d.adim)d._y={baslik:d.baslik,yapan:d.yapan,durum:d.durum};});
function kayitYaz(k){const e=$("#kayitDurum");if(!e)return;e.dataset.k=k;e.querySelector("span").textContent=k==="bekle"?"kaydediliyor…":k==="hata"?"kaydedilmedi":PID==="taslak"?TS("taslakOtomatikSaklaniyor"):"kaydedildi";}
// planned/pending: a save is planned or queued behind this one, so "saved" waits for the last of them
function kaydetPlanla(){if(!PID||YUKLENIYOR)return;clearTimeout(kayitT);kayitYaz("bekle");planli=true;kayitT=setTimeout(()=>{planli=false;bekleyen++;kuyruk=kuyruk.then(()=>kaydet()).finally(()=>{bekleyen--;});},350);}
async function kaydet(zorla){if(!PID)return;const pid=PID,j=await istek("/api/v2/canvas/save",{proje:pid,surum:SURUM,durum:kayitDurumu()});
  if(pid!==PID)return;
  if(!j){kayitYaz("hata");clearTimeout(kayitT);kayitT=setTimeout(()=>{kuyruk=kuyruk.then(kaydet);},3000);return;} // no server: says so and tries again until it is back
  if(j.ok){SURUM=j.surum;Object.entries(j.adimlar||{}).forEach(([n,a])=>{const d=dug(n);if(d)d.adim=a;});yuklenen();SON=JSON.stringify(S);cakismaKapat();kayitYaz(planli||bekleyen>1?"bekle":"ok");return;}
  kayitYaz("hata");
  if(j._kod===409&&j.kod==="VERSION_CONFLICT"){if(j._surumler)MASA.surumKoy(j._surumler);
    if(j.kayit==="tuval"&&!zorla)return kaydet(true); // another project's canvas was saved meanwhile: this one's own check (surum) still guards it
    cakismaGoster(j);return;}
  if(j._kod===409){cakismaGoster(j);return;} // the same canvas was saved in another tab: the person picks, nothing typed is lost
  if(j._kod===400)await durumAl(pid,true); // refused (e.g. a loop): the server's last good state comes back
}
// the project changed somewhere else since the canvas read it: two answers, the person picks
function cakismaGoster(j){let b=$("#cakisma");if(!b){b=document.createElement("div");b.id="cakisma";b.className="cakisma";b.setAttribute("role","alertdialog");KOK.querySelector(".tv-oda").appendChild(b);}
  b.innerHTML=`<b>${TS("buProjeBaskaBir")}</b><span>${TS("seninSonDegisikliginHenuz")}</span><button type="button" class="dug2" id="ckYukle">${TS("sonHaliYukle")}</button><button type="button" class="dug2 ana" id="ckBenim">Benimkini kaydet</button>`;
  // the latest comes in; what this tab had stays one Ctrl+Z away
  $("#ckYukle").onclick=async()=>{const benim=JSON.stringify(S);cakismaKapat();if(await durumAl(PID,true)){GERI.push(benim);gecmisDug();toast(MASA.T("tv_seninki"));}};
  // the canvas' version is read again, then this tab's state is saved over it; only the fields changed here go to the steps (see "_y")
  $("#ckBenim").onclick=()=>{cakismaKapat();kuyruk=kuyruk.then(async()=>{const r=await istek("/api/v2/canvas/status?proje="+encodeURIComponent(PID));if(r&&r.surum!=null)SURUM=r.surum;if(r&&r._surumler)MASA.surumKoy(r._surumler);return kaydet(true);});};
}
function cakismaKapat(){const b=$("#cakisma");if(b)b.remove();}
// "save everything now" (TV.kaydet) also sends the board's and the drawing's waiting saves: one left on its timer landed after a reset as a 409 (CI 40300800210)
const BEKLEYEN=[];
// the project is taken when the save is asked for: a save still queued when the person opens another project goes to
// its own project with that project's version (audit Tur 12: A's drawing landed in B), never to the one open now
async function parcaKaydet(parca,veri){const pid=PID;if(!pid)return;kuyruk=kuyruk.then(async()=>{
  let surum=pid===PID?SURUM:null;const tut=x=>{if(pid===PID)SURUM=x;surum=x;};
  if(surum==null){const r=await istek("/api/v2/canvas/status?proje="+encodeURIComponent(pid));if(!r||r.surum==null)return;surum=r.surum;}
  let j=await istek("/api/v2/canvas/save",{proje:pid,surum,parca,veri});
  if(j&&j._kod===409&&j.kod==="VERSION_CONFLICT"){if(j._surumler)MASA.surumKoy(j._surumler);j=await istek("/api/v2/canvas/save",{proje:pid,surum,parca,veri});}
  if(j&&j.ok)tut(j.surum);else if(j&&j._kod===409){const r=await istek("/api/v2/canvas/status?proje="+encodeURIComponent(pid));if(r&&r.surum!=null){tut(r.surum);const k=await istek("/api/v2/canvas/save",{proje:pid,surum,parca,veri});if(k&&k.ok)tut(k.surum);}}});return kuyruk;}
function bakanCiz(){const s=$("#bakan");s.innerHTML=UYE.filter(u=>u.tur==="insan").map(u=>`<option value="${esc(u.id)}" ${u.id===V.bakan?"selected":""}>${esc(u.ad)} (${esc(u.rol.split(" · ").slice(-1)[0].toLocaleLowerCase("tr"))})</option>`).join("");
  $(".bakan").hidden=UYE.filter(u=>u.tur==="insan").length<2;
  canliYaz();
  $("#kisiler").innerHTML=UYE.filter(u=>u.tur==="insan").slice(0,3).map((u,i)=>`<i style="background:${i?"#E8590C":"var(--yazi2)"};color:${i?"#fff":"var(--ters)"}">${esc(u.ad[0])}</i>`).join("");}
function temaYaz(){const g=MASA.tema()==="gece";const b=$("#temaDug");b.textContent=g?TS("gunduz"):"◑ Gece";b.setAttribute("aria-pressed",g);}
// opening a project is awaited by what asked for it (Turn into a project moves the Draft's cards in only after the project is
// on screen): ACILIS holds the waiters per project. The newest open the person asked for wins: an older read that
// answers late (a slow connection) is dropped, never drawn over the newer one.
const ACILIS=new Map();let ACILAN=0;
function acildiBildir(pid,ok){(ACILIS.get(pid)||[]).forEach(f=>f(ok));ACILIS.delete(pid);}
function acildi(pid){return new Promise(ok=>{if(PID===pid&&!YUKLENIYOR&&!ACILIS.has(pid))return ok(true);ACILIS.set(pid,[...(ACILIS.get(pid)||[]),ok]);});}
async function durumAl(pid,koru){
  if(pid!==PID)BEKLEYEN.forEach(f=>f());  // the board's and the drawing's waiting saves go to the project they were made in
  const no=koru?ACILAN:++ACILAN;  // a refresh keeps the current number: an open asked for after it outranks it
  if(!koru)for(const k of[...ACILIS.keys()])if(k!==pid)acildiBildir(k,false);  // the person moved on to another project
  const j=await istek("/api/v2/canvas/status?proje="+encodeURIComponent(pid));
  if(no!==ACILAN)return false;  // a newer open was asked for while this read was on its way
  if(!j||j._kod!==200){toast(MASA.T("tv_yok"));acildiBildir(pid,false);return false;}
  YUKLENIYOR=true;const ayniProje=pid===PID;PID=pid;ODA.pid=pid;SURUM=j.surum||0;PROJE=j.proje;
  let st=j.durum,yeni=false;if(!st&&pid==="ornek"){st=ilkVeri();yeni=true;}
  st=st||{dugumler:[],kenarlar:[],gizlenen:[],sayac:1};
  // the main agent's default name follows the language (AD() in cekirdek.js does the same): EN "Assistant"
  UYE.splice(0,UYE.length,...(st.ekip||[]).map(u=>u.tur==="ajan"&&u.ad==="Asistan"&&MASA.dil()==="en"?{...u,ad:"Assistant"}:u));yerine(KAYNAK,st.kaynak||{});
  yerine(S,Object.assign({gizlenen:[],sayac:1,kenarlar:[]},st));S.ekip=UYE;S.kaynak=KAYNAK;sutunUygula();insanAdi();
  if(!koru||!ayniProje){V.secili=null;V.kaynak=null;V.kenar=null;V.hayalet=null;V.ac=new Set();V.canli=null;V.geriSon=null;if(ns.asistanSifirla)ns.asistanSifirla();}
  if(!UYE.some(u=>u.id===V.bakan))V.bakan=(UYE.find(u=>u.tur==="insan")||{}).id||null;
  if(!S.dugumler.some(d=>d.ox!=null))yerlestir();else S.dugumler.forEach(d=>{if(d.ox==null){d.ox=24;d.oy=bosYer(d.asama,24,UST);}});
  $("#projeAd").textContent=pid==="ornek"?MASA.T("tv_ornek"):pid==="taslak"?"Taslak":(PROJE&&PROJE.ad)||pid;kayitYaz("ok");
  $("#projeIk").innerHTML=pid==="taslak"?GIK.cizim:window.projeKarakter&&pid!=="ornek"?window.projeKarakter(pid,18):"";$("#projeCevir").hidden=pid!=="taslak";
  if(ns.sekmeCiz)ns.sekmeCiz();
  $("#alanDug").textContent=`Proje alanı · ${Object.keys(KAYNAK).length}`;
  bakanCiz();ekipCiz();temaYaz();
  if(j._surumler)MASA.surumKoy(j._surumler);yuklenen();
  GERI=[];ILERI=[];SON=null;ciz();devirCiz();enUygula(KOK);YUKLENIYOR=false;
  if(ns.tahtaYukle)ns.tahtaYukle(j.tahta,yeni||!ayniProje);if(ns.cizimYukle)ns.cizimYukle(j.cizim,!ayniProje,j.cizim_dosya);
  if(yeni){if(!S.dugumler.some(d=>d.ox==null))ozTest();kaydetPlanla();}
  acildiBildir(pid,true);
  return true;
}
async function ac(pid){
  let g="tuval";try{g=localStorage.getItem("ellipix-tuval-gor")||"tuval";}catch(_){}
  if(innerWidth<760&&g==="tuval")g="liste"; // phone: no canvas, vertical flow (not saved: a wide screen later still opens the canvas)
  if(!await durumAl(pid,false))return;
  if(window.studioWanted===pid){g="studio";window.studioWanted=null;}
  gorunumSec(g,true);setTimeout(tamIpucu,400);
  if(ODA.hedef&&ODA.hedef.proje===pid){const x=ODA.hedef;ODA.hedef=null;setTimeout(()=>araGit(Object.assign({},x,{yer:x.gor})),60);}
}
async function tazele(ilk){ // the desk redraws every 30 s: pull the project's latest steps when nothing is waiting to be saved
  temaYaz();if(ilk)gorunumSec(V.g,true);
  if(!PID||kayitT&&SON!==JSON.stringify(S))return;
  const j=await istek("/api/v2/canvas/status?proje="+encodeURIComponent(PID));
  // only a newer canvas is pulled: a read that left before our own save landed carries an older number, and taking it
  // back made the next save a spurious 409 (layer versions only move forward)
  if(j&&j._kod===200&&(j.surum>SURUM||kartIzi(j.durum)!==kartIzi(S))&&!is&&!V.hayalet)await durumAl(PID,true);
}
// a card's state lives outside the layer number: a run that stopped moves no number, so the cards themselves are compared
function kartIzi(st){return JSON.stringify(((st||{}).dugumler||[]).filter(d=>d.kart).map(d=>[d.id,d.durum,d.ajan_bekliyor,d.adim_yazi]));}
// the open page follows a running card by itself (often while one runs, otherwise at the desk's own pace)
let kartSayac=0;
setInterval(()=>{const yarim=(S.dugumler||[]).some(d=>d.kart&&d.durum==="calisiyor");
  if(++kartSayac%6&&!yarim||!ODA.acik||document.hidden)return;tazele(false);},5000);
$("#temaDug").onclick=()=>{const t=document.getElementById("tema");if(t)t.click();setTimeout(()=>{temaYaz();if(ns.cizimTema)ns.cizimTema();},60);};
$("#projeSec").onclick=e=>{menuKapat();const r=e.currentTarget.getBoundingClientRect(),m=document.createElement("div");m.className="menu";m.id="tvMenu";
  const L=((MASA.veri()||{}).projeler||[]).filter(p=>!["arsiv","tuttu","tutmadi"].includes(p.durum));
  m.innerHTML=`<div class="etiket" style="padding:6px 10px">Hangi projenin tuvali?</div><div class="liste">${L.map(p=>`<button data-pr="${esc(p.id)}" class="${p.id===PID?"ilk":""}"><span class="ikon">■</span>${esc(p.ad.slice(0,48))}<small>${(p.adimlar||[]).length} ${TS("adim")}</small></button>`).join("")}<div class="ayrac"></div><button data-pr="ornek" class="${PID==="ornek"?"ilk":""}"><span class="ikon">◇</span>${esc(MASA.T("tv_ornek"))}<small>${TS("ornek")}</small></button></div>`;
  KOK.appendChild(m);m.style.left=r.left+"px";m.style.top=r.bottom+6+"px";
  m.addEventListener("click",ev=>{const b=ev.target.closest("[data-pr]");if(!b)return;menuKapat();MASA.git("tuval",b.dataset.pr);});};

/* ---------- Ctrl+K in the room: this project's cards, board and drawing, other projects' canvases, and everything the desk finds ---------- */
let araT=0;
function araAc(){menuKapat();const m=document.createElement("div");m.className="menu ara-pal";m.id="tvMenu";
  m.innerHTML=`<div class="etiket" style="padding:6px 10px">${TS("herSeydeAraCtrl")}</div><input id="tvAra" placeholder="${TS("isNotTahtaKarti2")}" aria-label="${TS("herSeydeAra")}" autocomplete="off"><div class="kuyruk" hidden><button type="button" data-kuyruk="simdi" title="${TS("asistanHemenOnersin")}">${TS("simdiYap")}</button><button type="button" data-kuyruk="kuyruk" title="${TS("islerAsamasinaSirayaKoy")}">${TS("kuyrugaEkle")}</button><button type="button" data-kuyruk="plan" title="${TS("planAsamasinaKararKoy")}">${TS("oncePlan")}</button></div><div class="liste" role="listbox"></div>`;
  KOK.appendChild(m);m.style.left=Math.max(8,(innerWidth-520)/2)+"px";m.style.top="70px";m.style.width="520px";
  const g=m.querySelector("input"),L=m.querySelector(".liste");let son=[];g.focus(); // at once: keys typed right after Ctrl+K land in the box, not on the canvas (N would open the insert menu)
  const yerel=q=>{const k=q.split(/\s+/),uy=t=>{const f=MASA.kucult(t);return k.every(w=>f.includes(w));},o=[];
    S.dugumler.forEach(d=>{if(uy(d.baslik+" "+(d.not||"")))o.push({tur:d.tur==="not"?"Not":"Tuval",baslik:d.baslik,alt:ASAMA[d.asama],yer:"tuval",id:d.id});});
    ((ns.PB&&ns.PB.kartlar)||[]).forEach(c=>{if(uy((c.baslik||"")+" "+(c.metin||"")))o.push({tur:"Tahta",baslik:c.baslik,alt:c.metin||"",yer:"pano",id:c.id});});
    const ex=ns.EXget&&ns.EXget();((ex&&ex.api&&ex.api.getSceneElements())||[]).forEach(e=>{if(e.type==="text"&&!e.isDeleted&&uy(e.text))o.push({tur:"Çizim",baslik:e.text,alt:"",yer:"cizim",id:e.id});});
    Object.entries(KAYNAK).forEach(([key,x])=>{if(uy(x.ad+" "+(x.ozet||"")))o.push({tur:x.tur,baslik:x.ad,alt:TS("projeAlani2"),yer:"kaynak",id:key});});
    return o;};
  const ciz_=async()=>{const q=MASA.kucult(g.value.trim());if(q.length<2){L.innerHTML=`<div class="bos-sonuc">En az 2 harf yaz.</div>`;return;}
    const ic=yerel(q),masa=MASA.ara().filter(x=>{const f=MASA.kucult((x.baslik||"")+" "+(x.alt||""));return q.split(/\s+/).every(w=>f.includes(w));}).slice(0,12).map(x=>Object.assign({yer:"masa"},x));
    let dis=[];try{const j=await istek("/api/v2/canvas/search?q="+encodeURIComponent(g.value.trim()));dis=((j&&j.sonuc)||[]).filter(x=>x.proje!==PID).slice(0,10).map(x=>Object.assign({yer:"proje"},x));}catch(_){}
    son=[...ic.slice(0,20),...dis,...masa];
    L.innerHTML=son.map((x,i)=>`<button data-sn="${i}" class="${i?"":"ilk"}"><span class="ikon">${x.yer==="masa"?"↗":x.yer==="proje"?"⇢":"■"}</span>${esc(String(x.baslik).slice(0,60))}<small>${esc(x.tur)}${x.alt?" · "+esc(String(x.alt).slice(0,30)):""}</small></button>`).join("")||`<div class="bos-sonuc">${TS("sonucYok")}</div>`;};
  g.addEventListener("input",()=>{kuyrukDugmeleri(m,g.value);clearTimeout(araT);araT=setTimeout(ciz_,120);});
  m.querySelector(".kuyruk").addEventListener("click",e=>{const b=e.target.closest("[data-kuyruk]");if(b)kuyrukYap(b.dataset.kuyruk,g.value.trim());});
  // Enter opens the first real result; "tell the queue" (it makes work) only on its own click (bug hunt Y5)
  g.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();const b=[...L.querySelectorAll("[data-sn]")].find(b=>!String(son[+b.dataset.sn].git||"").startsWith("__eylem:ky_"));if(b)b.click();}if(e.key==="Escape")menuKapat();});
  L.addEventListener("click",e=>{const b=e.target.closest("[data-sn]");if(!b)return;const x=son[+b.dataset.sn];menuKapat();araGit(x);});
  setTimeout(()=>g.focus(),0);}
function araGit(x){if(x.yer==="masa")return MASA.ac(x);
  if(x.yer==="proje"){ODA.hedef=x;return MASA.git("tuval",x.proje);}
  if(x.yer==="kaynak"){V.kaynak="*";gorunumSec("tuval");return;}
  if(x.yer==="tuval"||x.gor==="tuval"){V.secili=x.id;gorunumSec("tuval");const d=dug(x.id);if(d)requestAnimationFrame(()=>gorunurYap(d));return;}
  if(x.yer==="pano"||x.gor==="pano"){gorunumSec("pano");setTimeout(()=>ns.tahtaSec&&ns.tahtaSec(x.id),80);return;}
  if(x.yer==="cizim"||x.gor==="cizim")gorunumSec("cizim");}
addEventListener("keydown",e=>{if(!ODA.acik)return;if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();e.stopImmediatePropagation();araAc();}},true);
window.TUVAL_ARAMA=q=>istek("/api/v2/canvas/search?q="+encodeURIComponent(q)).then(j=>((j&&j.sonuc)||[]).map(x=>({tur:"Tuval · "+x.tur,baslik:x.baslik,alt:x.alt,git:"tuval",altgit:x.proje})));
/* ================================================================ English: the room's own words (the person's cards, notes and the sample's content stay as written)
   The words live in bolumler/tuval-sozluk.js (TR/EN) and the code reads them with TS("key"). The same pairs still translate
   what the room draws from a sentence the code builds around a value (text, title, placeholder, aria-label).
   shortcut: those built sentences are matched phrase by phrase; give each its own key (a function value) as they are touched. */
const EN=(()=>{const y=SOZ(),en=y.en||{};return Object.entries(y.tr||{}).filter(([,v])=>typeof v==="string").map(([k,v])=>[v,en[k]??v]);})();
const enRe=new RegExp("(?<![\\p{L}\\p{N}])("+EN.map(x=>x[0]).sort((a,b)=>b.length-a.length).map(s=>s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")).join("|")+")(?![\\p{L}\\p{N}])","gu");
const enMap=new Map(EN);
const enCevir=t=>t.split(/('[^']*')/).map((p,i)=>i%2?p:p.replace(enRe,m=>enMap.get(m)??m)).join(""); // 'quoted' = a card's own title
// what the person or the project wrote is never translated
const VERI_SEC="[data-gelen],[data-ozet],.gc-ne,#fKay option:not(:first-child),.dugum h4,.dugum.hayal h4,.pn-kart .pn-ic b,.pn-kart p,.pn-kart .tur .tar,.pn-cer .bas span,.kaynak b,.kay-oz,.msj.sen,.kb-kart b,.hay-sat>span:nth-child(2),.hay-sat small,.yap div,#secBlok h2,.oneri .metin b,#projeAd,.ders-tasi p,#tvMenu .liste,.tel-ekran,#czAlan,.baglam,.kay-is,.bg-sat button,.devir p";
function enUygula(kok){if(MASA.dil()!=="en"||!kok)return;
  const w=document.createTreeWalker(kok,NodeFilter.SHOW_TEXT);let n;const L=[];while((n=w.nextNode()))L.push(n);
  L.forEach(n=>{const p=n.parentElement;if(!p||p.closest(VERI_SEC)||p.matches(".satir .bas,.tk-kart"))return; /* a row's own title text stays; its labels are translated */const v=n.nodeValue;if(/[^\s]/.test(v)){const y=enCevir(v);if(y!==v)n.nodeValue=y;}});
  (kok.querySelectorAll?[kok,...kok.querySelectorAll("[title],[placeholder],[aria-label]")]:[]).forEach(e=>{if(!e.getAttribute||e.closest(VERI_SEC))return;["title","placeholder","aria-label"].forEach(a=>{const v=e.getAttribute(a);if(v){const y=enCevir(v);if(y!==v)e.setAttribute(a,y);}});});}
// only what was just drawn is looked at (dragging redraws lines every frame: those are SVG and skipped)
// right in the observer (a microtask, before paint): no Turkish flash, and it works in a background tab too
new MutationObserver(R=>{if(MASA.dil()!=="en")return;const L=new Set();R.forEach(r=>r.addedNodes.forEach(n=>{const e=n.nodeType===3?n.parentElement:n;if(e&&e.nodeType===1&&!(e instanceof SVGElement))L.add(e);}));
  L.forEach(e=>{if(e.isConnected)enUygula(e);});}).observe(KOK,{childList:true,subtree:true});

Object.assign(ns,{S,V,UYE,KAYNAK,ASAMA,TURLER,DURUM,TIP,LW,NW,NH,BOS,UST,LX,LWS,KOK,ODA,MASA,$,tl,esc,trk,uye,dug,gelen,giden,ulasir,baglaDene,sirali,zaman,
  uyarilar,UYARI_AD,TS,kilitli,burada,enIyiAjan,oneriler,oneriUygula,bosYer,ciz,sigdir,toast,geriAl,gorunumSec,tipVeri,tekerlek,atalet,izEkle,yerine,ORNEK,hesap,tavan,
  modelNeden,kayitBandi,yanYana,odak,kuyrukYap,yeniDugum,kuralCalistir,gunlukAc,onayYuzde,enUygula,enCevir,hayaletKonum,menuKapat,kaydetPlanla,parcaKaydet,istek,ilkVeri,canliBitir,yerlestir,darbogaz,acildi,PID:()=>PID,
  ajanOf,sahipOf,kisiAv,kayBul,modelSat,yerelKarar,benUye,profil,eylem,araclar,kayOf,sutunUygula,VARSAYILAN_SUTUN,TASLAK_SUTUN,kap,dunyaNokta,gorunurYap,donustur,seritBasKonum,menuAc,durumAl,kaydet:()=>{clearTimeout(kayitT);BEKLEYEN.forEach(f=>f());kuyruk=kuyruk.then(()=>kaydet());return kuyruk;},bekleyenEkle:f=>BEKLEYEN.push(f),
  kayitYaz,uzerine,GIK,araAc,PROJE:()=>PROJE,surumSifirla:()=>{SURUM=0;}});
for(const m of window.TUVAL_MODUL)Object.assign(ns,m(ns));
return{ac,tazele};
}
})();
