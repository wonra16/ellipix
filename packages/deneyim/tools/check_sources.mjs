#!/usr/bin/env node
// Source checker for research reports: does every link open, and do the numbers and dates written next to a link
// appear on that page? A report line with a dead link or a number the page does not show is flagged for the user.
//   node check_sources.mjs <report.md> [--json] [--timeout 10]
// Reads only public pages (no login, no bot-protection bypass). Exit code 1 when something is flagged.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const URL_RX = /https?:\/\/[^\s)<>\]"'`|]+/g;
const NUM_RX = /\b\d{1,3}(?:[.,]\d{3})+\b|\b\d+(?:[.,]\d+)?\s?(?:%|k|K|M|bin|milyon)?\b/g;

export function claims(markdown) {
  const out = [];
  for (const line of markdown.split(/\r?\n/)) {
    const urls = [...new Set((line.match(URL_RX) || []).map((u) => u.replace(/[.,;:]+$/, "")))];
    if (!urls.length) continue;
    const bare = line.replace(URL_RX, " ");
    const numbers = [...new Set((bare.match(NUM_RX) || []).map((n) => n.trim()).filter((n) => /\d{2,}|[.,]\d|%/.test(n)))];
    for (const url of urls) out.push({ url, numbers, line: line.trim().slice(0, 200) });
  }
  return out;
}

const plain = (html) => html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " ").replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/\s+/g, " ");
const digits = (s) => s.replace(/[^\d]/g, "");

export async function check(markdown, { timeout = 10000, fetchImpl = fetch } = {}) {
  const pages = new Map();
  const results = [];
  for (const c of claims(markdown)) {
    if (!pages.has(c.url)) {
      try {
        const r = await fetchImpl(c.url, { redirect: "follow", signal: AbortSignal.timeout(timeout), headers: { "User-Agent": "Ellipix source check" } });
        pages.set(c.url, { status: r.status, text: r.ok ? plain(await r.text()) : "" });
      } catch (e) {
        pages.set(c.url, { status: 0, text: "", error: String(e.message || e).slice(0, 80) });
      }
    }
    const page = pages.get(c.url);
    const pageDigits = digits(page.text);
    const missing = page.text ? c.numbers.filter((n) => !page.text.includes(n) && !pageDigits.includes(digits(n))) : c.numbers;
    results.push({ ...c, status: page.status, error: page.error, missing, ok: page.status >= 200 && page.status < 400 && !missing.length });
  }
  return results;
}

export async function main(argv) {
  const file = argv.find((a) => !a.startsWith("--"));
  if (!file) { process.stderr.write("usage: check_sources.mjs <report.md> [--json] [--timeout 10]\n"); return 2; }
  const t = argv.indexOf("--timeout");
  const res = await check(readFileSync(file, "utf8"), { timeout: t >= 0 ? Number(argv[t + 1]) * 1000 : 10000 });
  if (argv.includes("--json")) process.stdout.write(JSON.stringify(res, null, 2) + "\n");
  else for (const r of res) process.stdout.write(`${r.ok ? "OK  " : "FLAG"} ${r.status || "---"} ${r.url}${r.missing.length ? `  (not on page: ${r.missing.join(", ")})` : ""}${r.error ? `  (${r.error})` : ""}\n`);
  return res.every((r) => r.ok) ? 0 : 1;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) main(process.argv.slice(2)).then((c) => { process.exitCode = c; });
