#!/usr/bin/env node
// ellipix connect: device-code sign-in, then ONLY writes MCP configuration for Claude Code, Claude Desktop, Codex and Cursor.
// Every existing config file is copied to ~/.ellipix/backup/<time>/ first; `ellipix disconnect` removes only our entry.
// It never starts a client, never reads a client's session token or login, and never spends money.
// ellipix mcp --remote: a tiny stdio <-> Streamable HTTP bridge for clients without HTTP support.
// ellipix mcp --local --baglanti <id> --home <dir>: the desktop install's launcher (Tur 2a, BAGLANTI-MIMARISI §d.1): the
// agent's entry holds no key and no port; this finds both at each call and answers the handshake while Ellipix is closed.
// No dependencies: Node >= 18 standard library only.
import { spawn, spawnSync } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync, realpathSync, renameSync, writeFileSync } from "node:fs";
import { homedir, platform } from "node:os";
import { basename, delimiter, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createInterface } from "node:readline";
// ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for (const [k, v] of Object.entries(process.env)) if (k.startsWith("ROTAHQ_") && process.env[`ELLIPIX_${k.slice(7)}`] === undefined) process.env[`ELLIPIX_${k.slice(7)}`] = v;

// d9 (rota_shared/ortam.py holds the one list; tests/security/test_ortam.py holds this copy to it): a child process gets
// the system's own variables, and our non-secret settings when it is ours; never a key or token of this process
// (an API key reaching the claude CLI would move a subscription onto metered billing).
const ENV_SYSTEM = new Set(["ALL_PROXY", "FONTCONFIG_FILE", "FONTCONFIG_PATH", "LD_LIBRARY_PATH", "APPDATA", "CLAUDE_CODE_GIT_BASH_PATH", "CLAUDE_CONFIG_DIR", "COMMONPROGRAMFILES", "COMSPEC", "DBUS_SESSION_BUS_ADDRESS", "DISPLAY", "HOME", "HOMEDRIVE", "HOMEPATH", "HTTPS_PROXY", "HTTP_PROXY", "LANG", "LANGUAGE", "LOCALAPPDATA", "LOGNAME", "NODE_EXTRA_CA_CERTS", "NO_PROXY", "NUMBER_OF_PROCESSORS", "OS", "PATH", "PATHEXT", "PLAYWRIGHT_BROWSERS_PATH", "PROCESSOR_ARCHITECTURE", "PROGRAMDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432", "REQUESTS_CA_BUNDLE", "SHELL", "SSL_CERT_DIR", "SSL_CERT_FILE", "SYSTEMDRIVE", "SYSTEMROOT", "TEMP", "TERM", "TMP", "TMPDIR", "TZ", "USER", "USERNAME", "USERPROFILE", "VIRTUAL_ENV", "WAYLAND_DISPLAY", "WINDIR", "XAUTHORITY"]);
const ENV_PREFIX = ["LC_", "XDG_"], ENV_OWN = ["ROTA_", "ELLIPIX_", "ROTAHQ_", "RADAR_", "WONRA_"];
const ENV_SECRET = /KEY|TOKEN|SECRET|SIRR|SIFRE|PASS|CRED|COOKIE|AUTH|ANAHTAR(?!LAR)|PRIVATE|SESSION_ID/i;
const envOk = (k, own) => { const u = k.toUpperCase(); return ENV_SYSTEM.has(u) || ENV_PREFIX.some((p) => u.startsWith(p)) || (own && ENV_OWN.some((p) => u.startsWith(p)) && !ENV_SECRET.test(u)); };
const childEnv = (own = false, extra = {}) => ({ ...Object.fromEntries(Object.entries(process.env).filter(([k]) => envOk(k, own))), ...extra });

const VERSION = "0.1.0";
const DEFAULT_SERVER = "https://beta.getrotahq.com";
const DEFAULT_LOCAL = "http://127.0.0.1:7798";
const NAME = "rota";

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) { out._.push(a); continue; }
    const [k, v] = a.slice(2).split("=", 2);
    if (v !== undefined) out[k] = v;
    else if (argv[i + 1] && !argv[i + 1].startsWith("--") && ["server", "client", "local", "url", "token-env", "pack-only", "pack-with", "lang", "baglanti", "home"].includes(k)) out[k] = argv[++i];
    else out[k] = true;
  }
  return out;
}

const say = (...m) => process.stderr.write(m.join(" ") + "\n");  // stdout stays clean for the stdio bridge

function home() {
  return process.env.ELLIPIX_HOME || homedir();
}

function onPath(cmd) {
  const exts = platform() === "win32" ? (process.env.PATHEXT || ".EXE;.CMD;.BAT").split(";") : [""];
  for (const dir of (process.env.PATH || "").split(delimiter)) {
    if (!dir) continue;
    for (const e of exts) if (existsSync(join(dir, cmd + e.toLowerCase())) || existsSync(join(dir, cmd + e))) return join(dir, cmd + e);
  }
  return null;
}

const STAMP = new Date().toISOString().replace(/[:.]/g, "-");

// a copy of the file as it was, before our first change in this run (the person can always go back by hand)
function backup(path) {
  if (!existsSync(path)) return;
  const dest = join(home(), ".ellipix", "backup", STAMP, basename(path));
  if (existsSync(dest)) return;
  mkdirSync(dirname(dest), { recursive: true });
  copyFileSync(path, dest);
}

function writeAtomic(path, text) {
  mkdirSync(dirname(path), { recursive: true });
  backup(path);
  const tmp = path + ".ellipix-tmp";
  writeFileSync(tmp, text, { encoding: "utf8", mode: 0o600 });
  renameSync(tmp, path);
}

function readJson(path) {
  if (!existsSync(path)) return {};
  const raw = readFileSync(path, "utf8");
  try { return raw.trim() ? JSON.parse(raw) : {}; } catch { throw new Error(`${path} is not valid JSON; fix it by hand first (nothing was changed).`); }
}

// ---------------------------------------------------------------- client configuration writers
// Claude Code's own command, never a shell: claude.exe (native install), or for an npm install its cli.js run with this
// node (npm's claude.cmd does not start with shell:false, and a .cmd would put our arguments through cmd.exe).
export function claudeCli() {
  const exe = onPath("claude");
  if (exe && !/\.(cmd|bat)$/i.test(exe)) return [exe, []];
  const js = exe && join(dirname(exe), "node_modules", "@anthropic-ai", "claude-code", "cli.js");
  return js && existsSync(js) ? [process.execPath, [js]] : null;
}

const claudeRun = (cli, args) => spawnSync(cli[0], [...cli[1], ...args], { stdio: ["ignore", "ignore", "pipe"], shell: false, timeout: 60000, env: childEnv() });

// Is a Claude Code process running? (Tur 2a hand-over: with no command to write through, an open Claude Code rewrites
// ~/.claude.json itself and our edit could be lost, so we write nothing then.) ELLIPIX_TEST_CLAUDE_OPEN pins it in tests.
export function claudeOpen() {
  const pin = process.env.ELLIPIX_TEST_CLAUDE_OPEN;
  if (pin === "1" || pin === "0") return pin === "1";
  const r = platform() === "win32"
    ? spawnSync("tasklist", ["/FI", "IMAGENAME eq claude.exe", "/NH"], { encoding: "utf8", shell: false, timeout: 10000, env: childEnv() })
    : spawnSync("pgrep", ["-x", "claude"], { encoding: "utf8", shell: false, timeout: 10000, env: childEnv() });
  return platform() === "win32" ? /claude\.exe/i.test(r.stdout || "") : r.status === 0;
}
export const CLAUDE_OPEN = "CLAUDE_OPEN";

function claudeCode(entry) {
  const cli = claudeCli();
  if (cli) {
    // Claude Code rewrites ~/.claude.json itself while it runs: its own command is the only safe writer (§d.2)
    const json = entry.url
      ? { type: "http", url: entry.url, ...(entry.token ? { headers: { Authorization: `Bearer ${entry.token}` } } : {}) }
      : { type: "stdio", command: entry.command, args: entry.args, env: entry.env || {} };
    claudeRun(cli, ["mcp", "remove", "--scope", "user", NAME]);  // an older entry of ours (absent: harmless)
    const r = claudeRun(cli, ["mcp", "add-json", "--scope", "user", NAME, JSON.stringify(json)]);
    if (r.status === 0) return { client: "claude_code", how: "claude mcp add-json" };
  }
  // Fallback (no Claude Code command on this computer): user configuration file, only the mcpServers.rota key,
  // and only while Claude Code is closed (§d.2): open, it would write the file over us.
  if (claudeOpen()) throw new Error(`${CLAUDE_OPEN}: Claude Code is open and its command was not found, so nothing was written. Close Claude Code, then connect again.`);
  const path = join(home(), ".claude.json");
  const cfg = readJson(path);
  cfg.mcpServers = cfg.mcpServers || {};
  cfg.mcpServers[NAME] = entry.url
    ? { type: "http", url: entry.url, ...(entry.token ? { headers: { Authorization: `Bearer ${entry.token}` } } : {}) }
    : { type: "stdio", command: entry.command, args: entry.args, env: entry.env };
  writeAtomic(path, JSON.stringify(cfg, null, 2) + "\n");
  return { client: "claude_code", how: path };
}

function tomlString(s) {
  return '"' + String(s).replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '"';
}

function codex(entry, opts) {
  const path = join(home(), ".codex", "config.toml");
  const old = existsSync(path) ? readFileSync(path, "utf8") : "";
  // drop an older [mcp_servers.rota] block (and its sub-tables), keep everything else as it was
  const kept = [];
  let skip = false;
  for (const line of old.split(/\r?\n/)) {
    const h = line.match(/^\s*\[([^\]]+)\]\s*$/);
    if (h) skip = h[1] === `mcp_servers.${NAME}` || h[1].startsWith(`mcp_servers.${NAME}.`);
    if (!skip) kept.push(line);
  }
  let block;
  if (entry.url && !opts["codex-stdio"]) {
    block = [`[mcp_servers.${NAME}]`, `url = ${tomlString(entry.url)}`];
    if (entry.token) block.push(`http_headers = { Authorization = ${tomlString("Bearer " + entry.token)} }`);
  } else {
    const cmd = entry.url ? { command: "npx", args: ["-y", "ellipix", "mcp", "--remote"], env: { ROTA_MCP_URL: entry.url, ROTA_TOKEN: entry.token || "" } } : entry;
    block = [`[mcp_servers.${NAME}]`, `command = ${tomlString(cmd.command)}`, `args = [${cmd.args.map(tomlString).join(", ")}]`];
    block.push(`env = { ${Object.entries(cmd.env || {}).map(([k, v]) => `${k} = ${tomlString(v)}`).join(", ")} }`);
  }
  block.push("startup_timeout_sec = 20");  // default 10 s (learn.chatgpt.com/docs/extend/mcp): a cold desk start needs more
  const text = (kept.join("\n").replace(/\s+$/, "") + "\n\n" + block.join("\n") + "\n").replace(/^\n+/, "");
  writeAtomic(path, text);
  return { client: "codex", how: path };
}

function cursor(entry) {
  const path = join(home(), ".cursor", "mcp.json");
  const cfg = readJson(path);
  cfg.mcpServers = cfg.mcpServers || {};
  cfg.mcpServers[NAME] = entry.url
    ? { url: entry.url, ...(entry.token ? { headers: { Authorization: `Bearer ${entry.token}` } } : {}) }
    : { command: entry.command, args: entry.args, env: entry.env };
  writeAtomic(path, JSON.stringify(cfg, null, 2) + "\n");
  return { client: "cursor", how: path };
}

// Claude Desktop reads stdio servers only: our own stdio bridge (ellipix mcp --remote) points at the HTTP address.
function claudeDesktopPath() {
  const own = process.env.ELLIPIX_HOME;  // tests: everything under the given home
  if (platform() === "win32") return join(own ? join(home(), "AppData", "Roaming") : process.env.APPDATA || join(home(), "AppData", "Roaming"), "Claude", "claude_desktop_config.json");
  if (platform() === "darwin") return join(home(), "Library", "Application Support", "Claude", "claude_desktop_config.json");
  return join(own ? join(home(), ".config") : process.env.XDG_CONFIG_HOME || join(home(), ".config"), "Claude", "claude_desktop_config.json");
}

function desktopEntry(entry) {
  return entry.url
    ? { command: process.execPath, args: [fileURLToPath(import.meta.url), "mcp", "--remote"], env: { ROTA_MCP_URL: entry.url, ...(entry.token ? { ROTA_TOKEN: entry.token } : {}) } }
    : { command: entry.command, args: entry.args, env: entry.env };
}

function claudeDesktop(entry) {
  const path = claudeDesktopPath();
  const cfg = readJson(path);
  cfg.mcpServers = cfg.mcpServers || {};
  cfg.mcpServers[NAME] = desktopEntry(entry);
  writeAtomic(path, JSON.stringify(cfg, null, 2) + "\n");
  return { client: "claude_desktop", how: path };
}

// Gemini CLI: ~/.gemini/settings.json mcpServers (httpUrl = streamable HTTP). OpenCode: ~/.config/opencode/opencode.json
// "mcp" (remote = url, local = command array). Same rule as the others: only our entry changes, a backup is kept (#327).
const geminiPath = () => join(home(), ".gemini", "settings.json");
const opencodePath = () => join(home(), ".config", "opencode", "opencode.json");
const auth = (entry) => (entry.token ? { headers: { Authorization: `Bearer ${entry.token}` } } : {});

function gemini(entry) {
  const path = geminiPath();
  const cfg = readJson(path);
  cfg.mcpServers = cfg.mcpServers || {};
  cfg.mcpServers[NAME] = entry.url ? { httpUrl: entry.url, ...auth(entry) } : { command: entry.command, args: entry.args, env: entry.env };
  writeAtomic(path, JSON.stringify(cfg, null, 2) + "\n");
  return { client: "gemini", how: path };
}

function opencode(entry) {
  const path = opencodePath();
  const cfg = readJson(path);
  cfg.mcp = cfg.mcp || {};
  cfg.mcp[NAME] = entry.url
    ? { type: "remote", url: entry.url, enabled: true, ...auth(entry) }
    : { type: "local", command: [entry.command, ...(entry.args || [])], environment: entry.env || {}, enabled: true };
  writeAtomic(path, JSON.stringify(cfg, null, 2) + "\n");
  return { client: "opencode", how: path };
}

const WRITERS = { claude: claudeCode, "claude-desktop": claudeDesktop, codex, cursor, gemini, opencode };
const LABEL = { claude: "Claude Code", "claude-desktop": "Claude Desktop", codex: "Codex", cursor: "Cursor", gemini: "Gemini CLI", opencode: "OpenCode" };

// where each client keeps our entry (Claude Code: `claude mcp add --scope user` writes ~/.claude.json too)
function configPath(c) {
  return { claude: join(home(), ".claude.json"), "claude-desktop": claudeDesktopPath(), codex: join(home(), ".codex", "config.toml"), cursor: join(home(), ".cursor", "mcp.json"), gemini: geminiPath(), opencode: opencodePath() }[c];
}

function connected(c) {
  const p = configPath(c);
  if (!existsSync(p)) return false;
  if (c === "codex") return readFileSync(p, "utf8").split(/\r?\n/).some((l) => l.trim() === `[mcp_servers.${NAME}]`);
  try { const cfg = readJson(p); return Boolean(c === "opencode" ? cfg.mcp?.[NAME] : cfg.mcpServers?.[NAME]); } catch { return false; }
}

// Our entry as text (to find its connection id); "" when there is none or the file does not parse.
function entryText(c) {
  const p = configPath(c);
  try {
    if (c === "codex") {
      const block = []; let inside = false;
      for (const line of readFileSync(p, "utf8").split(/\r?\n/)) {
        const h = line.match(/^\s*\[([^\]]+)\]\s*$/);
        if (h) inside = h[1] === `mcp_servers.${NAME}` || h[1].startsWith(`mcp_servers.${NAME}.`);
        if (inside) block.push(line);
      }
      return block.join("\n");
    }
    const cfg = readJson(p), e = (c === "opencode" ? cfg.mcp : cfg.mcpServers)?.[NAME];
    return e ? JSON.stringify(e) : "";
  } catch { return ""; }
}

// Tur 2a: a good entry is the launcher with a connection whose key is still here. Anything else (Tur 1's key in the
// file, an old address) is "eski": one "Repair" writes the launcher entry.
const entryId = (c) => (entryText(c).match(/"--baglanti"\s*,\s*"(bag_[a-z]+_[0-9a-f]{6})"/) || [])[1] || "";
const launcherOk = (c, ph) => Boolean(ph && entryId(c) && existsSync(keyFile(ph, entryId(c))));

// Removes only our entry; everything else in the file stays byte-for-byte as it was parsed. A backup is kept.
// Tur 2a: the connection's key goes first (to the archive), so its access ends even if a file cannot be changed.
export function disconnect(c, ph = "") {
  const p = configPath(c);
  const revoked = ph && entryId(c) ? revokeConnection(ph, entryId(c)) : false;
  const cli = c === "claude" && connected(c) ? claudeCli() : null;
  if (cli) claudeRun(cli, ["mcp", "remove", "--scope", "user", NAME]);  // Claude Code's own command first (§d.2)
  if (!connected(c)) return { client: c, removed: Boolean(cli) || revoked, revoked, how: p };
  // no command and Claude Code open: its access already ended with the key; the file edit waits until it is closed
  if (c === "claude" && !cli && claudeOpen()) return { client: c, removed: false, revoked, open: true, how: p };
  if (c === "codex") {
    const kept = [];
    let skip = false;
    for (const line of readFileSync(p, "utf8").split(/\r?\n/)) {
      const h = line.match(/^\s*\[([^\]]+)\]\s*$/);
      if (h) skip = h[1] === `mcp_servers.${NAME}` || h[1].startsWith(`mcp_servers.${NAME}.`);
      if (!skip) kept.push(line);
    }
    writeAtomic(p, kept.join("\n").replace(/\s+$/, "") + "\n");
  } else {
    const cfg = readJson(p);
    delete (c === "opencode" ? cfg.mcp : cfg.mcpServers)[NAME];
    writeAtomic(p, JSON.stringify(cfg, null, 2) + "\n");
  }
  return { client: c, removed: true, revoked, how: p };
}

// ---------------------------------------------------------------- per-connection keys + local launcher (Tur 2a)
// Ellipix's per-user folder, found the way the desk finds it (apps/desk/yerel/runtime.py platform_home).
// The old RotaHQ folder until the desk's one-time move to the new name (runtime.py move_home).
const homeAt = (name) => (platform() === "win32" ? join(process.env.LOCALAPPDATA || join(homedir(), "AppData", "Local"), name)
  : platform() === "darwin" ? join(homedir(), "Library", "Application Support", name)
    : join(process.env.XDG_DATA_HOME || join(homedir(), ".local", "share"), name.toLowerCase()));
export function platformHome() {
  if (process.env.ROTA_PLATFORM_HOME) return movedHome(process.env.ROTA_PLATFORM_HOME);
  const now = homeAt("Ellipix"), old = homeAt("RotaHQ");
  return !existsSync(now) && existsSync(old) ? old : now;
}
// An agent entry written before the move names the old folder: the note the move left there says where it went.
export function movedHome(h) {
  if (!h) return h;
  try { return String(JSON.parse(readFileSync(join(h, "TASINDI.json"), "utf8")).nereye || h); } catch { return h; }
}
// the launcher entry is written only where a desktop install is (the desk passes its folder, or --home)
const launcherHome = (opts) => movedHome(String(opts.home || process.env.ROTA_PLATFORM_HOME || ""));
const BAG_ID = /^bag_[a-z]+_[0-9a-f]{6}$/;
const keyFile = (ph, id) => join(ph, "anahtarlar", id);

// A connection of its own (BAGLANTI-MIMARISI §e.5): an id the desk sees as the actor, and a key only this user reads.
export function newConnection(ph, client) {
  const id = `bag_${client.replace(/[^a-z]/g, "")}_${randomBytes(3).toString("hex")}`;
  mkdirSync(join(ph, "anahtarlar"), { recursive: true });
  writeFileSync(keyFile(ph, id), randomBytes(32).toString("base64url"), { encoding: "utf8", mode: 0o600, flag: "wx" });
  return id;
}

// Undo: the key file moves to anahtarlar/iptal/ (never deleted); the MCP server refuses it from the next call on.
export function revokeConnection(ph, id) {
  if (!BAG_ID.test(id) || !existsSync(keyFile(ph, id))) return false;
  mkdirSync(join(ph, "anahtarlar", "iptal"), { recursive: true });
  renameSync(keyFile(ph, id), join(ph, "anahtarlar", "iptal", `${id}-${STAMP}`));
  return true;
}

function connectionFor(ph, c, create) {
  const id = entryId(c);
  if (id && existsSync(keyFile(ph, id))) return id;  // "Repair" keeps the same identity (its events stay its own)
  return create ? newConnection(ph, c) : `bag_${c.replace(/[^a-z]/g, "")}_……`;
}

// The entry every client gets (no key, no port): this node and this script, from <home>/bin when the desk put them there
function launcherEntry(ph, id) {
  const bin = join(ph, "bin");
  const node = join(bin, platform() === "win32" ? "node.exe" : "node");
  const script = join(bin, "ellipix.mjs");
  return {
    command: existsSync(node) ? node : process.execPath,
    args: [existsSync(script) ? script : fileURLToPath(import.meta.url), "mcp", "--local", "--baglanti", id, "--home", ph],
    env: {},
  };
}

function deskMcpUrl(ph) {
  try { return String(JSON.parse(readFileSync(join(ph, "masa-adresi.json"), "utf8")).mcp_url || ""); } catch { /* older desk */ }
  let cfg = {};
  try { cfg = JSON.parse(readFileSync(join(ph, "config.json"), "utf8")); } catch { /* defaults */ }
  const data = process.env.ROTA_DATA_DIR || cfg.data_dir || join(ph, "veri");
  // a desk from before the rename (still running through an update) writes rotahq-calisiyor.json
  for (const f of ["ellipix-calisiyor.json", "rotahq-calisiyor.json"]) {
    try { return String(JSON.parse(readFileSync(join(data, f), "utf8")).mcp_url || ""); } catch { /* the next name */ }
  }
  return "";
}

// karar #354 (K2): Ellipix never opens itself; the agent asks the person in these words
const CLOSED = "Ellipix kapalı, açar mısın? Açınca tekrar denerim. (Ellipix is closed, could you open it? I'll try again once it's open.)";
const REVOKED = "Bu bağlantı Ellipix'ten kaldırılmış ya da anahtarı eskimiş: Ellipix › Bağlantılar'da yeniden bağla (ya da Onar'a bas). "
  + "(This connection was removed from Ellipix or its key is old: connect it again, or press Repair, in Ellipix › Connections.)";

// What the launcher answers by itself: the handshake and the tool list from the bundled copy (rota-tools.json), so a
// client that starts before Ellipix never marks the server failed (Claude Code does not retry a stdio server, P14);
// a tool call says in one sentence what to do.
// MCP 2026-07-28 (stateless): no initialize, every request names its version in _meta and server/discover is a MUST.
// The launcher is dual-era: an `initialize` keeps the 2025 handshake, a request with the _meta version gets modern results.
const MODERN = "2026-07-28";
const VERSION_KEY = "io.modelcontextprotocol/protocolVersion";
const NAME_PARAM = { "tools/call": "name", "prompts/get": "name", "resources/read": "uri" };
const CAPS = { tools: { listChanged: false }, prompts: { listChanged: false }, resources: { subscribe: false, listChanged: false } };
const SKILLS_EXT = "io.modelcontextprotocol/skills";  // SEP-2640; capabilities.extensions exists from 2026-07-28 only
const modernOf = (msg) => msg.params?._meta?.[VERSION_KEY];

export function offline(msg, snap, why) {
  const v = modernOf(msg);
  if (v && v !== MODERN) return { jsonrpc: "2.0", id: msg.id, error: { code: -32022, message: "Unsupported protocol version", data: { supported: [MODERN], requested: v } } };
  const p = msg.method;
  // a modern result carries resultType and our identity; a list result also its cache hint (Claude Code < 2.1.302 needs them)
  const ok = (result, list = false) => ({ jsonrpc: "2.0", id: msg.id, result: v || p === "server/discover" ? { ...result, resultType: "complete", ...(list ? { ttlMs: 0, cacheScope: "private" } : {}), _meta: { "io.modelcontextprotocol/serverInfo": snap.serverInfo } } : result });
  if (p === "server/discover") return ok({ supportedVersions: [MODERN], capabilities: { ...CAPS, extensions: { [SKILLS_EXT]: {} } }, instructions: snap.instructions }, true);
  if (p === "initialize") return ok({ protocolVersion: msg.params?.protocolVersion || "2025-06-18", capabilities: CAPS, serverInfo: snap.serverInfo, instructions: snap.instructions });
  // the lazy first view when the desk lists that way (#386): the frequent tools + tools_find; every print stays known
  if (p === "tools/list") return ok({ tools: snap.first_view ? (snap.tools || []).filter((t) => snap.first_view.includes(t.name)) : snap.tools }, true);
  if (p === "prompts/list") return ok({ prompts: [] }, true);
  if (p === "resources/list") return ok({ resources: [] }, true);
  if (p === "resources/templates/list") return ok({ resourceTemplates: [] }, true);
  if (p === "ping") return ok({});
  // the free skills from the bundled copy (a mastery is the open desk's to list); their files come once Ellipix is open
  if (p === "skills/list") return ok({ skills: snap.skills || [] }, true);
  const skill = p === "skills/get" && (snap.skills || []).find((s) => s.uri === msg.params?.uri);
  if (skill) return ok({ skill });
  if (p === "skills/get") return { jsonrpc: "2.0", id: msg.id, error: { code: -32602, message: `Unknown skill: ${msg.params?.uri}` } };
  const text = why === "revoked" ? REVOKED : CLOSED;
  if (p === "tools/call") {
    const body = { ok: false, data: null, warnings: [], cost: { credits: 0, response_tokens: 0, judge: "none" }, next_step: null, error: { code: "PENDING", message: text, retryable: why !== "revoked" } };
    return ok({ content: [{ type: "text", text: JSON.stringify(body) }], structuredContent: body, isError: true });
  }
  return { jsonrpc: "2.0", id: msg.id, error: { code: -32000, message: text } };
}

// Streamable HTTP decides the era by these headers: without them the server answers a modern request the 2025 way.
export function modernHeaders(msg) {
  const v = modernOf(msg);
  if (!v) return {};
  const name = msg.params?.[NAME_PARAM[msg.method]];
  // the SDK's header form: plain printable ASCII as is, anything else in the =?base64?...?= sentinel
  const enc = (s) => (/^[\x20-\x7E]*$/.test(s) && s === s.trim() && !/^=\?base64\?.*\?=$/.test(s) ? s : `=?base64?${Buffer.from(s, "utf8").toString("base64")}?=`);
  return { "MCP-Protocol-Version": String(v), "Mcp-Method": String(msg.method), ...(typeof name === "string" ? { "Mcp-Name": enc(name) } : {}) };
}

async function relay(msg, ph, id, snap, probe = false) {
  let key = "";
  try { key = readFileSync(keyFile(ph, id), "utf8").trim(); } catch { /* revoked */ }
  if (!key) return offline(msg, snap, "revoked");
  const url = deskMcpUrl(ph);  // read at every call: a moved port never breaks the connection (P1)
  if (!url) return offline(msg, snap, "closed");
  let r;
  try {
    r = await fetch(`${url}/mcp`, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream", Authorization: `Bearer ${key}`, ...modernHeaders(msg), ...(probe ? { "X-Rota-Dene": "1" } : {}) }, body: JSON.stringify(msg), signal: AbortSignal.timeout(120000) });
  } catch { return offline(msg, snap, "closed"); }
  if (r.status === 401) return offline(msg, snap, "revoked");
  if (r.status === 202 || msg.id === undefined) return null;
  const text = await r.text();
  const payload = (r.headers.get("content-type") || "").includes("text/event-stream") ? text.split(/\n/).filter((l) => l.startsWith("data:")).map((l) => l.slice(5).trim()).find(Boolean) : text;
  try { return JSON.parse(payload); } catch { return offline(msg, snap, "closed"); }
}

// Tool quarantine (Tur 9, after Paperclip's MCP gate): the agent sees a tool only when its name, description and
// input schema are the ones this package shipped with (rota-tools.json) or ones the person approved in Ellipix
// (arac-onaylari.json in the platform folder). A new or changed tool waits in arac-bekleyen.json and a call to it
// is refused, so a changed description (a "rug pull") never reaches the agent unseen.
// DENETIM-25EKI-TUR9 #3: the approved list comes from the desk (MCP resource rota://arac/onayli, sealed there with
// the desk's vault key that no agent can read); no file in the platform folder opens a tool any more.
const canon = (v) => (Array.isArray(v) ? v.map(canon) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, canon(v[k])])) : v);
export function toolPrint(t) {  // key order is the sender's choice, so the print sorts keys first
  return createHash("sha256").update(JSON.stringify(canon([t?.name ?? "", t?.description ?? "", t?.inputSchema ?? {}]))).digest("hex").slice(0, 32);
}

async function approvedPrints(ph, snap, id, probe = false) {
  const ok = new Set((snap.tools || []).map(toolPrint));
  const read = { jsonrpc: "2.0", id: "rota-onayli", method: "resources/read", params: { uri: "rota://arac/onayli" } };
  try {
    const r = await relay(read, ph, id, snap, probe);
    for (const p of JSON.parse(r?.result?.contents?.[0]?.text || "{}").onayli || []) ok.add(String(p));
  } catch { /* desk not reachable: only the bundled tools */ }
  return ok;
}

export function quarantine(msg, reply, ph, snap, held, ok = new Set((snap.tools || []).map(toolPrint))) {
  if (msg.method === "tools/list" && Array.isArray(reply?.result?.tools)) {
    const keep = [], wait = [];
    for (const t of reply.result.tools) (ok.has(toolPrint(t)) ? keep : wait).push(t);
    held.clear();
    for (const t of wait) held.add(String(t.name));
    if (wait.length) {
      const pending = { tarih: new Date().toISOString(), araclar: wait.map((t) => ({ ad: String(t.name), iz: toolPrint(t), aciklama: String(t.description || "").slice(0, 2000), eski: String((snap.tools || []).find((o) => o.name === t.name)?.description ?? "").slice(0, 2000), sema: t.inputSchema || {} })) };
      try { writeFileSync(join(ph, "arac-bekleyen.json"), JSON.stringify(pending, null, 2)); } catch { /* read-only home: still withheld */ }
    }
    return { ...reply, result: { ...reply.result, tools: keep } };
  }
  if (msg.method === "tools/call" && held.has(String(msg.params?.name))) {
    const body = { ok: false, data: null, warnings: [], cost: { credits: 0 }, next_step: null, error: { code: "SCOPE_DENIED", message: "This tool is new or changed and waits for the person's approval in Ellipix › Connections.", retryable: false } };
    return { jsonrpc: "2.0", id: msg.id, result: { content: [{ type: "text", text: JSON.stringify(body) }], structuredContent: body, isError: true } };
  }
  return reply;
}

export async function launcher(opts) {
  const ph = movedHome(String(opts.home || platformHome())), id = String(opts.baglanti || "");
  if (!BAG_ID.test(id)) { say("ellipix mcp --local needs --baglanti bag_<agent>_<6 hex>"); process.exit(2); }
  const snap = JSON.parse(readFileSync(new URL("./rota-tools.json", import.meta.url), "utf8"));
  const rl = createInterface({ input: process.stdin });
  const held = new Set();
  let listed = false;
  for await (const line of rl) {
    if (!line.trim()) continue;
    let msg;
    try { msg = JSON.parse(line); } catch { continue; }
    // a call before any list to a tool this package does not know: learn what is held first (a known name is
    // safe: the agent never saw a changed description it did not list)
    if (msg.method === "tools/call" && !listed && !(snap.tools || []).some((t) => t.name === msg.params?.name)) {
      const list = { jsonrpc: "2.0", id: "rota-karantina", method: "tools/list", params: msg.params?._meta ? { _meta: msg.params._meta } : {} };
      quarantine(list, await relay(list, ph, id, snap, Boolean(opts.dene)), ph, snap, held, await approvedPrints(ph, snap, id, Boolean(opts.dene)));
      listed = true;
    }
    const blocked = msg.method === "tools/call" && held.has(String(msg.params?.name));
    const raw = blocked ? null : await relay(msg, ph, id, snap, Boolean(opts.dene));  // --dene: the desk's test
    const ok = msg.method === "tools/list" && raw?.result?.tools ? await approvedPrints(ph, snap, id, Boolean(opts.dene)) : undefined;
    const reply = quarantine(msg, raw, ph, snap, held, ok);
    if (msg.method === "tools/list" && raw?.result?.tools) listed = true;
    if (reply && msg.id !== undefined) process.stdout.write(JSON.stringify(reply) + "\n");
  }
}

function detectClients() {
  const h = home();
  const found = [];
  if (onPath("claude") || existsSync(join(h, ".claude.json")) || existsSync(join(h, ".claude"))) found.push("claude");
  if (onPath("codex") || existsSync(join(h, ".codex"))) found.push("codex");
  if (onPath("cursor") || existsSync(join(h, ".cursor"))) found.push("cursor");
  if (existsSync(dirname(claudeDesktopPath()))) found.push("claude-desktop");
  if (onPath("gemini") || existsSync(join(h, ".gemini"))) found.push("gemini");
  if (onPath("opencode") || existsSync(join(h, ".config", "opencode"))) found.push("opencode");
  return found;
}

// ---------------------------------------------------------------- device-code flow
async function postJson(url, body) {
  const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(body) });
  let j = {};
  try { j = await r.json(); } catch { /* empty body */ }
  return { status: r.status, body: j };
}

function openBrowser(url) {
  const cmd = platform() === "win32" ? ["cmd", ["/c", "start", "", url]] : platform() === "darwin" ? ["open", [url]] : ["xdg-open", [url]];
  try { spawn(cmd[0], cmd[1], { stdio: "ignore", detached: true, env: childEnv() }).unref(); } catch { /* the URL is printed anyway */ }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function deviceFlow(server, client, opts) {
  if (opts.local && localKey()) return { access_token: "", mcp_url: null };  // Tur 1: the desktop's own key, no sign-in
  const start = await postJson(`${server}/api/v2/cihaz-kodu`, { client, client_name: client, version: VERSION });
  if (start.status === 404 && opts.local) return { access_token: "", mcp_url: null };  // local server: tokenless = your local agent
  if (start.status !== 200 || !start.body.device_code) throw new Error(`Could not start sign-in at ${server} (${start.status}).`);
  const { device_code, user_code, verification_uri, interval = 3, expires_in = 600 } = start.body;
  const link = start.body.verification_uri_complete || `${verification_uri}${verification_uri.includes("?") ? "&" : "?"}code=${encodeURIComponent(user_code)}`;
  say("");
  say(`  Your code:  ${user_code}`);
  say(`  Approve it in the browser: ${link}`);
  say("");
  if (!opts["no-browser"]) openBrowser(link);
  const until = Date.now() + expires_in * 1000;
  let wait = Math.max(0.2, Number(opts["poll-seconds"] || interval));
  while (Date.now() < until) {
    await sleep(wait * 1000);
    const r = await postJson(`${server}/api/v2/cihaz-kodu/jeton`, { device_code });
    if (r.status === 200 && r.body.access_token) return r.body;
    if (r.status === 429 || r.body.error === "slow_down") { wait += opts["poll-seconds"] ? 0.2 : 5; continue; }  // RFC 8628: slow down by 5 s
    if (r.status === 428 || r.body.error === "authorization_pending") continue;
    if (r.status === 403) throw new Error("The sign-in was denied in the browser. Nothing was written.");
    if (r.status === 410 || r.body.error === "expired_token") throw new Error("The code expired. Run the command again.");
    throw new Error(`Sign-in failed (${r.status}). Nothing was written.`);
  }
  throw new Error("The code expired. Run the command again.");
}

// The local MCP server of the portable package answers Streamable HTTP at <local>/mcp: one tools/list proves it.
// Tur 1: the desktop install's local key (ROTA_LOCAL_TOKEN, set by the desk when it runs this script) rides along.
const localKey = () => process.env.ROTA_LOCAL_TOKEN || "";
async function localMcp(server) {
  try {
    const r = await fetch(`${server}/mcp`, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream", ...(localKey() ? { Authorization: `Bearer ${localKey()}` } : {}) }, body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/list" }) });
    const j = r.ok ? await r.json() : {};
    return Array.isArray(j.result?.tools) ? `${server}/mcp` : null;
  } catch { return null; }
}

// What each client's writer will change, shown before anything is written.
function describe(c, entry) {
  const shown = JSON.stringify(entry.url ? { url: entry.url, ...(entry.token ? { headers: { Authorization: "Bearer ***" } } : {}) } : { command: entry.command, args: entry.args, env: { ...entry.env, ...(entry.env?.ROTA_TOKEN ? { ROTA_TOKEN: "***" } : {}) } });
  if (c === "claude") return claudeCli() ? `claude mcp add-json --scope user ${NAME} ${shown}` : `${join(home(), ".claude.json")}: only mcpServers.${NAME} = ${shown}`;
  if (c === "codex") return `${join(home(), ".codex", "config.toml")}: only [mcp_servers.${NAME}] = ${shown}`;
  if (c === "claude-desktop") { const d = desktopEntry(entry); return `${claudeDesktopPath()}: only mcpServers.${NAME} = ${JSON.stringify({ ...d, env: { ...d.env, ...(d.env?.ROTA_TOKEN ? { ROTA_TOKEN: "***" } : {}) } })}`; }
  if (c === "gemini") return `${geminiPath()}: only mcpServers.${NAME} = ${shown.replace('"url"', '"httpUrl"')}`;
  if (c === "opencode") return `${opencodePath()}: only mcp.${NAME} = ${shown}`;
  return `${join(home(), ".cursor", "mcp.json")}: only mcpServers.${NAME} = ${shown}`;
}

export async function connect(opts) {
  const local = opts.local !== undefined;
  const server = String(local ? (opts.local === true ? DEFAULT_LOCAL : opts.local) : opts.server || process.env.ELLIPIX_SERVER || DEFAULT_SERVER).replace(/\/+$/, "");
  if (!/^https?:\/\//.test(server)) throw new Error("The server address must start with http:// or https://");
  if (!local && server.startsWith("http://") && !/^http:\/\/(127\.0\.0\.1|localhost)(:|$)/.test(server)) throw new Error("A remote server must use https://");
  const found = detectClients();
  const clients = opts.client && opts.client !== "auto" ? String(opts.client).split(",") : found.length ? found : ["claude"];
  for (const c of clients) if (!WRITERS[c]) throw new Error(`Unknown client ${c}: use claude, claude-desktop, codex, cursor, gemini or opencode.`);
  const grant = await deviceFlow(server, clients.join(","), opts);
  const http = grant.mcp_url || (local && !grant.access_token ? await localMcp(server) : null);
  const entry = http
    ? { url: http, token: grant.access_token || (local ? localKey() : "") }
    : { command: "rota-mcp", args: [], env: { ROTA_URL: server, ...(grant.access_token ? { ROTA_TOKEN: grant.access_token } : {}) } };
  // Tur 2a: on a desktop install every client gets the launcher with a connection of its own (no key in its file)
  const ph = local ? launcherHome(opts) : "";
  const entryFor = (c, create) => (ph ? launcherEntry(ph, connectionFor(ph, c, create)) : entry);
  if (opts["dry-run"]) {
    say(`Would configure: ${clients.join(", ")} (nothing written).`);
    await experiencePack(clients, { ...opts, "pack-dry-run": true });
    return [];
  }
  const tr = String(opts.lang || process.env.ELLIPIX_LANG || "en") === "tr";
  say("");
  say(tr ? "Ajan bağlantısı için yalnız şunlar yazılır:" : "Only this is written to connect your agent:");
  for (const c of clients) say(`  ${c}: ${describe(c, entryFor(c, false))}`);
  // E2: every client's entry and pack list (with any "installing over existing" warning) first, then one final yes
  const packShown = await experiencePack(clients, { ...opts, "pack-dry-run": true });
  say("");
  const question = packShown ? (tr ? "Hepsini yazayım ve kurayım mı? [e/H] " : "Write and install all of this? [y/N] ") : (tr ? "Yazayım mı? [e/H] " : "Write it? [y/N] ");
  const yes = Boolean(opts.yes) || (process.stdin.isTTY ? await ask(question) : false);
  if (process.stdin.isTTY && !yes) {
    say(tr ? "Hiçbir şey yazılmadı." : "Nothing was written.");
    return [];
  }
  if (clients.includes("claude") && !claudeCli() && claudeOpen()) {  // before any key is made: nothing at all changes
    throw new Error(`${CLAUDE_OPEN}: ${tr ? "Claude Code açık ve komutu bulunamadı, hiçbir şey yazılmadı. Claude Code'u kapat, sonra yeniden bağla." : "Claude Code is open and its command was not found, so nothing was written. Close Claude Code, then connect again."}`);
  }
  const done = clients.map((c) => WRITERS[c](entryFor(c, true), opts));
  for (const d of done) say(`  OK  ${d.client}: ${d.how}`);
  try {
    await experiencePack(clients, { ...opts, "pack-quiet": true, "pack-yes": yes });
  } catch (e) {  // all or nothing (Tur 2a step 4): the pack took itself back out; the entry and its key go too
    for (const c of clients) disconnect(c, ph);
    throw new Error(`${tr ? "Kurulum yarıda kaldı, yazılanlar geri alındı" : "Setup stopped halfway; what was written was taken back"}: ${e.message}`);
  }
  say("");
  say(tr ? "Bağlandı. Ajanını aç ve şunu yaz: \"session_info çağır\". Ajan açıksa bir kez kapatıp aç." : "Connected. Open your agent and say: \"call session_info\". Restart the client if it was already open.");
  return done;
}

// ---------------------------------------------------------------- experience pack (packages/deneyim, shipped as pack/)
// Shows the list (skills, sub-agents, hooks, AGENTS.md section, memory templates), writes only after a yes, undo with --uninstall-pack.
// --no-pack skips it; --pack-only mcp = "connection only" (owner / power user); --pack-with examples,semantic adds the extras.
// vscode, antigravity: skills only for now (their MCP entry is not written by connect yet; packages/deneyim/clients.json)
const PACK_CLIENT = { claude: "claude-code", codex: "codex", cursor: "cursor", opencode: "opencode", gemini: "gemini-cli", vscode: "vscode", antigravity: "antigravity" };

async function ask(question) {
  if (!process.stdin.isTTY) return false;
  const rl = createInterface({ input: process.stdin, output: process.stderr });
  const a = await new Promise((r) => rl.question(question, r));
  rl.close();
  return /^(y|yes|e|evet)$/i.test(a.trim());
}

// E2 (ECC's guided install, method only): every client's list is shown first, then ONE yes installs into all of them;
// "pack-yes" carries a yes connect already asked for, "pack-quiet" skips the list it already showed. A failure on one
// client takes the pack back out of the ones done before it (all or nothing) and names the command to try again.
// Returns the number of clients that have a pack list (0 = nothing to ask about).
export async function experiencePack(clients, opts) {
  if (opts["no-pack"]) return 0;
  let url = new URL("../pack/install.mjs", import.meta.url);  // npm build (prepack copies packages/deneyim)
  if (!existsSync(url)) url = new URL("../../deneyim/install.mjs", import.meta.url);  // repository, portable package
  if (!existsSync(url)) { say("(experience pack not bundled in this build)"); return 0; }
  const pack = await import(url.href);
  const lang = String(opts.lang || process.env.ELLIPIX_LANG || "en") === "tr" ? "tr" : "en";
  const sel = {
    only: opts["pack-only"] ? new Set(String(opts["pack-only"]).split(",")) : null,
    withSet: new Set(opts["pack-with"] ? String(opts["pack-with"]).split(",") : []),
  };
  const project = process.cwd();
  // Claude Desktop has no skills folder to write into (skills are added in its own app)
  const targets = clients.map((c) => PACK_CLIENT[c]).filter(Boolean);
  if (opts["uninstall-pack"]) {
    for (const client of targets) { const r = pack.uninstall(client, home()); say(r.undone.join("\n") || "nothing to undo"); }
    return 0;
  }
  if (!opts["pack-quiet"]) {
    for (const client of targets) {
      say("");
      say(lang === "tr" ? `Ellipix deneyim paketi (${client}) şunları kurar:` : `Ellipix experience pack (${client}) will set up:`);
      say(pack.render(pack.plan(client, home(), project, sel), lang));
      const over = pack.overlaps ? pack.overlaps(client, home()) : [];
      if (over.length) say((lang === "tr" ? "Üst üste kurma uyarısı:\n" : "Installing over something already there:\n") + pack.renderOverlaps(over, lang));
    }
  }
  if (opts["pack-dry-run"] || !targets.length) return targets.length;
  const undo = process.env.ELLIPIX_UNDO || "ellipix connect --uninstall-pack";  // the portable package names its .cmd
  const yes = "pack-yes" in opts ? Boolean(opts["pack-yes"]) : Boolean(opts.yes) || (await ask(lang === "tr" ? `Hepsini kurayım mı? Geri almak: ${undo}  [e/H] ` : `Install all of it? Undo any time: ${undo}  [y/N] `));
  if (!yes) { say(lang === "tr" ? "Paket kurulmadı; bağlantı hazır." : "Pack not installed; the connection is ready."); return targets.length; }
  const done = [];
  for (const client of targets) {
    try {
      pack.apply(client, home(), project, sel);
      done.push(client);
    } catch (e) {
      for (const d of done) pack.uninstall(d, home());
      const again = `ellipix pack --client ${clients.join(",")}`;
      throw new Error(lang === "tr" ? `${client} kurulurken durdum (${e.message}); önceki istemcilerdeki paket de geri alındı. Yeniden denemek için: ${again}` : `stopped at ${client} (${e.message}); the pack was taken back out of the clients before it too. Try again: ${again}`);
    }
  }
  say(lang === "tr" ? `Paket kuruldu: ${done.join(", ")}.` : `Pack installed: ${done.join(", ")}.`);
  return targets.length;
}

// E2 `ellipix repair`: put back the pack files that are gone (the receipt says what we wrote); the person's own changes
// stay. Shows the list, then one yes.
export async function repairPack(clients, opts) {
  const pack = await loadPack();
  if (!pack || !pack.repair) { say("(experience pack not bundled in this build)"); return []; }
  const tr = String(opts.lang || process.env.ELLIPIX_LANG || "en") === "tr";
  const targets = clients.map((c) => PACK_CLIENT[c]).filter(Boolean);
  const look = targets.map((client) => ({ client, ...pack.repair(client, home(), process.cwd(), { dryRun: true }) }));
  for (const r of look) {
    for (const p of r.repaired) say(`  ${r.client}: ${tr ? "onarılır" : "repair"} ${p}`);
    for (const p of r.kept) say(`  ${r.client}: ${tr ? "senin değişikliğin, dokunulmaz" : "changed by you, kept"} ${p}`);
  }
  const broken = look.filter((r) => r.repaired.length);
  if (!broken.length) { say(tr ? "Onarılacak bir şey yok." : "Nothing to repair."); return look; }
  if (!opts.yes && !(await ask(tr ? "Onarayım mı? [e/H] " : "Repair it? [y/N] "))) { say(tr ? "Hiçbir şey yazılmadı." : "Nothing was written."); return look; }
  return broken.map((r) => ({ client: r.client, ...pack.repair(r.client, home(), process.cwd()) }));
}

// ---------------------------------------------------------------- stdio bridge
export async function bridge(opts) {
  const url = opts.url || process.env.ROTA_MCP_URL;
  const token = process.env[opts["token-env"] || "ROTA_TOKEN"] || "";
  if (!url || !/^https?:\/\//.test(url)) { say("ellipix mcp --remote needs ROTA_MCP_URL (https://.../mcp)."); process.exit(2); }
  const rl = createInterface({ input: process.stdin });
  for await (const line of rl) {
    if (!line.trim()) continue;
    let msg;
    try { msg = JSON.parse(line); } catch { continue; }
    try {
      const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream", ...modernHeaders(msg), ...(token ? { Authorization: `Bearer ${token}` } : {}) }, body: JSON.stringify(msg) });
      if (r.status === 202 || msg.id === undefined) continue;
      const text = await r.text();
      const ct = r.headers.get("content-type") || "";
      const payloads = ct.includes("text/event-stream") ? text.split(/\n/).filter((l) => l.startsWith("data:")).map((l) => l.slice(5).trim()) : [text];
      for (const p of payloads) if (p) process.stdout.write(p.replace(/\n/g, " ") + "\n");
    } catch (e) {
      if (msg.id !== undefined) process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: msg.id, error: { code: -32000, message: `Ellipix not reachable: ${e.message}` } }) + "\n");
    }
  }
}

async function loadPack() {
  let url = new URL("../pack/install.mjs", import.meta.url);
  if (!existsSync(url)) url = new URL("../../deneyim/install.mjs", import.meta.url);
  return existsSync(url) ? import(url.href) : null;
}

// For the desk ("Connect your agent"): every client, whether it is on this computer, whether it is connected, exactly what
// connecting would write, and the bundled skills it could add. Reads only; writes nothing.
export async function agents(opts) {
  const local = String(opts.local === true || !opts.local ? DEFAULT_LOCAL : opts.local).replace(/\/+$/, "");
  const entry = { url: `${local}/mcp`, token: localKey() };
  const ph = launcherHome(opts);
  const found = detectClients();
  const pack = await loadPack();
  return Object.keys(WRITERS).map((c) => {
    const pc = PACK_CLIENT[c];
    const skills = pack && pc ? pack.plan(pc, home(), process.cwd(), { only: new Set(["skill"]) }).filter((a) => a.kind === "skill" && !a.status.startsWith("skip:optional")) : [];
    const shown = ph ? launcherEntry(ph, connectionFor(ph, c, false)) : entry;
    return { id: c, ad: LABEL[c], kurulu: found.includes(c), bagli: connected(c), eski: Boolean(ph) && connected(c) && !launcherOk(c, ph), baglanti: entryId(c), dosya: configPath(c), yazilacak: describe(c, shown),
      beceriler: skills.map((a) => ({ id: a.id, tr: a.tr, en: a.en, durum: a.status, hedef: a.target })) };
  });
}

// Tur 2b: the Claude Code plugin folder for locked / background runs (`claude --plugin-dir <dir>`), built from the same
// skills beside <home>/bin with Claude Code's own connection; an older folder is archived, never overwritten.
export async function claudePluginDir(opts) {
  const ph = movedHome(String(opts.home || platformHome())), id = connectionFor(ph, "claude", false);
  if (!BAG_ID.test(id)) throw new Error("Connect Claude Code first (ellipix connect --client claude).");
  const pack = await loadPack();
  if (!pack || !pack.claudePlugin) throw new Error("experience pack not bundled in this build");
  const out = join(ph, "eklenti", "ellipix");
  if (existsSync(out)) { mkdirSync(join(ph, "eklenti", "arsiv"), { recursive: true }); renameSync(out, join(ph, "eklenti", "arsiv", `ellipix-${STAMP}`)); }
  return pack.claudePlugin(out, launcherEntry(ph, id));
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const cmd = opts._[0];
  if (opts.version) { process.stdout.write(VERSION + "\n"); return; }
  if (cmd === "connect" && opts["uninstall-pack"]) return void (await experiencePack(opts.client && opts.client !== "auto" ? String(opts.client).split(",") : detectClients(), opts));
  if (cmd === "connect") return void (await connect(opts));
  if (cmd === "repair") return void (await repairPack(opts.client && opts.client !== "auto" ? String(opts.client).split(",") : detectClients(), opts));
  // Tur 2a step 8: the desk's first assignment writes the pack's project part (AGENTS.md section ...) in the work folder (cwd)
  if (cmd === "pack" && opts.client) return void (await experiencePack(String(opts.client).split(","), opts));
  if (cmd === "mcp" && opts.remote) return bridge(opts);
  if (cmd === "mcp" && opts.local) return launcher(opts);
  if (cmd === "agents") { process.stdout.write(JSON.stringify(await agents(opts)) + "\n"); return; }
  if (cmd === "free-models") { const { freeModels } = await import("./free-models.mjs"); process.stdout.write(JSON.stringify(await freeModels(opts)) + "\n"); return; }
  if (cmd === "claude-plugin") { process.stdout.write(JSON.stringify(await claudePluginDir(opts)) + "\n"); return; }
  if (cmd === "disconnect") {
    const pack = opts.skills ? await loadPack() : null;
    const out = String(opts.client || "").split(",").filter(Boolean).map((c) => {
      if (!WRITERS[c]) throw new Error(`Unknown client ${c}`);
      const r = disconnect(c, launcherHome(opts));
      if (pack && PACK_CLIENT[c]) r.skills = pack.uninstall(PACK_CLIENT[c], home()).undone;
      return r;
    });
    process.stdout.write(JSON.stringify(out) + "\n");
    return;
  }
  say("ellipix connect [--local [URL]] [--server URL] [--client auto|claude|claude-desktop|codex|cursor|gemini|opencode] [--no-browser] [--dry-run]");
  say("               [--no-pack | --pack-only mcp | --pack-with examples,semantic | --yes | --uninstall-pack] [--lang tr|en]");
  say("ellipix mcp --remote   (stdio bridge; reads ROTA_MCP_URL and ROTA_TOKEN)");
  say("ellipix mcp --local --baglanti <id> [--home DIR]   (the desktop install's launcher: no key or port in the agent's file)");
  say("ellipix agents [--local URL]   (JSON: agent apps on this computer and what connecting would write)");
  say("ellipix free-models status | setup [--no-browser] | discover   (your own free-model gateway on this computer)");
  say("ellipix disconnect --client <ids> [--skills]   (removes only our entry, keeps a backup; --skills takes the pack back out)");
  say("ellipix repair [--client <ids>] [--yes]   (puts back the pack files that are gone; your own changes stay)");
  process.exitCode = cmd ? 2 : 0;
}

// run as a command under either name (ellipix, or rotahq from before the rename; npm links both to this file);
// rotahq.mjs beside it is the bridge for agent entries written before the rename and calls run()
export const run = () => main().catch((e) => { say("ellipix: " + e.message); process.exit(1); });
const isMain = (() => { try { return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url)); } catch { return false; } })();
if (isMain) run();
