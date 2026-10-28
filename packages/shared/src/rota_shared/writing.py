"""Writing checker ("yazi denetcisi", RADAR-UCTAN-UCA section 2, R0): cheap TR + EN checks before delivery.

Phrase lists live in writing_rules.json (easy to extend). Checks: banned phrases, filler openers/closers, chat
residue, borrowed authority without a link, rule-of-three overuse, same-start sentences, sentences over 30 words,
and (delivery=True) lines that make a claim without a link. Findings are candidates for a reader, not a verdict.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TypedDict

from rota_shared.text import search_key

RULES = json.loads(Path(__file__).with_name("writing_rules.json").read_text(encoding="utf-8"))
LANGS = ("tr", "en")
PHRASE_RULES = ("banned", "filler", "chat", "authority")
MAX_WORDS = 30
SAME_START_RUN = 3  # two sentences starting alike is normal; three in a row is a rhythm by rule
TRIAD_LIMIT = 3

_LINK = re.compile(r"https?://\S+|\[\d+\]")
_CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
_WORD = re.compile(r"[\w']+")
_SENTENCE = re.compile(r"[^.!?\n]+[.!?]*")
_TRIAD = {lang: re.compile(rf"\b\w+, \w+,? {RULES[lang]['triad']} \w+\b") for lang in LANGS}


class Finding(TypedDict):
    rule: str
    span: tuple[int, int]
    text: str
    suggestion: str


class Report(TypedDict):
    passed: bool
    findings: list[Finding]


def _fold(text: str) -> str:
    """search_key per character so spans stay valid (dotted/dotless I fold to i; a char that would grow stays)."""
    text = text.replace("\N{RIGHT SINGLE QUOTATION MARK}", "'")
    return "".join(k if len(k := search_key(c)) == 1 else c for c in text)


def _blank(text: str, pattern: re.Pattern[str]) -> str:
    return pattern.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


_PATTERNS = {
    (lang, rule): re.compile(
        r"(?<!\w)(?:" + "|".join(re.escape(_fold(p)) for p in RULES[lang][rule]["phrases"]) + r")\w*"
    )
    for lang in LANGS
    for rule in PHRASE_RULES
}


def check(text: str, lang: str = "tr", delivery: bool = False) -> Report:
    """Both languages' phrase lists always run (texts mix); `lang` picks the wording of the structural findings."""
    msg = RULES[lang if lang in LANGS else "tr"]
    prose = _blank(_blank(text, _CODE), _LINK)  # code and links are never prose; same length keeps spans
    folded = _fold(prose)
    found: list[Finding] = []

    def add(rule: str, start: int, end: int, suggestion: str) -> None:
        found.append({"rule": rule, "span": (start, end), "text": text[start:end], "suggestion": suggestion})

    for (lng, rule), pat in _PATTERNS.items():
        for m in pat.finditer(folded):
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            if rule == "authority" and _LINK.search(text[line_start : None if line_end < 0 else line_end]):
                continue  # a named, linked source is not borrowed authority
            add(rule, m.start(), m.end(), RULES[lng][rule]["suggestion"])

    triads = [m for lng in LANGS for m in _TRIAD[lng].finditer(folded)]
    if len(triads) >= TRIAD_LIMIT:
        for m in triads:
            add("triad_overuse", m.start(), m.end(), msg["triad_overuse"].format(n=len(triads)))

    sentences = [m for m in _SENTENCE.finditer(prose) if _WORD.search(m.group(0))]
    run: list[re.Match[str]] = []
    for s in sentences:
        words = _WORD.findall(s.group(0))
        start = s.start() + len(s.group(0)) - len(s.group(0).lstrip())
        if len(words) > MAX_WORDS:
            add("long_sentence", start, s.end(), msg["long_sentence"].format(n=len(words)))
        first = _fold(words[0])
        if run and _fold(_WORD.findall(run[-1].group(0))[0]) != first:
            run = []
        run.append(s)
        if len(run) == SAME_START_RUN:
            add("same_start", run[0].start(), s.end(), msg["same_start"].format(n=SAME_START_RUN))

    if delivery:
        pos = 0
        for line in text.splitlines(keepends=True):
            body = line.strip()
            is_claim = len(_WORD.findall(body)) >= 4 and not body.startswith("#") and not body.endswith(":")
            if is_claim and not _LINK.search(body):
                start = pos + line.index(body)
                add("no_source", start, start + len(body), msg["no_source"])
            pos += len(line)

    found.sort(key=lambda f: f["span"])
    return {"passed": not found, "findings": found}
