#!/usr/bin/env node
// Semantic memory add-on (optional, OFF by default). Finds memory lines by meaning, not only by words.
// Lessons from the first user's setup: a small model (CPU is enough), work only while the computer is idle,
// a GPU cap (default 0 layers on the GPU = CPU only), unload the model right after use, data stays on this computer.
// Needs a local Ollama (the user installs it; https://ollama.com) and a small embedding model (default embeddinggemma).
//
//   node semantic.mjs enable [--model embeddinggemma] [--gpu-layers 0]   |  disable  |  status
//   node semantic.mjs index        (only if enabled and the CPU is idle; embeds new or changed lines only)
//   node semantic.mjs search "question"
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { cpus, homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
// ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for (const [k, v] of Object.entries(process.env)) if (k.startsWith("ROTAHQ_") && process.env[`ELLIPIX_${k.slice(7)}`] === undefined) process.env[`ELLIPIX_${k.slice(7)}`] = v;

// ~/.ellipix/<rel>, or the same file still in ~/.rotahq on an install from before the rename
const dot = (...rel) => { if (process.env.ELLIPIX_DIR) return join(process.env.ELLIPIX_DIR, ...rel); const now = join(homedir(), ".ellipix", ...rel), old = join(homedir(), ".rotahq", ...rel); return existsSync(now) || !existsSync(old) ? now : old; };
const memoryDir = () => process.env.ELLIPIX_MEMORY_DIR || dot("memory");
const dir = () => dot("semantic");
const DEFAULTS = { enabled: false, model: "embeddinggemma", url: "http://127.0.0.1:11434", gpu_layers: 0, idle_cpu_percent: 25, batch: 16, min_score: 0.35 };

const readJson = (p, d) => (existsSync(p) ? JSON.parse(readFileSync(p, "utf8")) : d);
const save = (p, v) => { mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, JSON.stringify(v), "utf8"); };
export const config = () => ({ ...DEFAULTS, ...readJson(join(dir(), "config.json"), {}) });
export const enabled = () => config().enabled === true;
const hash = (s) => createHash("sha256").update(s).digest("hex").slice(0, 16);

export function memoryLines() {
  const root = memoryDir();
  const out = [];
  const walk = (d, depth) => {
    if (!existsSync(d) || depth > 2) return;
    for (const n of readdirSync(d)) {
      const p = join(d, n);
      if (statSync(p).isDirectory()) walk(p, depth + 1);
      else if (n.endsWith(".md") && !["README.md", "INDEX.md", "CHECKLIST.md"].includes(n)) {
        for (const line of readFileSync(p, "utf8").split(/\r?\n/)) {
          const t = line.trim();
          if (t.length > 12 && (t.startsWith("-") || t.startsWith("|")) && !/^\|[-\s|]+$/.test(t) && !t.startsWith("| #")) out.push({ file: p.slice(root.length + 1), text: t.slice(0, 300) });
        }
      }
    }
  };
  walk(root, 0);
  return out;
}

// CPU busy percent over a short sample (works the same on Windows, macOS and Linux).
export async function cpuBusy(ms = 800) {
  const snap = () => cpus().reduce((a, c) => { const t = Object.values(c.times).reduce((x, y) => x + y, 0); return { idle: a.idle + c.times.idle, total: a.total + t }; }, { idle: 0, total: 0 });
  const a = snap();
  await new Promise((r) => setTimeout(r, ms));
  const b = snap();
  const total = b.total - a.total;
  return total > 0 ? Math.round(100 * (1 - (b.idle - a.idle) / total)) : 0;
}

export async function embed(texts, { keepAlive = 0 } = {}) {
  const c = config();
  const r = await fetch(`${c.url}/api/embed`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ model: c.model, input: texts, keep_alive: keepAlive, options: { num_gpu: c.gpu_layers } }),
  });
  if (!r.ok) throw new Error(`Ollama answered ${r.status}; is it running and is the model "${c.model}" pulled?`);
  return (await r.json()).embeddings;
}

const cosine = (a, b) => { let d = 0, x = 0, y = 0; for (let i = 0; i < a.length; i++) { d += a[i] * b[i]; x += a[i] * a[i]; y += b[i] * b[i]; } return d / (Math.sqrt(x * y) || 1); };

export async function index({ busy = cpuBusy } = {}) {
  const c = config();
  if (!c.enabled) return { done: false, reason: "disabled" };
  const file = join(dir(), "index.json");
  const old = readJson(file, { model: c.model, items: [] });
  const keep = new Map(old.model === c.model ? old.items.map((i) => [i.hash, i]) : []);
  const lines = memoryLines().map((l) => ({ ...l, hash: hash(l.file + "\n" + l.text) }));
  const items = lines.filter((l) => keep.has(l.hash)).map((l) => keep.get(l.hash));
  const todo = lines.filter((l) => !keep.has(l.hash));
  let added = 0;
  for (let i = 0; i < todo.length; i += c.batch) {
    const load = await busy();
    if (load > c.idle_cpu_percent) { save(file, { model: c.model, items }); return { done: false, reason: `busy (${load}% CPU)`, added, left: todo.length - i }; }
    const part = todo.slice(i, i + c.batch);
    const vecs = await embed(part.map((p) => p.text));
    part.forEach((p, k) => items.push({ ...p, vec: vecs[k] }));
    added += part.length;
  }
  save(file, { model: c.model, items, at: new Date().toISOString() });
  return { done: true, added, total: items.length };
}

export async function search(q, k = 6) {
  const c = config();
  const idx = readJson(join(dir(), "index.json"), null);
  if (!c.enabled || !idx || !idx.items.length || idx.model !== c.model) return null;
  const [v] = await embed([q], { keepAlive: "30s" });
  return idx.items.map((i) => ({ file: i.file, text: i.text, score: cosine(v, i.vec) })).filter((i) => i.score >= c.min_score).sort((a, b) => b.score - a.score).slice(0, k);
}

export async function main(argv) {
  const [cmd, ...rest] = argv;
  const flag = (n) => { const i = rest.indexOf(n); return i >= 0 ? rest[i + 1] : undefined; };
  const print = (x) => process.stdout.write((typeof x === "string" ? x : JSON.stringify(x)) + "\n");
  const cfgFile = join(dir(), "config.json");
  if (cmd === "enable" || cmd === "disable") {
    const c = { ...readJson(cfgFile, {}), enabled: cmd === "enable" };
    if (flag("--model")) c.model = flag("--model");
    if (flag("--gpu-layers") !== undefined) c.gpu_layers = Math.max(0, parseInt(flag("--gpu-layers"), 10) || 0);
    save(cfgFile, c);
    print({ ...config(), note: cmd === "enable" ? "Run `semantic.mjs index` (it waits for an idle CPU). Turn off any time with `disable`; your Markdown memory stays as it is." : "off" });
    return 0;
  }
  if (cmd === "status") { const i = readJson(join(dir(), "index.json"), { items: [] }); print({ ...config(), indexed: i.items.length, at: i.at || null }); return 0; }
  if (cmd === "index") { print(await index()); return 0; }
  if (cmd === "search") { print((await search(rest.join(" "))) || []); return 0; }
  process.stderr.write("usage: semantic.mjs enable|disable|status|index|search <text>\n");
  return 2;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  main(process.argv.slice(2)).then((c) => { process.exitCode = c; }, (e) => { process.stderr.write(`semantic: ${e.message}\n`); process.exitCode = 1; });
}
