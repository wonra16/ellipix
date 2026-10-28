"""GitHub star velocity + "others missed" (owner-approved #269 item 2).

velocity: every scan records the stars of each repo it saw (<kok>/durum/yildiz.json); velocity = stars gained per
day since the previous snapshot, or stars / age for a repo seen once. Kept 90 days.
others missed: three public AI newsletters (open RSS) are read once a day; a find whose repo, link or site is in none
of them is marked "kacirilan" (we had it, they did not). Listing is by velocity, strongest first.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

import collect
import paths
import provenance

NEWSLETTERS = [
    ("TLDR AI", "https://tldr.tech/api/rss/ai"),
    ("Ben's Bites", "https://www.bensbites.com/feed"),
    ("The Rundown AI", "https://www.therundown.ai/feed"),
]


def _repo(card: dict[str, Any]) -> str:
    e = provenance.entities(str(card.get("url", "")), str(card.get("birincil_url", "")))
    return e["github"][0].lower() if e["github"] else ""


def _stars(card: dict[str, Any]) -> int | None:
    m = re.search(r"(\d+) stars", str(card.get("metin", "")))
    if m:
        return int(m.group(1))
    return int(card["etki"]) if str(card.get("kaynak", "")).startswith("GitHub:") and card.get("etki") else None


def update(cards: list[dict[str, Any]], today: date | None = None) -> None:
    """Adds 'ivme' (stars a day) to GitHub cards and records today's snapshot."""
    today = today or date.today()
    snaps = paths.read_json(paths.kok("durum", "yildiz.json"), {})
    edge = (today - timedelta(days=90)).isoformat()
    for c in cards:
        repo, stars = _repo(c), _stars(c)
        if not repo or stars is None:
            continue
        hist = [h for h in snaps.get(repo, []) if h[0] >= edge and h[0] != today.isoformat()]
        if hist:
            d0, s0 = hist[-1]
            days = max(1, (today - date.fromisoformat(d0)).days)
            c["ivme"] = round((stars - s0) / days, 1)
        else:
            try:
                age = max(1, (today - date.fromisoformat(str(c.get("tarih"))[:10])).days)
            except ValueError:
                age = 1
            c["ivme"] = round(stars / age, 1)
        snaps[repo] = (hist + [[today.isoformat(), stars]])[-60:]
    paths.write_json(paths.kok("durum", "yildiz.json"), {k: v for k, v in snaps.items() if v and v[-1][0] >= edge})


def newsletters(log: collect.Log, today: str | None = None) -> dict[str, Any]:
    """Links and titles the three newsletters carried in the last 14 days (fetched once a day, cached)."""
    today = today or paths.today()
    cache = paths.read_json(paths.kok("durum", "bultenler.json"), {})
    if cache.get("tarih") == today:
        return cache
    links: list[str] = []
    titles: list[str] = []
    read = []
    for name, url in NEWSLETTERS:
        raw = log.get("Bulten " + name, url)
        if not raw:
            continue
        read.append(name)
        for title, link, desc, day in collect.feed_items(raw)[:60]:
            if collect._old(day, 14):
                continue
            titles.append(collect.clean(title, 200).lower())
            links += [link] + provenance.links(desc)
    out = {
        "tarih": today,
        "okunan": read,
        "linkler": sorted({u.lower().rstrip("/") for u in links if u}),
        "basliklar": titles,
    }
    paths.write_json(paths.kok("durum", "bultenler.json"), out)
    return out


def mark_missed(cards: list[dict[str, Any]], letters: dict[str, Any]) -> None:
    """bultende_yok: none of the three newsletters carried it (a plain fact, shown inside the card's menu).
    kacirilan (the badge): only strong finds among those (score 8+ or star velocity in the top 20%), so the badge
    stays rare and never turns into a "we were first" claim."""
    if not letters.get("okunan"):
        return  # no newsletter read: nothing can be claimed
    blob = " ".join(letters["linkler"]) + " " + " ".join(letters["basliklar"])
    speeds = sorted(float(c["ivme"]) for c in cards if isinstance(c.get("ivme"), (int, float)))
    top20 = speeds[int(0.8 * len(speeds))] if speeds else float("inf")
    for c in cards:
        repo = _repo(c)
        url = str(c.get("url", "")).lower().rstrip("/")
        name = repo.split("/")[-1] if repo else ""
        hit = (
            (url and url in blob)
            or (repo and repo in blob)
            or (len(name) >= 5 and re.search(r"\b" + re.escape(name) + r"\b", blob))
        )
        c["bultende_yok"] = not hit
        fast = isinstance(c.get("ivme"), (int, float)) and c["ivme"] >= top20
        c["kacirilan"] = bool(not hit and ((c.get("puan") or 0) >= 8 or fast))


def missed_list(cards: list[dict[str, Any]], n: int = 15) -> list[dict[str, Any]]:
    keep = ("id", "baslik", "url", "puan", "ivme", "kaynak")
    rows = [c for c in cards if c.get("kacirilan") and not c.get("elendi")]
    rows.sort(key=lambda c: (-(c.get("ivme") or 0), -(c.get("puan") or 0)))
    return [{k: c.get(k) for k in keep} for c in rows[:n]]
