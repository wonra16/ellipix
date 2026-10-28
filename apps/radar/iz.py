"""Trail finder ("Iz surucu", ARASTIRMA-402 section C.3, defter #402/3 and #44): for a topic, who said it first
and when, a timeline, and an archive copy as proof.

    python apps/radar/iz.py "gaussian splatting"     # the delivery as JSON (utf-8 on stdout)

Sources are the keyless machine endpoints only: HN Algolia (stories and comments), GitHub (repositories), arXiv
(preprints, the first version's submission day), OpenAlex (articles, preprints, chapters of every field, CC0 data;
datasets left out, their date is often the day they describe), Wayback CDX (the first capture). A paper's date is
the day it was submitted or published, so a title holding the exact phrase is a trustworthy first mention; a phrase
only in the abstract, in the title of a revised arXiv paper (the title shown is the latest version's) or with a
year-only date is a hint. Each is asked through collect.Log, the access-network rule of this package: a refusal is
written down with its path and never retried around, and the person's own session is named as the next path for
the places with no free door (X, Reddit). No model, no money; the query goes only to those five sites.

A mention is the EXACT phrase (case, punctuation and dashes ignored), never the words one by one: "model context
protocol" is not "...protocol for use in your routing and model context". A 3+ word topic's acronym ("MCP") is
looked up too, but it may mean something else, so it only fills the timeline after the first phrase mention and is
never the first source. A repository's created_at is when the repository was opened, not when the topic appeared,
and its description is today's: a repo whose NAME holds the phrase is a lower-grade candidate ("opened then; the
name may be later"), one that has it only in the description never is. The trustworthy dates are HN's.

Three different "firsts" are kept apart (section C.1 method note): ilk_gorulen = the oldest record we found,
ilk_arsiv = the archive's first copy of it; the real origin may be older, so "no older record found" is said as
such, never as "this is the first source". The output is a delivery (rota_shared delivery.schema.json): hazir /
yok / erisilemedi.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.parse
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import collect  # noqa: E402
import paths  # noqa: E402
import scale  # noqa: E402
import teslim  # noqa: E402
from rota_shared import delivery, writing  # noqa: E402

ROUNDS = 3  # each source is asked again for anything older than its oldest hit, at most this many times
DOT = " " + chr(0xB7) + " "  # the screen's separator, kept out of the ASCII-only source
TIMELINE = 7  # rows shown; the rest stay in "zaman_cizelgesi"
STEPS = ("HN", "GitHub", "arXiv", "OpenAlex", "Wayback")
FIRST_OK = ("ifade", "ad")  # what may be the first source: an exact phrase on HN, the phrase in a repo's name
TAG = re.compile(r"<[^>]+>")


def _norm(text: str) -> str:
    """Folded words only: "Model-Context_Protocol (MCP)" -> "model context protocol mcp"."""
    return " ".join(re.sub(r"[\W_]+", " ", scale.fold(text)).split())


def phrase(topic: str) -> str:
    return _norm(collect.plain(topic))


def acronym(topic: str) -> str:
    """The initials of a 3+ word topic ("model context protocol" -> "MCP"); "" for shorter ones."""
    words = phrase(topic).split()
    return "".join(w[0] for w in words).upper() if len(words) >= 3 else ""


def has_phrase(text: str, ph: str) -> bool:
    return bool(ph) and scale.matches(ph, _norm(text))  # a suffix on the last word still counts ("protocols")


def has_acronym(text: str, ac: str) -> bool:
    return bool(ac) and bool(re.search(rf"(?<![A-Za-z0-9]){ac}s?(?![A-Za-z0-9])", text))  # written in capitals


def _day(ts: str | int) -> str:
    if isinstance(ts, int):
        return datetime.fromtimestamp(ts, UTC).date().isoformat()
    return str(ts)[:10]


def _hn_row(h: dict[str, Any], how: str) -> dict[str, Any]:
    item = f"https://news.ycombinator.com/item?id={h['objectID']}"
    comment = html.unescape(TAG.sub(" ", str(h.get("comment_text") or "")))
    title = str(h.get("title") or "") or f"{h.get('story_title') or ''}: {' '.join(comment.split())[:140]}"
    return {
        "kaynak": "HN",
        "tarih": _day(int(h.get("created_at_i") or 0)),
        "baslik": title[:200],
        "url": h.get("url") or item,
        "tartisma": item,
        "yazan": str(h.get("author") or ""),
        "eslesme": how,
    }


def _hn_text(h: dict[str, Any]) -> str:
    return html.unescape(f"{h.get('title') or ''} {TAG.sub(' ', str(h.get('comment_text') or ''))}")


def hn(topic: str, log: collect.Log) -> list[dict[str, Any]]:
    """Stories and comments holding the exact phrase, the oldest first: phrase search, then "older than the oldest
    so far" until nothing older comes back (Algolia sorts by relevance or newest, never oldest). Then one search
    for the acronym (stories only), kept apart as "kisaltma"."""
    ph, ac = phrase(topic), acronym(topic)
    rows: dict[str, dict[str, Any]] = {}
    before = 0
    for _ in range(ROUNDS):
        params: dict[str, Any] = {"query": f'"{ph}"', "advancedSyntax": "true", "tags": "(story,comment)"}
        params["hitsPerPage"] = 50
        if before:
            params["numericFilters"] = f"created_at_i<{before}"
        raw = log.get("HN", "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(params))
        hits = [h for h in (json.loads(raw).get("hits", []) if raw else []) if has_phrase(_hn_text(h), ph)]
        if not hits:
            break
        for h in hits:
            rows[h["objectID"]] = _hn_row(h, "ifade")
        oldest = min(int(h.get("created_at_i") or 0) for h in hits)
        if before and oldest >= before:
            break
        before = oldest
    if ac:
        q = urllib.parse.urlencode({"query": ac, "tags": "story", "hitsPerPage": 50})
        raw = log.get("HN", "https://hn.algolia.com/api/v1/search?" + q)
        for h in json.loads(raw).get("hits", []) if raw else []:
            if h["objectID"] not in rows and has_acronym(str(h.get("title") or ""), ac):
                rows[h["objectID"]] = _hn_row(h, "kisaltma")
    return sorted(rows.values(), key=lambda r: r["tarih"])


def github(topic: str, log: collect.Log) -> list[dict[str, Any]]:
    """Repositories holding the exact phrase: "ad" when the name holds it (walked back with created:<), "aciklama"
    when only today's description does (listed, never the first source)."""
    ph = phrase(topic)
    rows: dict[str, dict[str, Any]] = {}
    before = ""
    for i in range(ROUNDS):
        if i:
            log.sleep(7)  # anonymous search: 10 requests a minute
        q = f'"{ph}" in:name,description' + (f" created:<{before}" if before else "")
        raw = log.get("GitHub", "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": q}))
        named = []
        for r in json.loads(raw).get("items", []) if raw else []:
            name = str(r.get("full_name") or "").split("/")[-1]
            desc = str(r.get("description") or "")
            how = "ad" if has_phrase(name, ph) else "aciklama" if has_phrase(desc, ph) else ""
            if not how:
                continue
            rows[r["full_name"]] = {
                "kaynak": "GitHub",
                "tarih": _day(str(r.get("created_at") or "")),
                "baslik": f"{r['full_name']}: {r.get('description') or ''}"[:200],
                "url": r["html_url"],
                "yazan": str((r.get("owner") or {}).get("login") or ""),
                "eslesme": how,
            }
            if how == "ad":
                named.append(rows[r["full_name"]]["tarih"])
        if not named or min(named) == before:
            break  # only a repo NAMED after the topic is worth walking back for
        before = min(named)
    return sorted(rows.values(), key=lambda r: r["tarih"])


def _paper(src: str, title: str, url: str, day: str, who: str, summary: str, ph: str) -> dict[str, Any] | None:
    how = "ifade" if has_phrase(title, ph) else "aciklama" if has_phrase(summary, ph) else ""
    if not how or not day:
        return None
    return {"kaynak": src, "tarih": day, "baslik": collect.clean(title, 200), "url": url, "yazan": who, "eslesme": how}


def arxiv(topic: str, log: collect.Log) -> list[dict[str, Any]]:
    """Preprints holding the exact phrase in the title or abstract, the oldest submission first (one request)."""
    ph = phrase(topic)
    q = urllib.parse.urlencode(
        {
            "search_query": f'ti:"{ph}" OR abs:"{ph}"',
            "sortBy": "submittedDate",
            "sortOrder": "ascending",
            "max_results": 25,
        }
    )
    raw = log.get("arXiv", "https://export.arxiv.org/api/query?" + q)
    if not raw:
        return []
    entries = raw.decode("utf-8", "replace").split("<entry>")[1:]  # the Atom entries, in feed order
    rows = []
    for (title, link, summary, day), e in zip(collect.feed_items(raw), entries, strict=False):
        who = re.search(r"<name>([^<]{1,80})</name>", e)
        r = _paper("arXiv", title, link, day, who.group(1) if who else "", summary, ph)
        if r and r["eslesme"] == "ifade" and not re.search(r"v1$", link):
            r["eslesme"] = "aciklama"  # a revised paper shows today's title: like a repo description, a hint only
        if r:
            rows.append(r)
    return rows


def openalex(topic: str, log: collect.Log) -> list[dict[str, Any]]:
    """Published works whose title holds the exact phrase, the oldest publication first (one request)."""
    ph = phrase(topic)
    # only works with a real publication day: a dataset's "publication_date" is often the day it describes
    kinds = "type:article|preprint|review|book-chapter|dissertation"
    params = {"filter": f'title.search:"{ph}",{kinds}', "sort": "publication_date:asc", "per-page": 25}
    raw = log.get("OpenAlex", "https://api.openalex.org/works?" + urllib.parse.urlencode(params))
    rows = []
    for w in json.loads(raw).get("results", []) if raw else []:
        url = (w.get("primary_location") or {}).get("landing_page_url") or w.get("doi") or w.get("id") or ""
        who = ((w.get("authorships") or [{}])[0].get("author") or {}).get("display_name") or ""
        r = _paper("OpenAlex", str(w.get("display_name") or ""), url, str(w.get("publication_date") or "")[:10],
                   who, "", ph)  # fmt: skip
        if r and r["tarih"].endswith("-01-01"):
            r["eslesme"] = "aciklama"  # a year-only date is stored as 1 January: not a day we can stand on
        if r:
            rows.append(r)
    return rows


def archive(url: str, log: collect.Log) -> dict[str, str]:
    """The Wayback Machine's first copy of a page: {tarih, url}, or {kaydet} = the link the person can press to
    have it archived now (we never submit it ourselves: saving writes to a third party)."""
    q = urllib.parse.urlencode({"url": url, "output": "json", "limit": "1", "fl": "timestamp,original"})
    raw = log.get("Wayback", "https://web.archive.org/cdx/search/cdx?" + q)
    rows = json.loads(raw) if raw else []
    if len(rows) >= 2 and rows[1]:
        t = str(rows[1][0])
        return {"tarih": f"{t[:4]}-{t[4:6]}-{t[6:8]}", "url": f"https://web.archive.org/web/{t}/{rows[1][1]}"}
    return {"kaydet": "https://web.archive.org/save/" + url} if raw is not None else {}


def _grade(row: dict[str, Any]) -> str:
    """A-D: a story linking a real page is C, a discussion or comment page D; a repo named after the topic C (its
    date is the repo's), one that has it only in today's description D, an acronym hit D. One record never earns
    A or B here: a date on one page is not two independent primary origins."""
    if row["eslesme"] in ("aciklama", "kisaltma"):
        return "D"
    if row["kaynak"] == "GitHub":
        return "C"
    return "D" if scale.is_signal(row["url"]) else "C"


def trace(
    topic: str,
    fetch: collect.Fetch = paths.fetch,
    lang: str = "tr",
    pause: bool = True,
    progress: Callable[[int, int, str], None] | None = None,
) -> dict[str, Any]:
    """{teslim, ilk_gorulen, ilk_arsiv, zaman_cizelgesi, bulunamadi, sonraki_yol, sorun, yazi} for one topic.
    progress(step, total, source) is called before each source (the background job's progress line)."""
    topic = topic.strip()[:300]
    if not phrase(topic):
        raise ValueError(paths.msg("e_value_empty", lang))
    log = collect.Log(fetch, pause)
    say = progress or (lambda *_: None)
    say(1, len(STEPS), STEPS[0])
    found = hn(topic, log)
    say(2, len(STEPS), STEPS[1])
    found += github(topic, log)
    say(3, len(STEPS), STEPS[2])
    found += arxiv(topic, log)
    say(4, len(STEPS), STEPS[3])
    found += openalex(topic, log)
    cand = sorted((r for r in found if r["eslesme"] in FIRST_OK), key=lambda r: (r["tarih"] or "9999", r["kaynak"]))
    first = cand[0] if cand else {}
    # an acronym may mean something else and a description is today's: both fill the timeline only from the first
    # trustworthy mention on, so an old repo whose description gained the phrase later never sits above it (with no
    # trustworthy mention at all they stay, said to be hints only)
    rows = sorted(
        (r for r in found if not first or r["eslesme"] in FIRST_OK or r["tarih"] >= first["tarih"]),
        key=lambda r: (r["tarih"] or "9999", r["kaynak"]),
    )
    say(5, len(STEPS), STEPS[4])
    arsiv = archive(first["url"], log) if first else {}
    items = []
    for r in rows[:TIMELINE]:
        top = r is first
        src = [{"url": r["url"], "tarih": r["tarih"]}] if r["tarih"] else [{"url": r["url"]}]
        if r.get("tartisma") and r["tartisma"] != r["url"]:
            src.append({"url": r["tartisma"]})
        if top and arsiv.get("url"):
            src.append({"url": arsiv["url"], "tarih": arsiv["tarih"]})
        why = {"ifade": "iz_neden", "ad": "iz_neden_ad"}.get(r["eslesme"], "iz_neden_" + r["eslesme"])
        items.append(
            {
                "bulgu": f"{r['tarih'] or '?'}{DOT}{r['kaynak']}: {r['baslik']}",
                "guven": {"not": _grade(r), "bagimsiz_kaynak": 1},
                "sana_ne_demek": paths.msg("iz_ne_ilk" if top else "iz_ne", lang),
                "neden": paths.msg(why, lang, kaynak=r["kaynak"], yazan=r["yazan"] or "?", kisaltma=acronym(topic)),
                "yenilik": paths.msg(
                    "iz_arsiv" if top and arsiv.get("url") else "iz_arsiv_yok", lang, tarih=arsiv.get("tarih", "")
                ),  # fmt: skip
                "as_of": r["tarih"],
                "kaynaklar": src,
            }
        )
    tried = [*log.gaps, *log.retry, *log.errors]
    if first:
        durum = "hazir"
        who = {"kaynak": first["kaynak"], "tarih": first["tarih"] or "?", "yazan": first["yazan"] or "?"}
        # shortcut: an OpenAlex date is the publisher's (an issue date can be earlier than the online day); it is said
        # in the verdict, not corrected, upgrade by checking the DOI's Crossref "published-online" date (25 Oct 2026)
        kind = {"GitHub": "iz_karar_depo", "OpenAlex": "iz_karar_yayin"}.get(first["kaynak"], "iz_karar")
        karar = paths.msg(kind, lang, **who)
    elif items:
        durum, karar = "hazir", paths.msg("iz_karar_ipucu", lang)
    elif tried and not log.ok:
        durum, karar = "erisilemedi", paths.msg("t_erisilemedi", lang)
    else:
        durum, karar = "yok", paths.msg("iz_yok", lang)
    out: dict[str, Any] = {
        "sozlesme": {**teslim.contract({}, {"bicim": "liste"}, True, lang), "karar": karar},
        "durum": durum,
        "eylemli": False,
        "maddeler": items,
    }
    if tried:
        out["tried_paths"] = [str(t)[:200] for t in tried][:10]
    q = urllib.parse.quote(topic)
    nxt = [
        paths.msg(
            "iz_yol_oturum",
            lang,
            x=f"https://x.com/search?q={q}&f=live",
            reddit=f"https://www.reddit.com/search/?q={q}&sort=new",
        )
    ]
    if arsiv.get("kaydet"):
        nxt.append(paths.msg("iz_yol_kaydet", lang, url=arsiv["kaydet"]))
    texts = [karar] + [str(i[k]) for i in items for k in teslim.OWN_TEXT if k in i]
    found_w = [f for t in texts for f in writing.check(t, lang)["findings"]]
    return {
        "teslim": out,
        "ilk_gorulen": first,
        "ilk_arsiv": arsiv,
        "zaman_cizelgesi": rows,
        "bulunamadi": paths.msg("iz_bulunamadi", lang) if first else "",
        "sonraki_yol": nxt,
        "sorun": delivery.validate(out),
        "yazi": {"gecti": not found_w, "bulgu": [f"{f['rule']}: {f['text'][:60]}" for f in found_w][:10]},
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]  # a Windows console is cp1254 otherwise
    out = trace(" ".join(sys.argv[1:]), lang=os.environ.get("RADAR_DIL", "tr"))
    print(json.dumps(out, ensure_ascii=False, indent=1))
