"""'Delete my account' on the local desk (KVKK m.7, apps/site/kvkk.html#silme).

The product rule is "no delete, archive"; personal data on request is its one exception. What happens:

* every collection in veri/*.json becomes an **event skeleton** in ``arsiv/olay-iskeleti-<date>.json`` (record kind,
  status and dates; ids replaced by a one-way hash so links between records survive but no name does), then the
  collection is emptied. Settings keep only language and theme.
* change logs (``*.jsonl``) keep only "when" and "which list"; kept versions (``.gecmis``) go, they hold old text.
* files the person made or brought (reports, documents, project files, shares, sounds, craft notes, thumbnails,
  Radar folder, backups, the import record and ``hesap.json``) are removed; the cloud link is cut.
* ``KOPYA.json`` stays so the desk still opens (empty).

Refused on the sample (made-up data) and on a live view (read-only). The caller checks person + Origin + the typed
word; this module only does the work and counts it, so a preview can say what would go before anything does.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import time
from typing import Any

CONTENT_ROOTS = ("raporlar", "bilgi", "belgeler", "projeler", "paylasim", "ses", "zanaat", "kucuk", "radar", "yedekler")
LOOSE_FILES = ("hesap.json", "aktarma.json")
KEEP_SETTINGS = ("dil", "tema")
# fields an event skeleton keeps: kind, status and dates, never text
KIND_KEYS = {"tur", "durum", "asama", "seviye", "oncelik", "kind", "status"}
DATE_KEYS = {"tarih", "olusturma", "guncel", "guncelleme", "baslangic", "bitis", "son_tarih", "zaman", "sonuc_tarih"}
REF_KEYS = {"id", "proje", "proje_id", "plan_id", "kart_id", "work_id"}
SLUG = re.compile(r"[a-z0-9_.-]{1,24}")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}([T ][0-9:.+Z-]{0,20})?")
DOTTED_I = chr(0x130)  # Turkish capital I with dot (source stays ASCII)
WORDS = {"tr": ("S" + DOTTED_I + "L", "SIL"), "en": ("DELETE",)}


def confirmed(word: Any) -> bool:
    w = str(word or "").strip().replace("i", DOTTED_I).upper()
    return any(w == x for v in WORDS.values() for x in v)


def _ref(v: Any) -> str:
    return "x" + hashlib.sha256(str(v).encode("utf-8")).hexdigest()[:12]


def iskelet(x: Any) -> Any:
    """A record reduced to what names no one: kinds, statuses, dates, hashed ids and the shape of nested lists."""
    if isinstance(x, list):
        out = [iskelet(i) for i in x if isinstance(i, (dict, list))]
        return [i for i in out if i not in ({}, [])]
    if not isinstance(x, dict):
        return None
    rec: dict[str, Any] = {}
    for k, v in x.items():
        if k in REF_KEYS and isinstance(v, (str, int)) and v != "":
            rec[k] = _ref(v)
        elif k in KIND_KEYS and isinstance(v, str) and SLUG.fullmatch(v):
            rec[k] = v
        elif k in DATE_KEYS and isinstance(v, str) and DATE.fullmatch(v):
            rec[k] = v
        elif isinstance(v, bool) and k in ("yapildi", "bitti", "arsiv"):
            rec[k] = v
        elif isinstance(v, list) and any(isinstance(i, dict) for i in v):
            inner = iskelet(v)
            if inner:
                rec["_" + str(len(rec))] = inner  # the list's own name may carry a word; its position does not
    return rec


def _files(folder: str) -> int:
    return sum(len(names) for _, _, names in os.walk(folder)) if os.path.isdir(folder) else 0


def _collections(veri: str) -> list[str]:
    if not os.path.isdir(veri):
        return []
    return sorted(f[:-5] for f in os.listdir(veri) if re.fullmatch(r"[a-z0-9_]+\.json", f))


def preview(data: str, roots: dict[str, str]) -> dict[str, int]:
    """What would go: collections emptied into the skeleton, files removed, change-log lines reduced."""
    veri = roots.get("veri") or os.path.join(data, "veri")
    logs = [f for f in os.listdir(veri) if f.endswith(".jsonl")] if os.path.isdir(veri) else []
    lines = 0
    for f in logs:
        with open(os.path.join(veri, f), "rb") as h:
            lines += sum(1 for _ in h)
    files = sum(_files(roots.get(r) or os.path.join(data, r)) for r in CONTENT_ROOTS)
    files += sum(os.path.isfile(os.path.join(data, f)) for f in LOOSE_FILES)
    files += _files(os.path.join(veri, ".gecmis")) + _files(os.path.join(veri, "ekler"))
    return {"koleksiyon": len(_collections(veri)), "dosya": files, "olay_satiri": lines}


def _write(path: str, data: Any) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def delete_personal(data: str, roots: dict[str, str]) -> dict[str, Any]:
    """Do it. Returns the counts and where the skeleton is (relative to the data folder)."""
    veri = roots.get("veri") or os.path.join(data, "veri")
    counts = preview(data, roots)
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
    skeleton: dict[str, Any] = {"silme_tarihi": stamp, "koleksiyonlar": {}, "olaylar": []}
    versions_path = os.path.join(veri, ".surum.json")
    try:
        with open(versions_path, encoding="utf-8") as f:
            versions = json.load(f)
    except (OSError, ValueError):
        versions = {}
    for name in _collections(veri):
        path = os.path.join(veri, name + ".json")
        try:
            with open(path, encoding="utf-8") as f:
                body = json.load(f)
        except (OSError, ValueError):
            body = None  # a broken file is personal content too: it goes, nothing of it is kept
        skeleton["koleksiyonlar"][name] = {"kayit": len(body) if isinstance(body, (list, dict)) else 0}
        skeleton["koleksiyonlar"][name]["iskelet"] = iskelet(body if isinstance(body, list) else [body])
        if name == "ayarlar_v2" and isinstance(body, dict):
            empty: Any = {k: body[k] for k in KEEP_SETTINGS if k in body}
        else:
            empty = {} if isinstance(body, dict) else []
        _write(path, empty)
        versions[name] = int(versions.get(name, 1)) + 1  # a browser holding the old version gets 409, not old data
    if os.path.isdir(veri):
        _write(versions_path, versions)
        for f in sorted(os.listdir(veri)):
            if f.endswith(".jsonl"):
                path = os.path.join(veri, f)
                with open(path, encoding="utf-8", errors="replace") as h:
                    for line in h:
                        try:
                            row = json.loads(line)
                        except ValueError:
                            continue
                        if isinstance(row, dict):
                            when = str(row.get("zaman") or row.get("tarih") or "")[:19]
                            skeleton["olaylar"].append({"zaman": when, "liste": str(row.get("liste", ""))[:24]})
                open(path, "wb").close()
        for sub in (".gecmis", "ekler"):
            shutil.rmtree(os.path.join(veri, sub), ignore_errors=True)
    for r in CONTENT_ROOTS:
        folder = roots.get(r) or os.path.join(data, r)
        if os.path.isdir(folder) and os.path.realpath(folder) != os.path.realpath(data):
            shutil.rmtree(folder, ignore_errors=True)
    for f in LOOSE_FILES:
        if os.path.isfile(os.path.join(data, f)):
            os.remove(os.path.join(data, f))
    arsiv = os.path.join(data, "arsiv")
    os.makedirs(arsiv, exist_ok=True)
    name = f"olay-iskeleti-{stamp[:10]}.json"
    _write(os.path.join(arsiv, name), skeleton)
    return {"ok": True, "silindi": counts, "iskelet": f"arsiv/{name}", "tarih": stamp}
