#!/usr/bin/env node
// Expert answer check (#408): which expertise a request belongs to, and whether a draft answer is the default answer
// (the popular, first-idea one) or the expert answer (what people who do this work would pick).
// Usage: node check.mjs - with stdin {"request": "...", "answer": "..."}; prints {expertise, first_source, review}.
// A trap fires when its "when" pattern is in the answer (or it has no "when") and none of its "unless" signs is.
// It reads words, not meaning: a finding is a prompt to look again, never a grade on its own.
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const DIR = join(dirname(fileURLToPath(import.meta.url)), "..", "references", "expertise");
export const EXPERTISE = readdirSync(DIR).filter((f) => f.endsWith(".json")).sort()
  .map((f) => JSON.parse(readFileSync(join(DIR, f), "utf8")));
const fold = (s) => String(s || "").toLocaleLowerCase("tr").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/ı/g, "i");
const re = (src) => new RegExp(src, "iu");
// first-source and trail search only for trend, news, claim and tool-release work (intent rule #388)
const TRAIL = /(trend|haber|news|iddia|claim|yeni (cikan|cikti|model|surum)|just (released|launched)|ilk kim|who (said|posted) (it )?first|viral|kaynagi ne)/;

export function classify(request) {
  const t = fold(request);
  const hits = EXPERTISE.map((e) => ({ id: e.id, n: (t.match(new RegExp(e.triggers, "giu")) || []).length })).filter((x) => x.n);
  hits.sort((a, b) => b.n - a.n);
  return { expertise: hits.map((h) => h.id), first_source: TRAIL.test(t) };
}

export function review(answer, id) {
  const e = EXPERTISE.find((x) => x.id === id);
  if (!e) throw new Error(`unknown expertise ${id}; use one of ${EXPERTISE.map((x) => x.id).join(", ")}`);
  const t = fold(answer);
  const traps = e.traps.filter((tr) => (!tr.when || re(tr.when).test(t)) && !re(tr.unless).test(t))
    .map((tr) => ({ id: tr.id, tr: tr.tr, en: tr.en, why: tr.why }));
  const moves = [...new Set((t.match(new RegExp(e.expert_moves, "giu")) || []).map((m) => m.trim()))];
  return { expertise: id, verdict: traps.length === 0 && moves.length >= 2 ? "expert" : "default", traps, expert_moves: moves,
    expert_answer: e.expert_answer, sources: e.sources.map((s) => s.class) };
}

if (process.argv[1]?.endsWith("check.mjs")) {
  const f = process.argv[2] || "-";
  const req = JSON.parse(readFileSync(f === "-" ? 0 : f, "utf8"));
  const c = classify(req.request || "");
  const id = req.expertise || c.expertise[0];
  process.stdout.write(JSON.stringify({ ...c, review: req.answer && id ? review(req.answer, id) : null }, null, 1) + "\n");
}
