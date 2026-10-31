"""Ajanini bagla (local install only): which agent apps are on this computer, exactly what connecting writes, connect,
and undo. The work is done by packages/connect (ellipix.mjs: agents / connect / disconnect) with the package's own node:
it touches only our "rota" entry, keeps a backup of every file it changes, and takes the skills back out on undo.

POST /api/v2/ajan-bagla {islem: "liste"}                              -> {ajanlar: [...], kopru: bool, dogrulama: {...}}
POST /api/v2/ajan-bagla {islem: "bagla", ajan, beceriler: bool}       -> {ok, cikti}
POST /api/v2/ajan-bagla {islem: "geri_al", ajan, beceriler: bool}     -> {ok, sonuc}
POST /api/v2/ajan-bagla {islem: "dene" | "yeniden_baslat", ajan}       -> {ok, asamalar: [{asama, durum, onar}], sonuc}
POST /api/v2/ajan-bagla {islem: "beceri_kur", ajan}                    -> {ok, kuruldu, atlandi, durum}
(K8: the skill pack only, after the person's click; every "liste" row carries its skills chip as `beceri`,
pano_core/skill_install.py)
The screen shows the "liste" answer (what will be written) and calls "bagla" only after the person's yes.

POST /api/v2/calisma-klasoru {islem: "bilgi"} | {islem: "sec", klasor}: the work folder of "Kendi alanimi kur", the same
setting as `ellipix folder` (config work_folder + the file index); the folder is only read.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from rota_shared import dot_path, ortam

from yerel import esitleme, runtime, workspace

ROUTE = "/api/v2/ajan-bagla"
FOLDER_ROUTE = "/api/v2/calisma-klasoru"
FULL_PACK = "mcp,skill,agent,hook"  # Claude Code: connection + 13 skills + 7 sub-agents + 8 hooks (Tur 2a step 4)
ROOT = Path(__file__).resolve().parents[3]  # the package folder (or the repository)
# packages/deneyim/clients.json is the one client list (Tur 2 s.5.2). `connect` = the connect command's short name;
# a client without one (VS Code, Antigravity) has no MCP entry writer yet and gets the pack's skills only.
PACK_CLIENTS: dict[str, dict[str, Any]] = json.loads(
    (ROOT / "packages" / "deneyim" / "clients.json").read_text(encoding="utf-8")
)["clients"]
SKILLS_ONLY = {k: v for k, v in PACK_CLIENTS.items() if not v.get("connect")}
_SHORT = [v.get("connect") or k for k, v in PACK_CLIENTS.items()]
CLIENTS = ("claude", "claude-desktop", *(c for c in _SHORT if c != "claude"))
# no console window for the child on Windows: a detached process has none (as in yerel/update.py; 0 elsewhere)
NO_WINDOW = getattr(subprocess, "DETACHED_PROCESS", 0)


def _tool() -> tuple[str, Path] | None:
    script = ROOT / "packages" / "connect" / "bin" / "ellipix.mjs"
    bundled = ROOT / "node" / "node.exe"
    node = str(bundled) if bundled.is_file() else shutil.which("node")
    return (node, script) if node and script.is_file() else None


def _run(args: list[str], cwd: Path | None = None, timeout: float = 120) -> subprocess.CompletedProcess[str]:
    tool = _tool()
    if tool is None:
        raise LookupError("kopru_yok")
    node, script = tool
    return subprocess.run(  # noqa: S603 - our own script, fixed argv
        [node, str(script), *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(cwd or _home()), timeout=timeout, creationflags=NO_WINDOW, check=False,
        env=ortam.temiz(connect_env(), kendi=True),  # d9: no key of this process reaches it
    )  # fmt: skip


def connect_env() -> dict[str, str]:
    """Tur 2a: the connect command writes the launcher entry (no key, no port) with a connection of its own under
    Ellipix's per-user folder; the desk's own key only lets it check that the MCP server answers."""
    return {"ROTA_LOCAL_TOKEN": runtime.local_token(), "ROTA_PLATFORM_HOME": str(runtime.platform_home())}


def _mcp_url(data: Path) -> str:
    st = runtime.running(data) or {}
    return str(st.get("mcp_url") or f"http://127.0.0.1:{runtime.MCP_PORT}")


def badge(cid: str = "kopru") -> dict[str, Any]:
    """Our own check of a component (packaging/desktop/dogrula.py), when the package carries it; {} = not checked."""
    for yol in (ROOT / "app" / "masaustu", ROOT / "packaging" / "desktop"):  # the package's copy, then the repository's
        try:
            m = json.loads((yol / "bilesenler.json").read_text(encoding="utf-8"))
            return next(c for c in m["bilesenler"] if c["id"] == cid)
        except (OSError, ValueError, KeyError, StopIteration):
            continue
    return {}


# the name each agent app sends when it opens an MCP session (clientInfo.name), matched by part
CONTACT = {
    "claude": "claude-code",
    "claude-desktop": "claude-ai",
    "codex": "codex",
    "cursor": "cursor",
    "gemini": "gemini",
    "opencode": "opencode",
}


# agent id here -> ajan_surucu.CLILER
DRIVEN = {"claude": "claude_code", "codex": "codex", "opencode": "opencode", "gemini": "gemini_cli"}
MODEL_RE = re.compile(r"\w[\w.-]*/[\w./:@-]+")

QUEUE_ENV = "ROTA_KUYRUK"  # set by runtime.start for the person's own desk: <platform home>/kuyruk
QUEUE_OPEN = ("hazir", "calisiyor", "takildi")
BAG_RE = re.compile(r"^bag_([a-z]+)_[0-9a-f]{6}$")
SECTION_MARK = "<!-- ellipix:start -->"  # packages/deneyim/install.mjs START


def queue_sync(folder: Path, cards: list[dict[str, Any]]) -> None:
    """e.4 wake-up: <platform home>/kuyruk/<bag_id>.json lists the open items the person assigned to that connection;
    the agent's SessionStart hook names them. Rewritten after every card change, so a done item leaves the list."""
    per: dict[str, list[dict[str, Any]]] = {p.stem: [] for p in folder.glob("bag_*.json")} if folder.is_dir() else {}
    for k in cards:
        bag = str(k.get("atanan") or "")
        if BAG_RE.match(bag):
            per.setdefault(bag, [])
            if k.get("durum") in QUEUE_OPEN:
                per[bag].append({"work_id": k.get("id"), "baslik": str(k.get("baslik", ""))[:160], "durum": k["durum"]})
    folder.mkdir(parents=True, exist_ok=True)
    for bag, items in per.items():
        tmp = folder / f"{bag}.json.yeni"
        tmp.write_text(json.dumps({"isler": items}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, folder / f"{bag}.json")


def project_rules(bag: str) -> str:
    """First assignment to an agent: the Ellipix section in the work folder's AGENTS.md (+ CLAUDE.md's @AGENTS.md line,
    Cursor's rule file), through the pack's own receipt so "Geri al" takes it back out (g.8). No work folder: none."""
    m = BAG_RE.match(bag)
    root = Path(str(runtime.read_config().get("work_folder") or ""))
    if not m or not str(root) or not root.is_dir():
        return ""
    agents_md = root / "AGENTS.md"
    if agents_md.is_file() and SECTION_MARK in agents_md.read_text(encoding="utf-8", errors="replace"):
        return ""  # already there (an earlier assignment, or the person's own setup)
    r = _run(["pack", "--client", m.group(1), "--pack-only", "section,line,file", "--yes", "--lang", "tr"], cwd=root)
    return str(root) if r.returncode == 0 else ""


USAGE_DIR = "kullanim"  # <platform home>/kullanim/<work_id>.json: the Stop hook's pointer to its session transcript
WORK_ID_RE = re.compile(r"^wrk_[a-z0-9]{1,32}$")


def _is_tool(name: Any, tool: str) -> bool:
    return isinstance(name, str) and (name == tool or name.endswith("__" + tool))


def transcript_usage(lines: Any, windows: dict[str, list[str]] | None = None) -> dict[str, dict[str, Any]]:
    """Per work_id: the tokens of the assistant messages from its first work_claim to its work_submit (each message
    once by id; cache reads left out). The same rule as the hook's usageOf (packages/deneyim/hooks), run by the desk
    itself so the number never comes from a file an agent could write. `lines` is read as a stream (no size limit);
    `windows` gets each work's [claim time, submit time] so its subagents' tokens in that window can be added."""
    out: dict[str, dict[str, Any]] = {}
    start: dict[str, tuple[int, int, str]] = {}
    seen: set[str] = set()
    tin = tout = 0
    model = ""
    for line in lines:
        try:
            e = json.loads(line) if line.strip().startswith("{") else None
        except ValueError:
            continue
        msg = e.get("message") if isinstance(e, dict) and e.get("type") == "assistant" else None
        if not isinstance(msg, dict):
            continue
        u, mid = msg.get("usage"), str(msg.get("id") or e.get("uuid") or "")
        if isinstance(u, dict) and mid not in seen:
            seen.add(mid)
            tin += int(u.get("input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0)
            tout += int(u.get("output_tokens") or 0)
        if isinstance(msg.get("model"), str) and not msg["model"].startswith("<"):
            model = msg["model"]
        ts = str(e.get("timestamp") or "")
        for c in msg.get("content") if isinstance(msg.get("content"), list) else []:
            w = str(
                ((c.get("input") or {}) if isinstance(c, dict) and c.get("type") == "tool_use" else {}).get("work_id")
                or ""
            )
            if not WORK_ID_RE.match(w):
                continue
            if _is_tool(c.get("name"), "work_claim") and w not in start:
                start[w] = (tin, tout, ts)
            if _is_tool(c.get("name"), "work_submit"):
                i, o, t0 = start.get(w, (0, 0, ""))
                out[w] = {"model": model[:80], "tokens_in": tin - i, "tokens_out": tout - o}
                if windows is not None and t0 and ts:
                    windows[w] = [t0, ts]
    return out


def _lines(p: Path) -> Any:
    with p.open(encoding="utf-8", errors="replace") as fh:
        yield from fh


def _window_tokens(p: Path, t0: str, t1: str) -> tuple[int, int]:
    """A subagent transcript's tokens between its parent's claim and submit (ISO times in one format compare)."""
    seen: set[str] = set()
    tin = tout = 0
    for line in _lines(p):
        if '"usage"' not in line:
            continue
        try:
            e = json.loads(line)
        except ValueError:
            continue
        msg = e.get("message") if isinstance(e, dict) and e.get("type") == "assistant" else None
        u = msg.get("usage") if isinstance(msg, dict) else None
        mid = str((msg or {}).get("id") or e.get("uuid") or "")
        if isinstance(u, dict) and mid not in seen and t0 <= str(e.get("timestamp") or "") <= t1:
            seen.add(mid)
            tin += int(u.get("input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0)
            tout += int(u.get("output_tokens") or 0)
    return tin, tout


def _size(u: Any) -> int:
    return int((u or {}).get("tokens_in") or 0) + int((u or {}).get("tokens_out") or 0)


_SEEN: dict[str, tuple[Any, dict[str, dict[str, Any]]]] = {}


def session_usage(p: Path) -> dict[str, dict[str, Any]]:
    """Tur 9 audit: a transcript (and its subagents) unchanged since the last read is not read again, so the own
    search does not re-stream ~1 GB under the desk lock on every card call.
    shortcut: a session still being written is re-read in full, upgrade to an offset-resume read if that is slow."""
    try:
        subs = sorted((p.parent / p.stem / "subagents").glob("*.jsonl"))
        key = tuple((str(x), x.stat().st_mtime_ns, x.stat().st_size) for x in (p, *subs))
    except OSError:
        return {}
    hit = _SEEN.get(str(p))
    if not (hit and hit[0] == key):
        hit = _SEEN[str(p)] = (key, _session_usage(p))
    return {w: dict(u) for w, u in hit[1].items()}  # a copy, callers never edit the remembered count


def _session_usage(p: Path) -> dict[str, dict[str, Any]]:
    """One session's count per work: its own claim-to-submit tokens plus the tokens its subagents
    (<session>/subagents/*.jsonl) spent in that window; a subagent that claims a work itself is counted on its own
    and the bigger number kept (one transcript never counts twice for a work)."""
    windows: dict[str, list[str]] = {}
    try:
        out = transcript_usage(_lines(p), windows)
        subs = sorted((p.parent / p.stem / "subagents").glob("*.jsonl"))
    except OSError:
        return {}
    for w, (t0, t1) in windows.items():
        extra = [_window_tokens(s, t0, t1) for s in subs]
        out[w] = {**out[w], "tokens_in": out[w]["tokens_in"] + sum(i for i, _ in extra),
                  "tokens_out": out[w]["tokens_out"] + sum(o for _, o in extra)}  # fmt: skip
    for s in subs:
        try:
            own = transcript_usage(_lines(s))
        except OSError:
            continue
        out.update({w: u for w, u in own.items() if _size(u) > _size(out.get(w))})
    return out


def _transcript(pointer: Any) -> Path | None:
    """Only a Claude Code session transcript under the person's own ~/.claude/projects counts."""
    raw = pointer.get("transcript_path") if isinstance(pointer, dict) else None
    if not isinstance(raw, str) or not raw.endswith(".jsonl"):
        return None
    try:
        p, root = Path(raw).resolve(strict=True), (_home() / ".claude" / "projects").resolve()
    except OSError:
        return None
    sid = str(pointer.get("session_id") or "")
    ok = p.is_relative_to(root) and p.is_file()
    return p if ok and (not sid or p.stem == sid) else None  # a pointer naming another session's file is dropped


SEARCH_FILES, SEARCH_HOURS = 12, 48


def _own_search(work_ids: set[str]) -> dict[str, dict[str, Any]]:
    """Tur 9 (fake transcript, 7b-4): the desk does not take the pointer's word for which transcript holds the work.
    It reads the newest session transcripts under ~/.claude/projects itself (streamed, any size, with their
    subagents) once for all waiting works and keeps the biggest count per work, so a planted or overwritten pointer
    cannot hide the real session (a count only grows, kart.dokum_yaz)."""
    root = _home() / ".claude" / "projects"
    if not work_ids or not root.is_dir():
        return {}
    import time  # noqa: PLC0415

    cutoff = time.time() - SEARCH_HOURS * 3600
    try:
        files = sorted(
            (p for p in root.glob("*/*.jsonl") if p.stat().st_mtime >= cutoff),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )[:SEARCH_FILES]
    except OSError:
        return {}
    best: dict[str, dict[str, Any]] = {}
    for p in files:
        for w, u in session_usage(p).items():
            if w in work_ids and _size(u) > _size(best.get(w)):
                best[w] = u
    return best


def usage_drops(store: Any) -> int:
    """server.py, before a card call on the person's own desk: the hook leaves only a pointer (which transcript);
    the desk reads that transcript itself and writes the count onto the card (it only grows). The pointer file is
    renamed .alindi, nothing is deleted. Returns how many cards got a new count."""
    folder = os.environ.get(QUEUE_ENV, "")
    d = Path(folder).parent / USAGE_DIR if folder else None
    if d is None or not d.is_dir():
        return 0
    from pano_core import harcama, kart  # noqa: PLC0415 - desk modules are on the path where this runs

    ids = {k.get("id") for k in kart.kartlar(store)}
    found: dict[str, dict[str, Any]] = {}
    for f in sorted(d.glob("wrk_*.json"))[:50]:
        try:
            path = _transcript(json.loads(f.read_text(encoding="utf-8")))
            os.replace(f, f.with_suffix(".alindi"))
        except (OSError, ValueError):
            continue
        # a refused pointer (outside ~/.claude/projects, or naming another session) counts nothing; the own search
        # only lifts a pointer the desk accepted, and max() keeps one transcript from counting twice
        if path:
            found[f.stem] = session_usage(path).get(f.stem) or {}
    own = _own_search(set(found))
    n = 0
    for w, u0 in found.items():
        u = harcama.temiz(own[w] if _size(own.get(w)) > _size(u0) else u0 or None)
        if u and w in ids and kart.dokum_yaz(store, w, u):
            n += 1
    return n


def after_work(path: str, req: dict[str, Any], cards: list[dict[str, Any]]) -> None:
    """server.py, after a card write on the person's own desk: the queue files, and the rules on a first assignment."""
    folder = os.environ.get(QUEUE_ENV, "")
    if not folder:
        return  # not a desk the installed app started (tests, the sample): nothing outside the data folder
    queue_sync(Path(folder), cards)
    if path == "/api/v2/kart/ata" and req.get("kim") == "ajan" and req.get("baglanti"):
        project_rules(str(req["baglanti"]))


def _contacts() -> dict[str, str]:
    try:
        return json.loads(Path(dot_path(_home(), "ajan-temas.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


STAGE_SECONDS, TOTAL_SECONDS = 10.0, 30.0  # b.5: a stage waits at most 10 s, the whole test 30 s


def _home() -> Path:
    return Path(os.environ.get("ELLIPIX_HOME") or Path.home())


def hooks_in_place(agent: str) -> bool:
    """Stage 2 also checks the hook commands (d.1): every Ellipix hook in Claude Code's settings runs a file that is
    still there. Connection-only setups have none, which is fine."""
    if agent != "claude":
        return True
    try:
        hooks = json.loads((_home() / ".claude" / "settings.json").read_text(encoding="utf-8")).get("hooks") or {}
    except (OSError, ValueError):
        return True  # no settings file: nothing of ours to break
    cmds = [
        h.get("command", "")
        for g in sum(hooks.values(), [])
        for h in g.get("hooks", [])
        if "ellipix_hook" in str(h) or "rotahq_hook" in str(h)
    ]
    return all(Path(p).is_file() for c in cmds for p in re.findall(r'"([^"]+)"', c))


def _probe(ident: str, wait: float) -> bool:
    """Stage 3: run the agent's own launcher with its own connection and ask who it is (the desk's call is marked as a
    test, so it never counts as the agent's contact)."""
    ph = runtime.platform_home()
    script, node = ph / "bin" / "ellipix.mjs", ph / "bin" / ("node.exe" if os.name == "nt" else "node")
    tool = _tool()
    if tool is None:
        return False
    cmd = [str(node) if node.is_file() else tool[0], str(script if script.is_file() else tool[1])]
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
         "capabilities": {}, "clientInfo": {"name": "ellipix-dene", "version": "1"}}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "session_info", "arguments": {}}},
    ]  # fmt: skip
    try:
        p = subprocess.run(  # noqa: S603 - our own launcher, fixed argv
            [*cmd, "mcp", "--local", "--baglanti", ident, "--home", str(ph), "--dene"],
            input="".join(json.dumps(m) + "\n" for m in msgs), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=wait, creationflags=NO_WINDOW, check=False, env=ortam.temiz(kendi=True),
        )  # fmt: skip
        reply = [json.loads(x) for x in p.stdout.splitlines() if x.strip()][-1]["result"]
        body = json.loads(reply["content"][0]["text"])
        return not reply.get("isError") and body["data"]["member"]["id"] == ident
    except (subprocess.TimeoutExpired, OSError, ValueError, KeyError, IndexError, TypeError):
        return False


def reached_after_connect(ident: str) -> bool:
    """Stage 4: the agent app itself called Ellipix with this connection after it was made (the MCP server notes the
    time per connection id; the desk's own test call is not noted)."""
    seen = _contacts().get(ident)
    try:
        made = (runtime.platform_home() / "anahtarlar" / ident).stat().st_mtime
        return bool(seen) and dt.datetime.fromisoformat(str(seen)).timestamp() >= made - 1
    except (OSError, ValueError):
        return False


def test_connection(agent: str, data: Path) -> dict[str, Any]:
    """'Baglantiyi dene' (b.5): four stages, stops at the first red with its own fix; green only on real contact."""
    owner = [""]  # the connection id once stage 1 knows it (its record keeps the result)
    result = _stages(agent, data, owner)
    return {**result, "baglanti": owner[0]} if owner[0] else result


def driven(agent: str) -> str:
    """The session id of an agent app the desk starts itself ("cli:opencode"), '' for one only the person can open:
    stage 4 of a driven one waits for "Get the first answer", never for the person to reopen the app."""
    cli = DRIVEN.get(agent, "")
    return f"cli:{cli}" if cli and _bul(cli).get("bulundu") else ""


def opencode_models() -> list[str]:
    """What this OpenCode can reach with its own sign-ins (BAG-61). The name is all that comes back: never a key."""
    from pano_core import ajan_surucu  # noqa: PLC0415

    b = _bul("opencode")
    if not b.get("bulundu"):
        return []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as yer:  # never the desk's own folder
        p = subprocess.run(  # noqa: S603 - the person's own OpenCode, fixed argv
            [*b["komut"], "models"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=yer,
            timeout=STAGE_SECONDS * 3, creationflags=NO_WINDOW, check=False, env=ajan_surucu.ortam("opencode", {}),
        )  # fmt: skip
    return [m for m in p.stdout.split() if MODEL_RE.fullmatch(m)]


def _stages(agent: str, data: Path, stages_owner: list[str]) -> dict[str, Any]:
    start, stages = time.monotonic(), []

    def stage(n: int, ok: bool | None, fix: str) -> bool:
        stages.append(
            {"asama": n, "durum": "yesil" if ok else "zaman" if ok is None else "kirmizi", "onar": "" if ok else fix}
        )
        return bool(ok)

    def left() -> float:
        return max(0.5, min(STAGE_SECONDS, TOTAL_SECONDS - (time.monotonic() - start)))

    try:
        r = _run(["agents", "--local", _mcp_url(data)], timeout=left())
        a = next((x for x in json.loads(r.stdout) if x.get("id") == agent), {})
    except subprocess.TimeoutExpired:
        stage(1, None, "tekrar")
        return {"asamalar": stages, "sonuc": "kirmizi"}
    except (ValueError, LookupError):
        a = {}
    if not stage(1, bool(a.get("kurulu") or a.get("bagli")), "rehber"):
        return {"asamalar": stages, "sonuc": "kirmizi"}
    ident = str(a.get("baglanti") or "")
    if ident:
        stages_owner[0] = ident
    if not stage(2, bool(a.get("bagli") and not a.get("eski") and ident and hooks_in_place(agent)), "onar"):
        return {"asamalar": stages, "sonuc": "kirmizi"}
    if not stage(3, _probe(ident, left()), "yeniden_baslat"):
        return {"asamalar": stages, "sonuc": "kirmizi"}
    if stage(4, reached_after_connect(ident), "tekrar"):
        return {"asamalar": stages, "sonuc": "yesil"}
    stages[-1]["durum"] = "bekliyor"  # 1-3 green, the agent has not called yet: yellow "ready, waiting for the agent"
    return {"asamalar": stages, "sonuc": "sari", "taki": driven(agent)}


def keep_result(data: Path, result: dict[str, Any]) -> None:
    """The test's verdict on the connection record: the live state ("error") and the Checked badge read it."""
    from pano_core import baglantilar  # noqa: PLC0415 - desk modules are on the path where this runs
    from store import FileStore  # noqa: PLC0415

    ident = str(result.pop("baglanti", "") or "")
    if ident:
        try:
            baglantilar.saglik_yaz(FileStore(str(data / "veri")), ident, result["sonuc"], result["asamalar"])
        except (OSError, ValueError, LookupError):
            pass  # the test answer still goes to the screen; the badge waits for the next test


def one_record(agents: list[dict[str, Any]], data: Path) -> None:
    """Tur 2b c.2-c.3: every connected agent app is a record in <data>/veri/baglantilar.json, and each row says
    whether the Assign menu may offer it (the same selector the server checks on assign)."""
    from pano_core import baglantilar  # noqa: PLC0415 - desk modules are on the path where this runs
    from store import FileStore  # noqa: PLC0415

    st = FileStore(str(data / "veri"))
    try:
        baglantilar.ide_esitle(st, agents)
    except (OSError, ValueError):
        return  # the list still answers; the record catches up on the next listing
    for a in agents:
        if a.get("baglanti"):
            k = baglantilar.bul(st, str(a["baglanti"]))
            ok, why = baglantilar.secilebilir(k, "ata") if k else (True, "")
            a.update(secilebilir=ok, neden=why, izin=(k or {}).get("izin"), erisim=(k or {}).get("erisim"))
            # item 9 / #292: one live state (connected / last seen / error / off) and the badge of what was checked
            a.update(canli=baglantilar.canli(k, a.get("temas"), bool(a.get("eski"))))
            a.update(dogrulama=baglantilar.dogrulama(k, badge()))


def skills_only_rows() -> list[dict[str, Any]]:
    """The list row of a skills-only client, in the shape `ellipix.mjs agents` gives: found on this computer, set up
    when the pack's receipt is there; no connection id, so the screen offers no test or permissions for it."""
    rows = []
    for cid, c in SKILLS_ONLY.items():
        seen = c.get("detect") or {}
        on_path = bool(seen.get("command") and shutil.which(seen["command"]))
        found = on_path or (Path.home() / seen.get("path", "-")).exists()
        rows.append({
            "id": cid, "ad": c["label"], "kurulu": found,
            "bagli": Path(dot_path(Path.home(), f"receipt-{cid}.json")).is_file(), "eski": False, "baglanti": "",
            "dosya": str(Path.home() / c["skills"]), "yazilacak": f"Yaln\u0131z beceriler: {Path.home() / c['skills']}",
            "beceriler": [], "yalniz_beceri": True,
        })  # fmt: skip
    return rows


def handle(req: dict[str, Any], data: Path) -> tuple[int, dict[str, Any]]:
    step = str(req.get("islem", "liste"))
    try:
        if step == "liste":
            r = _run(["agents", "--local", _mcp_url(data)])
            if r.returncode:
                return 500, {"ok": False, "hata": r.stderr[-400:]}
            seen = _contacts()
            agents = json.loads(r.stdout) + skills_only_rows()
            for a in agents:  # #327 health: when this agent app last reached Ellipix (the MCP server notes it)
                # Tur 2a: by its own connection id; the old name guess only for an entry still waiting for "Repair"
                a["temas"] = seen.get(a["baglanti"]) if a.get("baglanti") else None
                if not a.get("baglanti"):
                    a["temas"] = next((t for k, t in seen.items() if CONTACT.get(a.get("id"), "?") in k.lower()), None)
            one_record(agents, data)
            from pano_core import skill_install  # noqa: PLC0415 - desk modules are on the path where this runs

            for a in agents:  # K8: "Skills: installed 1.1.7 / old / none" on each row (files only, nothing runs)
                a["beceri"] = skill_install.durum(a.get("id", ""))
                a["taki"] = driven(a.get("id", ""))
            return 200, {
                "ok": True,
                "ajanlar": agents,
                "temas_bilinir": bool(seen),  # nothing noted yet (older bridge): the screen shows no health at all
                "kopru": bool((runtime.running(data) or {}).get("mcp_url")),
                "dogrulama": badge(),
                "freellmapi": badge("freellmapi"),  # Settings > Scans and agents: no entry -> "not checked"
            }
        if step == "ucretsiz":  # #407 the free-model gateway on this computer: status, one-click setup, new free models
            sub = {"durum": "status", "kur": "setup", "kesif": "discover"}.get(str(req.get("alt", "durum")))
            if sub is None:
                return 400, {"ok": False, "hata": "alt"}
            # the screen opens the page itself (a link), so the desk never starts a browser
            # shortcut (25 Oct): the first Docker setup waits in this request while the image downloads (minutes);
            # move it to a background job with progress when the desk has one
            r = _run(["free-models", sub, "--no-browser"], timeout=900 if sub == "setup" else 60)
            if r.returncode:
                return 500, {"ok": False, "hata": r.stderr[-400:]}
            return 200, {"ok": True, **json.loads(r.stdout)}
        if step == "modeller":
            return 200, {"ok": True, "modeller": opencode_models()}
        agent = str(req.get("ajan", ""))
        if step == "beceri_kur":  # K8: only the person's click reaches here (server.py: human only)
            from pano_core import skill_install  # noqa: PLC0415 - also an agent session's CLI id (claude_code)

            if not skill_install.client_of(agent):
                return 400, {"ok": False, "hata": "ajan"}
            r = skill_install.kur(agent)
            return (200 if r["ok"] else 500), r
        if agent not in CLIENTS:
            return 400, {"ok": False, "hata": "ajan"}
        skills = bool(req.get("beceriler"))
        if agent in SKILLS_ONLY and step in ("bagla", "geri_al"):  # the pack alone: no MCP entry, no connection id
            undo = ["--uninstall-pack"] if step == "geri_al" else ["--pack-only", "skill", "--yes"]
            r = _run(["pack", "--client", agent, *undo, "--lang", "tr"])
            ok = r.returncode == 0
            return (200 if ok else 500), {"ok": ok, "cikti": (r.stdout + r.stderr)[-2000:]}
        if step == "yeniden_baslat":  # stage 3's fix: bring the MCP server beside the desk back, then test again
            info = runtime.start(data)
            runtime.wait_mcp(info, STAGE_SECONDS)
            step = "dene"
        if step == "dene":
            result = test_connection(agent, data)
            keep_result(data, result)
            return 200, {"ok": True, **result}
        if step == "bagla":
            info = runtime.start(data)  # already running: makes sure the MCP server beside it is up too
            if not info.get("mcp_url") or not runtime.wait_mcp(info, 30):
                return 503, {"ok": False, "hata": "kopru_kapali"}
            runtime.install_bin(ROOT)  # the launcher the entry points at, at a path no update moves
            # Claude Code: one "yes" sets up everything in its general places (BAGLANTI-MIMARISI d.2), never a project
            pack = (
                ["--pack-only", FULL_PACK]
                if agent == "claude"
                else ["--pack-only", "skill"]
                if skills
                else ["--no-pack"]
            )
            r = _run(
                [
                    "connect",
                    "--local",
                    info["mcp_url"],
                    "--client",
                    agent,
                    "--yes",
                    "--no-browser",
                    "--lang",
                    "tr",
                    *pack,
                ]
            )
            if r.returncode and "CLAUDE_OPEN" in r.stderr:  # no command, Claude Code open: nothing was written
                return 200, {"ok": False, "sebep": "claude_acik", "cikti": r.stderr[-400:]}
            return (200 if r.returncode == 0 else 500), {"ok": r.returncode == 0, "cikti": r.stderr[-2000:]}
        if step == "geri_al":
            r = _run(
                [
                    "disconnect",
                    "--client",
                    agent,
                    "--home",
                    str(runtime.platform_home()),
                    *(["--skills"] if skills or agent == "claude" else []),
                ]
            )
            if r.returncode:
                return 500, {"ok": False, "hata": r.stderr[-400:]}
            return 200, {"ok": True, "sonuc": json.loads(r.stdout)}
    except LookupError as e:
        return 409, {"ok": False, "hata": str(e)}
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        return 500, {"ok": False, "hata": str(e)[:300]}
    return 400, {"ok": False, "hata": "islem"}


def new_empty_folder() -> Path:
    """#427: the one suggestion is a new empty folder to start in (Documents/Ellipix, or Ellipix 2, 3...). Old folders
    of this computer (Projects, Documents, Desktop) are never offered; they come only when the person types them."""
    base = _home() / "Documents" / "Ellipix"
    for i in range(1, 100):
        p = base if i == 1 else base.with_name(f"Ellipix {i}")
        if not p.exists() or (p.is_dir() and not any(p.iterdir())):
            return p
    return base


def folder(req: dict[str, Any], data: Path) -> tuple[int, dict[str, Any]]:
    if str(req.get("islem", "bilgi")) == "sec":
        given = Path(os.path.expanduser(str(req.get("klasor", "")).strip().strip('"')))
        if str(req.get("klasor", "")).strip() and given.resolve() == new_empty_folder().resolve():
            given.mkdir(parents=True, exist_ok=True)  # the suggested new folder is made when the person picks it
        try:
            root = workspace.validate_folder(str(req.get("klasor", "")))
        except workspace.RiskliKlasor as e:  # U6: the screen says why (its language file) and offers a new folder
            return 400, {"ok": False, "hata": str(e), "klasor_uyari": e.tur, "oneri": [str(new_empty_folder())]}
        except ValueError as e:
            return 400, {"ok": False, "hata": str(e)}
        # Tur 22 fix 8: a folder that already holds other work is used only after the person says so
        dolu = any(not x.name.startswith(".") for x in root.iterdir())
        if dolu and req.get("onay") is not True and root != new_empty_folder().resolve():
            return 409, {"ok": False, "hata": "this folder already holds other work", "klasor_uyari": "dolu",
                         "onay_gerek": True, "oneri": [str(new_empty_folder())]}  # fmt: skip
        index = workspace.build_index(root, data, workspace.load_index(data))
        runtime.save_config(work_folder=str(root))
        return 200, {"ok": True, "klasor": str(root), "dosya": len(index["files"]), "esitleme": esitleme.provider(root)}
    work = runtime.read_config().get("work_folder")
    return 200, {"ok": True, "klasor": work, "esitleme": esitleme.provider(work) if work else None,
                 "oneri": [str(new_empty_folder())]}  # fmt: skip


# ---------------------------------------------------------------- the in-app executor (d1): local wiring
_BUL_ONBELLEK: dict[str, tuple[float, dict[str, Any]]] = {}
BUL_SURE = 60.0  # a CLI found (or not) is asked again after a minute: installing one needs no restart


def _bul(cli: str) -> dict[str, Any]:
    from pano_core import ajan_surucu  # noqa: PLC0415

    t, v = _BUL_ONBELLEK.get(cli, (0.0, {}))
    if time.monotonic() - t > BUL_SURE:
        v = ajan_surucu.bul(cli)
        _BUL_ONBELLEK[cli] = (time.monotonic(), v)
    return v


def _work_folder() -> str:
    """G17: a newcomer who never picked a folder still gets one: the new empty folder the screen suggests, made and
    kept, so the first agent card runs instead of failing with "No work folder is set"."""
    w = str(runtime.read_config().get("work_folder") or "")
    if w and Path(w).is_dir():
        return w
    if w:  # the person's chosen folder is gone (unplugged drive): say so, never swap it silently
        return ""
    p = new_empty_folder()
    p.mkdir(parents=True, exist_ok=True)
    runtime.save_config(work_folder=str(p))
    return str(p)


def _mcp_entry(bag: str) -> dict[str, Any] | None:
    """Our MCP launcher for this connection (the same entry `Bagla` writes): None when the bridge is not here."""
    from pano_core import ajan_surucu  # noqa: PLC0415

    tool = _tool()
    if tool is None or not BAG_RE.match(bag):
        return None
    return ajan_surucu.mcp_girdisi(runtime.platform_home(), bag, tool[1], tool[0])


def executor_wiring(data: Any = None) -> None:
    """The person's own desk offers their CLI agents through the one executor gate (pano_core.dispatch)."""
    import atexit  # noqa: PLC0415

    from pano_core import ajan_surucu, dispatch  # noqa: PLC0415

    dispatch.CLI_BUL, dispatch.CALISMA_KLASORU, dispatch.MCP_GIRDISI = _bul, _work_folder, _mcp_entry
    if data is not None:
        kok = Path(data)

        def bridge_up() -> bool:
            port = int(runtime._state(kok).get("mcp_port") or 0)  # noqa: SLF001
            return bool(port) and runtime._listening(port)  # noqa: SLF001

        dispatch.KOPRU_CANLI, dispatch.KOPRU_SAGLA = bridge_up, lambda: runtime.start(kok)
    atexit.register(ajan_surucu.hepsini_durdur)
