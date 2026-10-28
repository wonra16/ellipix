"""#367: Radar text in the language the person reads now, also for text written before the language changed.

Every sentence the Radar writes (reports, competition suggestions) comes from messages.json. So a line written in one
language can be read back against its template and written again in the other: exact, no model, nothing leaves the
computer, and nothing is written to the person's files (the old record stays as it was). Text that is not ours (a
finding's own title, a link) matches no template and stays in the words it was written in.
"""

from __future__ import annotations

import re
import string
from functools import lru_cache
from typing import Any

import paths

DILLER = ("tr", "en")
ONERI_ALANLARI = ("tur", "baslik", "ne_yapacagiz", "neden", "sure")


def ikisi(key: str, **kw: Any) -> dict[str, str]:
    """The same message in both languages (written once at creation, picked by the screen's language)."""
    return {d: paths.msg(key, d, **kw) for d in DILLER}


@lru_cache(maxsize=4)
def _kaliplar(dil: str) -> tuple[list[tuple[re.Pattern[str], str, list[str]]], list[tuple[str, str]]]:
    """(templates with fields as regexes, longest literal first) and (fixed sentences without fields)."""
    m = paths.messages().get(dil) or {}
    alanli, sabit = [], []
    for key, tpl in m.items():
        parts = list(string.Formatter().parse(tpl))
        names = [f for _, f, _, _ in parts if f is not None]
        if not names:
            if len(tpl.strip()) >= 4:
                sabit.append((key, tpl))
            continue
        literal = "".join(lit for lit, _, _, _ in parts)
        if len(literal.strip()) < 3:
            continue  # "{x}" alone would match any line
        rx, seen = "", set()
        for lit, f, _, _ in parts:
            rx += re.escape(lit)
            if f is not None:
                rx += f"(?P={f})" if f in seen else f"(?P<{f}>.*?)"
                seen.add(f)
        alanli.append((re.compile(rx + r"\Z", re.S), key, names))
    alanli.sort(key=lambda x: -len(x[0].pattern))
    sabit.sort(key=lambda x: -len(x[1]))
    return alanli, sabit


def _deger(v: str, kaynak: str, hedef: str, derin: int) -> str:
    """A field's value: a whole message of ours, or our fixed sentences inside it (" - signal: ..."), else as it is."""
    tam = _satir(v, kaynak, hedef, derin - 1) if derin > 0 else None
    if tam is not None:
        return tam
    hm = paths.messages().get(hedef) or {}
    for key, tpl in _kaliplar(kaynak)[1]:
        if key not in hm:
            continue
        # a joined badge (" - signal ... - disputed") can be cut at its own separator, so the bare sentence counts too
        bare, bare_h = tpl.lstrip(" \u00b7"), hm[key].lstrip(" \u00b7")
        if tpl != bare and tpl in v:  # only joined pieces (" - ..."): a finding's own title keeps its words
            v = v.replace(tpl, hm[key])
        elif tpl != bare and v.startswith(bare + " \u00b7 "):
            v = bare_h + v[len(bare) :]
    return v


def _satir(s: str, kaynak: str, hedef: str, derin: int = 2) -> str | None:
    hm = paths.messages().get(hedef) or {}
    for key, tpl in _kaliplar(kaynak)[1]:
        if s == tpl and key in hm:
            return hm[key]
    for rx, key, names in _kaliplar(kaynak)[0]:
        g = rx.match(s)
        if g and key in hm:
            vals = {n: _deger(g.group(n), kaynak, hedef, derin) for n in set(names)}
            try:
                return hm[key].format(**vals)
            except (KeyError, IndexError, ValueError):
                continue
    return None


def dil_bul(metin: str) -> str:
    """Which language a Radar text was written in: the one more of its lines match ('' when none does)."""
    say = {d: 0 for d in DILLER}
    for s in (metin or "").splitlines()[:200]:
        if not s.strip():
            continue
        for d in DILLER:
            if _satir(s, d, d, 0) is not None:
                say[d] += 1
    tr, en = say["tr"], say["en"]
    return "" if tr == en else "tr" if tr > en else "en"


def cevir(metin: str, hedef: str, kaynak: str = "") -> str:
    """The text in `hedef`, line by line; lines that are not ours stay as they are."""
    kaynak = kaynak or dil_bul(metin)
    if hedef not in DILLER or kaynak not in DILLER or kaynak == hedef:
        return metin
    out = []
    for s in metin.split("\n"):
        t = _satir(s, kaynak, hedef) if s.strip() else None
        out.append(s if t is None else t)
    return "\n".join(out)


def oneri_metni(o: dict[str, Any]) -> dict[str, Any]:
    """A suggestion's text in both languages, without changing the record.

    New records carry `metin: {tr: {...}, en: {...}}` (written at creation). An old record (one language, no
    `metin`) gets it here on reading: its own words under its language, the translation under the other one when
    every field is ours; a field that is not ours stays in its own words, and `dil` says which language that is.
    """
    if isinstance(o.get("metin"), dict) and any(isinstance(o["metin"].get(d), dict) for d in DILLER):
        return o
    alanlar = {k: o[k] for k in ONERI_ALANLARI if isinstance(o.get(k), str) and o[k]}
    if not alanlar:
        return o
    dil = o.get("dil") if o.get("dil") in DILLER else dil_bul("\n".join(alanlar.values())) or "tr"
    diger = "en" if dil == "tr" else "tr"
    ceviri = {k: _satir(v, dil, diger) for k, v in alanlar.items()}
    metin = {dil: alanlar}
    if all(v is not None for v in ceviri.values()):
        metin[diger] = ceviri
    return {**o, "dil": dil, "metin": metin}
