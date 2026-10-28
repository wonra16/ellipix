"""X desk, deeper (#457 X9 + X10): what each top post is made of, what is working this week, and a share card per
draft. Code only, from the collected data (#450); the model writes one sentence per post on top of this, never the
numbers. Codes only here; the page and the report word them (messages.json, xmasa.js).

ozellik(post)   format (single / thread n / quote / reply), media (none / images n / video s / gif / link card),
                hook (first line, its length, question / number / list / claim), length, hour in the audience's
                clock, author size against the post's views, and whether it shows a made thing or is news/comment
isleyen(rows)   counts of those among the week's top posts ("what is working this week")
plan(...)       the share card of one draft: format, best hour, first line, an optional first reply (a suggestion)
"""

from __future__ import annotations

import math
import re
import statistics
from collections import Counter
from datetime import UTC, datetime
from typing import Any

# shortcut: the audience's clock is guessed from the post's language (fixed offsets, no summer time); swap to the
# audience hours of the person's own account when the desk reads them (X analytics, after X7)
TZ = {"tr": 3, "en": -4, "zh": 8, "ja": 9, "ko": 9, "es": 1, "pt": -3, "de": 1, "fr": 1, "it": 1, "ru": 3, "ar": 3}
THREAD_PART = 270  # characters per part when a draft is split into a thread (X's 280 with room for "1/3")
TOP = 10  # posts per day that count for "what is working this week"

_LINK = re.compile(r"https?://\S+")
_LIST = re.compile(r"^\s*(?:\d{1,2}[.)]|[-*\u2022\u2192]|[\u2460-\u2473])\s*\S", re.M)
_THREAD = re.compile(r"\U0001f9f5|(?:^|\s)\(?1/\d{1,2}\)?(?:\s|$)|\bthread\b|\bflood\b", re.I)
_THREAD_N = re.compile(r"(?:^|\s)\(?1/(\d{1,2})\)?(?:\s|$)")
_CJK = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]")
_TR = re.compile(r"[\u011f\u0131\u015f\u00e7\u00f6\u00fc\u011e\u0130\u015e]")
_BUILD = re.compile(
    r"\bi (?:just )?(?:built|made|gave|turned|rebuilt|re ?created|tried|asked|uploaded)\b|\bmade with\b"
    r"|\b(?:built|rebuilt|turned|re ?created) (?:a|an|the|this|my|his|her|their)\b"
    r"|\byapt\u0131m\b|\bkurdum\b|\bolu\u015fturdum\b|\bdenedim\b|\u505a\u4e86|\u7528.{0,12}\u505a",
    re.I,
)
_KINDS = (  # first match wins: a made thing before news, news before comment
    (
        "repo_arac",
        r"github\.com|huggingface\.co|\brepo\b|open[- ]sourced?\b|a\u00e7\u0131k kaynak|\u5f00\u6e90|pip install|npm i",
    ),
    ("ekran_kaydi", r"screen ?record|ekran kayd\u0131|recorded my screen"),
    ("once_sonra", r"before\s*(?:/|and|&|vs\.?|->)\s*after|\u00f6nce\s*(?:/|ve|-|->)\s*sonra"),
    (
        "sablon",
        r"\btemplates?\b|\u015fablon|(?:this|the|my|full|here'?s the|copy the) prompt\b"
        r"|prompts? (?:below|here|in (?:the )?(?:replies|comments))|\d+ prompts\b|\bskill (?:file|repo)",
    ),
)
_NEWS = re.compile(
    r"introducing|announc|just (?:shared|released|launched|dropped)|today we|is now (?:live|available)|breaking"
    r"|duyurdu|yay\u0131nlad\u0131|\u53d1\u5e03|\U0001f6a8",
    re.I,
)
MADE = ("demo", "repo_arac", "ekran_kaydi", "once_sonra", "sablon")


def dil(p: dict[str, Any]) -> str:
    """The post's language: the relay's tag, else a guess from the letters (Agent Reach gives none)."""
    lang = str(p.get("lang") or "")
    if lang and lang not in ("und", "zxx", "qme"):
        return lang
    text = str(p.get("text") or "")
    return "zh" if _CJK.search(text) else "tr" if _TR.search(text) else "en"


def kanca(text: str) -> dict[str, Any]:
    """The first line people see: its words, length and kind."""
    lines = [x.strip() for x in str(text).strip().splitlines() if x.strip()]
    first = _LINK.sub("", lines[0]).strip() if lines else ""
    kind = (
        "soru"
        if first.endswith(("?", "\uff1f"))
        else "liste"
        if len(_LIST.findall(text)) >= 2
        else "sayi"
        if re.search(r"\d", first)
        else "iddia"
    )
    cjk = bool(_CJK.search(first))  # no spaces between words: its length is read in characters
    return {"metin": first[:160], "kelime": None if cjk else len(first.split()), "harf": len(first), "tur": kind}


def _bicim(p: dict[str, Any], text: str) -> dict[str, Any]:
    d = p.get("detay") or {}
    reply = d.get("yanit") or ("baska" if text.lstrip().startswith("@") else "")
    if reply == "baska":
        return {"tur": "yanit"}
    if d.get("alinti"):
        return {"tur": "alinti"}
    if reply == "kendi" or _THREAD.search(text):
        n = _THREAD_N.search(text)
        return {"tur": "zincir", "parca": int(n.group(1)) if n else None}
    return {"tur": "tek"}


def _medya(p: dict[str, Any], text: str) -> dict[str, Any]:
    d = p.get("detay") or {}
    m = str(p.get("media") or "text")
    if d.get("gif"):
        return {"tur": "gif"}
    if m == "video":
        return {"tur": "video", "sn": d.get("video_sn")}
    if m == "image":
        return {"tur": "gorsel", "adet": d.get("foto") or None}
    if d.get("kart") or _LINK.search(text):
        return {"tur": "baglanti"}
    return {"tur": "yok"}


def _yapim(text: str, medya: str) -> str:
    for kind, rx in _KINDS:
        if re.search(rx, text, re.I):
            return kind
    if _BUILD.search(text):
        return "demo"
    if _NEWS.search(text):
        return "haber"
    return "demo" if medya == "video" else "yorum"


def saat(posted_at: Any, lang: str) -> dict[str, Any] | None:
    """The posting hour in the audience's clock (see TZ)."""
    try:
        t = datetime.fromisoformat(str(posted_at)).astimezone(UTC)
    except ValueError:
        return None
    fark = TZ.get(lang, 0)
    return {"saat": (t.hour + fark) % 24, "fark": fark}


def ozellik(p: dict[str, Any], medyan: float | None = None) -> dict[str, Any]:
    """One post, broken down by code (X9)."""
    text = str(p.get("text") or "")
    lang = dil(p)
    medya = _medya(p, text)
    views = int(p.get("views") or 0)
    followers = p.get("followers")
    yapim = _yapim(text, medya["tur"])
    prose = _LINK.sub("", text)
    return {
        "id": str(p.get("id") or ""),
        "dil": lang,
        "izlenme": views,
        "bicim": _bicim(p, text),
        "medya": medya,
        "kanca": kanca(text),
        "boy": {"kelime": len(prose.split()), "harf": len(prose.strip())},
        "saat": saat(p.get("posted_at"), lang),
        "yazar": {
            "takipci": followers,
            "takipci_kat": round(views / followers, 1) if followers else None,
            "medyan_kat": round(views / medyan, 1) if medyan else None,
        },
        "yapim": yapim,
        "yapilan": yapim in MADE,
    }


def isleyen(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """What is working: counts by format, media, hook kind and made-thing among the given top posts."""
    c: dict[str, Counter[str]] = {k: Counter() for k in ("bicim", "medya", "kanca", "yapim")}
    hours: Counter[int] = Counter()  # weighted by views: the hour that carried the most of the week's reach
    for o in rows:
        c["bicim"][o["bicim"]["tur"]] += 1
        c["medya"][o["medya"]["tur"]] += 1
        c["kanca"][o["kanca"]["tur"]] += 1
        c["yapim"][o["yapim"]] += 1
        if o.get("saat"):
            hours[o["saat"]["saat"]] += int(o.get("izlenme") or 1)
    return {
        "n": len(rows),
        **{k: dict(v.most_common()) for k, v in c.items()},
        "yapilan": sum(1 for o in rows if o["yapilan"]),
        "saat": hours.most_common(1)[0][0] if hours else None,
    }


def _mode_hour(rows: list[dict[str, Any]], lang: str) -> int | None:
    """The audience hour that carried the most views among the top posts in the draft's language (else all)."""
    timed = [o for o in rows if o.get("saat")]
    pool = [o for o in timed if o["dil"] == lang] or timed
    c: Counter[int] = Counter()
    for o in pool:
        c[o["saat"]["saat"]] += int(o.get("izlenme") or 1)
    return c.most_common(1)[0][0] if c else None


def plan(
    taslak: dict[str, Any],
    kaynak: dict[str, Any],
    hafta_rows: list[dict[str, Any]],
    ogrenme: dict[str, Any],
    yerel_fark: int,
) -> dict[str, Any]:
    """The share card of one draft (X10): a suggestion from the week's evidence and, once they exist, the person's
    own measured posts. The person posts; nothing here is sent anywhere."""
    text = str(taslak.get("taslak") or "")
    parts = math.ceil(len(text) / THREAD_PART) if len(text) > 280 else 1
    medya = (taslak.get("gorsel") or {}).get("tur") or "metin"
    lang = str(taslak.get("dil") or "en")
    fark = TZ.get(lang, 0)
    own_hour = ogrenme.get("saat_egilim")
    hour = own_hour if own_hour is not None else _mode_hour(hafta_rows, lang)
    week = isleyen(hafta_rows)
    first = kanca(text)
    top_hook = next(iter(week["kanca"]), "")
    want = {"video": "video", "gorsel": "gorsel"}.get(medya, "yok")
    return {
        "oneri": True,
        "bicim": "zincir" if parts > 1 else "tek",
        "parca": parts,
        "medya": medya,
        "destek": {"ayni_medya": week["medya"].get(want, 0), "n": week["n"]},
        "saat": hour,
        "dilim": fark,
        "yerel_saat": None if hour is None else (hour - fark + yerel_fark) % 24,
        "saat_kaynak": "senin" if own_hour is not None else "hafta" if hour is not None else "",
        "ilk_satir": first["metin"],
        "ilk_tur": first["tur"],
        "hafta_kanca": top_hook,
        "kanca_uyar": bool(top_hook) and first["tur"] != top_hook,
        "ilk_cevap": str(kaynak.get("url") or ""),
        "senin_bicim": ogrenme.get("bicim_egilim") or "",
    }


def karsilastir(oneri: dict[str, Any], yapilan: dict[str, Any]) -> dict[str, Any]:
    """After the measure: the card the desk suggested against what the person posted."""
    med = {"video": "video", "gorsel": "gorsel", "metin": "yok"}.get(str(oneri.get("medya")), "yok")
    got_hour = (yapilan.get("saat") or {}).get("saat")
    return {
        "bicim": oneri.get("bicim") == yapilan["bicim"]["tur"],
        "medya": med == yapilan["medya"]["tur"] or (med == "yok" and yapilan["medya"]["tur"] == "baglanti"),
        "saat_fark": None
        if got_hour is None or oneri.get("saat") is None
        else min((got_hour - oneri["saat"]) % 24, (oneri["saat"] - got_hour) % 24),
    }


def ogren(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """What works for THIS person (X10 learning): the median x per format+media and per 3-hour slot, from their own
    measured posts; a way counts as their way once two posts back it."""
    by_kind: dict[str, list[float]] = {}
    by_hour: dict[int, list[float]] = {}
    for r in rows:
        last = (r.get("olcum") or {}).get("7g") or (r.get("olcum") or {}).get("48sa") or {}
        y = r.get("yapilan")
        if last.get("x") is None or not y:
            continue
        by_kind.setdefault(f"{y['bicim']['tur']}+{y['medya']['tur']}", []).append(float(last["x"]))
        if y.get("saat"):
            by_hour.setdefault(y["saat"]["saat"] // 3 * 3, []).append(float(last["x"]))

    def table(by: dict[Any, list[float]]) -> dict[Any, dict[str, Any]]:
        return {k: {"n": len(v), "medyan_x": round(statistics.median(v), 2)} for k, v in by.items()}

    kinds, hours = table(by_kind), table(by_hour)
    ok_k = {k: v for k, v in kinds.items() if v["n"] >= 2}
    ok_h = {k: v for k, v in hours.items() if v["n"] >= 2}
    return {
        "bicim": kinds,
        "bicim_egilim": max(ok_k, key=lambda k: ok_k[k]["medyan_x"]) if ok_k else "",
        "saat": {str(k): v for k, v in hours.items()},
        "saat_egilim": max(ok_h, key=lambda k: ok_h[k]["medyan_x"]) + 1 if ok_h else None,  # middle of the slot
    }
