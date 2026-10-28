"""Honest numbers (#121, #122): every sentence with a number carries one label, and a number we can measure is
measured again with the date, and a stamp under the list says "N ok, M differ" (DERIN sec. 2.4-2.5).

Labels: kesin (measured, matches), tahmin (an estimate), satici_beyani (the seller's own word, nobody else measured
it; on our own pages that seller is us), bulunamadi (looked, not found), bakilamadi (could not look).
A claim is never shown as "kesin" unless the re-measurement just matched it.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

_TEXT = json.loads(Path(__file__).with_name("beyan.json").read_text(encoding="utf-8"))
LABELS: dict[str, dict[str, str]] = _TEXT["labels"]
STAMP: dict[str, str] = _TEXT["stamp"]


def remeasure(claims: list[dict[str, Any]], measure: Callable[[str], Any], day: str) -> dict[str, Any]:
    """``measure(id)`` returns today's value or raises LookupError (nothing to measure it with). Each claim gets
    ``olcum`` = {tarih, sonuc: tamam|fark|bakilamadi, simdi}; a matching measured claim becomes ``kesin``, a differing
    one keeps its label and is marked, an unmeasurable one is never upgraded."""
    out, counts = [], {"tamam": 0, "fark": 0, "bakilamadi": 0}
    for c in claims:
        if c.get("etiket") not in LABELS:
            raise ValueError(f"claim {c.get('id')!r} has no known label")
        c = dict(c)
        try:
            now = measure(str(c["id"]))
        except LookupError:
            result, now = "bakilamadi", None
        else:
            result = "tamam" if now == c.get("deger") else "fark"
            if result == "tamam":
                c["etiket"] = "kesin"
        c["olcum"] = {"tarih": day, "sonuc": result, "simdi": now}
        counts[result] += 1
        out.append(c)
    return {"iddialar": out, "damga": {"tarih": day, **counts}}


def stamp_text(stamp: dict[str, Any], lang: str) -> str:
    return STAMP["en" if lang == "en" else "tr"].format(**stamp)
