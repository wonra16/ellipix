#!/usr/bin/env node
// Learning pioneer loop (#44, #408): who brought a topic up first, and were they right? A source that was first and
// right again and again is suggested to the person once: "follow it?". The score is "first and right" history, never
// follower counts. Data: <memory>/pioneers.jsonl, append only (nothing is deleted). Node >= 18, standard library only.
//   node pioneer.mjs seen    --topic T --source S [--url U] [--at ISO]
//   node pioneer.mjs verdict --topic T --right yes|no
//   node pioneer.mjs follow  --source S --answer yes|no
//   node pioneer.mjs suggest [--json]
import { appendFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
// ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for (const [k, v] of Object.entries(process.env)) if (k.startsWith("ROTAHQ_") && process.env[`ELLIPIX_${k.slice(7)}`] === undefined) process.env[`ELLIPIX_${k.slice(7)}`] = v;

export const FILE = "pioneers.jsonl";
export const RULE = { firsts: 3, right: 2 }; // first on 3+ topics and right on 2+ of them more than wrong
// ~/.ellipix/<rel>, or the same file still in ~/.rotahq on an install from before the rename
const dot = (...rel) => { if (process.env.ELLIPIX_DIR) return join(process.env.ELLIPIX_DIR, ...rel); const now = join(homedir(), ".ellipix", ...rel), old = join(homedir(), ".rotahq", ...rel); return existsSync(now) || !existsSync(old) ? now : old; };
const dir = (d) => d || process.env.ELLIPIX_MEMORY_DIR || dot("memory");
const key = (s) => String(s || "").trim().toLocaleLowerCase("tr").replace(/^https?:\/\/(www\.)?/, "").replace(/\/+$/, "").slice(0, 120);

export function rows(d) {
  const p = join(dir(d), FILE);
  if (!existsSync(p)) return [];
  return readFileSync(p, "utf8").split(/\r?\n/).flatMap((l) => { try { return l.trim() ? [JSON.parse(l)] : []; } catch { return []; } });
}

export function add(d, row) {
  for (const k of ["topic", "source"]) if (k in row && !key(row[k])) throw new Error(`${k} is empty`);
  mkdirSync(dir(d), { recursive: true });
  const clean = Object.fromEntries(Object.entries(row).map(([k, v]) => [k, typeof v === "string" ? v.replace(/[\u0000-\u001f\u007f]/g, " ").slice(0, 300) : v]));
  appendFileSync(join(dir(d), FILE), JSON.stringify({ at: new Date().toISOString(), ...clean }) + "\n", "utf8");
}

export function standings(all) {
  const first = new Map(), verdict = new Map(), followed = new Map();
  for (const r of all) {
    if (r.kind === "seen" && r.topic && r.source) {
      const t = key(r.topic), cur = first.get(t);
      if (!cur || String(r.at) < String(cur.at)) first.set(t, { source: key(r.source), label: r.source, at: r.at, url: r.url || "" });
    } else if (r.kind === "verdict" && r.topic) verdict.set(key(r.topic), Boolean(r.right));
    else if (r.kind === "follow" && r.source) followed.set(key(r.source), r.answer);
  }
  const by = new Map();
  for (const [topic, f] of first) {
    const s = by.get(f.source) || { source: f.label, firsts: 0, right: 0, wrong: 0, topics: [] };
    s.firsts += 1;
    if (verdict.get(topic) === true) s.right += 1;
    if (verdict.get(topic) === false) s.wrong += 1;
    s.topics.push(topic);
    by.set(f.source, s);
  }
  return { by, followed };
}

export function suggest(d) {
  const { by, followed } = standings(rows(d));
  return [...by.entries()]
    .filter(([k, s]) => !followed.has(k) && s.firsts >= RULE.firsts && s.right - s.wrong >= RULE.right)
    .map(([, s]) => ({ ...s, topics: s.topics.slice(-5) }))
    .sort((a, b) => b.right - b.wrong - (a.right - a.wrong) || b.firsts - a.firsts);
}

export function main(argv) {
  const [cmd] = argv;
  const opt = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] || "" : ""; };
  const d = opt("--dir");
  try {
    if (cmd === "seen") add(d, { kind: "seen", topic: opt("--topic"), source: opt("--source"), url: opt("--url"), ...(opt("--at") ? { at: opt("--at") } : {}) });
    else if (cmd === "verdict") add(d, { kind: "verdict", topic: opt("--topic"), right: opt("--right") === "yes" });
    else if (cmd === "follow") add(d, { kind: "follow", source: opt("--source"), answer: opt("--answer") === "yes" ? "yes" : "no" });
    else if (cmd === "suggest") { process.stdout.write(JSON.stringify(suggest(d), null, 1) + "\n"); return 0; }
    else { process.stderr.write("usage: pioneer.mjs seen|verdict|follow|suggest [--topic T] [--source S] [--url U] [--right yes|no] [--answer yes|no] [--dir D]\n"); return 2; }
    return 0;
  } catch (e) { process.stderr.write(String(e.message || e) + "\n"); return 2; }
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) process.exitCode = main(process.argv.slice(2));
