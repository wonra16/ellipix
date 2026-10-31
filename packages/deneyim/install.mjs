#!/usr/bin/env node
// Ellipix experience pack installer (Node >= 18, standard library only; runs wherever the Ellipix connect command runs).
// Shows what would be set up in the user's agent, writes nothing without --yes, undoes its own changes.
//
//   node install.mjs plan      --client <a client in clients.json> [--home DIR] [--project DIR] [--only k1,k2] [--with examples,semantic,<mastery pack>] [--no-plugin] [--lang tr|en] [--json]
//   node install.mjs apply     ... --yes          (without --yes it is a dry run)
//   node install.mjs uninstall --client X [--home DIR] --yes
//   node install.mjs status    --client X [--home DIR] [--json]
//   node install.mjs repair    --client X [--home DIR] [--project DIR] --yes   (puts back what we wrote and is gone)
//   node install.mjs doctor    [--client X] [--home DIR] [--lang tr|en] [--json]   (which skill is where, does it match the lock)
//   node install.mjs lock      [--check]
//
// Rules: never overwrite a file it did not write; never delete (undo moves its own files to ~/.ellipix/archive/);
// a personal skill with the same job ("equivalent") wins; files the user changed are kept; the MCP entry is written by connect.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, cpSync, existsSync, lstatSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from "node:fs";
import { homedir, platform } from "node:os";
import { basename, delimiter, dirname, isAbsolute, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
// ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for (const [k, v] of Object.entries(process.env)) if (k.startsWith("ROTAHQ_") && process.env[`ELLIPIX_${k.slice(7)}`] === undefined) process.env[`ELLIPIX_${k.slice(7)}`] = v;

export const PACK = dirname(fileURLToPath(import.meta.url));
// clients.json: the one list of clients, their skill folders (checked against each vendor's docs, see `source`) and
// plugin gate. Claude Desktop takes skills only as a ZIP in its own app: no folder, so it is not in the list.
export const CLIENT_INFO = JSON.parse(readFileSync(join(PACK, "clients.json"), "utf8")).clients;
export const CLIENTS = Object.keys(CLIENT_INFO);
// K8: a client whose config folder the person moved (CLAUDE_CONFIG_DIR, CODEX_HOME, OPENCODE_CONFIG_DIR) reads its
// skills from <that folder>/skills; only for the real home, like the claude CLI below (a test or another --home never
// follows the variable out of its folder)
export const CONFIG_ENV = { "claude-code": "CLAUDE_CONFIG_DIR", codex: "CODEX_HOME", opencode: "OPENCODE_CONFIG_DIR" };
export function skillsRoot(home, client) {
  const moved = process.env[CONFIG_ENV[client]];
  return moved && resolve(home) === resolve(homedir()) ? join(moved, "skills") : join(home, CLIENT_INFO[client].skills);
}
const skillDirs = (home, client) => [skillsRoot(home, client), ...CLIENT_INFO[client].also_seen.map((d) => join(home, d))];
// Claude Code plugin gate (karar #373): a local marketplace under ~/.ellipix that the claude CLI registers; the folder
// copy stays as the fallback when the CLI is missing or refuses.
const MARKET = "ellipix-local";
const claudeMarket = (home) => join(rota(home), "plugins", "claude");
const AGENT_DIR = ".claude/agents";
export const START = "<!-- ellipix:start -->";
export const END = "<!-- ellipix:end -->";
const HOOK_SCRIPT = "ellipix_hook.mjs";
// The names an install from before the rename (RotaHQ -> Ellipix) wrote: its receipt in ~/.rotahq is taken out on the
// next apply (upgrade below), uninstall cleans it too, and the hook and section it wrote are recognised everywhere.
const LEGACY = { dot: ".rotahq", hook: "rotahq_hook.mjs", start: "<!-- rotahq:start -->", end: "<!-- rotahq:end -->" };
const ourHook = (command) => [HOOK_SCRIPT, LEGACY.hook].some((s) => String(command || "").includes(s));
const WRITES = new Set(["new", "add", "update"]);

const read = (p) => readFileSync(p, "utf8");
const write = (p, t) => { mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, t, "utf8"); };
// a skill folder whose SKILL.md is gone hashes to "": broken, never the person's edit
const sha = (p) => { const f = statSync(p).isDirectory() ? join(p, "SKILL.md") : p; return existsSync(f) ? createHash("sha256").update(readFileSync(f)).digest("hex") : ""; };
const src = (item) => join(PACK, item.source);  // a mastery door lives in kapilar/; its method stays on the server (#415)
const json = (p) => (existsSync(p) && read(p).trim() ? JSON.parse(read(p)) : {});
const stamp = () => new Date().toISOString().replace(/[-:]/g, "").replace("T", "-").slice(0, 15);

export function manifest() { return JSON.parse(read(join(PACK, "manifest.json"))); }
const rota = (home) => join(home, ".ellipix");
const legacyRota = (home) => join(home, LEGACY.dot);
// the person card's one place (karar #352): the desk passes <data>/hafiza; without the Ellipix app ~/.ellipix/memory,
// or ~/.rotahq/memory where an install from before the rename keeps it (the person's data: never moved)
const memoryDir = (home) => process.env.ELLIPIX_MEMORY_DIR
  || (existsSync(join(rota(home), "memory")) || !existsSync(join(legacyRota(home), "memory")) ? join(rota(home), "memory") : join(legacyRota(home), "memory"));
const receiptPath = (home, client, root = rota(home)) => join(root, `receipt-${client}.json`);
const legacyReceipt = (home, client) => (existsSync(receiptPath(home, client, legacyRota(home))) ? receiptPath(home, client, legacyRota(home)) : "");
export function loadReceipt(home, client, root = rota(home)) {
  const p = receiptPath(home, client, root);
  return existsSync(p) ? JSON.parse(read(p)) : { version: 1, client, created: [], edited: [] };
}
// what is installed now: the receipt under the new name, or the one an install from before the rename left
const currentReceipt = (home, client) => (existsSync(receiptPath(home, client)) || !legacyReceipt(home, client) ? loadReceipt(home, client) : loadReceipt(home, client, legacyRota(home)));
const hasReceipt = (r) => Boolean(r.created.length || r.edited.length || r.plugin);

// d9 (rota_shared/ortam.py holds the one list; tests/security/test_ortam.py holds this copy to it): a child process gets
// the system's own variables, and our non-secret settings when it is ours; never a key or token of this process
// (an API key reaching the claude CLI would move a subscription onto metered billing).
const ENV_SYSTEM = new Set(["ALL_PROXY", "FONTCONFIG_FILE", "FONTCONFIG_PATH", "LD_LIBRARY_PATH", "APPDATA", "CLAUDE_CODE_GIT_BASH_PATH", "CLAUDE_CONFIG_DIR", "COMMONPROGRAMFILES", "COMSPEC", "DBUS_SESSION_BUS_ADDRESS", "DISPLAY", "HOME", "HOMEDRIVE", "HOMEPATH", "HTTPS_PROXY", "HTTP_PROXY", "LANG", "LANGUAGE", "LOCALAPPDATA", "LOGNAME", "NODE_EXTRA_CA_CERTS", "NO_PROXY", "NUMBER_OF_PROCESSORS", "OS", "PATH", "PATHEXT", "PLAYWRIGHT_BROWSERS_PATH", "PROCESSOR_ARCHITECTURE", "PROGRAMDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432", "REQUESTS_CA_BUNDLE", "SHELL", "SSL_CERT_DIR", "SSL_CERT_FILE", "SYSTEMDRIVE", "SYSTEMROOT", "TEMP", "TERM", "TMP", "TMPDIR", "TZ", "USER", "USERNAME", "USERPROFILE", "VIRTUAL_ENV", "WAYLAND_DISPLAY", "WINDIR", "XAUTHORITY"]);
const ENV_PREFIX = ["LC_", "XDG_"], ENV_OWN = ["ROTA_", "ELLIPIX_", "ROTAHQ_", "RADAR_", "WONRA_"];
const ENV_SECRET = /KEY|TOKEN|SECRET|SIRR|SIFRE|PASS|CRED|COOKIE|AUTH|ANAHTAR(?!LAR)|PRIVATE|SESSION_ID/i;
const envOk = (k, own) => { const u = k.toUpperCase(); return ENV_SYSTEM.has(u) || ENV_PREFIX.some((p) => u.startsWith(p)) || (own && ENV_OWN.some((p) => u.startsWith(p)) && !ENV_SECRET.test(u)); };
// d9 (after ohmygame's coding-agents.md): a skill is copied without its symbolic links, so a link inside a skill
// folder (to ~/.ssh, a .env, another drive) never carries a file into an agent's folder or a published plugin.
export const noLink = (s) => !lstatSync(s).isSymbolicLink();
const childEnv = (own = false, extra = {}) => ({ ...Object.fromEntries(Object.entries(process.env).filter(([k]) => envOk(k, own))), ...extra });

// The claude CLI, only for the real home: a test or any other --home never reaches the person's ~/.claude through it.
// ELLIPIX_CLAUDE_BIN overrides ("" = off; a .mjs path is a test double run with this node).
function claudeBin(home) {
  if (process.env.ELLIPIX_CLAUDE_BIN !== undefined) return process.env.ELLIPIX_CLAUDE_BIN;
  if (resolve(home) !== resolve(homedir())) return "";
  const names = platform() === "win32" ? ["claude.exe", "claude.cmd"] : ["claude"];
  for (const d of (process.env.PATH || "").split(delimiter)) for (const n of names) if (d && existsSync(join(d, n))) return join(d, n);
  return "";
}
function runClaude(bin, args) {
  const js = /\.m?js$/i.test(bin), cmd = js ? process.execPath : bin, argv = js ? [bin, ...args] : args;
  const shell = /\.cmd$/i.test(cmd);  // npm's claude.cmd needs a shell on Windows; every argument is quoted
  const r = spawnSync(shell ? `"${cmd}"` : cmd, shell ? argv.map((a) => `"${a}"`) : argv, { encoding: "utf8", timeout: 120000, shell, env: childEnv() });
  return r.status === 0;
}

// Tur 2a §d.1: on a desktop install the hook (and the node that runs it) is in <platform home>/bin, where the desk
// copies it: no update moves or locks it. Elsewhere (npx) the pack keeps its own copy under ~/.ellipix/hooks.
const binDir = () => (process.env.ROTA_PLATFORM_HOME ? join(process.env.ROTA_PLATFORM_HOME, "bin") : "");
const inBin = (name) => { const b = binDir(); return b && existsSync(join(b, name)) ? join(b, name) : ""; };
const hookScript = (home) => inBin(HOOK_SCRIPT) || join(rota(home), "hooks", HOOK_SCRIPT);
export function hookCommand(home, mode) {
  const node = inBin(platform() === "win32" ? "node.exe" : "node") || process.execPath;
  return `"${node.replace(/\\/g, "/")}" "${hookScript(home).replace(/\\/g, "/")}" ${mode}`;
}

function sectionBlock() { return `${START}\n${read(join(PACK, "instructions", "AGENTS.section.md")).trim()}\n${END}\n`; }

function hasHook(settings, command) {
  return Object.values(settings.hooks || {}).some((groups) => groups.some((g) => (g.hooks || []).some((h) => h.command === command)));
}

// A file we wrote before: update it when the pack changed and the user did not; keep it when the user changed it.
function fileStatus(target, src, receipt) {
  if (!existsSync(target)) return "new";
  const ours = receipt.created.find((e) => e.path === target);
  if (!ours) return "skip:exists";
  const now = sha(target);
  if (now === "") return "update";
  if (now !== ours.sha256) return "skip:changed";
  return now === sha(src) ? "skip:same" : "update";
}

export function plan(client, home, project, { only = null, withSet = new Set(), usePlugin = true } = {}) {
  if (!CLIENTS.includes(client)) throw new Error(`unknown client ${client}; use one of ${CLIENTS.join(", ")}`);
  const receipt = loadReceipt(home, client);
  const settingsFile = join(home, ".claude", "settings.json");
  const settings = json(settingsFile);
  const viaPlugin = client === "claude-code" && usePlugin !== false && Boolean(receipt.plugin || claudeBin(home));
  const out = [];
  for (const item of manifest().items) {
    if (!item.clients.includes(client)) continue;
    const { kind } = item;
    const act = { id: item.id, kind, tr: item.tr, en: item.en };
    if (item.optional && !withSet.has(item.optional)) { out.push({ ...act, status: `skip:optional:${item.optional}`, target: "" }); continue; }
    if (only && !only.has(kind)) { out.push({ ...act, status: "skip:not-selected", target: "" }); continue; }
    if (item.source && !existsSync(src(item))) { out.push({ ...act, status: "skip:not-bundled", target: "" }); continue; }
    if (kind === "mcp") out.push({ ...act, status: "connect", target: `MCP config of ${client}` });
    else if (kind === "section") {
      const target = join(project, "AGENTS.md");
      const text = existsSync(target) ? read(target) : null;
      out.push({ ...act, status: text === null ? "new" : text.includes(START) ? "update" : "add", target });
    } else if (kind === "line") {
      const target = join(project, "CLAUDE.md");
      const text = existsSync(target) ? read(target) : null;
      const has = text !== null && text.split(/\r?\n/).some((l) => l.trim() === item.line);
      out.push({ ...act, status: text === null ? "new" : has ? "skip:exists" : "add", target, line: item.line });
    } else if (kind === "file" || kind === "tool" || kind === "doc") {
      const target = kind === "file" ? join(project, item.target.replace("{project}/", "")) : join(rota(home), item.dest || "tools", basename(item.source));
      out.push({ ...act, status: fileStatus(target, join(PACK, item.source), receipt), target, source: item.source });
    } else if (kind === "skill") {
      const name = basename(item.source);
      const target = join(skillsRoot(home, client), name);
      const seen = skillDirs(home, client);
      const twin = (item.equivalent || []).find((e) => seen.some((d) => existsSync(join(d, e))));
      const elsewhere = !existsSync(target) && seen.slice(1).some((d) => existsSync(join(d, name)));
      // a skill copied into the folder earlier stays there; the plugin takes only skills not installed yet
      const plugged = viaPlugin && !twin && !elsewhere && !existsSync(target);
      const status = twin ? `skip:equivalent:${twin}` : elsewhere ? "skip:seen-elsewhere" : plugged ? "plugin" : fileStatus(target, src(item), receipt);
      out.push({ ...act, status, target: plugged ? join(claudeMarket(home), "ellipix", "skills", name) : target, source: item.source, folder: target });
    } else if (kind === "agent") {
      // with the plugin the sub-agents travel inside it (agents/), like the skills; a copy in ~/.claude/agents stays
      const folder = join(home, AGENT_DIR, `ellipix-${basename(item.source)}`);
      const plugged = viaPlugin && !existsSync(folder);
      const target = plugged ? join(claudeMarket(home), "ellipix", "agents", basename(folder)) : folder;
      out.push({ ...act, status: plugged ? "plugin" : fileStatus(folder, src(item), receipt), target, source: item.source, folder });
    } else if (kind === "hook") {
      const command = hookCommand(home, item.mode);
      out.push({ ...act, status: hasHook(settings, command) ? "skip:exists" : "new", target: settingsFile, event: item.event, matcher: item.matcher, command });
    } else if (kind === "memory") {
      for (const f of readdirSync(join(PACK, item.source)).filter((n) => n.endsWith(".md")).sort()) {
        const target = join(memoryDir(home), f);
        // memory is the user's data: never updated, only created when missing
        out.push({ ...act, id: `memory-${f.replace(/\.md$/, "").toLowerCase()}`, status: existsSync(target) ? "skip:exists" : "new", target, source: `${item.source}/${f}` });
      }
    }
  }
  return out;
}

// Upgrade from before the rename: the old install (rotahq@rotahq-local plugin, rotahq-* sub-agents, rotahq-workspace,
// the rotahq_hook.mjs hooks, the rotahq section markers) is taken out by its own receipt, so nothing loads twice. Files of
// the old folder that something else may point at (tools/, memory/, docs: the person's status line, their notes) stay
// where they are and pass to the new receipt, so uninstall still finds them.
// Owner 29 Oct (0.3.5 lost his sub-agents): the old install comes out only AFTER the new one is written, and an old
// sub-agent the new install did not put back stays where it is (passed to the new receipt, listed as kept).
const PART_OF = { "AGENTS.md": "section", "CLAUDE.md": "line", "settings.json": "hooks" };
function upgradeStart(client, home) {
  const old = legacyReceipt(home, client);
  if (!old || existsSync(receiptPath(home, client))) return null;
  const all = JSON.parse(read(old)), root = legacyRota(home);
  // our parts of the person's own files (AGENTS.md section, CLAUDE.md line, settings.json hooks) come out first: the
  // new install writes them again under the new names, and undoing them later would take the new ones out too
  const part = (e) => Boolean(e.kind || PART_OF[basename(e.path)]);
  write(old, JSON.stringify({ ...all, created: all.created.filter(part), edited: all.edited.filter(part), plugin: undefined }, null, 2) + "\n");
  undoReceipt(client, home, root, {});
  const r = { ...all, created: all.created.filter((e) => !part(e)), edited: all.edited.filter((e) => !part(e)) };
  write(old, JSON.stringify(r, null, 2) + "\n");
  const stays = (e) => under(e.path, root) && !under(e.path, join(root, "hooks"));
  const kept = r.created.filter(stays);
  if (kept.length) write(receiptPath(home, client), JSON.stringify({ version: 1, client, created: kept, edited: [] }, null, 2) + "\n");
  return { old, r, root, stays, kept: kept.map((e) => e.path) };
}
const agentBase = (p) => basename(p).replace(/^(ellipix|rotahq)-/, "").replace(/\.md$/, "");
function upgradeFinish(client, home, up, receipt, actions) {
  const back = new Set(actions.filter((a) => a.kind === "agent" && existsSync(a.target)).map((a) => agentBase(a.target)));
  const oldAgents = up.r.created.filter((e) => under(e.path, join(home, AGENT_DIR)) && existsSync(e.path));
  const keep = oldAgents.filter((e) => !back.has(agentBase(e.path)));
  const out = new Set([...keep.map((e) => e.path)]);
  write(up.old, JSON.stringify({ ...up.r, created: up.r.created.filter((e) => !up.stays(e) && !out.has(e.path)) }, null, 2) + "\n");
  const done = undoReceipt(client, home, up.root, {});
  receipt.created.push(...keep);
  if (keep.length) receipt.kept_old = [...(receipt.kept_old || []), ...keep.map((e) => e.path)];
  return { upgraded: true, undone: done.undone, kept: [...up.kept, ...out], kept_agents: [...out] };
}
export function upgrade(client, home) {  // the old install out with nothing new written (repair's dry path keeps using apply)
  const up = upgradeStart(client, home);
  if (!up) return { upgraded: false, undone: [], kept: [] };
  return upgradeFinish(client, home, up, loadReceipt(home, client), []);
}
const under = (p, dir) => { const rel = relative(resolve(dir), resolve(p)); return rel !== "" && !rel.startsWith("..") && !isAbsolute(rel); };

// All or nothing: when a write fails halfway, what this run wrote is taken back out and the error stands; an old
// install being upgraded is left exactly as it was.
export function apply(client, home, project, opts = {}) {
  const up = upgradeStart(client, home);
  const receipt = loadReceipt(home, client);
  let res;
  try {
    res = applyAll(client, home, project, opts, receipt);
  } catch (e) {
    if (up) receipt.created = receipt.created.filter((x) => !up.kept.includes(x.path));  // the old folder's files stay
    if (hasReceipt(receipt)) write(receiptPath(home, client), JSON.stringify(receipt, null, 2) + "\n");
    if (up) undoReceipt(client, home, rota(home), {}); else uninstall(client, home);
    throw e;
  }
  if (!up) return res;
  const upgraded = upgradeFinish(client, home, up, receipt, res.actions);
  write(receiptPath(home, client), JSON.stringify(receipt, null, 2) + "\n");
  return { ...res, upgrade: upgraded };
}

function applyAll(client, home, project, opts, receipt) {
  // opts.pick (repair): only the rows it keeps are written; the rest stand as "skip:repair"
  const actions = plan(client, home, project, opts).map((a) => (opts.pick && !opts.pick(a) ? { ...a, status: "skip:repair" } : a));
  const when = stamp();
  const created = (p) => {
    receipt.created = receipt.created.filter((e) => e.path !== p);
    receipt.created.push({ path: p, sha256: sha(p) });
  };
  const edited = (p, kind) => {
    if (receipt.edited.some((e) => e.path === p && e.kind === kind)) return;
    const backup = join(rota(home), "backup", when, basename(p));
    mkdirSync(dirname(backup), { recursive: true });
    copyFileSync(p, backup);
    receipt.edited.push({ path: p, kind, backup });
  };

  // a skill another agent reading this folder installed: this agent uses it too, so it is on this receipt as well
  // (undoReceipt takes it out only with the last one)
  for (const a of actions) {
    if (a.kind === "skill" && a.status === "skip:exists" && sharers(client, home, rota(home)).some((c) => inReceipt(home, c, rota(home), a.target))) created(a.target);
  }

  const plugged = actions.filter((a) => a.status === "plugin");
  if (plugged.length && !claudePluginInstall(home, plugged, receipt)) {
    for (const a of plugged) Object.assign(a, { target: a.folder, status: fileStatus(a.folder, src(a), receipt), fallback: "folder" });
  }

  const hooks = actions.filter((a) => a.kind === "hook" && a.status === "new");
  const script = hookScript(home);
  const scriptSrc = join(PACK, "hooks", HOOK_SCRIPT);
  const anyHook = actions.some((a) => a.kind === "hook" && !/^skip:(not|opt|repair)/.test(a.status));
  const own = script === join(rota(home), "hooks", HOOK_SCRIPT);  // the desk's bin copy is the desk's, not the receipt's
  if (own && anyHook && ["new", "update"].includes(fileStatus(script, scriptSrc, receipt))) { write(script, read(scriptSrc)); created(script); }
  if (hooks.length) {
    const file = hooks[0].target;
    const isNew = !existsSync(file);
    if (!isNew) edited(file, "hooks");
    const settings = json(file);
    settings.hooks = settings.hooks || {};
    for (const a of hooks) {
      const group = { ...(a.matcher ? { matcher: a.matcher } : {}), hooks: [{ type: "command", command: a.command }] };
      (settings.hooks[a.event] = settings.hooks[a.event] || []).push(group);
    }
    write(file, JSON.stringify(settings, null, 2) + "\n");
    if (isNew) created(file);
  }

  for (const a of actions) {
    if (!WRITES.has(a.status) || a.kind === "hook" || a.kind === "mcp") continue;
    const t = a.target;
    if (a.kind === "section") {
      if (a.status === "new") { write(t, sectionBlock()); created(t); continue; }
      edited(t, "section");
      let text = read(t);
      if (a.status === "update") {
        const [head, rest] = [text.slice(0, text.indexOf(START)), text.slice(text.indexOf(START))];
        text = head + sectionBlock() + rest.slice(rest.indexOf(END) + END.length).replace(/^\r?\n/, "");
      } else text = text.replace(/\n+$/, "") + "\n\n" + sectionBlock();
      write(t, text);
    } else if (a.kind === "line") {
      if (a.status === "new") { write(t, a.line + "\n"); created(t); }
      else { edited(t, "line"); write(t, read(t).replace(/\n+$/, "") + "\n" + a.line + "\n"); }
    } else if (a.kind === "skill") {
      mkdirSync(dirname(t), { recursive: true });
      cpSync(src(a), t, { recursive: true, force: true, filter: noLink });
      created(t);
    } else {
      write(t, read(join(PACK, a.source)));
      created(t);
    }
    if (process.env.ELLIPIX_TEST_FAIL_AFTER === a.id) throw new Error(`test: stopped after ${a.id}`);  // the halfway test
  }
  if (hasReceipt(receipt)) write(receiptPath(home, client), JSON.stringify(receipt, null, 2) + "\n");
  return { actions, receipt: receiptPath(home, client) };
}

// The whole marketplace folder is ours and is rebuilt from the chosen skills on every apply (the old one is archived);
// a local marketplace is read in place, so the rebuild is the update. The CLI registers it once.
function claudePluginInstall(home, acts, receipt) {
  const market = claudeMarket(home);
  const archiveMarket = () => {
    if (!existsSync(market)) return;
    const a = join(rota(home), "archive", stamp());
    mkdirSync(a, { recursive: true });
    renameSync(market, join(a, `${String(readdirSync(a).length).padStart(3, "0")}-claude-plugin`));
  };
  archiveMarket();
  for (const a of acts) { mkdirSync(dirname(a.target), { recursive: true }); cpSync(src(a), a.target, { recursive: true, filter: noLink }); }
  write(join(market, "ellipix", ".claude-plugin", "plugin.json"), JSON.stringify({ name: "ellipix", version: `${manifest().version}.0.0`, description: DESC, author: { name: "Ellipix" } }, null, 2) + "\n");
  write(join(market, ".claude-plugin", "marketplace.json"), JSON.stringify({ name: MARKET, owner: { name: "Ellipix" }, plugins: [{ name: "ellipix", source: "./ellipix", description: DESC }] }, null, 2) + "\n");
  const skills = acts.map((a) => a.id);  // which skills (and sub-agents) the market holds, so repair rebuilds the same set
  if (receipt.plugin) { receipt.plugin.skills = skills; return true; }
  const bin = claudeBin(home);
  const added = Boolean(bin) && runClaude(bin, ["plugin", "marketplace", "add", market]);
  if (added && runClaude(bin, ["plugin", "install", `ellipix@${MARKET}`])) { receipt.plugin = { id: `ellipix@${MARKET}`, market, skills }; return true; }
  if (added) runClaude(bin, ["plugin", "marketplace", "remove", MARKET]);
  archiveMarket();
  return false;
}

// skills.lock.json: name, sha256 over every file of each skill folder, pack version and the tool contract version it was
// written for (CRLF counted as LF: a Windows checkout gives the same hash). `install.mjs lock` writes it,
// `install.mjs lock --check` fails when a skill changed without a new lock.
function treeSha(dir) {
  const h = createHash("sha256");
  const walk = (d, rel) => { for (const n of readdirSync(d).sort()) { const p = join(d, n), r = rel ? `${rel}/${n}` : n; if (lstatSync(p).isSymbolicLink()) continue; if (statSync(p).isDirectory()) walk(p, r); else h.update(r + "\0").update(read(p).replace(/\r\n/g, "\n")).update("\0"); } };
  walk(dir, "");
  return h.digest("hex");
}
// Lock v2 (Tur 2 §5.6): per skill {name, version, sha256, source, commit, license, trust, tier}, read from the skill's
// own front matter (Agent Skills: `license`, and `metadata` as text-to-text pairs only). `commit` is the release commit
// (ELLIPIX_COMMIT, set by a release build); it is not compared by --check, or every commit would change the lock.
export function skillMeta(dir) {
  const head = read(join(dir, "SKILL.md")).replace(/\r\n/g, "\n").split("---\n")[1] || "";
  const top = {}, metadata = {};
  let inMeta = false;
  for (const l of head.split("\n")) {
    const m = l.match(/^(\s*)([\w-]+):\s*(.*)$/);
    if (!m) continue;
    const v = m[3].replace(/^"(.*)"$/, "$1");
    if (m[1]) { if (inMeta) metadata[m[2]] = v; } else { inMeta = m[2] === "metadata"; top[m[2]] = v; }
  }
  return { ...top, metadata };
}
export function lock() {
  const contract = join(PACK, "..", "shared", "src", "rota_shared", "contract.py");
  const cv = existsSync(contract) ? (read(contract).match(/CONTRACT_VERSION = "([^"]+)"/) || [])[1] : undefined;
  const skills = manifest().items.filter((i) => i.kind === "skill" && existsSync(src(i))).map((i) => {
    const fm = skillMeta(src(i)), m = fm.metadata;
    return { name: basename(i.source), version: m["rota-version"] || "", sha256: treeSha(src(i)), source: i.source,
      commit: process.env.ELLIPIX_COMMIT || "", license: fm.license || "", trust: m["rota-trust"] || "", tier: m["rota-tier"] || "" };
  });
  const chars = manifest().items.filter((i) => i.kind === "skill" && existsSync(src(i))).reduce((n, i) => n + descChars(src(i)), 0);
  return { version: 2, pack_version: manifest().version, contract_version: cv || "", description_chars: chars, skills: skills.sort((a, b) => a.name.localeCompare(b.name)) };
}
// Codex lists skills within 8,000 characters of descriptions (Tur 2 §5.1); every skill we ship, examples and mastery
// packs included, must fit with room left for the person's own skills.
export const DESC_BUDGET = 8000;
// shortcut: a folded multi-line YAML description counts as its first line; ours are one line (test_skill_frontmatter)
const descChars = (dir) => (skillMeta(dir).description || "").length;
// A changed skill must carry a new metadata.rota-version: the same version never means two different contents.
export function lockProblems(old, now) {
  const before = Object.fromEntries((old.skills || []).map((s) => [s.name, s]));
  const out = now.skills.filter((s) => before[s.name]?.version && before[s.name].version === s.version && before[s.name].sha256 !== s.sha256)
    .map((s) => `${s.name} changed but metadata.rota-version is still ${s.version}: raise it`);
  if (now.description_chars > DESC_BUDGET) out.push(`skill descriptions total ${now.description_chars} characters, over the ${DESC_BUDGET} budget: shorten them`);
  return out;
}
const sameLock = (a, b) => JSON.stringify({ ...a, skills: a.skills.map((s) => ({ ...s, commit: "" })) }) === JSON.stringify({ ...b, skills: (b.skills || []).map((s) => ({ ...s, commit: "" })) });

// Agent Plugins v1.0.0 (agent-plugins.org/specification): plugin.json +
// skills/<name>/SKILL.md + mcp.json, built at connect time from this pack's own skills (no second copy in the repo).
// `server` is the person's stdio launcher entry ({command, args}); it holds a connection id, never a key.
const PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/";
const DESC = "Work inside your Ellipix workspace: projects, plans, work items and Radar.";
function pluginSkills(out) {
  if (existsSync(out)) throw new Error(`${out} already exists: undo it first`);
  const skills = manifest().items.filter((i) => i.kind === "skill" && !i.optional && i.source.startsWith("skills/"));
  for (const i of skills) cpSync(join(PACK, i.source), join(out, "skills", basename(i.source)), { recursive: true, filter: noLink });
  return { out, skills: skills.map((i) => basename(i.source)) };
}
export function agentPlugin(out, server) {
  const made = pluginSkills(out);
  write(join(out, "plugin.json"), JSON.stringify({ $schema: PLUGIN_SCHEMA + "plugin.schema.json", name: "ellipix", version: `${manifest().version}.0.0`, description: DESC }, null, 2) + "\n");
  write(join(out, "mcp.json"), JSON.stringify({ $schema: PLUGIN_SCHEMA + "mcp.schema.json",
    mcpServers: { rota: { type: "stdio", command: server.command, args: server.args || [] } } }, null, 2) + "\n");
  return made;
}
// Claude Code plugin (code.claude.com/docs/en/plugins-reference): .claude-plugin/plugin.json (only `name` required,
// kebab-case) + skills/ + .mcp.json at the root. For locked or background runs with `claude --plugin-dir <out>`
// (--add-dir does not load skills); it lives beside <Ellipix>/bin, never in the person's ~/.claude.
export function claudePlugin(out, server) {
  const made = pluginSkills(out);
  write(join(out, ".claude-plugin", "plugin.json"), JSON.stringify({ name: "ellipix", version: `${manifest().version}.0.0`, description: DESC, author: { name: "Ellipix" } }, null, 2) + "\n");
  write(join(out, ".mcp.json"), JSON.stringify({ mcpServers: { rota: { command: server.command, args: server.args || [] } } }, null, 2) + "\n");
  return made;
}

function stripSection(text) {
  for (const [start, end] of [[START, END], [LEGACY.start, LEGACY.end]]) {
    const i = text.indexOf(start);
    if (i < 0) continue;
    const j = text.indexOf(end, i);
    const head = text.slice(0, i);
    const tail = j < 0 ? "" : text.slice(j + end.length);
    if (!(head + tail).trim()) return "";
    text = (head.replace(/\n+$/, "") + "\n" + tail.replace(/^\n+/, "")).replace(/^\n+|\n+$/g, "") + "\n";
  }
  return text;
}

function stripHooks(settings) {
  const hooks = settings.hooks || {};
  for (const ev of Object.keys(hooks)) {
    const groups = hooks[ev]
      .map((g) => ({ ...g, hooks: (g.hooks || []).filter((h) => !ourHook(h.command)) }))
      .filter((g) => g.hooks.length);
    if (groups.length) hooks[ev] = groups; else delete hooks[ev];
  }
  if ("hooks" in settings && !Object.keys(hooks).length) delete settings.hooks;
  return settings;
}

// Takes out the install under the new name and one from before the rename (its own receipt in ~/.rotahq) alike.
export function uninstall(client, home, { dryRun = false } = {}) {
  const now = undoReceipt(client, home, rota(home), { dryRun });
  if (!legacyReceipt(home, client)) return now;
  const old = undoReceipt(client, home, legacyRota(home), { dryRun });
  return { ...now, undone: [...now.undone, ...old.undone] };
}

const sharers = (client, home, root) => Object.keys(CLIENT_INFO).filter((c) => c !== client && skillsRoot(home, c) === skillsRoot(home, client) && existsSync(receiptPath(home, c, root)));
const inReceipt = (home, client, root, p) => loadReceipt(home, client, root).created.some((e) => e.path === p);

function undoReceipt(client, home, root, { dryRun = false }) {
  const receipt = loadReceipt(home, client, root);
  const archive = join(root, "archive", stamp());
  const done = [];
  const line = manifest().items.find((i) => i.kind === "line")?.line || "";
  const move = (p) => {
    mkdirSync(archive, { recursive: true });
    renameSync(p, join(archive, `${String(readdirSync(archive).length).padStart(3, "0")}-${basename(p)}`));
  };

  for (const e of [...receipt.edited, ...receipt.created]) {
    const p = e.path;
    if (!existsSync(p) || done.some((d) => d.endsWith(p))) continue;
    const kind = e.kind || PART_OF[basename(p)];
    if (sharers(client, home, root).some((c) => inReceipt(home, c, root, p))) {
      done.push(`kept (another agent uses it): ${p}`);
      continue;
    }
    done.push(`${kind || "file"}: ${p}`);
    if (dryRun) continue;
    let text;
    if (kind === "section") text = stripSection(read(p));
    else if (kind === "line") text = read(p).split(/(?<=\n)/).filter((l) => l.trim() !== line).join("");
    else if (kind === "hooks") { const s = stripHooks(json(p)); text = Object.keys(s).length ? JSON.stringify(s, null, 2) + "\n" : ""; }
    else {
      if (e.sha256 && sha(p) !== e.sha256) done[done.length - 1] = `kept (changed by you): ${p}`;
      else move(p);
      continue;
    }
    if (text) write(p, text); else move(p);
  }
  if (receipt.plugin) {
    const bin = claudeBin(home), market = String(receipt.plugin.id).split("@")[1] || MARKET;  // rotahq-local before the rename
    done.push(bin ? `plugin: ${receipt.plugin.id}` : `plugin: ${receipt.plugin.id} (remove it in Claude Code: claude plugin marketplace remove ${market})`);
    if (!dryRun) {
      if (bin) runClaude(bin, ["plugin", "marketplace", "remove", market]);
      if (existsSync(receipt.plugin.market)) move(receipt.plugin.market);
    }
  }
  if (!dryRun && existsSync(receiptPath(home, client, root))) move(receiptPath(home, client, root));
  return { undone: done, archive, dry_run: dryRun };
}

// E2 `repair` (ECC install-lifecycle's repair, method only): put back what the receipt says we wrote and is now gone or
// broken; a file the person changed stays theirs ("kept"). Nothing new is added: only paths in the receipt (and the
// Claude Code plugin's own skill set) are written. A failure keeps what was repaired; it never takes the pack out.
export function repair(client, home, project, { dryRun = false, usePlugin = true } = {}) {
  const old = !existsSync(receiptPath(home, client)) && legacyReceipt(home, client);
  if (old) {  // an install from before the rename: repairing it is writing it under the new names (with its own choices)
    if (dryRun) return { state: "broken", repaired: [old], kept: [], dry_run: true };
    const r = JSON.parse(read(old));
    const had = new Set([...r.created.map((e) => basename(e.path)), ...(r.plugin?.skills || []).map((s) => s.replace(/^skill-/, ""))]);
    const withSet = new Set(manifest().items.filter((i) => i.optional && i.source && had.has(basename(i.source))).map((i) => i.optional));
    apply(client, home, project, { withSet, usePlugin });
    return { state: "repaired", repaired: [old], kept: [], dry_run: false };
  }
  const receipt = loadReceipt(home, client);
  if (!hasReceipt(receipt)) return { state: "not-installed", repaired: [], kept: [], dry_run: dryRun };
  const ours = new Set([...receipt.created, ...receipt.edited].map((e) => e.path));
  // an optional set (examples, semantic, a mastery pack) counts only when one of its files is in the receipt
  const optOf = Object.fromEntries(manifest().items.filter((i) => i.optional).map((i) => [i.id, i.optional]));
  const every = plan(client, home, project, { withSet: new Set(Object.values(optOf)), usePlugin });
  const chosen = every.filter((a) => optOf[a.id] && a.kind !== "hook" && (ours.has(a.target) || receipt.plugin?.skills?.includes(a.id)));
  const opts = { withSet: new Set(chosen.map((a) => optOf[a.id])), usePlugin };
  const all = plan(client, home, project, opts);
  const optional = new Set(Object.keys(optOf));
  const inMarket = (a) => (receipt.plugin?.skills ? receipt.plugin.skills.includes(a.id) : !optional.has(a.id));
  const plug = receipt.plugin ? all.filter((a) => a.status === "plugin" && inMarket(a)) : [];
  const plugBroken = plug.some((a) => !existsSync(a.kind === "agent" ? a.target : join(a.target, "SKILL.md")));
  // gone (new/add) or broken (a skill folder without its SKILL.md); a newer pack version is apply's job, not repair's
  const gone = (a) => ["new", "add"].includes(a.status) || (a.status === "update" && existsSync(a.target) && sha(a.target) === "");
  // a file of the person's own that we only added a part to (AGENTS.md, CLAUDE.md, settings.json): when our part is
  // gone they took it out, so it stays out and is listed as kept (wave 2 audit: repair re-added the AGENTS.md block)
  const theirs = new Set(receipt.edited.map((e) => e.path));
  const pick = (a) => (gone(a) && ours.has(a.target) && !theirs.has(a.target)) || (plugBroken && plug.includes(a));
  const todo = all.filter(pick);
  const kept = [...new Set([
    ...receipt.created.filter((e) => existsSync(e.path) && !["", e.sha256].includes(sha(e.path)) && !e.path.startsWith(memoryDir(home))).map((e) => e.path),
    ...all.filter((a) => gone(a) && theirs.has(a.target)).map((a) => a.target),
  ])];
  const out = { state: "repaired", repaired: todo.map((a) => a.target), kept, dry_run: dryRun };
  if (dryRun || !todo.length) return { ...out, state: todo.length ? "broken" : "ok" };
  try {
    applyAll(client, home, project, { ...opts, pick }, receipt);
  } finally {
    write(receiptPath(home, client), JSON.stringify(receipt, null, 2) + "\n");
  }
  return out;
}

// E2 "installing over existing" (ECC's inventory before any change, method only): what is already on this computer
// that would make the agent load the same skill twice or run two packs' hooks on one event. Reads only.
const OTHER_PACKS = /^(ecc|everything-claude-code)@/i;
export function overlaps(client, home) {
  if (!CLIENT_INFO[client]) throw new Error(`unknown client ${client}; use one of ${CLIENTS.join(", ")}`);
  const out = [];
  const dirs = skillDirs(home, client);
  if (client === "claude-code") dirs.push(join(claudeMarket(home), "ellipix", "skills"));
  const items = manifest().items.filter((i) => i.clients.includes(client));
  for (const name of new Set(items.filter((i) => i.kind === "skill").map((i) => basename(i.source)))) {
    const at = dirs.filter((d) => existsSync(join(d, name, "SKILL.md"))).map((d) => join(d, name));
    if (at.length > 1) out.push({ kind: "twice", name, paths: at });
  }
  if (client !== "claude-code") return out;
  let reg = {};
  try { reg = json(join(home, ".claude", "plugins", "installed_plugins.json")); } catch { reg = {}; }
  for (const id of Object.keys(reg.plugins || reg)) if (OTHER_PACKS.test(id)) out.push({ kind: "other-pack", name: id });
  let hooks = {};
  try { hooks = json(join(home, ".claude", "settings.json")).hooks || {}; } catch { hooks = {}; }
  for (const ev of new Set(items.filter((i) => i.kind === "hook").map((i) => i.event))) {
    const theirs = (hooks[ev] || []).flatMap((g) => g.hooks || []).filter((h) => !ourHook(h.command)).length;
    if (theirs) out.push({ kind: "shared-event", name: ev, count: theirs });
  }
  return out;
}
const OVERLAP = {
  en: { twice: (o) => `${o.name} is in ${o.paths.length} places the agent reads: it loads twice (${o.paths.join(", ")})`,
    "other-pack": (o) => `another pack is installed (${o.name}): its hooks and skills run beside ours; use one pack per agent`,
    "shared-event": (o) => `${o.count} hook(s) of another tool already run on ${o.name}: ours will run beside them` },
  tr: { twice: (o) => `${o.name} ajanın okuduğu ${o.paths.length} yerde var: iki kez yüklenir (${o.paths.join(", ")})`,
    "other-pack": (o) => `başka bir paket kurulu (${o.name}): kancaları ve becerileri bizimkilerle yan yana çalışır; ajan başına bir paket kullan`,
    "shared-event": (o) => `${o.name} anında başka bir aracın ${o.count} kancası zaten çalışıyor: bizimkiler onların yanında çalışır` },
};
export function renderOverlaps(rows, lang) {
  const w = OVERLAP[lang === "tr" ? "tr" : "en"];
  return rows.map((o) => `  [!] ${w[o.kind](o)}`).join("\n");
}

// installed | partial | not-installed, for `ellipix doctor` (one line, no network)
export function status(client, home) {
  const r = currentReceipt(home, client);
  if (!hasReceipt(r)) return { state: "not-installed", missing: [], changed: [] };
  const missing = [...r.created, ...r.edited, ...(r.plugin ? [{ path: r.plugin.market }] : [])].filter((e) => !existsSync(e.path)).map((e) => e.path);
  const changed = r.created.filter((e) => existsSync(e.path) && sha(e.path) !== e.sha256 && !e.path.startsWith(memoryDir(home))).map((e) => e.path);
  return { state: missing.length ? "partial" : "installed", missing, changed, files: r.created.length + r.edited.length };
}

// Is Ellipix's MCP entry ("rota") in the client's own config? connected | not-connected (a config, no entry) |
// no-config (none of the known files) | unknown (we do not know where this client keeps it). Reads only.
export function mcpState(home, client) {
  const m = CLIENT_INFO[client]?.mcp;
  if (!m) return { state: "unknown", path: "" };
  const files = m.paths.map((p) => join(home, p)).filter((p) => existsSync(p));
  if (!files.length) return { state: "no-config", path: "" };
  for (const f of files) {
    const text = read(f);
    let ok = false;
    if (f.endsWith(".toml")) ok = text.split(/\r?\n/).some((l) => l.trim() === `[${m.key}.rota]`);
    else if (f.endsWith(".yaml") || f.endsWith(".yml")) {
      const block = text.split(new RegExp(`^${m.key}:[ \t]*$`, "m"))[1] || "";
      ok = /^[ \t]+["']?rota["']?:/m.test(block.split(/^\S/m)[0]);
    } else { try { ok = Boolean(JSON.parse(text)?.[m.key]?.rota); } catch { ok = false; } }
    if (ok) return { state: "connected", path: f };
  }
  return { state: "not-connected", path: files[0] };
}

// `rota doctor`: per client, where each skill of the lock is (its own folder, a folder it also reads, or our Claude Code
// plugin) and whether that copy matches the lock. Reads only. A chosen-only skill (example, mastery) that is absent is
// "not-chosen", never "missing"; a personal skill that does the same job counts as present.
export function doctor(home, only = null) {
  const lk = json(join(PACK, "skills.lock.json"));
  const items = Object.fromEntries(manifest().items.filter((i) => i.kind === "skill").map((i) => [basename(i.source), i]));
  return (only ? [only] : CLIENTS).map((client) => {
    if (!CLIENT_INFO[client]) throw new Error(`unknown client ${client}; use one of ${CLIENTS.join(", ")}`);
    const dirs = skillDirs(home, client);
    if (client === "claude-code") dirs.push(join(claudeMarket(home), "ellipix", "skills"));
    const skills = [];
    for (const s of lk.skills || []) {
      const it = items[s.name];
      if (!it || !it.clients.includes(client)) continue;
      const at = dirs.map((d) => join(d, s.name)).find((p) => existsSync(join(p, "SKILL.md")));
      const twin = (it.equivalent || []).find((e) => dirs.some((d) => existsSync(join(d, e))));
      const state = at ? (treeSha(at) === s.sha256 ? "ok" : "differs") : twin ? "equivalent" : it.optional ? "not-chosen" : "missing";
      skills.push({ name: s.name, version: s.version, state, path: at || "", ...(twin && !at ? { twin } : {}) });
    }
    // every skill the client lists counts against its description budget, the person's own skills too
    const listed = new Map();
    for (const d of dirs) if (existsSync(d)) for (const n of readdirSync(d)) if (!listed.has(n) && existsSync(join(d, n, "SKILL.md"))) listed.set(n, descChars(join(d, n)));
    const chars = [...listed.values()].reduce((a, b) => a + b, 0);
    const receipt = status(client, home).state;
    const setUp = receipt !== "not-installed" || skills.some((x) => x.state === "ok" || x.state === "differs");
    const problems = setUp ? skills.filter((x) => x.state === "missing" || x.state === "differs").length + (chars > DESC_BUDGET ? 1 : 0) : 0;
    const mcp = mcpState(home, client);
    return { client, label: CLIENT_INFO[client].label, legacy: Boolean(CLIENT_INFO[client].legacy), set_up: setUp, receipt,
      plugin: Boolean(currentReceipt(home, client).plugin), problems, description_chars: chars, skills, mcp: mcp.state, mcp_path: mcp.path,
      overlaps: setUp ? overlaps(client, home) : [],  // a warning, not a problem: the person decides
      ok: setUp && problems === 0 && mcp.state === "connected" };
  });
}

const DOCTOR = {
  en: { none: "not set up", match: (g, n) => `${g} of ${n} skills match the lock`, plugin: "plugin", legacy: "old client: use Antigravity CLI",
    partial: "some installed files are gone: run ellipix repair", missing: "missing", differs: "differs from the lock (you changed it, or it is an older version; connect again)",
    equivalent: (t) => `your own ${t} does this job`,
    mcp: { connected: "connected", "not-connected": "not connected (run ellipix connect)", "no-config": "no config file yet", unknown: "check in the app's own settings" },
    budget: (n) => `skill descriptions total ${n} characters; over ${DESC_BUDGET}, some agents (Codex) cut the list: archive the skills you do not use` },
  tr: { none: "kurulu değil", match: (g, n) => `${n} becerinin ${g} tanesi kilitle uyuşuyor`, plugin: "eklenti", legacy: "eski istemci: Antigravity CLI kullan",
    partial: "kurulan bazı dosyalar yok: ellipix repair çalıştır", missing: "eksik", differs: "kilitten farklı (sen değiştirdin ya da eski sürüm; yeniden bağla)",
    equivalent: (t) => `senin ${t} becerin aynı işi yapıyor`,
    mcp: { connected: "bağlı", "not-connected": "bağlı değil (ellipix connect çalıştır)", "no-config": "ayar dosyası henüz yok", unknown: "uygulamanın kendi ayarlarından bak" },
    budget: (n) => `beceri açıklamaları toplam ${n} karakter; ${DESC_BUDGET} sınırını aşınca bazı ajanlar (Codex) listeyi keser: kullanmadığın becerileri arşivle` },
};
export function renderDoctor(rows, lang) {
  const w = DOCTOR[lang];
  return rows.map((r) => {
    if (!r.set_up) return `[--] ${r.label}: ${w.none}${r.mcp === "connected" ? ` · MCP: ${w.mcp.connected}` : ""}`;
    const wanted = r.skills.filter((s) => s.state !== "not-chosen");
    const good = wanted.filter((s) => s.state === "ok" || s.state === "equivalent").length;
    const extra = [r.plugin && w.plugin, r.legacy && w.legacy].filter(Boolean);
    const lines = [`${r.ok ? "[OK]" : "[!!]"} ${r.label}: ${w.match(good, wanted.length)}${extra.length ? ` (${extra.join("; ")})` : ""} · MCP: ${w.mcp[r.mcp] || r.mcp}`];
    if (r.receipt === "partial") lines.push(`  - ${w.partial}`);
    if (r.description_chars > DESC_BUDGET) lines.push(`  - ${w.budget(r.description_chars)}`);
    for (const s of wanted) if (s.state !== "ok") lines.push(`  - ${s.name}: ${s.state === "equivalent" ? w.equivalent(s.twin) : w[s.state]}`);
    if (r.overlaps?.length) lines.push(renderOverlaps(r.overlaps, lang));
    return lines.join("\n");
  }).join("\n");
}

export function render(actions, lang) {
  const w = manifest().words[lang];
  return actions.map((a) => {
    const word = w[a.status] || `${w.skip} (${a.status.split(":").slice(1).join(":")})`;
    return `  [${word}] ${a[lang]}\n      -> ${a.target}`;
  }).join("\n");
}

function parse(argv) {
  const o = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) { o._.push(a); continue; }
    const k = a.slice(2);
    if (["client", "home", "project", "only", "with", "lang"].includes(k)) o[k] = argv[++i]; else o[k] = true;
  }
  return o;
}

export function main(argv) {
  const o = parse(argv);
  const cmd = o._[0];
  if (cmd === "lock") {
    const p = join(PACK, "skills.lock.json"), old = json(p), now = lock();
    const bad = lockProblems(old, now);
    if (bad.length) { process.stderr.write(bad.join("\n") + "\n"); return 1; }
    if (!o.check) { write(p, JSON.stringify(now, null, 2) + "\n"); return 0; }
    if (sameLock(now, old)) return 0;
    process.stderr.write("skills.lock.json is out of date: run node packages/deneyim/install.mjs lock\n");
    return 1;
  }
  const home = o.home || homedir();
  const lang = o.lang === "tr" ? "tr" : "en";
  const print = (x) => process.stdout.write(x + "\n");
  if (cmd === "doctor") {
    const rows = doctor(home, o.client || null);
    print(o.json ? JSON.stringify(rows, null, 2) : renderDoctor(rows, lang));
    return rows.some((r) => r.problems) ? 1 : 0;
  }
  if (!["plan", "apply", "uninstall", "status", "repair"].includes(cmd) || !o.client) {
    process.stderr.write(`usage: install.mjs plan|apply|uninstall|status|repair --client ${CLIENTS.join("|")} [--yes] | doctor [--client X] | lock [--check]\n`);
    return 2;
  }
  const project = o.project || process.cwd();
  const opts = { only: o.only ? new Set(o.only.split(",")) : null, withSet: new Set(o.with ? o.with.split(",") : []), usePlugin: !o["no-plugin"] };
  if (cmd === "status") { const s = status(o.client, home); print(o.json ? JSON.stringify(s) : `agent pack (${o.client}): ${s.state}`); return 0; }
  if (cmd === "repair") {
    const r = repair(o.client, home, project, { dryRun: !o.yes, usePlugin: !o["no-plugin"] });
    print(o.json ? JSON.stringify(r, null, 2) : [...r.repaired.map((p) => `repair: ${p}`), ...r.kept.map((p) => `kept (changed by you): ${p}`)].join("\n") || "nothing to repair");
    return 0;
  }
  if (cmd === "uninstall") {
    const r = uninstall(o.client, home, { dryRun: !o.yes });
    print(o.json ? JSON.stringify(r, null, 2) : r.undone.join("\n") || "nothing to undo");
    return 0;
  }
  const r = cmd === "apply" && o.yes ? apply(o.client, home, project, opts) : { actions: plan(o.client, home, project, opts), dry_run: true };
  const over = overlaps(o.client, home);
  if (o.json) print(JSON.stringify({ ...r, overlaps: over }, null, 2));
  else { print(render(r.actions, lang)); if (over.length) print(renderOverlaps(over, lang)); if (r.dry_run) print("\n" + manifest().words[lang].dry_run); }
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) process.exitCode = main(process.argv.slice(2));
