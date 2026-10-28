"""T4 outcome tracking ("what was achieved with it, did it catch on") and T5 reactions (demand / complaint / praise).

Outcomes: a tool the person saved, watched or used is tracked. Each scan takes a snapshot from public APIs
(GitHub repo stars/forks, Hugging Face downloads/likes), counts derived works (repos whose README names it,
Show HN / launch posts about it) and gives a plain verdict: tutuyor (catching on) / durgun (flat) / erken (too early).
Reactions: comments under the find's Hacker News thread are classified by word lists (rules.json "reaction");
only counts and short topic phrases are kept, never who wrote them. Other platforms come through the own-session
queue (the driver's result carries the same counts).
"""

from __future__ import annotations

import json
import re
import urllib.parse
from collections import Counter
from datetime import date, timedelta
from typing import Any

import collect
import paths
import provenance

STOP = set("the a an and or to of in on for with is it this that be are was i you we they".split())


def _file() -> str:
    return paths.kok("durum", "sonuc-takip.json")


def load() -> dict[str, Any]:
    d = paths.read_json(_file(), {})
    d.setdefault("izlenen", {})
    return d


def track(card: dict[str, Any]) -> bool:
    """Start tracking a card's tool (GitHub repo or Hugging Face model). False when there is nothing to track."""
    ent = provenance.entities(str(card.get("url", "")), str(card.get("birincil_url", "")))
    key = ("github:" + ent["github"][0]) if ent["github"] else ("hf:" + ent["hf"][0]) if ent["hf"] else ""
    if not key:
        return False
    d = load()
    d["izlenen"].setdefault(key, {"baslik": str(card.get("baslik", ""))[:160], "eklendi": paths.today(), "anlik": []})
    paths.write_json(_file(), d)
    return True


def _snapshot(key: str, log: collect.Log) -> dict[str, Any]:
    kind, name = key.split(":", 1)
    snap: dict[str, Any] = {"tarih": paths.today()}
    if kind == "github":
        raw = log.get("GitHub", f"https://api.github.com/repos/{name}")
        if raw:
            j = json.loads(raw)
            snap.update(yildiz=j.get("stargazers_count", 0), fork=j.get("forks_count", 0))
        q = urllib.parse.urlencode({"q": f'"{name}" in:readme', "per_page": 5, "sort": "stars"})
        raw = log.get("GitHub", "https://api.github.com/search/repositories?" + q)
        if raw:
            j = json.loads(raw)
            snap["turev"] = int(j.get("total_count", 0))
            snap["turev_ornek"] = [r["html_url"] for r in j.get("items", []) if r.get("full_name") != name][:5]
    else:
        raw = log.get("Hugging Face", f"https://huggingface.co/api/models/{name}")
        if raw:
            j = json.loads(raw)
            snap.update(indirme=j.get("downloads", 0), begeni=j.get("likes", 0))
        raw = log.get(
            "Hugging Face",
            "https://huggingface.co/api/models?" + urllib.parse.urlencode({"search": name.split("/")[-1], "limit": 50}),
        )
        if raw:
            snap["turev"] = max(0, len(json.loads(raw)) - 1)
    raw = log.get(
        "HN",
        "https://hn.algolia.com/api/v1/search?"
        + urllib.parse.urlencode({"query": name.split("/")[-1], "tags": "story", "hitsPerPage": 10}),
    )
    if raw:
        hits = json.loads(raw).get("hits", [])
        snap["hn"] = [
            {
                "baslik": h.get("title", ""),
                "puan": h.get("points") or 0,
                "url": f"https://news.ycombinator.com/item?id={h['objectID']}",
            }
            for h in hits[:5]
        ]
    return snap


def verdict(snaps: list[dict[str, Any]]) -> str:
    if len(snaps) < 2:
        return "erken"
    first, last = snaps[0], snaps[-1]
    m = "yildiz" if "yildiz" in last else "indirme"
    a, b = float(first.get(m) or 0), float(last.get(m) or 0)
    grew = b - a >= max(10, 0.1 * a)
    derived = int(last.get("turev") or 0) >= 5
    return "tutuyor" if grew or derived else "durgun"


def run(fetch: collect.Fetch = paths.fetch, pause: bool = True, limit: int = 20) -> dict[str, Any]:
    d = load()
    log = collect.Log(fetch, pause)
    edge = (date.today() - timedelta(days=90)).isoformat()
    for key, item in list(d["izlenen"].items())[:limit]:
        if item.get("anlik") and item["anlik"][-1]["tarih"] == paths.today():
            continue
        item["anlik"] = [s for s in item.get("anlik", []) if s["tarih"] >= edge] + [_snapshot(key, log)]
        item["karar"] = verdict(item["anlik"])
    paths.write_json(_file(), d)
    return {"izlenen": len(d["izlenen"]), "bekleyen": log.gaps}


def view() -> list[dict[str, Any]]:
    out = []
    for key, item in load()["izlenen"].items():
        last = (item.get("anlik") or [{}])[-1]
        out.append(
            {
                "anahtar": key,
                "baslik": item["baslik"],
                "karar": item.get("karar", "erken"),
                "son": last,
                "gun": len(item.get("anlik") or []),
            }
        )
    return out


# ---------------------------------------------------------------- reactions (T5)
def classify(texts: list[str]) -> dict[str, Any]:
    r = paths.rules().get("reaction") or {}
    counts = {"talep": 0, "sikayet": 0, "ovgu": 0}
    words: Counter[str] = Counter()
    for t in texts:
        low = re.sub(r"<[^>]+>", " ", t or "").lower()
        hit = False
        for kind in counts:
            if any(p in low for p in r.get(kind, [])):
                counts[kind] += 1
                hit = kind in ("talep", "sikayet")
        if hit:
            words.update(w for w in re.findall(r"[a-z\u00e7\u011f\u0131\u00f6\u015f\u00fc]{4,}", low) if w not in STOP)
    return {**counts, "konular": [w for w, _ in words.most_common(6)], "yorum": len(texts)}


def hn_reactions(url: str, log: collect.Log) -> dict[str, Any] | None:
    raw = log.get(
        "HN",
        "https://hn.algolia.com/api/v1/search?"
        + urllib.parse.urlencode({"query": url, "restrictSearchableAttributes": "url", "tags": "story"}),
    )
    hits = json.loads(raw).get("hits", []) if raw else []
    if not hits:
        return None
    raw = log.get("HN", f"https://hn.algolia.com/api/v1/items/{hits[0]['objectID']}")
    if not raw:
        return None
    texts: list[str] = []

    def walk(node: dict[str, Any]) -> None:
        for c in node.get("children") or []:
            if c.get("text"):
                texts.append(c["text"])
            walk(c)

    walk(json.loads(raw))
    return {**classify(texts[:300]), "kaynak": f"https://news.ycombinator.com/item?id={hits[0]['objectID']}"}
