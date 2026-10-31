/* Ellipix · the canvas's new look (owner 31 Oct: "a modern way, if there is one; you decide"; the promise back: shown next
   to the old one, never the default until the owner saw it, the old way never lost). A switch in "...", stored per viewer.
   Presentation only: this file reads the cards and calls the room's own actions; it changes no card and no rule.
   Words: tuval-sozluk.js. Look: the end of tuval.css, everything under #tvk.tv-yeni. */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const { S, V, KOK, $, esc, dug, gelen, TS } = ns;
const ANAHTAR = "ellipix-tuval-yeni";
const acikMi = () => KOK.classList.contains("tv-yeni");
const isler = () => S.dugumler.filter(d => d.tur !== "not" && d.tur !== "uygulama");

/* fewer buttons up top: these move into "..." and come back to their exact place when the switch goes off */
const TASINAN = [".ust .g-grup", "#yanDug", "#odakDug", "#panelDug", "#tvPaylas", "#canliDug", "#canliBilgi"];
const YER = new Map();
function tasi(ac) {
  const ic = $(".ust-daha-ic"), ozet = $("#tvOzet");
  if (ac && !YER.size) {
    const once = ic.firstChild;
    TASINAN.map(s => $(s)).filter(Boolean).forEach(el => { const y = document.createComment(""); el.before(y); YER.set(el, y); ic.insertBefore(el, once); });
    const y = document.createComment(""); ozet.before(y); YER.set(ozet, y); $("#tvSiradaki").append(ozet);
  } else if (!ac) { YER.forEach((y, el) => y.replaceWith(el)); YER.clear(); }
}

/* the one next move: what waits for the person, else what can start, else who is working, else the finished output */
function sonraki() {
  const D = isler(), hazir = d => ns.araclar(d).includes("baslat") && !d.ajan_bekliyor && gelen(d.id).every(g => dug(g).durum === "bitti");
  const son = [...D].reverse().find(d => d.kart_film || d.kart_kare), acik = d => d.durum !== "bitti" && d.durum !== "atlandi";
  const bek = D.find(d => acik(d) && (d.durum === "bekliyor" || d.durum === "devralindi" || d.tur === "karar"));
  if (bek) return { d: bek, ad: TS("ygBekliyor"), is: "ac", dug: bek.kart_film ? TS("ygKarar") : TS("ac"), kart: true };
  const tak = D.find(d => acik(d) && d.ajan_bekliyor);
  if (tak) return { d: tak, ad: window.ajanBekCumle(tak.ajan_bekliyor), is: "ac", dug: TS("ac"), kart: true };
  const r = D.find(hazir);
  if (r) return { d: r, ad: TS("ygSirada"), is: "baslat", dug: TS("ygBaslat"), kart: true };
  const c = D.find(d => d.durum === "calisiyor");
  if (c) return { d: c, ad: TS("ygCalisiyor", (ns.ajanOf(c) || { ad: TS("ygSen") }).ad), is: "ac", dug: TS("ac") };
  if (D.length && D.every(d => !acik(d))) return { d: son || D[D.length - 1], ad: TS("ygBitti"), is: "ac", dug: TS("ac") };
  return D.length ? { ad: TS("ygKilitli") } : null;
}

/* a card redraws often; the film element is kept so it does not start over each time */
const dosya = v => "/api/v2/file?k=projeler&p=" + encodeURIComponent(((ns.PROJE() || {}).klasor || ns.PID()) + "/" + v);
const FILM = new Map();
const hareketli = () => !matchMedia("(prefers-reduced-motion: reduce)").matches;
const goz = window.IntersectionObserver ? new IntersectionObserver(L => L.forEach(e => { if (!e.isIntersecting) e.target.pause(); else if (hareketli()) e.target.play().catch(() => {}); })) : null;
function film(yer, d) {
  const k = yer + d.id + d.kart_film; let v = FILM.get(k);
  if (!v) { v = document.createElement("video"); v.className = "kart-film"; v.muted = true; v.loop = true; v.playsInline = true; v.preload = "metadata"; v.setAttribute("aria-hidden", "true"); v.src = dosya(d.kart_film); if (d.kart_kare) v.poster = dosya(d.kart_kare); FILM.set(k, v); if (goz) goz.observe(v); }
  return v;
}
const oynat = v => { if (hareketli() && v.paused) v.play().catch(() => {}); };  // moving an element in the page pauses it

let cubukAnah = "";
function cubuk(n) {
  const b = $("#tvSiradaki"), sol = b.querySelector(".ts-sol"); b.hidden = !n || !["tuval", "liste"].includes(V.g);  // the phone opens the list
  const anah = n ? [n.ad, n.d && n.d.id, n.dug, n.d && n.d.baslik, n.d && n.d.kart_film].join("|") : "";
  if (anah !== cubukAnah) { cubukAnah = anah;
    sol.innerHTML = !n ? "" : `<span class="ts-kare"></span><span class="ts-metin"><b>${esc(n.ad)}</b>${n.d ? ` <span>${esc(n.d.baslik)}</span>` : ""}</span>${n.dug ? `<button type="button" class="dug2 ana-dug" data-ts="${n.is}" data-tsid="${esc(n.d.id)}">${esc(n.dug)}</button>` : ""}`;
    sol.classList.toggle("calisan", !!(n && n.d && n.d.durum === "calisiyor"));
    if (n && n.d && n.d.kart_film) sol.querySelector(".ts-kare").append(film("c", n.d)); }
  const v = sol.querySelector("video"); if (v) oynat(v);
}
function yeniCiz() {
  if (!acikMi()) return;
  const n = sonraki(); cubuk(n);
  const am = $("#tvAmacY"), a = $("#tvOzet .tv-amac"); if (am) am.textContent = a ? a.textContent : "";
  isler().forEach(d => { const el = KOK.querySelector(`#dunya .dugum[data-id="${d.id}"]`); if (!el) return;
    if (d.tur === "is") el.classList.add("tur-is");
    if (d.kart_film) { el.classList.add("filmli"); const v = film("k", d); el.prepend(v); oynat(v); }
    if (n && n.kart && n.d === d) { el.classList.add("siradaki");
      if (!el.querySelector(".karar-dug")) el.insertAdjacentHTML("beforeend", `<button type="button" class="kart-bas" data-ts="${n.is}" data-tsid="${esc(d.id)}">${esc(n.dug)}</button>`); } });
  KOK.querySelectorAll("#seritBas .sb-i").forEach(h => { const L = S.dugumler.filter(d => d.asama === +h.dataset.i && d.tur !== "not"), bit = L.filter(d => d.durum === "bitti").length;
    h.style.setProperty("--oran", L.length ? bit / L.length : 0); h.classList.toggle("tam", !!L.length && bit === L.length); });
}
function uygula(ac, ciz = true) {
  KOK.classList.toggle("tv-yeni", ac); tasi(ac);
  const b = $("#yeniGorDug"); b.textContent = TS(ac ? "ygEski" : "ygDene"); b.setAttribute("aria-pressed", String(ac));
  cubukAnah = ""; if (ciz) ns.ciz();
}
const bar = document.createElement("div"); bar.id = "tvSiradaki"; bar.className = "tv-siradaki"; bar.hidden = true; bar.innerHTML = '<div class="ts-sol" role="status"></div>';
$(".ust").after(bar);
const amac = document.createElement("p"); amac.id = "tvAmacY"; amac.className = "tv-amac-y"; $(".tv-baslik").append(amac);
$("#yeniGorDug").onclick = () => { const ac = !acikMi(); try { localStorage.setItem(ANAHTAR, ac ? "1" : "0"); } catch (_) {} $("#ustDaha").open = false; uygula(ac); };
KOK.addEventListener("click", e => {
  const b = e.target.closest("[data-ts]");
  if (b) { const d = dug(b.dataset.tsid); if (!d) return; if (b.dataset.ts === "baslat") return ns.eylem(d, "baslat"); ns.gorunurYap(d); return ns.ayrintiAc(d.id); }
  if (acikMi() && e.target.closest(".ust-daha-ic button")) $("#ustDaha").open = false;  // the menu now holds what sat in the bar: one click, then it is out of the way
});
let kayitli = false; try { kayitli = localStorage.getItem(ANAHTAR) === "1"; } catch (_) {}
uygula(kayitli, false);
return { yeniCiz };
});
