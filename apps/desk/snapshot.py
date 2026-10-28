"""Make an owner copy of a Pano data folder for the Ellipix desk (read-only on the source).

Every source file is opened for reading only; nothing is written next to the source. The optional --api
does one GET of /api/veri on a running Pano to capture the derived views (radar finds, routines, topics ...)
exactly as the owner sees them; it never sends a POST.

    python apps/desk/snapshot.py --pano <pano>/veri --reports <radar>/raporlar --knowledge <studio>/bilgi-merkezi \
        --api http://127.0.0.1:7777 --out <somewhere outside both>/veri-kopya
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import time
import urllib.request
from typing import Any

DERIVED = (
    "takvim radar_tarama metrikler bekci_gecikti denetim uygula bekleyen_degisiklik gundem rutinler tarama_bekci "
    "konular radar_onemli takili nabiz kural karar_izi nobetci telegram_tercih degisiklikler"
).split()


def copy_file(src: str, dst: str) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(src, "rb") as a, open(dst, "wb") as b:  # source: read only
        shutil.copyfileobj(a, b)


def snapshot(pano: str, out: str, reports: str = "", knowledge: str = "", api: str = "") -> dict[str, Any]:
    pano, out = os.path.realpath(pano), os.path.realpath(out)
    if out == pano or out.startswith(pano + os.sep) or pano.startswith(out + os.sep):
        raise SystemExit("--out must be outside the source folder")
    if os.path.exists(out):
        stamp = time.strftime("%Y%m%d-%H%M%S")
        os.replace(out, out + ".eski-" + stamp)  # no delete: the previous copy is kept aside
    n = 0
    for name in os.listdir(pano):
        src = os.path.join(pano, name)
        if os.path.isfile(src) and name.endswith((".json", ".jsonl")) and not name.startswith((".", "tmp")):
            copy_file(src, os.path.join(out, "veri", name))
            n += 1
    att = os.path.join(pano, "ekler")
    if os.path.isdir(att):
        for name in os.listdir(att):
            if os.path.isfile(os.path.join(att, name)) and os.path.getsize(os.path.join(att, name)) < 8 * 1024 * 1024:
                copy_file(os.path.join(att, name), os.path.join(out, "veri", "ekler", name))
    if reports and os.path.isdir(reports):
        for name in os.listdir(reports):
            if name.endswith(".md") and os.path.isfile(os.path.join(reports, name)):
                copy_file(os.path.join(reports, name), os.path.join(out, "raporlar", name))
    for sub in ("kararlar", "dersler"):
        folder = os.path.join(knowledge, sub) if knowledge else ""
        if folder and os.path.isdir(folder):
            for name in os.listdir(folder):
                if name.endswith(".md"):
                    copy_file(os.path.join(folder, name), os.path.join(out, "bilgi", sub, name))
    docs = {}
    try:
        with open(os.path.join(pano, "belgeler.json"), encoding="utf-8") as f:
            docs = json.load(f)
    except (OSError, ValueError):
        pass
    for k, v in docs.items():
        if not k.startswith("_") and isinstance(v, list) and len(v) == 2 and os.path.isfile(str(v[1])):
            copy_file(str(v[1]), os.path.join(out, "belgeler", k + ".md"))
    derived: dict[str, Any] = {}
    if api:
        if not api.startswith(("http://127.0.0.1:", "http://localhost:")):
            raise SystemExit("--api must be a local address")
        with urllib.request.urlopen(api.rstrip("/") + "/api/veri", timeout=60) as r:  # noqa: S310 - local GET only
            full = json.load(r)
        derived = {k: full[k] for k in DERIVED if k in full}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "hesap.json"), "w", encoding="utf-8") as f:
        json.dump(derived, f, ensure_ascii=False)
    marker = {"kind": "owner", "date": time.strftime("%Y-%m-%dT%H:%M:%S"), "files": n}
    with open(os.path.join(out, "KOPYA.json"), "w", encoding="utf-8") as f:
        json.dump(marker, f)
    return marker


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pano", required=True, help="Pano data folder (veri)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--reports", default="")
    ap.add_argument("--knowledge", default="", help="folder with kararlar/ and dersler/")
    ap.add_argument("--api", default="", help="running Pano for the derived views (one GET)")
    a = ap.parse_args()
    print(json.dumps(snapshot(a.pano, a.out, a.reports, a.knowledge, a.api)))


if __name__ == "__main__":
    main()
