"""X desk collector (#449/#450, Tur 13 U5b): a day of posts for the x-icerik-masasi package, with zero model calls.

    python xtopla.py <config.json> <YYYY-MM-DD> <out folder>

Two read-only sources, nothing else:
- the watchlist through FxTwitter's public profile feed (api.fxtwitter.com: no login, free). FxTwitter is a free
  relay that sometimes answers 404/429/5xx for a profile that opens a moment later (26 Oct trial: 1 account in 17),
  so get_json() tries RETRY times with a growing wait. This retry is a design for that service, not a patch:
  any other error, or the last try, raises and the account moves to the second source.
- Agent Reach (`agent-reach twitter tweets|search`, the person's own X session on this computer): fallback for a
  watchlist account FxTwitter could not read, and the outside search. Fixed argv, no shell, read commands only;
  the session never leaves that process (erisim.py rule). No session: the note says so, nothing is invented.

Every answer is written to <out>/ham/ as it came (raw JSON), then one normalized file <out>/toplama.json:
{"gun", "hits", "virals", "altta", "no_hits", "roster", "notlar"}; hits, virals and altta (watched posts under the
view floor) are ordered by the craft note first, then views (iscilik.py, U14). Thresholds come from the config
({"hesaplar", "min_izlenme", "yildiz_izlenme", "dis_sorgu", "dis_hedef", "dis_pencere_saat", "dis_limit", "utc_fark"});
dis_pencere_saat is how far back an outside post may be (the person's setting; #388: a 48 h trend window is one
scenario, not everyone's), and toplama.json says which window was used.
Method credit: the collector of kiosa's X Virality Score (MIT, github.com/monkeyteamvip/x-virality-score), ported.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import iscilik
from rota_shared import ortam

FX = "https://api.fxtwitter.com/2/profile/{h}/statuses?count=20"
FX_STATUS = "https://api.fxtwitter.com/status/{id}"  # one post's numbers (the X desk's 48 h / 7 d measure)
UA = {"User-Agent": "ellipix-radar/0.1 (read only)"}
RETRY, RETRY_WAIT = 3, 5
RETRY_CODES = (404, 429, 502, 503)
PAGES, PAGE_GAP = 4, 2  # profile pages per account; seconds between pages (human pace, ERISIM rule 2)
AR_GAP = 3
DIS_PENCERE_SAAT = 48  # only when the config names no window; the used window is written into toplama.json
# Outside search size: DIS_LIMIT posts per 48 h of window (a week asks for 280, not the 80 a 2-day window needs), or
# the config's "dis_limit"; never above DIS_LIMIT_UST, so one search stays a bounded number of X requests.
DIS_LIMIT, DIS_LIMIT_UST = 80, 400
ALTTA = 60  # watched posts under the view floor kept for the hidden-gem list (U14); the best-made ones first
AR_TIMEOUT = 180
HANDLE = re.compile(r"^[A-Za-z0-9_]{1,15}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

Getter = Callable[[str], dict[str, Any]]
Runner = Callable[[list[str]], dict[str, Any]]
Sleeper = Callable[[float], None]


def get_json(url: str, sleep: Sleeper = time.sleep) -> dict[str, Any]:
    for i in range(RETRY):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:  # noqa: S310
                return dict(json.loads(r.read().decode("utf-8")))
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_CODES or i == RETRY - 1:
                raise
            sleep(RETRY_WAIT * (i + 1))
    raise RuntimeError("unreachable")


def _ts(s: str) -> datetime:
    return datetime.strptime(s, "%a %b %d %H:%M:%S %z %Y")


def _media(t: dict[str, Any]) -> str:
    m = t.get("media") or {}
    return "video" if m.get("videos") else "image" if (m.get("photos") or m.get("all")) else "text"


def fx_detail(t: dict[str, Any]) -> dict[str, Any]:
    """What the post is made of, as the relay gives it (#457 X9, read by xanaliz.py): photo count, video seconds,
    gif, quote, reply, link card. Unknown stays None; nothing is guessed here."""
    m = t.get("media") or {}
    vids = [v for v in m.get("videos") or [] if isinstance(v, dict)]
    video = next((v for v in vids if v.get("type") != "gif"), None)
    reply = t.get("replying_to")
    own = str((t.get("author") or {}).get("screen_name") or "").lower()
    return {
        "foto": len(m.get("photos") or []),
        "video_sn": round(float(video["duration"])) if video and video.get("duration") else None,
        "gif": any(v.get("type") == "gif" for v in vids),
        "alinti": bool(t.get("quote")),
        "yanit": "kendi" if reply and str(reply).lower() == own else "baska" if reply else "",
        "kart": bool(m.get("external") or t.get("card")),
    }


def fx_record(t: dict[str, Any]) -> dict[str, Any]:
    a = t.get("author") or {}
    return {
        "id": str(t["id"]),
        "handle": "@" + str(a.get("screen_name")),
        "url": t.get("url"),
        "views": int(t.get("views") or 0),
        "likes": t.get("likes"),
        "reposts": t.get("reposts"),
        "replies": t.get("replies"),
        "posted_at": _ts(t["created_at"]).isoformat(),
        "text": t.get("text") or "",
        "lang": t.get("lang"),
        "media": _media(t),
        "followers": a.get("followers"),
        "detay": fx_detail(t),
        "kaynak": "fxtwitter",
    }


def fx_profile(h: str, start: datetime, end: datetime, ham: Path, get: Getter, sleep: Sleeper) -> list[dict[str, Any]]:
    """Original posts (no replies, no reposts) of account h in [start, end)."""
    out: list[dict[str, Any]] = []
    cur = None
    for page in range(PAGES):
        d = get(FX.format(h=h) + (f"&cursor={cur}" if cur else ""))
        (ham / f"fx-{h}-{page}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        res = d.get("results") or []
        for t in res:
            if t.get("replying_to") or t.get("reposted_by") or str(t["author"]["screen_name"]).lower() != h.lower():
                continue
            if start <= _ts(t["created_at"]) < end:
                out.append(fx_record(t))
        cur = (d.get("cursor") or {}).get("bottom")
        older = [_ts(t["created_at"]) for t in res[1:]]  # the first may be an old pinned post
        if not res or not cur or (older and min(older) < start):
            break
        sleep(PAGE_GAP)
    return out


def agent_reach() -> str:
    return shutil.which("agent-reach") or str(Path.home() / ".local" / "bin" / "agent-reach")


def run_agent_reach(cmd: list[str]) -> dict[str, Any]:
    """One read command in the person's own session; never a shell, never a write verb."""
    if cmd[1:3] not in (["twitter", "tweets"], ["twitter", "search"]):
        raise ValueError("agent_reach")
    try:
        p = subprocess.run(  # noqa: S603 - fixed argv, read commands only
            [agent_reach(), *cmd[1:]],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=AR_TIMEOUT,
            check=False,
            env=ortam.temiz(),  # d9: an allowlist (rota_shared.ortam): no key or token of this process reaches a tool
        )
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"ok": False, "error": {"code": type(e).__name__, "message": str(e)[:200]}}
    try:
        return dict(json.loads(p.stdout))
    except ValueError:
        return {"ok": False, "error": {"code": "PARSE", "message": (p.stdout + p.stderr)[:200]}}


def ar_record(it: dict[str, Any]) -> dict[str, Any]:
    r = it.get("raw") or {}
    author = str(r.get("author") or it.get("author") or "")
    return {
        "id": str(r.get("id")),
        "handle": "@" + author,
        "url": f"https://x.com/{author}/status/{r.get('id')}",
        "views": int(r.get("views") or 0),
        "likes": r.get("likes"),
        "posted_at": _ts(r["created_at"]).isoformat() if r.get("created_at") else None,
        "text": r.get("text") or "",
        "media": "video"
        if any(".mp4" in u for u in r.get("media_urls") or [])
        else "image"
        if r.get("has_media")
        else "text",
        "followers": None,
        "detay": {
            "foto": sum(1 for u in r.get("media_urls") or [] if not str(u).split("?")[0].endswith(".mp4")),
            "video_sn": None,
            "gif": False,
            "alinti": bool(r.get("is_quote") or r.get("quoted_tweet")),
            "yanit": "baska" if r.get("in_reply_to") else "",
            "kart": False,
        },
        "kaynak": "agent-reach",
    }


def _save(ham: Path, name: str, d: dict[str, Any]) -> dict[str, Any]:
    (ham / name).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def collect(
    cfg: dict[str, Any],
    gun: str,
    out: Path,
    get: Getter | None = None,
    run: Runner = run_agent_reach,
    sleep: Sleeper = time.sleep,
    now: datetime | None = None,
) -> dict[str, Any]:
    if not DATE.match(gun):
        raise ValueError("gun")
    getter: Getter = get or (lambda url: get_json(url, sleep))
    ham = out / "ham"
    ham.mkdir(parents=True, exist_ok=True)
    # the day is the person's day: this computer's offset, or "utc_fark" hours from the config (zoneinfo needs the
    # tzdata package on Windows, and the Radar stays standard library only)
    tz = timezone(timedelta(hours=float(cfg["utc_fark"]))) if "utc_fark" in cfg else datetime.now().astimezone().tzinfo
    start = datetime.fromisoformat(gun).replace(tzinfo=tz)
    end = start + timedelta(days=1)
    floor, star = int(cfg.get("min_izlenme", 5000)), int(cfg.get("yildiz_izlenme", 50000))
    hits: list[dict[str, Any]] = []
    altta: list[dict[str, Any]] = []  # under the floor: the floor is a discovery gate, not the end of a post (U14)
    no_hits: list[dict[str, Any]] = []
    roster: list[dict[str, Any]] = []
    notes: list[dict[str, str]] = []
    accounts = [str(a.get("handle") if isinstance(a, dict) else a).lstrip("@") for a in cfg.get("hesaplar") or []]
    for h in accounts:
        if not HANDLE.match(h):
            notes.append({"hesap": h, "not": "gecersiz_ad"})
            continue
        try:
            posts = fx_profile(h, start, end, ham, getter, sleep)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
            r = _save(ham, f"ar-tweets-{h}.json", run(["agent-reach", "twitter", "tweets", h, "--limit", "60"]))
            if not r.get("ok"):
                code = (r.get("error") or {}).get("code", "?")
                notes.append({"hesap": h, "not": "okunamadi", "fx": type(e).__name__, "agent_reach": str(code)})
                no_hits.append({"handle": "@" + h, "posts": 0, "best": 0, "okunamadi": True})
                continue
            items = [
                it
                for it in r.get("items") or []
                if not (it.get("raw") or {}).get("is_retweet")
                and not str((it.get("raw") or {}).get("text", "")).startswith("@")
            ]
            posts = [
                p
                for p in map(ar_record, items)
                if p["posted_at"] and start <= datetime.fromisoformat(p["posted_at"]) < end
            ]
            notes.append({"hesap": h, "not": "fx_dustu_agent_reach_okudu", "fx": type(e).__name__})
        best = max((p["views"] for p in posts), default=0)
        roster.append({"handle": "@" + h, "posts": len(posts), "best": best})
        found = [dict(p, highlight=p["views"] >= star) for p in posts if p["views"] >= floor]
        hits += found
        altta += [p for p in posts if p["views"] < floor]
        if not found:
            no_hits.append({"handle": "@" + h, "posts": len(posts), "best": best})
    hits.sort(key=iscilik.sira)  # the craft note before views (U14)
    altta = sorted(altta, key=iscilik.sira)[:ALTTA]
    virals: list[dict[str, Any]] = []
    q = str(cfg.get("dis_sorgu") or "").strip()
    pencere = float(cfg.get("dis_pencere_saat") or DIS_PENCERE_SAAT)
    if q:
        # the search reaches back as far as the person's window (X's since: is a UTC date), then the exact cut below
        limit = (now or datetime.now(UTC)) - timedelta(hours=pencere)
        since = limit.astimezone(UTC).date().isoformat()
        n = min(DIS_LIMIT_UST, max(1, int(cfg.get("dis_limit") or max(DIS_LIMIT, round(DIS_LIMIT * pencere / 48)))))
        r = _save(
            ham, "ar-search.json", run(["agent-reach", "twitter", "search", f"{q} since:{since}", "--limit", str(n)])
        )
        if r.get("ok") and len(r.get("items") or []) >= n:  # the cut is said, never silent: older posts may be missing
            notes.append({"hesap": "*", "not": "dis_sinira_dayandi", "sinir": str(n)})
        if r.get("ok"):
            mine = {a.lower() for a in accounts}
            cand = sorted((ar_record(it) for it in r.get("items") or []), key=iscilik.sira)
            virals = [
                p
                for p in cand
                if p["posted_at"]
                and datetime.fromisoformat(p["posted_at"]) >= limit
                and p["handle"].lstrip("@").lower() not in mine
            ][: int(cfg.get("dis_hedef", 20))]
        else:
            notes.append(
                {
                    "hesap": "*",
                    "not": "dis_gonderiler_alinamadi",
                    "agent_reach": str((r.get("error") or {}).get("code")),
                }
            )
    data = {"gun": gun, "hits": hits, "virals": virals, "altta": altta, "no_hits": no_hits, "roster": roster,
            "notlar": notes, "dis_pencere_saat": pencere, "model_cagrisi": 0}  # fmt: skip
    (out / "toplama.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__.split("\n\n")[1])
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    conf = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    res = collect(conf, sys.argv[2], Path(sys.argv[3]))
    print(json.dumps({k: len(v) for k, v in res.items() if isinstance(v, list)}))
