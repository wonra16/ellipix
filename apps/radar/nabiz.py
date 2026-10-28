"""Pulse: re-measure each find at 6, 24 and 48 hours, and two attention labels (RADAR-ESIK-ANALIZI-24EKI section 7).

    RADAR_KOK=<data>/radar python -I nabiz.py        the checkpoints that are due now (the desk starts it hourly)

track(cards): every find with a count we can read again (GitHub stars, Hugging Face likes, HN points) is written to
<kok>/durum/nabiz.json with its first count and time. remeasure(): at 6, 24 and 48 hours after it was first seen
the count is read again; velocity = gained per hour since the previous point, acceleration = change of velocity per
hour. A finished row (48 h done, or 72 h old) moves to nabiz-izi.jsonl, the history the threshold analysis is run
again on once 30 days of data exist.

labels(cards): the analysis found no reliable "will grow" threshold in 13 days of data, only two attention signs:
  parliyor     a cluster seen in >= 3 independent sources within 48 hours, one of them with a count >= 100
  kisa_omurlu  a version-numbered single-event name arriving as a burst (>= 3 finds of one cluster)
They change no score and no order. They are shown only for the pulse ("what is new") scan and only until 30 days of
data exist; after that the analysis is due again with real velocity (#388: not every search's default).
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
from datetime import date
from typing import Any

if os.path.dirname(os.path.abspath(__file__)) not in sys.path:  # python -I does not add the script folder
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import collect  # noqa: E402
import paths  # noqa: E402
import provenance  # noqa: E402

CHECKPOINTS = (6, 24, 48)
KEEP_H = 72
PULSE = ("", "N1")  # neutral nightly scan and the trend intent
DATA_DAYS = 30
VERSIONED = re.compile(r"\b[a-z][a-z0-9]*(?:[-_ ]?[a-z0-9]+)*[-_ ]?v?\d+(?:\.\d+)+[a-z0-9-]*\b", re.I)
HN_ITEM = re.compile(r"news\.ycombinator\.com/item\?id=(\d+)")
HF_MODEL = re.compile(r"huggingface\.co/([\w.-]+/[\w.-]+)$")


def _file() -> str:
    return paths.kok("durum", "nabiz.json")


def _ref(card: dict[str, Any]) -> tuple[str, str]:
    """(kind, reference) for a count we can read again, or ("", "")."""
    url = str(card.get("url", ""))
    e = provenance.entities(url, str(card.get("birincil_url", "")))
    if e["github"]:
        return "github", e["github"][0]
    m = HF_MODEL.search(url.rstrip("/"))
    if m and str(card.get("kaynak", "")).startswith("Hugging"):
        return "hf", m.group(1)
    m = HN_ITEM.search(url)
    if m:
        return "hn_item", m.group(1)
    if str(card.get("kaynak", "")).startswith("HN") and url:
        return "hn_url", url
    # shortcut: Reddit, news and RSS finds have no count we can re-read without a login, so they are not re-measured
    # (only their first count is kept), upgrade when the own-session reader can return a score (25 Oct 2026)
    return "", ""


def track(cards: list[dict[str, Any]], now: float | None = None) -> int:
    now = now or time.time()
    rows = paths.read_json(_file(), {})
    n = 0
    for c in cards:
        kind, ref = _ref(c)
        if not kind or c.get("elendi") or c["id"] in rows:
            continue
        rows[c["id"]] = {"tur": kind, "ref": ref, "baslik": str(c.get("baslik", ""))[:120], "t0": now,
                         "ilk": float(c.get("etki") or 0), "olcum": []}  # fmt: skip
        n += 1
    paths.write_json(_file(), rows)
    return n


def count(kind: str, ref: str, log: collect.Log) -> float | None:
    if kind == "github":
        raw = log.get("GitHub", "https://api.github.com/repos/" + urllib.parse.quote(ref))
        return float(json.loads(raw).get("stargazers_count") or 0) if raw else None
    if kind == "hf":
        raw = log.get("Hugging Face", "https://huggingface.co/api/models/" + urllib.parse.quote(ref))
        return float(json.loads(raw).get("likes") or 0) if raw else None
    if kind == "hn_item":
        raw = log.get("HN", f"https://hn.algolia.com/api/v1/items/{ref}")
        return float(json.loads(raw).get("points") or 0) if raw else None
    if kind == "hn_url":
        q = urllib.parse.urlencode({"query": ref, "restrictSearchableAttributes": "url", "tags": "story"})
        raw = log.get("HN", "https://hn.algolia.com/api/v1/search?" + q)
        hits = json.loads(raw).get("hits", []) if raw else []
        return float(max((h.get("points") or 0) for h in hits)) if hits else None
    return None


def step(row: dict[str, Any], hour: int, value: float, now: float) -> dict[str, Any]:
    """One checkpoint: velocity since the previous point (per hour), acceleration since the previous velocity."""
    prev = row["olcum"][-1] if row["olcum"] else {"saat": 0, "zaman": row["t0"], "deger": row["ilk"], "hiz": None}
    hours = max((now - prev["zaman"]) / 3600, 0.01)
    hiz = round((value - prev["deger"]) / hours, 2)
    ivme = round((hiz - prev["hiz"]) / hours, 3) if prev.get("hiz") is not None else None
    return {"saat": hour, "zaman": now, "deger": value, "hiz": hiz, "ivme": ivme}


def remeasure(fetch: collect.Fetch = paths.fetch, now: float | None = None, pause: bool = True) -> int:
    """Reads the counts whose checkpoint is due; returns how many were measured."""
    now = now or time.time()
    rows = paths.read_json(_file(), {})
    log = collect.Log(fetch, pause)
    done, n = [], 0
    for cid, row in rows.items():
        age_h = (now - row["t0"]) / 3600
        have = {o["saat"] for o in row["olcum"]}
        due = [h for h in CHECKPOINTS if h <= age_h and h not in have]
        if due:
            value = count(row["tur"], row["ref"], log)
            if value is not None:
                row["olcum"].append(step(row, due[-1], value, now))  # a late run measures once, at the latest mark
                n += 1
        if age_h >= KEEP_H or {o["saat"] for o in row["olcum"]} >= {CHECKPOINTS[-1]}:
            done.append(cid)
    if done:
        paths.append_jsonl(paths.kok("durum", "nabiz-izi.jsonl"), [{"id": i, **rows[i]} for i in done])
    paths.write_json(_file(), {k: v for k, v in rows.items() if k not in done})
    return n


def due(now: float | None = None) -> bool:
    now = now or time.time()
    for row in paths.read_json(_file(), {}).values():
        have = {o["saat"] for o in row["olcum"]}
        if any(h <= (now - row["t0"]) / 3600 and h not in have for h in CHECKPOINTS):
            return True
    return False


def last(card_id: str, rows: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """The newest checkpoint of a find (for the card): {saat, deger, hiz, ivme}, or None."""
    row = (rows if rows is not None else paths.read_json(_file(), {})).get(card_id)
    if not row or not row["olcum"]:
        return None
    return {k: row["olcum"][-1][k] for k in ("saat", "deger", "hiz", "ivme")}


def data_days(today: date | None = None) -> int:
    """Days since the first find we kept (the first ilk-gorulme file's first line)."""
    today = today or date.today()
    files = sorted(f for f in os.listdir(paths.kok("durum")) if f.startswith("ilk-gorulme-")) if os.path.isdir(
        paths.kok("durum")) else []  # fmt: skip
    for f in files:
        with open(paths.kok("durum", f), encoding="utf-8") as h:
            line = h.readline()
        try:
            return (today - date.fromisoformat(json.loads(line)["zaman"][:10])).days
        except (ValueError, KeyError, json.JSONDecodeError):
            continue
    return 0


def _source(c: dict[str, Any]) -> str:
    return str(c.get("kaynak", "")).split(":")[0].split(" [")[0].strip().lower()


def labels(cards: list[dict[str, Any]], niyet: str = "", today: date | None = None) -> bool:
    """Puts "nabiz" on cards (parliyor / kisa_omurlu); returns False when labels are off (not a pulse scan, or 30
    days of data exist and the analysis is due again)."""
    if niyet not in PULSE or data_days(today) >= DATA_DAYS:
        return False
    groups: dict[Any, list[dict[str, Any]]] = {}
    for c in cards:
        if not c.get("elendi"):
            groups.setdefault(c.get("kume", c["id"]), []).append(c)
    for group in groups.values():
        sources = {_source(c) for c in group}
        loud = max(float(c.get("etki") or 0) for c in group) >= 100
        burst = len(group) >= 3 and any(VERSIONED.search(str(c.get("baslik", ""))) for c in group)
        tag = "kisa_omurlu" if burst else "parliyor" if len(sources) >= 3 and loud else ""
        for c in group:
            if tag:
                c["nabiz"] = tag
    return True


if __name__ == "__main__":
    sys.stdout.write(f"{remeasure()}\n")
