"""Dated archive + topic curve (owner-approved #269 item 1).

archive_days()      every scanned day with its counts (opens like a calendar)
open_day(day)       that day's cards, strongest first
curve(topic, days)  finds per day for a followed topic over 30/90 days and its direction (yukseliyor / dusuyor / duz):
                    the last 7 days against the 7 before them (x1.3 / x0.7), at least 3 finds to call it
"""

from __future__ import annotations

import glob
import json
import os
import re
from datetime import date, timedelta
from typing import Any

import paths
import topics


def _rows(path: str) -> list[dict[str, Any]]:
    try:
        with open(path, encoding="utf-8") as f:
            return [json.loads(s) for s in f if s.strip()]
    except (OSError, ValueError):
        return []


def archive_days(limit: int = 90) -> list[dict[str, Any]]:
    out = []
    for p in sorted(glob.glob(paths.kok("arsiv", "20??-??-??.jsonl")), reverse=True)[:limit]:
        day = os.path.basename(p)[:10]
        rows = [r for r in _rows(p) if not r.get("elendi")]
        report = day + ".md" if os.path.exists(paths.rapor(day + ".md")) else ""
        out.append(
            {
                "tarih": day,
                "bulgu": len(rows),
                "guclu": sum(1 for r in rows if (r.get("puan") or 0) >= 7),
                "rapor": report,
            }
        )
    return out


def open_day(day: str) -> list[dict[str, Any]]:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day or ""):
        raise ValueError(paths.msg("e_value_empty"))
    rows = {r["id"]: r for r in _rows(paths.kok("arsiv", day + ".jsonl")) if not r.get("elendi")}
    keep = ("id", "baslik", "url", "kaynak", "puan", "aralik", "ilk_kaynak", "ivme", "kacirilan")
    return [{k: r.get(k) for k in keep} for r in sorted(rows.values(), key=lambda r: -(r.get("puan") or 0))]


def curve(topic_id: str, days: int = 30, today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    state = topics.load()
    k = next((x for x in state["konular"] if x["id"] == topic_id), None)
    if k is None:
        raise KeyError(topic_id)
    probe = {"konular": [{**k, "durum": "iptal"}], "kaynak_durum": {}}
    counts = {(today - timedelta(days=i)).isoformat(): 0 for i in range(days)}
    for day in counts:
        seen = set()
        for r in _rows(paths.kok("arsiv", day + ".jsonl")):
            if (
                r["id"] not in seen
                and not r.get("elendi")
                and topics.blocked(r.get("baslik", ""), r.get("metin", ""), v=probe)
            ):
                seen.add(r["id"])
        counts[day] = len(seen)
    series = [[d, counts[d]] for d in sorted(counts)]
    last7 = sum(n for _, n in series[-7:])
    prev7 = sum(n for _, n in series[-14:-7])
    if last7 + prev7 < 3:
        way = "az"
    elif last7 >= 1.3 * max(prev7, 1):
        way = "yukseliyor"
    elif last7 <= 0.7 * prev7:
        way = "dusuyor"
    else:
        way = "duz"
    return {"konu": k["ad"], "gun": days, "seri": series, "son7": last7, "onceki7": prev7, "yon": way}
