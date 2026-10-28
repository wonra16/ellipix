"""User-facing strings. Code never holds Turkish or English UI text; it lives in i18n/<locale>.json."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

LOCALES = ("tr", "en")
DEFAULT_LOCALE = "tr"
_DIR = Path(__file__).parent / "i18n"


@cache
def catalog(locale: str) -> dict[str, str]:
    if locale not in LOCALES:
        raise ValueError(f"unsupported locale: {locale}")
    data: dict[str, str] = json.loads((_DIR / f"{locale}.json").read_text(encoding="utf-8"))
    return data


def t(key: str, locale: str = DEFAULT_LOCALE, **params: str) -> str:
    """Look up a key; falls back to English, then to the key itself (never crashes a screen)."""
    text = catalog(locale).get(key) or catalog("en").get(key) or key
    return text.format(**params) if params else text
