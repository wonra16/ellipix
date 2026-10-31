"""Run log and learning for the capability picker (pillar 2: the system picks the best and learns with use).

A run (kosu) is one use of one card on one step: which step, which card, which route, how it ended, what it cost and
how long it took. It holds no personal data: ids and numbers only, never free text or who did it.

Learning is simple on purpose, so a person can read it back: each card's success rate with a prior of one success and
one failure, every run weighted by its age (half-life YARI_OMUR_GUN days). The rate moves the card at most AGIRLIK
points in the picker (a tag match is worth 3), so evidence of use reorders close candidates and never lifts a card
that does not match the step. No model here (#450).

The decision-model layer (#454) is an interface only: a small model may later reorder the rule picker's list; it is
off by default (model=None), never adds a card the rules did not offer, and every choice is logged with its
candidates so such a model can be distilled from the log later.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from datetime import datetime
from typing import Any, Protocol

from rota_shared import yetenek

SONUCLAR = ("tamam", "basarisiz", "degisti")  # done, failed, replaced by another card
YOLLAR = ("ajan", "kisi", "tarif", "baglanti")  # agent ran it, the person did, outside tool by recipe, a connection
# a delivered part (merge gate)
TURLER = ("gorsel", "video", "svg", "metin", "json", "docx", "xlsx", "pptx", "pdf", "ses")
YARI_OMUR_GUN = 60.0
ONSEL = (1.0, 1.0)  # Beta prior: one success, one failure (a new card starts at 50 %)
AGIRLIK = 4.0  # the most the run log moves a card, in picker points
AJAN_BEYANI = 0.5  # an agent's own "done" with no delivered file weighs half a person's acceptance (Tur 14 audit)
EN_FAZLA = 5000  # records kept; the oldest go first
TERFI = 2  # projects a card must have worked in before every project learns from it (E3)
KARAR_MODELI = "gerekir"  # #450 mark: the decision layer needs a model; the rule path does not
_KIMLIK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_./-]{0,159}$")
_TL_UST = 1_000_000.0
_SURE_UST = 30 * 86400


class KosuHata(ValueError):
    def __init__(self, alan: str) -> None:
        super().__init__(alan)
        self.alan = alan


def _kimlik(v: Any, alan: str, bos: bool = False, kucuk: bool = True) -> str | None:
    if v in (None, "") and bos:
        return None
    s = str(v or "").strip()
    s = s.lower() if kucuk else s
    if not _KIMLIK.match(s) or ".." in s:
        raise KosuHata(alan)
    return s


def dosya_gecerli(v: Any) -> bool:
    """A delivered file's name passes the log's rule: relative, a fixed alphabet, no "..", never a drive or root."""
    try:
        return _kimlik(v, "dosya", kucuk=False) is not None
    except KosuHata:
        return False


def _sayi(v: Any, alan: str, ust: float) -> float | None:
    if v is None or v == "":
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0 <= v <= ust:
        raise KosuHata(alan)
    return float(v)


def temiz(r: Any) -> dict[str, Any]:
    """A run as we keep it (the trust boundary): known fields, ids in a fixed alphabet, numbers in range.
    Raises KosuHata(field) on the first bad field. The caller adds id and time."""
    if not isinstance(r, dict):
        raise KosuHata("kosu")
    sonuc = str(r.get("sonuc") or "")
    if sonuc not in SONUCLAR:
        raise KosuHata("sonuc")
    yol = str(r.get("yol") or "")
    if yol not in YOLLAR:
        raise KosuHata("yol")
    puan = r.get("puan")
    if puan is not None and (isinstance(puan, bool) or puan not in (1, 2, 3, 4, 5)):
        raise KosuHata("puan")
    tur = r.get("tur")
    if tur is not None and tur not in TURLER:
        raise KosuHata("tur")
    out: dict[str, Any] = {
        "proje": _kimlik(r.get("proje"), "proje"),
        "plan": _kimlik(r.get("plan"), "plan", bos=True),
        "adim": _kimlik(r.get("adim"), "adim"),
        "kart": _kimlik(r.get("kart"), "kart"),
        "yol": yol,
        "sonuc": sonuc,
        "puan": puan,
        "tl": _sayi(r.get("tl"), "tl", _TL_UST),
        "sure_sn": _sayi(r.get("sure_sn"), "sure_sn", _SURE_UST),
        "yerine": _kimlik(r.get("yerine"), "yerine", bos=True),  # the card that replaced this one
        "tur": tur,
        "dosya": _kimlik(
            r.get("dosya"), "dosya", bos=True, kucuk=False
        ),  # a delivered part, relative to the project folder
    }
    if isinstance(r.get("kullanildi"), bool):  # read from the agent's session by the desk: was the tool really called
        out["kullanildi"] = r["kullanildi"]
    aday = r.get("adaylar")
    if aday is not None:  # the picker's list when the card was chosen: what a decision model learns from
        if not isinstance(aday, list) or len(aday) > yetenek.EN_COK:
            raise KosuHata("adaylar")
        out["adaylar"] = [_kimlik(a, "adaylar") for a in aday]
    if sonuc == "degisti" and not out["yerine"]:
        raise KosuHata("yerine")
    return {k: v for k, v in out.items() if v is not None}


def deger(r: dict[str, Any]) -> float:
    """How well one run went, 0..1: a failed or replaced run is 0; a done run is 1, or its 1-5 rating scaled."""
    if r.get("sonuc") != "tamam":
        return 0.0
    p = r.get("puan")
    return (int(p) - 1) / 4 if isinstance(p, int) and not isinstance(p, bool) else 1.0


def _yas_gun(zaman: str, simdi: datetime) -> float:
    try:
        return max(0.0, (simdi - datetime.fromisoformat(zaman)).total_seconds() / 86400)
    except (TypeError, ValueError):
        return 0.0  # an unreadable time counts as today: never silently dropped


def basari_projeleri(gunluk: Iterable[dict[str, Any]]) -> dict[str, set[str]]:
    """{card id: the projects where it worked at least once}: a done run worth >= 0.5 that a person accepted or that
    left a delivered file. An agent's own file-less claim never promotes a card, and a row the desk marked
    proje_var False (a project name that does not exist) never counts (wave 2 audit: two made-up projects and two
    claims would have promoted a card for everyone)."""
    out: dict[str, set[str]] = {}
    for r in gunluk:
        if not (isinstance(r, dict) and r.get("kart") and r.get("proje") and deger(r) >= 0.5):
            continue
        if (r.get("yazan") == "kisi" or r.get("dosya")) and r.get("proje_var") is not False:
            out.setdefault(str(r["kart"]), set()).add(str(r["proje"]))
    return out


def ogren(gunluk: Iterable[dict[str, Any]], simdi: datetime, proje: str | None = None) -> dict[str, dict[str, Any]]:
    """{card id: {n, basarili, oran, ayar, projeler, genel, kapsam}} from the run log. n and basarili are plain counts
    (what a person reads); oran and ayar use the age weights. ayar is the picker shift in -AGIRLIK..AGIRLIK.

    E3 (scoped learning, ECC continuous-learning's promotion rule, counted, no model): projeler is how many projects
    the card worked in; with TERFI or more it is genel and every project learns from all its runs. proje None = the
    whole workspace (every run counts). With a proje, a card that is not genel learns only from that project's runs
    (kapsam "proje"); a card never used there and not promoted is left out, so one project's luck does not move
    another's picks."""
    # a tool chosen but never called taught nothing: the person's yes was about the work, not about it (31 Oct)
    rows = [r for r in gunluk if isinstance(r, dict) and r.get("kart") and r.get("kullanildi") is not False]
    basari = basari_projeleri(rows)
    genel = {k for k, v in basari.items() if len(v) >= TERFI}
    if proje is not None:
        here = proje.strip().lower()  # the log keeps ids lower-cased (temiz)
        rows = [r for r in rows if str(r["kart"]) in genel or r.get("proje") == here]
    acc: dict[str, list[float]] = {}
    for r in rows:
        w = 0.5 ** (_yas_gun(str(r.get("zaman") or ""), simdi) / YARI_OMUR_GUN)
        if r.get("yazan") == "ajan" and r.get("sonuc") == "tamam" and not r.get("dosya"):
            w *= AJAN_BEYANI
        a = acc.setdefault(str(r["kart"]), [0, 0, 0.0, 0.0])
        v = deger(r)
        a[0] += 1
        a[1] += 1 if v >= 0.5 else 0
        a[2] += w * v
        a[3] += w
    out = {}
    for kid, (n, ok, ws, wn) in acc.items():
        oran = (ws + ONSEL[0]) / (wn + ONSEL[0] + ONSEL[1])
        out[kid] = {
            "n": int(n),
            "basarili": int(ok),
            "oran": round(oran, 3),
            "ayar": round(2 * AGIRLIK * (oran - 0.5), 2),
            "projeler": len(basari.get(kid, ())),
            "genel": kid in genel,
            "kapsam": "genel" if proje is None or kid in genel else "proje",
        }
    return out


def neden(kart: dict[str, Any], bilgi: dict[str, Any] | None) -> dict[str, Any]:
    """Why this card, as data (the face words it from its own text): the evidence the card carries, its record with us
    (kullanim None = never used here yet; kapsam says whether the rate is this project's or the workspace's) and what
    it costs the agent's context (baglam, U5: None = not measured)."""
    kanit = str(kart.get("kanit") or "").strip()[:200] or None
    baglam = yetenek.baglam(kart)
    out: dict[str, Any] = {"kart": kart.get("id"), "kanit": kanit, "kullanim": None, "baglam": baglam}
    if bilgi:
        out["kullanim"] = {
            "n": bilgi["n"],
            "basarili": bilgi["basarili"],
            "yuzde": round(100 * bilgi["oran"]),
            "kapsam": bilgi.get("kapsam", "genel"),
            "projeler": bilgi.get("projeler", 0),
        }
    return out


class KararModeli(Protocol):
    """A small model that may reorder the rule picker's candidates for one step (#454). Off by default."""

    ad: str

    def sirala(self, adim: dict[str, Any], adaylar: list[dict[str, Any]]) -> list[str]: ...


def sec(
    kartlar: list[dict[str, Any]],
    metin: str,
    etiketler: list[str] | None = None,
    sektorler: list[str] | None = None,
    asama: str = "",
    gunluk: Iterable[dict[str, Any]] = (),
    simdi: datetime | None = None,
    model: KararModeli | None = None,
    kanit: dict[str, float] | None = None,
    proje: str | None = None,
) -> dict[str, Any]:
    """The picker with what use has taught: {kartlar, kural_sirasi, model, neden: [..]}.
    kural_sirasi is the rule order (logged for distilling); a model, when one is given, may only reorder that list.
    proje: the plan's project, so learning is scoped (ogren, E3); None = the whole workspace."""
    bilgi = ogren(gunluk, simdi or datetime.now(), proje)
    ayar = {k: v["ayar"] for k, v in bilgi.items()}
    aday = yetenek.sec(kartlar, metin, etiketler, sektorler, asama, kanit, ayar=ayar)
    kural = [str(k["id"]) for k in aday]
    secilen, model_adi = aday, None
    if model is not None:
        sira = model.sirala({"metin": metin, "etiketler": etiketler or [], "asama": asama}, aday)
        by_id = {str(k["id"]): k for k in aday}
        yeni = [by_id[i] for i in dict.fromkeys(sira) if i in by_id]  # never a card outside the rule list
        secilen = yeni + [k for k in aday if k not in yeni]
        model_adi = str(getattr(model, "ad", "model"))[:60]
    return {
        "kartlar": secilen,
        "kural_sirasi": kural,
        "model": model_adi,
        "neden": [neden(k, bilgi.get(str(k["id"]))) for k in secilen],
    }
