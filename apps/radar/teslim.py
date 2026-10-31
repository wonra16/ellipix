"""Radar delivery (RADAR-UCTAN-UCA 1.4, 9.6, 9.9): scored cards -> one delivery checked before it is shown.

    build(cards, niyet, ...) -> {"teslim": <delivery>, "iskelet": [...], "sorun": [...], "yazi": {...}}

The delivery follows rota_shared's delivery.schema.json and passes delivery.validate(); our own sentences pass the
writing checker (writing.py). Status: hazir, yok ("nothing worth it today", no filler), erisilemedi (with the paths
tried) or bitmedi (the quick pass while the scan goes on). At most CAP items; the rest stay behind the "all" door.
The section order (iskelet) comes from the intent recipe, never one fixed skeleton; same_skeleton() is the measure
that flags three deliveries for different intents sharing one.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse
from datetime import date
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
_SHARED = os.path.normpath(os.path.join(HERE, "..", "..", "packages", "shared", "src"))  # the repository layout
if os.path.isdir(_SHARED) and _SHARED not in sys.path:
    sys.path.insert(0, _SHARED)  # the sibling package matches this code; an older install must not shadow it

import paths  # noqa: E402
import scale  # noqa: E402
from rota_shared import delivery, writing  # noqa: E402  (the portable package ships rota_shared in app/mcp)

CAP = 7
MIN_PUAN = 4  # under this a card is not worth the person's time: the delivery says "yok" instead of filling
OWN_TEXT = ("sana_ne_demek", "neden", "yenilik", "sonraki_adim")
WORDS_PER_PAGE = 300
LIST_SECTIONS = ("maddeler", "adimlar", "alintilar", "kanit")


def _root(x: dict[str, Any]) -> str:
    """The story's origin: its primary page (repo, paper, official text) when known, else the publishing site.
    Copies of one story (HN, Reddit and a blog all pointing at one repo) share one root."""
    prim = str(x.get("birincil_url") or (x.get("ilk_kaynak") or {}).get("birincil") or "")
    if prim.startswith("http"):
        u = urllib.parse.urlparse(prim)
        return scale.host(prim) + "/".join(u.path.split("/")[:3]).lower()
    return scale.host(str(x.get("url") or ""))


def independent(c: dict[str, Any], cards: list[dict[str, Any]]) -> int:
    """Independent origins behind a card: distinct roots among its cluster (not the cluster's copy count, T9)."""
    group = [x for x in cards if "kume" in c and x.get("kume") == c.get("kume")] or [c]
    return max(1, len({_root(x) for x in group if _root(x)}))


def grade(c: dict[str, Any], cards: list[dict[str, Any]] | None = None) -> str:
    """A-D trust note, apart from our own score: A = primary sources from two different origins, B = a primary
    source, C = a real page (not a social post), D = a signal only."""
    group = [x for x in cards or [c] if "kume" in c and x.get("kume") == c.get("kume")] or [c]
    primaries = {_root(x) for x in group if x.get("birincil") or x.get("birincil_url")}
    if c.get("birincil") and len(primaries) >= 2:
        return "A"
    if c.get("birincil"):
        return "B"
    return "D" if c.get("sinyal") else "C"


def _day(c: dict[str, Any]) -> str:
    """The find's own date, or "" when it has none: no made-up freshness (the reading date is not its date)."""
    t = str(c.get("tarih") or "")[:10]
    try:
        return date.fromisoformat(t).isoformat()
    except ValueError:
        return ""


def contract(hedef: dict[str, Any], rec: dict[str, Any], done: bool, lang: str) -> dict[str, Any]:
    """{uzunluk, derinlik, bicim, okur} from the goal card ("cuma, 5 sayfa Word" -> a long sourced report), else
    from the intent recipe."""
    zb = scale.fold(str(hedef.get("zaman_bicim") or ""))
    pages = re.search(r"(\d+)\s*(?:sayfa|page)", zb)
    n = int(pages.group(1)) if pages else (1 if re.search(r"\b(?:tek|bir|one|1)\s*(?:sayfa|page)", zb) else 0)
    bicim = str(rec.get("bicim") or "liste")
    for form, rx in (
        ("tablo", r"tablo|excel|csv|table|spreadsheet|sheet"),
        ("sunum", r"sunum|slayt|slide|deck|powerpoint"),
        ("rapor", r"rapor|word|pdf|report|docx|odev|makale"),
        ("paragraf", r"paragraf|kisa|ozet|short|summary|tek cumle|one line"),
    ):
        if re.search(rx, zb):
            bicim = form
            break
    if not done:
        derinlik, uzunluk = "cabuk", 150
    elif n >= 3 or bicim == "rapor":
        derinlik, uzunluk = "derin", max(n, 3) * WORDS_PER_PAGE
    else:
        derinlik, uzunluk = "standart", n * WORDS_PER_PAGE if n else 150 if bicim == "paragraf" else 400
    okur = paths.msg("t_okur_teslim" if hedef.get("amac") == "teslim" else "t_okur", lang)
    return {"uzunluk": uzunluk, "derinlik": derinlik, "bicim": bicim, "okur": okur}


def quote(text: str, words: str) -> str:
    """The source's own sentence that speaks of the match, for "click, see the sentence"; '' when none does."""
    terms = [w for w in scale.fold(words).replace(",", " ").split() if len(w) > 2]
    for sent in re.split(r"(?<=[.!?])\s+|\n+", str(text or "")):
        sent = sent.strip()
        if 30 <= len(sent) <= 300 and any(w in scale.fold(sent) for w in terms):
            return sent
    return ""


def _item(
    c: dict[str, Any], cards: list[dict[str, Any]], niyet: str, eylemli: bool, known: set[str], lang: str, quick: bool
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "bulgu": str(c.get("baslik") or c.get("url") or "-")[:200],
        "guven": {"not": grade(c, cards), "bagimsiz_kaynak": independent(c, cards)},
    }
    if quick:  # "cabuk" depth: finding and trust only (9.9)
        return out
    esles = str(c.get("esles") or "-")
    urls = [u for u in dict.fromkeys([c.get("url"), c.get("birincil_url")]) if str(u or "").startswith("http")]
    day = _day(c)
    when = day or paths.msg("t_tarihsiz", lang)
    words = {w for w in scale.fold(out["bulgu"]).split() if len(w) > 3}
    common = sorted(words & known)[:3]
    out.update(
        sana_ne_demek=paths.msg("t_ne_eylemli" if eylemli else "t_ne", lang, esles=esles, kaynak=scale.host(urls[0])),
        neden=paths.msg("t_neden", lang, puan=c.get("puan", 0), esles=esles),
        yenilik=paths.msg(
            "t_yeni_yakin" if common else "t_yeni" if known else "t_yeni_bos", lang, ortak=", ".join(common), tarih=when
        ),
        as_of=day,
        kaynaklar=[{"url": u} for u in urls],
        alinti=quote(str(c.get("metin") or ""), esles),
    )
    if eylemli:
        key = "t_adim_" + niyet
        step = paths.msg(key, lang)
        out["sonraki_adim"] = step if step != key else paths.msg("t_adim", lang)
    return out


def _decision(niyet: str, top: dict[str, Any], note: str, n: int, lang: str) -> str:
    """The sentence the delivery opens with, worded for the intent: a fact check says supported or unclear, a
    reference hunt offers examples, a comparison names candidates; the rest say try / watch / weak."""
    title = str(top.get("baslik") or "")[:80]
    own = "t_karar_" + niyet + ("_A" if niyet == "N7" and note == "A" else "")
    text = paths.msg(own, lang, baslik=title, n=n)
    if text != own:
        return text
    p = int(top.get("puan") or 0)
    key = "t_karar_dene" if p >= 7 else "t_karar_izle" if p >= 5 else "t_karar_gec"
    return paths.msg(key, lang, baslik=title, n=n)


def build(
    cards: list[dict[str, Any]],
    niyet: str,
    hedef: dict[str, Any] | None = None,
    tried: list[str] | None = None,
    lang: str = "tr",
    done: bool = True,
    read: int | None = None,
    own_session: list[str] | None = None,
    yer: str = "",
) -> dict[str, Any]:
    """tried = every source that failed; read = how many sources answered (None: unknown); own_session = failed
    sources already waiting for the person's own-session reading. "erisilemedi" only when no source answered."""
    hedef = hedef or {}
    rules = paths.rules()
    rec = scale.recipe(niyet, rules)
    eylemli = bool(rec.get("eylemli"))
    known = {w for w in scale.fold(str(hedef.get("bildigin") or "")).split() if len(w) > 3}
    worth = [
        c
        for c in cards
        if not c.get("elendi")
        and int(c.get("puan") or 0) >= MIN_PUAN
        and (c.get("olcut") or {}).get("alaka", 5) > 2
        and str(c.get("url") or "").startswith("http")
    ]
    if hedef.get("amac") in ("karar", "satin_alma"):  # deciding or buying: the best-evidenced first
        worth.sort(key=lambda c: grade(c, cards))
    items = [_item(c, cards, niyet, eylemli, known, lang, not done) for c in worth[:CAP]]
    tried = [str(t)[:200] for t in tried or [] if str(t).strip()]
    answered = (1 if cards else 0) if read is None else read
    if not done:
        durum, karar = "bitmedi", paths.msg("t_bitmedi", lang, n=len(items))
    elif items:
        durum, karar = "hazir", _decision(niyet, worth[0], items[0]["guven"]["not"], len(items), lang)
    elif tried and not answered:
        durum, karar = "erisilemedi", paths.msg("t_erisilemedi", lang)
    else:
        durum, karar = "yok", paths.msg("t_yok", lang, n=len(cards))
    out: dict[str, Any] = {
        "sozlesme": {**contract(hedef, rec, done, lang), "karar": karar},
        "durum": durum,
        "eylemli": eylemli,
        "maddeler": items,
    }
    if tried:  # a partial failure is said too, beside the finds (9.6); never hidden behind "nothing today"
        out["tried_paths"] = tried[:10]
    paths_next = []  # TARAMA-MUTABAKAT T6: a failure is never the last word, the next path is named
    if own_session:
        paths_next.append(paths.msg("t_yol_oturum", lang, n=len(own_session)))
    if len(tried) > len(own_session or []):
        paths_next.append(paths.msg("t_yol_tekrar", lang))
    if any("OpenAlex" in t and "429" in t for t in tried):  # the shared free budget ran out: say how to get more
        paths_next.append(paths.msg("t_yol_openalex", lang))
    if rec.get("tazelik") == "yururluk":  # the register of the person's country, else a neutral line
        src = (rules.get("resmi_kaynak") or {}).get(yer) or {}
        paths_next.append(paths.msg("t_yol_resmi" if src else "t_yol_resmi_genel", lang, ad=src.get("ad", "")))
    iskelet = list(rec.get("iskelet") or ["karar", "maddeler", "kaynaklar"])
    if out["sozlesme"]["bicim"] == "tablo" and "tablo" not in iskelet:  # the person asked for a table
        i = next((i for i, k in enumerate(iskelet) if k in LIST_SECTIONS), len(iskelet))
        iskelet[i : i + 1] = ["tablo"]
    texts = [karar] + [str(i[k]) for i in items for k in OWN_TEXT if k in i]
    found = [f for t in texts for f in writing.check(t, lang)["findings"]]
    return {
        "teslim": out,
        "iskelet": iskelet,
        "sonraki_yol": paths_next,
        "sorun": delivery.validate(out),
        "yazi": {"gecti": not found, "bulgu": [f"{f['rule']}: {f['text'][:60]}" for f in found][:10]},
    }


def skeleton(d: dict[str, Any]) -> tuple[str, ...]:
    """What the person sees as structure: the form plus the section order."""
    return (str(d["teslim"]["sozlesme"]["bicim"]), *d["iskelet"])


def same_skeleton(deliveries: list[tuple[str, dict[str, Any]]]) -> bool:
    """[(niyet, build result)]: True when the last three are for three different intents yet look the same."""
    last = deliveries[-3:]
    return len(last) == 3 and len({n for n, _ in last}) == 3 and len({skeleton(d) for _, d in last}) == 1


def log_skeleton(niyet: str, d: dict[str, Any]) -> bool:
    """Append this delivery's skeleton to durum/iskelet.jsonl; True = the 3x warning fires (a note for us)."""
    p = paths.kok("durum", "iskelet.jsonl")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a+", encoding="utf-8") as f:
        f.seek(0)
        rows = [json.loads(x) for x in f.read().splitlines()[-2:] if x.strip()]
    row = {"zaman": paths.now(), "niyet": niyet or "notr", "iskelet": list(skeleton(d))}
    paths.append_jsonl(p, [row])
    hist = [*rows, row]
    return len(hist) == 3 and len({r["niyet"] for r in hist}) == 3 and len({tuple(r["iskelet"]) for r in hist}) == 1
