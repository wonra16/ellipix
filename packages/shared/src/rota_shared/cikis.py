"""Outgoing text (#406 B-4/B-5): close the channels that leak without anyone clicking, and spot secrets.

``kanal_kapat`` turns every image an agent writes (markdown ``![a](u)``, reference images, raw ``<img>``) into a
plain link the person sees and may open, so no renderer (ours, a mail client, a Markdown preview, GitHub) fetches it
by itself; any other raw HTML tag that could load something (outside a short allowlist of plain formatting tags
and attributes) is shown as text. Nothing is dropped: the address stays visible. This is Microsoft's fix for
markdown-image exfiltration (a response-format rule, not a content filter).

``sirlar`` finds what must never leave: the install's canary, values we know are secrets (desk key, connection keys)
and common key shapes. The caller decides what that means (an outward call waits for the person's yes; an agent
note carrying the canary is refused). No content gate: an honest text has neither.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

_ALT = r"((?:[^\[\]\n]|\[[^\[\]\n]{0,100}\]){0,300})"  # CommonMark allows balanced brackets in the alt text
_MD_IMG = re.compile(
    r"!\[" + _ALT + r"\]\(\s*(?:<([^>\n]{1,2000})>|([^)\s>]{1,2000}))(?:\s+[\"'(][^\n]{0,200}?[\"')])?\s*\)"
)
_REF_IMG = re.compile(r"!\[" + _ALT + r"\]\[([^\]\n]{0,100})\]")
_HTML_IMG = re.compile(r"<\s*img\b[^>]*?\bsrc\s*=\s*[\"']?([^\"'\s>]{1,2000})[\"']?[^>]*>", re.I)
GORSEL = "g" + chr(0xF6) + "rsel"  # the link text the person sees in place of an image (Turkish)
# Raw HTML: only tags that cannot load anything by themselves stay as tags (an allowlist, so a loading tag or
# attribute nobody listed is still closed: srcset, style url(), svg image, input image, meta refresh ...).
_TAG = re.compile(r"<\s*(/?)\s*([A-Za-z][A-Za-z0-9-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>")
_GUVENLI = frozenset(
    (
        "a b i u s em strong code pre kbd samp br hr p ul ol li h1 h2 h3 h4 h5 h6 blockquote sub sup del ins mark "
        "small details summary table thead tbody tr td th caption span div dl dt dd abbr cite q"
    ).split()
)
_GUVENLI_NIT = frozenset("href title class id align colspan rowspan open lang dir name".split())
# tags that load or run with no attribute at all (<style>@import, <script>); plain "a<b c>d" prose is left alone
_KENDI_YUKLER = frozenset("script style svg math frameset base meta link".split())
_NIT = re.compile(r"([A-Za-z_:][-A-Za-z0-9_:.]*)\s*(?:=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'>]+))?")

# key shapes: (name, pattern). Kept short on purpose: a shape is a hint, the known values are the hard check.
BICIMLER: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("anthropic", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("openai", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}")),
    ("aws", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github", re.compile(r"\b(?:ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{40,}")),
    ("slack", re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{20,}")),
    ("ozel_anahtar", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("ellipix", re.compile(r"\brota_[A-Za-z0-9_-]{30,}")),
)


def kanal_kapat(metin: str) -> tuple[str, int]:
    """(text with every auto-loading image turned into a visible link, how many were turned)."""
    n = 0

    def md(m: re.Match[str]) -> str:
        nonlocal n
        n += 1
        alt = m.group(1).strip() or GORSEL
        url = m.group(2) if m.group(2) is not None else m.group(3)
        return f"[{alt}](<{url}>)" if m.group(2) is not None else f"[{alt}]({url})"

    def html(m: re.Match[str]) -> str:
        nonlocal n
        n += 1
        return f"[{GORSEL}]({m.group(1)})"

    def ref(m: re.Match[str]) -> str:
        nonlocal n
        n += 1
        return f"[{m.group(1).strip() or GORSEL}][{m.group(2)}]"

    def tag(m: re.Match[str]) -> str:
        nonlocal n
        name, attrs = m.group(2).lower(), m.group(3)
        names = {a.lower() for a in _NIT.findall(attrs)}
        if "=" not in attrs and name not in _KENDI_YUKLER and name not in _GUVENLI:
            return m.group(0)  # not a tag that can fetch anything: prose such as "x<y and z>w"
        safe = name in _GUVENLI and names <= _GUVENLI_NIT and "url(" not in attrs.lower()
        if safe and not (name == "a" and re.search(r"href\s*=\s*[\"']?\s*(?:javascript|data):", attrs, re.I)):
            return m.group(0)
        n += 1
        return m.group(0).replace("<", "&lt;").replace(">", "&gt;")

    out = _MD_IMG.sub(md, metin)
    out = _REF_IMG.sub(ref, out)
    out = _HTML_IMG.sub(html, out)
    out = _TAG.sub(tag, out)
    return out, n


def kanal_kapat_hepsi(veri: Any) -> tuple[Any, int]:
    """The same over every string in a JSON value (an agent's request body); keys are left alone."""
    if isinstance(veri, str):
        return kanal_kapat(veri)
    if isinstance(veri, list):
        toplam, out = 0, []
        for x in veri:
            y, k = kanal_kapat_hepsi(x)
            out.append(y)
            toplam += k
        return out, toplam
    if isinstance(veri, dict):
        toplam, d = 0, {}
        for key, x in veri.items():
            y, k = kanal_kapat_hepsi(x)
            d[key] = y
            toplam += k
        return d, toplam
    return veri, 0


def _metinler(veri: Any) -> Iterable[str]:
    if isinstance(veri, str):
        yield veri
    elif isinstance(veri, dict):
        for k, v in veri.items():
            yield str(k)
            yield from _metinler(v)
    elif isinstance(veri, list):
        for v in veri:
            yield from _metinler(v)


def sirlar(veri: Any, bilinen: Iterable[str] = (), kanarya: str = "") -> list[str]:
    """What looks like a secret in ``veri`` (text or JSON): 'kanarya', 'bilinen' (one of the known secret values) or
    a key shape's name. Values themselves are never returned (the answer may be logged)."""
    known = [s for s in bilinen if s and len(s) >= 16]
    found: list[str] = []
    for t in _metinler(veri):
        if kanarya and kanarya in t and "kanarya" not in found:
            found.append("kanarya")
        if any(s in t for s in known) and "bilinen" not in found:
            found.append("bilinen")
        for ad, rx in BICIMLER:
            if ad not in found and rx.search(t):
                found.append(ad)
    return found


def gizle(metin: str, bilinen: Iterable[str]) -> str:
    """``metin`` with every known secret value replaced (answers to an agent never carry one, #406 B-5)."""
    for s in sorted((x for x in bilinen if x and len(x) >= 16), key=len, reverse=True):
        metin = metin.replace(s, "[gizli]")
    return metin
