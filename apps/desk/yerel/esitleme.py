"""Synced folders and two computers (#338): the data folder may sit in OneDrive, Google Drive, Dropbox or iCloud.

Ellipix does not sync; the person's sync app does. This module only keeps that from losing work:
  provider(path)       which sync app's folder `path` is in (None = not a synced folder); said once at folder choice
  Guard                a heartbeat file in the data folder (machine id + time). A second computer that opens the
                       folder while the first is still active starts read-only, before anything is written, and the
                       person chooses: stay read-only, or take over (the first one then turns read-only by itself)
  conflicts(veri)      the sync app's conflict copies next to our data files ("isler-LAPTOP.json", "isler (1).json",
                       "isler (Ali's conflicted copy 2026-10-25).json", "isler 2.json"); never picked silently
  resolve(...)         the person's pick between the two; the losing file goes to arsiv/esitleme/<time>/, never deleted
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import shutil
import socket
import threading
import time
import uuid
from pathlib import Path
from typing import Any

HEARTBEAT = ".ellipix-acik.json"
# A computer still on a version from before the rename (0.3.x) reads and writes only these names in the shared folder:
# both are written and both are read, so two computers on two versions still see each other.
LEGACY_HEARTBEAT = ".rotahq-acik.json"
LEGACY_FOLDER_ID = ".rotahq-klasor.json"
BEAT = 45  # seconds between heartbeats
FRESH = 150  # a heartbeat newer than this means that computer still has the folder open
# shortcut: the other computer is seen only once the sync app has delivered its heartbeat file (minutes on OneDrive,
# not measured); until then both may write and the sync app leaves conflict copies (resolve() keeps both, no loss).
# Measure the lag (10 OneDrive tries) and decide whether a cloud presence check is needed; see docs/BORC.md.
ARCHIVE = ("arsiv", "esitleme")

# folder names the sync apps use (lower case); on a Mac they sit under ~/Library/CloudStorage/<App>-<account>
_EXACT = {
    "onedrive": "onedrive",
    "dropbox": "dropbox",
    "google drive": "google_drive",
    "googledrive": "google_drive",
    "my drive": "google_drive",
    "drive'\u0131m": "google_drive",  # Turkish Windows: "Drive'\u0131m"
    "shared drives": "google_drive",
    "ortak drive'lar": "google_drive",
    "iclouddrive": "icloud",
    "icloud drive": "icloud",
    "com~apple~clouddocs": "icloud",
}
_PREFIX = (("onedrive - ", "onedrive"), ("onedrive-", "onedrive"), ("googledrive-", "google_drive"),
           ("dropbox (", "dropbox"), ("dropbox-", "dropbox"))  # fmt: skip
_ENV = ("OneDriveCommercial", "OneDriveConsumer", "OneDrive")  # set by the OneDrive app on Windows


def _inside(p: Path, root: Path) -> bool:
    return p == root or root in p.parents


def provider(path: str | Path) -> str | None:
    """'onedrive' | 'google_drive' | 'dropbox' | 'icloud' | None."""
    p = Path(os.path.expanduser(str(path))).resolve()
    for name in _ENV:
        root = os.environ.get(name)
        if root and _inside(p, Path(root).resolve()):
            return "onedrive"
    for part in p.parts:
        low = part.lower().rstrip("\\/")
        if low in _EXACT:
            return _EXACT[low]
        for pre, kind in _PREFIX:
            if low.startswith(pre):
                return kind
    return None


FOLDER_ID = ".ellipix-klasor.json"  # the data folder's own id: it travels with the folder (moved, new drive letter)


def _read_id(data: str | Path) -> str | None:
    for name in (FOLDER_ID, LEGACY_FOLDER_ID):
        try:
            v = json.loads((Path(data) / name).read_text(encoding="utf-8")).get("id")
        except (OSError, ValueError, AttributeError):
            continue
        return v if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{16}", v) else None
    return None


def _new_id(data: str | Path) -> str | None:
    """A new id written into the folder (None when it cannot be now: another computer is in, or no write)."""
    if other_active(Path(data)) is not None:  # audit K4: a second computer writes nothing into the shared folder
        return None
    from store import atomic_write  # noqa: PLC0415 - the desk's one atomic write

    v = uuid.uuid4().hex[:16]
    try:
        for name in (FOLDER_ID, LEGACY_FOLDER_ID):
            atomic_write(str(Path(data) / name), {"id": v})
    except OSError:
        return None
    return v


def folder_id(data: str | Path) -> str | None:
    """The folder's stable id, made once (None when it cannot be made now)."""
    return _read_id(data) or _new_id(data)


def bu_bilgisayar(data: str | Path) -> Path:
    """This computer's own place for one data folder (#441): never inside a synced root. Ellipix's per-machine secrets
    and the projects kept on this computer only live here. <platform home>/bu-bilgisayar/<key>.

    The key is bound to the folder's id (FOLDER_ID, audit L3) and this computer records where that folder is now
    (per-machine config ``klasorler``: id -> {anahtar, yol}). A moved folder or a new drive letter keeps its place.
    Audit M3: the same id at a second path while the first one still holds it is a copy (a backup restored beside
    it, a copied folder): the copy gets a new id and its own place, and the person is told once (copy_note). A
    folder whose id file was replaced (a restore in place) finds its place by path; an earlier version's
    path-named place is adopted."""
    from yerel import runtime  # noqa: PLC0415

    here = str(Path(data).resolve())
    by_path = hashlib.sha256(here.lower().encode("utf-8")).hexdigest()[:16]
    cfg = runtime.read_config()
    known = {k: v for k, v in (cfg.get("klasorler") or {}).items() if isinstance(v, dict) and v.get("anahtar")}
    home = runtime.platform_home() / "bu-bilgisayar"
    fid = folder_id(data)
    rec = known.get(fid) if fid else None
    notes = dict(cfg.get("kopya_notlari") or {})
    if rec and rec.get("yol") != here:
        first = rec.get("yol")
        if first and Path(first).is_dir() and _read_id(first) == fid:  # both hold the same id: this one is a copy
            fid = _new_id(data) or fid
            rec = None
            notes[here] = first
    if rec is None:
        by_place = next((r for r in known.values() if r.get("yol") == here), None)  # its id file was replaced
        key = by_place["anahtar"] if by_place else by_path if (home / by_path).is_dir() else (fid or by_path)
        rec = {"anahtar": key}
    want = {**known, **({fid: {**rec, "yol": here}} if fid else {})}
    if want != cfg.get("klasorler") or notes != (cfg.get("kopya_notlari") or {}):
        runtime.save_config(klasorler=want, kopya_notlari=notes)
    return home / str(rec["anahtar"])


def copy_note(data: str | Path) -> str | None:
    """Audit M3: the folder this one was found to be a copy of, until the person has seen it once."""
    from yerel import runtime  # noqa: PLC0415

    return (runtime.read_config().get("kopya_notlari") or {}).get(str(Path(data).resolve()))


def copy_seen(data: str | Path) -> None:
    from yerel import runtime  # noqa: PLC0415

    notes = dict(runtime.read_config().get("kopya_notlari") or {})
    if notes.pop(str(Path(data).resolve()), None) is not None:
        runtime.save_config(kopya_notlari=notes)


# ---------------------------------------------------------------- two computers
def machine(keep: bool = False) -> dict[str, str]:
    """This computer: a stable id and its name. Audit L4: the id is made once and kept in this computer's own
    config (``keep``: only for a synced folder, so a plain desk writes nothing new into the platform folder); a
    renamed computer keeps it. The first id is the old host + network card hash (nothing personal leaves), so the
    stubs and heartbeats written before still say "this computer"."""
    from yerel import runtime  # noqa: PLC0415

    host = socket.gethostname()
    saved = runtime.read_config().get("makine_no")
    if isinstance(saved, str) and re.fullmatch(r"[0-9a-f]{16}", saved):
        return {"id": saved, "ad": host[:64]}
    mid = hashlib.sha256(f"{host}|{uuid.getnode()}".encode()).hexdigest()[:16]
    if keep:
        runtime.save_config(makine_no=mid)
    return {"id": mid, "ad": host[:64]}


def _now() -> float:
    return time.time()


def read_beats(data: Path) -> list[dict[str, Any]]:
    out = []
    for name in (HEARTBEAT, LEGACY_HEARTBEAT):
        try:
            b = json.loads((data / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(b, dict) and b.get("id"):
            out.append(b)
    return out


def read_beat(data: Path) -> dict[str, Any] | None:
    beats = read_beats(data)
    return beats[0] if beats else None


def other_active(data: Path, me: dict[str, str] | None = None) -> dict[str, Any] | None:
    """Another computer's heartbeat, still fresh: that computer has the folder open now."""
    me = me or machine()
    for b in read_beats(data):
        if b.get("id") != me["id"] and _now() - float(b.get("ts") or 0) <= FRESH:
            return {"ad": str(b.get("ad") or "")[:64], "zaman": str(b.get("zaman") or "")}
    return None


def _write_beat(data: Path, me: dict[str, str]) -> None:
    from store import atomic_write  # noqa: PLC0415 - the desk's one atomic write

    ts = _now()
    zaman = dt.datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds")
    for name in (HEARTBEAT, LEGACY_HEARTBEAT):
        atomic_write(str(data / name), {"id": me["id"], "ad": me["ad"], "ts": ts, "zaman": zaman, "pid": os.getpid()})


class Guard:
    """One per desk process. read_only is what the desk asks before every write."""

    def __init__(self, data: Path, me: dict[str, str] | None = None) -> None:
        self.data, self.me = Path(data), me or machine(keep=provider(data) is not None)
        self.read_only, self.other = False, None
        self._stop = threading.Event()

    def start(self, beat: bool = True) -> Guard:
        self.other = other_active(self.data, self.me)
        if self.other:  # someone else is in: write nothing until the person chooses
            self.read_only = True
        else:
            self._claim()
        if beat:
            threading.Thread(target=self._loop, daemon=True, name="esitleme-kalp").start()
        return self

    def _claim(self) -> None:
        try:
            _write_beat(self.data, self.me)
        except OSError:
            pass  # a folder we cannot write is the doctor's to report; the heartbeat is no reason to fail

    def tick(self) -> None:
        """Every BEAT seconds: still ours -> renew; another computer took over meanwhile -> read-only from now."""
        other = other_active(self.data, self.me)
        if other and not self.read_only:
            self.read_only, self.other = True, other
        elif not self.read_only:
            self._claim()

    def take_over(self) -> None:
        """The person chose 'continue here': this computer writes; the other turns read-only on its next beat."""
        self.read_only, self.other = False, None
        self._claim()

    def stay_read_only(self) -> None:
        self.read_only = True

    def release(self) -> None:
        """Clean exit: the heartbeat says it is closed (time 0), so the other computer is not warned for nothing."""
        self._stop.set()
        if self.read_only:
            return
        from store import atomic_write  # noqa: PLC0415

        for name in (HEARTBEAT, LEGACY_HEARTBEAT):
            try:
                b = json.loads((self.data / name).read_text(encoding="utf-8"))
                if isinstance(b, dict) and b.get("id") == self.me["id"]:
                    atomic_write(str(self.data / name), {**b, "ts": 0})
            except (OSError, ValueError):
                pass

    def _loop(self) -> None:
        while not self._stop.wait(BEAT):
            self.tick()

    def state(self) -> dict[str, Any]:
        return {"salt_okunur": self.read_only, "diger": self.other, "bu": self.me["ad"]}


# ---------------------------------------------------------------- conflict copies
# <name><suffix>.json where <name>.json is one of our collections: OneDrive "-HOST" (also "-HOST-2"),
# Google Drive " (1)", Dropbox " (... conflicted copy ...)" in any language, iCloud " 2"
_COPY = re.compile(r"^(?P<ad>[a-z0-9_]+)(?P<ek>-[^.\\/]+| \([^)]*\)| \d+)\.json$")


def _when(p: Path) -> str:
    return dt.datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat(timespec="seconds")


def conflicts(veri: Path) -> list[dict[str, Any]]:
    """Every conflict copy next to a data file: both files and their times. Nothing is read or changed."""
    out = []
    if not veri.is_dir():
        return out
    for f in sorted(veri.iterdir()):
        m = _COPY.match(f.name)
        main = veri / f"{m['ad']}.json" if m else None
        if m and f.is_file() and main and main.is_file():
            out.append({"ad": m["ad"], "kopya": f.name, "bizim_zaman": _when(main), "kopya_zaman": _when(f)})
    return out


# Tur 22 (finding 18): the strip asks only about the person's own data, in plain words. Internal lists (change log,
# rules, scan state, checks...) are never shown by their file name; their copies stay where they are, untouched.
OWN_DATA: dict[str, tuple[str, str]] = {
    "projeler": ("Projelerin", "Your projects"),
    "planlar": ("Planlar\u0131n", "Your plans"),
    "isler": ("\u0130\u015flerin", "Your jobs"),
    "gorevler": ("G\u00f6revlerin", "Your tasks"),
    "kart": ("\u0130\u015f kartlar\u0131n", "Your work cards"),
    "mesajlar": ("Asistan mesajlar\u0131n", "Your Assistant messages"),
    "depo": ("Bilgi kartlar\u0131n", "Your knowledge cards"),
    "belgeler": ("Belgelerin", "Your documents"),
    "fikirler": ("Fikirlerin", "Your ideas"),
    "inbox": ("Gelen kutun", "Your inbox"),
    "sorular": ("Sorular\u0131n", "Your questions"),
    "icerik": ("\u0130\u00e7eriklerin", "Your content"),
    "ayarlar_v2": ("Ayarlar\u0131n", "Your settings"),
}


def own_conflicts(veri: Path) -> list[dict[str, Any]]:
    """The conflict copies the person is asked about: their own data only, each with its plain name."""
    return [{**c, "etiket": OWN_DATA[c["ad"]]} for c in conflicts(veri) if c["ad"] in OWN_DATA]


def archive_dir(data: Path) -> Path:
    return data.joinpath(*ARCHIVE, dt.datetime.now().strftime("%Y%m%d-%H%M%S"))


def resolve(data: Path, veri: Path, store: Any, ad: str, kopya: str, kazanan: str) -> dict[str, Any]:
    """kazanan 'bizim' keeps our file; 'kopya' puts the copy's content in (a normal store write, so it has history
    and undo). Either way the losing file is moved to arsiv/esitleme/<time>/; nothing is deleted."""
    hit = next((c for c in conflicts(veri) if c["ad"] == ad and c["kopya"] == kopya), None)
    if hit is None or kazanan not in ("bizim", "kopya"):
        raise ValueError("cakisma_yok")
    src, main = veri / kopya, veri / f"{ad}.json"
    dest = archive_dir(data)
    dest.mkdir(parents=True, exist_ok=True)
    if kazanan == "kopya":
        body = json.loads(src.read_text(encoding="utf-8"))  # a broken copy raises: nothing changes
        shutil.copy2(main, dest / main.name)  # the losing (our) version, as it was
        _, version = store.oku(ad)
        store.yaz(ad, body, version)
    shutil.move(str(src), str(dest / src.name))
    return {"ad": ad, "kazanan": kazanan, "arsiv": str(dest)}


ROUTE = "/api/v2/esitleme"  # ADR 0002: the module owns its path; server.py only calls handle()


def handle(
    req: dict[str, Any], guard: Any, store: Any, lock: Any, data: Path, veri: Path
) -> tuple[int, dict[str, Any]]:
    """POST /api/v2/esitleme {islem: durum | salt_okunur | devral | sec (ad, kopya, kazanan)}."""
    from store import ReadOnly  # noqa: PLC0415 - the desk's store, on the desk's path

    step = str(req.get("islem") or "durum")
    if step == "salt_okunur":
        guard.stay_read_only()
    elif step == "devral":
        guard.take_over()
    elif step == "sec":
        if guard.read_only:
            raise ReadOnly("esitleme")
        try:
            with lock:
                resolve(data, veri, store, str(req.get("ad") or ""), str(req.get("kopya") or ""),
                        str(req.get("kazanan") or ""))  # fmt: skip
        except ValueError:
            raise KeyError("kopya") from None  # the desk answers 400 "no such item"
    elif step == "geri_koy":  # audit M4: a recovered row goes back where it was
        if guard.read_only:
            raise ReadOnly("esitleme")
        if not hasattr(store, "geri_koy"):
            raise KeyError("kurtarilan")
        with lock:
            store.geri_koy(str(req.get("id") or ""))
    elif step == "kopya_tamam":  # audit M3: the person has seen "this folder is a copy"
        copy_seen(data)
    elif step != "durum":
        return 400, {"ok": False, "hata": "islem"}
    kept = store.kurtarilanlar() if hasattr(store, "kurtarilanlar") else []
    return 200, {"ok": True, **guard.state(), "saglayici": provider(data), "cakismalar": own_conflicts(veri),
                 "kurtarilan": [_recovered_view(r) for r in kept], "kopya": copy_note(data)}  # fmt: skip


def _recovered_view(r: dict[str, Any]) -> dict[str, Any]:
    row = r.get("satir") if isinstance(r.get("satir"), dict) else {}
    title = next((str(row[k]) for k in ("baslik", "ad", "soru", "metin", "ozet", "id") if row.get(k)), "")
    return {"id": r.get("id"), "liste": r.get("liste"), "baslik": title[:80], "zaman": r.get("zaman")}
