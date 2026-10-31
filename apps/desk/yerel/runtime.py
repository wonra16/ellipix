"""Local runtime: where the data lives, which port, start/stop of the desk server, backup.

Data folder: ROTA_DATA_DIR, else the folder saved by `ellipix start --data`, else the platform default
(Windows: an install with %LOCALAPPDATA%/Ellipix/veri keeps it, a new one gets Documents/Ellipix; macOS
~/Library/Application Support/Ellipix, Linux $XDG_DATA_HOME/ellipix; the RotaHQ folder of an install from before
the rename moves there once, see move_home).
Standard library only (platformdirs would add a dependency for the same three lines).
The server listens on 127.0.0.1 only. Where the MCP server is installed (the portable package), `start` also runs
it over Streamable HTTP on 127.0.0.1:7798 (the address `ellipix connect --local` writes into the agent), pointed at
the desk.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from rota_shared import dot_path, ortam

DESK = Path(__file__).resolve().parents[1]
SAMPLE = DESK / "sample"
DEFAULT_PORT = 7860
STATE_FILE = "ellipix-calisiyor.json"  # pid + port of the running server, inside the data folder
LEGACY_STATE_FILE = "rotahq-calisiyor.json"  # the same note from a desk of before the rename (read, never written)
BACKUP_DIR = "yedekler"
MCP_PORT = 7798  # packages/connect DEFAULT_LOCAL
START_TRIES = 3  # a desk that lost its picked port to another starting desk tries the next free one
START_LOCK = ".baslatiliyor"
START_LOCK_WAIT = 90.0  # longer than a whole start: the desk's and the MCP server's waits, every try
# A file name in platform_home(), never in a data folder (backups and exports carry those). Tur 2a: a new file, so the
# key Tur 1 wrote into agent settings files is dead (401); the new one never leaves Ellipix's own processes.
TOKEN_FILE = "yerel-ajan-anahtari-2"  # noqa: S105
KEYS_DIR = "anahtarlar"  # one key per connection (packages/connect newConnection); "Undo" moves it to anahtarlar/iptal


HOME_NAME = "Ellipix"
LEGACY_NAME = "RotaHQ"  # the product's first name: the per-user folder before the rename
MOVED_FILE = "TASINDI.json"  # left in the old folder by move_home(): where everything went (launchers follow it)


def _home(name: str) -> Path:
    if os.environ.get("ELLIPIX_HOME"):  # tests, a sandbox: as for the agents' folders (ajan_bagla._home), nothing real
        return Path(os.environ["ELLIPIX_HOME"]) / name
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / name
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / name
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / name.lower()


def legacy_home() -> Path:
    return _home(LEGACY_NAME)


def _is_home(p: Path) -> bool:
    """A folder the desk has used: the Windows installer puts the program in the same per-user folder first, so the
    folder existing is not enough (audit 28 Eki)."""
    return (p / "config.json").exists() or (p / "veri").exists()


def platform_home() -> Path:
    """Per-user app folder for the platform; also holds config.json (the chosen data folder). Until move_home() has
    run, a computer with only the old RotaHQ folder keeps using it, so a desk never opens on an empty new folder."""
    new = _home(HOME_NAME)
    if _is_home(new):
        return new
    old = legacy_home()
    return old if old.is_dir() else new


def _old_desk_running(old: Path) -> bool:
    """A desk (or its agent bridge) started from the old folder is still running: its files must not move now."""
    cfg: dict[str, Any] = {}
    try:
        cfg = dict(json.loads((old / "config.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    for d in {Path(cfg["data_dir"]) if cfg.get("data_dir") else old / "veri", old / "ornek"}:
        st = _state(d)
        pids = [int(p) for p in (st.get("pid"), st.get("mcp_pid")) if str(p or "").isdigit()]
        if any(pid_alive(p) for p in pids) or (st.get("port") and alive(int(st["port"]))):
            return True
    return False


def move_home() -> str:
    """Once, after the rename: the old per-user folder (RotaHQ) is copied whole to the new one (Ellipix) and the old
    one stays as it was, as a backup, with a TASINDI.json note saying where everything went. Only while no desk of
    the old folder runs; then the next start tries again (platform_home() keeps the old folder meanwhile).
    Returns "tasindi", "calisiyor" or "" (nothing to do)."""
    new, old = _home(HOME_NAME), legacy_home()
    if _is_home(new) or not old.is_dir() or (old / MOVED_FILE).exists():
        return ""
    if _old_desk_running(old):
        return "calisiyor"
    tmp = new.with_name(new.name + ".tasiniyor")  # a copy cut short (power off) is completed on the next start
    shutil.copytree(old, tmp, symlinks=True, dirs_exist_ok=True)
    cfg_file = tmp / "config.json"
    try:
        cfg = dict(json.loads(cfg_file.read_text(encoding="utf-8"))) if cfg_file.exists() else {}
        saved, base = str(cfg.get("data_dir") or ""), str(old)
        inside = os.path.normcase(saved).startswith(os.path.normcase(base) + os.sep)
        # a data folder in the old one moves with it
        if saved and (inside or os.path.normcase(saved) == os.path.normcase(base)):
            cfg["data_dir"] = str(new) + saved[len(base) :]
        # Tur 22 fix 8: the copied work is not taken as the person's new start; the first open asks once
        # (start clean / bring all / let me pick, hesap/temiz.py) before it counts
        cfg["baslangic_sor"] = True
        cfg_file.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    except (OSError, ValueError):
        pass
    if new.exists():  # the installer laid the program here first: the work goes in beside it, config.json last
        for p in sorted(tmp.iterdir(), key=lambda p: p.name == "config.json"):
            if not (new / p.name).exists():  # never over the new program's own files
                os.replace(p, new / p.name)
        shutil.rmtree(tmp, ignore_errors=True)  # only what the new program already has; the old folder keeps it all
    else:
        os.replace(tmp, new)
    note = {"nereye": str(new), "tarih": dt.datetime.now().isoformat(timespec="seconds")}
    (old / MOVED_FILE).write_text(json.dumps(note, ensure_ascii=False), encoding="utf-8")
    return "tasindi"


def _config_path() -> Path:
    return platform_home() / "config.json"


def read_config() -> dict[str, Any]:
    try:
        return dict(json.loads(_config_path().read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return {}


def save_config(**values: Any) -> None:
    cfg = {**read_config(), **values}
    _config_path().parent.mkdir(parents=True, exist_ok=True)
    _config_path().write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")


# An update stops and starts the desk; the updater carries the person's cookie key (in memory, never a file) to the
# new desk, so the open page stays signed in and keeps what is typed (hata avi: restart, guncelleme 401).
HUMAN_KEY_ENV = "ROTA_INSAN_SIRRI"
# the secrets the desk reads from its environment (operator settings): passed to the desk only, by name (d9)
DESK_ENV_SECRETS = (HUMAN_KEY_ENV, "ROTA_GOOGLE_CLIENT_SECRET", "ROTA_GOOGLE_API_KEY", "RADAR_OPENALEX_KEY")


def local_token() -> str:
    """The local agent key (Tur 1, audit 1c): made on first start, readable only by this user, never shown on screen.
    The desk counts a script without it as a stranger, not an agent; our own MCP server and the agent entry that
    "Connect" writes carry it."""
    f = platform_home() / TOKEN_FILE
    try:
        old = f.read_text(encoding="utf-8").strip()
        if len(old) >= 32:
            return old
    except OSError:
        pass
    import secrets  # noqa: PLC0415

    f.parent.mkdir(parents=True, exist_ok=True)
    key = secrets.token_urlsafe(32)
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # owner-only on POSIX; %LOCALAPPDATA% is per user
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(key)
    return key


def documents_dir() -> Path:
    """The person's Documents folder: Windows' known folder (it follows a OneDrive move), else ~/Documents."""
    if os.environ.get("ELLIPIX_HOME"):  # tests, a sandbox: nothing real
        return Path(os.environ["ELLIPIX_HOME"]) / "Documents"
    if sys.platform == "win32":
        try:
            import ctypes  # noqa: PLC0415 - Windows only
            import uuid  # noqa: PLC0415

            guid = (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID("FDD39AD0-238F-46AF-ADB4-6C85480369C7").bytes_le)
            out = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(out)) == 0:
                found = out.value
                ctypes.windll.ole32.CoTaskMemFree(out)
                if found:
                    return Path(found)
        except (OSError, AttributeError, ValueError):
            pass
    return Path.home() / "Documents"


def projects_root(data: str | Path) -> Path | None:
    """Where new projects get their folder (owner 29 Oct: "in Documents, inside Ellipix"): the folder the person
    chose in Settings, else Documents/Ellipix for the person's own workspace. None: another data folder (a sample,
    a test, a portable copy) keeps its projects inside it, as before."""
    chosen = read_config().get("projects_root")
    if chosen:
        return Path(str(chosen))
    try:
        own = Path(data).resolve() == data_dir().resolve()
    except OSError:
        own = False
    return documents_dir() / "Ellipix" if own else None


def data_dir(override: str | None = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    env = os.environ.get("ROTA_DATA_DIR")
    if env:
        return Path(env).expanduser().resolve()
    saved = read_config().get("data_dir")
    if saved:
        return Path(saved)
    old = platform_home() / "veri"
    if old.exists() or sys.platform != "win32":
        return old  # an install that already has its data keeps it where it is (owner, 28 Eki: never moved)
    # a new Windows install: the work lives where the person finds it (Documents\Ellipix, projects in projeler\),
    # remembered once so the desk, the launcher and `connect` (cfg.data_dir) agree from now on
    new = (documents_dir() if os.environ.get("ELLIPIX_HOME") else Path.home() / "Documents") / HOME_NAME
    save_config(data_dir=str(new))
    return new


class DataProblem(SystemExit):
    """The data folder cannot open as it is: a sentence for the person (TR/EN, hesap/messages.json), never a trace.

    ``onceki`` is the last whole workspace beside it (a ``.onceki-`` folder an import or restore left) that
    ``repair`` can put back after the person says yes; '' when there is none."""

    def __init__(self, data: Path, onceki: str) -> None:
        from hesap.msg import t

        self.data, self.onceki = data, onceki
        self.text = t("data_half" if onceki else "data_foreign", lang(), klasor=str(data), onceki=onceki)
        super().__init__(self.text)


def lang() -> str:
    import locale

    name = (locale.getlocale()[0] or os.environ.get("LANG") or "tr").lower()
    return "tr" if name.startswith(("tr", "turkish")) else "en"


def last_whole(data: Path) -> str:
    """The newest ``<data>.onceki-*`` folder that holds a whole workspace (its KOPYA.json), or ''."""
    found = [p for p in data.parent.glob(data.name + ".onceki-*") if (p / "KOPYA.json").is_file()]
    return str(max(found, key=lambda p: p.stat().st_mtime)) if found else ""


def repair(data: Path) -> dict[str, Any]:
    """After the person's yes: the half-filled folder goes aside (``.yarim-``), the last whole workspace comes back.
    All or nothing, nothing deleted."""
    from hesap import backup

    if (data / "KOPYA.json").is_file():
        return {"onarildi": False}
    onceki = last_whole(data)
    if not onceki:
        raise DataProblem(data, "")
    half = backup.move_aside(str(data), "yarim")
    try:
        backup._rename_all(onceki, str(data), sorted(os.listdir(onceki)))  # noqa: SLF001 - the same all-or-nothing
    except OSError:
        if half:
            backup._rename_all(half, str(data), sorted(os.listdir(half)))  # noqa: SLF001
            os.rmdir(half)
        raise
    os.rmdir(onceki)
    return {"onarildi": True, "geri_gelen": onceki, "yarim": half}


def _own(mark: Path) -> None:
    """0.2.0 marked an imported or restored workspace "owner" (the read-only copy kind of snapshot.py), so the person's
    own desk opened read-only: copy strip, scans and Add to canvas off (23 Eki). In the local install it is theirs."""
    try:
        m = json.loads(mark.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if m.get("kind") == "owner" and m.get("kaynak") in ("klasor", "yedek") and not m.get("live"):
        mark.write_text(json.dumps({**m, "kind": "yerel"}, ensure_ascii=False), encoding="utf-8")


def ensure_data(data: Path, sample: bool = False) -> bool:
    """First start: an empty, real workspace (the first run opens there); `sample` copies the made-up sample instead.
    The server needs the KOPYA.json marker either way. True if seeded."""
    mark = data / "KOPYA.json"
    if mark.is_file():
        _own(mark)
        return False
    if data.exists() and any(p.name != START_LOCK for p in data.iterdir()):  # the start's own lock is not their file
        raise DataProblem(data, last_whole(data))
    if sample:
        shutil.copytree(SAMPLE, data, dirs_exist_ok=True)
    else:
        data.mkdir(parents=True, exist_ok=True)
        (data / "radar").mkdir(exist_ok=True)  # the Radar is on from the first start (sources come with the first scan)
        mark = {"kind": "yerel", "date": dt.datetime.now().isoformat(timespec="seconds")}
        (data / "KOPYA.json").write_text(json.dumps(mark), encoding="utf-8")
    return True


def memory_dir(data: Path) -> Path:
    """The person card and the agent's memory: one place, inside the data folder (karar #352, Tur 2a adim 2). The
    desk, the MCP server and the agent hooks (packages/deneyim/hooks, which find the data folder the same way) read
    it."""
    return data / "hafiza"


def old_memory_dir() -> Path:
    return Path(dot_path(Path(os.environ.get("ELLIPIX_HOME") or Path.home()), "memory"))


def move_old_memory(data: Path) -> bool:
    """Once: the memory the hooks kept in ~/.ellipix/memory (~/.rotahq/memory before the rename) before #271 is copied
    in. Nothing is deleted there, and a file already in the data folder is never overwritten. True if it copied."""
    new, old = memory_dir(data), old_memory_dir()
    mark = new / ".tasindi.json"
    if mark.is_file() or not old.is_dir() or old.resolve() == new.resolve():
        return False
    for f in sorted(old.rglob("*")):
        dest = new / f.relative_to(old)
        if f.is_file() and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
    new.mkdir(parents=True, exist_ok=True)
    mark.write_text(json.dumps({"kaynak": str(old), "tarih": dt.datetime.now().isoformat(timespec="seconds")}), "utf-8")
    return True


def sample_dir() -> Path:
    """The sample workspace's own folder, beside the person's data and never mixed with it."""
    return platform_home() / "ornek"


PRIVATE_DIR = "gizli"
_PROJECT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


def private_dir(project_id: str, data: Path | None = None) -> Path:
    """The private layer of one project (#383 sec. 3): platform_home()/gizli/<project id>/. It is outside the data
    folder, so backups, exports and cloud sync (which carry the data folder) never take it; refused when a chosen data
    folder would contain it."""
    if not _PROJECT_ID.fullmatch(project_id or ""):
        raise ValueError("project id: letters, digits, - and _ only")
    d = platform_home() / PRIVATE_DIR / project_id
    shared = (data or data_dir()).resolve()
    if d.resolve().is_relative_to(shared):
        raise ValueError("the data folder contains the private folder; pick another data folder")
    d.mkdir(parents=True, exist_ok=True)
    return d


def start_sample() -> dict[str, Any]:
    """The made-up sample on its own desk (own folder, own port, no MCP server): "Look at the sample first"."""
    return start(sample_dir(), sample=True, mcp=False)


def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # the same rule the desk binds with (server.py allow_reuse_address): on Linux a port a stopped desk left in
        # TIME_WAIT is free for it, so a desk started again keeps its address (signed_in_url)
        if sys.platform != "win32":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            return False
    # Windows lets 127.0.0.1:port bind while another program listens on all addresses there; our client then
    # talked to it (CI: a 401 from someone else's server on 7798), so a port that answers is never free
    return not _listening(port)


def pick_port(preferred: int = DEFAULT_PORT) -> int:
    for p in range(preferred, preferred + 50):
        if port_free(p):
            return p
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _state(data: Path) -> dict[str, Any]:
    for name in (STATE_FILE, LEGACY_STATE_FILE):  # a desk of before the rename may still be running on this folder
        try:
            return dict(json.loads((data / name).read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return {}


def note_running(data: Path, port: int) -> None:
    """A desk notes itself once its port is bound, however it was started: `running` reads this note, and without it
    "Bagla" opened a second desk over the same data folder (G7, G34; seen by real click 31 Oct)."""
    if running(data):
        return  # the first desk on this folder stays the one others find
    info = {"pid": os.getpid(), "port": port, "url": url_of(port), "started": dt.datetime.now().isoformat()}
    (data / STATE_FILE).write_text(json.dumps(info), encoding="utf-8")


def pid_alive(pid: int) -> bool:
    """Is this process still running (Windows: not exited; elsewhere: signal 0)."""
    if sys.platform == "win32":
        import ctypes

        k = ctypes.windll.kernel32  # type: ignore[attr-defined]
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True  # it exists, owned by someone else
    except OSError:
        return False
    return True


def url_of(port: int) -> str:
    return f"http://127.0.0.1:{port}/v2"


def alive(port: int, timeout: float = 0.5) -> bool:
    try:
        with urllib.request.urlopen(url_of(port), timeout=timeout) as r:  # noqa: S310 - loopback only
            return bool(r.status == 200)
    except OSError:
        return False


def fingerprint(data: Path | str) -> str:
    """A short hash of the data folder (no path leaves the desk); server.py answers it at /api/v2/kimlik."""
    return hashlib.sha256(os.path.realpath(str(data)).lower().encode("utf-8")).hexdigest()[:16]


def ours(port: int, data: Path, timeout: float = 1.0) -> bool:
    """Is the desk on this port the one for this data folder? Another program, or another desk (a test desk, the
    sample), can hold the port the state file remembers; joining it would show someone else's workspace."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v2/kimlik", timeout=timeout) as r:  # noqa: S310
            return bool(json.loads(r.read(4096)).get("veri") == fingerprint(data))
    except (OSError, ValueError, AttributeError):  # HTTPError too: a 404 is any web server, not proof it is our desk
        return False


def running(data: Path) -> dict[str, Any] | None:
    st = _state(data)
    return st if st.get("port") and alive(int(st["port"])) and ours(int(st["port"]), data) else None


@contextmanager
def _one_at_a_time(data: Path) -> Iterator[None]:
    """One start or stop per data folder. The desk notes itself before its MCP server is up: a second caller stopping
    it there made the first start it again, and two desks and two MCP servers stayed behind; the state file named one,
    so an update could not move the program files (31 Oct). A lock left by a crash, or a long wait, never blocks."""
    lock = data / START_LOCK
    end = time.monotonic() + START_LOCK_WAIT
    held = False
    while data.is_dir() and time.monotonic() < end:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            held = True
            break
        except (FileExistsError, PermissionError):  # Windows says PermissionError while the holder is letting go
            try:
                if time.time() - lock.stat().st_mtime > START_LOCK_WAIT:
                    lock.unlink(missing_ok=True)
                    continue
            except FileNotFoundError:  # no holder to wait for: a folder we may not write, or the holder just left
                end = min(end, time.monotonic() + 2)
            except OSError:
                pass
            time.sleep(0.2)
        except OSError:  # a full disk: the start's own error says it better
            break
    try:
        yield
    finally:
        if held:
            with contextlib.suppress(OSError):  # a virus scan holding it must not fail a start that worked
                lock.unlink(missing_ok=True)


def start(
    data: Path, port: int | None = None, wait: float = 20.0, sample: bool = False, mcp: bool = True, kapi: str = ""
) -> dict[str, Any]:
    """Start the desk server in the background (or return the one already running on this data folder).

    ``kapi`` = who opened it ("masaustu" = the app window, which stops it when it closes; "" = `ellipix start`)."""
    data.mkdir(parents=True, exist_ok=True)
    with _one_at_a_time(data):
        return _start(data, port, wait, sample, mcp, kapi)


def _start(data: Path, port: int | None, wait: float, sample: bool, mcp: bool, kapi: str) -> dict[str, Any]:
    current = running(data)
    if current:
        return {**current, **(_ensure_mcp(data, current) if mcp else {}), "already": True}
    seeded = ensure_data(data, sample)
    if not sample:
        move_old_memory(data)
    # the sample never starts on the person's own port: with their desk closed it would come back on the sample
    want = port or (DEFAULT_PORT + 1 if sample else DEFAULT_PORT)
    import secrets  # noqa: PLC0415

    window_key = secrets.token_urlsafe(32)  # Tur 2a: only this caller gets it (in memory, never in the state file)
    for _ in range(START_TRIES):
        port = pick_port(want)
        proc = _spawn_desk(data, port, sample, window_key)
        # the MCP server starts alongside the desk: the person waits for the slower one, not both
        early = _spawn_mcp(data, port) if mcp else None
        end = time.monotonic() + wait
        while time.monotonic() < end and proc.poll() is None:
            # a port picked free can be taken before our desk binds it (another desk starting at the same moment,
            # a test run beside this one): only the desk that serves this data folder counts as started
            if alive(port) and ours(port, data):
                info = {"pid": proc.pid, "port": port, "url": url_of(port), "started": dt.datetime.now().isoformat()}
                info |= {"kapi": kapi} if kapi else {}
                info |= _ensure_mcp(data, info, early) if mcp else {}
                if not mcp:
                    (data / STATE_FILE).write_text(json.dumps(info), encoding="utf-8")
                return {**info, "seeded": seeded, "already": False, "pencere": window_key}
            time.sleep(0.2)
        exited = proc.poll() is not None
        proc.kill()
        if early:
            early[0].kill()
        if not exited:
            break  # it runs but never answered for this folder: a new port will not help
    tail = (data / "ellipix-sunucu.log").read_text(encoding="utf-8", errors="replace")[-1500:]
    raise RuntimeError(f"desk did not start on port {port}:\n{tail}")


def _spawn_desk(data: Path, port: int, sample: bool, window_key: str) -> subprocess.Popen[bytes]:
    log = open(data / "ellipix-sunucu.log", "ab")  # noqa: SIM115 - handed to the child process
    proc = subprocess.Popen(  # noqa: S603 - our own server, fixed argv
        [
            _py(),
            "-I",
            str(kod(DESK / "server.py")),
            "--data",
            str(data),
            "--port",
            str(port),
            "--host",
            "127.0.0.1",
        ],
        stdout=log,
        stderr=log,
        stdin=subprocess.DEVNULL,
        env={
            # d9: our settings and the keys the desk itself reads from the environment, never another program's key
            **ortam.temiz(kendi=True, gecir=DESK_ENV_SECRETS),
            # the person card in one place: <data>/hafiza, the same folder the agent hooks find (Tur 2a adim 2)
            "ELLIPIX_MEMORY_DIR": str(memory_dir(data)),
            "PYTHONUTF8": "1",
            "ROTA_AGENT_TOKEN": "" if sample else local_token(),  # the sample desk (spawned by the desk) has none
            "ROTA_PENCERE": window_key,
            # Tur 2a step 8: "Ata > Claude Code" leaves a note here for the agent's session hook (not on the sample)
            **({} if sample else {"ROTA_KUYRUK": str(platform_home() / "kuyruk")}),
        },
        start_new_session=True,
    )
    log.close()
    return proc


def signed_in_url(data: Path, info: dict[str, Any], **start_kw: Any) -> str:
    """The desk's address with a one-time opening ticket: the person's cookie comes only this way (Tur 2a, f).
    Only whoever started a desk holds its window key; for a desk someone else started (an earlier window that
    crashed, `ellipix start`) the desk starts again, so the opener always holds the key it signs with."""
    from pano_core import kimlik  # noqa: PLC0415

    if not info.get("pencere"):
        stop(data)
        info = start(
            data, **{"port": info.get("port"), **start_kw}
        )  # same address: an open tab or bookmark still works
    return f"{info['url']}?giris={kimlik.ticket(str(info['pencere']))}"


BIN_FILES = (  # Tur 2a d.1: what the agents' entries and hooks run, at a path no update moves or locks
    ("packages/connect/bin/ellipix.mjs", "ellipix.mjs"),
    ("packages/connect/bin/rota-tools.json", "rota-tools.json"),
    ("packages/deneyim/hooks/ellipix_hook.mjs", "ellipix_hook.mjs"),
    # the names agent entries and hooks from before the rename run: thin bridges to the two above
    ("packages/connect/bin/rotahq.mjs", "rotahq.mjs"),
    ("packages/deneyim/hooks/rotahq_hook.mjs", "rotahq_hook.mjs"),
    ("node/node.exe", "node.exe"),
)


def install_bin(root: Path) -> Path:
    """Copy the launcher, its tool list, the hook script and (in the package) node.exe to <platform home>/bin. Agents
    run them from there, so a new version in the program folder never breaks their entry and an open agent never locks
    the program files an update swaps. Same file: nothing copied; a copy in use stays as it is (the next start retries).
    """
    import filecmp  # noqa: PLC0415

    for home in reversed(_homes()):
        dest = home / "bin"
        dest.mkdir(parents=True, exist_ok=True)
        for rel, name in BIN_FILES:
            src, out = root / rel, dest / name
            if not src.is_file() or (out.is_file() and filecmp.cmp(src, out, shallow=True)):
                continue
            tmp = out.with_name(name + ".yeni")
            try:
                shutil.copy2(src, tmp)
                os.replace(tmp, out)
            except OSError:
                tmp.unlink(missing_ok=True)
    return dest  # platform_home()'s, the last one


def kod(path: Path) -> Path:
    """Our own code ships as .pyc in the packages (defter #310): the .py in the repository, the .pyc beside it there."""
    path = Path(path)
    return path if path.exists() or not path.with_suffix(".pyc").exists() else path.with_suffix(".pyc")


def _py() -> str:
    """pythonw on Windows: no console, so closing the window that started Ellipix does not stop the servers."""
    w = Path(sys.executable).with_name("pythonw.exe")
    return str(w) if sys.platform == "win32" and w.is_file() else sys.executable


def _listening(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _spawn_mcp(data: Path, desk_port: int) -> tuple[subprocess.Popen[bytes], int] | None:
    if importlib.util.find_spec("rota_mcp") is None:
        return None
    port = pick_port(MCP_PORT)
    log = open(data / "ellipix-mcp.log", "ab")  # noqa: SIM115 - handed to the child process
    proc = subprocess.Popen(  # noqa: S603 - our own MCP server, fixed argv
        [_py(), "-I", "-m", "rota_mcp", "--http", f"127.0.0.1:{port}"],
        stdout=log,
        stderr=log,
        stdin=subprocess.DEVNULL,
        env={
            **ortam.temiz(kendi=True),  # d9: no key reaches the MCP server but the two below (never the cookie key)
            "PYTHONUTF8": "1",
            "ROTA_URL": f"http://127.0.0.1:{desk_port}",
            # Tur 1: the agent sees every tool of the local desk (canvas proposals, person card, notes, new work),
            # and both ways carry the local key (agent -> MCP, MCP -> desk)
            "ROTA_TOOLSETS": "pano,ag",  # ag: the MCP network tools (#386)
            "ROTA_TOOLS_LAZY": "0",  # the launcher says the list never changes: a tool left off it stays uncallable
            "ROTA_TOKEN": local_token(),
            "ROTA_HTTP_TOKEN": local_token(),
            "ROTA_ANAHTARLAR": str(platform_home() / KEYS_DIR),  # Tur 2a: each agent connection's own key
        },
        start_new_session=True,
    )
    log.close()
    return proc, port


def _stop_mcp(mcp: dict[str, Any]) -> None:
    try:
        os.kill(int(mcp["mcp_pid"]), signal.SIGTERM)
    except (OSError, ValueError, KeyError):
        pass
    for _ in range(25):
        if not _listening(int(mcp.get("mcp_port") or 0)):
            break
        time.sleep(0.2)


def _ensure_mcp(
    data: Path, info: dict[str, Any], early: tuple[subprocess.Popen[bytes], int] | None = None, wait: float = 20.0
) -> dict[str, Any]:
    """The MCP server next to the desk (same lifetime); saves the state file. Nothing when it is not installed."""
    mcp = {k: info[k] for k in ("mcp_pid", "mcp_port", "mcp_url", "mcp_anahtar") if k in info}
    if mcp and not info.get("mcp_anahtar"):  # started by an older version without the local key: replace it
        _stop_mcp(mcp)
        mcp = {}
    # a cold start is slow: a second server beside it lost the first one's address, and the first ran on with no one
    # to stop it (the state file names only the last); one that never answers is replaced, not joined
    if not early and not (mcp and wait_mcp(mcp, wait)):
        if mcp:
            _stop_mcp(mcp)
        early = _spawn_mcp(data, int(info["port"]))
    if not early:
        _save_state(data, {**info, **mcp})
        return mcp
    proc, port = early
    end = time.monotonic() + wait
    while time.monotonic() < end and proc.poll() is None and not _listening(port):
        time.sleep(0.2)
    # a slow first start (cold disk, antivirus scan) keeps going: the address is saved, wait_mcp waits for it.
    # A server that exited leaves no address; the connect command then points at ellipix-mcp.log.
    mcp = (
        {"mcp_pid": proc.pid, "mcp_port": port, "mcp_url": f"http://127.0.0.1:{port}", "mcp_anahtar": True}
        if proc.poll() is None
        else {}
    )
    if not alive(int(info["port"])):  # the desk stopped meanwhile (the window closed): no bridge left behind
        proc.kill()
        return {}
    _save_state(data, {**info, **mcp})
    return mcp


MCP_POINTER = "masa-adresi.json"  # where agents' launchers find the running desk's MCP address (Tur 2a d.1)


def _save_state(data: Path, info: dict[str, Any]) -> None:
    """The state file, and for the person's own desk (not the sample) the address the launcher reads at every call:
    a desk started with any data folder (`--data`, a moved folder) is found, and a moved port never breaks it."""
    (data / STATE_FILE).write_text(json.dumps(info), encoding="utf-8")
    if info.get("mcp_url") and data.resolve() != sample_dir().resolve():
        pointer = platform_home() / MCP_POINTER
        pointer.parent.mkdir(parents=True, exist_ok=True)
        pointer.write_text(json.dumps({"mcp_url": info["mcp_url"], "veri": str(data)}), encoding="utf-8")


def _homes() -> list[Path]:
    """platform_home(), and the old RotaHQ folder after the move: agent entries written before the rename still run
    the launcher and hooks from its bin/, so that bin/ gets the current ones (they follow TASINDI.json to the new
    folder). Only bin/ is written there; the rest of the old folder stays as the backup it is."""
    old = legacy_home()
    return [platform_home(), *([old] if (old / MOVED_FILE).is_file() and old != platform_home() else [])]


def wait_mcp(info: dict[str, Any], wait: float = 60.0) -> bool:
    """True once the recorded MCP server answers on its port."""
    end = time.monotonic() + wait
    while not _listening(int(info["mcp_port"])):
        if time.monotonic() > end:
            return False
        time.sleep(0.2)
    return True


def stop(data: Path) -> bool:
    if data.resolve() != sample_dir().resolve():
        stop(sample_dir())  # the sample desk runs from the same program files (the updater swaps them)
    with _one_at_a_time(data):
        st = _state(data)
        pid = st.get("pid")
        if not pid:
            return False
        for p in (pid, st.get("mcp_pid")):
            try:
                if p:
                    os.kill(int(p), signal.SIGTERM)  # TerminateProcess on Windows
            except OSError:
                pass
        for _ in range(25):
            if not alive(int(st["port"])) and not (st.get("mcp_port") and _listening(int(st["mcp_port"]))):
                break
            time.sleep(0.2)
        (data / STATE_FILE).unlink(missing_ok=True)
        (data / LEGACY_STATE_FILE).unlink(missing_ok=True)
    return True


def backup(data: Path, dest: Path | None = None) -> Path:
    """Zip the data folder (without earlier backups and the server log) into <data>/yedekler/."""
    dest = dest or data / BACKUP_DIR
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / f"ellipix-{dt.datetime.now():%Y%m%d-%H%M%S}.zip"
    skip = {BACKUP_DIR, STATE_FILE, LEGACY_STATE_FILE, START_LOCK, "ellipix-sunucu.log", "rotahq-sunucu.log"}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(data.rglob("*")):
            rel = p.relative_to(data)
            if p.is_file() and rel.parts[0] not in skip and p != out and p.name != "corrections.jsonl":
                z.write(p, rel.as_posix())
    return out
