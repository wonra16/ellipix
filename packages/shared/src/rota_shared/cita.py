"""Quality bar board (cita paftasi, #455 U8): the best recent work of a field, with its numbers, tools and method.

A pack's optional ``cita`` block (paket.v2 schema) says where to look (radar sources and queries), which measures
count and how many real examples a plan needs (en_az_ornek, default 5). The examples are collected by code
(apps/radar/cita_topla.py, #450) or added by hand from a recipe card; this module only scores and checks them:

    example: {"link", "kaynak", "tarih": "YYYY-MM-DD", "baslik", "olculer": {"izlenme": 120000, ...},
              "araclar": ["CapCut", ...], "aciklama", "yontem", "tepki", "ekleyen": "kod" | "kisi"}

- real = an http(s) link, a source, a date and at least one counted measure as a number (never a made-up one:
  a measure we could not read is left out, not guessed);
- puan = the board-relative 0-1 score: for each counted measure log(1+v)/log(1+max on this board), averaged;
- kartlar = capability cards the example names (araclar first, then its description), matched by name;
- yazim = the parts a model writes (method note, reaction summary), flagged "gerekir"; this module never calls one.
"""

from __future__ import annotations

import math
import re
from datetime import date, timedelta
from typing import Any

from rota_shared import i18n
from rota_shared.yetenek import anahtar

VARSAYILAN_EN_AZ = 5
TARIH = re.compile(r"^\d{4}-\d{2}-\d{2}$")
YAZIM = ("yontem", "tepki")  # written by a model (model: gerekir), never by this code
_KISA_AD = 4  # a tool name shorter than this matches too much free text


def en_az(blok: dict[str, Any]) -> int:
    return int(blok.get("en_az_ornek") or VARSAYILAN_EN_AZ)


def sorunlar(o: Any, olculer: list[str], locale: str = "tr") -> list[str]:
    """Why an example is not a real one; [] means it counts."""
    if not isinstance(o, dict):
        return [i18n.t("cita.ornek_nesne", locale)]
    out = []
    if not re.match(r"^https?://\S+$", str(o.get("link") or "")):
        out.append(i18n.t("cita.ornek_link", locale))
    if not str(o.get("kaynak") or "").strip():
        out.append(i18n.t("cita.ornek_kaynak", locale))
    if not TARIH.match(str(o.get("tarih") or "")):
        out.append(i18n.t("cita.ornek_tarih", locale))
    ham = o.get("olculer")
    v: dict[str, Any] = ham if isinstance(ham, dict) else {}
    if not any(_sayi(v.get(k)) is not None for k in olculer):
        out.append(i18n.t("cita.ornek_olcu", locale, olculer=", ".join(olculer)))
    return out


def _sayi(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 else None


def _ad(k: dict[str, Any]) -> str:
    return anahtar(str(k.get("ad", "")).split(" (")[0].split(":")[0]).strip()


def kartlari_esle(o: dict[str, Any], kartlar: list[dict[str, Any]]) -> list[str]:
    """Card ids the example names: its tool list by name or id, then whole-word names in its description."""
    adlar = {anahtar(str(a)).strip() for a in o.get("araclar") or []}
    metin = str(o.get("aciklama") or "")
    out = []
    for k in kartlar:
        ad = _ad(k)
        if not ad:
            continue
        if ad in adlar or anahtar(str(k.get("id", ""))) in adlar:
            out.append(str(k["id"]))
            continue
        # free text: the name as written (case kept), a whole word not glued by a hyphen ("stop-motion" is no tool)
        yazili = str(k.get("ad", "")).split(" (")[0].split(":")[0].strip()
        if len(yazili) >= _KISA_AD and re.search(r"(?<![\w-])" + re.escape(yazili) + r"(?![\w-])", metin):
            out.append(str(k["id"]))
    return out


def pafta(
    ornekler: list[Any],
    blok: dict[str, Any],
    kartlar: list[dict[str, Any]] | None = None,
    locale: str = "tr",
    bugun: str | None = None,
) -> dict[str, Any]:
    """The scored board: real examples best first, refused ones with their reasons, and how many are missing.
    With tazelik_gun, an example older than that many days before ``bugun`` (default today) is refused: the bar is
    the field's recent best, not its history."""
    olculer = [str(x) for x in blok.get("olculer") or []]
    sinir = ""
    if blok.get("tazelik_gun"):
        gun = date.fromisoformat(bugun) if bugun else date.today()
        sinir = (gun - timedelta(days=int(blok["tazelik_gun"]))).isoformat()
    gercek: list[dict[str, Any]] = []
    reddedilen = []
    gorulen: set[str] = set()
    for o in ornekler:
        s = sorunlar(o, olculer, locale)
        link = str(o.get("link") or "") if isinstance(o, dict) else ""
        if not s and link in gorulen:
            s = [i18n.t("cita.ornek_tekrar", locale)]
        if not s and sinir and str(o["tarih"]) < sinir:
            s = [i18n.t("cita.ornek_eski", locale, tarih=str(o["tarih"]), sinir=sinir)]
        if s:
            reddedilen.append({"link": link, "sorunlar": s})
            continue
        gorulen.add(link)
        gercek.append(dict(o))
    tepe = {k: max((_sayi(o["olculer"].get(k)) or 0.0) for o in gercek) for k in olculer} if gercek else {}
    sayilan = [k for k, v in tepe.items() if v > 0]
    for o in gercek:
        parca = [math.log1p(_sayi(o["olculer"].get(k)) or 0.0) / math.log1p(tepe[k]) for k in sayilan]
        o["puan"] = round(sum(parca) / len(parca), 3) if parca else 0.0
        o["kartlar"] = kartlari_esle(o, kartlar or [])
        o["yazim"] = {f: "gerekir" for f in YAZIM if not str(o.get(f) or "").strip()}
    gercek.sort(key=lambda o: (-o["puan"], -int(str(o["tarih"]).replace("-", ""))))  # a tie: the newer first
    n = en_az(blok)
    return {
        "olculer": olculer,
        "en_az": n,
        "ornekler": gercek,
        "gercek": len(gercek),
        "eksik": max(0, n - len(gercek)),
        "tamam": len(gercek) >= n,
        "reddedilen": reddedilen,
        "olcutler": list(blok.get("olcutler") or []),
    }


def kanit_agirligi(p: dict[str, Any], ust: int = 5) -> dict[str, float]:
    """Card id -> summed score of the top board examples that used it (the selector ranks these first)."""
    out: dict[str, float] = {}
    for o in (p.get("ornekler") or [])[:ust]:
        for k in o.get("kartlar") or []:
            out[k] = round(out.get(k, 0.0) + float(o.get("puan") or 0.0), 3)
    return out


def eksik_metni(p: dict[str, Any], locale: str = "tr") -> str:
    return i18n.t("cita.eksik", locale, n=str(p["gercek"]), en_az=str(p["en_az"]), eksik=str(p["eksik"]))


def tarif(blok: dict[str, Any], locale: str = "tr") -> dict[str, Any]:
    """Recipe card: how a person adds one example by hand when code could not read enough."""
    nerede = [str(k.get("sorgu") or k.get("url") or "") for k in blok.get("kaynaklar") or []]
    return {
        "baslik": i18n.t("cita.tarif_baslik", locale),
        "nerede": [x for x in nerede if x],
        "adimlar": [i18n.t(f"cita.tarif_{i}", locale, olculer=", ".join(blok.get("olculer") or [])) for i in (1, 2, 3)],
        "alanlar": ["link", "kaynak", "tarih", "olculer", "araclar", "aciklama"],
    }
