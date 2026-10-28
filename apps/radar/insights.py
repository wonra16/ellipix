"""Back-end views the Radar cards and screens will show (layout comes with the design board; this is data only).

- what_next(card)       "What can you do with this" table (RADAR-3 5.1), rule-based, every guess marked [T]
- weekly(days=7)        "What you missed this week" (RADAR-3 7): high cards you never touched, big events
                        behind your mutes, finds that became work
- timeline(topic)       a followed topic's dated events with evidence links (RADAR-3 2.2, 9.2) + "new since yesterday"
- packs / preview       ready source packs and "these would have arrived in the last 7 days" before adding
                        (RADAR-KAYNAK 2.2, 2.3)
- deep offer / jobs     research offer card (lenses, time, cost, cap) before anything starts, and a cap the server
                        enforces while the person's own agent runs it (RADAR-3 6.1, DERIN 3.1)
- channel(...)          own-channel panel (vizyon 14.6, v2.2.1: only the person's own channel for now): outlier
                        score (views / channel median), rise speed, publishing hours; public channel feed, no key
"""

from __future__ import annotations

import glob
import json
import os
import re
import secrets
import statistics
import time
import xml.etree.ElementTree as ET  # noqa: S405 - size-capped feed
from datetime import date, datetime, timedelta
from typing import Any

import collect
import learn
import paths
import provenance
import topics
from rota_shared import ozen  # noqa: E402 - paths puts rota_shared on the path

# ---------------------------------------------------------------- what can you do with this
PATHS = {
    "icerik": ("GitHub", "Hugging Face", "HN", "RSS", "Haber", "Trend", "YouTube", "Eklenti", "Oturum"),
    "hizmet": ("GitHub", "Hugging Face", "HN"),
    "urun": ("GitHub", "HN", "Product Hunt"),
    "ogrenme": ("GitHub", "Hugging Face", "RSS", "YouTube"),
}


def what_next(c: dict[str, Any], depo: list[dict[str, Any]] | None = None, lang: str = "tr") -> dict[str, Any]:
    m = lambda k, **kw: paths.msg(k, lang, **kw)  # noqa: E731
    t = c.get("ilk_kaynak") or {}
    text = f"{c.get('baslik', '')} {c.get('metin', '')}".lower()
    free = any(
        w in text
        for w in ("open source", "open-source", "mit", "apache", "free", "\u00fccretsiz", "a\u00e7\u0131k kaynak")
    )
    src = str(c.get("kaynak", ""))
    ways = [k for k, kinds in PATHS.items() if any(src.startswith(x) for x in kinds)] or ["icerik"]
    ours = None
    if depo:
        u = str(c.get("url", "")).rstrip("/").lower()
        z = next((z for z in depo if str(z.get("link", "")).rstrip("/").lower() == u), None)
        ours = {"id": z["id"], "ad": str(z.get("ad", ""))[:90]} if z else None
    days = None
    try:
        days = (date.today() - date.fromisoformat(str(c.get("tarih") or t.get("ilk_gorulme") or "")[:10])).days
    except ValueError:
        pass
    shelf = 5 if src.startswith(("Trend", "Haber")) else 14 if src.startswith(("HN", "RSS")) else 30
    return {
        "ne_oldu": {
            "metin": c.get("baslik", ""),
            "tarih": t.get("ilk_gorulme") or c.get("tarih", ""),
            "link": t.get("birincil") or c.get("url", ""),
        },
        "neden_simdi": m(
            "w_now", n=int(c.get("kume_say") or 1), gun="?" if days is None else days, etki=int(c.get("etki") or 0)
        ),
        "bizde": ours,
        "yollar": [{"tur": w, "metin": m("w_way_" + w)} for w in ways],
        "maliyet": m("w_cost_free" if free else "w_cost_unknown"),
        "risk": [m("w_risk_license")]
        + ([m("w_risk_signal")] if c.get("sinyal") else [])
        + [m("w_risk_shelf", gun=shelf)],
        "en_ucuz_deneme": m("w_try_free" if free else "w_try_read"),
        "tahmin": True,  # every line here is a rule-based guess [T]; a model or the person refines it
    }


# ---------------------------------------------------------------- weekly "what you missed"
def _cards_since(days: int) -> list[dict[str, Any]]:
    edge = (date.today() - timedelta(days=days)).isoformat()
    out: dict[str, dict[str, Any]] = {}
    for p in sorted(glob.glob(paths.kok("durum", "puan3-*.json"))):
        if os.path.basename(p)[6:16] >= edge:
            for c in paths.read_json(p, []):
                if not c.get("elendi"):
                    out[c["id"]] = c
    return list(out.values())


def weekly(days: int = 7, lang: str = "tr") -> dict[str, Any]:
    cards = _cards_since(days)
    touched = {r["kart"] for r in learn.signals() if r.get("kart")}
    quiet = learn.muted(topics.load())
    missed = [c for c in cards if c["id"] not in touched and (c.get("koken") or "") not in quiet]
    missed.sort(key=lambda c: -(c.get("puan") or 0))
    behind = [c for c in cards if (c.get("koken") or "") in quiet and (c.get("puan") or 0) >= 7]
    edge = (date.today() - timedelta(days=days)).isoformat()
    worked = [r for r in learn.signals() if r["tur"] == "ise_yaradi" and r["zaman"][:10] >= edge]
    return {
        "kacirdiklarin": [
            {k: c.get(k) for k in ("id", "baslik", "url", "puan", "aralik", "kaynak")} for c in missed[:5]
        ],
        "sessizde_buyuk": [{k: c.get(k) for k in ("id", "baslik", "url", "puan", "koken")} for c in behind[:3]],
        "ise_donen": len({r["kart"] for r in worked}),
        "gosterilen": len(cards),
    }


def weekly_report(lang: str = "tr") -> str:
    w = weekly(lang=lang)
    m = lambda k, **kw: paths.msg(k, lang, **kw)  # noqa: E731
    lines = [
        m("k_title", tarih=paths.today()),
        "",
        m("k_counts", n=w["gosterilen"], is_=w["ise_donen"]),
        "",
        m("k_missed"),
        "",
    ]
    lines += [f"- [{c['puan']}] {c['baslik']} \u00b7 {c['url']}" for c in w["kacirdiklarin"]] or ["- " + m("k_none")]
    if w["sessizde_buyuk"]:
        lines += ["", m("k_muted"), ""] + [f"- [{c['puan']}] {c['baslik']} ({c['koken']})" for c in w["sessizde_buyuk"]]
    name = f"haftalik-{paths.today()}.md"
    os.makedirs(paths.rapor(), exist_ok=True)
    with open(paths.rapor(name), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return name


# ---------------------------------------------------------------- topic timeline
def timeline(topic_id: str, days: int = 90) -> dict[str, Any]:
    state = topics.load()
    k = next((x for x in state["konular"] if x["id"] == topic_id), None)
    if k is None:
        raise KeyError(topic_id)
    probe = {"konular": [{**k, "durum": "iptal"}], "kaynak_durum": {}}
    edge = (date.today() - timedelta(days=days)).isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    events: dict[str, dict[str, Any]] = {}
    for p in sorted(glob.glob(paths.kok("arsiv", "20??-??-??.jsonl"))):
        day = os.path.basename(p)[:10]
        if day < edge:
            continue
        with open(p, encoding="utf-8") as f:
            for line in f:
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if not x.get("elendi") and topics.blocked(x.get("baslik", ""), x.get("metin", ""), v=probe):
                    t = x.get("ilk_kaynak") or {}
                    events.setdefault(
                        x["id"],
                        {
                            "tarih": t.get("ilk_gorulme") or x.get("tarih") or day,
                            "goruldu": day,
                            "baslik": x.get("baslik", ""),
                            "link": t.get("birincil") or x.get("url", ""),
                            "puan": x.get("puan"),
                        },
                    )
    rows = sorted(events.values(), key=lambda e: e["tarih"], reverse=True)
    return {"konu": k["ad"], "olaylar": rows, "dunden_beri": sum(1 for e in rows if e["goruldu"] >= yesterday)}


# ---------------------------------------------------------------- ready packs and preview
def packs() -> list[dict[str, Any]]:
    return paths.read_json(os.path.join(paths.CODE, "seed", "packs.json"), [])


def preview(kind: str, value: str, fetch: collect.Fetch = paths.fetch) -> dict[str, Any]:
    """What one source would have brought in the last 7 days, before it is added (nothing is saved)."""
    log = collect.Log(fetch, pause=False)
    if kind == "rss":
        if not re.match(r"https://[^\s/]+\.[^\s/]+", value):
            raise ValueError(paths.msg("e_rss_url"))
        raw = log.get("RSS", value)
        try:
            items = [i for i in (collect.feed_items(raw) if raw else []) if not collect._old(i[3], 7)]
        except ET.ParseError:
            raise ValueError(paths.msg("e_not_feed")) from None
        sample = [{"baslik": collect.clean(t, 120), "url": u, "tarih": d} for t, u, _, d in items[:5]]
        n = len(items)
    elif kind == "github":
        got = collect.github({}, log, [value], days=7)
        sample, n = [{"baslik": x["baslik"][:120], "url": x["url"], "tarih": x["tarih"]} for x in got[:5]], len(got)
    elif kind == "haber":
        got = collect.news({}, log, [{"q": value, "geo": "TR", "dil": "tr"}, {"q": value, "geo": "US", "dil": "en"}])
        sample, n = [{"baslik": x["baslik"][:120], "url": x["url"], "tarih": x["tarih"]} for x in got[:5]], len(got)
    else:
        raise ValueError(paths.msg("e_kind"))
    return {"son7gun": n, "ornek": sample, "bakilamadi": log.gaps, "kredi": 0}


def add_pack(name: str, who: str) -> list[str]:
    p = next((x for x in packs() if x["ad"] == name), None)
    if p is None:
        raise KeyError(name)
    added = []
    for s in p["kaynaklar"]:
        try:
            added.append(topics.add_source(s["tur"], s["deger"], s.get("ad", ""), s.get("bolge", ""), who))
        except ValueError:
            continue  # already there
    return added


# ---------------------------------------------------------------- deep research offer + cap
LEVELS = {  # DERIN 3.1: minutes, raw cost $ (low-high), budget units; the lens count is the care table's (ozen)
    "hizli": {"dk": "2-4", "usd": (0.10, 0.13), "kredi": 250, "kendi": 20},
    "standart": {"dk": "8-15", "usd": (0.60, 0.76), "kredi": 1500, "kendi": 150},
    "derin": {"dk": "20-40", "usd": (1.6, 2.0), "kredi": 4000, "kendi": 400},
}
LENSES = ["kaynak_dedektifi", "rakip_ve_tur", "kitle_ve_talep", "teknik_ve_uretim", "para_ve_is_modeli", "daha_iyisi"]


def _jobs_file() -> str:
    return paths.kok("durum", "derin-isler.json")


def offer(question: str, level: str, own_agent: bool = True) -> dict[str, Any]:
    """The offer card shown before anything starts. With the person's own agent the tokens are theirs (credit is
    our small share); the cap is always written and enforced here, never trusted to the agent's own counter."""
    q = str(question or "").strip()[:600]
    if len(q) < 3:
        raise ValueError(paths.msg("e_value_empty"))
    if level not in LEVELS:
        raise ValueError(paths.msg("e_level"))
    lv = LEVELS[level]
    cap = lv["kendi"] if own_agent else lv["kredi"]
    oid = "t-" + secrets.token_hex(4)
    o = {
        "id": oid,
        "soru": q,
        "seviye": level,
        "mercekler": ozen.mercekler(LENSES, level),  # "daha_iyisi" in every level (OZEN finding 9)
        "sure_dk": lv["dk"],
        "maliyet_usd": list(lv["usd"]),
        "kredi_tavan": int(cap * 1.0),
        "kendi_ajan": own_agent,
        "durum": "teklif",
        "olusturma": paths.now(),
    }
    jobs = paths.read_json(_jobs_file(), [])
    jobs.append(o)
    paths.write_json(_jobs_file(), jobs[-200:])
    return o


def start(oid: str) -> dict[str, Any]:
    jobs = paths.read_json(_jobs_file(), [])
    o = next((x for x in jobs if x["id"] == oid), None)
    if o is None:
        raise KeyError(oid)
    if o["durum"] != "teklif":
        raise ValueError(paths.msg("e_job_state"))
    o.update(durum="sirada", basladi=paths.now(), harcanan=0)
    paths.write_json(_jobs_file(), jobs)
    return o


def progress(oid: str, spent: int, note: str = "") -> dict[str, Any]:
    """The agent reports credits spent so far; over the cap the job stops and asks the person (never goes on)."""
    jobs = paths.read_json(_jobs_file(), [])
    o = next((x for x in jobs if x["id"] == oid), None)
    if o is None:
        raise KeyError(oid)
    if o["durum"] not in ("sirada", "calisiyor"):
        return {"devam": False, "durum": o["durum"]}
    o["harcanan"] = max(int(o.get("harcanan", 0)), int(spent))
    if note:
        o.setdefault("ara", []).append({"zaman": paths.now(), "not": str(note)[:300]})
    o["durum"] = "tavan" if o["harcanan"] > o["kredi_tavan"] else "calisiyor"
    paths.write_json(_jobs_file(), jobs)
    return {"devam": o["durum"] == "calisiyor", "durum": o["durum"], "kalan": max(0, o["kredi_tavan"] - o["harcanan"])}


# ---------------------------------------------------------------- own-channel panel
MEDIA = "{http://search.yahoo.com/mrss/}"
YT = "{http://www.youtube.com/xml/schemas/2015}"
ATOM = "{http://www.w3.org/2005/Atom}"


def channel(channel_id: str, fetch: collect.Fetch = paths.fetch) -> dict[str, Any]:
    """Outlier score = views / channel median, rise = views per day, publishing hours; from the channel's public
    feed (official, keyless). Kept at most 30 days (YouTube developer policy III.E)."""
    if not re.fullmatch(r"UC[\w-]{20,}", channel_id or ""):
        raise ValueError(paths.msg("e_yt_id"))
    root = ET.fromstring(fetch("https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id))  # noqa: S314
    vids = []
    for e in root.iter(ATOM + "entry"):
        st = e.find(f"{MEDIA}group/{MEDIA}community/{MEDIA}statistics")
        pub = e.findtext(ATOM + "published") or ""
        try:
            when = datetime.fromisoformat(pub.replace("Z", "+00:00"))
        except ValueError:
            continue
        views = int(st.get("views", "0")) if st is not None else 0
        age = max(1.0, (time.time() - when.timestamp()) / 86400)
        vids.append(
            {
                "id": e.findtext(YT + "videoId"),
                "baslik": e.findtext(ATOM + "title") or "",
                "tarih": pub[:10],
                "saat": when.hour,
                "izlenme": views,
                "gunluk": round(views / age, 1),
            }
        )
    med = statistics.median([v["izlenme"] for v in vids]) if vids else 0
    for v in vids:
        v["outlier"] = round(v["izlenme"] / med, 2) if med else None
    hours: dict[int, int] = {}
    for v in vids:
        hours[v["saat"]] = hours.get(v["saat"], 0) + 1
    out = {
        "kanal": channel_id,
        "medyan": med,
        "videolar": sorted(vids, key=lambda v: -(v["outlier"] or 0)),
        "saatler": dict(sorted(hours.items())),
        "zaman": paths.now(),
    }
    snaps = paths.read_json(paths.kok("durum", "kanal.json"), [])
    edge = (date.today() - timedelta(days=30)).isoformat()
    snaps = [s for s in snaps if str(s.get("zaman", ""))[:10] >= edge] + [out]  # 30-day retention
    paths.write_json(paths.kok("durum", "kanal.json"), snaps[-60:])
    return out


__all__ = ["what_next", "weekly", "timeline", "packs", "preview", "offer", "start", "progress", "channel", "provenance"]
