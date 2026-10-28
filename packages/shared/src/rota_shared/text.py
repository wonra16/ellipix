"""Locale-correct casing and search keys.

Python's str.upper()/lower() are locale-blind: "i".upper() == "I" (wrong in Turkish, must be U+0130) and
U+0130.lower() is "i" + U+0307 (combining dot). Brand names keep English casing: "Notion" must never be
uppercased to "NOT" + U+0130 + "ON" in a Turkish UI.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

DEFAULT_BRANDS: tuple[str, ...] = ("Notion", "Linear", "Claude", "GitHub", "Write", "Figma", "Ellipix")


def _is_turkic(locale: str) -> bool:
    return locale.split("-")[0].lower() in ("tr", "az")


CAPITAL_DOTTED_I = "\N{LATIN CAPITAL LETTER I WITH DOT ABOVE}"
SMALL_DOTLESS_I = "\N{LATIN SMALL LETTER DOTLESS I}"


def upper(text: str, locale: str) -> str:
    if _is_turkic(locale):
        text = text.replace("i", CAPITAL_DOTTED_I).replace(SMALL_DOTLESS_I, "I")
    return text.upper()


def lower(text: str, locale: str) -> str:
    if _is_turkic(locale):
        text = text.replace("I", SMALL_DOTLESS_I).replace(CAPITAL_DOTTED_I, "i")
    return text.lower()


def upper_ui(text: str, locale: str, brands: Iterable[str] = DEFAULT_BRANDS) -> str:
    """Uppercase a UI string in `locale`, but brand names with English rules (the dotted-I brand trap)."""
    names = sorted(set(brands), key=len, reverse=True)
    if not names:
        return upper(text, locale)
    pattern = re.compile("|".join(re.escape(n) for n in names))
    out: list[str] = []
    pos = 0
    for m in pattern.finditer(text):
        out.append(upper(text[pos : m.start()], locale))
        out.append(upper(m.group(0), "en"))
        pos = m.end()
    out.append(upper(text[pos:], locale))
    return "".join(out)


def search_key(text: str) -> str:
    """Case- and dot-insensitive search key: dotless/dotted i variants of a word all match (B21)."""
    return lower(text, "tr").replace(SMALL_DOTLESS_I, "i").casefold()
