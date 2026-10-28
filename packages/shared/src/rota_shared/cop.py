"""Slop gate (cop kapisi, #455): a deterministic check that a draft says something a reader can hold on to.

No model, no network. Five findings, each with a plain reason from i18n (``cop.*``):
- kalip: a stock phrase or cliche (cop.json, TR + EN), e.g. "we turn your dreams into reality";
- dolgu_acilis: a filler opening ("in today's world", "have you ever wondered");
- varsayilan_stil: default image-prompt markers ("highly detailed, 8k, trending on artstation");
- ayni: two variants that are nearly the same text (word 3-gram overlap at or above AYNI_ESIK);
- somut_yok: a longer text with no concrete specific at all (no number, unit, name, place or quote).
Phrases match case-, accent- and dotless-i-insensitive at a word start, any suffix allowed (yetenek.anahtar folds
the letters); a prompt marker matches as a whole word.
"""

from __future__ import annotations

import json
import re
from functools import cache
from itertools import combinations
from pathlib import Path
from typing import Any

from rota_shared import i18n
from rota_shared.yetenek import anahtar

VERI = Path(__file__).parent / "cop.json"
AYNI_ESIK = 0.6  # Jaccard of word 3-grams: above this two "variants" are one text said twice
SOMUT_EN_AZ_SOZ = 12  # shorter texts (a title, a button) are not asked for specifics


@cache
def _veri() -> dict[str, Any]:
    return dict(json.loads(VERI.read_text(encoding="utf-8")))


def _desen(ifadeler: list[str], son: str) -> list[tuple[str, re.Pattern[str]]]:
    return [(i, re.compile(r"(?<![a-z0-9])" + re.escape(anahtar(i)) + son)) for i in ifadeler]


@cache
def _desenler(tur: str) -> tuple[tuple[str, re.Pattern[str]], ...]:
    d = _veri()[tur]
    ifadeler = [*d.get("tr", []), *d.get("en", [])] if isinstance(d, dict) else list(d)
    # Turkish adds suffixes to a phrase ("donustur-uyoruz"); a prompt marker is a whole word ("8k" is not "8kg")
    return tuple(_desen(ifadeler, r"(?![a-z0-9])" if tur == "varsayilan_stil" else ""))


def _bulgu(kod: str, yer: str, bulunan: str, locale: str, **kw: str) -> dict[str, str]:
    return {"kod": kod, "yer": yer, "bulunan": bulunan, "neden": i18n.t("cop." + kod, locale, bulunan=bulunan, **kw)}


def somut_var(metin: str) -> bool:
    """A number, a unit or currency sign, a quote, or a capitalised word inside a sentence (a name, a place)."""
    if re.search(r"\d", metin) or re.search(r"[\"\u201c\u201d\u00ab\u00bb]", metin):
        return True
    birim = {anahtar(b) for b in _veri()["birimler"]}
    if any(ch in metin for ch in "\u20ba$\u20ac%"):
        return True
    sozler = re.findall(r"\S+", metin)
    for i, s in enumerate(sozler):
        if anahtar(s.strip(".,;:!?()")) in birim and i > 0 and re.search(r"\d", sozler[i - 1]):
            return True
        onceki = sozler[i - 1] if i else ""
        if i and s[:1].isupper() and not onceki.endswith((".", "!", "?", ":", "\u2026")):
            return True
    return False


def bul(metin: str, yer: str = "", locale: str = "tr") -> list[dict[str, str]]:
    """Findings of one text; [] means it passes."""
    out: list[dict[str, str]] = []
    a = anahtar(metin)
    for kod in ("kalip", "varsayilan_stil"):
        out += [_bulgu(kod, yer, i, locale) for i, d in _desenler(kod) if d.search(a)]
    bas = anahtar(metin.lstrip(" \t\n\"'-*#"))[:60]
    out += [_bulgu("dolgu_acilis", yer, i, locale) for i, d in _desenler("dolgu_acilis") if d.match(bas)]
    if len(metin.split()) >= SOMUT_EN_AZ_SOZ and not somut_var(metin):
        out.append(_bulgu("somut_yok", yer, metin[:60], locale))
    return out


def _uclu(metin: str) -> set[tuple[str, ...]]:
    s = re.findall(r"[a-z0-9]+", anahtar(metin))
    return {tuple(s[i : i + 3]) for i in range(len(s) - 2)}


def benzerlik(a: str, b: str) -> float:
    x, y = _uclu(a), _uclu(b)
    return len(x & y) / len(x | y) if x and y else 0.0


def ayni(taslaklar: list[tuple[str, str]], locale: str = "tr") -> list[dict[str, str]]:
    """(place, text) pairs: every pair of variants that are nearly the same text."""
    out = []
    for (y1, m1), (y2, m2) in combinations(taslaklar, 2):
        b = benzerlik(m1, m2)
        if b >= AYNI_ESIK:
            out.append(_bulgu("ayni", f"{y1} / {y2}", m2[:60], locale, oran=f"{round(b * 100)}"))
    return out


def denetle(taslaklar: list[tuple[str, str]], locale: str = "tr") -> list[dict[str, str]]:
    """Every finding of a set of drafts: each one alone, then sameness across them."""
    out = [f for yer, m in taslaklar for f in bul(m, yer, locale)]
    return out + ayni(taslaklar, locale)
