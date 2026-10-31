"""One process-wide lock for JSON files that are read while another thread swaps them (#420 Radar, #98 desk store).

Windows refuses os.replace (WinError 5) while another thread has the target open. The desk store and the Radar both
read their files and swap them with os.replace under this one lock; the desk mounts the Radar in the same process, so
the two share it too. The lock covers only the open + read of the bytes (``read_bytes``; parsing happens outside it)
and the os.replace itself. Another program (virus scan, search indexer, a second process) can hold the target for a
moment too: on Windows ``replace`` retries the swap for about 2 s before it gives up. Every retry is counted and
logged (``stats``, the health report), so an antivirus that slows every write is seen, not hidden.
shortcut: the lock is in-process and the retry has a time limit (2 s); upgrade to share-delete opens (CreateFile
FILE_SHARE_DELETE) if the desk and the Radar ever write one file from two processes.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Any

LOCK = threading.RLock()
RETRY = os.name == "nt"  # only Windows refuses a swap for a moment; elsewhere a PermissionError is final
LOG = logging.getLogger("rota.json_io")
_STATS: dict[str, Any] = {"bekleme": 0, "tukenme": 0, "son": ""}  # retries, swaps given up, the last one's time
PARK = ".yarim"  # where the temporary file of a swap that never went through is kept (nothing is deleted)


def stats() -> dict[str, Any]:
    """How often a swap had to wait in this process (the health report shows it)."""
    with LOCK:
        return dict(_STATS)


def read_bytes(path: str) -> bytes:
    """The file's bytes under LOCK; the caller parses them after the lock is let go. Another program peeking refuses an
    open on Windows as it refuses a swap: tried again the same way, since a caller reading that as "no file yet" went on
    to save an empty list over its records (CI 41244884018, a Radar scan's record gone)."""
    tries = 40 if RETRY else 1
    while True:
        tries -= 1
        try:
            with LOCK, open(path, "rb") as f:
                return f.read()
        except PermissionError:
            if not tries:
                raise
        time.sleep(0.05)


def _park(src: str) -> None:
    try:
        d = os.path.join(os.path.dirname(src), PARK)
        os.makedirs(d, exist_ok=True)
        os.replace(src, os.path.join(d, os.path.basename(src)))
    except OSError:
        LOG.warning("could not move the unfinished %s aside", src)


def replace(src: str, dst: str, tries: int = 40) -> None:
    """os.replace under LOCK; on Windows a refused swap (another program peeking) is tried again, 50 ms apart."""
    tries = tries if RETRY else 1
    for attempt in range(tries):
        try:
            with LOCK:
                os.replace(src, dst)
            return
        except PermissionError:
            with LOCK:
                _STATS["son"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                if attempt == tries - 1:
                    _STATS["tukenme"] += 1
                else:
                    _STATS["bekleme"] += 1
            if attempt == tries - 1:
                LOG.error("gave up swapping %s after %d tries; the new content is kept in %s", dst, tries, PARK)
                _park(src)
                raise
            LOG.warning("swap of %s refused (try %d of %d); trying again", dst, attempt + 1, tries)
        time.sleep(0.05)
