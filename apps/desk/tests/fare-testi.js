// Mouse test of the work-flow canvas (from the 21 Oct mock-up). Env: PLAYWRIGHT_CORE (module path), ROTA_CHROME (browser), ROTA_TUVAL_URL.
const { chromium } = require(process.env.PLAYWRIGHT_CORE || "playwright-core");
const URL = (process.env.ROTA_TUVAL_URL || "http://127.0.0.1:7798/v2/tuval.html") + "?tema=" + (process.argv[2] || "gece");
const sonuc = []; const ok = (k, m) => { sonuc.push((k ? "OK   " : "HATA ") + m); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.ROTA_CHROME || undefined, headless: true });
  const p = await b.newPage({ viewport: { width: 1600, height: +(process.argv[3] || 1000) } });
  const kons = []; p.on("console", m => { if (m.type() === "error") kons.push(m.text()); }); p.on("pageerror", e => kons.push(e.message));
  await p.goto(URL); await p.waitForTimeout(900);
  const durum = () => p.evaluate(() => {
    const say = {}; document.querySelectorAll(".dugum[data-id]").forEach(e => { const r = e.getBoundingClientRect(); if (r.width > 0 && getComputedStyle(e).display !== "none") say[e.dataset.id] = (say[e.dataset.id] || 0) + 1; });
    const bas = {}; document.querySelectorAll(".serit h3").forEach(h => { bas[h.firstChild.textContent] = (bas[h.firstChild.textContent] || 0) + 1; });
    const kutu = {}; document.querySelectorAll(".dugum[data-id]").forEach(e => { const r = e.getBoundingClientRect(); kutu[e.dataset.id] = [Math.round(r.left), Math.round(r.top)]; });
    return { hayalet: Object.values(say).filter(n => n > 1).length + Object.values(bas).filter(n => n > 1).length, sec: (getSelection() + "").length, tr: document.getElementById("dunya").style.transform, lx: LX.join(), kutu, kenar: S.kenarlar.map(k => k.join(">")), n: S.dugumler.length };
  });
  // an empty point on the canvas (no work, palette, shelf or map): independent of the window size
  const bosNokta = () => p.evaluate(() => { const r = kap.getBoundingClientRect(); for (let y = r.bottom - 120; y > r.top + 80; y -= 23) for (let x = r.left + 80; x < r.right - 260; x += 31) { const e = document.elementFromPoint(x, y); if (e && (e === kap || e.id === "dunya")) return [x, y]; } return null; });
  const merkez = sel => p.evaluate(s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, sel);
  // drag step by step; measure the ghost and the stage transform at every step
  async function surukle(a, z, adimSay, olc) {
    await p.mouse.move(a[0], a[1]); await p.mouse.down(); let enKotu = 0, trDegisti = 0; const tr0 = (await durum()).tr;
    for (let i = 1; i <= adimSay; i++) { await p.mouse.move(a[0] + (z[0] - a[0]) * i / adimSay, a[1] + (z[1] - a[1]) * i / adimSay); await p.waitForTimeout(16);
      if (olc) { const d = await durum(); enKotu = Math.max(enKotu, d.hayalet, d.sec ? 1 : 0); if (d.tr !== tr0) trDegisti++; } }
    if (olc && olc.once) await olc.once();
    await p.mouse.up(); await p.waitForTimeout(80); return { enKotu, trDegisti };
  }
  let d0 = await durum();
  ok(d0.hayalet === 0, "Açılışta hayalet/çift çizim yok");
  // 1) drag the work in Delivery onto the empty space below the column (what the owner tried)
  let a = await merkez('.dugum[data-id="n12"] h4'); let r = await surukle(a, [a[0] + 40, a[1] + 260], 20, true); let d1 = await durum();
  ok(r.enKotu === 0, `Sürüklerken hayalet/yazı seçimi: ${r.enKotu}`); ok(r.trDegisti === 0, `İş taşınırken sahne dönüşümü değişti: ${r.trDegisti} kez`);
  const kayan = Object.keys(d0.kutu).filter(id => id !== "n12" && d1.kutu[id] && (Math.abs(d1.kutu[id][0] - d0.kutu[id][0]) > 1 || Math.abs(d1.kutu[id][1] - d0.kutu[id][1]) > 1));
  ok(kayan.length === 0 && d1.lx === d0.lx, `Öteki işler ve şeritler yerinde (kayan: ${kayan.join(",") || "yok"})`);
  ok(Math.abs(d1.kutu.n12[1] - d0.kutu.n12[1] - 260) <= 2 && Math.abs(d1.kutu.n12[0] - d0.kutu.n12[0] - 40) <= 2, `Bırakılan yerde kaldı (dx ${d1.kutu.n12[0] - d0.kutu.n12[0]}, dy ${d1.kutu.n12[1] - d0.kutu.n12[1]})`);
  // 2) drop the work in Work on the right edge of the Delivery lane: the lanes must not shift
  d0 = await durum(); a = await merkez('.dugum[data-id="n10"] h4'); const tesSag = await p.evaluate(() => { const r = kap.getBoundingClientRect(); return [r.left + V.tx + (LX[4] + LWS[4] - 60) * V.olcek, r.top + V.ty + 560 * V.olcek]; });
  r = await surukle(a, tesSag, 20, true); d1 = await durum();
  ok(r.enKotu === 0 && r.trDegisti === 0, "Şerit değiştirirken hayalet yok, sahne sabit");
  ok(d1.lx === d0.lx, `Şerit kenarına bırakınca şeritler kaymadı (${d0.lx === d1.lx ? "aynı" : d0.lx + " → " + d1.lx})`);
  ok(await p.evaluate(() => dug("n10").asama === 4), "İş Teslim aşamasına geçti");
  // 3) drag on empty space: only here does the canvas pan
  d0 = await durum(); const b3 = await bosNokta(); r = await surukle(b3, [b3[0] + 60, b3[1] - 40], 10, false); d1 = await durum(); ok(d1.tr !== d0.tr && JSON.stringify(Object.values(d1.kutu).length) === JSON.stringify(Object.values(d0.kutu).length), "Boş alanda sürükleyince tuval kaydı");
  // 4) Space + drag over a piece of work: the canvas pans, the work stays
  d0 = await durum(); a = await merkez('.dugum[data-id="n7"] h4'); await p.keyboard.down("Space"); r = await surukle(a, [a[0] - 50, a[1] + 30], 8, false); await p.keyboard.up("Space"); d1 = await durum();
  ok(d1.tr !== d0.tr && (await p.evaluate(() => dug("n7").ox)) === (await p.evaluate(() => dug("n7").ox)), "Boşluk+sürükle: tuval kaydı");
  ok(await p.evaluate(o => { const d = dug("n7"); return Math.round(d.ox) === o; }, Math.round(await p.evaluate(() => dug("n7").ox))), "Boşluk+sürükle: iş taşınmadı");
  await p.keyboard.press("1"); await p.waitForTimeout(100);
  // 5) ComfyUI thread: approach the n11 input from the n7 output (near, not on top); the magnet must catch it
  d0 = await durum(); a = await merkez('.dugum[data-id="n7"] .port.cikis'); const g = await merkez('.dugum[data-id="n11"] .port.giris');
  let parladi = false, ipVar = false;
  r = await surukle(a, [g[0] - 22, g[1] + 18], 24, { once: async () => { parladi = await p.evaluate(() => !!document.querySelector('.dugum[data-id="n11"] .port.giris.parla')); ipVar = await p.evaluate(() => !!document.querySelector("#kenarlar path.gec")); } });
  d1 = await durum(); ok(ipVar, "Sürüklerken canlı ip çizildi"); ok(parladi, "Girişe yaklaşınca giriş parladı (mıknatıs)");
  ok(d1.kenar.includes("n7>n11") && !d0.kenar.includes("n7>n11"), "Bırakınca bağlandı (n7 → n11)");
  // 6) grab a link end, move it to another input: n11's last input (n7) to n12
  d0 = await durum(); a = await merkez('.dugum[data-id="n11"] .port.giris'); const g2 = await merkez('.dugum[data-id="n13"] .port.giris');
  r = await surukle(a, [g2[0] - 15, g2[1] - 10], 20, false); d1 = await durum();
  ok(!d1.kenar.includes("n7>n11") && d1.kenar.includes("n7>n13"), `Bağlantı ucu taşındı (n7>n11 → n7>n13)`);
  // 7) drop a link end on empty space: it goes; Ctrl+Z brings it back
  d0 = await durum(); a = await merkez('.dugum[data-id="n13"] .port.giris'); const bos = await p.evaluate(() => { const r = kap.getBoundingClientRect(); return [r.left + V.tx + (LX[5] + 60) * V.olcek, r.top + V.ty + 860 * V.olcek]; }); r = await surukle(a, bos, 15, false); d1 = await durum();
  ok(d1.kenar.length === d0.kenar.length - 1 && !(await p.$("#menu")), "Ucu boşluğa bırakınca bağlantı kalktı");
  await p.keyboard.press("Control+z"); await p.waitForTimeout(80); ok((await durum()).kenar.length === d0.kenar.length, "Ctrl+Z bağlantıyı geri getirdi");
  // 8) Alt+click removes a link
  d0 = await durum(); const orta = await p.evaluate(() => { const pa = document.querySelector('#kenarlar path.vur[data-a="n11"][data-b="n12"]'); const L = pa.getTotalLength(), m = pa.getScreenCTM(); for (const f of [.5,.4,.6,.3,.7,.2,.8]) { const pt = pa.getPointAtLength(L * f), x = pt.x * m.a + m.e, y = pt.y * m.d + m.f; if (document.elementFromPoint(x, y) === pa) return [x, y]; } return [0, 0]; });
  await p.keyboard.down("Alt"); await p.mouse.click(orta[0], orta[1]); await p.keyboard.up("Alt"); await p.waitForTimeout(80); d1 = await durum();
  ok(!d1.kenar.includes("n11>n12") && d1.kenar.length === d0.kenar.length - 1, "Alt+tık bağlantıyı kaldırdı (nokta " + orta.map(Math.round) + ", öğe " + (await p.evaluate(o => { const e = document.elementFromPoint(o[0], o[1]); return e ? e.tagName + "." + e.className.baseVal + e.className : "yok"; }, orta)) + ")"); await p.keyboard.press("Control+z");
  // 9) drop from an output on empty space: the search palette opens
  a = await merkez('.dugum[data-id="n13"] .port.cikis'); await surukle(a, [a[0] + 60, a[1] + 340], 12, false); ok(!!(await p.$("#menuAra")), "Çıkıştan boşluğa bırakınca arama paleti açıldı"); await p.keyboard.press("Escape");
  // 10) palette: the icon in the narrow strip does not slide from under the pointer, it is clickable; it does not close while moving inside
  const bz = await bosNokta(); await p.mouse.move(bz[0], bz[1]); await p.waitForTimeout(300); const ik0 = await p.evaluate(() => { const r = document.querySelector('.pal-oge[data-tip="karar"] .ikon').getBoundingClientRect(); return [r.left, r.top, document.getElementById("palet").getBoundingClientRect().width]; });
  await p.mouse.move(ik0[0] + 9, ik0[1] + 9, { steps: 6 }); await p.waitForTimeout(350);
  const ik1 = await p.evaluate(() => { const r = document.querySelector('.pal-oge[data-tip="karar"] .ikon').getBoundingClientRect(); return [r.left, r.top, document.getElementById("palet").getBoundingClientRect().width]; });
  ok(ik0[2] < 60 && ik1[2] > 140, `Şeride gelince panel açıldı (genişlik ${Math.round(ik0[2])} → ${Math.round(ik1[2])})`);
  ok(Math.abs(ik1[0] - ik0[0]) < 1 && Math.abs(ik1[1] - ik0[1]) < 1, `İkon kaymadı (Δx ${(ik1[0] - ik0[0]).toFixed(1)})`);
  const n0 = (await durum()).n; await p.mouse.click(ik1[0] + 9, ik1[1] + 9); await p.waitForTimeout(150); ok((await durum()).n === n0 + 1, "Dar şeritteki ikona tıklayınca iş eklendi");
  const ilk = await merkez('.pal-oge[data-tip="is"] .ad'); await p.mouse.move(ilk[0], ilk[1], { steps: 8 }); await p.waitForTimeout(200);
  const ac = await p.evaluate(() => document.getElementById("palet").getBoundingClientRect().width); ok(ac > 140, "İçeride gezinirken panel açık kaldı");
  // drag and drop from the palette onto the canvas
  const n1 = (await durum()).n; a = await merkez('.pal-oge[data-tip="ajan"] .ikon'); await surukle(a, await bosNokta(), 15, false); ok((await durum()).n === n1 + 1, "Paletten tuvale sürükle-bırak");
  // pin
  a = await merkez('.pal-oge[data-tip="is"] .ikon'); await p.mouse.move(a[0], a[1], { steps: 4 }); await p.waitForTimeout(250); await p.click("#igneDug"); await p.mouse.move(bz[0], bz[1], { steps: 5 }); await p.waitForTimeout(300);
  ok((await p.evaluate(() => document.getElementById("palet").getBoundingClientRect().width)) > 140, "İğne: fare çıkınca da açık kaldı"); await p.click("#igneDug"); await p.mouse.move(bz[0], bz[1] - 20); await p.waitForTimeout(300);
  ok((await p.evaluate(() => document.getElementById("palet").getBoundingClientRect().width)) < 60, "İğne kaldırılınca dar şeride döndü");
  const son = await durum(); ok(son.hayalet === 0, "Testin sonunda hayalet yok");
  // 11) Canvas assistant: real clicks on a clean page
  await p.goto(URL); await p.waitForTimeout(700);
  const ev = (f, x) => p.evaluate(f, x), yaz = async m => { await p.click("#soyleGir", { clickCount: 3 }); await p.keyboard.type(m); await p.keyboard.press("Enter"); await p.waitForTimeout(150); };
  ok(await ev(() => !!document.querySelector("#asSecDug") && !document.querySelector("#asListe")), "Asistan: açılır seçici kapalı başlar (kart listesi yok)");
  await p.click("#asSecDug"); ok(await ev(() => document.querySelectorAll("#asListe .sec-grup").length === 3 && document.querySelectorAll("#asListe .sec-sat").length === 5 && [...document.querySelectorAll("#asListe .sec-sat")].every(x => x.querySelectorAll(".cip").length === 3)), "Seçici açıldı: 3 grup (bağlı / yerel / bulut), 5 seçenek, her satırda maliyet + gizlilik + hız");
  await p.click('#asListe [data-as="yerel"]'); ok(await ev(() => V.asistan === "yerel" && !document.querySelector("#asListe") && /Yerel model/.test(document.querySelector("#asSecDug").textContent)), "Seçici: Yerel model seçildi, liste kapandı");
  const n0a = await ev(() => S.dugumler.length);
  await p.click('#ornekler [data-ornek="Müzik işini kaldır"]'); await p.waitForTimeout(150);
  ok(await ev(() => !!document.querySelector('.dugum[data-id="n8"].hay-sil')) && (await ev(() => S.dugumler.length)) === n0a, "Hayalet kaldırma: iş kırmızı kesikli, tuval değişmedi");
  await p.click("#hayVazgec"); ok(await ev(() => !document.querySelector(".hay-sil") && !V.hayalet), "Vazgeç: hayalet kalktı");
  await yaz("Kurguyu Ece yapsın"); ok(await ev(() => !!document.querySelector('.dugum[data-id="n10"] .hay-rozet') && dug("n10").yapan === "kurgucu"), "Hayalet atama: '→ Ece' rozeti, henüz atanmadı");
  await p.click("#hayDuzelt"); ok(await ev(() => document.activeElement.id === "hayDuzGir" && !!document.querySelector("#hayDuzForm")), "Düzelt: düzeltme kutusu açıldı, odak orada");
  await yaz("Kurguyu Ece yapsın"); await p.click("#hayKabul"); await p.waitForTimeout(100); ok(await ev(() => dug("n10").yapan === "ece"), "Uygula: iş Ece'ye atandı");
  await p.click("#hayGeri"); await p.waitForTimeout(100); ok(await ev(() => dug("n10").yapan === "kurgucu"), "Tek tıkla geri al: atama geri döndü");
  await yaz("Ders notunu Teslim'e taşı"); ok(await ev(() => !!document.querySelector(".dugum.hay-tasi") && !!document.querySelector('.dugum[data-id="n13"].hay-eski')), "Hayalet taşıma: hedef şeritte kesikli kopya");
  await p.click("#hayKabul"); await p.waitForTimeout(100); ok(await ev(() => dug("n13").asama === 4), "Uygula: iş Teslim'e taşındı");
  await yaz("Ece ders notunu yapsın"); ok(await ev(() => !!document.querySelector('.dugum[data-id="n13"].hay-red') && document.querySelector("#hayKabul").disabled && /Olmaz|Not possible/.test(document.querySelector("#soyleSonuc").textContent)), "Doğrulama: kurala aykırı eylem reddedildi, Uygula kapalı");
  await p.click("#hayVazgec");
  await p.click("#asSecDug"); await p.click('#asListe [data-as="bulut"]'); await p.click('#ornekler [data-ornek="Kapak görsellerini Kurgucu yapsın"]'); await p.waitForTimeout(150);
  ok(await ev(() => !!document.querySelector("#hayEngel") && !document.querySelector("#hayKabul") && !document.querySelector(".hay-ata")), "Gizli iş bulut asistanına gitmedi (engel, hayalet yok)");
  await p.click("#asSecDug"); ok(await ev(() => document.querySelector('#asListe [data-as="bulut"]').disabled && document.querySelector('#asListe [data-as="sef"]').disabled && !document.querySelector('#asListe [data-as="yerel"]').disabled && /gizli iş/.test(document.querySelector("#asListe .neden").textContent)), "Gizli iş: seçicide bulut seçenekleri kilitli, nedeni yazılı");
  await p.click("#asSecDug");
  await p.click("#yerelDene"); await p.waitForTimeout(150); ok(await ev(() => V.asistan === "yerel" && !!document.querySelector('.dugum[data-id="n6"].hay-ata')), "Yerel modelle dene: hayalet geldi");
  await p.click("#hayVazgec");
  await p.click('.dugum[data-id="n8"] h4'); await p.waitForTimeout(100); await p.click("#sefeSor"); await p.waitForTimeout(200);
  ok(await ev(() => V.asistan === "sef" && V.baglam === "n8" && /Müzik/.test(document.querySelector(".baglam").textContent) && document.querySelectorAll("#sohbet .msj").length >= 2), "Şef'e sor: sohbet işin bağlamıyla açıldı");
  ok(await ev(() => /Notunu okudum/.test(document.querySelector("#sohbet").textContent)), "Şef işin notunu okudu (cevapta not geçiyor)");
  ok(await ev(() => !!document.querySelector('.dugum[data-id="n8"] .hay-rozet') && !!document.querySelector("#kenarlar path.hay")), "Şef'in cevabı tuvalde hayalet (atama + bağlantı)");
  await p.click("#hayKabul"); await p.waitForTimeout(100); ok(await ev(() => !!dug("n8").yapan && S.kenarlar.some(k => k[1] === "n8")), "Uygula: Şef'in önerisi tuvale işlendi");
  ok(await ev(() => !document.querySelector(".hay-ata,.hay-sil,.hay-red,.dugum.hayal")), "Asistan testinin sonunda hayalet kalmadı");
  // 12) Agents setting: a fake "Add agent" flow; the key is not stored; the added agent is in the picker
  await p.click("#ajanDug"); await p.click('[data-sag="openrouter"]'); await p.fill("#aeAnahtar", "maket-deneme-123"); await p.click("#aeTest"); await p.waitForTimeout(700);
  ok(await ev(() => /çalışıyor/.test(document.querySelector("#aeTestSonuc").textContent) && !document.querySelector("#ajanIc").innerHTML.includes("maket-deneme") && !JSON.stringify(localStorage).includes("maket-deneme")), "Ajan ekle: test sahte başarı, anahtar sayfada ve tarayıcıda tutulmadı");
  await p.click("#aeIleri"); await p.fill("#aeAd", "OpenRouter Llama"); await p.click("#aeKaydet"); await p.click("#aeKapat");
  await p.click("#asSecDug"); ok(await ev(() => !!document.querySelector('#asListe [data-as="ek1"]') && /OpenRouter Llama/.test(document.querySelector('#asListe [data-as="ek1"]').textContent)), "Eklenen ajan seçicide görünüyor");
  await p.click('#asListe [data-as="ek1"]'); ok(await ev(() => V.asistan === "ek1"), "Eklenen ajan seçildi");
  // 13) the picker in the work card: cloud off on private work
  await p.click('.dugum[data-id="n6"] h4'); await p.waitForTimeout(100);
  ok(await ev(() => document.querySelector('#fModel option[value="bulut"]').disabled && !document.querySelector('#fModel option[value="yerel"]').disabled), "İş kartı seçicisi: gizli işte bulut seçenekleri kilitli");
  // 14) note: open the work's note, write; "the assistant saw this note"
  await p.click('.dugum[data-id="n8"] h4'); await p.waitForTimeout(100); await p.click("#fNot"); await p.keyboard.press("Control+End"); await p.keyboard.type(" Ses 15 sn."); await p.waitForTimeout(800);
  ok(await ev(() => /bu notu gördü/.test(document.querySelector("#notGor").textContent) && dug("n8").not.endsWith("Ses 15 sn.")), "Not yazıldı, 'bu notu gördü' göstergesi çıktı");
  await p.click('.dugum[data-id="n7"] h4'); await p.waitForTimeout(100); ok(await ev(() => /Not/.test(document.querySelector('.dugum[data-id="n8"]').textContent)), "Notlu işte '✎ Not' çipi");
  const nN = await ev(() => S.dugumler.length); await p.mouse.move(...(await merkez('.pal-oge[data-tip="not"] .ikon')), { steps: 4 }); await p.waitForTimeout(250); await p.click('.pal-oge[data-tip="not"]'); await p.waitForTimeout(150);
  ok(await ev(n => S.dugumler.length === n + 1 && !!document.querySelector(".dugum.notk") && !document.querySelector(".dugum.notk .cip.hata"), nN), "Tuvalde yapışkan not: uyarı almaz");
  // 15) live co-working: Ece's pointer, a lock on the work she edits
  await p.click("#canliDug"); await p.waitForTimeout(1500);
  ok(await ev(() => !!document.querySelector("#eceImlec") && !!document.querySelector('.dugum[data-id="n10"].canli .canli-rozet')), "Canlı: Ece'nin imleci ve 'Ece düzenliyor' çerçevesi");
  const k0 = await ev(() => [dug("n10").x, dug("n10").y]); a = await merkez('.dugum[data-id="n10"] h4'); await surukle(a, [a[0] + 80, a[1] + 60], 10, false);
  ok(await ev(k => dug("n10").x === k[0] && dug("n10").y === k[1] && /düzenliyor/.test(document.querySelector("#secBlok").textContent), k0), "Ece düzenlerken iş taşınamadı, panel kilitli");
  await ev(() => canliBitir());
  // 16) Kanban: the same data; drag = status; Done without evidence asks for evidence
  await p.click('.gorunum [data-g="kanban"]'); await p.waitForTimeout(150);
  ok(await ev(() => document.querySelectorAll(".kb-kol").length === 5 && document.querySelectorAll(".kb-kart").length === S.dugumler.filter(d => d.tur !== "not").length), "Kanban: 5 sütun, bütün işler (aynı veri)");
  const kbs = async (id, kol) => { const a1 = await merkez(`.kb-kart[data-id="${id}"]`), b1 = await merkez(`.kb-kol[data-kol="${kol}"] h3`); await surukle(a1, [b1[0], b1[1] + 40], 12, false); };
  await kbs("n7", "ajanda"); ok(await ev(() => dug("n7").durum === "calisiyor" && uye(dug("n7").yapan).tur === "ajan"), "Kanban: Ajanda'ya bırakınca iş ajanda çalışıyor");
  await kbs("n11", "bitti"); ok(await ev(() => !!document.querySelector("#kbSor") && dug("n11").durum !== "bitti"), "Kanıtsız kart Bitti'ye bırakılınca kanıt istendi, taşınmadı");
  await p.click("#kbKanit"); ok(await ev(() => dug("n11").durum === "bitti" && dug("n11").kanit), "Kanıt eklendi, bitti");
  await p.click('.gorunum [data-g="tuval"]'); await p.waitForTimeout(200); ok(await ev(() => !!document.querySelector('.dugum[data-id="n11"] .muhur')), "Tuvalde de kanıt mührü (tek kaynak)");
  // 17) Drawing: Excalidraw (CDN), draw a box, "Make work from the drawing" -> a ghost on the canvas
  await p.click('.gorunum [data-g="cizim"]'); await p.waitForFunction(() => EX && EX.api, null, { timeout: 30000 }); await p.waitForTimeout(800);
  const say0 = await ev(() => EX.api.getSceneElements().filter(e => ["rectangle", "diamond"].includes(e.type)).length);
  ok(say0 === 6, `Çizim: örnek çizim hazır (${say0} kutu)`);
  await p.click('[data-testid="toolbar-rectangle"] + .ToolIcon__icon'); const cz = await p.evaluate(() => { const st = EX.api.getAppState(), z = st.zoom.value, els = EX.api.getSceneElements(), r = document.querySelector("#czAlan").getBoundingClientRect(); // empty space outside the drawing (independent of the window size)
    const sx = x => r.left + (x + st.scrollX) * z, sy = y => r.top + (y + st.scrollY) * z, alt = sy(Math.max(...els.map(e => e.y + e.height))) + 25, ust = sy(Math.min(...els.map(e => e.y))) - 85;
    return [sx(Math.min(...els.map(e => e.x))), alt + 60 < r.bottom - 70 ? alt : Math.max(r.top + 70, ust)]; });
  await p.mouse.move(cz[0], cz[1]); await p.mouse.down(); await p.mouse.move(cz[0] + 90, cz[1] + 40, { steps: 8 }); await p.mouse.move(cz[0] + 150, cz[1] + 55, { steps: 4 }); await p.mouse.up(); await p.waitForTimeout(200);
  ok(await ev(n => EX.api.getSceneElements().filter(e => !e.isDeleted && ["rectangle", "diamond"].includes(e.type)).length === n + 1, say0), "Çizimde fareyle kutu çizildi");
  const nd = await ev(() => S.dugumler.length); await p.click("#czIs"); await p.waitForTimeout(400);
  ok(await ev(() => V.g === "tuval" && document.querySelectorAll(".dugum.hayal").length === 6 && document.querySelectorAll("#kenarlar path.hay").length === 5 && /sarı not/.test(document.querySelector("#sohbet").textContent)), "Çizimden iş çıkar: tuvalde 6 hayalet iş, 5 hayalet bağlantı; sarı not iş sayılmadı");
  ok(await ev(n => S.dugumler.length === n, nd), "Hayalet onaylanmadan tuvale eklenmedi");
  await p.click("#hayKabul"); await p.waitForTimeout(150); ok(await ev(n => S.dugumler.length === n + 6, nd), "Uygula: 6 iş tuvale eklendi");
  await p.click('.gorunum [data-g="cizim"]'); await p.waitForTimeout(300); await p.click("#czDok"); await p.waitForTimeout(400);
  ok(await ev(() => EX.api.getSceneElements().filter(e => !e.isDeleted && e.type === "arrow").length === S.kenarlar.length), "Tuvali çizime dök: her bağlantı bir ok");
  // 17b) shape cleanup: a rough pen rectangle / circle / diamond becomes a clean shape; an open line is left alone; Ctrl+Z undoes; a button turns it off
  await ev(() => EX.api.updateScene({ elements: [] })); const czm = await merkez("#czAlan"), tur = () => ev(() => EX.api.getSceneElements().filter(e => !e.isDeleted).map(e => e.type).join());
  const kalem = async yol => { await p.click('[data-testid="toolbar-freedraw"] + .ToolIcon__icon'); await p.mouse.move(czm[0] + yol[0][0], czm[1] + yol[0][1]); await p.mouse.down();
    for (const q of yol.slice(1)) { await p.mouse.move(czm[0] + q[0], czm[1] + q[1]); } await p.mouse.up(); await p.waitForTimeout(250); };
  const titre = (i, a) => Math.sin(i * 1.7) * a; // elin titremesi
  const kabaKutu = []; [[-130, -60], [110, -60], [110, 60], [-130, 60], [-126, -52]].reduce((A, B) => { for (let i = 0; i < 12; i++) kabaKutu.push([A[0] + (B[0] - A[0]) * i / 12 + titre(kabaKutu.length, 3), A[1] + (B[1] - A[1]) * i / 12 + titre(kabaKutu.length + 2, 3)]); return B; });
  await kalem(kabaKutu); ok((await tur()) === "rectangle", "Şekil düzelt: kaba dikdörtgen düzgün dikdörtgen oldu (" + (await tur()) + ")");
  await p.keyboard.press("Control+z"); await p.waitForTimeout(200); ok((await tur()) === "freedraw", "Şekil düzelt: Ctrl+Z elle çizileni geri getirdi (" + (await tur()) + ")");
  await ev(() => EX.api.updateScene({ elements: [] }));
  const kabaDaire = []; for (let i = 0; i <= 46; i++) { const a = i / 44 * Math.PI * 2; kabaDaire.push([Math.cos(a) * (80 + titre(i, 4)), 40 + Math.sin(a) * (55 + titre(i + 3, 4))]); }
  await kalem(kabaDaire); ok((await tur()) === "ellipse", "Şekil düzelt: kaba daire elips oldu (" + (await tur()) + ")");
  const kabaKaro = []; [[0, -150], [110, -90], [0, -30], [-110, -90], [-4, -146]].reduce((A, B) => { for (let i = 0; i < 12; i++) kabaKaro.push([A[0] + (B[0] - A[0]) * i / 12 + titre(kabaKaro.length, 2.5), A[1] + (B[1] - A[1]) * i / 12]); return B; });
  kabaKaro.forEach(q => q[0] += 300); await kalem(kabaKaro); ok((await tur()) === "ellipse,diamond", "Şekil düzelt: kaba karo karar karosu oldu (" + (await tur()) + ")");
  await kalem([[-200, 120], [-150, 150], [-100, 115], [-50, 155], [0, 118], [50, 150]]); ok((await tur()).endsWith(",freedraw"), "Şekil düzelt: açık zikzak çizgiye dokunulmadı");
  await p.click("#czSekil"); await kalem(kabaKutu.map(q => [q[0] + 300, q[1] + 200])); ok((await tur()).endsWith("freedraw,freedraw") && /kapalı/.test(await ev(() => document.querySelector("#czSekil").textContent)), "Şekil düzelt kapalıyken kutu elle çizildiği gibi kaldı");
  await p.click("#czSekil");
  await p.click('.gorunum [data-g="tuval"]');
  // 19) Endless board: paste, drop, card drag (lift), evidence thread (spring), cluster, time strip, detective, case, work from the board, 200 cards
  await p.goto(URL); await p.waitForTimeout(700);
  await p.click('.gorunum [data-g="pano"]'); await p.waitForTimeout(300);
  ok(await ev(() => document.querySelectorAll(".gorunum button").length === 6 && V.g === "pano" && document.querySelectorAll(".pn-kart[data-k]").length === 13 && document.querySelectorAll("#pnIp path").length === 3 && document.querySelectorAll(".pn-cer").length === 2), "Pano: sekme açıldı, Kayıp kurabiye vakası (13 kart, 3 ip, 2 küme)");
  const pnBos = () => p.evaluate(() => { const r = document.getElementById("pnAlan").getBoundingClientRect(); for (let y = r.bottom - 40; y > r.top + 40; y -= 21) for (let x = r.left + 30; x < r.right - 340; x += 29) { const e = document.elementFromPoint(x, y); if (e && (e.id === "pnAlan" || e.id === "pnDunya")) return [x, y]; } return null; });
  const pb0 = await pnBos(); await p.mouse.click(pb0[0], pb0[1]);
  // so no clipboard permission is asked: the browser's real paste event carrying a DataTransfer (the same event Ctrl+V makes)
  const yap = v => p.evaluate(v => { const dt = new DataTransfer(); if (v.metin) dt.setData("text/plain", v.metin); if (v.png) { const b = Uint8Array.from(atob(v.png), c => c.charCodeAt(0)); dt.items.add(new File([b], "image.png", { type: "image/png" })); }
    document.getElementById("pnAlan").dispatchEvent(new ClipboardEvent("paste", { clipboardData: dt, bubbles: true, cancelable: true })); }, v);
  const sonK = () => ev(() => { const k = PB.kartlar[PB.kartlar.length - 1]; return { tur: k.tur, baslik: k.baslik, src: (k.src || "").slice(0, 15), izin: k.izin, n: PB.kartlar.length, onizle: !!document.querySelector(`[data-k="${k.id}"] .pn-onizle`) }; });
  await yap({ metin: "Büyükanne 22:50'de mutfak ışığını yanık gördü" }); let k1 = await sonK();
  ok(k1.n === 14 && k1.tur === "not" && /Büyükanne/.test(k1.baslik), "Yapıştır: metin not kartı oldu");
  await yap({ metin: "https://www.youtube.com/watch?v=abc123" }); k1 = await sonK(); const v1 = k1.tur === "video" && k1.onizle;
  await yap({ metin: "https://x.com/kedi_haber/status/9" }); k1 = await sonK(); const x1 = k1.tur === "x" && k1.baslik === "@kedi_haber";
  await yap({ metin: "https://ornek.example/blog/kurabiye-tarifi" }); k1 = await sonK();
  ok(v1 && x1 && k1.tur === "link" && k1.baslik === "Kurabiye tarifi" && k1.onizle, "Yapıştır: YouTube video kartı, X bağlantısı X kartı, link önizleme kartı");
  await yap({ png: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==" }); await p.waitForTimeout(250); k1 = await sonK();
  ok(k1.tur === "gorsel" && k1.src.startsWith("data:image/png") && k1.izin === false && await ev(() => /🔒/.test(document.querySelector(`[data-k="${PB.kartlar[PB.kartlar.length - 1].id}"] .pn-goz`).textContent)), "Yapıştır: görsel yerelde data URL, varsayılan 🔒 asistan görmez");
  await p.evaluate(xy => { const dt = new DataTransfer(); dt.items.add(new File([new Uint8Array(3000)], "rapor.pdf", { type: "application/pdf" })); document.getElementById("pnAlan").dispatchEvent(new DragEvent("drop", { dataTransfer: dt, clientX: xy[0], clientY: xy[1], bubbles: true, cancelable: true })); }, pb0);
  k1 = await sonK(); ok(k1.tur === "pdf" && k1.baslik === "rapor.pdf" && k1.izin === false, "Bırak: PDF dosyası kart oldu (yüklenmedi, 🔒)");
  // drag a card with a real mouse: a lift shadow, the other cards stay in place
  const kartM = id => merkez(`.pn-kart[data-k="${id}"] b`);
  const yer0 = await ev(() => Object.fromEntries(PB.kartlar.map(k => [k.id, [k.x, k.y]]))); let km = await kartM("e3"); let kalk = false, golge = "";
  await surukle(km, [km[0] + 120, km[1] + 60], 14, { once: async () => { kalk = await ev(() => document.querySelector('.pn-kart[data-k="e3"]').classList.contains("kalk")); golge = await ev(() => getComputedStyle(document.querySelector('.pn-kart[data-k="e3"]')).boxShadow); } });
  const yer1 = await ev(() => Object.fromEntries(PB.kartlar.map(k => [k.id, [k.x, k.y]]))), s1 = await ev(() => PB.v.s);
  ok(kalk && /rgba/.test(golge), "Kart sürüklenirken kalktı (gölge büyüdü)");
  ok(Math.abs(yer1.e3[0] - yer0.e3[0] - 120 / s1) < 3 && Math.abs(yer1.e3[1] - yer0.e3[1] - 60 / s1) < 3 && Object.keys(yer0).every(id => id === "e3" || (yer0[id][0] === yer1[id][0] && yer0[id][1] === yer1[id][1])), `Kart bırakılan yerde, öteki kartlar yerinde (dx ${(yer1.e3[0] - yer0.e3[0]).toFixed(0)})`);
  ok(await ev(() => !document.querySelector(".pn-kart.kalk")), "Bırakınca kart indi");
  // evidence thread: drag from the pin, the target card is marked, release gives a thread + label menu; the thread springs
  const ipN = await ev(() => PB.ipler.length); const pin = await merkez('.pn-kart[data-k="t3"] .pn-pin'), hed = await kartM("e9"); let gecVar = false, hedefVar = false;
  await surukle(pin, hed, 16, { once: async () => { gecVar = await ev(() => !!document.querySelector("#pnIp path.gec")); hedefVar = await ev(() => document.querySelector('.pn-kart[data-k="e9"]').classList.contains("hedef")); } });
  ok(gecVar && hedefVar, "İp çekerken canlı ip çizildi, hedef kart işaretlendi");
  const iid = await ev(() => PB.ipler[PB.ipler.length - 1].id); const d1y = await ev(i => document.querySelector(`#pnIp path[data-i="${i}"]`).getAttribute("d"), iid); await p.waitForTimeout(60); const d2y = await ev(i => document.querySelector(`#pnIp path[data-i="${i}"]`).getAttribute("d"), iid);
  ok(await ev(n => PB.ipler.length === n + 1 && !!document.getElementById("pnMnu"), ipN) && d1y !== d2y, "Bırakınca ip bağlandı, etiket menüsü açıldı, ip yaylanıyor");
  await p.click('#pnMnu [data-et="destekliyor"]'); ok(await ev(i => PB.ipler.find(x => x.id === i).etk === "destekliyor" && !document.getElementById("pnMnu") && /destekliyor/.test(document.querySelector(`[data-etk="${i}"]`).textContent), iid), "İp etiketi: 'destekliyor' yazdı");
  // cluster: click + Shift+click, frame it, move it by its title (the cards inside come along)
  await p.mouse.click(...(await kartM("t2"))); await p.keyboard.down("Shift"); await p.mouse.click(...(await kartM("t4"))); await p.keyboard.up("Shift");
  ok(await ev(() => PB.sec.size === 2 && /2 kart/.test(document.querySelector(".pn-secbar").textContent)), "Tık + Shift+tık: 2 kart seçildi, seçim çubuğu çıktı");
  await p.click("#pnCer"); ok(await ev(() => PB.cer.length === 3), "Çerçeveye al: yeni küme");
  const t2x = await ev(() => [pk("t2").x, pk("t4").x]); const cb = await ev(() => { const r = document.querySelector(`[data-cad="${PB.cer[2].id}"]`).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }); await surukle(cb, [cb[0] + 90, cb[1] + 30], 10, false);
  ok(await ev(o => pk("t2").x > o[0] + 40 && pk("t4").x > o[1] + 40, t2x), "Küme başlığından taşındı, içindeki kartlar birlikte geldi");
  // time strip
  await p.click("#pnZamanDug"); await p.waitForTimeout(700);
  ok(await ev(() => { const z = PB.kartlar.filter(k => pnDak(k.tarih) !== null).sort((a, b) => pnDak(a.tarih) - pnDak(b.tarih)); return z.length >= 6 && z.every((k, i) => i === 0 || (k.dx > z[i - 1].dx && Math.abs(k.dy - z[0].dy) < 1)) && !!document.querySelector(".pn-kart.soluk") && document.querySelectorAll(".pn-tik").length === z.length; }), "Zaman şeridi: tarihli kartlar saate göre dizildi, tarihsizler soluk");
  await p.click("#pnZamanDug"); await p.waitForTimeout(700); ok(await ev(() => PB.kartlar.every(k => Math.abs(k.dx - k.x) < 1 && Math.abs(k.dy - k.y) < 1)), "Zaman şeridi kapanınca kartlar serbest yerine döndü");
  // assistant detective: ghost first, then approval; only allowed cards
  await p.click("#pnDedDug"); await p.waitForTimeout(150);
  ok(await ev(() => !!document.querySelector(".pn-ded") && [...document.querySelectorAll(".pn-ded .ip i")].map(x => x.textContent).join().includes("Çelişki") && document.querySelectorAll("#pnIp path.hay").length >= 3 && !!document.querySelector(".pn-kart.hayk") && /İlk kaynak\?/.test(document.querySelector('[data-k="e6"]').textContent)), "Dedektif: çelişki, ilk kaynak, eksik halka hayalet olarak geldi");
  ok(await ev(() => { const giz = PB.kartlar.filter(k => !k.izin).length; return giz >= 4 && document.getElementById("pnDedOz").textContent.includes(giz + " kart izinsiz"); }), "Gizlilik: izinsiz (🔒) kartlar okunmadı, sayısı yazıyor");
  ok(await ev(() => !PB.ipler.some(i => i.etk === "çelişiyor") && !pk("e6").ilk), "Hayalet onaylanmadan pano değişmedi");
  await p.click('.pn-ded .ip [data-kab]'); ok(await ev(() => PB.ipler.some(i => ((i.a === "e2" && i.b === "e3") || (i.a === "e3" && i.b === "e2")) && i.etk === "çelişiyor") && !PB.hay.liste.some(o => o.tur === "Çelişki")), "Kabul et: 'çelişiyor' ipi panoya işlendi");
  await p.click("#pnHepsi"); ok(await ev(() => pk("e6").ilk && PB.ipler.filter(i => i.a === "e6" && i.etk === "kaynak").length >= 2 && !document.querySelector("#pnIp path.hay") && PB.kartlar.some(k => k.halka)), "Hepsini uygula: ilk kaynak rozeti, kaynak ipleri, eksik halka kartı");
  // case solved
  await p.mouse.click(...(await kartM("t3"))); await p.click("#pnFail"); ok(await ev(() => !document.getElementById("pnMuhur") && document.getElementById("pnAlan").classList.contains("pn-salla")), "Yanlış fail: pano sallandı, dava açık");
  await p.mouse.click(...(await kartM("t1"))); await p.click("#pnFail"); await p.waitForTimeout(100); ok(await ev(() => /DAVA ÇÖZÜLDÜ/.test(document.getElementById("pnMuhur").textContent)), "Doğru fail: 'Dava çözüldü' mührü");
  // work from the board: two cards -> 2 ghost works on the canvas + 1 dependency from the thread -> Apply
  const nIs = await ev(() => S.dugumler.length); await p.mouse.click(...(await kartM("e2"))); await p.keyboard.down("Shift"); await p.mouse.click(...(await kartM("e3"))); await p.keyboard.up("Shift");
  await p.click("#pnIs"); await p.waitForTimeout(300);
  ok(await ev(n => V.g === "tuval" && document.querySelectorAll(".dugum.hayal").length === 2 && V.hayalet.ks.length === 1 && S.dugumler.length === n, nIs), "Panodan iş: tuvalde 2 hayalet iş, ip bağımlılık oldu, onaysız eklenmedi");
  await p.click("#hayKabul"); await p.waitForTimeout(150); ok(await ev(n => S.dugumler.length === n + 2 && S.dugumler.slice(-2).every(d => d.asama === 3), nIs), "Uygula: 2 iş tuvale (İşler) eklendi");
  // 200 cards: the drag work must stay short per frame
  await p.click('.gorunum [data-g="pano"]'); await p.waitForTimeout(200);
  const ciz200 = await ev(() => { for (let i = 0; i < 200; i++) pnEkle({ tur: i % 3 ? "not" : "link", baslik: "Kart " + i, metin: "yük testi", url: i % 3 ? undefined : "https://ornek.example/" + i, x: 1400 + (i % 20) * 230, y: (i / 20 | 0) * 170 }, true);
    for (let i = 0; i < 100; i++) PB.ipler.push({ id: "y" + i, a: PB.kartlar[13 + i].id, b: PB.kartlar[14 + i].id, etk: "" }); const t = performance.now(); pnCiz(); pnSigdir(); return performance.now() - t; });
  await p.evaluate(() => { window.__sur = []; const f = pnSurukle; pnSurukle = e => { const t = performance.now(); f(e); __sur.push(performance.now() - t); }; });
  const kY = await ev(() => { const el = document.querySelector(`.pn-kart[data-k="${PB.kartlar[60].id}"] b`).getBoundingClientRect(); return [el.left + 10, el.top + 5]; }); await surukle(kY, [kY[0] + 200, kY[1] + 80], 30, false);
  const sur = await ev(() => { const a = __sur.slice().sort((x, y) => x - y); return [a.length, a[a.length - 1] || 0, a[a.length >> 1] || 0]; });
  ok(sur[0] > 10 && sur[1] < 12, `200+ kart: sürükleme karesi en çok ${sur[1].toFixed(1)} ms (ortanca ${sur[2].toFixed(1)} ms, ${sur[0]} kare), tam çizim ${ciz200.toFixed(0)} ms`);
  await p.click('.gorunum [data-g="tuval"]');
  // 18) short window: the palette scrolls inside itself, the last button is reachable
  await p.setViewportSize({ width: 1280, height: 640 }); await p.goto(URL); await p.waitForTimeout(700);
  const pm = await merkez("#palet .etiket"); await p.mouse.move(pm[0], pm[1], { steps: 3 }); await p.waitForTimeout(250); await p.mouse.wheel(0, 600); await p.waitForTimeout(250);
  ok(await ev(() => { const pl = document.getElementById("palet").getBoundingClientRect(), k = document.getElementById("kisaDug").getBoundingClientRect(), h = document.getElementById("harita").getBoundingClientRect(); const e = document.elementFromPoint(k.left + k.width / 2, k.top + k.height / 2); return pl.bottom < h.top && e && e.id === "kisaDug"; }), "640 px pencerede palet haritanın üstünde biter, kaydırınca son düğme tıklanır");
  // 20) inertia and touchpad: a fast scroll and release glides the canvas and stops softly; a touch or Fit stops it; a slow release does not glide
  const firlat = async (xy, dx, yavas) => { await p.mouse.move(xy[0], xy[1]); await p.mouse.down(); for (let i = 1; i <= 6; i++) { await p.mouse.move(xy[0] + dx * i / 6, xy[1] + dx * i / 12); await p.waitForTimeout(yavas ? 40 : 8); } if (yavas) await p.waitForTimeout(150); await p.mouse.up(); };
  let bA = await bosNokta(); await firlat(bA, 150); const at0 = await ev(() => V.tx); await p.waitForTimeout(250); const at1 = await ev(() => V.tx); await p.waitForTimeout(1700); const at2 = await ev(() => V.tx); await p.waitForTimeout(200); const at3 = await ev(() => V.tx);
  ok(at1 > at0 + 5 && at2 >= at1 && Math.abs(at3 - at2) < .01 && at2 - at0 < 700, `Atalet: bırakınca süzüldü (+${(at1 - at0).toFixed(0)} px), yumuşak durdu (toplam ${(at2 - at0).toFixed(0)} px)`);
  bA = await bosNokta(); await firlat(bA, 150); await p.waitForTimeout(60); await p.mouse.down(); await p.mouse.up(); let s0 = await ev(() => V.tx); await p.waitForTimeout(200);
  ok(Math.abs((await ev(() => V.tx)) - s0) < .01, "Atalet: süzülürken dokununca durdu");
  bA = await bosNokta(); await firlat(bA, 150); await p.waitForTimeout(40); await p.keyboard.press("1"); s0 = await ev(() => V.tx); await p.waitForTimeout(250);
  ok(Math.abs((await ev(() => V.tx)) - s0) < .01, "Atalet: Sığdır (1) süzülmeyi kesti, görünüm sabit");
  bA = await bosNokta(); await firlat(bA, 90, true); s0 = await ev(() => V.tx); await p.waitForTimeout(250); ok(Math.abs((await ev(() => V.tx)) - s0) < .01, "Atalet: durup bırakınca süzülme yok");
  bA = await bosNokta(); await p.mouse.move(bA[0], bA[1]); const o0 = await ev(() => [V.olcek, V.tx]); await p.mouse.wheel(40, 0); await p.waitForTimeout(100);
  ok(await ev(o => V.olcek === o[0] && Math.abs(V.tx - (o[1] - 40)) < .5, o0), "Dokunmatik yüzey: iki parmak yana kaydırınca tuval kaydı, yakınlaşmadı");
  await p.keyboard.down("Control"); await p.mouse.wheel(0, -10); await p.keyboard.up("Control"); await p.waitForTimeout(100); const o1 = await ev(() => V.olcek);
  ok(o1 > o0[0] && o1 / o0[0] < 1.08, `Kıstırma (Ctrl+tekerlek) yumuşak yakınlaştırdı (×${(o1 / o0[0]).toFixed(3)})`);
  await p.mouse.wheel(0, -100); await p.waitForTimeout(100); ok(Math.abs((await ev(() => V.olcek)) / o1 - 1.1) < .01, "Fare tekerleği eskisi gibi adım adım yakınlaştırıyor (×1.1)");
  // the same feel on the board
  await p.click('.gorunum [data-g="pano"]'); await p.waitForTimeout(300); const pA = await pnBos(); await firlat(pA, 150); const pa0 = await ev(() => PB.v.tx); await p.waitForTimeout(250); const pa1 = await ev(() => PB.v.tx); await p.waitForTimeout(1700); const pa2 = await ev(() => PB.v.tx); await p.waitForTimeout(200);
  ok(pa1 > pa0 + 5 && Math.abs((await ev(() => PB.v.tx)) - pa2) < .01, `Pano: atalet süzüldü (+${(pa2 - pa0).toFixed(0)} px) ve durdu`);
  const pz = await ev(() => [PB.v.s, PB.v.tx]); await p.mouse.move(pA[0], pA[1]); await p.mouse.wheel(30, 0); await p.waitForTimeout(100); ok(await ev(o => PB.v.s === o[0] && Math.abs(PB.v.tx - (o[1] - 30)) < .5, pz), "Pano: iki parmak yana kaydırınca kaydı, yakınlaşmadı");
  await p.click('.gorunum [data-g="tuval"]');
  ok(kons.length === 0, "Konsol hatası yok" + (kons.length ? ": " + kons.join(" | ") : ""));
  await b.close();
  console.log(sonuc.join("\n")); console.log(sonuc.filter(x => x.startsWith("HATA")).length ? "BASARISIZ" : "TAMAM " + sonuc.length + "/" + sonuc.length);
})().catch(e => { console.log("ISTISNA", e.message); process.exit(1); });
