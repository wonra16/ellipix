"""Updates of the portable desk (docs/updates.md): check, backup first, checked download, swap, migrate, rollback.

    ellipix update check | apply | rollback        ellipix migrate

Only the portable package updates itself (a folder with Ellipix.cmd + surum.json; RotaHQ.cmd before the rename).
Everything old is archived, never deleted: the old program in <package>/_eski/<version>/, a failed new program in
<package>/_eski/basarisiz-*, the data backup in <platform home>/guncelleme/<time>/, the data a failed version left in
<data>.onceki-<time>.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from rota_shared import SERVER, ortam

from yerel import runtime

DESK = Path(__file__).resolve().parents[1]
GOC = Path(__file__).resolve().parent / "goc"  # NNNN_name.py, each with run(data: Path) -> None
LOG_FILE = "guncelleme.json"  # in the data folder: {"veri_surumu": n, "gecmis": [...]}
PACKAGE_PARTS = (
    "app",
    "python",
    "node",
    "packages",
    "Ellipix.cmd",
    "Ellipix-Baglan.cmd",
    "Ellipix-Paketi-Geri-Al.cmd",
    # the same launchers under the name before the rename: a 0.3.x updater needs them (packaging/windows/portable.py)
    "RotaHQ.cmd",
    "RotaHQ-Baglan.cmd",
    "RotaHQ-Paketi-Geri-Al.cmd",
    "BENI-OKU.txt",
    "surum.json",
)
HEALTH_SECONDS = 30.0
# The release channel (deploy/indir-yayin.sh). surum.json there is public on purpose (version, SHA256, notes, zip
# address; no secret); the zip needs the person's account token, sent only to that same host.
DEFAULT_UPDATE_URL = SERVER + "/indir/surum.json"
AGENT = "Ellipix-Desk (+https://getrotahq.com)"  # Cloudflare in front of the beta refuses Python-urllib (1010)


class UpdateError(Exception):
    pass


def package_root() -> Path | None:
    root = DESK.parents[1]  # <package>/app/desk
    return root if _launcher(root) and (root / "surum.json").is_file() else None


def _launcher(root: Path) -> bool:
    """A package folder: Ellipix.cmd, or RotaHQ.cmd in one a 0.3.x desk updated itself into (it moves only the names
    it knows, so the new launcher comes with the next update)."""
    return (root / "Ellipix.cmd").is_file() or (root / "RotaHQ.cmd").is_file()


def current(root: Path | None = None) -> dict[str, Any]:
    root = root or package_root()
    if root is None:
        return {"surum": "", "paket": False}
    return {**json.loads((root / "surum.json").read_text(encoding="utf-8")), "paket": True}


def newer(a: str, b: str) -> bool:
    """a > b for dotted versions ("0.1.10" > "0.1.9")."""

    def key(v: str) -> tuple[int, ...]:
        return tuple(int(x) for x in v.split(".") if x.isdigit())

    return key(a) > key(b)


def manifest_url() -> str:
    return os.environ.get("ROTA_UPDATE_URL") or str(runtime.read_config().get("update_url") or DEFAULT_UPDATE_URL)


def _account_token(url: str) -> str:
    """The signed-in account's token, only for the account cloud's own host (never sent anywhere else)."""
    try:
        from hesap import cloud_link

        v = cloud_link._load()
        same = urllib.parse.urlparse(str(v.get("url") or cloud_link.DEFAULT_URL)).hostname
        return str(v.get("jeton") or "") if same and same == urllib.parse.urlparse(url).hostname else ""
    except Exception:  # noqa: BLE001 - no account link means no token, never a failed update check
        return ""


def _get(url: str, limit: int, token: str = "") -> bytes:
    u = urllib.parse.urlparse(url)
    if not (u.scheme == "https" or (u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost"))):
        raise UpdateError("update address must be https")
    req = urllib.request.Request(  # noqa: S310 - scheme checked above
        url, headers={"User-Agent": AGENT, **({"Authorization": f"Bearer {token}"} if token else {})}
    )
    try:
        r = urllib.request.urlopen(req, timeout=60)  # noqa: S310 - scheme checked above
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise UpdateError("sign in first (Account > Sign in): the package download needs your account") from e
        raise
    with r:
        data = bytes(r.read(limit + 1))
    if len(data) > limit:
        raise UpdateError("too large")
    return data


def check(lang: str = "tr") -> dict[str, Any]:
    """{kanal, paket, surum, yeni, notlar, sha256}: never raises (the page shows why)."""
    me = current()
    url = manifest_url()
    out: dict[str, Any] = {"kanal": bool(url), "paket": me["paket"], "surum": me["surum"], "yeni": None}
    if not url or not me["paket"]:  # only the portable package updates itself (uv: `uv tool upgrade ellipix`)
        return out
    for attempt in range(3):  # the tunnel in front of the beta answers 502 for a few seconds now and then
        try:
            m = json.loads(_get(url, 256 * 1024))
            if newer(str(m["surum"]), me["surum"] or "0"):
                notes = m.get("notlar") or {}
                pkg = next(iter((m.get("paket") or {}).values()), {})
                out.update(yeni=str(m["surum"]), notlar=str(notes.get(lang) or notes.get("en") or ""))
                out["giris"] = bool(_account_token(str(pkg.get("url") or url)))  # the zip needs a signed-in account
            out.pop("hata", None)
            break
        except (UpdateError, OSError, ValueError, KeyError, TypeError) as e:
            out["hata"] = type(e).__name__
            if not (isinstance(e, urllib.error.HTTPError) and e.code >= 500 or isinstance(e, urllib.error.URLError)):
                break
            time.sleep(1.5 * (attempt + 1))
    return out


# ---------------------------------------------------------------- data migrations (new code, forward only)
def data_version(data: Path) -> int:
    try:
        return int(json.loads((data / LOG_FILE).read_text(encoding="utf-8")).get("veri_surumu", 0))
    except (OSError, ValueError):
        return 0


def _log(data: Path, **row: Any) -> None:
    path = data / LOG_FILE
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {"veri_surumu": 0, "gecmis": []}
    if "veri_surumu" in row:
        state["veri_surumu"] = row.pop("veri_surumu")
    if row:
        state.setdefault("gecmis", []).append({"zaman": dt.datetime.now().isoformat(timespec="seconds"), **row})
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def migrate(data: Path) -> list[str]:
    """Run every migration file newer than the data folder's version, in order; each one exactly once."""
    done = []
    have = data_version(data)
    files = {
        f.stem: f for f in [*GOC.glob("[0-9][0-9][0-9][0-9]_*.pyc"), *GOC.glob("[0-9][0-9][0-9][0-9]_*.py")]
    }  # .pyc in a package
    for f in sorted(files.values(), key=lambda f: f.stem):
        n = int(f.name[:4])
        if n <= have:
            continue
        spec = importlib.util.spec_from_file_location(f"rota_goc_{n}", f)
        if spec is None or spec.loader is None:
            raise UpdateError(f"migration {f.name}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.run(data)
        _log(data, veri_surumu=n, ne=f"goc {f.name}")
        done.append(f.name)
    return done


# ---------------------------------------------------------------- apply / rollback (runs from a copy, detached)
def work_home() -> Path:
    return runtime.platform_home() / "guncelleme"


# stages while an update works (the page polls them: web/sade.js ASAMA_IS); each names the process doing it ("pid")
ASAMA_IS = ("basliyor", "yedek", "indiriliyor", "degistiriliyor", "geri_donuluyor")
_START = threading.Lock()  # one click's copy at a time in this desk


class Busy(UpdateError):
    """An update is already running; a second one would move the updater folder while it is copied or used."""


def _status(**s: Any) -> None:
    s.setdefault("pid", os.getpid())  # who works on this stage: a stage whose process is gone is over (status())
    work_home().mkdir(parents=True, exist_ok=True)
    (work_home() / "durum.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")


def running() -> bool:
    return status().get("asama") in ASAMA_IS


def start(root: Path, data: Path | str, url: str, human_key: str = "") -> threading.Thread:
    """The person's one click: says "starting" at once and prepares the updater beside the request. Copying the
    package's python (thousands of files) outlasted the click on a busy Windows machine (CI 40300800210).
    A second click while one runs (this desk's copy, or the detached updater) raises Busy and changes nothing."""
    if not _START.acquire(blocking=False):
        raise Busy("an update is already running")
    try:
        if running():
            raise Busy("an update is already running")
        _status(asama="basliyor")
    except BaseException:
        _START.release()
        raise

    def run() -> None:
        try:
            launch(root, data, url, human_key)
        except Exception as e:  # noqa: BLE001 - shown to the person as the update's own error state
            _status(asama="hata", hata=f"{type(e).__name__}: {e}"[:300])
        finally:
            _START.release()

    t = threading.Thread(target=run, name="guncelleme-baslat", daemon=True)
    t.start()
    return t


def launch(root: Path, data: Path | str, url: str, human_key: str = "") -> Path:
    """Copy the updater (python + code) out of the package and start it detached; the desk keeps answering.
    ``human_key``: the desk's cookie key, handed to the desk the updater starts (runtime.HUMAN_KEY_ENV)."""
    data = Path(data)
    runner = work_home() / "calistirici"
    if runner.exists():
        shutil.move(str(runner), str(work_home() / f"calistirici-{dt.datetime.now():%Y%m%d-%H%M%S}"))
    shutil.copytree(root / "python", runner / "python")
    shutil.copytree(root / "app", runner / "app", ignore=shutil.ignore_patterns("__pycache__"))
    exe = runner / "python" / ("pythonw.exe" if sys.platform == "win32" else "python")
    args = [str(exe), str(runtime.kod(runner / "app" / "desk" / "cli.py")), "--data", str(data)]
    args += ["update", "apply", "--root", str(root), "--manifest", url]
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    proc = subprocess.Popen(  # noqa: S603 - the package's own interpreter and code
        args,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags,
        close_fds=True,
        env=ortam.temiz(
            {runtime.HUMAN_KEY_ENV: human_key} if human_key else {}, kendi=True, gecir=runtime.DESK_ENV_SECRETS
        ),
    )
    _status(asama="basliyor", pid=proc.pid)  # the updater's own: this desk may close while it works
    return runner


def _run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    py = root / "python" / ("pythonw.exe" if sys.platform == "win32" else "python")  # no console window
    return subprocess.run(  # noqa: S603 - the package's own interpreter and code
        [str(py), str(runtime.kod(root / "app" / "desk" / "cli.py")), *args],
        capture_output=True,
        text=True,
        timeout=120,
        env=ortam.temiz({"PYTHONUTF8": "1"}, kendi=True, gecir=runtime.DESK_ENV_SECRETS),
    )


def _healthy(root: Path, data: Path) -> bool:
    if _run(root, "--data", str(data), "start", "--no-browser").returncode != 0:
        return False
    end = time.monotonic() + HEALTH_SECONDS
    while time.monotonic() < end:
        if runtime.running(data):
            return True
        time.sleep(0.3)
    return False


def layout_ok(root: Path, fresh: Path) -> bool:
    """The new package can replace this one. The desktop app's window runs app/masaustu (packaging/desktop/hazirla.py):
    a zip made without it would leave an installed app with no window helper after the swap (0.3.0 release check)."""
    if not _launcher(fresh):
        return False
    return not (root / "app" / "masaustu").is_dir() or (fresh / "app" / "masaustu" / "bilesenler.json").is_file()


def _move_parts(src: Path, dst: Path) -> None:
    """Rename the package parts from ``src`` into ``dst``, all or nothing.

    Renames only (both sides on one drive): shutil.move falls back to copy-then-delete when a file is held, and a
    delete that stops half way leaves half a program on both sides. If one part cannot move, the parts already moved
    go back and the error is raised."""
    dst.mkdir(parents=True, exist_ok=True)
    moved: list[str] = []
    try:
        for part in PACKAGE_PARTS:
            if not (src / part).exists():
                continue
            for attempt in range(40):  # Windows frees a stopped server's files a moment later
                try:
                    os.rename(src / part, dst / part)
                    break
                except PermissionError:
                    if attempt == 39:
                        raise
                    time.sleep(0.25)
            moved.append(part)
    except OSError:
        for part in reversed(moved):
            os.rename(dst / part, src / part)
        raise


def apply(root: Path, data: Path, url: str) -> dict[str, Any]:
    """The whole update; on any failure after the swap the old program and the backed-up data come back."""
    old = current(root)["surum"]
    m = json.loads(_get(url, 256 * 1024))
    new = str(m["surum"])
    if not newer(new, old):
        _status(asama="guncel", surum=old)
        return {"asama": "guncel", "surum": old}
    pkg = m["paket"][f"windows-{current(root).get('arch', 'amd64')}"]
    work = work_home() / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    work.mkdir(parents=True)
    record = {"eski": old, "yeni": new, "kok": str(root), "veri": str(data), "yedek": str(work / "veri.zip")}
    (work / "kayit.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    _status(asama="yedek", yeni=new)
    shutil.move(str(runtime.backup(data, work)), str(work / "veri.zip"))  # backup first: no backup, no update
    _status(asama="indiriliyor", yeni=new)
    blob = _get(str(pkg["url"]), 200 * 1024 * 1024, _account_token(str(pkg["url"])))
    if hashlib.sha256(blob).hexdigest() != str(pkg["sha256"]).lower():
        _status(asama="hata", hata="sha256")
        raise UpdateError("package sha256 does not match the manifest")
    (work / "paket.zip").write_bytes(blob)
    unpacked = root / "_eski" / f"yeni-{new}-{work.name}"  # beside the program: every swap below is a rename
    with zipfile.ZipFile(work / "paket.zip") as z:
        z.extractall(unpacked)
    fresh = next((unpacked / n for n in ("Ellipix", "RotaHQ") if (unpacked / n).is_dir()), unpacked / "Ellipix")
    if not layout_ok(root, fresh):
        raise UpdateError("package layout")
    _status(asama="degistiriliyor", yeni=new)
    runtime.stop(data)
    try:
        _move_parts(root, root / "_eski" / old)
    except OSError as e:  # nothing moved: the old program is whole, it opens again
        _healthy(root, data)
        _status(asama="hata", hata=str(e)[:300])
        return {"asama": "hata", "hata": str(e)}
    try:
        _move_parts(fresh, root)
        mig = _run(root, "--data", str(data), "migrate")
        if mig.returncode != 0:
            raise UpdateError("migration: " + (mig.stderr or mig.stdout)[-300:])
        if not _healthy(root, data):
            raise UpdateError("new version did not start")
    except (UpdateError, OSError, subprocess.SubprocessError) as e:
        rollback(work, reason=str(e))
        return {"asama": "geri_donuldu", "hata": str(e)}
    _log(data, ne=f"guncellendi {old} -> {new}", yedek=str(work / "veri.zip"))
    _status(asama="tamam", surum=new)
    return {"asama": "tamam", "surum": new}


def last_work() -> Path:
    runs = sorted(p for p in work_home().glob("2*") if (p / "kayit.json").is_file())
    if not runs:
        raise UpdateError("no update to roll back")
    return runs[-1]


def rollback(work: Path | None = None, reason: str = "asked") -> dict[str, Any]:
    """Old program back, data from the backup taken before the update, old desk started. Archives, never deletes.

    All or nothing: the backup is read first, then the program and the data are swapped with renames only; if the
    data cannot come back, the program swap is undone too, so program and data always match."""
    from hesap import backup

    work = work or last_work()
    rec = json.loads((work / "kayit.json").read_text(encoding="utf-8"))
    root, data = Path(rec["kok"]), Path(rec["veri"])
    _status(asama="geri_donuluyor", hata=reason)
    runtime.stop(data)
    with zipfile.ZipFile(rec["yedek"]) as z:  # a broken backup stops here, before anything moved
        files = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    old, failed = root / "_eski" / rec["eski"], root / "_eski" / f"basarisiz-{rec['yeni']}-{work.name}"
    try:
        _move_parts(root, failed)  # the new program, kept for a look
        try:
            _move_parts(old, root)
        except OSError:
            _move_parts(failed, root)
            raise
        try:
            aside = backup.replace_files(str(data), files)  # the data as the new version left it goes aside
        except (OSError, backup.BackupError):
            _move_parts(root, old)
            _move_parts(failed, root)
            raise
    except (OSError, backup.BackupError) as e:
        _status(asama="geri_donulemedi", hata=f"{reason} / {e}"[:600])
        raise UpdateError(f"rollback stopped, nothing changed: {e}") from e
    _log(data, ne=f"geri donuldu {rec['yeni']} -> {rec['eski']}", neden=reason[:300], onceki=aside)
    started = _healthy(root, data)
    _status(asama="geri_donuldu", hata=reason, surum=rec["eski"], calisiyor=started)
    return {"asama": "geri_donuldu", "surum": rec["eski"], "calisiyor": started}


def status() -> dict[str, Any]:
    """The update's state. A working stage whose process is gone (the desk closed mid-copy, the updater died) is
    over: it reads as an error at once instead of "starting" until the page gives up."""
    try:
        st = dict(json.loads((work_home() / "durum.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return {}
    pid = st.get("pid")
    if st.get("asama") in ASAMA_IS and isinstance(pid, int) and not runtime.pid_alive(pid):
        st = {"asama": "hata", "hata": f"stopped during {st['asama']}"}
        _status(**st)
    return st
