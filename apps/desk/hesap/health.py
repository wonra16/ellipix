"""System health for the admin panel: memory, disk, data size, backups, routines, agent queue, local model load.

Reads only. The one network call is a 0.5 s GET to a local model server on this computer (127.0.0.1).
"""

from __future__ import annotations

import ctypes
import json
import os
import shutil
import sys
import urllib.request
from typing import Any

from rota_shared import json_io

from . import backup


def memory() -> dict[str, int]:
    try:
        if sys.platform == "win32":

            class MS(ctypes.Structure):
                _fields_ = [
                    ("len", ctypes.c_ulong),
                    ("load", ctypes.c_ulong),
                    ("total", ctypes.c_ulonglong),
                    ("free", ctypes.c_ulonglong),
                    ("pt", ctypes.c_ulonglong),
                    ("pf", ctypes.c_ulonglong),
                    ("vt", ctypes.c_ulonglong),
                    ("vf", ctypes.c_ulonglong),
                    ("ve", ctypes.c_ulonglong),
                ]

            m = MS()
            m.len = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return {"toplam": m.total, "bos": m.free}
        if os.path.exists("/proc/meminfo"):
            info = dict(line.split(":", 1) for line in open("/proc/meminfo", encoding="ascii"))
            kb = lambda k: int(info[k].strip().split()[0]) * 1024  # noqa: E731
            return {"toplam": kb("MemTotal"), "bos": kb("MemAvailable")}
        pages, size = os.sysconf("SC_PHYS_PAGES"), os.sysconf("SC_PAGE_SIZE")
        return {"toplam": pages * size, "bos": 0}
    except (OSError, ValueError, KeyError, AttributeError):
        return {"toplam": 0, "bos": 0}


def folder_size(path: str) -> int:
    total = 0
    for root, _d, names in os.walk(path):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(root, n))
            except OSError:
                pass
    return total


def local_model() -> dict[str, Any]:
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/ps", timeout=0.5) as r:  # noqa: S310 - loopback
            models = json.load(r).get("models", [])
        return {
            "durum": "acik",
            "yuklu": [m.get("name", "") for m in models],
            "bellek": sum(int(m.get("size_vram") or m.get("size") or 0) for m in models),
        }
    except (OSError, ValueError):
        return {"durum": "kapali", "yuklu": [], "bellek": 0}


def report(data: str) -> dict[str, Any]:
    disk = shutil.disk_usage(data)
    try:
        with open(os.path.join(data, "hesap.json"), encoding="utf-8") as f:
            routines = json.load(f).get("rutinler") or []
    except (OSError, ValueError):
        routines = []
    try:
        with open(os.path.join(data, "veri", "projeler.json"), encoding="utf-8") as f:
            projects = json.load(f)
    except (OSError, ValueError):
        projects = []
    waiting = sum(
        1
        for p in projects
        if isinstance(p, dict)
        for a in (p.get("adimlar") or [])
        if isinstance(a, dict) and not a.get("yapildi") and str(a.get("kim", "")).lower() not in ("sen", "")
    )
    backups = backup.listing(data)
    return {
        "bellek": memory(),
        "disk": {"toplam": disk.total, "bos": disk.free},
        "veri_boyutu": folder_size(data),
        "yedek": {"sayi": len(backups), "son": backups[0]["zaman"] if backups else ""},
        "rutin": {
            "sayi": len(routines),
            "hata": sum(1 for r in routines if isinstance(r, dict) and r.get("durum") in ("hata", "gecikti")),
        },
        "kuyruk": {"ajan_bekleyen": waiting},
        "dosya_degistirme": json_io.stats(),  # swaps another program held up (antivirus, indexer), this run
        "yerel_model": local_model(),
        "python": sys.version.split()[0],
    }
