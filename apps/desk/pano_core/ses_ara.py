"""sound_search (31 Oct, rows 11-13): the sounds an agent can really use on this computer, each with its licence.

Two sources. The free pack ships with the desk (veri_tohum/ses_paketi: clearly CC0, every file's source recorded). The
person's own library is whatever they linked in Knowledge > Sounds; it stays theirs: some of its licences (Sonniss)
forbid
shipping or passing the sounds on, so a result says whether it may leave the job (`ships_ok`) and nothing from it is
ever
bundled. A catalog row whose file is gone is set aside at load and counted, never offered. A customer with no library
gets the free pack and a plain sentence saying the library is not there.
"""

from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared import yetenek

from pano_core.kart import oku, zarf

PAKET = Path(__file__).resolve().parents[1] / "veri_tohum" / "ses_paketi"
AUDIO = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac", ".opus", ".aif", ".aiff", ".webm"}
EN_KISA_MUZIK_SN = 20.0  # 31 Oct: the "muzik" category held a rag, a meter and a boat engine; a track is not 3 s long
SERBEST = re.compile(r"\bcc0\b|public domain|kamu mal", re.I)
EN_COK = 50


@lru_cache(maxsize=1)
def sozler() -> dict[str, Any]:
    """The person's words on the sound path (veri_tohum/ses_yolu.json)."""
    return json.loads((PAKET.parent / "ses_yolu.json").read_text(encoding="utf-8"))


def _satir(x: dict[str, Any], base: Path, kaynak: str) -> dict[str, Any] | None:
    """A catalog row as a result, or None when its file is not on this computer."""
    yol = str(x.get("yol") or "")
    if not yol:
        return None
    f = Path(yol) if os.path.isabs(yol) else base / yol
    if f.suffix.lower() not in AUDIO or not f.is_file():
        return None
    sure = x.get("sure")
    sure = float(sure) if isinstance(sure, (int, float)) and not isinstance(sure, bool) else None
    kat = str(x.get("kategori") or "")
    if yetenek.anahtar(kat) == "muzik" and sure is not None and sure < EN_KISA_MUZIK_SN:
        kat = "efekt"  # shorter than any track: it is an effect whatever the old catalog called it
    lisans = str(x.get("lisans") or "")
    serbest = bool(SERBEST.search(lisans))
    return {"id": str(x.get("id") or f.stem), "name": str(x.get("ad") or f.stem), "path": str(f), "category": kat,
            "licence": lisans or "?", "ships_ok": serbest, "seconds": sure, "source": kaynak,
            **({"credit": str(x["kaynak"])} if x.get("kaynak") else {})}  # fmt: skip


@lru_cache(maxsize=4)
def _yukle(klasor: str, degisti: float, kaynak: str) -> tuple[tuple[dict[str, Any], ...], int, tuple[str, ...]]:
    """Reads a catalog once per change: (rows whose file exists, how many were dead, a few dead names)."""
    try:
        data = json.loads((Path(klasor) / "katalog.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return (), 0, ()
    canli, olu = [], []
    for x in data if isinstance(data, list) else []:
        if not isinstance(x, dict):
            continue
        r = _satir(x, Path(klasor), kaynak)
        if r:
            canli.append(r)
        else:
            olu.append(str(x.get("ad") or x.get("yol") or "?"))
    return tuple(canli), len(olu), tuple(olu[:5])


def _katalog(klasor: Path, kaynak: str) -> tuple[tuple[dict[str, Any], ...], int, tuple[str, ...]]:
    try:
        degisti = (klasor / "katalog.json").stat().st_mtime
    except OSError:
        return (), 0, ()
    return _yukle(str(klasor), degisti, kaynak)


def ara(store: Any, sorgu: str = "", kategori: str = "", limit: int = 20) -> dict[str, Any]:
    """The search itself: every word of the query in the sound's name or category. Library first, then the free pack."""
    bag = oku(store, "sound_library", {}) or {}
    yol = str(bag.get("path") or "") if isinstance(bag, dict) else ""
    lib, olu, olu_ad = _katalog(Path(yol), "library") if yol else ((), 0, ())
    paket, _, _ = _katalog(PAKET, "free_pack")
    kelimeler = yetenek.anahtar(str(sorgu or "")).split()
    kat = yetenek.anahtar(str(kategori or ""))

    def uyar(r: dict[str, Any]) -> bool:
        t = yetenek.anahtar(f"{r['name']} {r['category']}")
        return all(s in t for s in kelimeler) and (not kat or yetenek.anahtar(r["category"]) == kat)

    bulunan = [r for r in (*lib, *paket) if uyar(r)]
    out = [
        {**r, **({"licence_note": sozler()["lisans_kisitli"]} if not r["ships_ok"] else {})}
        for r in bulunan[: max(1, min(int(limit or 20), EN_COK))]
    ]
    return {
        "results": out,
        "total": len(bulunan),
        "library": {
            "linked": bool(yol),
            "usable": len(lib),
            "dead_set_aside": olu,
            "dead_sample": list(olu_ad),
            **({} if yol else {"note": sozler()["kutuphane_yok"]}),
        },  # fmt: skip
        "free_pack": {"count": len(paket), "licence": "CC0"},
    }


def sound_search(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/sounds/search {query, category, limit}: read only, agents too."""
    try:
        limit = int(req.get("limit") or 20)
    except (TypeError, ValueError):
        limit = 20
    return zarf(ara(store, str(req.get("query") or "")[:200], str(req.get("category") or "")[:40], limit))


ROUTES = {("POST", "/api/v2/sounds/search"): sound_search}
