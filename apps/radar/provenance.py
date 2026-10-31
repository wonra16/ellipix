"""First source ("where did this first appear, how many days before, with what proof").

See it on a social post, verify it at the source: links and entities are pulled out of the find, the primary page
is looked up, and its first-seen date is the earliest of
  (a) the page's own date (meta tags, JSON-LD, <time>, the date in the URL: the htmldate method, standard library),
  (b) the first Wayback Machine capture (CDX API), (c) the sitemap lastmod, (d) registry dates (GitHub repo,
  Hugging Face model, PyPI, npm).
Near-copies are clustered with MinHash + LSH (5-word shingles); the earliest primary member is the first source.
Pioneer loop: a source that comes first in 3+ clusters with a good hit rate becomes an "add it?" suggestion.

Every lookup is a polite GET through paths.fetch; a refusal (403/429/challenge) is written as "could not look"
and never retried around. No model, no money.
"""

from __future__ import annotations

import hashlib
import json
import re
import urllib.parse
from collections.abc import Callable
from datetime import date
from typing import Any

import erisim
import paths
import scale
import session

Fetch = Callable[[str], bytes]
URL_RE = re.compile(r"https?://[^\s<>\"'\]]+")
DATE_RE = re.compile(r"(20\d{2})[-/.](0[1-9]|1[0-2])[-/.](0[1-9]|[12]\d|3[01])")
URL_DATE_RE = re.compile(r"/(20\d{2})/(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/")
META_RE = re.compile(
    r"<meta[^>]+(?:property|name|itemprop)=[\"'](?:article:published_time|og:published_time|datePublished|"
    r"pubdate|publishdate|date|dc\.date|dc\.date\.issued|sailthru\.date|parsely-pub-date)[\"'][^>]*>",
    re.I,
)
CONTENT_RE = re.compile(r"content=[\"']([^\"']+)[\"']", re.I)
JSONLD_RE = re.compile(r"\"datePublished\"\s*:\s*\"([^\"]+)\"")
TIME_RE = re.compile(r"<time[^>]+datetime=[\"']([^\"']+)[\"']", re.I)
TRACKING = re.compile(r"^(utm_|fbclid|gclid|ref$|ref_src|s$|t$)")


def clean_url(u: str) -> str:
    u = u.strip().rstrip(".,;")
    while u.endswith(")") and u.count(")") > u.count("("):  # a bracket around the address is not part of it
        u = u[:-1].rstrip(".,;")
    p = urllib.parse.urlparse(u)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query) if not TRACKING.match(k)]
    return urllib.parse.urlunparse(p._replace(query=urllib.parse.urlencode(q), fragment=""))


def links(*texts: str) -> list[str]:
    seen: list[str] = []
    for t in texts:
        for m in URL_RE.findall(t or ""):
            u = clean_url(m)
            if u not in seen:
                seen.append(u)
    return seen


def entities(*texts: str) -> dict[str, list[str]]:
    t = " ".join(x or "" for x in texts)
    return {
        "github": sorted(set(re.findall(r"github\.com/([\w.-]+/[\w.-]+)", t)) - {"orgs/x"}),
        "hf": sorted(set(re.findall(r"huggingface\.co/((?!spaces/|datasets/|blog/)[\w.-]+/[\w.-]+)", t))),
        "arxiv": sorted(set(re.findall(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", t))),
        "doi": sorted(set(re.findall(r"\b(10\.\d{4,9}/[^\s\"<>]+)", t))),
        "pypi": sorted(set(re.findall(r"pypi\.org/project/([\w.-]+)", t))),
        "npm": sorted(set(re.findall(r"npmjs\.com/package/((?:@[\w.-]+/)?[\w.-]+)", t))),
        "cve": sorted(set(re.findall(r"\bCVE-\d{4}-\d{4,7}\b", t))),
    }


def _iso(s: str) -> str:
    m = DATE_RE.search(s or "")
    if not m:
        return ""
    try:
        return date(int(m[1]), int(m[2]), int(m[3])).isoformat()
    except ValueError:
        return ""


def page_date(html: str, url: str = "") -> str:
    """Earliest plausible publication date a page states about itself ('' when it states none)."""
    found = []
    for tag in META_RE.findall(html):
        c = CONTENT_RE.search(tag)
        if c:
            found.append(_iso(c.group(1)))
    found += [_iso(x) for x in JSONLD_RE.findall(html)]
    found += [_iso(x) for x in TIME_RE.findall(html)[:3]]
    m = URL_DATE_RE.search(url)
    if m:
        found.append(f"{m[1]}-{m[2]}-{m[3]}")
    today = date.today().isoformat()
    ok = sorted(d for d in found if d and "2000-01-01" <= d <= today)
    return ok[0] if ok else ""


def wayback_first(url: str, fetch: Fetch) -> str:
    q = urllib.parse.urlencode({"url": url, "output": "json", "limit": "1", "fl": "timestamp"})
    rows = json.loads(fetch("https://web.archive.org/cdx/search/cdx?" + q) or b"[]")
    if len(rows) >= 2 and rows[1]:
        t = str(rows[1][0])
        return f"{t[:4]}-{t[4:6]}-{t[6:8]}"
    return ""


def sitemap_lastmod(url: str, fetch: Fetch) -> str:
    p = urllib.parse.urlparse(url)
    xml = erisim.page(f"{p.scheme}://{p.netloc}/sitemap.xml", fetch).decode("utf-8", "replace")
    m = re.search(r"<loc>\s*" + re.escape(url.rstrip("/")) + r"/?\s*</loc>\s*<lastmod>([^<]+)</lastmod>", xml)
    return _iso(m.group(1)) if m else ""


def registry_date(ent: dict[str, list[str]], fetch: Fetch) -> tuple[str, str]:
    """(date, primary url) from the first entity a public registry knows."""
    for repo in ent["github"][:1]:
        j = json.loads(fetch(f"https://api.github.com/repos/{repo}"))
        return _iso(str(j.get("created_at", ""))), f"https://github.com/{repo}"
    for mid in ent["hf"][:1]:
        j = json.loads(fetch(f"https://huggingface.co/api/models/{mid}"))
        return _iso(str(j.get("createdAt", ""))), f"https://huggingface.co/{mid}"
    for pkg in ent["pypi"][:1]:
        j = json.loads(fetch(f"https://pypi.org/pypi/{pkg}/json"))
        ups = [f.get("upload_time", "") for files in (j.get("releases") or {}).values() for f in files]
        return (_iso(min(ups)) if ups else ""), f"https://pypi.org/project/{pkg}/"
    for pkg in ent["npm"][:1]:
        j = json.loads(fetch(f"https://registry.npmjs.org/{urllib.parse.quote(pkg, safe='@')}"))
        return _iso(str((j.get("time") or {}).get("created", ""))), f"https://www.npmjs.com/package/{pkg}"
    for aid in ent["arxiv"][:1]:
        x = fetch(f"https://export.arxiv.org/api/query?id_list={aid}").decode("utf-8", "replace")
        m = re.search(r"<published>([^<]+)</published>", x)
        return (_iso(m.group(1)) if m else ""), f"https://arxiv.org/abs/{aid}"
    return "", ""


def trace(item: dict[str, Any], fetch: Fetch = paths.fetch, wayback: bool = True) -> dict[str, Any]:
    """{birincil, ilk_gorulme, yollar {sayfa, wayback, sitemap, kayit}, bakilamadi [..]} for one find."""
    text = (item.get("url", ""), item.get("baslik", ""), item.get("metin", ""))
    ent = entities(*text)
    cand = [u for u in links(*text) if not scale.is_signal(u)]
    ways: dict[str, str] = {}
    gaps: list[str] = []
    retry: list[str] = []
    primary = ""

    def attempt(name: str, fn: Callable[[], str]) -> None:
        try:
            d = fn()
            if d:
                ways[name] = d
        except paths.Blocked as e:
            if name in ("sayfa", "sitemap") and page and session.enqueue(page, str(e), name):
                gaps.append(f"{name}: {e}")
            else:
                retry.append(f"{name}: {e}")
        except (OSError, ValueError):
            pass  # no such page / no date there: nothing to report, the other ways still count

    def reg() -> str:
        nonlocal primary
        d, u = registry_date(ent, fetch)
        primary = primary or u
        return d

    attempt("kayit", reg)
    page = primary or (cand[0] if cand else "")
    if page and scale.is_primary(page) and not primary:
        primary = page  # a media article only dates the story; primary = a registry, repo, paper or package page

    def own_date() -> str:
        return page_date(erisim.page(page, fetch).decode("utf-8", "replace"), page)  # #324 + pace + SSRF

    if page:
        attempt("sayfa", own_date)
        if wayback:
            attempt("wayback", lambda: wayback_first(page, fetch))  # a 429 lands in "tekrar" (#420: no fixed wait)
        if not scale.is_primary(page):  # repos and packages are dated by their registry
            attempt("sitemap", lambda: sitemap_lastmod(page, fetch))
    first = min(ways.values()) if ways else ""
    return {"birincil": primary, "ilk_gorulme": first, "yollar": ways, "bakilamadi": gaps, "tekrar": retry}


# ---------------------------------------------------------------- near-copy clusters (MinHash + LSH)
PERM = 64
BANDS, ROWS = 16, 4


def shingles(text: str, k: int = 5) -> set[str]:
    w = re.findall(r"\w+", (text or "").lower())
    return {" ".join(w[i : i + k]) for i in range(max(1, len(w) - k + 1))} if w else set()


def minhash(sh: set[str]) -> list[int]:
    if not sh:
        return [0] * PERM
    hs = [int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8).digest(), "big") for s in sh]
    mask = (1 << 64) - 1
    return [min(((h ^ (seed * 0x9E3779B97F4A7C15)) * 0xBF58476D1CE4E5B9) & mask for h in hs) for seed in range(PERM)]


def similarity(a: list[int], b: list[int]) -> float:
    return sum(x == y for x, y in zip(a, b, strict=True)) / PERM


def clusters(items: list[dict[str, Any]], threshold: float = 0.5) -> list[list[int]]:
    """Groups of item indexes that are near-copies of each other (same text or same primary url)."""
    sigs = [minhash(shingles(f"{x.get('baslik', '')} {x.get('metin', '')}")) for x in items]
    parent = list(range(len(items)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i: int, j: int) -> None:
        parent[find(i)] = find(j)

    buckets: dict[tuple[int, bytes], list[int]] = {}
    for i, s in enumerate(sigs):
        if not any(s):
            continue
        for b in range(BANDS):
            key = (b, hashlib.blake2b(repr(s[b * ROWS : (b + 1) * ROWS]).encode(), digest_size=8).digest())
            buckets.setdefault(key, []).append(i)
    for members in buckets.values():
        for j in members[1:]:
            if find(j) != find(members[0]) and similarity(sigs[members[0]], sigs[j]) >= threshold:
                join(j, members[0])
    by_url: dict[str, int] = {}
    for i, x in enumerate(items):
        u = (x.get("birincil_url") or "").rstrip("/").lower()
        if u:
            if u in by_url:
                join(i, by_url[u])
            else:
                by_url[u] = i
    groups: dict[int, list[int]] = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)
    return [g for g in groups.values() if len(g) >= 2]


def first_in(group: list[dict[str, Any]]) -> dict[str, Any]:
    """The earliest member (primary first on a tie); members need 'ilk' (first-seen date or time)."""
    return min(group, key=lambda x: (str(x.get("ilk") or "9999"), 0 if x.get("birincil") else 1))


# ---------------------------------------------------------------- pioneer loop
ACCOUNT_HOSTS = ("x.com", "twitter.com", "youtube.com", "github.com", "huggingface.co")


def origin(url: str) -> str:
    """Who published it: the site, or site/account on platforms (public publishers only; kept on this computer)."""
    p = urllib.parse.urlparse(url or "")
    h = p.netloc.lower().removeprefix("www.")
    seg = [s for s in p.path.split("/") if s]
    return f"{h}/{seg[0]}" if h in ACCOUNT_HOSTS and seg else h


def pioneer_update(state: dict[str, Any], groups: list[list[dict[str, Any]]], good: set[str]) -> dict[str, Any]:
    """state = {kaynaklar: {source: {ilk, kume, isabet, onde_gun: [..]}}, oneri: [..]}. A source first in 3+
    clusters with >= 70% hits becomes a suggestion (never added without the person's yes)."""
    src = state.setdefault("kaynaklar", {})
    for g in groups:
        ordered = sorted(g, key=lambda x: str(x.get("ilk") or "9999"))
        lead = ordered[0]
        for x in g:
            s = src.setdefault(x.get("koken") or x["kaynak"], {"ilk": 0, "kume": 0, "isabet": 0, "onde_gun": []})
            s["kume"] += 1
            s["isabet"] += int(x.get("id") in good)
        s = src[lead.get("koken") or lead["kaynak"]]
        s["ilk"] += 1
        if len(ordered) > 1:
            try:
                d = (date.fromisoformat(str(ordered[1]["ilk"])[:10]) - date.fromisoformat(str(lead["ilk"])[:10])).days
                s["onde_gun"] = (s["onde_gun"] + [d])[-20:]
            except ValueError:
                pass
    # T9: the head of a copy chain is suggested at once ("follow it?"); the 3-cluster pioneer rule ranks the rest
    follow = state.setdefault("takip_oneri", [])
    seen = {o["kaynak"] for o in follow} | set(state.get("bilinen", []))
    for g in groups:
        ordered = sorted(g, key=lambda x: str(x.get("ilk") or "9999"))
        lead = ordered[0]
        name = lead.get("koken") or lead["kaynak"]
        if len(ordered) > 1 and name not in seen and not scale.is_signal(lead.get("url", "")):
            try:
                ahead = (
                    date.fromisoformat(str(ordered[1]["ilk"])[:10]) - date.fromisoformat(str(lead["ilk"])[:10])
                ).days
            except ValueError:
                ahead = 0
            follow.append(
                {
                    "kaynak": name,
                    "ornek": lead.get("url", ""),
                    "kume": len(g),
                    "onde_gun": ahead,
                    "ilk": 1,
                    "isabet": 1.0,
                }
            )
            seen.add(name)
    state["takip_oneri"] = follow[-30:]
    known = {o["kaynak"] for o in state.get("oneri", [])}
    for name, s in src.items():
        if s["ilk"] >= 3 and s["kume"] and s["isabet"] / s["kume"] >= 0.7 and name not in known:
            lead_days = sorted(s["onde_gun"])[len(s["onde_gun"]) // 2] if s["onde_gun"] else 0
            state.setdefault("oneri", []).append(
                {"kaynak": name, "ilk": s["ilk"], "isabet": round(s["isabet"] / s["kume"], 2), "onde_gun": lead_days}
            )
    return state
