"""Store interface of the desk (WS-1 contract, frozen 26 Oct; PgStore in rota_api implements the same calls).

    oku(name)                          -> (data, version)          missing collection -> (None, 0)
    yaz(name, data, expected_version)  -> new version              raises VersionConflict on a lost race
    olay(record)                       -> None                     one line in the change ledger

A collection is one JSON document (a list or an object) named [a-z0-9_]+. Versions start at 0 for a
missing collection and go up by exactly one per write. There is no delete call (no delete path, by rule).
"""

from __future__ import annotations

import gzip
import json
import os
import re
import tempfile
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Protocol

from rota_shared import json_io

NAME = re.compile(r"[a-z0-9_]+")
LEDGER = "degisiklikler.jsonl"


class VersionConflict(Exception):
    """Somebody else wrote the collection after you read it."""

    code = "VERSION_CONFLICT"


class ReadOnly(Exception):
    """The store is a read-only view (owner live mode)."""

    code = "READ_ONLY"


class Store(Protocol):
    def oku(self, name: str) -> tuple[Any, int]: ...

    def yaz(self, name: str, data: Any, expected_version: int | None = None) -> int: ...

    def olay(self, record: dict[str, Any]) -> None: ...


def _check(name: str) -> str:
    if not NAME.fullmatch(name or ""):
        raise ValueError(f"collection name: {name!r}")
    return name


class FileStore:
    """One folder of JSON files (the Pano data format). Versions live in .surum.json next to them.

    Writes: in-process lock + cross-process lock file + version check + atomic replace (temp file, os.replace).
    A file that exists but cannot be parsed is never overwritten (oku raises, so no empty list replaces data).
    """

    def __init__(self, root: str, readonly: bool = False) -> None:
        self.root = os.path.realpath(root)
        self.readonly = readonly
        self.blocked: Any = None  # () -> bool: the folder is open on another computer (#338), nothing is written
        self._lock = threading.RLock()
        self._held = threading.local()  # how deep this thread is inside kilit(): the lock file is taken once

    @contextmanager
    def kilit(self) -> Iterator[None]:
        """The folder's write lock (in-process + the .kilit file other processes respect); a thread that already
        holds it may enter again (a write that triggers more writes, #441 keep-here moves)."""
        depth = getattr(self._held, "n", 0)
        with self._lock:
            if depth:
                self._held.n = depth + 1
                try:
                    yield
                finally:
                    self._held.n = depth
                return
            os.makedirs(self.root, exist_ok=True)
            with _FileLock(os.path.join(self.root, ".kilit")):
                self._held.n = 1
                try:
                    yield
                finally:
                    self._held.n = 0

    def path(self, name: str) -> str:
        return os.path.join(self.root, _check(name) + ".json")

    def _versions(self) -> dict[str, int]:
        try:
            v = json.loads(json_io.read_bytes(os.path.join(self.root, ".surum.json")).decode("utf-8"))
            return v if isinstance(v, dict) else {}
        except (OSError, ValueError):
            return {}

    def oku(self, name: str) -> tuple[Any, int]:
        p = self.path(name)
        if not os.path.exists(p):
            return None, 0
        data = json.loads(json_io.read_bytes(p).decode("utf-8"))  # parsed outside the lock
        if self.readonly:  # a live view never writes, so the file's change time is its version
            return data, int(os.stat(p).st_mtime_ns // 1000)
        return data, int(self._versions().get(name, 1))

    def yaz(self, name: str, data: Any, expected_version: int | None = None) -> int:
        if self.readonly or (self.blocked and self.blocked()):
            raise ReadOnly(name)
        with self.kilit():  # a new, empty workspace has no veri/ folder until its first write (kilit makes it)
            return self._yaz(name, data, expected_version)

    def _yaz(self, name: str, data: Any, expected_version: int | None) -> int:
        """The write itself; the caller holds kilit()."""
        p = self.path(name)
        versions = self._versions()
        current = int(versions.get(name, 1 if os.path.exists(p) else 0))
        if expected_version is not None and expected_version != current:
            raise VersionConflict(f"{name}: expected {expected_version}, found {current}")
        if os.path.exists(p):  # history: the replaced version is kept (undo, restore; 30 days in view)
            self._keep(name, current, p)
        _atomic_write(p, data)
        versions[name] = current + 1
        _atomic_write(os.path.join(self.root, ".surum.json"), versions)
        return current + 1

    def _keep(self, name: str, version: int, path: str) -> None:
        folder = os.path.join(self.root, ".gecmis", name)
        os.makedirs(folder, exist_ok=True)
        with open(path, "rb") as src, gzip.open(os.path.join(folder, f"{version}.json.gz"), "wb") as dst:
            dst.write(src.read())

    def gecmis(self, name: str, days: int = 30) -> list[dict[str, Any]]:
        """Kept versions of a collection, newest first (FileStore extra, not in the Store contract)."""
        folder = os.path.join(self.root, ".gecmis", _check(name))
        limit = time.time() - days * 86400
        out = []
        if os.path.isdir(folder):
            for f in os.listdir(folder):
                if f.endswith(".json.gz") and f[:-8].isdigit():
                    st = os.stat(os.path.join(folder, f))
                    if st.st_mtime >= limit:
                        out.append({"surum": int(f[:-8]), "zaman": int(st.st_mtime), "boyut": st.st_size})
        return sorted(out, key=lambda x: -x["surum"])

    def eski(self, name: str, version: int) -> Any:
        """The content a collection had at `version` (KeyError when not kept)."""
        f = os.path.join(self.root, ".gecmis", _check(name), f"{int(version)}.json.gz")
        if not os.path.isfile(f):
            raise KeyError(f"{name}@{version}")
        with gzip.open(f, "rb") as src:
            return json.loads(src.read().decode("utf-8"))

    def olay(self, record: dict[str, Any]) -> None:
        if self.readonly or (self.blocked and self.blocked()):
            raise ReadOnly(LEDGER)
        with self._lock, open(os.path.join(self.root, LEDGER), "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def atomic_write(path: str, data: Any) -> None:
    """Write `path` whole or not at all (#338): a temp file beside it, flushed to disk, then the swap. The old file
    is never opened for writing, so it is never truncated. A file a sync app holds is retried by json_io.replace;
    if it stays held, the old file stays as it was and the error goes up. Bytes are written as they are (a file
    put back by the project folder history, pano_core.dosya_gecmisi); anything else as JSON."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        json_io.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)  # our own temp file, never the person's data
        raise


_atomic_write = atomic_write


class _FileLock:
    """Same lock file the Pano tools use (.kilit, O_EXCL); a stale lock older than 60 s is taken over."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.fd = -1

    def __enter__(self) -> _FileLock:
        start = time.time()
        while True:
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                try:
                    if time.time() - os.path.getmtime(self.path) > 60:
                        os.remove(self.path)  # a lock file is not user data
                        continue
                except OSError:
                    continue
                if time.time() - start > 15:
                    raise TimeoutError("lock") from None
                time.sleep(0.05)

    def __exit__(self, *exc: object) -> None:
        os.close(self.fd)
        os.remove(self.path)
