"""The technique table (K37): a find worth keeping becomes a card with a state and a half-life, and a job's plan reads
the live cards. A trend goes stale fast, a method slowly, a principle never; a stale card stays and says so, and it no
longer enters a plan until it is seen again. Pure functions over the list; the file is ``teknik_kartlari.json`` in the
desk's data folder (the Radar writes it, the plan reads it).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import re
from typing import Any

YARI_OMUR = {"trend": 30, "yontem": 180, "ilke": None}  # days
DURUMLAR = ("goruldu", "sokuldu", "denendi", "olculdu", "hatta")
AD = "teknik_kartlari"
_KELIME = re.compile(r"[^\W\d_]{3,}", re.UNICODE)
_BOS = frozenset("the and for with from this that into your you are was bir icin ile veya gibi olan".split())


def _kelimeler(metin: str) -> set[str]:
    t = str(metin).casefold().replace("\u0307", "").replace("\u0131", "i")
    return {w for w in _KELIME.findall(t) if w not in _BOS}


def eskime(k: dict[str, Any]) -> str:
    """The day this card goes stale; '' for a principle."""
    gun = YARI_OMUR.get(str(k.get("tur") or "yontem"))
    if gun is None:
        return ""
    return (dt.date.fromisoformat(str(k["son_gorulme"])[:10]) + dt.timedelta(days=gun)).isoformat()


def bayat(k: dict[str, Any], bugun: str) -> bool:
    son = eskime(k)
    return bool(son) and son < bugun[:10]


def goster(k: dict[str, Any], bugun: str) -> dict[str, Any]:
    return {**k, "eskir": eskime(k), "bayat": bayat(k, bugun)}


def ekle(rows: list[dict[str, Any]], bulgu: dict[str, Any], bugun: str) -> dict[str, Any]:
    """A find becomes a card; the same link again only says it was seen again (a stale card is alive again)."""
    url, ad = str(bulgu.get("url") or "").strip()[:500], " ".join(str(bulgu.get("ad") or "").split())[:160]
    if not ad:
        raise ValueError("ad")
    kid = "tk-" + hashlib.sha256((url or ad).encode("utf-8")).hexdigest()[:10]
    k = next((x for x in rows if x.get("id") == kid), None)
    if k is not None:
        k.update(son_gorulme=bugun[:10])
        k.pop("arsiv", None)
        return k
    tur = str(bulgu.get("tur") or "")
    k = {"id": kid, "ad": ad, "ne": " ".join(str(bulgu.get("ne") or "").split())[:400], "url": url}
    k.update(kaynak=str(bulgu.get("kaynak") or "")[:80], tur=tur if tur in YARI_OMUR else "yontem", durum=DURUMLAR[0])
    k.update(toplandi=bugun[:10], son_gorulme=bugun[:10])
    rows.append(k)
    return k


def degistir(rows: list[dict[str, Any]], kid: str, alan: str, deger: str) -> dict[str, Any]:
    k = next((x for x in rows if x.get("id") == kid), None)
    if k is None:
        raise ValueError("kart")
    if alan == "durum" and deger in DURUMLAR:
        k["durum"] = deger
    elif alan == "tur" and deger in YARI_OMUR:
        k["tur"] = deger
    elif alan == "arsiv":  # nothing is deleted: an archived card leaves the plans and the list's top
        k["arsiv"] = deger == "1"
    else:
        raise ValueError(alan)
    return k


def secim(rows: list[dict[str, Any]], metin: str, bugun: str, n: int = 3) -> list[dict[str, Any]]:
    """The live cards that speak of this job, closest first, as a plan's technique lines (at least two shared words:
    one is how a card about "video" entered every video job)."""
    is_ = _kelimeler(metin)
    aday = []
    for k in rows:
        if k.get("arsiv") or bayat(k, bugun):
            continue
        ortak = len(is_ & _kelimeler(f"{k.get('ad', '')} {k.get('ne', '')}"))
        if ortak >= 2:
            aday.append((ortak, DURUMLAR.index(k.get("durum", DURUMLAR[0])), k))
    aday.sort(key=lambda x: (-x[0], -x[1]))
    return [
        {
            "ad": str(k["ad"])[:80],
            "ne": str(k.get("ne") or "")[:240],
            "kart": k["id"],
            "durum": k["durum"],
            "eskir": eskime(k),
        }
        for _, _, k in aday[:n]
    ]
