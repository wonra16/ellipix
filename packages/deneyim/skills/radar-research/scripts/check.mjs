#!/usr/bin/env node
// Research result check (radar-research §9-§11): the rules a JSON schema cannot say.
// Usage: node check.mjs <result.json> (or "-" for stdin) · prints {passed, findings:[{rule, where, fix}]}.
//   finder-is-verifier   the pass that found the sources also "verified" them (#119)
//   no-refutation        a review block without a refutation round (#124)
//   bad-concession       an objection conceded under 4 of 5, or rejected at 4-5 (concede only at 4 or more)
//   grade-a-one-source   grade A needs the primary source plus an independent second (#120)
//   sure-without-quote   a claim labelled "kesin" with no primary quote (#119, #121)
//   low-sample           fewer claims re-checked than min(10, all claims) (#122)
//   high-trust-one-post  "yuksek" trust on a single source
//   conflict-hidden      sources disagree (celiski) but trust is still "yuksek" (#123)
import { readFileSync } from "node:fs";

export function check(r) {
  const out = [];
  const add = (rule, where, fix) => out.push({ rule, where, fix });
  const B = Array.isArray(r?.bulgular) ? r.bulgular : [];
  B.forEach((b, i) => {
    const w = `bulgular[${i}]`, n = (b.kaynaklar || []).length;
    if (b.kanit_notu === "A" && (n < 2 || !(b.kaynaklar || []).some((k) => k.ilk_kaynak))) add("grade-a-one-source", w, "Grade A needs the primary source and an independent second one; otherwise grade B or lower.");
    if (b.etiket === "kesin" && !String(b.alinti || "").trim()) add("sure-without-quote", w, "Quote the primary source's own words that support the claim, or label it 'tahmin'.");
    if (b.guven === "yuksek" && n < 2) add("high-trust-one-post", w, "One source is at most 'orta'; find an independent second or lower the trust.");
    if (b.guven === "yuksek" && (b.celiski || []).length) add("conflict-hidden", w, "Sources disagree: show both sides and lower the trust until it is settled.");
  });
  const v = r?.inceleme;
  if (v) {
    if (String(v.bulan || "").trim().toLowerCase() === String(v.dogrulayan || "").trim().toLowerCase()) add("finder-is-verifier", "inceleme", "A separate pass (another agent or a fresh context) opens every source again and checks claim against quote.");
    if (!v.curutme?.soruldu) add("no-refutation", "inceleme.curutme", "Run the refutation round: ask the strongest case against the answer, score each objection 1-5 after the rebuttal.");
    (v.curutme?.itirazlar || []).forEach((x, i) => {
      if ((x.sonuc === "kabul_edildi") !== (x.puan >= 4)) add("bad-concession", `inceleme.curutme.itirazlar[${i}]`, "Concede an objection only when it still scores 4 or 5 after the rebuttal; then change the answer.");
    });
    const need = Math.min(10, B.length);
    if ((v.dogrulanan || 0) < need) add("low-sample", "inceleme.dogrulanan", `Re-check at least ${need} claims (every high-impact claim plus a sample) and write 'N checked, M differ'.`);
  } else if (B.length >= 3) add("no-refutation", "inceleme", "3 or more findings: add the review block (who found, who verified, the refutation round).");
  return { passed: out.length === 0, findings: out };
}

if (process.argv[1]?.endsWith("check.mjs")) {
  const f = process.argv[2] || "-";
  process.stdout.write(JSON.stringify(check(JSON.parse(readFileSync(f === "-" ? 0 : f, "utf8"))), null, 1) + "\n");
}
