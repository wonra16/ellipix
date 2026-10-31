"""Own-session reading (owner's decision, ledger #38/#66; RADAR-KAYNAK "Ek 21 Eki", RADAR-3 3.3).

When a site will not let the Radar read it (403/429/login wall/challenge), the Radar does not just write
"could not look": the source goes to a queue and the person gets ONE approval card per site (the desk's existing
approval cards, veri/onaylar_v2.json): "read it with the browser you are signed in to, at human pace?".
Only after a yes may a driver - the person's own agent in their own signed-in browser (today: Claude in Chrome
or our extension; later an agent browser; the driver layer is swappable) - take items from the queue.

Five rules, enforced here, not left to the driver:
 1. the account and the work are the person's; what is read stays on this computer, never shared or pooled;
 2. human pace: one page per site every MIN_GAP seconds and at most DAILY per site per day;
 3. read only: the work item says so and a driver result can only carry link + counts + links + its own summary;
 4. no password, no proxy, no identity hiding, no CAPTCHA solving: a driver that meets a CAPTCHA reports it,
    the site is paused and handed back to the person;
 5. verification is at the first source; platform content is a signal (no names kept).
"""

from __future__ import annotations

import hashlib
import re
import threading
import time
import urllib.parse
from datetime import date, timedelta
from typing import Any

import paths

DAILY = 30  # default only: the person sets it (profile "oturum_gunluk", or a note on the approval card)
MIN_GAP = 20  # default only: seconds between two pages of a site (profile "oturum_aralik_sn", or the card note)
FLOOR_GAP = 5  # never faster than this, whatever the setting says (human pace)
# machine endpoints (APIs, feeds, archives) are not pages a person reads; a refusal there is only written down
MACHINE = ("api.github.com", "hn.algolia.com", "web.archive.org", "export.arxiv.org", "registry.npmjs.org", "pypi.org")
REASK_DAYS = 30
DRIVERS = {
    "ajan_tarayici": "the person's own agent driving their signed-in browser (e.g. Claude in Chrome)",
    "eklenti": "our browser extension (save button; passive page summary, off by default)",
}


NEVER = ("linkedin.com",)  # owner's final decision (21 Oct): permanently outside the own-session path, not a setting


def never() -> list[str]:
    return list(NEVER)


def limits(host: str = "") -> tuple[int, int]:
    """(pages a day, seconds between pages) for a site: the approval card's note > the profile > the defaults."""
    prof = paths.read_json(paths.kok("profil.json"), {})
    daily, gap = int(prof.get("oturum_gunluk", DAILY)), int(prof.get("oturum_aralik_sn", MIN_GAP))
    c = card_for(host) if host else None
    note = str((c or {}).get("karar_notu", ""))
    m = re.search(r"(?:g\u00fcnde|gunde|daily|/ ?g\u00fcn)\s*(\d{1,3})|(\d{1,3})\s*(?:sayfa|page)", note, re.I)
    if m:
        daily = int(m.group(1) or m.group(2))
    m = re.search(r"(\d{1,4})\s*(?:sn|saniye|sec|s\b)", note, re.I)
    if m:
        gap = int(m.group(1))
    return max(1, min(500, daily)), max(FLOOR_GAP, gap)


def set_limits(daily: int, gap: int) -> dict[str, int]:
    prof = paths.read_json(paths.kok("profil.json"), {})
    prof["oturum_gunluk"], prof["oturum_aralik_sn"] = max(1, min(500, int(daily))), max(FLOOR_GAP, int(gap))
    paths.write_json(paths.kok("profil.json"), prof)
    return {"gunluk": prof["oturum_gunluk"], "aralik_sn": prof["oturum_aralik_sn"]}


# Which agent does which Radar scan (#295, #296): one place, Settings > Scans and agents, with a recommended default.
# "gece": night scan of public sources and "hizli": quick scan of what the person left; Radar reads both itself, free.
# "oturum": pages read with the person's own session; "derin": approved deep research; "icerik": a content idea card.
# A value is an agent app on this computer, "ellipix" (no agent, only where Radar works alone) or "model:<agent id>"
# (a local model or a cloud API with the person's own key, from Settings > Agents).
SCAN_AGENTS = {"gece": "ellipix", "hizli": "ellipix", "oturum": "claude", "derin": "claude", "icerik": "claude"}
RADAR_ALONE = ("gece", "hizli")
AGENT_CHOICES = ("ellipix", "claude", "claude-desktop", "codex", "cursor", "opencode")
MODEL_REF = re.compile(r"model:agt_[A-Za-z0-9_]{1,40}")


def _valid(scan: str, v: str) -> bool:
    if v == "ellipix":
        return scan in RADAR_ALONE
    return v in AGENT_CHOICES or bool(MODEL_REF.fullmatch(v))


def scan_agents() -> dict[str, str]:
    """The routing: a missing or no-longer-valid choice falls back to the recommended default."""
    prof = paths.read_json(paths.kok("profil.json"), {})
    # "rotahq" (no agent, saved before the rename) is the same choice under the new name
    saved = {k: "ellipix" if v == "rotahq" else v for k, v in (prof.get("tarama_ajanlari") or {}).items()}
    return {k: str(saved[k]) if _valid(k, str(saved.get(k, ""))) else v for k, v in SCAN_AGENTS.items()}


def set_scan_agents(req: dict[str, Any]) -> dict[str, str]:
    """Only known scans and valid choices; "ellipix" (no agent) only where Radar can do the work alone."""
    prof = paths.read_json(paths.kok("profil.json"), {})
    now = scan_agents()
    for k in SCAN_AGENTS:
        v = str(req.get(k, now[k]))
        v = "ellipix" if v == "rotahq" else v  # a page open since before the rename still sends the old name
        if not _valid(k, v):
            raise ValueError(f"tarama_ajani:{k}")
        now[k] = v
    prof["tarama_ajanlari"] = now
    paths.write_json(paths.kok("profil.json"), prof)
    return now


def human_page(url: str) -> str:
    """The page a person would open for a machine endpoint that refused us ('' = nothing to read by hand)."""
    p = urllib.parse.urlparse(url)
    h, q = host_of(url), urllib.parse.parse_qs(p.query)
    if h == "reddit.com" and p.path.endswith(".rss"):
        m = re.match(r"/r/([^/]+)", p.path)
        return f"https://www.reddit.com/r/{m.group(1)}/top/?t=day" if m else ""
    if h == "news.google.com" and q.get("q"):
        return "https://news.google.com/search?" + urllib.parse.urlencode(
            {"q": q["q"][0].replace(" when:2d", ""), "hl": q.get("hl", ["en"])[0]}
        )
    if h == "api.github.com" and q.get("q"):
        return "https://github.com/search?" + urllib.parse.urlencode(
            {"q": q["q"][0], "type": "repositories", "s": "stars"}
        )
    if h == "hn.algolia.com":
        return "https://news.ycombinator.com/"
    if h == "youtube.com" and q.get("channel_id"):
        return f"https://www.youtube.com/channel/{q['channel_id'][0]}/videos"
    if h == "trends.google.com" and q.get("geo"):
        return f"https://trends.google.com/trending?geo={q['geo'][0]}"
    if h in MACHINE:
        return ""
    if re.search(r"(\.rss|\.xml|/rss|/feed)", url):
        return f"{p.scheme}://{p.netloc}/"
    return url


def host_of(url: str) -> str:
    return urllib.parse.urlparse(url or "").netloc.lower().removeprefix("www.").removeprefix("m.")


def _qfile() -> str:
    return paths.kok("durum", "oturum-kuyrugu.json")


def load() -> dict[str, Any]:
    q = paths.read_json(_qfile(), {})
    q.setdefault("kayitlar", [])
    q.setdefault("sayac", {})
    return q


def _cards() -> list[dict[str, Any]]:
    return paths.read_json(paths.veri("onaylar_v2.json"), [])


def card_for(host: str) -> dict[str, Any] | None:
    mine = [c for c in _cards() if c.get("radar_oturum") == host]
    return mine[-1] if mine else None


def consent(host: str) -> bool:
    c = card_for(host)
    return bool(c and c.get("durum") == "onaylandi")


def _ensure_card(host: str, why: str, waiting: int, lang: str = "tr") -> None:
    c = card_for(host)
    if c and c.get("durum") in ("bekliyor", "onaylandi"):
        return
    if c and c.get("durum") == "reddedildi":
        decided = str(c.get("karar_tarih", ""))[:10]
        if decided and decided >= (date.today() - timedelta(days=REASK_DAYS)).isoformat():
            return  # a no is respected: asked again at most once a month
    cards = paths.read_for_write(paths.veri("onaylar_v2.json"), [])
    stamp = paths.now()
    cards.append(
        {
            "id": f"o-radar-{time.strftime('%Y%m%d%H%M%S')}-{hashlib.sha1(host.encode()).hexdigest()[:4]}",  # noqa: S324
            "proje": "",
            "is": "",
            "baslik": paths.msg("s_title", lang, host=host),
            "neden": paths.msg("s_why", lang, host=host, why=why, n=waiting),
            "onaylarsa": paths.msg("s_yes", lang, daily=limits()[0], gap=limits()[1]),
            "reddederse": paths.msg("s_no", lang, days=REASK_DAYS),
            "kim": "sahibi",
            "onizleme": [
                {"tur": "metin", "metin": paths.msg("s_rules", lang), "etiket": paths.msg("s_rules_label", lang)}
            ],
            "sonra": {"onay": [], "red": []},
            "durum": "bekliyor",
            "olusturma": stamp,
            "olusturan": "radar",
            "test": False,
            "radar_oturum": host,
        }
    )
    paths.write_json(paths.veri("onaylar_v2.json"), cards)


_Q = threading.RLock()


def enqueue(url: str, why: str, what: str = "", lang: str = "tr") -> bool:
    """A refused page goes to the own-session queue (once). Returns False for sites that never qualify."""
    url = human_page(url)
    host = host_of(url)
    if not host or any(host == n or host.endswith("." + n) for n in never()):
        return False
    with _Q:  # many links of one quick run are refused at once: the queue and the card are read-modify-write
        q = load()
        if not any(r["url"] == url and r["durum"] in ("bekliyor", "izinli") for r in q["kayitlar"]):
            q["kayitlar"].append(
                {
                    "id": "s-" + hashlib.sha1(url.encode()).hexdigest()[:12],  # noqa: S324 - an id
                    "host": host,
                    "url": url,
                    "ne": what[:80],
                    "neden": why[:80],
                    "zaman": paths.now(),
                    "durum": "bekliyor",
                }
            )
            q["kayitlar"] = q["kayitlar"][-500:]
            paths.write_json(_qfile(), q)
        waiting = sum(1 for r in q["kayitlar"] if r["host"] == host and r["durum"] == "bekliyor")
        _ensure_card(host, why, waiting, lang)
    return True


def work(now: float | None = None) -> list[dict[str, Any]]:
    """Items a driver may read now: consented sites only, one per site, human pace, daily cap, paused sites skipped."""
    now = now or time.time()
    q = load()
    today = date.today().isoformat()
    out = []
    for host in sorted({r["host"] for r in q["kayitlar"] if r["durum"] == "bekliyor"}):
        meter = q["sayac"].get(host, {})
        if not consent(host) or meter.get("durdu") == today:
            continue
        daily, gap = limits(host)
        if meter.get("gun") == today and meter.get("n", 0) >= daily:
            continue
        if now - float(meter.get("son", 0)) < gap:
            continue
        r = next(r for r in q["kayitlar"] if r["host"] == host and r["durum"] == "bekliyor")
        out.append({"id": r["id"], "url": r["url"], "host": host, "kural": "salt_okuma", "sonraki_en_erken_sn": gap})
    return out


def report(req: dict[str, Any], now: float | None = None) -> dict[str, Any]:
    """A driver's result for one item: okundu (read) | captcha | giris_yok (not signed in) | yok (page gone)."""
    now = now or time.time()
    with _Q:
        q = load()
        r = next((x for x in q["kayitlar"] if x["id"] == req.get("id")), None)
        if r is None:
            raise KeyError(str(req.get("id")))
        if not consent(r["host"]):
            raise PermissionError(paths.msg("s_no_consent"))
        state = str(req.get("durum", ""))
        if state not in ("okundu", "captcha", "giris_yok", "yok"):
            raise ValueError(paths.msg("e_value_empty"))
        today = date.today().isoformat()
        meter = q["sayac"].setdefault(r["host"], {})
        if meter.get("gun") != today:
            meter.update(gun=today, n=0)
        daily, gap = limits(r["host"])
        if meter["n"] >= daily or now - float(meter.get("son", 0)) < gap:
            raise ValueError(paths.msg("e_obs_rate"))
        meter["n"] += 1
        meter["son"] = now
        r.update(durum={"okundu": "okundu", "yok": "okundu"}.get(state, "durdu"), sonuc=state, bitti=paths.now())
        if state in ("captcha", "giris_yok"):
            meter["durdu"] = today  # handed back to the person; nothing is worked around
        row = None
        if state == "okundu":
            row = {
                "id": r["id"],
                "zaman": paths.now(),
                "url": r["url"],
                "site": r["host"],
                "kaynak": "Oturum " + r["host"],
                "linkler": [str(u)[:300] for u in (req.get("linkler") or [])][:10],
                "sayim": {str(k): int(v) for k, v in (req.get("sayim") or {}).items() if str(v).isdigit()},
                "baslik": "",  # no post text, no names
                # reactions on the page, as counts and topic phrases only (talep / sikayet / ovgu), never who said it
                "tepki": {
                    k: int(v)
                    for k, v in (req.get("tepki") or {}).items()
                    if k in ("talep", "sikayet", "ovgu") and str(v).isdigit()
                },
                "tepki_konulari": [str(t)[:80] for t in (req.get("tepki_konulari") or [])][:10],
            }
            paths.append_jsonl(paths.kok("durum", "gozlemler.jsonl"), [row])
        paths.write_json(_qfile(), q)
        return {"ok": True, "durum": r["durum"]}


def summary() -> dict[str, Any]:
    q = load()
    hosts = sorted({r["host"] for r in q["kayitlar"]})
    rows = []
    for h in hosts:
        c = card_for(h)
        rows.append(
            {
                "host": h,
                "bekleyen": sum(1 for r in q["kayitlar"] if r["host"] == h and r["durum"] == "bekliyor"),
                "okunan": sum(1 for r in q["kayitlar"] if r["host"] == h and r["durum"] == "okundu"),
                "onay": (c or {}).get("durum", ""),
                "durdu": q["sayac"].get(h, {}).get("durdu") == date.today().isoformat(),
            }
        )
    daily, gap = limits()
    return {"siteler": rows, "gunluk": daily, "aralik_sn": gap, "suruculer": list(DRIVERS), "haric": never()}
