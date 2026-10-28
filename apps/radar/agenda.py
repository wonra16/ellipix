"""Agenda strip: what people search and read right now (Google Trends daily RSS TR/US + Google News TR, top,
technology and entertainment). Read-only RSS, no key. The person's field (their Radar interests, own search words and
active topics) decides what is "fit"; with no field yet everything is shown except plain noise (politics, court,
sport, betting, accidents, prices). What does not fit goes to a folded "filtered out" box with the reason (never
deleted). Closed topics never enter. The field is the person's, never ours: no fixed topic list (yazi turu, 24 Oct).

    RADAR_KOK=<data>/radar python -I agenda.py        writes <kok>/durum/gundem.json
"""

from __future__ import annotations

import os
import re
import sys
import xml.etree.ElementTree as ET  # noqa: S405 - size-capped RSS
from typing import Any

if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import paths  # noqa: E402
import scale  # noqa: E402
import topics  # noqa: E402

HT = "{https://trends.google.com/trending/rss}"


def trends(geo: str, fetch: Any) -> list[dict[str, Any]]:
    out = []
    for it in ET.fromstring(fetch(f"https://trends.google.com/trending/rss?geo={geo}")).iter("item"):  # noqa: S314
        news = [
            {
                "baslik": (n.findtext(HT + "news_item_title") or "").strip(),
                "link": (n.findtext(HT + "news_item_url") or "").strip(),
                "kaynak": (n.findtext(HT + "news_item_source") or "").strip(),
            }
            for n in it.findall(HT + "news_item")
        ][:3]
        out.append(
            {
                "tur": f"Arama trendi {geo}",
                "baslik": (it.findtext("title") or "").strip(),
                "trafik": (it.findtext(HT + "approx_traffic") or "").strip(),
                "tarih": it.findtext("pubDate") or "",
                "link": (news[0]["link"] if news else "") or f"https://trends.google.com/trending?geo={geo}",
                "haberler": news,
            }
        )
    return out[:20]


def headlines(fetch: Any, section: str = "", kind: str = "Haber TR") -> list[dict[str, Any]]:
    u = (
        f"https://news.google.com/rss/headlines/section/topic/{section}?hl=tr&gl=TR&ceid=TR:tr"
        if section
        else "https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr"
    )
    out = []
    for it in ET.fromstring(fetch(u)).iter("item"):  # noqa: S314
        title, link = (it.findtext("title") or "").strip(), (it.findtext("link") or "").strip()
        out.append(
            {
                "tur": kind,
                "baslik": re.sub(r"\s+-\s+[^-]+$", "", title),
                "trafik": "",
                "tarih": it.findtext("pubDate") or "",
                "link": link,
                "haberler": [{"baslik": title, "link": link, "kaynak": (it.findtext("source") or "").strip()}],
            }
        )
    return out[:20]


def sieve(x: dict[str, Any], words: list[str] | None = None) -> tuple[bool, str]:
    """(fit, reason): a word of the person's field (at a word start) lets it in; else noise is named; else, when the
    person has a field, it is outside it. With no field the agenda stays wide (the audience is never narrowed)."""
    r = paths.rules()
    text = (x.get("baslik", "") + " " + " ".join(h.get("baslik", "") for h in x.get("haberler", []))).lower()
    if any(re.search(r"(?<!\w)" + re.escape(w), text) for w in words or []):
        return True, ""
    for name, rx in r.get("agenda_out", []):
        if re.search(rx, text):
            return False, name
    return (False, "alan_disi") if words else (True, "")


def refresh(fetch: Any = paths.fetch) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    errors: list[str] = []
    for name, fn in (
        ("TR", lambda: trends("TR", fetch)),
        ("US", lambda: trends("US", fetch)),
        ("haber", lambda: headlines(fetch)),
        ("teknoloji", lambda: headlines(fetch, "TECHNOLOGY", "Teknoloji TR")),
        ("eglence", lambda: headlines(fetch, "ENTERTAINMENT", "E\u011flence TR")),
    ):
        try:
            items += fn()
        except paths.Blocked as e:
            errors.append(f"{name}: {e}")
        except (OSError, ValueError, ET.ParseError) as e:
            errors.append(f"{name}: {type(e).__name__}")
    v = topics.load()
    items = [x for x in items if not topics.blocked(x["baslik"], " ".join(h["baslik"] for h in x["haberler"]), v=v)]
    prof = paths.read_json(paths.kok("profil.json"), {})
    words = scale.profile_words(prof, v)
    for x in items:
        x["uygun"], x["elek"] = sieve(x, words)
    alan = {"ilgi": list(prof.get("ilgi") or []), "kelime": [str(w) for w in prof.get("arama_terimleri") or []]}
    out = {"tarih": paths.now(), "liste": items, "hata": errors, "alan": alan}
    paths.write_json(paths.kok("durum", "gundem.json"), out)
    return out


if __name__ == "__main__":
    refresh()
