"""What this job saved you (karar #480): the work delivered, the time it took and what having it done outside would
cost, from a dated, sourced guide table. No tokens, no credits (#391, #404).
Rows and title patterns: veri_tohum/kazanc_fiyatlari.json. Prices per market: veri_tohum/kazanc_bantlari.json
(tr: Bionluk middle half in TRY, Armut's wide range beside it; global: Upwork and Fiverr in USD). A monthly service is
counted apart from one-off work, never added to it.

    GET /api/v2/kazanc   ?proje=&pazar=tr|global   done cards with guide range, total ranges and the time

A card's kind is the earliest place in its title where a row's pattern matches (ties: table order), so
"Metin: 6 posts + Reels script" is copywriting, not video. A card no row fits is listed with no price: unknown is
never zero. Time is the card's own start (basladi) to its acceptance seal (muhur.tarih); a card with either missing
counts as "time unknown".
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from functools import cache
from typing import Any

from pano_core.kart import Hata, kartlar, zarf

_VERI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "veri_tohum")
TOHUM = os.path.join(_VERI, "kazanc_fiyatlari.json")
BANT = os.path.join(_VERI, "kazanc_bantlari.json")
PAZARLAR = ("tr", "global")


@cache
def tablo() -> dict[str, Any]:
    with open(TOHUM, encoding="utf-8") as f:
        t = json.load(f)
    for s in t["satirlar"]:
        s["_re"] = re.compile(s["kalip"], re.I)
    with open(BANT, encoding="utf-8") as f:
        t["bant"] = json.load(f)
    return t


def _fiyat(s: dict[str, Any], pazar: str) -> dict[str, Any]:
    return tablo()["bant"]["satirlar"][s["id"]][pazar]


def satir_bul(baslik: str) -> dict[str, Any] | None:
    best: tuple[int, int, dict[str, Any]] | None = None
    for i, s in enumerate(tablo()["satirlar"]):
        hit = s["_re"].search(baslik)
        if hit and (best is None or (hit.start(), i) < best[:2]):
            best = (hit.start(), i, s)
    return best[2] if best else None


def _sure_sn(k: dict[str, Any]) -> float | None:
    try:
        a = datetime.fromisoformat(str(k["basladi"]))
        b = datetime.fromisoformat(str((k.get("muhur") or {})["tarih"]))
    except (KeyError, TypeError, ValueError):
        return None
    return max(0.0, (b - a).total_seconds())


def hesap(L: list[dict[str, Any]], proje: str, pazar: str = "tr") -> dict[str, Any]:
    t = tablo()
    bant = t["bant"]
    isler, sn, bilinmeyen_sure = [], 0.0, 0
    for k in L:
        if k.get("proje") != proje or k.get("durum") != "bitti":
            continue
        s = satir_bul(str(k.get("baslik") or ""))
        f = _fiyat(s, pazar) if s else None
        d = _sure_sn(k)
        if d is None:
            bilinmeyen_sure += 1
        else:
            sn += d
        isler.append(
            {
                "kart": k["id"],
                "baslik": str(k.get("baslik") or "")[:120],
                "tur": s and s["id"],
                "ad_tr": s and s["ad_tr"],
                "ad_en": s and s["ad_en"],
                "min": f and f["min"],
                "max": f and f["max"],
                "birim": f and f["birim"],
                "armut": f and f.get("armut"),
                "kaynak": f and f["kaynak"],
                "kaynak_ad": f and f["kaynak_ad"],
            }
        )
    fiyatli = [x for x in isler if x["min"] is not None]
    tek = [x for x in fiyatli if x["birim"] == "job"]
    aylik = [x for x in fiyatli if x["birim"] != "job"]
    return {
        "isler": isler,
        "pazar": pazar,
        "para": "USD" if pazar == "global" else "TRY",
        "toplam_min": sum(x["min"] for x in tek) if tek else None,
        "toplam_max": sum(x["max"] for x in tek) if tek else None,
        "aylik_min": sum(x["min"] for x in aylik) if aylik else None,
        "aylik_max": sum(x["max"] for x in aylik) if aylik else None,
        "fiyatsiz": len(isler) - len(fiyatli),
        "sure_sn": round(sn) if len(isler) > bilinmeyen_sure else None,
        "sure_bilinmeyen": bilinmeyen_sure,
        "kaynak_ad": ", ".join(sorted({x["kaynak_ad"] for x in fiyatli})) or "",
        "tarih": bant["tarih"],
        "not_tr": bant["not_tr"][pazar],
        "not_en": bant["not_en"][pazar],
    }


def goster(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    proje = str(req.get("proje") or "").strip()
    if not proje:
        raise Hata("MISSING_FIELD", "proje is required.", field="proje")
    pazar = str(req.get("pazar") or "tr")
    if pazar not in PAZARLAR:
        raise Hata("INVALID_INPUT", "pazar must be tr or global.", field="pazar")
    return zarf(hesap(kartlar(store), proje, pazar))


ROUTES = {("GET", "/api/v2/kazanc"): goster}
