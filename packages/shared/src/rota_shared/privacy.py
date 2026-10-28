"""Privacy gate (red line 1, ON-OLUM sec. 5): private work never reaches a cloud model.

Policy (YAPIM-PLANI sec. 1 item 3, owner decision 2A):
  * the label is authoritative: `private` -> local, always;
  * no label / unknown label -> treated as private -> local;
  * `public` -> cloud is allowed, unless the detector finds personal data (the detector can only
    tighten a decision, never loosen it).

The detector is a helper, NOT the guarantee. Two tiers: checksummed personal data (ID, IBAN, card, e-mail,
phone) and plain-language cues by category (privacy_terms.json, from the WS-2 #254 rule set that leaked 0 of 103
real rows). Measured in tests/test_privacy_gate.py: every synthetic private sample caught, false alarms <= 10 %.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TypeVar


class Label(StrEnum):
    PUBLIC = "public"
    PRIVATE = "private"
    UNLABELED = "unlabeled"


class Route(StrEnum):
    LOCAL = "local"
    CLOUD = "cloud"


@dataclass(frozen=True)
class Decision:
    route: Route
    reason: str  # label_private | unlabeled_is_private | detector_tightened | label_public
    detector_hits: tuple[str, ...] = ()


class PrivacyLocalOnly(Exception):
    """Raised when something tries to send a LOCAL decision to a cloud adapter."""


def parse_label(raw: object) -> Label:
    if isinstance(raw, Label):
        return raw
    if isinstance(raw, str):
        try:
            return Label(raw.strip().lower())
        except ValueError:
            return Label.UNLABELED
    return Label.UNLABELED


# --- detector (helper only) -------------------------------------------------------------------

_DIGITS11 = re.compile(r"(?<!\d)([1-9]\d{10})(?!\d)")
_IBAN_TR = re.compile(r"\bTR\d{2}(?:[ ]?\d{4}){5}[ ]?\d{2}\b", re.IGNORECASE)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_PHONE_TR = re.compile(r"(?<!\d)(?:\+90|0)?[ ]?5\d{2}[ ]?\d{3}[ ]?\d{2}[ ]?\d{2}(?!\d)")


def tc_kimlik_valid(number: str) -> bool:
    """Turkish national id checksum (11 digits, first != 0, digits 10 and 11 are check digits)."""
    if len(number) != 11 or not number.isdigit() or number[0] == "0":
        return False
    d = [int(c) for c in number]
    tenth = ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10
    eleventh = sum(d[:10]) % 10
    return d[9] == tenth and d[10] == eleventh


def iban_valid(iban: str) -> bool:
    """ISO 13616 mod-97 check."""
    s = iban.replace(" ", "").upper()
    if len(s) < 15 or not s[:2].isalpha():
        return False
    rearranged = s[4:] + s[:4]
    digits = "".join(str(int(c, 36)) for c in rearranged)
    return int(digits) % 97 == 1


_TERMS = json.loads((Path(__file__).with_name("privacy_terms.json")).read_text(encoding="utf-8"))
_CUES = {
    group: re.compile(r"(?<!\w)(?:" + "|".join(words) + ")")
    for group, words in _TERMS.items()
    if not group.startswith("_")
}
# Words that are also product words ("Doktor raporu" is the desk's system check): they count as a cue only when a
# personal marker is near or no product context is there (privacy_terms.json "_baglamli").
_CONTEXT_CUES = [
    (group, re.compile(r"(?<!\w)" + c["kelime"]), re.compile(c["urun"]), re.compile(c["kisisel"]))
    for group, cues in _TERMS.get("_baglamli", {}).items()
    if not group.startswith("_")
    for c in cues
]
_CARD16 = re.compile(r"(?<!\d)(?:\d{4}[ -]?){3}\d{4}(?!\d)")


def tr_lower(text: str) -> str:
    """Turkish-aware lowercase (I -> dotless i, I with dot -> i)."""
    return text.replace("I", "\u0131").replace("\u0130", "i").lower()


def luhn_valid(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(reversed(digits)))
    return len(digits) == 16 and total % 10 == 0


def detect(text: str) -> tuple[str, ...]:
    """Return the kinds of private data found: checksummed patterns first, then plain-language cue groups."""
    hits: list[str] = []
    if any(tc_kimlik_valid(m.group(1)) for m in _DIGITS11.finditer(text)):
        hits.append("tc_kimlik")
    if any(iban_valid(m.group(0)) for m in _IBAN_TR.finditer(text)):
        hits.append("iban")
    if _EMAIL.search(text):
        hits.append("email")
    if _PHONE_TR.search(text):
        hits.append("phone")
    if any(luhn_valid(m.group(0)) for m in _CARD16.finditer(text)):
        hits.append("card")
    low = tr_lower(text)
    hits.extend(group for group, rx in _CUES.items() if rx.search(low))
    for group, word, product, personal in _CONTEXT_CUES:
        bare = low.strip(" ()[]:;,-") == word.pattern.removeprefix(r"(?<!\w)")  # a bare label names no one
        if group in hits or bare:
            continue
        for sentence in re.split(r"[.!?\n]+", low):
            if word.search(sentence) and (personal.search(sentence) or not product.search(sentence)):
                hits.append(group)
                break
    return tuple(hits)


# --- decision and enforcement -----------------------------------------------------------------


def decide(label: object, text: str) -> Decision:
    lab = parse_label(label)
    hits = detect(text)
    if lab is Label.PRIVATE:
        return Decision(Route.LOCAL, "label_private", hits)
    if lab is not Label.PUBLIC:
        return Decision(Route.LOCAL, "unlabeled_is_private", hits)
    if hits:
        return Decision(Route.LOCAL, "detector_tightened", hits)
    return Decision(Route.CLOUD, "label_public", hits)


T = TypeVar("T")


def dispatch(
    label: object,
    text: str,
    *,
    local: Callable[[str], T],
    cloud: Callable[[str], T],
) -> tuple[Decision, T]:
    """The only allowed path to a model. `cloud` is never called unless the decision is CLOUD."""
    decision = decide(label, text)
    if decision.route is Route.CLOUD:
        return decision, cloud(text)
    return decision, local(text)


def ensure_cloud_allowed(decision: Decision) -> None:
    """Cloud adapters call this first; a LOCAL decision can never be forwarded."""
    if decision.route is not Route.CLOUD:
        raise PrivacyLocalOnly(decision.reason)
