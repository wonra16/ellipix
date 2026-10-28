"""#441 item 3: "keep on this computer only", an optional switch per project (off by default; ADR 0004).

By default every project lives in the person's data folder, and when that folder is in OneDrive (or similar) it syncs
like any of their files. A project with ``yalniz_burada: true`` keeps its content in this computer's own place
(esitleme.bu_bilgisayar, never inside a synced root); the synced folder keeps only what cannot carry content:

  projeler.json   {"id", "yalniz_burada": true, "_burada": i, "m": machine}     a stub: no title, no text
  other lists     {"_burada": i, "m": machine}                                 where row i of this computer's copy sits

A row is such a project's when it is about it (audit M1): its origin stamp (koken) says so, or one of its own fields
is the project's id or the id of a row already kept here (a card of the project, then the ledger line, note,
question or work-log line about that card). A row that only lists the project among others (an agent connection
scoped to two projects) is not: the id is already in the synced stub. Workspace records (connections, agents,
settings) never move. Attachments those rows name and the project's folder (projeler/<key>) move too. Every move is:
copy, verify by hash, then the synced copy is archived in this computer's place (arsiv/<time>/), never deleted.
Another computer sees the stub as "this project is on another computer" and writes it back unchanged.

Crash safety (audit L2): a write is journaled here first (bekleyen/<name>.json: both halves and what the folder held
before), then this computer's half is written, then the folder's; the journal is renamed done. A write a crash cut
in two is finished on the next read or write; if another computer wrote the folder since, this computer's half goes
back and its new rows are offered back to the person as recovered (audit M4). The switch's move (bekleyen/
_tasima.json) runs in the background, outside any request and outside the store lock, one collection at a time; a
file held open stops it, the project says so, and it tries again until it completes (audit M2).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import threading
import time
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

from store import FileStore, VersionConflict, atomic_write

FLAG = "yalniz_burada"
PLACE = "_burada"
JSONL = ("degisiklikler.jsonl", "geri_al.jsonl")  # the ledger and the undo log: line by line
OWN = ("id", "card_id")  # a row's own ids: they say what it is, not what it belongs to
ABOUT = ("yuk", "payload", "hedef")  # one level down: the payload a record carries is still the record's own
MOVE = "_tasima"
RECOVERED = "kurtarilan"  # this computer only: rows of a write another computer's write cut short (audit M4)
# workspace records are nobody's project: they never move, whatever project ids they list (audit M1)
WORKSPACE = frozenset(
    {"ajanlar", "baglantilar", "ayarlar", "ayarlar_v2", "kim_yapar", "yonlendirme", "tekrar_masa", RECOVERED}
)


from medya import folder_key  # noqa: E402 - the one rule for a project's folder name


# shortcut: a row is found by its origin stamp and by the ids its own fields name; one that copies a kept card's
# text and names no id of it stays in the synced folder. Fix each such writer at its source, with its own canary
# test (docs/BORC.md).
def about(row: Any, owned: set[str], ids: set[str], own_ids: bool = True) -> bool:
    """`row` is about a kept project: its koken says so, or one of its own string fields (or of the payload it
    carries) is a kept project or a row kept here. Lists of ids and deeper records are mentions, not ownership.
    ``own_ids`` False: a record whose "id" names the item it is about (a ledger line, an undo record)."""
    if not isinstance(row, dict) or not owned:
        return False
    k = row.get("koken")
    if isinstance(k, dict) and (k.get("proje") or k.get("is")):
        return k.get("proje") in ids or k.get("is") in owned
    for key, v in row.items():
        if own_ids and key in OWN:
            continue
        if isinstance(v, str) and v in owned:
            return True
        if key in ABOUT and isinstance(v, dict) and any(isinstance(x, str) and x in owned for x in v.values()):
            return True
    return False


def about_line(row: Any, owned: set[str], ids: set[str]) -> bool:
    """A ledger or undo line: about the item it names, or about any item one of its writes ("yazilar") names."""
    if about(row, owned, ids, own_ids=False):
        return True
    writes = row.get("yazilar") if isinstance(row, dict) else None
    return isinstance(writes, list) and any(about(w, owned, ids, own_ids=False) for w in writes)


def _rows(data: Any) -> list[Any]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [r for v in data.values() if isinstance(v, list) for r in v]
    return []


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path) -> dict[str, Any]:
    return dict(json.loads(path.read_bytes().decode("utf-8")))


class YerelStore(FileStore):
    """The data folder's store when it sits in a synced folder: the same calls, the "this computer only" projects split
    out on every write and put back on every read (a computer without them gets the stubs)."""

    BEKLEME = 30.0  # seconds between tries of a move a held file stopped

    def __init__(
        self, root: str, kok: Path, machine: str, uzak_ad: Callable[[], str] = lambda: "", otomatik: bool = True
    ) -> None:
        super().__init__(root)
        self.kok = kok
        self.kasa = FileStore(str(kok / "veri"))
        self.hist = FileStore(str(kok / "klasor"))  # versions of the folder's files kept while a project is kept here
        self.bekleyen = kok / "bekleyen"  # write journals (audit L2): this computer only, like what they carry
        self.machine = machine
        self.uzak_ad = uzak_ad
        self.otomatik = otomatik  # the move runs by itself in the background (tests may run it by hand: tasi())
        self.bekleme = self.BEKLEME
        self._cache: tuple[Any, set[str]] = (None, set())
        self._owned: tuple[Any, set[str]] = (None, set())
        self._tl = threading.local()  # .mover: this thread is the move (a held attachment stops it, never a request)
        self._mover: threading.Thread | None = None
        self._mover_lock = threading.Lock()
        self._done = threading.Event()
        self._done.set()
        if self._journal(MOVE).is_file():  # a move a crash or a held file left: it goes on
            self._kick()

    # ------------------------------------------------------------ which projects
    def _stamp(self) -> tuple[float, float]:
        def mt(p: str) -> float:
            try:
                return os.stat(p).st_mtime_ns
            except OSError:
                return 0

        return mt(self.path("projeler")), mt(self.kasa.path("projeler"))

    def ids(self, projects: Any = None) -> set[str]:
        """Ids of this computer's "keep here" projects (from `projects` when given, else from the stored rows)."""
        if projects is None:
            stamp = self._stamp()
            if self._cache[0] == stamp:
                return self._cache[1]
            raw, _ = FileStore.oku(self, "projeler")
            local, _ = self.kasa.oku("projeler")
            found = self._ids_of(raw) | self._ids_of(local)
            self._cache = (stamp, found)
            return found
        return self._ids_of(projects)

    def _ids_of(self, rows: Any) -> set[str]:
        return {
            str(r["id"])
            for r in rows or []
            if isinstance(r, dict)
            and r.get(FLAG)
            and r.get("id")
            and not r.get("uzak")
            and r.get("m", self.machine) == self.machine
        }

    def folder_keys(self) -> set[str]:
        return {folder_key(i) for i in self.ids()}

    def owned(self) -> set[str]:
        """Audit L1: the kept projects' ids and the own ids of every row already kept here (their cards, then what
        is about a card), so a row about a card follows the card. Read again when this computer's files change."""
        ids = self.ids()
        if not ids:
            return set()
        folder = Path(self.kasa.root)
        files = (
            sorted(
                f
                for f in folder.glob("*.json")
                if re.fullmatch(r"[a-z0-9_]+", f.stem) and f.stem not in WORKSPACE and f.stem != "projeler"
            )
            if folder.is_dir()
            else []
        )
        stamp = (frozenset(ids), tuple((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files))
        if self._owned[0] == stamp:
            return self._owned[1]
        found = set(ids)
        for f in files:
            try:
                data = self.kasa.oku(f.stem)[0]
            except (OSError, ValueError):
                continue
            for r in _rows(data):
                if isinstance(r, dict):
                    found |= {str(r[k]) for k in OWN if isinstance(r.get(k), str) and r[k]}
        self._owned = (stamp, found)
        return found

    def belongs(self, row: Any, own_ids: bool = True) -> bool:
        """This row is a kept project's (see about). ``own_ids`` False: a ledger or undo line."""
        owned = self.owned()
        return about(row, owned, self.ids(), own_ids) if own_ids else about_line(row, owned, self.ids())

    def yer_kok(self, owner: Any) -> Path | None:
        """This computer's place when `owner` (a row, or a project or card id) is kept here; None: the data folder.
        Files a kept project's work makes (attachments, Drive text, generated results) are written there first."""
        if isinstance(owner, str):
            kept = owner in self.owned()
        else:  # a kept project's own row, a row kept here, or one about either
            kept = (isinstance(owner, dict) and str(owner.get("id")) in self.owned()) or self.belongs(owner)
        return self.kok if kept else None

    def ek_klasoru(self, owner: Any) -> str | None:
        """Where a new attachment of `owner` is written: here when it is kept here (audit L2: not the folder first)."""
        kok = self.yer_kok(owner)
        if kok is None:
            return None
        (kok / "ekler").mkdir(parents=True, exist_ok=True)
        return str(kok / "ekler")

    # ------------------------------------------------------------ split / merge
    def _split(self, name: str, data: Any, keys: set[str], mine: Callable[[Any], bool]) -> tuple[Any, Any]:
        if isinstance(data, list):
            synced: list[Any] = []
            local: list[Any] = []
            for row in data:
                if name == "projeler" and isinstance(row, dict) and row.get("uzak"):
                    synced.append({k: row[k] for k in ("id", FLAG, PLACE, "m") if k in row})  # another computer's
                elif isinstance(row, dict) and PLACE in row:
                    synced.append(row)  # another computer's placeholder, kept as it was
                elif keys and mine(row):
                    mark = {PLACE: len(local), "m": self.machine}
                    synced.append({"id": row.get("id"), FLAG: True, **mark} if name == "projeler" else mark)
                    local.append(row)
                else:
                    synced.append(row)
            return synced, local
        if isinstance(data, dict):
            s_out: dict[str, Any] = {}
            l_out: dict[str, Any] = {}
            for k, v in data.items():
                if keys and k in keys:  # keyed by a kept id (the canvas of a project): all of it stays here
                    l_out[k] = v
                elif isinstance(v, list):
                    s, l_ = self._split(name, v, keys, mine)
                    s_out[k] = s
                    if l_:
                        l_out[k] = l_
                else:
                    s_out[k] = v
            return s_out, l_out
        return data, None

    def _merge(self, name: str, synced: Any, local: Any) -> Any:
        if isinstance(synced, list):
            local_l = local if isinstance(local, list) else []
            out, used = [], set()
            for row in synced:
                if not (isinstance(row, dict) and PLACE in row):
                    out.append(row)
                    continue
                i = row.get(PLACE)
                if row.get("m") == self.machine and isinstance(i, int) and 0 <= i < len(local_l):
                    out.append(local_l[i])
                    used.add(i)
                elif name == "projeler" and row.get("id"):  # kept on another computer: a stub, said as such
                    out.append({**row, "uzak": True, "ad": self.uzak_ad(), "durum": "uzak", "adimlar": []})
            out.extend(r for i, r in enumerate(local_l) if i not in used)  # rows another computer's write dropped
            return out
        if isinstance(synced, dict) and isinstance(local, dict):
            merged = dict(synced)
            for k, v in local.items():
                merged[k] = self._merge(name, synced.get(k, []), v) if isinstance(v, list) else v
            return merged
        if synced is None and local:
            return local
        return synced

    # ------------------------------------------------------------ the Store calls
    def _version(self, name: str) -> int:
        return int(self._versions().get(name, 1)) if os.path.exists(self.path(name)) else 0

    def _read(self, name: str) -> tuple[Any, int]:
        data, version = super().oku(name)
        local = self.kasa.oku(name)[0] if os.path.exists(self.kasa.path(name)) else None
        if local is None and not (isinstance(data, list) and any(isinstance(r, dict) and PLACE in r for r in data)):
            return data, version
        return self._merge(name, data, local), version

    def oku(self, name: str) -> tuple[Any, int]:
        self._resume(name)
        data, version = self._read(name)
        if self._journal(name).is_file() or self._version(name) != version:  # audit M5: read in the middle of a write
            with self.kilit():
                data, version = self._read(name)
        if name == "projeler" and isinstance(data, list):
            self._show_move(data)
        return data, version

    def _show_move(self, rows: list[Any]) -> None:
        """Audit M2: a project whose move is still going on says so (and which file is held open, if one is)."""
        j = self._journal(MOVE)
        if not j.is_file():
            return
        try:
            rec = _load(j)
        except (OSError, ValueError):
            return
        moving = set(rec.get("ekle") or []) | set(rec.get("cikar") or [])
        for r in rows:
            if isinstance(r, dict) and str(r.get("id")) in moving and not r.get("uzak"):
                r["tasima"] = {"acik": str(rec.get("acik") or "")}

    def _yaz(self, name: str, data: Any, expected_version: int | None) -> int:
        """Under the folder lock (FileStore.yaz). This computer's half is written first, journaled (audit L2)."""
        self._recover(name)
        projects = name == "projeler"
        if projects and isinstance(data, list):  # the move's state is said on reading, never stored
            data = [{k: v for k, v in r.items() if k != "tasima"} if isinstance(r, dict) else r for r in data]
        before = self.ids() if projects else set()
        keys = self.ids(data) if projects else self.owned()
        had_local = os.path.exists(self.kasa.path(name))
        if not projects and not had_local and (name in WORKSPACE or not keys):
            return super()._yaz(name, data, expected_version)
        raw, current = FileStore.oku(self, name)
        if expected_version is not None and expected_version != current:  # before anything is written
            raise VersionConflict(f"{name}: expected {expected_version}, found {current}")
        ids = self.ids()
        if projects:
            mine: Callable[[Any], bool] = lambda r: isinstance(r, dict) and str(r.get("id")) in keys  # noqa: E731
        elif name in WORKSPACE:  # rows an older version moved here go back to the folder
            mine = lambda r: False  # noqa: E731
        else:
            mine = lambda r: about(r, keys, ids)  # noqa: E731
        synced, local = self._split(name, data, keys, mine)
        journal = self._journal(name)
        if local or had_local:
            old_local = self.kasa.oku(name)[0] if had_local else None
            atomic_write(
                str(journal), {"onceki": digest(raw), "eski_yerel": old_local, "yerel": local or [], "ortak": synced}
            )
            self.kasa.yaz(name, local or [], None)  # this computer's half first: a crash now loses nothing
            self._owned = (None, set())
        version = super()._yaz(name, synced, current)
        if journal.is_file():
            os.replace(journal, journal.with_suffix(".bitti"))  # done: kept beside, replaced by the next one
        self._cache = (None, set())
        if local:
            try:
                self._take_attachments(local)
            except OSError:  # a held file never fails the person's write: the background move takes it later
                if getattr(self._tl, "mover", False):
                    raise
                self._start_move(set(), set())
        if projects and keys != before:
            self._start_move(keys - before, before - keys)
        return version

    def olay(self, record: dict[str, Any]) -> None:
        if self.readonly or (self.blocked and self.blocked()):
            return super().olay(record)  # raises ReadOnly
        with self.kilit():
            if self.belongs(record, own_ids=False):
                self.kasa.olay(record)
            else:
                super().olay(record)

    def _keep(self, name: str, version: int, path: str) -> None:
        """Kept versions carry content: while a project is kept here they are kept here too, never in the folder."""
        if not self.ids():
            return super()._keep(name, version, path)
        folder = Path(self.hist.root) / ".gecmis" / name
        folder.mkdir(parents=True, exist_ok=True)
        import gzip  # noqa: PLC0415

        with open(path, "rb") as src, gzip.open(folder / f"{version}.json.gz", "wb") as dst:
            dst.write(src.read())

    # ------------------------------------------------------------ crash safety (audit L2, M4)
    def _journal(self, name: str) -> Path:
        return self.bekleyen / f"{name}.json"

    def _resume(self, name: str) -> None:
        """A write a crash cut short is finished before this collection is read."""
        if self.readonly or (self.blocked and self.blocked()):
            return
        if self._journal(name).is_file():
            with self.kilit():
                self._recover(name)

    def _recover(self, name: str) -> None:
        j = self._journal(name)
        if not j.is_file():
            return
        rec = _load(j)
        now = digest(FileStore.oku(self, name)[0])
        if now == digest(rec["ortak"]):  # the folder's half was written: this computer's half is made sure of
            if digest(self.kasa.oku(name)[0]) != digest(rec["yerel"]):
                self.kasa.yaz(name, rec["yerel"], None)
        elif now == rec["onceki"]:  # cut between the halves: the write is finished
            self.kasa.yaz(name, rec["yerel"], None)
            FileStore._yaz(self, name, rec["ortak"], None)
        else:  # another computer wrote the folder since: this computer's half goes back to what that write saw
            shutil.copy2(j, self._archive() / f"{name}-yarim.json")  # the cut write is kept, never lost
            self.kasa.yaz(name, rec["eski_yerel"] if rec["eski_yerel"] is not None else [], None)
            self._offer_back(name, rec)
        os.replace(j, j.with_suffix(".bitti"))
        self._cache, self._owned = (None, set()), (None, set())

    def _offer_back(self, name: str, rec: dict[str, Any]) -> None:
        """Audit M4: the rows the cut write added or changed are offered back to the person, never lost silently."""
        if not isinstance(rec.get("yerel"), list):
            return  # shortcut: only list collections are offered back row by row; a keyed one stays in the archive
        old = {digest(r) for r in _rows(rec.get("eski_yerel"))}
        lost = [r for r in rec["yerel"] if digest(r) not in old]
        if not lost:
            return
        rows = self.kasa.oku(RECOVERED)[0] or []
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
        for r in lost:
            rows.append({"id": "krt-" + digest([name, r, stamp])[:12], "liste": name, "satir": r, "zaman": stamp,
                         "durum": "bekliyor"})  # fmt: skip
        self.kasa.yaz(RECOVERED, rows, None)

    def kurtarilanlar(self) -> list[dict[str, Any]]:
        """Recovered rows still waiting for the person (this computer only)."""
        return [r for r in self.kasa.oku(RECOVERED)[0] or [] if isinstance(r, dict) and r.get("durum") == "bekliyor"]

    def geri_koy(self, rid: str) -> None:
        """Put a recovered row back into its collection (replacing a row with the same id); KeyError when none."""
        with self.kilit():
            rows = self.kasa.oku(RECOVERED)[0] or []
            r = next((x for x in rows if x.get("id") == rid and x.get("durum") == "bekliyor"), None)
            if r is None:
                raise KeyError(rid)
            data, version = self.oku(r["liste"])
            data = data if isinstance(data, list) else []
            row = r["satir"]
            same = [i for i, x in enumerate(data) if isinstance(x, dict) and row.get("id") and x.get("id") == row["id"]]
            if same:
                data[same[0]] = row
            else:
                data.append(row)
            self.yaz(r["liste"], data, version)
            r["durum"] = "geri_kondu"
            self.kasa.yaz(RECOVERED, rows, None)

    # ------------------------------------------------------------ the switch's move, in the background (audit M2)
    def _start_move(self, added: set[str], removed: set[str]) -> None:
        with self.kilit():
            j = self._journal(MOVE)
            prev = _load(j) if j.is_file() else {"ekle": [], "cikar": []}
            add = (set(prev["ekle"]) | added) - removed
            rem = (set(prev["cikar"]) | removed) - added
            atomic_write(str(j), {"ekle": sorted(add), "cikar": sorted(rem), "acik": prev.get("acik", "")})
        self._kick()

    def _kick(self) -> None:
        if not self.otomatik:
            return
        with self._mover_lock:
            self._done.clear()
            if self._mover is not None and self._mover.is_alive():
                return  # it reads the journal again before it stops
            self._mover = threading.Thread(target=self._run, daemon=True, name="yalniz-burada-tasima")
            self._mover.start()

    def _run(self) -> None:
        while True:
            try:
                if self.tasi():
                    with self._mover_lock:
                        if not self._journal(MOVE).is_file():
                            self._done.set()
                            self._mover = None
                            return
                    continue  # switched again while it moved: the next round right away
            except Exception as e:  # noqa: BLE001 - the move never stops the desk; it is said and tried again
                print(f"keep-on-this-computer move: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
            time.sleep(self.bekleme)

    def bekle(self, timeout: float = 30) -> bool:
        """Wait until no move is pending (tests; the screen polls the project's state instead)."""
        return self._done.wait(timeout)

    def tasi(self) -> bool:
        """One try of the pending move. True: nothing left to move. False: a file is held open (said on the
        project) or a newer switch came in; the next try is in `bekleme` seconds."""
        j = self._journal(MOVE)
        if not j.is_file():
            return True
        if self.readonly or (self.blocked and self.blocked()):
            return False
        rec = _load(j)
        self._tl.mover = True
        try:
            self.move(set(rec["ekle"]), set(rec["cikar"]))
        except OSError as e:
            held = os.path.basename(str(e.filename)) if getattr(e, "filename", None) else ""
            with self.kilit():
                if j.is_file():
                    atomic_write(str(j), {**_load(j), "acik": held or "?"})
            return False
        finally:
            self._tl.mover = False
        with self.kilit():
            now = _load(j)
            if now.get("ekle") != rec["ekle"] or now.get("cikar") != rec["cikar"]:
                return False  # switched again meanwhile: one more round
            os.replace(j, j.with_suffix(".bitti"))
        return True

    # ------------------------------------------------------------ moving in and out
    def _archive(self) -> Path:
        d = self.kok / "arsiv" / time.strftime("%Y%m%d-%H%M%S")
        n = 0
        while d.exists():
            n += 1
            d = d.with_name(d.name.split("~")[0] + f"~{n}")
        d.mkdir(parents=True)
        return d

    def _move_file(self, src: Path, dst: Path, archive: Path) -> None:
        """Copy, verify by hash, then the source goes to the archive (never deleted)."""
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if _file_hash(src) != _file_hash(dst):
            raise OSError(f"copy of {src.name} does not match; nothing moved")
        target = archive / src.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(target))

    def _move_tree(self, src: Path, dst: Path, archive: Path) -> None:
        if not src.is_dir():
            return
        for f in sorted(p for p in src.rglob("*") if p.is_file()):
            rel = f.relative_to(src)
            self._move_file(f, dst / rel, archive / rel.parent)
        archive.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(archive / ("_" + src.name)))  # the emptied folder (files already archived)

    def _take_attachments(self, rows: Any) -> None:
        folder = Path(self.root) / "ekler"
        if not folder.is_dir():
            return
        names = {n for n in _attachment_names(rows) if (folder / n).is_file()}
        if names:
            archive = self._archive() / "ekler"
            for n in sorted(names):
                self._move_file(folder / n, self.kok / "ekler" / n, archive)

    def attachment(self, name: str) -> str | None:
        f = self.kok / "ekler" / os.path.basename(name)
        return str(f) if f.is_file() else None

    ROUNDS = 8

    def move(self, added: set[str], removed: set[str]) -> None:
        """A project switched on or off: every collection is split again (verified by hash) until what is kept here
        stops changing (a card first, then what is about the card), the ledger and undo lines follow, and so do
        attachments and the project folder. Old synced copies go to the archive. One collection at a time under the
        folder lock (versioned, audit L5); files are moved outside it."""
        archive = self._archive()
        veri = Path(self.root)
        for _ in range(self.ROUNDS):
            start = self.owned()
            for f in sorted(veri.glob("*.json")):
                name = f.stem
                if name == "projeler" or not re.fullmatch(r"[a-z0-9_]+", name):
                    continue
                with self.kilit():
                    data, version = self.oku(name)
                    want = digest(data)
                    if not (archive / f.name).exists():  # the folder's copy as it was before the switch
                        shutil.copy2(f, archive / f.name)
                    self.yaz(name, data, version)
                    if digest(self.oku(name)[0]) != want:
                        shutil.copy2(archive / f.name, f)  # put the folder back as it was
                        raise RuntimeError(f"{name}: the split did not read back the same; restored")
            if self.owned() == start:
                break
        else:  # audit M6: never silently half done
            raise RuntimeError(f"what is kept here did not settle in {self.ROUNDS} rounds; the move tries again")
        for fname in JSONL:
            with self.kilit():
                self._move_lines(veri / fname, Path(self.kasa.root) / fname, archive)
        if added and (veri / ".gecmis").is_dir():  # versions kept before hold the content, so they move out too
            self._move_tree(veri / ".gecmis", Path(self.hist.root) / ".gecmis", archive / "gecmis")
        projects = veri.parent / "projeler"
        for pid in added:
            self._move_tree(projects / folder_key(pid), self.kok / "projeler" / folder_key(pid), archive / "projeler")
        for pid in removed:
            back = self.kok / "projeler" / folder_key(pid)
            self._move_tree(back, projects / folder_key(pid), archive / "projeler-geri")
        if added:
            self._take_index({folder_key(i) for i in added}, archive / "calisma_klasoru")
        if removed:
            self._return_attachments(archive / "ekler-geri")

    def _take_index(self, keys: set[str], archive: Path) -> None:
        """The work folder's search index (calisma_klasoru, in the data folder) keeps no text of a kept project's
        files: those entries and their text files move here (verified, archived), the index is written without them."""
        folder = Path(self.root).parent / "calisma_klasoru"
        index_file = folder / "index.json"
        if not index_file.is_file():
            return
        index = json.loads(index_file.read_bytes().decode("utf-8"))
        root = Path(str(index.get("root") or ""))
        gone = [(Path(self.root).parent / "projeler" / k).resolve() for k in keys]
        keep, out = [], []
        for e in index.get("files") or []:
            p = (root / str(e.get("path") or "")).resolve()
            (out if any(p == g or g in p.parents for g in gone) else keep).append(e)
        if not out:
            return
        for e in out:
            text = str(e.get("text") or "")
            if text and (folder / text).is_file():
                self._move_file(folder / text, self.kok / "calisma_klasoru" / text, archive)
        archive.mkdir(parents=True, exist_ok=True)
        shutil.copy2(index_file, archive / "index.json")
        atomic_write(str(index_file), {**index, "files": keep})

    def _return_attachments(self, archive: Path) -> None:
        """Attachments a synced row names again (its project switched off) go back to the folder."""
        here = self.kok / "ekler"
        if not here.is_dir():
            return
        named: set[str] = set()
        for f in Path(self.root).glob("*.json"):
            if re.fullmatch(r"[a-z0-9_]+", f.stem):
                named |= _attachment_names(FileStore.oku(self, f.stem)[0])
        for n in sorted(p.name for p in here.iterdir() if p.is_file() and p.name in named):
            self._move_file(here / n, Path(self.root) / "ekler" / n, archive)

    def gecmis(self, name: str, days: int = 30) -> list[dict[str, Any]]:
        here = self.hist.gecmis(name, days)
        seen = {x["surum"] for x in here}
        return sorted(
            [*here, *(x for x in super().gecmis(name, days) if x["surum"] not in seen)], key=lambda x: -x["surum"]
        )

    def eski(self, name: str, version: int) -> Any:
        try:
            return self.hist.eski(name, version)
        except KeyError:
            return super().eski(name, version)

    def _move_lines(self, synced: Path, local: Path, archive: Path) -> None:
        """Ledger and undo lines: this computer's file first, then the folder's. A line in both (a move a crash cut
        short) is counted once, so resuming never doubles or drops one."""
        both = [
            p.read_text(encoding="utf-8", errors="replace").splitlines() if p.is_file() else [] for p in (synced, local)
        ]
        union = Counter(x for x in both[0] if x) | Counter(x for x in both[1] if x)
        if not union:
            return

        def mine(line: str) -> bool:
            try:
                return self.belongs(json.loads(line), own_ids=False)
            except ValueError:
                return False

        out: tuple[list[str], list[str]] = ([], [])
        for line in dict.fromkeys(x for x in both[0] + both[1] if x):
            out[mine(line)].extend([line] * union[line])
        if Counter(out[0]) + Counter(out[1]) != union:
            raise RuntimeError("ledger lines would be lost; nothing moved")
        for p in (synced, local):
            if p.is_file() and not (archive / (p.parent.name + "-" + p.name)).exists():
                shutil.copy2(p, archive / (p.parent.name + "-" + p.name))
        for p, lines_ in ((local, out[1]), (synced, out[0])):
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(p.suffix + ".tmp")
            tmp.write_bytes("".join(x + "\n" for x in lines_).encode("utf-8"))
            os.replace(tmp, p)


def _attachment_names(rows: Any) -> set[str]:
    """File names an attachment field carries: a bare name, or a canvas picture's /api/ek?ad=<name> link."""
    names: set[str] = set()

    def walk(v: Any) -> None:
        if isinstance(v, str):
            m = re.fullmatch(r"/api/ek\?ad=([^&/\\]+)", v)
            name = m.group(1) if m else v
            if name and "/" not in name and "\\" not in name and len(name) < 200:
                names.add(name)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    walk(rows)
    return names


def lines(*paths: str) -> list[str]:
    """Every line of the given jsonl files (the folder's and this computer's), for the screens that read them."""
    out: list[str] = []
    for p in paths:
        if os.path.isfile(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                out += f.readlines()
    return out


__all__ = ["FLAG", "YerelStore", "about", "atomic_write", "digest", "folder_key", "lines"]
