/* Ellipix · Canvas › Drawing › "Find its meaning" (Tur 16): the person writes what they meant, a model reads the drawing
   (picture + plain element list, pano_core/cizim_anla.py) at the care level they pick, and the plan comes back here:
   one sentence of what was understood, up to 3 questions, the drawing on the left, the suggested cards on the right
   (name, decision, highlight, order, pictures as material), dropped items on their own row. The person fixes and
   approves; the same cizimdenIs path puts the cards on the canvas. "Show and fix" (d8, ohmygame's method): orange
   marks and picked cards are printed on the picture and go back with the person's words; the same works over the
   canvas itself (gdAc: mark cards or an area, write the fix, it goes to the agent's inbox, the marked picture to
   sketch_read). No model: the rule reading and a recipe card (the same prompt for any chat assistant). */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const {S,V,$,esc,toast,istek,dug} = ns;
const TS = (k, ...x) => ns.TS(k, ...x);
const PAD = 16, TURUNCU = "#f76707", OZENLER = ["hizli", "dengeli", "en_iyisi", "ajan"];
const OZAD = {hizli: "caHizli", dengeli: "caDengeli", en_iyisi: "caEnIyisi", ajan: "caAjan"};
let A = null; // the open reading: {els, files, png, kutu, ogeler, sonuc, kural, tarif, okuyan, durum, secili, cizgi, ...}
const ozenAl = () => { try { const v = localStorage.getItem("ellipix-ozen"); return OZENLER.includes(v) ? v : "dengeli"; } catch (_) { return "dengeli"; } };
const ozenKoy = v => { try { localStorage.setItem("ellipix-ozen", v); } catch (_) {} };
const ajanim = () => { const L = ns.ASISTAN || {}; const k = L[V.asistan] && L[V.asistan].tip === "mcp" ? V.asistan : Object.keys(L).find(x => L[x].tip === "mcp"); return k ? {id: k, ad: L[k].ad} : null; };
const okuData = blob => new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(blob); });

// the panel lives over the drawing (the drawing stays underneath, untouched)
function kok() { let k = $("#czAnlam"); if (!k) { k = document.createElement("div"); k.id = "czAnlam"; k.className = "cz-anlam"; k.setAttribute("role", "dialog"); k.setAttribute("aria-label", TS("caBaslik")); $("#cizim").appendChild(k); } return k; }
function kapat() { const k = $("#czAnlam"); if (k) { k.classList.add("kapaniyor"); setTimeout(() => k.remove(), 180); } clearInterval(A && A.saat); A = null; }

async function anlamAc() {
  const EX = ns.EXget(); if (!EX || !EX.api) { toast(TS("cizimAraciDahaYukleniyor")); return; }
  const els = EX.api.getSceneElements().filter(e => !e.isDeleted && !(e.customData && e.customData.hayalet));
  if (!els.length) { toast(TS("caBos")); return; }
  const files = EX.api.getFiles() || {};
  const blob = await ExcalidrawLib.exportToBlob({elements: els, files, mimeType: "image/png", exportPadding: PAD,
    appState: {exportBackground: true, viewBackgroundColor: "#ffffff"},
    getDimensions: (w, h) => { const s = Math.min(2, 1600 / Math.max(w, h)); return {width: w * s, height: h * s, scale: s}; }});
  const [x1, y1, x2, y2] = ExcalidrawLib.getCommonBounds(els);
  A = {els, files, png: await okuData(blob), kutu: [x1 - PAD, y1 - PAD, x2 - x1 + 2 * PAD, y2 - y1 + 2 * PAD], durum: "hazir", ozen: ozenAl(),
    niyet: (A && A.niyet) || "", secili: new Set(), cizgi: [], okuyucular: null};
  ciz();
  const j = await istek("/api/v2/canvas/readers?proje=" + encodeURIComponent(ns.PID()));
  if (A && j) { A.okuyucular = j; if (A.durum === "hazir") ciz(); }
}

// the element's box in scene units (arrows and strokes: their points; text, shapes, pictures: x/y/width/height)
function kutuOf(id) { const e = A.els.find(x => x.id === id); if (!e) return null;
  if (e.points && e.points.length) { const xs = e.points.map(p => e.x + p[0]), ys = e.points.map(p => e.y + p[1]); return [Math.min(...xs), Math.min(...ys), Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)]; }
  return [e.x, e.y, e.width, e.height]; }
function resimOf(id) { const e = A.els.find(x => x.id === id); const f = e && e.fileId && A.files[e.fileId]; return f && f.dataURL ? f.dataURL : null; }
const etiketOf = id => { const t = A.els.find(x => x.type === "text" && (x.containerId === id || x.id === id)); const e = A.els.find(x => x.id === id);
  return (t ? t.text : e ? (e.type === "image" ? TS("caMalzeme") : e.type) : id).replace(/\s+/g, " ").slice(0, 60); };

function sol() {
  const [vx, vy, vw, vh] = A.kutu, sec = [...A.secili].flatMap(i => (A.sonuc.isler[i] || {kaynak: []}).kaynak).map(kutuOf).filter(Boolean);
  const isk = A.sonuc ? A.sonuc.isler.flatMap((w, i) => w.kaynak.map(k => [i, kutuOf(k)])).filter(x => x[1]) : [];
  return `<figure class="ca-sol${A.durum === "okuyor" ? " tariyor" : ""}${A.kalem ? " kalem" : ""}"><div class="ca-resim"><img id="caImg" src="${A.png}" alt="${esc(TS("caBaslik"))}">
    <svg id="caSvg" viewBox="${vx} ${vy} ${vw} ${vh}" preserveAspectRatio="none" aria-hidden="true">
      ${isk.map(([i, b]) => `<rect class="ca-isk${A.secili.has(i) ? " sec" : ""}" data-i="${i}" x="${b[0] - 4}" y="${b[1] - 4}" width="${b[2] + 8}" height="${b[3] + 8}" rx="6"/>`).join("")}
      ${sec.map(b => `<rect class="ca-secili" x="${b[0] - 6}" y="${b[1] - 6}" width="${b[2] + 12}" height="${b[3] + 12}" rx="8"/>`).join("")}
      ${A.cizgi.map(c => `<polyline class="ca-cizgi" points="${c.map(p => p.join(",")).join(" ")}"/>`).join("")}
    </svg><div class="ca-tara" aria-hidden="true"></div></div></figure>`;
}

function hazirHtml() {
  const o = A.okuyucular || {}, oku = (o.okuyucular || {})[A.ozen], aj = ajanim();
  let alt;
  if (A.ozen === "ajan") alt = aj ? `${TS("caOkuyan")}: <b>${esc(aj.ad)}</b> · ${TS("caAjanAlt")}` : TS("caAjanYok");
  else if (!A.okuyucular) alt = "…";
  else if (oku) alt = `${TS("caOkuyan")}: <b>${esc(oku.ad)}</b>${oku.model ? ` · <span class="mono">${esc(oku.model)}</span>` : ""}${A.ozen === "hizli" ? `<span class="ca-uyari">${TS("caHizliUyari")}</span>` : ""}`;
  else alt = TS("caModelYok") + (o.dis_ag ? "" : " " + TS("caDisAgKapali") + (window.placeButton ? " " + window.placeButton(TS("caDisAgKapali")) : ""));
  return `<label class="etiket" for="caNiyet">${TS("caNiyetEtiket")}</label>
    <textarea id="caNiyet" rows="3" placeholder="${esc(TS("caNiyetYer"))}">${esc(A.niyet)}</textarea>
    <div class="etiket">${TS("caOzen")}</div>
    <div class="ca-ozen" role="radiogroup" aria-label="${esc(TS("caOzen"))}">${OZENLER.map(z => `<button type="button" role="radio" data-ozen="${z}" aria-checked="${A.ozen === z}">${TS(OZAD[z])}</button>`).join("")}</div>
    <p class="ca-alt" id="caOkuyan">${alt}${o.gizli ? `<br>${TS("caGizli")}` : ""}</p>
    <div class="ca-dug"><button class="kab" id="caOku" ${A.ozen === "ajan" && !aj ? "disabled" : ""}>${TS("caOku")}</button><button class="gec" id="caVazgec">${TS("caVazgec")}</button></div>`;
}

function sonucHtml() {
  const s = A.sonuc, n = s.isler.length, ad = i => esc((s.isler[i] || {}).ad || "");
  const once = i => s.baglar.filter(b => b[1] === i).map(b => ad(b[0]));
  const uyari = A.mesaj ? `<p class="ca-uyari blok">${esc(A.mesaj)}</p>` : "";
  // the sentence arrives word by word (it reads like someone telling you), then what it turned into, counted
  const kelime = t => String(t || "").split(/\s+/).filter(Boolean).map((w, i) => `<span class="ca-kelime" style="--k:${Math.min(i, 40) * 35}ms">${esc(w)}</span>`).join(" ");
  const ozet = [[n, "caOzIs"], [s.baglar.length, "caOzBag"], [s.resimler.length, "caOzResim"], [s.iptal.length, "caOzIptal"], [s.sorular.length, "caOzSoru"]]
    .filter(([x]) => x).map(([x, k]) => `<span class="ca-oz">${TS(k, x)}</span>`).join("");
  const ust = (A.kural ? `<p class="ca-anladim"><span class="etiket">${TS("caKural")}</span></p>` : `<p class="ca-anladim"><b>${TS("caAnladim")}</b> ${kelime(s.anladim || s.niyet || "")}</p>`)
    + (ozet ? `<div class="ca-ozet">${ozet}</div>` : "");
  const sorular = s.sorular.length ? `<div class="ca-sorular"><span class="etiket">${TS("caSorular")}</span>${s.sorular.map((q, i) => `<label class="ca-soru">${esc(q)}<input data-cevap="${i}" placeholder="${esc(TS("caCevapYer"))}" value="${esc((A.cevaplar || [])[i] || "")}"></label>`).join("")}<button class="dug2" id="caCevapla">${TS("caCevaplaOku")}</button></div>` : "";
  const kartlar = s.isler.map((w, i) => { const res = s.resimler.filter(r => r.is === i).map(r => resimOf(r.oge)).filter(Boolean), o = once(i);
    return `<li class="ca-kart${A.secili.has(i) ? " sec" : ""}${w.vurgu ? " vurgu" : ""}" data-kart="${i}" style="--g:${i * 40}ms">
      <div class="ca-k1"><input class="ca-ad" data-ad="${i}" value="${esc(w.ad)}" aria-label="${esc(TS("caKartlar", 1))}">
      <button type="button" class="ca-cip${w.karar ? " on" : ""}" data-karar="${i}" aria-pressed="${w.karar}" title="${esc(TS("caKarar"))}">◇</button>
      <button type="button" class="ca-cip${w.vurgu ? " on" : ""}" data-vurgu="${i}" aria-pressed="${w.vurgu}" title="${esc(TS("caVurgu"))}">★</button>
      <button type="button" class="ca-cip" data-sil="${i}" title="${esc(TS("caKaldir"))}" aria-label="${esc(TS("caKaldir"))}">✕</button></div>
      <div class="ca-k2">${w.yapan ? `<span class="cip">${TS(w.yapan === "ajan" ? "caYapanAjan" : "caYapanInsan")}</span>` : ""}${o.length ? `<span class="ca-once">${TS("caOnce")} ${o.join(", ")}</span>` : ""}</div>
      ${w.olcut ? `<div class="ca-k2 soluk">${TS("caOlcut")}: ${esc(w.olcut)}</div>` : ""}${w.not ? `<div class="ca-k2 soluk">${esc(w.not)}</div>` : ""}
      ${res.length ? `<div class="ca-mallar">${res.map(u => `<img src="${u}" alt="${esc(TS("caMalzeme"))}">`).join("")}</div>` : ""}</li>`; }).join("");
  const vaz = s.iptal.length ? `<div class="ca-vaz"><span class="etiket">${TS("caVazgecilen")}</span>${[...new Set(s.iptal.map(etiketOf))].map(t => `<s>${esc(t)}</s>`).join("")}</div>` : "";
  const tarif = A.tarif ? `<details class="ca-tarif"${A.kural ? " open" : ""}><summary>${TS("caTarif")}</summary><p>${TS("caTarifAlt")}</p>
      <div class="ca-dug"><button class="dug2" id="caKopya">${TS("caKopyala")}</button><a class="dug2" id="caIndir" href="${A.png}" download="cizim.png">${TS("caResimIndir")}</a></div>
      <textarea id="caYapistir" rows="3" placeholder="${esc(TS("caYapistirYer"))}"></textarea><button class="dug2" id="caYapistirOku">${TS("caYapistirOku")}</button></details>` : "";
  const duz = `<details class="ca-duz" id="caDuz"${A.kalem ? " open" : ""}><summary>${TS("caGoster")}</summary><p class="soluk">${TS("caGosterIpucu")}</p>
      <input id="caDuzNot" placeholder="${esc(TS("caDuzeltYer"))}" value="${esc(A.duzNot || "")}"><div class="ca-dug"><button class="dug2" id="caDuzOku">${TS("caDuzeltOku")}</button><button class="gec" id="caTemizle">${TS("caTemizle")}</button></div></details>`;
  return ust + uyari + sorular + `<div class="etiket">${TS("caKartlar", n)}</div><ol class="ca-kartlar">${kartlar}</ol>` + vaz + duz + tarif +
    `<div class="ca-dug alt"><button class="kab" id="caOnay" ${n ? "" : "disabled"}>${TS("caOnayla", n)}</button><button class="gec" id="caVazgec">${TS("caVazgec")}</button></div>`;
}

function ciz() {
  if (!A) return; const k = kok();
  const sag = A.durum === "okuyor" ? `<p class="ca-okuyor"><span class="ca-nokta"></span>${TS("caOkuyorum")} <span class="mono" id="caSure">${TS("caSn", A.sn || 0)}</span></p>${A.okuyanAd ? `<p class="ca-alt">${TS("caOkuyan")}: <b>${esc(A.okuyanAd)}</b></p>` : ""}`
    : A.durum === "ajan" ? `<p class="ca-anladim">${TS("caAjanaGitti")}</p><div class="ca-dug"><button class="kab" id="caVazgec">${TS("caKapat")}</button></div>`
    : A.durum === "sonuc" ? sonucHtml() : hazirHtml();
  k.innerHTML = `<header class="ca-bas"><b>${TS("caBaslik")}</b><button type="button" class="ca-x" id="caX" aria-label="${esc(TS("caKapat"))}">✕</button></header>
    <div class="ca-govde">${sol()}<div class="ca-sag" data-durum="${A.durum}">${sag}</div></div>`;
  bagla(k);
}

function bagla(k) {
  const on = (sel, f) => { const e = k.querySelector(sel); if (e) e.onclick = f; };
  on("#caX", kapat); on("#caVazgec", kapat);
  const n = k.querySelector("#caNiyet"); if (n) n.oninput = () => { A.niyet = n.value; };
  k.querySelectorAll("[data-ozen]").forEach(b => { b.onclick = () => { A.ozen = b.dataset.ozen; ozenKoy(A.ozen); ciz(); }; });
  on("#caOku", () => oku({}));
  if (A.durum !== "sonuc") return;
  const s = A.sonuc;
  k.querySelectorAll("[data-ad]").forEach(i => { i.oninput = () => { s.isler[+i.dataset.ad].ad = i.value; onceYaz(k); }; });  // no re-render: the field keeps focus
  k.querySelectorAll("[data-karar]").forEach(b => { b.onclick = () => { const w = s.isler[+b.dataset.karar]; w.karar = !w.karar; ciz(); }; });
  k.querySelectorAll("[data-vurgu]").forEach(b => { b.onclick = () => { const w = s.isler[+b.dataset.vurgu]; w.vurgu = !w.vurgu; ciz(); }; });
  k.querySelectorAll("[data-sil]").forEach(b => { b.onclick = () => { kartSil(+b.dataset.sil); ciz(); }; });
  k.querySelectorAll("[data-cevap]").forEach(i => { i.oninput = () => { (A.cevaplar ||= [])[+i.dataset.cevap] = i.value; }; });
  // picking a card shows its shapes on the drawing (and prints them orange when "Show and fix" sends)
  // pointing at a card lights its shapes in the drawing (what it was read from), before any click
  k.querySelectorAll("[data-kart]").forEach(li => { const isik = on => k.querySelectorAll(`.ca-isk[data-i="${li.dataset.kart}"]`).forEach(r => r.classList.toggle("isik", on));
    li.onmouseenter = () => isik(true); li.onmouseleave = () => isik(false); });
  k.querySelectorAll("[data-kart]").forEach(li => { li.addEventListener("click", e => { if (e.target.closest("input,button")) return; const i = +li.dataset.kart; A.secili.has(i) ? A.secili.delete(i) : A.secili.add(i); ciz(); }); });
  on("#caCevapla", () => { const ek = s.sorular.map((q, i) => (A.cevaplar || [])[i] ? `${q} → ${A.cevaplar[i]}` : "").filter(Boolean).join("\n"); if (ek) A.niyet = (A.niyet ? A.niyet + "\n" : "") + ek; oku({onceki: s}); });
  on("#caOnay", onayla);
  on("#caKopya", async () => { try { await navigator.clipboard.writeText(A.tarif); toast(TS("caKopyalandi")); } catch (_) {} });
  on("#caYapistirOku", () => { const t = k.querySelector("#caYapistir").value.trim(); if (t) oku({cevap: t}); });
  const d = k.querySelector("#caDuz"); if (d) d.ontoggle = () => { A.kalem = d.open; k.querySelector(".ca-sol").classList.toggle("kalem", A.kalem); };
  const dn = k.querySelector("#caDuzNot"); if (dn) dn.oninput = () => { A.duzNot = dn.value; };
  on("#caTemizle", () => { A.cizgi = []; ciz(); });
  on("#caDuzOku", async () => oku({onceki: s, duzelt: [A.duzNot || "", ...[...A.secili].map(i => "• " + s.isler[i].ad)].filter(Boolean).join("\n"), gorsel: await baski()}));
  kalemBagla(k);
}

// "before X" lines follow a renamed card as it is typed
function onceYaz(k) { const s = A.sonuc; k.querySelectorAll("[data-kart]").forEach(li => { const i = +li.dataset.kart, e = li.querySelector(".ca-once");
  if (e) e.textContent = TS("caOnce") + " " + s.baglar.filter(b => b[1] === i).map(b => (s.isler[b[0]] || {}).ad || "").join(", "); }); }

function kartSil(i) { const s = A.sonuc, m = x => x > i ? x - 1 : x;
  s.isler.splice(i, 1); s.baglar = s.baglar.filter(b => b[0] !== i && b[1] !== i).map(b => [m(b[0]), m(b[1])]);
  s.resimler = s.resimler.filter(r => r.is !== i).map(r => ({oge: r.oge, is: m(r.is)})); A.secili = new Set([...A.secili].filter(x => x !== i).map(m)); }

// "Show and fix" pen: strokes in scene units over the picture (pointer -> the svg's own coordinates)
function kalemBagla(k) { const svg = k.querySelector("#caSvg"); if (!svg) return; let c = null;
  const nokta = e => { const r = svg.getBoundingClientRect(), [vx, vy, vw, vh] = A.kutu; return [Math.round(vx + (e.clientX - r.left) / r.width * vw), Math.round(vy + (e.clientY - r.top) / r.height * vh)]; };
  svg.onpointerdown = e => { if (!A.kalem) return; svg.setPointerCapture(e.pointerId); c = [nokta(e)]; A.cizgi.push(c); };
  svg.onpointermove = e => { if (!c) return; c.push(nokta(e)); const p = svg.querySelector("polyline:last-of-type") || svg.appendChild(document.createElementNS("http://www.w3.org/2000/svg", "polyline")); p.setAttribute("class", "ca-cizgi"); p.setAttribute("points", c.map(q => q.join(",")).join(" ")); };
  svg.onpointerup = svg.onpointercancel = () => { c = null; }; }

// the picture with the marks printed on it (what the model sees with the person's words)
async function baski() { const img = await new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = A.png; });
  const cv = document.createElement("canvas"); cv.width = img.naturalWidth; cv.height = img.naturalHeight; const g = cv.getContext("2d"), [vx, vy, vw] = A.kutu, s = cv.width / vw;
  g.drawImage(img, 0, 0); g.strokeStyle = TURUNCU; g.lineCap = g.lineJoin = "round";
  g.lineWidth = Math.max(3, 4 * s); A.cizgi.forEach(c => { g.beginPath(); c.forEach(([x, y], j) => (j ? g.lineTo : g.moveTo).call(g, (x - vx) * s, (y - vy) * s)); g.stroke(); });
  g.lineWidth = Math.max(2, 3 * s); [...A.secili].flatMap(i => A.sonuc.isler[i].kaynak).map(kutuOf).filter(Boolean).forEach(b => g.strokeRect((b[0] - vx - 6) * s, (b[1] - vy - 6) * s, (b[2] + 12) * s, (b[3] + 12) * s));
  return cv.toDataURL("image/png"); }

// the rule reading, shaped like a model's plan: a box without text is a question, never an "untitled" card
function kuralSonuc() { const r = ns.cizimOku(A.els), adsiz = ns.TS("adsizKutu"), yeni = [], harita = {};
  r.isler.forEach((x, i) => { if (x.ad === adsiz) return; harita[i] = yeni.length; yeni.push({ad: x.ad, not: x.not || "", kaynak: [x.id], karar: x.karar, vurgu: false, tip: x.tip, yapan: "", olcut: ""}); });
  const bos = r.isler.length - yeni.length;
  return {anladim: "", niyet: "", isler: yeni, baglar: r.oklar.filter(([a, b]) => a in harita && b in harita).map(([a, b]) => [harita[a], harita[b]]),
    iptal: [], resimler: [], sorular: bos ? [TS("caBelirsiz")] : []}; }

async function oku({onceki, duzelt, gorsel, cevap}) {
  const pid = ns.PID(), aj = ajanim(), oz = A.ozen, oku_ = ((A.okuyucular || {}).okuyucular || {})[oz];
  Object.assign(A, {durum: "okuyor", sn: 0, mesaj: "", okuyanAd: oz === "ajan" ? (aj && aj.ad) : oku_ && oku_.ad});
  if (duzelt !== undefined) { A.cizgi = []; A.kalem = false; A.duzNot = ""; }
  ciz(); const t0 = Date.now(); A.saat = setInterval(() => { if (!A) return; A.sn = Math.round((Date.now() - t0) / 1000); const e = $("#caSure"); if (e) e.textContent = TS("caSn", A.sn); }, 1000);
  const j = await istek("/api/v2/canvas/drawing-read", {proje: pid, ozen: oz, els: A.els, gorsel: gorsel || A.png, niyet: A.niyet, duzelt: duzelt || "", onceki: onceki || null, cevap: cevap || "", asistan: aj ? {id: aj.id} : null});
  if (!A) return; clearInterval(A.saat); A.secili = new Set();
  if (j && j.bekliyor) { A.durum = "ajan"; ciz(); return; }
  if (j && j.ok && j.sonuc) { Object.assign(A, {sonuc: j.sonuc, kural: false, durum: "sonuc", okuyan: j.okuyan || null, cevaplar: [],
    mesaj: j.yarim ? TS("caYarim") : j.gorsuz ? TS("caGorsuz") : ""}); A.tarif = A.tarif || (j && j.tarif) || ""; ciz(); return; }
  if (cevap) { A.durum = "sonuc"; A.mesaj = TS("caAnlasilmadi"); ciz(); return; }
  // no model, no answer: the rule reading stays, with the recipe card to do better
  Object.assign(A, {sonuc: A.sonuc || kuralSonuc(), kural: !A.sonuc, durum: "sonuc", tarif: (j && j.tarif) || A.tarif || "",
    mesaj: !j || j.neden === "model_yok" ? "" : TS(j.neden === "ulasilamadi" ? "caUlasilamadi" : j.neden === "tavan" ? "caTavan" : j.neden === "yarim" ? "caYarim" : "caAnlasilmadi")});
  ciz(); }

async function onayla() {
  const s = A.sonuc, pid = ns.PID(), canli = new Set(S.dugumler.map(d => d.id));
  // the same drawing approved twice: a card whose shapes already belong to a card on the canvas is not added again
  const bagli = id => { const e = A.els.find(x => x.id === id); return !!(e && e.customData && e.customData.is && canli.has(e.customData.is)); };
  const sekil = w => w.kaynak.find(k => { const e = A.els.find(x => x.id === k); return e && !["text", "arrow", "line"].includes(e.type); }) || w.kaynak[0] || "";
  const tut = s.isler.map((w, i) => i).filter(i => !bagli(sekil(s.isler[i])));  // the card's own shape is what gets linked
  const atla = s.isler.length - tut.length;
  if (!tut.length) { toast(TS("caZatenVar", atla)); kapat(); return; }
  const iste = s.resimler.filter(r => tut.includes(r.is)).map(r => ({oge: r.oge, veri: resimOf(r.oge)})).filter(r => r.veri);
  const mal = iste.length ? ((await istek("/api/v2/canvas/material", {proje: pid, resimler: iste})) || {}).malzeme || {} : {};
  const yer = new Map(tut.map((i, k) => [i, k]));
  const r = {isler: tut.map(i => { const w = s.isler[i];
      return {id: sekil(w), ad: w.ad.trim() || etiketOf(w.kaynak[0] || ""), karar: !!w.karar, tip: w.tip || (w.karar ? "" : w.yapan === "ajan" ? "ajan" : w.yapan === "insan" ? "insan" : ""),
        not: [w.not, w.vurgu ? TS("caVurguNot") : ""].filter(Boolean).join(" "), olcut: w.olcut || "",
        malzeme: s.resimler.filter(x => x.is === i && mal[x.oge]).map(x => mal[x.oge])}; }),
    oklar: s.baglar.filter(([a, b]) => yer.has(a) && yer.has(b)).map(([a, b]) => [yer.get(a), yer.get(b)]), notlar: []};
  const kim = A.kural ? ns.TS("kuralliYardimciCizimiBu") : (A.okuyan && A.okuyan.ad) || TS("caBaslik");
  ns.cizimdenIs(null, null, {r, uygula: true, kim, ad: (s.anladim || TS("caGecti", r.isler.length)).slice(0, 200)});
  toast(TS("caGecti", r.isler.length) + (atla ? " · " + TS("caZatenVar", atla) : ""));
  kapat(); }

/* "Show and fix" over the canvas (d8, ohmygame's annotate-and-send, method only): orange strokes in world units over
   the cards, a stroke that crosses a card (or a click on it) marks it; the note, the marked cards and a picture of
   that part of the canvas go to the agent's inbox (sketch_read gives the picture as canvas_fix). */
let G = null;
const gdKap = () => $("#tuvalKap");
const dunya = e => { const r = gdKap().getBoundingClientRect(); return [Math.round((e.clientX - r.left - V.tx) / V.olcek), Math.round((e.clientY - r.top - V.ty) / V.olcek)]; };
const ekran = ([x, y]) => [x * V.olcek + V.tx, y * V.olcek + V.ty];
// the cards as drawn (a folded column's cards are not on screen, and a card is as tall as its text): its box in world units
const kartlar = () => [...document.querySelectorAll("#dunya .dugum[data-id]:not(.hayal)")].map(e => { const k = gdKap().getBoundingClientRect(), r = e.getBoundingClientRect();
  return {id: e.dataset.id, x: (r.left - k.left - V.tx) / V.olcek, y: (r.top - k.top - V.ty) / V.olcek, w: r.width / V.olcek, h: r.height / V.olcek}; });
const kartAt = (L, p, pay) => L.find(d => p[0] >= d.x - pay && p[0] <= d.x + d.w + pay && p[1] >= d.y - pay && p[1] <= d.y + d.h + pay);
function gdKapat() { const k = $("#gdKat"); if (k) k.remove(); G = null; const b = $("#gosterDug"); if (b) b.setAttribute("aria-pressed", "false"); document.removeEventListener("keydown", gdTus); }
const gdTus = e => { if (e.key === "Escape" && G) gdKapat(); };
function gdAc() {
  if (G) { gdKapat(); return; }
  const kap = gdKap(); if (!kap || !kap.getClientRects().length) return;
  G = {cizgi: [], kart: new Set(), not: ""}; const aj = ajanim(), k = document.createElement("div");
  k.id = "gdKat"; k.className = "gd-kat";
  k.innerHTML = `<svg class="gd-svg" id="gdSvg" aria-hidden="true"></svg><div class="gd-pen" role="dialog" aria-label="${esc(TS("gdBaslik"))}">
    <header class="gd-bas"><b>${TS("gdBaslik")}</b><button type="button" class="ca-x" id="gdX" aria-label="${esc(TS("caKapat"))}">✕</button></header>
    <p class="gd-ipucu">${TS("gdIpucu")}</p><p class="gd-say" id="gdSay" aria-live="polite"></p>
    <textarea id="gdNot" rows="2" placeholder="${esc(TS("gdYer"))}" aria-label="${esc(TS("gdYer"))}"></textarea>
    <p class="ca-alt">${aj ? `${TS("gdKime")}: <b>${esc(aj.ad)}</b>` : TS("caAjanYok")}</p>
    <div class="ca-dug"><button class="kab" id="gdGonder" ${aj ? "" : "disabled"}>${TS("gdGonder")}</button><button class="gec" id="gdTemizle">${TS("caTemizle")}</button></div></div>`;
  kap.appendChild(k); const b = $("#gosterDug"); if (b) b.setAttribute("aria-pressed", "true");
  const svg = k.querySelector("#gdSvg"); let c = null, bas = null;
  svg.onpointerdown = e => { svg.setPointerCapture(e.pointerId); bas = [e.clientX, e.clientY]; c = [dunya(e)]; G.cizgi.push(c); };
  svg.onpointermove = e => { if (!c) return; c.push(dunya(e)); gdCiz(); };
  svg.onpointerup = svg.onpointercancel = e => { if (!c) return;
    const L = kartlar();
    if (Math.abs(e.clientX - bas[0]) + Math.abs(e.clientY - bas[1]) < 5) { G.cizgi.pop(); const d = kartAt(L, c[0], 0); if (d) G.kart.has(d.id) ? G.kart.delete(d.id) : G.kart.add(d.id); }
    else c.forEach(p => { const d = kartAt(L, p, 8 / V.olcek); if (d) G.kart.add(d.id); });
    c = null; gdCiz(); };
  // the canvas under it neither pans, zooms nor selects while marking (its own pointer capture would steal the pen)
  k.addEventListener("wheel", e => { e.preventDefault(); e.stopPropagation(); }, {passive: false});
  ["pointerdown", "dblclick", "contextmenu"].forEach(t => k.addEventListener(t, e => e.stopPropagation()));
  k.querySelector("#gdX").onclick = gdKapat;
  k.querySelector("#gdTemizle").onclick = () => { G.cizgi = []; G.kart.clear(); gdCiz(); };
  k.querySelector("#gdNot").oninput = e => { G.not = e.target.value; gdCiz(); };
  k.querySelector("#gdGonder").onclick = gdGonder;
  document.addEventListener("keydown", gdTus); gdCiz(); k.querySelector("#gdNot").focus({preventScroll: true});
}
function gdCiz() { const svg = $("#gdSvg"); if (!G || !svg) return;
  const kutu = kartlar().filter(d => G.kart.has(d.id)).map(d => { const [x, y] = ekran([d.x, d.y]); return `<rect class="ca-secili" x="${x - 6}" y="${y - 6}" width="${d.w * V.olcek + 12}" height="${d.h * V.olcek + 12}" rx="12"/>`; });
  svg.innerHTML = kutu.join("") + G.cizgi.map(c => `<polyline class="ca-cizgi" points="${c.map(ekran).map(p => p.join(",")).join(" ")}"/>`).join("");
  const n = $("#gdSay"); if (n) n.textContent = TS("gdIsaretli", G.kart.size);
  const g = $("#gdGonder"); if (g && ajanim()) g.disabled = !G.not.trim() && !G.kart.size; }
// that part of the canvas as a picture: cards (marked ones in orange), links, the person's strokes
async function gdResim() {
  const hepsi = kartlar().map(d => ({...d, baslik: (dug(d.id) || {}).baslik || ""})), isaret = hepsi.filter(d => G.kart.has(d.id));
  const kose = d => [[d.x, d.y], [d.x + d.w, d.y + d.h]], pts = G.cizgi.flat().concat(isaret.flatMap(kose)), L = pts.length ? pts : hepsi.flatMap(kose);
  if (!L.length) return "";
  const x1 = Math.min(...L.map(p => p[0])) - 60, y1 = Math.min(...L.map(p => p[1])) - 60, W = Math.max(...L.map(p => p[0])) + 60 - x1, H = Math.max(...L.map(p => p[1])) + 60 - y1;
  const sc = Math.min(2, 1600 / Math.max(W, H)), ici = d => d.x + d.w > x1 && d.x < x1 + W && d.y + d.h > y1 && d.y < y1 + H, by = Object.fromEntries(hepsi.map(d => [d.id, d]));
  const kenar = (S.kenarlar || []).map(([a, b]) => [by[a], by[b]]).filter(([a, b]) => a && b && (ici(a) || ici(b)))
    .map(([a, b]) => `<line x1="${a.x + a.w}" y1="${a.y + a.h / 2}" x2="${b.x}" y2="${b.y + b.h / 2}" stroke="#adb5bd" stroke-width="2"/>`).join("");
  const kart = hepsi.filter(ici).map(d => { const m = G.kart.has(d.id);
    return `<rect x="${d.x}" y="${d.y}" width="${d.w}" height="${d.h}" rx="10" fill="${m ? "#fff4e6" : "#f8f9fa"}" stroke="${m ? "#f76707" : "#ced4da"}" stroke-width="${m ? 4 : 1.5}"/><text x="${d.x + 12}" y="${d.y + 28}" font-family="Inter,system-ui,sans-serif" font-size="15" font-weight="600" fill="#212529">${esc(String(d.baslik).slice(0, 28))}</text>`; }).join("");
  const iz = G.cizgi.map(c => `<polyline points="${c.map(p => p.join(",")).join(" ")}" fill="none" stroke="#f76707" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>`).join("");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(W * sc)}" height="${Math.round(H * sc)}" viewBox="${x1} ${y1} ${W} ${H}"><rect x="${x1}" y="${y1}" width="${W}" height="${H}" fill="#fff"/>${kenar}${kart}${iz}</svg>`;
  const img = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); });
  const cv = document.createElement("canvas"); cv.width = img.width; cv.height = img.height; cv.getContext("2d").drawImage(img, 0, 0); return cv.toDataURL("image/png"); }
async function gdGonder() { if (!G) return;
  if (!G.not.trim() && !G.kart.size) { toast(TS("gdBos")); return; }
  const aj = ajanim(), b = $("#gdGonder"); b.disabled = true;
  let gorsel = ""; try { gorsel = await gdResim(); } catch (_) {}
  const j = await istek("/api/v2/canvas/show-fix", {proje: ns.PID(), not: G.not.trim(), kartlar: [...G.kart], gorsel, asistan: aj ? {id: aj.id} : null});
  if (j && j.ok) { toast(TS("gdGitti")); gdKapat(); } else b.disabled = false; }
const gb = $("#gosterDug"); if (gb) gb.onclick = gdAc;

return {anlamAc, gdAc, anlamDurum: () => A && {durum: A.durum, sonuc: A.sonuc, kural: A.kural, kutu: A.kutu}, gdDurum: () => G && {cizgi: G.cizgi.length, kart: [...G.kart]}};
});
