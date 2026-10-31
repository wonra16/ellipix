"""Radar score scale (RADAR-3 section 4): five criteria, a multiplicative total, daily calibration, an evidence cap
and a range instead of a single number.

    SCORE = Relevance^0.30 x Evidence^0.25 x Freshness^0.15 x Doability^0.15 x Opportunity^0.15   (0-10)

A product of criteria means "very fresh but off-topic" or "very big but unproven" cannot rise to the top.
Calibration (per day): at most 10% of cards 9-10 and at most 25% 8+. Evidence cap: no primary source -> at most 6.
Works without any model (rule criteria); when a model scored the item too, the gap between the two widens the
range and a gap over 3 marks the card "disputed". Weights come from the area pack (rules.json "weights").

Intent (niyet, ARAMA-NIYETI 11): rules.json "niyet" holds one recipe per intent: its weights, extra noise words,
extra primary hosts, "expert-capable" hosts (evidence at most 5 unless the channel is in uzman_kanallar.json) and
whether popularity (etki) counts as evidence. The default is the neutral recipe (_varsayilan); guess() reads a likely
intent from the request words. N1 (pulse) keeps the behaviour above and is used only when asked for (trend scans);
timeless intents (N2, N3, N11, N14, N17) give freshness no weight, and only N1 reads likes and stars as evidence.

Matching is Turkish-aware: both sides are folded (I, dotted and dotless i -> i), a term must start a word and may
carry known suffixes (rules.json "ekler"): "ictihat" finds "ictihatlar" and the softened "ictihadi", "kira" does not
find "kiraz". A phrase (several words) counts twice.
"""

from __future__ import annotations

import functools
import math
import os
import re
import time
import urllib.parse
from datetime import date
from typing import Any

import paths

WEIGHTS = {"alaka": 0.30, "kanit": 0.25, "tazelik": 0.15, "uygulanabilirlik": 0.15, "firsat": 0.15}
TOP9, TOP8 = 0.10, 0.25
CAP_NO_PRIMARY = 6.0


def host(url: str) -> str:
    return urllib.parse.urlparse(url or "").netloc.lower().removeprefix("www.")


def _in(h: str, hosts: list[str]) -> bool:
    return any(h == x or h.endswith("." + x) for x in hosts)


def is_signal(url: str, r: dict[str, Any] | None = None) -> bool:
    """A post on a social platform or an aggregator: a hint, never the evidence itself."""
    return _in(host(url), (r or paths.rules()).get("signal_hosts", []))


def is_primary(url: str, r: dict[str, Any] | None = None) -> bool:
    return _in(host(url), (r or paths.rules()).get("primary_hosts", []))


# shortcut: a fixed suffix list, not a stemmer; upgrade to a real morphology when needed
_SUFFIX = "|".join(paths.rules().get("ekler") or ["s"])  # rules.json: Turkish + English
_SOFT = {"p": "b", "\u00e7": "c", "t": "d", "k": "\u011f"}  # Turkish final consonant softening


def fold(text: str) -> str:
    """Lower case for matching: Turkish dotted/dotless I and English I become i (a dotted capital leaves a mark)."""
    return str(text).casefold().replace("\u0307", "").replace("\u0131", "i")


@functools.lru_cache(maxsize=4096)
def _term(word: str) -> re.Pattern[str]:
    w = fold(word).strip()
    stems = [re.escape(w)] + ([re.escape(w[:-1] + _SOFT[w[-1]])] if w[-1:] in _SOFT else [])
    dbl = re.escape(w[-1:])  # a doubled last letter: "splat" -> "splatting"
    return re.compile(r"(?<!\w)(?:" + "|".join(stems) + r")(?:" + dbl + r")?(?:" + _SUFFIX + r"){0,3}(?!\w)")


def matches(word: str, folded_text: str) -> bool:
    return bool(word.strip()) and bool(_term(word).search(folded_text))


def query_terms(words: str, r: dict[str, Any] | None = None) -> dict[str, Any]:
    """A question as search words, without a model (G31: a long sentence sent as it is found nothing). English-only
    sources cannot read Turkish, so the words also come as English: {yerel, en, kisa, terimler, adlar}. terimler: what
    a find must speak of, each as [its words, their English]; adlar: names and foreign terms kept as they are.
    shortcut: the dictionary (rules.json sorgu_sozluk) covers common research words only, a word it lacks stays out of
    the English query; brain.expand does this properly when a local model answers. Upgrade: the person's agent."""
    r = r or paths.rules()
    dolgu = {fold(w) for w in r.get("sorgu_dolgu") or []}
    genel = {fold(w) for w in r.get("sorgu_genel") or []}
    soz = {fold(k): v for k, v in (r.get("sorgu_sozluk") or {}).items()}
    toks = [t.split("'")[0].split("\u2019")[0].strip('.,:;!?()[]"') for t in str(words).split()]
    toks = [t for t in toks if t]
    i, yerel, en, terms, adlar = 0, [], [], [], []
    while i < len(toks):
        hit, n = "", 1
        for n in (3, 2, 1):
            part = " ".join(toks[i : i + n])
            hit = next((k for k in soz if len(k.split()) == n and _term(k).fullmatch(fold(part))), "")
            if hit:
                break
        if hit:
            yerel.append(part)
            en.append(soz[hit])
            if fold(soz[hit]) not in genel:
                terms.append([part, soz[hit]])
            i += n
            continue
        tok, i = toks[i], i + 1
        if fold(tok) in dolgu:
            continue
        yerel.append(tok)
        if tok.isascii():
            en.append(tok)
            terms.append([tok, tok])
            if not tok.replace(".", "").isdigit():  # a year or a version narrows; it does not name the subject
                adlar.append(tok)
        else:
            terms.append([tok, ""])
    rest = [t[1] for t in terms if t[1] and t[1] not in adlar]  # the short query: the names, or the two main subjects
    kisa = adlar[:3] or rest[:2]
    return {"yerel": " ".join(yerel[:9]), "en": " ".join(en[:8]), "kisa": " ".join(kisa), "terimler": terms,
            "adlar": adlar}  # fmt: skip


def topic_hits(item: dict[str, Any], q: dict[str, Any]) -> int:
    """How many asked things this find speaks of; 0 when it is off topic: one of the names is a must when there are
    names, and most of the words (at most 3) when more were asked. One shared word is how a thyroid paper answered a
    question about TikTok hooks."""
    text = fold(" ".join(str(item.get(k) or "") for k in ("baslik", "metin")))
    if q["adlar"] and not any(matches(a, text) for a in q["adlar"]):
        return 0
    hits = sum(any(w and matches(w, text) for w in t) for t in q["terimler"])
    return hits if hits >= min(3, math.ceil(0.6 * len(q["terimler"]))) else 0


def recipe(niyet: str, r: dict[str, Any]) -> dict[str, Any]:
    """The recipe of an intent; an unknown or neutral-marked intent gets _varsayilan (its own fields on top)."""
    table = r.get("niyet") or {}
    spec = table.get(niyet)
    if not spec or spec.get("notr"):
        return {**(table.get("_varsayilan") or {}), **(spec or {})}
    return spec


def guess(text: str, r: dict[str, Any] | None = None) -> str:
    """A rule guess of the intent from the request words (rules.json niyet_ipucu, first match wins); "" = neutral."""
    t = fold(text)
    for niyet, words in (r or paths.rules()).get("niyet_ipucu", []):
        if any(matches(w, t) for w in words):
            return str(niyet)
    return ""


SURE = 0.6  # ask-or-show gate (RADAR-UCTAN-UCA 1.1): below ~60% of the cue weight for the likeliest intent, ask
MIN_CUE = 2  # one strong cue (or two weak ones); a lone generic word ("nasil", "yeni") never decides alone
MARGIN = 1  # the likeliest must lead the runner-up by this much cue weight
CHOICES = 5
TIMELESS = ("zamansiz",)


def cue_text(text: str, r: dict[str, Any] | None = None) -> str:
    """Folded request words without phrases that look like time but are not ("yeni baslayan", "new to"): a
    beginner asking for a timeless technique is not asking for this week's news (#388, denetim TUR6B 6)."""
    t = fold(text)
    for p in (r or paths.rules()).get("zaman_disi", []):
        t = t.replace(fold(p), " ")
    return t


_VERSION = re.compile(r"\b([a-z][a-z0-9+#]*(?:[ -][a-z][a-z0-9+#]*)?)\s+v?(\d{1,4}(?:\.\d+){0,2})\b")


def version(text: str) -> dict[str, str]:
    """Tool and version named in the request ("davinci resolve 19", "python 3.12", "premiere pro 2025") for the
    version-bound intents (N6, N16): {arac, surum}, or {} when none is named."""
    m = _VERSION.search(fold(text))
    return {"arac": m.group(1), "surum": m.group(2)} if m else {}


def other_version(title: str, want: dict[str, str]) -> bool:
    """True when the title is about the same tool at a different major version (a fix for v18 is not one for 19)."""
    if not want:
        return False
    tool = want["arac"].split()[-1]
    got = re.findall(rf"\b{re.escape(tool)}\s+v?(\d{{1,4}})(?:\.\d+)*\b", fold(title))
    return bool(got) and want["surum"].split(".")[0] not in got


def time_bound(text: str, r: dict[str, Any] | None = None) -> bool:
    """Explicit time phrases only ("how did it change", "latest", "this year"); a bare "new" or year is not."""
    r = r or paths.rules()
    t = cue_text(text, r)
    return any(matches(w, t) for w in r.get("zaman_ipucu", []))


def freshness(niyet: str, text: str, r: dict[str, Any] | None = None, picked: bool = False) -> str:
    """The freshness kind the screen shows and the quick scan uses (one source for both): the recipe's, unless
    the words are time-bound and the recipe is timeless. An intent the person picked keeps its own window; with
    no intent at all there is no window (in doubt, look wide), unless the words are time-bound."""
    r = r or paths.rules()
    if picked:
        return str(recipe(niyet, r).get("tazelik") or "")
    own = str(recipe(niyet, r).get("tazelik") or "") if niyet else ""
    return "guncel" if time_bound(text, r) and own in (*TIMELESS, "yil", "") else own


def cue_weights(text: str, r: dict[str, Any] | None = None) -> dict[str, int]:
    """Cue weight per intent: 2 for a specific cue, 1 for a generic one (rules.json zayif_ipucu); a time-bound
    request gives timeless intents nothing (a guideline "that changed" is not a timeless technique)."""
    r = r or paths.rules()
    t = cue_text(text, r)
    weak = {fold(w) for w in r.get("zayif_ipucu", [])}
    now = time_bound(text, r)
    out: dict[str, int] = {}
    for n, words in r.get("niyet_ipucu", []):
        if now and recipe(str(n), r).get("tazelik") in TIMELESS:
            continue
        w = sum(1 if fold(x) in weak else 2 for x in words if matches(x, t))
        if w:
            out[str(n)] = w
    return out


def understand(text: str, r: dict[str, Any] | None = None, context: list[str] | None = None) -> dict[str, Any]:
    """R1 request clarifier: the likeliest intent, its share of the cue weight and whether to show it or ask.

    {niyet, eslesme_payi 0-1, tazelik, goster, secenekler}. goster=True -> "understood as" line (changeable);
    else one question whose answers are secenekler: the matched intents first, then the person's own (context:
    saved intents, first-run goal and goal-card intents), never one fixed list for every profession."""
    r = r or paths.rules()
    hits = cue_weights(text, r)
    order = [str(n) for n, _ in r.get("niyet_ipucu", [])]
    ranked = sorted(hits, key=lambda n: (-hits[n], order.index(n)))  # rules order breaks ties, as guess() does
    best = ranked[0] if ranked else ""
    top = hits.get(best, 0)
    second = hits[ranked[1]] if len(ranked) > 1 else 0
    share = top / sum(hits.values()) if hits else 0.0
    show = bool(best) and top >= MIN_CUE and top - second >= MARGIN and share >= SURE
    own = [n for n in context or [] if n in (r.get("niyet") or {}) and not n.startswith("_")]
    return {
        "niyet": best,
        "eslesme_payi": round(share, 2),
        "tazelik": freshness(best, text, r),
        "goster": show,
        "secenekler": list(dict.fromkeys([*ranked, *own, "N0"]))[:CHOICES],
    }


def context_intents(
    prof: dict[str, Any], hedef: dict[str, Any] | None = None, r: dict[str, Any] | None = None
) -> list[str]:
    """The person's likely intents, most specific first: goal card purpose, saved intents, the profession's
    intents (rules.json meslek_kaynak), first-run goals."""
    r = r or paths.rules()
    amac = (r.get("amac_niyet") or {}).get(str((hedef or {}).get("amac") or ""), [])
    goals = [n for g in prof.get("hedefler") or [] for n in (r.get("hedef_niyet") or {}).get(str(g), [])]
    field = ((r.get("meslek_kaynak") or {}).get(profession(prof, hedef, r)) or {}).get("niyet") or []
    return list(dict.fromkeys([*amac, *[str(x) for x in prof.get("niyetler") or []], *field, *goals]))


def shown(u: dict[str, Any], field: list[str], r: dict[str, Any] | None = None) -> str:
    """The intent the screen shows as "understood as" ("" = ask). An unsure guess counts only when it is one of
    the person's field's intents AND rules.json meslek_tahmin lets it: the intents where the field measurably
    gained on the 51 questions (olcum.py profession_effect, Tur 9 7c-3), not every field intent."""
    allowed = (r or paths.rules()).get("meslek_tahmin") or []
    return str(u["niyet"]) if u["goster"] or (u["niyet"] in field and u["niyet"] in allowed) else ""


def profession(prof: dict[str, Any], hedef: dict[str, Any] | None = None, r: dict[str, Any] | None = None) -> str:
    """The person's field: the goal card's, else the profile's, else the one the first-run goals imply."""
    r = r or paths.rules()
    m = str((hedef or {}).get("meslek") or prof.get("meslek") or "")
    return m or next((x for h in prof.get("hedefler") or [] if (x := (r.get("hedef_meslek") or {}).get(h))), "")


def experts() -> list[str]:
    """Channels counted as primary on expert-capable hosts; empty until a profession lens fills it."""
    return [fold(x) for x in paths.read_json(os.path.join(paths.CODE, "uzman_kanallar.json"), {}).get("kanallar", [])]


def _days(item: dict[str, Any], today: date) -> int | None:
    t = str(item.get("tarih") or "")[:10]
    try:
        return max(0, (today - date.fromisoformat(t)).days)
    except ValueError:
        return None


def criteria(item: dict[str, Any], words: list[str], today: date, r: dict[str, Any], niyet: str = "") -> dict[str, Any]:
    """Rule criteria (0-10) with one evidence line each (message keys + values, rendered by the caller)."""
    rec = recipe(niyet, r)
    text = fold(" ".join(str(item.get(k) or "") for k in ("baslik", "metin")))
    etki = float(item.get("etki") or 0)
    url = item.get("url", "")
    # expert-capable hosts (YouTube, Vimeo): only a listed expert channel is primary; any other video tops out at 5
    expert_host = _in(host(url), rec.get("uzman_plus", []))
    name = fold(str(item.get("kaynak") or "")).removeprefix("youtube ").strip()
    expert = expert_host and any(e and (e == name or e in fold(url)) for e in experts())
    primary = bool(item.get("birincil_url")) or is_primary(url, r) or _in(host(url), rec.get("primary_plus", []))
    primary = primary or expert
    signal = is_signal(item.get("url", ""), r) and not primary
    cluster = int(item.get("kume_say") or 1)

    d = _days(item, today)
    fresh = 6 if d is None else 10 if d <= 1 else 8 if d <= 3 else 6 if d <= 7 else 4 if d <= 30 else 2

    hits = sorted({w for w in words if matches(w, text)})
    noise = any(fold(n) in text for n in r.get("noise", []) + rec.get("noise_plus", []))
    strength = sum(2 if " " in w.strip() else 1 for w in hits)  # a matched phrase counts twice, not list length
    rel = 0 if noise else (5 if not words else (2, 5, 7)[strength] if strength < 3 else 9)
    rel = 0 if noise else max(0, min(10, rel + int(item.get("ogrenilen") or 0)))  # learned from the person's signals

    spread = (3 if etki >= 500 else 2 if etki >= 50 else 0) if rec.get("etki_kanit", niyet == "N1") else 0
    ev = 2 + (4 if primary else 0) + spread + (1 if cluster >= 2 else 0)  # popularity is evidence only in N1
    ev = min(ev, 5) if signal else min(ev, 10)
    ev = min(ev + 3, 5) if expert_host and not primary else ev

    do = 5 + (2 if any(fold(w) in text for w in r.get("doable_plus", [])) else 0)
    do -= 3 if any(fold(w) in text for w in r.get("doable_minus", [])) else 0
    do = max(0, min(10, do))

    opp = 3 if etki <= 0 else min(9, 3 + int(1.5 * math.log10(etki + 1)))
    opp = min(10, opp + (1 if cluster >= 3 else 0))
    return {
        "tazelik": [fresh, "c_fresh", {"gun": "?" if d is None else d}],
        "alaka": [rel, "c_rel", {"esles": ", ".join(hits[:4]) or "-"}],
        "kanit": [ev, "c_ev", {"birincil": "+" if primary else "-", "etki": int(etki), "kume": cluster}],
        "uygulanabilirlik": [do, "c_do", {}],
        "firsat": [opp, "c_opp", {"etki": int(etki)}],
        "_birincil": primary,
        "_sinyal": signal,
    }


def total(c: dict[str, Any], weights: dict[str, float] | None = None) -> float:
    w = weights or WEIGHTS
    return 10.0 * math.prod((max(0.0, float(c[k][0])) / 10.0) ** w[k] for k in w)


def score_all(
    items: list[dict[str, Any]], words: list[str], today: date | None = None, lang: str = "tr", niyet: str = ""
) -> list[dict[str, Any]]:
    """Adds puan (int), puan_ham, aralik [lo, hi], olcut {criterion: value}, kanit_satiri, sinyal, tartismali.
    Returns the items sorted strongest first. Items carrying elendi (ethics, safety) are kept but scored 0."""
    today = today or date.fromtimestamp(time.time())
    r = paths.rules()
    rec = recipe(niyet, r)
    weights = {**WEIGHTS, **(r.get("weights") or {}), **(rec.get("weights") or {})}
    for it in items:
        c = criteria(it, words, today, r, niyet)
        raw = 0.0 if it.get("elendi") else total(c, weights)
        model = it.get("model_puan")
        gap = abs(float(model) - raw) if isinstance(model, (int, float)) else None
        if c["_birincil"] and int(it.get("kume_say") or 1) >= 2:
            w = 0.5
        elif c["_sinyal"]:
            w = 2.0
        else:
            w = 1.0 if gap is None else max(0.5, gap / 2)
        weakest = min((k for k in weights if weights[k] > 0), key=lambda k: c[k][0])
        it.update(
            puan_ham=round(raw, 2),
            olcut={k: c[k][0] for k in weights},
            kanit_satiri=[paths.msg(c[k][1], lang, deger=c[k][0], **c[k][2]) for k in weights],
            en_zayif=weakest,
            esles=c["alaka"][2]["esles"],
            sinyal=c["_sinyal"],
            birincil=c["_birincil"],
            tartismali=bool(gap is not None and gap > 3),
            _w=w,
        )
        if rec.get("kontrol"):
            it["kontrol"] = rec["kontrol"]  # e.g. N11 "yururluk": is the rule still in force? (freshness has no weight)
    ranked = sorted(items, key=lambda x: -x["puan_ham"])
    n = len([x for x in ranked if not x.get("elendi")])
    i9, i8 = math.ceil(TOP9 * n), math.ceil(TOP8 * n)
    for i, it in enumerate(ranked):
        p = it["puan_ham"]
        if i >= i9:
            p = min(p, 8.49)
        if i >= i8:
            p = min(p, 7.49)
        if not it["birincil"]:
            p = min(p, CAP_NO_PRIMARY)
        w = it.pop("_w")
        it["puan"] = int(round(p))
        it["aralik"] = [max(0, int(round(p - w))), min(10, int(round(p + w)))]
    return ranked


def spread(items: list[dict[str, Any]]) -> dict[str, int]:
    """Count per shown score: the inflation check the desk prints (\"x% are 9-10\")."""
    out: dict[str, int] = {}
    for it in items:
        if not it.get("elendi"):
            out[str(it["puan"])] = out.get(str(it["puan"]), 0) + 1
    return out


def profile_words(profile: dict[str, Any], topic_state: dict[str, Any]) -> list[str]:
    r = paths.rules()
    # a preset interest brings its word list; a free-text interest is its phrase plus its words (never dropped)
    preset = r.get("interests") or {}
    own = [str(i) for i in profile.get("ilgi") or [] if i not in preset]
    words = [w for i in profile.get("ilgi") or [] for w in preset.get(i, [])]
    words += own + [w for i in own if " " in i.strip() for w in i.split() if len(w) >= 3]
    words += [str(w) for w in profile.get("arama_terimleri") or []]
    for k in topic_state.get("konular", []):
        if k.get("durum") == "aktif" and k.get("tur") != "otopsi":
            words += k.get("anahtar", [])
    return sorted({fold(w).strip() for w in words if str(w).strip()})
