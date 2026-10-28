// ellipix free-models: the free-model gateway (FreeLLMAPI, MIT) on the person's own computer, and a "new free models" list.
// FreeLLMAPI runs with the person's own provider keys; the models are the AI makers' own free tiers, and the gateway moves
// to the next one when a quota runs out. Ellipix only talks to its address; it never runs on our servers or with our keys.
//   status    is a gateway answering on this computer?
//   setup     one click: already running -> its page; Docker -> start the official image bound to 127.0.0.1 only;
//             no Docker -> open the project's official Releases page (we never download or run an installer ourselves)
//   discover  read the providers' own public model lists, keep the free ones, mark what is new since the last look
// No dependencies: Node >= 18 standard library only. No key is ever printed or logged.
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { homedir, platform } from "node:os";
import { delimiter, dirname, join } from "node:path";
// ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for (const [k, v] of Object.entries(process.env)) if (k.startsWith("ROTAHQ_") && process.env[`ELLIPIX_${k.slice(7)}`] === undefined) process.env[`ELLIPIX_${k.slice(7)}`] = v;

export const IMAGE = "ghcr.io/tashfeenahmed/freellmapi:latest";
export const RELEASES = "https://github.com/tashfeenahmed/freellmapi/releases";
const CONTAINER = "freellmapi";
// the Docker setup's port and the desktop app's port; ELLIPIX_FREE_GATEWAYS pins them in tests
const gateways = () => (process.env.ELLIPIX_FREE_GATEWAYS || "http://127.0.0.1:3001,http://127.0.0.1:31415").split(",").filter(Boolean);
// public model lists that need no account; a provider without one is read through the person's gateway instead
// shortcut (25 Oct): only OpenRouter publishes a keyless list we know of; add a maker here when it publishes one
const sources = () => {
  const pin = process.env.ELLIPIX_FREE_SOURCES;  // tests: "openrouter=http://127.0.0.1:8161/models"
  if (pin !== undefined) return pin.split(",").filter(Boolean).map((s) => s.split("=", 2));
  return [["openrouter", "https://openrouter.ai/api/v1/models"]];
};

export function store() {
  if (process.env.ROTA_PLATFORM_HOME) return process.env.ROTA_PLATFORM_HOME;
  const h = process.env.ELLIPIX_HOME || homedir(), now = join(h, ".ellipix"), old = join(h, ".rotahq");
  const has = (d) => existsSync(join(d, "free-models.json")) || existsSync(join(d, "anahtarlar", "freellmapi.env"));
  return has(now) || !has(old) ? now : old;  // set up before the rename: it stays in ~/.rotahq
}

function onPath(cmd) {
  const exts = platform() === "win32" ? [".exe", ".cmd", ""] : [""];
  for (const dir of (process.env.PATH || "").split(delimiter)) {
    for (const e of exts) if (dir && existsSync(join(dir, cmd + e))) return join(dir, cmd + e);
  }
  return null;
}

async function getJson(url, ms = 2500) {
  try {
    const r = await fetch(url, { headers: { Accept: "application/json" }, signal: AbortSignal.timeout(ms) });
    let body = null;
    try { body = await r.json(); } catch { /* not JSON */ }
    return { status: r.status, body };
  } catch { return { status: 0, body: null }; }
}

// any HTTP answer counts as running: the gateway asks for its unified key (401) until the person pastes it
export async function status() {
  for (const base of gateways()) {
    const r = await getJson(`${base}/v1/models`, 1500);
    if (r.status) return { state: "running", address: `${base}/v1`, page: base, models: Array.isArray(r.body?.data) ? r.body.data.length : null };
  }
  return { state: "off" };
}

function writePrivate(path, text) {
  mkdirSync(dirname(path), { recursive: true });
  const tmp = path + ".tmp";
  writeFileSync(tmp, text, { encoding: "utf8", mode: 0o600 });
  renameSync(tmp, path);
}

function openBrowser(url) {
  if (process.env.ELLIPIX_NO_BROWSER) return;
  const cmd = platform() === "win32" ? ["cmd", ["/c", "start", "", url]] : platform() === "darwin" ? ["open", [url]] : ["xdg-open", [url]];
  try { spawn(cmd[0], cmd[1], { stdio: "ignore", detached: true }).unref(); } catch { /* the URL is in the answer anyway */ }
}

// [program, leading args]; ELLIPIX_TEST_DOCKER (a .mjs run with this node) stands in for Docker in tests
const dockerCli = () => process.env.ELLIPIX_TEST_DOCKER ? [process.execPath, [process.env.ELLIPIX_TEST_DOCKER]] : onPath("docker") ? [onPath("docker"), []] : null;
const run = (cli, args, ms) => spawnSync(cli[0], [...cli[1], ...args], { encoding: "utf8", shell: false, timeout: ms, windowsHide: true });

export async function setup(opts = {}) {
  const now = await status();
  if (now.state === "running") {
    if (opts.open) openBrowser(now.page);
    return { ...now, via: "already", next: "keys" };
  }
  const docker = dockerCli();
  if (docker && run(docker, ["info", "--format", "{{.ServerVersion}}"], 20000).status === 0) {
    // the gateway's own encryption key for the provider keys it keeps: made once, kept beside Ellipix, never shown
    const envFile = join(store(), "anahtarlar", "freellmapi.env");
    if (!existsSync(envFile)) writePrivate(envFile, `ENCRYPTION_KEY=${randomBytes(32).toString("hex")}\n`);
    const had = run(docker, ["ps", "-a", "--filter", `name=^/${CONTAINER}$`, "--format", "{{.Names}}"], 20000).stdout?.trim();
    const r = had
      ? run(docker, ["start", CONTAINER], 60000)
      : run(docker, ["run", "-d", "--name", CONTAINER, "--restart", "unless-stopped", "-p", "127.0.0.1:3001:3001",
          "-v", "freellmapi-data:/app/server/data", "--env-file", envFile, IMAGE], Number(opts.timeoutMs || 900000));
    if (r.status !== 0) return { state: "failed", via: "docker", reason: String(r.stderr || r.error?.message || "").slice(-300) };
    const until = Date.now() + Number(opts.waitMs ?? 30000);
    let st = await status();
    while (st.state !== "running" && Date.now() < until) { await new Promise((ok) => setTimeout(ok, 500)); st = await status(); }
    if (st.state === "running" && opts.open) openBrowser(st.page);
    return st.state === "running" ? { ...st, via: "docker", next: "keys" } : { state: "starting", via: "docker", next: "wait" };
  }
  // no Docker: the official installer, chosen and run by the person (an installer is never fetched or started by us)
  if (opts.open) openBrowser(RELEASES);
  return { state: "manual", via: "releases", url: RELEASES, docker: docker ? "not-running" : "missing", next: "install" };
}

// free in the provider's own list: a ":free" model, or zero price for both prompt and answer
function isFree(m) {
  const p = m.pricing || {};
  return String(m.id || "").endsWith(":free") || (Number(p.prompt) === 0 && Number(p.completion) === 0 && p.prompt !== undefined);
}

export async function discover() {
  const file = join(store(), "free-models.json");
  let seen = {};
  let first = true;
  try { seen = JSON.parse(readFileSync(file, "utf8")).seen || {}; first = false; } catch { /* first look: everything is the baseline */ }
  const at = new Date().toISOString();
  const read = [];
  const models = [];
  for (const [name, url] of sources()) {
    const r = await getJson(url, 8000);
    const list = Array.isArray(r.body?.data) ? r.body.data : [];
    const free = list.filter(isFree);
    read.push({ source: name, ok: r.status === 200, free: free.length });
    for (const m of free) models.push({ id: m.id, name: m.name || m.id, source: name, context: m.context_length || null });
  }
  const gw = await status();  // what the person's own gateway serves right now (its own free tiers)
  if (gw.state === "running") {
    const r = await getJson(`${gw.address}/models`, 3000);
    const list = Array.isArray(r.body?.data) ? r.body.data : [];
    read.push({ source: "gateway", ok: r.status === 200, free: list.length });
    for (const m of list) models.push({ id: m.id, name: m.id, source: "gateway", context: null });
  }
  const next = { ...seen };
  for (const m of models) {
    const key = `${m.source}:${m.id}`;
    m.new = !first && !seen[key];
    m.first_seen = seen[key] || at;
    next[key] = m.first_seen;
  }
  // a source that failed keeps its old entries, so a network hiccup never marks everything "new" next time
  if (read.some((s) => s.ok)) writePrivate(file, JSON.stringify({ checked: at, seen: next }, null, 1));
  models.sort((a, b) => Number(b.new) - Number(a.new) || String(a.id).localeCompare(String(b.id)));
  return { checked: at, first, sources: read, new_count: models.filter((m) => m.new).length, models };
}

export async function freeModels(opts) {
  const step = opts._[1] || "status";
  if (step === "status") return status();
  if (step === "setup") return setup({ open: !opts["no-browser"], waitMs: opts["wait-ms"] });
  if (step === "discover") return discover();
  throw new Error("free-models status | setup [--no-browser] | discover");
}
