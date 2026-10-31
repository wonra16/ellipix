"""Collectors: open APIs and RSS only, no account, no proxy, polite pace (port of the owner's nightly radar).

Each collector takes the sources dict (owner's kaynaklar.json format) and a Log, and returns finds.
A refusal (403/429/challenge) is written to log.gaps ("could not look: Reddit 429") and the collector moves on;
it is never retried around. X accounts are not read here at all: they are followed only through the person's own
browser session (extension / own agent). Reddit is a signal, read only when the person switched it on.
"""

from __future__ import annotations

import email.utils
import hashlib
import html
import json
import os
import random
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET  # noqa: S405 - feeds are size-capped; expat does not resolve external entities
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any

import paths
import scale
import session

Fetch = Callable[[str], bytes]
ATOM = "{http://www.w3.org/2005/Atom}"


class Log:
    def __init__(self, fetch: Fetch = paths.fetch, pause: bool = True) -> None:
        self.fetch = fetch
        self.pause = pause
        self.gaps: list[str] = []
        self.errors: list[str] = []
        self.retry: list[str] = []  # machine endpoints with no page to read by hand: tried again next scan
        self.refused: set[str] = set()  # a host that said no is not asked again in this run
        self.ok = 0  # answers received: "could not reach" is said only when nothing answered (9.6)

    def get(self, what: str, url: str) -> bytes | None:
        host = urllib.parse.urlparse(url).netloc
        if host in self.refused:
            return None
        try:
            body = self.fetch(url)
            self.ok += 1
            return body
        except paths.Blocked as e:
            self.refused.add(host)
            if session.enqueue(url, str(e), what):  # own-session queue + one approval card (never read without a yes)
                self.gaps.append(f"{what}: {e}")
            else:
                self.retry.append(f"{what}: {e}")
        except (OSError, ValueError) as e:
            self.errors.append(f"{what}: {type(e).__name__}: {str(e)[:80]}")
        return None

    def sleep(self, s: float) -> None:
        if self.pause:
            time.sleep(s)


def clean(s: str, n: int = 400) -> str:
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()[:n]


def find(
    source: str, title: str, url: str, text: str = "", etki: float = 0, geo: str = "", lang: str = "", day: str = ""
) -> dict[str, Any]:
    key = (url or title).encode("utf-8")
    return {
        "id": hashlib.sha1(key).hexdigest()[:16],  # noqa: S324 - an id, not security
        "kaynak": source,
        "baslik": clean(title, 200),
        "url": url,
        "metin": clean(text),
        "etki": etki,
        "ulke": geo,
        "dil": lang,
        "tarih": day,
    }


def _date(s: str) -> str:
    s = (s or "").strip()
    try:
        d = email.utils.parsedate_to_datetime(s) if "," in s else datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d.date().isoformat()
    except (TypeError, ValueError):
        return ""


def feed_items(raw: bytes) -> list[tuple[str, str, str, str]]:
    """(title, link, description, date) from RSS or Atom."""
    if b"<!ENTITY" in raw[:4096]:
        return []
    root = ET.fromstring(raw)  # noqa: S314 - see the import note
    out = []
    for it in root.iter("item"):
        out.append(
            (
                it.findtext("title") or "",
                it.findtext("link") or "",
                it.findtext("description") or "",
                _date(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date") or ""),
            )
        )
    for e in root.iter(ATOM + "entry"):
        link = e.find(ATOM + "link")
        out.append(
            (
                e.findtext(ATOM + "title") or "",
                link.get("href", "") if link is not None else "",
                e.findtext(ATOM + "summary") or e.findtext(ATOM + "content") or "",
                _date(e.findtext(ATOM + "published") or e.findtext(ATOM + "updated") or ""),
            )
        )
    return out


def _old(day: str, days: int) -> bool:
    try:
        return (date.today() - date.fromisoformat(day)).days > days
    except ValueError:
        return False


# ---------------------------------------------------------------- collectors
def hacker_news(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    out = []
    since = int(time.time()) - 86400
    for tag in ("front_page", "show_hn"):
        raw = log.get(
            "HN", f"https://hn.algolia.com/api/v1/search?tags={tag}&numericFilters=created_at_i>{since}&hitsPerPage=30"
        )
        for h in json.loads(raw).get("hits", []) if raw else []:
            url = h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}"
            out.append(
                find(
                    "HN " + tag,
                    h.get("title", ""),
                    url,
                    h.get("story_text") or "",
                    h.get("points") or 0,
                    "US",
                    "en",
                    str(h.get("created_at", ""))[:10],
                )
            )
    return out


def github(k: dict[str, Any], log: Log, queries: list[str] | None = None, days: int | None = 7) -> list[dict[str, Any]]:
    """days=None: no "created" window (timeless intents: a 4-year-old reference repo still counts)."""
    out = []
    since = (date.today() - timedelta(days=days)).isoformat() if days is not None else ""
    qs = (
        queries
        if queries is not None
        else k.get("github_aramalari", []) + [x["q"] for x in (k.get("kesif") or {}).get("github_aramalari", [])]
    )
    for i, q in enumerate(qs):
        if i:
            log.sleep(7)  # anonymous search: 10 requests a minute (between asks, never before the first answer)
        term = f"{q} created:>{since}" if since else q
        query = urllib.parse.urlencode({"q": term, "sort": "stars", "order": "desc", "per_page": 8})
        raw = log.get("GitHub", "https://api.github.com/search/repositories?" + query)
        for r in json.loads(raw).get("items", []) if raw else []:
            out.append(
                find(
                    "GitHub: " + q,
                    r["full_name"] + " \u2014 " + (r.get("description") or ""),
                    r["html_url"],
                    r.get("description") or "",
                    r.get("stargazers_count", 0),
                    "",
                    "",
                    str(r.get("created_at", ""))[:10],
                )
            )
    return out


def github_rising(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    if (k.get("yz_oncelik") or {}).get("github_yukselen", True) is False:
        return []
    since = (date.today() - timedelta(days=14)).isoformat()
    out, seen = [], set()
    for q in (f"created:>{since}", f"mcp server created:>{since}"):
        query = urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 20})
        raw = log.get("GitHub rising", "https://api.github.com/search/repositories?" + query)
        for r in json.loads(raw).get("items", []) if raw else []:
            if r["full_name"] in seen:
                continue
            seen.add(r["full_name"])
            age = max(1, (date.today() - date.fromisoformat(r["created_at"][:10])).days)
            out.append(
                find(
                    "GitHub rising",
                    f"{r['full_name']} \u2014 {(r.get('description') or '')[:150]}",
                    r["html_url"],
                    f"{r['stargazers_count']} stars in {age} days; {r.get('language')}",
                    r["stargazers_count"] // age,
                    "",
                    "",
                    r["created_at"][:10],
                )
            )
        log.sleep(7)
    return out


AWESOME = {  # #363: curated lists whose README gains repositories every week (the root list is not live: left out)
    "listeler": [
        "punkpeye/awesome-mcp-servers",
        "VoltAgent/awesome-agent-skills",
        "hesreallyhim/awesome-claude-code",
        "ellisonleao/magictools",
        "steven2358/awesome-generative-ai",
    ],
    "gun": 7,
    "en_az_yildiz": 50,
    "toplu_hesap": 5,
    "en_cok_bakilan": 6,
    "liste_basina": 8,
}
_REPO_LINK = re.compile(r"github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?=[)/#\s\"'>]|$)")


def repo_links(text: str, own: str = "") -> set[str]:
    """The set of owner/repo links in a README (a moved line is the same link, so it is not new)."""
    return {f"{a}/{b}".lower() for a, b in _REPO_LINK.findall(text)} - {own.lower()}


def list_diff(k: dict[str, Any], log: Log, today: date | None = None) -> list[dict[str, Any]]:
    """Repositories that ENTERED a curated awesome list this week: the README's link set today minus its link set at
    the last commit 7 days ago. Noise filter: an account that added 5+ repos at once is skipped, at least 50 stars,
    not archived. Once a day (anonymous GitHub API: 60 requests an hour; README copies come from raw files)."""
    a = {**AWESOME, **(k.get("awesome_listeler") or {})}
    today = today or date.today()
    state = paths.read_json(paths.kok("durum", "liste-farki.json"), {})
    if state.get("tarih") == today.isoformat():
        return []
    paths.write_json(paths.kok("durum", "liste-farki.json"), {"tarih": today.isoformat()})
    until = (today - timedelta(days=int(a["gun"]))).isoformat() + "T00:00:00Z"
    out = []
    for name in a["listeler"][:8]:
        q = urllib.parse.urlencode({"path": "README.md", "until": until, "per_page": 1})
        raw = log.get("Awesome", f"https://api.github.com/repos/{name}/commits?{q}")
        old = json.loads(raw) if raw else []
        if not isinstance(old, list) or not old or not isinstance(old[0], dict) or "sha" not in old[0]:
            continue  # the list is younger than the window, or the answer is not a commit list
        # shortcut: the README is assumed to be README.md (saves one API call of 60 an hour); a list whose README has
        # another name answers 404 and is skipped, upgrade with the readme API when the person's GitHub key is set
        # (25 Oct 2026)
        then = log.get("Awesome", f"https://raw.githubusercontent.com/{name}/{old[0]['sha']}/README.md")
        now = log.get("Awesome", f"https://raw.githubusercontent.com/{name}/HEAD/README.md")
        if then is None or now is None:
            continue
        new = repo_links(now.decode("utf-8", "replace"), name) - repo_links(then.decode("utf-8", "replace"), name)
        owners: dict[str, int] = {}
        for r in new:
            owners[r.split("/")[0]] = owners.get(r.split("/")[0], 0) + 1
        pick = sorted(r for r in new if owners[r.split("/")[0]] < int(a["toplu_hesap"]))
        random.Random(today.isoformat() + name).shuffle(pick)  # noqa: S311 - a fair order, not security
        found = []
        for repo in pick[: int(a["en_cok_bakilan"])]:
            got = log.get("Awesome", "https://api.github.com/repos/" + repo)
            r = json.loads(got) if got else {}
            if not r or r.get("archived") or int(r.get("stargazers_count") or 0) < int(a["en_az_yildiz"]):
                continue
            lic = (r.get("license") or {}).get("spdx_id") or "no licence"
            desc = r.get("description") or ""
            text = (f"Entered {name} this week. {r['stargazers_count']} stars, {lic}, last push "
                    f"{str(r.get('pushed_at') or '')[:10]}. {desc}")  # fmt: skip
            found.append(find("Awesome: " + name, f"{r['full_name']} \u2014 {desc}", r["html_url"], text,
                              r["stargazers_count"], "", "", str(r.get("created_at") or "")[:10]))  # fmt: skip
        out += sorted(found, key=lambda f: -f["etki"])[: int(a["liste_basina"])]
    return out


def hf_trending(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    if not (k.get("yz_oncelik") or {}).get("hf_trend", True):
        return []
    raw = log.get("Hugging Face", "https://huggingface.co/api/models?sort=trendingScore&direction=-1&limit=25")
    out = []
    for m in json.loads(raw) if raw else []:
        mid = m.get("id") or m.get("modelId", "")
        out.append(
            find(
                "Hugging Face trend",
                f"{mid} ({m.get('pipeline_tag') or '?'})",
                "https://huggingface.co/" + mid,
                f"likes {m.get('likes', 0)}, downloads {m.get('downloads', 0)}",
                m.get("likes") or 0,
                "",
                "",
                str(m.get("createdAt", ""))[:10],
            )
        )
    return out


def feeds(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    """RSS/Atom sources: official blogs, curators and the regional pioneer feeds (bolge = CN/JP/KR/TR...)."""
    out = []
    lst = list((k.get("yz_oncelik") or {}).get("rss", []))
    s = k.get("sabit") or {}
    if s.get("producthunt"):
        lst.append({"ad": "Product Hunt", "url": "https://www.producthunt.com/feed"})
    for src in lst:
        url = str(src.get("url", ""))
        if not url.startswith("https://"):  # local proxies (e.g. a self-hosted feed bridge) are personal, not shipped
            continue
        raw = log.get("RSS " + src.get("ad", ""), url)
        try:
            items = feed_items(raw) if raw else []
        except ET.ParseError:
            log.errors.append(f"RSS {src.get('ad', '')}: not a feed")
            items = []
        name = "RSS " + src.get("ad", "") + (f" [{src['bolge']}]" if src.get("bolge") else "")
        for title, link, desc, day in items[:10]:
            if not _old(day, 7):
                out.append(find(name, title, link, desc, 0, src.get("bolge", ""), "", day))
    return out


def news(
    k: dict[str, Any], log: Log, searches: list[dict[str, Any]] | None = None, when: str = "2d"
) -> list[dict[str, Any]]:
    """when="" reads without a time window (Google News' own ranking); each search may name its own "ad"."""
    out = []
    lst = (
        searches
        if searches is not None
        else k.get("haber_aramalari", []) + (k.get("kesif") or {}).get("haber_aramalari", [])
    )
    for i, h in enumerate(lst):
        if i:
            log.sleep(1)
        geo, lang = h.get("geo", "US"), h.get("dil", "en")
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": h["q"] + (f" when:{when}" if when else ""), "hl": lang, "gl": geo, "ceid": f"{geo}:{lang}"}
        )
        raw = log.get(h.get("ad") or "News", url)
        for title, link, desc, day in (feed_items(raw) if raw else [])[:6]:
            out.append(find(f"{h.get('ad') or 'Haber'} {geo}: {h['q']}", title, link, desc, 0, geo, lang, day))
    return out


def trends(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    ns = "{https://trends.google.com/trending/rss}"
    out = []
    for geo in k.get("trends_ulkeler", []):
        raw = log.get("Trends", f"https://trends.google.com/trending/rss?geo={geo}")
        if not raw:
            continue
        for it in list(ET.fromstring(raw).iter("item"))[:15]:  # noqa: S314 - see the import note
            traffic = int(re.sub(r"\D", "", it.findtext(ns + "approx_traffic") or "") or 0)
            news_t = it.findtext(f"{ns}news_item/{ns}news_item_title") or ""
            title = (it.findtext("title") or "") + (" \u2014 " + news_t if news_t else "")
            out.append(find(f"Trend {geo}", title, it.findtext("link") or "", news_t, traffic, geo, "", paths.today()))
    return out


def youtube(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    out = []
    for ch in k.get("youtube_kanallari", []):
        raw = log.get("YouTube " + ch.get("ad", ""), "https://www.youtube.com/feeds/videos.xml?channel_id=" + ch["id"])
        for title, link, desc, day in (feed_items(raw) if raw else [])[:15]:
            if not _old(day, 7):
                out.append(find("YouTube " + ch.get("ad", ""), title, link, desc, 0, "", "", day))
    return out


REDDIT_PAUSE = 21  # seconds between RSS calls: Reddit answers 429 to anything faster (29 Oct: 4 of 6 refused)


def reddit(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    """Signal only (verified at the first source). One request per 12 subreddits; a refusal goes to the person's
    own-session queue (reddit.com/r/<subs>/top), never worked around."""
    out = []
    subs = k.get("reddit", []) + [x["q"] for x in (k.get("kesif") or {}).get("reddit", [])]
    for i in range(0, len(subs), 12):
        raw = log.get("Reddit", f"https://www.reddit.com/r/{'+'.join(subs[i : i + 12])}/top/.rss?t=day&limit=60")
        for title, link, desc, day in feed_items(raw) if raw else []:
            m = re.search(r"/r/([^/]+)/", link or "")
            out.append(find("Reddit r/" + (m.group(1) if m else "?"), title, link, desc, 0, "", "", day))
        log.sleep(REDDIT_PAUSE)
    return out


def window(tazelik: str, niyet: str = "") -> int | None:
    """Days a quick scan looks back: the intent recipe's own pencere_gun (no shared bucket narrows it), or the
    "guncel" window when the words are time-bound; None = no date filter (timeless, standing text, neutral)."""
    r = paths.rules()
    days = (r.get("tazelik_gun") or {}).get("guncel") if tazelik == "guncel" else None
    if days is None:
        days = ((r.get("niyet") or {}).get(niyet) or {}).get("pencere_gun")
    return int(days) if isinstance(days, int) else None


def _hn(q: str, log: Log, days: int | None) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"query": q, "hitsPerPage": 15, "advancedSyntax": "true"}  # "phrase", -word
    if days is not None:
        params["numericFilters"] = f"created_at_i>{int(time.time()) - days * 86400}"
    raw = log.get("HN", "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(params))
    out = []
    for h in json.loads(raw).get("hits", []) if raw else []:
        url = h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}"
        out.append(
            find(
                "HN", h.get("title") or "", url, "", h.get("points") or 0, "US", "en", str(h.get("created_at", ""))[:10]
            )
        )
    return out


def _openalex(q: str, log: Log, days: int | None) -> list[dict[str, Any]]:
    """Scholarly works (OpenAlex, open API, CC0 data): literature, guidelines, methods in any field."""
    params: dict[str, Any] = {"search": q, "per-page": 10}
    for env, key in (("RADAR_OPENALEX_KEY", "api_key"), ("RADAR_OPENALEX_MAILTO", "mailto")):  # own key: own budget
        if os.environ.get(env):
            params[key] = os.environ[env]
    if days is not None:
        params["filter"] = "from_publication_date:" + (date.today() - timedelta(days=days)).isoformat()
    raw = log.get("OpenAlex", "https://api.openalex.org/works?" + urllib.parse.urlencode(params))
    out = []
    for w in json.loads(raw).get("results", []) if raw else []:
        url = (w.get("primary_location") or {}).get("landing_page_url") or w.get("doi") or w.get("id") or ""
        out.append(
            find(
                "OpenAlex",
                w.get("display_name") or "",
                url,
                "",
                w.get("cited_by_count") or 0,
                "",
                "",
                str(w.get("publication_date") or "")[:10],
            )
        )
    return out


def _hf(q: str, log: Log) -> list[dict[str, Any]]:
    raw = log.get(
        "Hugging Face", "https://huggingface.co/api/models?" + urllib.parse.urlencode({"search": q, "limit": 10})
    )
    out = []
    for m in json.loads(raw) if raw else []:
        mid = m.get("id") or ""
        out.append(
            find(
                "Hugging Face",
                mid,
                "https://huggingface.co/" + mid,
                "",
                m.get("likes") or 0,
                "",
                "",
                str(m.get("createdAt", ""))[:10],
            )
        )
    return out


SourceJob = tuple[str, Callable[[], list[dict[str, Any]]]]


def country(prof: dict[str, Any]) -> str:
    """The person's country for official texts and news: profile "ulke", else only an unambiguous language
    (Turkish); English, German... say nothing about the country, so "" = unknown (a neutral search)."""
    c = str(prof.get("ulke") or "").upper()[:2]
    return c or str((paths.rules().get("dil_ulke") or {}).get(str(prof.get("dil") or "tr"), ""))


def official(q: str, yer: str) -> list[dict[str, Any]]:
    """Searches for the texts in force in the person's country (rules.json resmi_kaynak). Unknown country: a
    neutral official-text search; the full text is still read in the person's own session (T6)."""
    table = paths.rules().get("resmi_kaynak") or {}
    src = table.get(yer) or (table.get("EU") if in_eu(yer) else None)  # an EU member without its own entry: EUR-Lex
    if not src:
        return [{"q": q + " official regulation law text", "geo": "US", "dil": "en", "ad": "Resmi"}]
    sites = " OR ".join("site:" + s for s in src["siteler"])
    return [{"q": f"{q} ({sites})", "geo": src["geo"], "dil": src["dil"], "ad": "Resmi"}]


OPERATOR = re.compile(r'"[^"]+"|\b(site|intitle|inurl|filetype|lang):\S+|(?:^|\s)-\w+|\bOR\b')


def plain(q: str) -> str:
    """The person's words without search operators, for sources that read only plain words (#402: the words
    themselves are never changed for a source that understands the operators)."""
    t = re.sub(r"\b(site|intitle|inurl|filetype|lang):\S+|(?:^|\s)-\w+|\bOR\b", " ", q).replace('"', " ")
    return " ".join(t.split())


def no_site(q: str) -> str:
    """Quotes and -word kept (HN, GitHub read them); site:/filetype:/OR dropped, they only confuse these engines."""
    return " ".join(re.sub(r"\b(site|inurl|filetype|lang):\S+|\bOR\b", " ", q).split())


def profession_sites(meslek: str, yer: str, niyet: str = "") -> list[str]:
    """The primary sources a profession reads first (rules.json meslek_kaynak): the country's own, then the
    international ones. Empty when the profession is unknown or the intent is not one it reads them for."""
    m = (paths.rules().get("meslek_kaynak") or {}).get(meslek) or {}
    if not m or (niyet and m.get("niyet") and niyet not in m["niyet"]):
        return []
    by = m.get("ulke") or {}
    eu = by.get("EU") if in_eu(yer) else None
    return list(dict.fromkeys([*(by.get(yer) or []), *(eu or []), *(by.get("*") or [])]))[:8]


def in_eu(yer: str) -> bool:
    return yer in (paths.rules().get("ab_ulkeleri") or [])


def reddit_range(days: int | None) -> dict[str, str]:
    """Reddit's sort and time range from the recipe's window: up to a week is news (new); longer windows and no
    window at all rank by relevance, so an 18-month complaint thread (N5, 730 days) is still found."""
    if days is None or days > 365:
        return {"sort": "relevance", "t": "all"}
    t = "day" if days <= 1 else "week" if days <= 7 else "month" if days <= 31 else "year"
    return {"sort": "new" if days <= 7 else "relevance", "t": t}


def web_search(q: str, log: Log) -> list[dict[str, Any]]:
    """The whole web, through the SearXNG the person set up (Settings); without one, nothing here: general engines
    refuse an automated caller and we do not dress up as a browser (the delivery says how to turn it on)."""
    import erisim  # noqa: PLC0415 - erisim starts helpers on import; only a search needs it

    try:
        rows = erisim.search(q)
    except (OSError, ValueError) as e:
        log.errors.append(f"Web: {type(e).__name__}")
        return []
    log.ok += bool(rows)
    return [find("Web", x["baslik"], x["url"], x["metin"], 0, "", "", "") for x in rows]


def reddit_search(q: str, log: Log, days: int | None) -> list[dict[str, Any]]:
    """Reddit search (signal only), ranked and windowed by the intent's own time window."""
    params = {"q": q, **reddit_range(days)}
    raw = log.get("Reddit", "https://www.reddit.com/search.rss?" + urllib.parse.urlencode({**params, "limit": 25}))
    out = []
    for title, link, desc, day in feed_items(raw) if raw else []:
        m = re.search(r"/r/([^/]+)/", link or "")
        out.append(find("Reddit r/" + (m.group(1) if m else "?"), title, link, desc, 0, "", "", day))
    return out


# ---------------------------------------------------------------- "only these sources" (#126)
SOURCE_KINDS = ("web", "hn", "openalex", "haber", "resmi", "github", "hf", "reddit")
KIND_HOSTS = {"github.com": "github", "news.ycombinator.com": "hn", "reddit.com": "reddit", "openalex.org": "openalex",
              "huggingface.co": "hf", "news.google.com": "haber"}  # fmt: skip
NIGHTLY_KIND = {"HN": "hn", "GitHub": "github", "GitHub rising": "github", "Awesome": "github", "Hugging Face": "hf",
                "News": "haber",
                "Reddit": "reddit"}  # fmt: skip
_HOST = re.compile(r"^(?=.{1,253}$)([a-z0-9-]{1,63}\.)+[a-z]{2,63}$")


def only_these(picks: Any) -> tuple[list[str], list[str]]:
    """The person's pick -> (source kinds, sites). A pick is a kind ("hn", "openalex", ...) or a site / link
    ("mevzuat.gov.tr", "https://www.nice.org.uk/guidance"); a known service's site means its kind. Anything else is
    refused with ValueError, so a typo never widens the search silently."""
    kinds: list[str] = []
    hosts: list[str] = []
    for raw in picks if isinstance(picks, list) else []:
        p = str(raw).strip().lower()[:200]
        if not p:
            continue
        if p in SOURCE_KINDS:
            kinds.append(p)
            continue
        host = urllib.parse.urlparse(p if "://" in p else "https://" + p).hostname or ""
        host = host.removeprefix("www.")
        if not _HOST.match(host):
            raise ValueError(p)
        kind = next((k for h, k in KIND_HOSTS.items() if host == h or host.endswith("." + h)), "")
        (kinds if kind else hosts).append(kind or host)
    return list(dict.fromkeys(kinds))[:8], list(dict.fromkeys(hosts))[:12]


def under(url: str, hosts: list[str]) -> bool:
    h = (urllib.parse.urlparse(str(url)).hostname or "").lower().removeprefix("www.")
    return any(h == x or h.endswith("." + x) for x in hosts)


def topic_sources(
    words: str,
    log: Log,
    kinds: list[str],
    tazelik: str = "",
    yer: str = "",
    niyet: str = "",
    meslek: str = "",
    siteler: list[str] | None = None,
    aynen: bool = False,
) -> list[SourceJob]:
    """The quick scan's sources for one topic, from the intent recipe (kinds) and its freshness window: a timeless
    or standing-text intent is never cut to the last 90/180 days (#388). Fastest answers first; run them one by one
    and show each batch as it comes. The person's operators ("phrase", site:, -word, OR) reach Google News and
    Reddit untouched; HN and GitHub get them without site:/OR, OpenAlex and Hugging Face the plain words (#402)."""
    q = words.strip()[:120]
    days = window(tazelik, niyet)
    # G31: the person's question as search words; their own operators and "as I wrote it" stay untouched (#402)
    terms = {} if aynen or OPERATOR.search(q) else scale.query_terms(words)
    yerel, en, kisa = terms.get("yerel") or q, terms.get("en") or q, terms.get("kisa") or ""

    def english(job: Callable[[str], list[dict[str, Any]]]) -> list[dict[str, Any]]:
        """English-only sources; no answer to the whole sentence: the few words that name it."""
        return job(en) or (job(kisa) if kisa and kisa != en else [])

    when = f"{days}d" if days is not None and days <= 30 else ""  # longer windows: Google News' own ranking
    src = (paths.rules().get("resmi_kaynak") or {}).get(yer) or {}
    local = [{"q": en, "geo": "US", "dil": "en"}]  # English news always, plus the person's own country and language
    if src and (src["geo"], src["dil"]) != ("US", "en"):
        local.append({"q": yerel, "geo": src["geo"], "dil": src["dil"]})
    sites = profession_sites(meslek, yer, niyet)
    pro = [{"q": f"{plain(yerel)} ({' OR '.join('site:' + s for s in sites)})", "geo": src.get("geo", "US"),
            "dil": src.get("dil", "en"), "ad": "Meslek"}]  # fmt: skip
    own = [{"q": f"{plain(q)} ({' OR '.join('site:' + s for s in siteler or [])})", "geo": src.get("geo", "US"),
            "dil": src.get("dil", "en"), "ad": "Yalniz"}]  # fmt: skip
    jobs: dict[str, Callable[[], list[dict[str, Any]]]] = {
        "siteler": lambda: news({}, log, own, when=when) if siteler else [],  # #126: only the person's sites
        "web": lambda: web_search(yerel, log) + (web_search(en, log) if en != yerel else []),
        "hn": lambda: english(lambda w: _hn(no_site(w), log, days)),
        "openalex": lambda: english(lambda w: _openalex(plain(w), log, days)),
        "haber": lambda: news({}, log, local, when=when),
        "resmi": lambda: news({}, log, official(q, yer), when=""),  # texts in force in the person's country
        "meslek": lambda: news({}, log, pro, when="") if sites else [],  # the profession's own primary sources
        "github": lambda: english(lambda w: github({}, log, [no_site(w)], days=days)),
        "hf": lambda: english(lambda w: _hf(plain(w), log)),
        "reddit": lambda: reddit_search(en, log, days),
    }
    names = {"web": "Web", "hn": "HN", "openalex": "OpenAlex", "haber": "News", "resmi": "Resmi", "github": "GitHub",
        "hf": "HF",
             "reddit": "Reddit", "meslek": "Meslek", "siteler": "Sites"}  # fmt: skip
    return [(names[k], jobs[k]) for k in kinds if k in jobs]


def topic_search(
    words: str,
    log: Log,
    kinds: list[str] | None = None,
    tazelik: str = "",
    yer: str = "",
    niyet: str = "",
    meslek: str = "",
    siteler: list[str] | None = None,
    aynen: bool = False,
) -> list[dict[str, Any]]:
    """'Research this topic now': only this topic, across the recipe's open sources."""
    kinds = kinds or list(paths.rules().get("hizli_kaynak") or ["hn", "openalex", "haber", "github"])
    out = [x for _, job in topic_sources(words, log, kinds, tazelik, yer, niyet, meslek, siteler, aynen) for x in job()]
    return [x for x in out if x["baslik"]]


def observations(k: dict[str, Any], log: Log) -> list[dict[str, Any]]:
    """What the person saved with the browser extension in the last 7 days (link + counts; links inside the post
    are kept so the first source can be traced). The scan's seen-list drops repeats."""
    edge = (date.today() - timedelta(days=7)).isoformat()
    out = []
    try:
        with open(paths.kok("durum", "gozlemler.jsonl"), encoding="utf-8") as f:
            rows = [json.loads(s) for s in f if s.strip()]
    except (OSError, ValueError):
        return []
    for r in rows:
        if str(r.get("zaman", "")) >= edge:
            out.append(
                find(
                    "Eklenti " + str(r.get("site", "")),
                    r.get("baslik") or r.get("url", ""),
                    r.get("url", ""),
                    " ".join(r.get("linkler") or []),
                    sum((r.get("sayim") or {}).values()),
                    "",
                    "",
                    str(r["zaman"])[:10],
                )
            )
    return out


NIGHTLY: list[tuple[str, Callable[[dict[str, Any], Log], list[dict[str, Any]]]]] = [
    ("RSS", feeds),
    ("Hugging Face", hf_trending),
    ("GitHub rising", github_rising),
    ("HN", hacker_news),
    ("Trends", trends),
    ("News", news),
    ("GitHub", github),
    ("Awesome", list_diff),  # #363
    ("YouTube", youtube),
    ("Eklenti", observations),
]


def now_utc() -> str:
    return datetime.now(UTC).isoformat(timespec="minutes")
