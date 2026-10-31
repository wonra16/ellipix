"""File lock between the agents the desk runs (#471 I, L1): the first session that writes a file holds it until it ends.

The word of an agent counts for nothing here; the lock reads the same tool events the session screen shows. When a
second session's write lands on a held file, the holder's version goes back in place, the newcomer's version is kept
aside and the person gets one conflict row with two choices. Nothing is lost either way.

    scan(store)                the events since the last scan -> holds, conflicts (agent_panel and the watcher call it)
    check(o, tool, input)      before a write, for an agent whose tool calls can be refused: (allowed, reason)
    choose(store, actor, req)  POST /api/v2/agent-panel/conflict {id, keep: holder | newcomer}

shortcut: a write made through a shell command names no file in its event, so it holds nothing and breaks no hold;
upgrade when the session's folder is compared per turn (pano_core.dosya_gecmisi already keeps those snapshots).
shortcut: an agent outside the desk (its own terminal, over MCP) sends no tool events, so only its claim's paths
(kart.work_claim) guard it; upgrade when the connect package reports its writes.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from pano_core import ajan_surucu
from pano_core.kart import Hata, degistir, insan_sart, oku, olay, yeni_id, zaman, zarf

CONFLICTS = "file_conflicts"
SHOWN = 20
MAX_COPY = 200 * 1024 * 1024  # a bigger file is held but not copied: its conflict says it could not be put back
WRITE_TOOL = re.compile(r"^(write|edit|multiedit|patch|apply|notebookedit)", re.IGNORECASE)
ENDED = ("bitti", "durdu", "hata", "hazir", "kesildi")
# shortcut: a path with a space keeps its tail in the title, upgrade when one is seen on screen
TAM_YOL = re.compile(r"(?<!\S)(?:[A-Za-z]:[\\/]|/)\S+")

_lock = threading.RLock()
_holds: dict[str, dict[str, Any]] = {}  # normalized path -> {session, name, title, copy, shown}
_seen: dict[str, int] = {}  # session id -> next event number to read
_open_calls: dict[tuple[str, Any], str] = {}  # (session id, tool call id) -> the path it writes
_watcher: threading.Thread | None = None


def reset() -> None:
    with _lock:
        _holds.clear()
        _seen.clear()
        _open_calls.clear()


def _copies(store: Any) -> Path:
    root = getattr(store, "root", None)
    d = Path(root) / "dosya-kilit" if root else Path(tempfile.gettempdir()) / "ellipix-dosya-kilit"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _base(store: Any, o: Any) -> str:
    """The folder a relative path of this session means: its card's project folder, else the work folder."""
    from pano_core import dispatch  # noqa: PLC0415 - dispatch reaches this module through the panel

    if o.kart:
        k = next((c for c in oku(store, "kartlar", []) if isinstance(c, dict) and c.get("id") == o.kart), None)
        if k and dispatch.card_folder(store, k):
            return dispatch.card_folder(store, k)
    return str(dispatch.CALISMA_KLASORU() or "") if dispatch.CALISMA_KLASORU else ""


def _path(base: str, shown: str) -> str:
    """The one spelling of a file on this computer (Windows: case and slashes do not matter)."""
    return os.path.normcase(os.path.realpath(os.path.join(base, shown)))


def _short(base: str, path: str) -> str:
    """What the person reads: the path inside the work folder, never the whole path of this computer."""
    try:
        rel = os.path.relpath(path, os.path.normcase(os.path.realpath(base))) if base else ""
    except ValueError:  # another drive
        rel = ""
    return rel.replace("\\", "/") if rel and not rel.startswith("..") else os.path.basename(path)


def _title(store: Any, o: Any) -> str:
    if o.kart:
        k = next((c for c in oku(store, "kartlar", []) if isinstance(c, dict) and c.get("id") == o.kart), None)
        if k:
            return str(k.get("baslik") or "")
    e = next((e for e in o.olaylar if e.get("tur") in ("is_ozet", "kisi")), {})
    return TAM_YOL.sub(lambda m: os.path.basename(m[0]), str(e.get("baslik") or e.get("metin") or ""))[:80]


def _keep_copy(store: Any, path: str, name: str) -> str:
    """A copy of the file as it is now, beside the desk's data; '' when it is too big or cannot be read."""
    try:
        if os.path.getsize(path) > MAX_COPY:
            return ""
        out = _copies(store) / name
        tmp = out.with_name(out.name + ".tmp")
        shutil.copyfile(path, tmp)
        os.replace(tmp, out)
        return str(out)
    except OSError:
        return ""


def _put_back(copy: str, path: str) -> bool:
    try:
        tmp = path + ".ellipix-tmp"
        shutil.copyfile(copy, tmp)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def _key(path: str) -> str:
    return hashlib.sha256(path.encode("utf-8")).hexdigest()[:24]


def _release_ended() -> None:
    for p, h in list(_holds.items()):
        o = ajan_surucu.OTURUMLAR.get(h["session"])
        if o is None or o.durum in ENDED or o._bitti.is_set():  # noqa: SLF001 - the session's own end flag
            del _holds[p]


def _agent_name(store: Any, o: Any) -> str:
    return str(ajan_surucu.CLILER.get(o.cli, {}).get("ad") or o.cli)


def _wrote(store: Any, o: Any, path: str, shown: str) -> None:
    if not os.path.isfile(path):
        return  # it never landed (a refused call, or text that is no path)
    h = _holds.get(path)
    if h and h["session"] != o.id:
        _conflict(store, o, path, shown, h)
        return
    _holds[path] = {
        "session": o.id,
        "name": _agent_name(store, o),
        "title": _title(store, o),
        "shown": shown,
        "copy": _keep_copy(store, path, f"{_key(path)}-tutan"),
        "at": time.time(),
    }


def _conflict(store: Any, o: Any, path: str, shown: str, h: dict[str, Any]) -> None:
    """A second writer: the holder's version goes back, the newcomer's is kept aside, one row for the person."""
    cid = yeni_id("cak", 8)
    aside = _keep_copy(store, path, f"{cid}-gelen")
    restored = bool(h.get("copy")) and _put_back(h["copy"], path)
    row = {
        "id": cid,
        "date": zaman(),
        "path": path,
        "file": shown,
        "holder": {k: h[k] for k in ("session", "name", "title")},
        "newcomer": {"session": o.id, "name": _agent_name(store, o), "title": _title(store, o)},
        "holder_copy": h.get("copy") or "",
        "newcomer_copy": aside,
        "restored": restored,
        "state": "open",
    }

    def fn(L: list[dict[str, Any]]) -> None:
        for x in L:  # the same two sessions on the same file again: its newest version, the row stays one
            if x.get("state") == "open" and x.get("path") == path and (x.get("newcomer") or {}).get("session") == o.id:
                x.update(date=row["date"], newcomer_copy=aside, restored=restored)
                return
        L.append(row)

    degistir(store, CONFLICTS, [], fn)
    o.ekle("kilit", dosya=shown, tutan=h["name"], geri_kondu=restored)
    olay(store, {"kind": "system", "id": "file_lock"}, "dosya_cakisma", cid, f"{o.cli} on a held file")


def scan(store: Any) -> None:
    """Read the sessions' new events. A write counts when its call ended well (Claude Code reports the call before it
    runs; OpenCode reports both together), so a refused call neither holds nor breaks a hold."""
    with _lock:
        for o in list(ajan_surucu.OTURUMLAR.values()):
            view = o.gorunum(_seen.get(o.id, 0))
            base: str | None = None
            for e in view["olaylar"]:
                if e.get("acik"):
                    continue
                if e["tur"] == "arac" and WRITE_TOOL.match(str(e.get("ad") or "")) and e.get("ozet"):
                    _open_calls[(o.id, e.get("id"))] = str(e["ozet"])
                elif e["tur"] == "arac_sonuc":
                    shown = _open_calls.pop((o.id, e.get("id")), "")
                    if shown and not e.get("hata"):
                        base = _base(store, o) if base is None else base
                        path = _path(base, shown)
                        _wrote(store, o, path, _short(base, path))
            _seen[o.id] = view["sonraki"]
        _release_ended()


def holds() -> list[dict[str, Any]]:
    with _lock:
        return [{"file": h["shown"], "session": h["session"], "name": h["name"]} for h in _holds.values()]


def check(store: Any, o: Any, tool: str, tool_input: dict[str, Any]) -> tuple[bool, str]:
    """Before a write, for an agent whose tool calls the desk can refuse (Claude Code's can_use_tool)."""
    if not WRITE_TOOL.match(tool):
        return True, ""
    shown = ajan_surucu.girdi_ozeti(tool_input)
    if not shown:
        return True, ""
    with _lock:
        _release_ended()
        h = _holds.get(_path(_base(store, o), shown))
    if h and h["session"] != o.id:
        return False, (
            f"{os.path.basename(shown)} is held by another agent working now. Leave it, or wait until it ends."
        )
    return True, ""


def conflicts(store: Any) -> list[dict[str, Any]]:
    """The open rows, for the screen: names and the short file name, no path of this computer."""
    out = []
    for x in oku(store, CONFLICTS, []):
        if isinstance(x, dict) and x.get("state") == "open":
            out.append(
                {
                    "id": x["id"],
                    "date": x.get("date"),
                    "file": x.get("file"),
                    "holder": x.get("holder"),
                    "newcomer": x.get("newcomer"),
                    "restored": bool(x.get("restored")),
                    "can_swap": bool(x.get("newcomer_copy")),
                }
            )
    return out[-SHOWN:]


def choose(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The person's answer: keep the holder's version (already in place) or put the newcomer's in. The other version
    stays in the desk's folder; only the id comes from the request, the paths are the desk's own record."""
    insan_sart(actor, "settle a file conflict")
    cid, keep = str(req.get("id") or ""), str(req.get("keep") or "")
    if keep not in ("holder", "newcomer"):
        raise Hata("INVALID_INPUT", "keep: holder | newcomer.", field="keep")

    with _lock:
        row = next((x for x in oku(store, CONFLICTS, []) if isinstance(x, dict) and x.get("id") == cid), None)
        if row is None or row.get("state") != "open":
            raise Hata("NOT_FOUND", "No open conflict with this id.", field="id")
        if keep == "newcomer" and not (row.get("newcomer_copy") and _put_back(row["newcomer_copy"], row["path"])):
            raise Hata("SCOPE_DENIED", "That version could not be put in place; the file was not changed.")
        if keep == "holder" and not row.get("restored") and row.get("holder_copy"):
            _put_back(row["holder_copy"], row["path"])  # it could not go back at the time (the file was in use)
        if keep == "newcomer":  # the chosen version is the file now: a holder that writes again would bring a new row
            _holds.pop(row["path"], None)

        def fn(L: list[dict[str, Any]]) -> None:
            for x in L:
                if x.get("id") == cid:
                    x.update(state="settled", keep=keep, settled=zaman())

        degistir(store, CONFLICTS, [], fn)
    olay(store, actor, "dosya_cakisma_karar", cid, f"keep {keep}")
    return zarf({"id": cid, "keep": keep, "conflicts": conflicts(store)})


def start_watcher(store: Any, every: float = 0.5) -> None:
    """The lock works whether or not anyone looks at the panel; one thread per process, idle reads only."""
    global _watcher  # noqa: PLW0603

    def run() -> None:
        while True:
            time.sleep(every)
            try:
                scan(store)
            except Exception:  # noqa: BLE001, S110 - one bad read never ends the watcher; the next scan reads again
                pass

    if _watcher is None:
        _watcher = threading.Thread(target=run, daemon=True, name="file-lock")
        _watcher.start()
