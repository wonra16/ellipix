"""AI competitions calendar (owner-approved #269 item 3). Public sources only:
- ML Contests open data (github.com/mlcontests: Kaggle, Hugging Face, Zindi, AIcrowd, DrivenData ... in one JSON)
- Devpost public hackathon list (JSON the site itself serves)
lablab.ai has no feed; its page can be read in the person's own session (TARAMA-MUTABAKAT C).
Open competitions closing within 7 days that touch the person's interests go to Today as a suggestion card
(veri/oneriler.json, existing component), at most 3 open at a time, one per competition.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timedelta
from typing import Any

import ceviri
import collect
import paths

MLCONTESTS = "https://raw.githubusercontent.com/mlcontests/mlcontests.github.io/master/competitions.json"
DEVPOST = "https://devpost.com/api/hackathons?status[]=upcoming&status[]=open&search=AI&order_by=deadline"
AI = re.compile(
    r"\b(ai|ml|llm|agent|agents|machine learning|deep learning|vision|nlp|genai|generative|model|data science)\b", re.I
)


def _day(s: str) -> str:
    s = (s or "").strip()
    for fmt in ("%d %b %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return ""


def _devpost_deadline(period: str) -> str:
    """'Oct 18 - 21, 2026' / 'Oct 18 - Nov 02, 2026' -> the end day."""
    m = re.match(r"([A-Z][a-z]{2}) (\d{1,2}) - (?:([A-Z][a-z]{2}) )?(\d{1,2}), (\d{4})", period or "")
    if not m:
        return ""
    return _day(f"{m.group(4)} {m.group(3) or m.group(1)} {m.group(5)}")


def collect_all(log: collect.Log, today: date | None = None) -> list[dict[str, Any]]:
    today = today or date.today()
    out: dict[str, dict[str, Any]] = {}
    raw = log.get("ML Contests", MLCONTESTS)
    for c in json.loads(raw).get("data", []) if raw else []:
        end = _day(str(c.get("deadline") or c.get("registration-deadline") or ""))
        if end and end >= today.isoformat():
            out[c["url"]] = {
                "ad": c.get("name", ""),
                "url": c.get("url", ""),
                "son_gun": end,
                "odul": c.get("prize") or "",
                "platform": c.get("platform") or "",
                "etiketler": c.get("tags") or [],
                "kaynak": "ML Contests",
            }
    raw = log.get("Devpost", DEVPOST)
    for h in json.loads(raw).get("hackathons", []) if raw else []:
        end = _devpost_deadline(str(h.get("submission_period_dates", "")))
        themes = [t.get("name", "") for t in h.get("themes") or []]
        if end and end >= today.isoformat() and AI.search(" ".join(themes) + " " + str(h.get("title", ""))):
            prize = re.sub(r"<[^>]+>", "", str(h.get("prize_amount") or ""))
            out[h["url"]] = {
                "ad": h.get("title", ""),
                "url": h.get("url", ""),
                "son_gun": end,
                "odul": prize,
                "platform": "Devpost",
                "etiketler": themes,
                "kaynak": "Devpost",
            }
    rows = sorted(out.values(), key=lambda x: x["son_gun"])
    paths.write_json(paths.kok("durum", "yarismalar.json"), {"tarih": paths.now(), "liste": rows, "bekleyen": log.gaps})
    return rows


def to_today(rows: list[dict[str, Any]], interests: list[str], today: date | None = None, lang: str = "tr") -> int:
    """Closing-soon competitions that touch the person's interests become one suggestion each in Today."""
    today = today or date.today()
    soon = (today + timedelta(days=7)).isoformat()
    words = [w.lower() for w in interests]
    sug = paths.read_json(paths.veri("oneriler.json"), [])
    have = {o.get("yarisma") for o in sug}
    open_now = sum(1 for o in sug if o.get("yarisma") and o.get("durum") == "bekliyor")
    added = 0
    # hata avi O7: "touches your interests" only when there are interests; a last day of today or tomorrow leaves no
    # time to take part, and a $0 prize is not worth a card on Today
    first = (today + timedelta(days=2)).isoformat()
    for c in rows:
        text = (c["ad"] + " " + " ".join(c["etiketler"])).lower()
        if not first <= c["son_gun"] <= soon or c["url"] in have or open_now + added >= 3:
            continue
        if not words or not any(w in text for w in words) or re.fullmatch(r"\D*0+([.,]0+)?\D*", c["odul"] or ""):
            continue
        sug.append(
            {
                "id": "o-yarisma-" + hashlib.sha1(c["url"].encode()).hexdigest()[:10],  # noqa: S324 - an id
                "tarih": today.isoformat(),
                "durum": "bekliyor",
                "tur": paths.msg("c_kind", lang),
                "baslik": paths.msg("c_title", lang, ad=c["ad"][:90], gun=c["son_gun"]),
                "ne_yapacagiz": paths.msg("c_what", lang, platform=c["platform"], odul=c["odul"] or "-"),
                "neden": paths.msg("c_why", lang),
                "maliyet": "0 TL",
                "sure": paths.msg("c_time", lang, gun=c["son_gun"]),
                "link": c["url"],
                "yarisma": c["url"],
                "kaynak": "radar",
                # #367: both languages at creation; the screen picks its own (the fields above stay)
                "dil": lang if lang in ceviri.DILLER else "tr",
                "metin": {
                    d: {
                        "tur": paths.msg("c_kind", d),
                        "baslik": paths.msg("c_title", d, ad=c["ad"][:90], gun=c["son_gun"]),
                        "ne_yapacagiz": paths.msg("c_what", d, platform=c["platform"], odul=c["odul"] or "-"),
                        "neden": paths.msg("c_why", d),
                        "sure": paths.msg("c_time", d, gun=c["son_gun"]),
                    }
                    for d in ceviri.DILLER
                },
            }
        )
        added += 1
    if added:
        paths.write_json(paths.veri("oneriler.json"), sug)
    return added
