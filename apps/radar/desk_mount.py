"""Radar inside the desk (apps/desk/server.py mounts this module, like the account module).

views(cfg)  -> the Radar section's live views computed from the data folder's files (no running owner desk needed):
               radar_onemli, radar_tarama, konular (+ cost, pioneers), gundem, radar_eklenti.
mine(path)  -> True for the Radar write routes below; handle(...) answers them.

Writes and scans run only in the person's own install (kind "local"/"yerel"); the sample and the owner's
read-only copy answer {"kapali": true} with an honest message. The browser-extension route is the only one that
accepts a foreign Origin, and only with the local extension key; it stores link + counts, never a person's name.
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import archive  # noqa: E402
import cost  # noqa: E402
import erisim  # noqa: E402
import gate  # noqa: E402
import insights  # noqa: E402
import learn  # noqa: E402
import nabiz  # noqa: E402
import outcomes  # noqa: E402
import paths  # noqa: E402
import provenance  # noqa: E402
import quick  # noqa: E402
import scale  # noqa: E402
import session  # noqa: E402
import stars  # noqa: E402
import topics  # noqa: E402
import xmasa  # noqa: E402
import xtopla  # noqa: E402
import yardim  # noqa: E402
from rota_shared import ortam  # noqa: E402

LOCAL = ("local", "yerel")
ROUTES = (
    "/api/radar-tara",
    "/api/v2/konu",
    "/api/v2/duzen/kaynak",
    "/api/v2/duzen/konu",
    "/api/v2/hizli-tarama",
    "/api/v2/radar/anla",
    "/api/v2/radar/gozlem",
    "/api/v2/radar/isaret",
    "/api/v2/radar/sessiz",
    "/api/v2/radar/oturum/is",
    "/api/v2/radar/oturum/sonuc",
    "/api/v2/radar/oturum/ayar",
    "/api/v2/radar/tarama-ajan",
    "/api/v2/radar/erisim",
    "/api/v2/radar/onizle",
    "/api/v2/radar/paket-ekle",
    "/api/v2/radar/derin/teklif",
    "/api/v2/radar/derin/baslat",
    "/api/v2/radar/derin/is",
    "/api/v2/radar/derin/ilerleme",
    "/api/v2/radar/kanal",
    "/api/v2/radar/arsiv",
    "/api/v2/radar/tuvale",
    "/api/v2/radar/technique",
    "/api/v2/radar/xmasa/ayar",  # #457 X desk: the wizard's answers
    # #457: prepare today now; the person's agent hands drafts back here (x_desk_prepare)
    "/api/v2/radar/xmasa/hazirla",
    "/api/v2/radar/xmasa/rapor",  # #457 X6: the day's report page (and PDF)
)
XMASA_OKU = "/api/v2/radar/xmasa"  # GET: the MCP read tools (x_desk_today, x_desk_drafts, x_desk_measure)
AGENT_POSTS = ("/api/v2/radar/xmasa/hazirla",)  # the only Radar write an agent reaches: it never posts anything
TOKEN_ROUTES = (
    "/api/v2/radar/gozlem",
    "/api/v2/radar/oturum/is",
    "/api/v2/radar/oturum/sonuc",
    "/api/v2/radar/derin/is",
    "/api/v2/radar/derin/ilerleme",
)
TOKEN_ROUTE = "/api/v2/radar/gozlem"  # noqa: S105 - a route, not a secret
OBS_HOSTS = ("x.com", "twitter.com", "youtube.com", "github.com")
PER_MINUTE, PER_DAY = 30, 300
RUN_HOURS = 2


def _env(cfg: dict[str, Any]) -> str:
    data = str(cfg["data"])
    roots = cfg.get("roots") or {}
    os.environ["RADAR_KOK"] = os.path.join(data, "radar")
    os.environ["RADAR_VERI"] = str(roots.get("veri") or os.path.join(data, "veri"))
    os.environ["RADAR_RAPOR"] = str(roots.get("raporlar") or os.path.join(data, "raporlar"))
    dil = paths.read_json(os.path.join(os.environ["RADAR_VERI"], "ayarlar_v2.json"), {}).get("dil")
    os.environ["RADAR_DIL"] = dil if dil in ("en", "tr") else "tr"  # hata avi O10: the desk's language (scan.profile)
    return os.environ["RADAR_KOK"]


def active(cfg: dict[str, Any]) -> bool:
    return bool(cfg.get("data")) and os.path.isdir(os.path.join(str(cfg["data"]), "radar")) and not cfg.get("live")


def serves(cfg: dict[str, Any]) -> bool:
    """True when handle() will run the request: an own install opens its radar/ folder on first use."""
    return cfg.get("kind") in LOCAL and bool(cfg.get("data")) and not cfg.get("live")


def mine(path: str) -> bool:
    return path in ROUTES


def token_path(path: str) -> bool:
    return path in TOKEN_ROUTES


def agent_post(path: str) -> bool:
    """Radar writes an agent may reach: the extension's key routes and the X desk's draft hand-back."""
    return path in TOKEN_ROUTES or path in AGENT_POSTS


# ---------------------------------------------------------------- views
def _latest(pattern: str, manual_ok: bool = True) -> str:
    files = sorted(p for p in glob.glob(paths.kok("durum", pattern)) if manual_ok or "-elle-" not in p)
    return files[-1] if files else ""


def card(x: dict[str, Any], ours: Any) -> dict[str, Any]:
    t = x.get("ilk_kaynak") or {}
    return {
        **{
            k: x.get(k)
            for k in (
                "id",
                "url",
                "kaynak",
                "etki",
                "aralik",
                "sinyal",
                "tartismali",
                "kume_say",
                "olcut",
                "koken",
                "ivme",
                "kacirilan",
                "nabiz",
            )
        },
        "puan2": x.get("puan"),
        "puan": x.get("model_puan"),
        "baslik": x.get("baslik"),
        "neden": "; ".join(x.get("kanit_satiri") or []),
        "satirlar": x.get("kanit_satiri") or [],
        "zayif": x.get("en_zayif"),
        "kanit": (t.get("ilk_gorulme") and f"{t.get('birincil') or x.get('url')} \u00b7 {t['ilk_gorulme']}") or "",
        "ilk_kaynak": x.get("ilk_kaynak"),  # only the strongest are traced; None = not looked yet
        "akibet": x.get("akibet"),
        "bizde": ours(x),
        "secim": x.get("_secim", ""),
        "itiraz": x.get("_itiraz") or {},
        "guvenlik": x.get("guvenlik") or "temiz",  # the gate verdict travels with the card (G-07)
    }


def today_seven(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    """At most 7 cards a day (RADAR-3 7, 9.1): 3 "look today", up to 2 "changed in a topic you follow",
    1 "off the beaten path", filled with the next strongest. Skipped cards and muted sources/topics are hidden;
    a disputed criterion is applied (+-3) and the score recomputed with the same scale and caps."""
    prof = learn.profile()
    state = topics.load()
    quiet = learn.muted(state)
    hidden = set(prof["gizli"])
    follow = [k for k in state["konular"] if k.get("durum") == "aktif" and k.get("tur") != "otopsi"]
    shown, n_quiet = [], 0
    for x in rows:
        if x.get("id") in hidden:
            continue
        koken = x.get("koken") or provenance.origin(x.get("url", ""))
        text = f"{x.get('baslik', '')} {x.get('url', '')}"
        if koken in quiet or any(k.startswith("konu-") and topics.blocked(text, v=_as_closed(state, k)) for k in quiet):
            n_quiet += 1
            continue
        fix = prof["itiraz"].get(x.get("id") or "")
        if fix and isinstance(x.get("olcut"), dict):
            crit = {k: [max(0, min(10, v + fix.get(k, 0)))] for k, v in x["olcut"].items()}
            p = scale.total(crit)
            if not x.get("birincil"):
                p = min(p, scale.CAP_NO_PRIMARY)
            x = {**x, "olcut": {k: v[0] for k, v in crit.items()}, "puan": int(round(p)), "_itiraz": fix}
        shown.append({**x, "koken": koken})
    shown.sort(key=lambda x: -(x.get("puan") or 0))
    pick: list[dict[str, Any]] = []

    def take(x: dict[str, Any], why: str) -> None:
        if len(pick) < 7 and all(p["id"] != x["id"] for p in pick):
            pick.append({**x, "_secim": why})

    for x in shown[:3]:
        take(x, "bugun")
    for k in follow:
        hit = next(
            (x for x in shown if topics.blocked(x.get("baslik", ""), v=_as_closed({"konular": [k]}, k["id"]))), None
        )
        if hit and sum(1 for p in pick if p["_secim"].startswith("konu")) < 2:
            take(hit, "konu:" + k["ad"])
    seen = {p.get("kaynak", "").split(":")[0].split(" [")[0] for p in pick}
    other = next((x for x in shown if x.get("kaynak", "").split(":")[0].split(" [")[0] not in seen), None)
    if other:
        take(other, "farkli")
    for x in shown:
        take(x, "guclu")
    ids = {p["id"] for p in pick}
    return pick, [x for x in shown if x["id"] not in ids], n_quiet


def _as_closed(state: dict[str, Any], kid: str) -> dict[str, Any]:
    """topics.blocked() matches closed topics; reuse it for 'does this text touch topic kid'."""
    k = next((dict(x) for x in state.get("konular", []) if x.get("id") == kid), None)
    return {"konular": [{**k, "durum": "iptal"}] if k else [], "kaynak_durum": {}}


def strongest(lang: str = "tr") -> dict[str, Any]:
    """Cards for "Strongest finds": product scan (puan3), else an imported owner scan (puan2), else the archive."""
    depo = paths.read_json(paths.veri("depo.json"), [])
    links = {str(z.get("link", "")).rstrip("/").lower(): z for z in depo if isinstance(z, dict) and z.get("link")}

    ids = {z.get("id"): z for z in depo if isinstance(z, dict)}

    def ours(x: dict[str, Any]) -> dict[str, Any] | None:
        m = re.search(r"\bd-\d+", str(x.get("akibet") or ""))  # the owner's outcome note names the card ("d-123")
        z = links.get(str(x.get("url", "")).rstrip("/").lower()) or (ids.get(m.group(0)) if m else None)
        return {"id": z["id"], "ad": str(z.get("ad", ""))[:90]} if z else None

    p3 = _latest("puan3-*.json")
    if p3:
        rows = [x for x in paths.read_json(p3, []) if not x.get("elendi")]
        spread: dict[str, int] = {}
        for x in rows:
            spread[str(x.get("puan"))] = spread.get(str(x.get("puan")), 0) + 1
        today, rest, quiet = today_seven(rows)
        name = os.path.basename(p3)
        return {
            "tarih": name[6:16],
            "dagilim": spread,
            "liste": [card(x, ours) for x in today],
            "diger": [card(x, ours) for x in rest[:20]],
            "sessizde": quiet,
            "olcek": "puan3",
        }
    p2 = _latest("puan2-*.json", manual_ok=False)
    if p2:
        rows = paths.read_json(p2, [])
        spread = {}
        for x in rows:
            if not x.get("elendi") and x.get("puan2") is not None:
                spread[str(x.get("puan2"))] = spread.get(str(x.get("puan2")), 0) + 1
        keep = ("id", "puan2", "puan", "url", "neden", "akibet", "kaynak", "etki", "kanit", "fikir", "tur")
        lst = sorted(rows, key=lambda x: (-(x.get("puan2") or 0), -(x.get("etki") or 0)))
        lst = [x for x in lst if (x.get("puan2") or 0) >= 9 and not x.get("elendi")][:12]
        return {
            "tarih": os.path.basename(p2)[6:16],
            "dagilim": spread,
            "liste": [
                {
                    **{k: x.get(k) for k in keep},
                    "baslik": x.get("tr_baslik") or str(x.get("baslik", ""))[:120],
                    "bizde": ours(x),
                }
                for x in lst
            ],
        }
    arch = sorted(glob.glob(paths.kok("arsiv", "20??-??-??.jsonl")))
    if arch:
        with open(arch[-1], encoding="utf-8") as f:
            rows = [json.loads(s) for s in f if s.strip()]
        lst = sorted(rows, key=lambda x: -(x.get("puan") or 0))
        return {
            "tarih": os.path.basename(arch[-1])[:10],
            "liste": [
                {
                    **{k: x.get(k) for k in ("id", "url", "neden", "akibet")},
                    "puan2": x.get("puan"),
                    "baslik": x.get("tr_baslik") or str(x.get("baslik", ""))[:120],
                }
                for x in lst
                if (x.get("puan") or 0) >= 8
            ][:12],
        }
    return {}


def scan_state() -> dict[str, Any]:
    lock, done = paths.kok("durum", ".elle_tarama"), paths.kok("durum", "tarama-bitti.txt")
    health = paths.read_json(paths.kok("durum", "kaynak-sagligi.json"), {})
    out: dict[str, Any] = {"uyarilar": health.get("uyarilar", []), "oturum": session.summary()}
    out["sirada"] = int(paths.read_json(paths.kok("durum", "elle-sira.json"), {}).get("bekleyen", 0))
    out["ilk_sor"] = os.path.exists(paths.kok("durum", "ilk-sor.txt")) and not paths.read_json(quick._file(), [])
    if os.path.exists(lock):
        finished = os.path.exists(done) and os.path.getmtime(done) > os.path.getmtime(lock)
        with open(lock, encoding="utf-8") as f:
            started = f.read()[:19]
        out.update(basladi=started, bitti=finished, calisiyor=scan_running(lock, done))
        if out["calisiyor"]:  # hata avi O9: step, total and the last run's length while it runs
            out["gecen"] = max(0, round(time.time() - os.path.getmtime(lock)))
            step = paths.read_json(paths.kok("durum", "tarama-ilerleme.json"), {})
            if step.get("toplam") and not step.get("bitti"):
                out["ilerleme"] = step
    return out


_AGENDA = [0.0]
_PULSE = [0.0]  # the 6/24/48 h re-measure is started at most every 30 min, only when a checkpoint is due


def _agenda_stale() -> bool:
    """Refresh the agenda in the background when older than 2 h (at most once in 10 min)."""
    p = paths.kok("durum", "gundem.json")
    old = not os.path.exists(p) or time.time() - os.path.getmtime(p) > 2 * 3600
    if old and time.time() - _AGENDA[0] > 600:
        _AGENDA[0] = time.time()
        return True
    return False


def known_as() -> dict[str, Any]:
    """ "How the Radar knows you": signal count, liked / disliked sources, active mutes (all editable)."""
    prof = learn.profile()
    ranked = sorted(prof["koken"].items(), key=lambda kv: -kv[1])
    state = topics.load()
    names = {k["id"]: k["ad"] for k in state["konular"]}
    return {
        "n": prof["n"],
        "gerekli": learn.MIN_SIGNALS,
        "sevilen": [{"koken": k, "deger": round(v, 1)} for k, v in ranked if v > 0][:6],
        "sevilmeyen": [{"koken": k, "deger": round(v, 1)} for k, v in reversed(ranked) if v < 0][:6],
        "sessiz": [{"anahtar": k, "ad": names.get(k, k), **v} for k, v in learn.muted(state).items()],
        "ilgi": paths.read_json(paths.kok("profil.json"), {}).get("ilgi", []),
    }


def extension_key() -> str:
    p = paths.kok("durum", "eklenti.json")
    d = paths.read_json(p, {})
    if not d.get("anahtar"):
        d = {"anahtar": secrets.token_urlsafe(24), "olusturma": paths.now()}
        paths.write_json(p, d)
    return str(d["anahtar"])


# hata avi O7: the first run's goals -> the Radar's interests (rules.json), so a fresh "video" desk scores video finds
GOAL_INTERESTS = {
    "video": ["video_modeli", "kurgu_otomasyon", "ses_muzik"],
    "content": ["video_modeli", "gorsel_duzenleme", "kurgu_otomasyon"],
    "design": ["gorsel_duzenleme", "3d_vfx", "stil_teknik"],
    "software": ["ajan_claude_mcp", "site_arac"],
    # research and business no longer imply AI-agent news (denetim 4); the person adds their own interest
    "research": [],
    "business": [],
}


SEED_GOALS = {"video", "content", "design", "software"}  # what seed/sources.json covers today (AI, video, code)


def prepare(
    cfg: dict[str, Any],
    starter: list[dict[str, Any]] | None = None,
    goals: list[str] | None = None,
    lang: str = "",
    hayal: str = "",
) -> bool:
    """A fresh install's Radar: its folder, the generic seed sources and the feeds picked in the first run.

    Without this the Radar stays off on a clean install (active() needs <data>/radar). Only RSS feeds are added
    here (account-free, read as they are); the seed pack covers the rest. True when the Radar is ready to scan."""
    if cfg.get("kind") not in LOCAL or cfg.get("live") or not cfg.get("data"):
        return False
    os.makedirs(os.path.join(str(cfg["data"]), "radar"), exist_ok=True)
    _env(cfg)
    p = topics.sources_file()
    if not os.path.isfile(p):
        with open(os.path.join(paths.CODE, "seed", "sources.json"), "rb") as f:
            seed = f.read()
        with open(p, "wb") as f:
            f.write(seed)
    prof = paths.kok("profil.json")
    ilgi = list(dict.fromkeys(i for g in goals or [] for i in GOAL_INTERESTS.get(g, [])))
    if not os.path.isfile(prof) and (ilgi or goals or lang in ("en", "tr")):  # the person's own profile is kept
        paths.write_json(
            prof,
            {
                **({"ilgi": ilgi} if ilgi else {}),
                **({"hedefler": list(goals)} if goals else {}),  # the one question's choices follow the goal
                **({"dil": lang} if lang in ("en", "tr") else {}),
            },
        )
    feeds = [s for s in starter or [] if s.get("kind") == "rss" and str(s.get("url", "")).startswith("https://")]
    for s in feeds:
        try:
            topics.add_source("rss", str(s["url"]), str(s.get("name") or ""))
        except ValueError:
            pass  # already there
    first = paths.kok("durum", "ilk-tarama.txt")
    if active(cfg) and not os.path.exists(first):  # denetim GECE 5: the first value in the first minutes, not tomorrow
        os.makedirs(os.path.dirname(first), exist_ok=True)
        with open(first, "w", encoding="utf-8") as f:
            f.write(paths.now())
        first_scan(goals or [], hayal, lang)
    return active(cfg)


def first_scan(goals: list[str], hayal: str, lang: str) -> str:
    """Denetim TUR6 16: the first value must fit the person's goal. The seed sources cover AI, video and code, so
    only those goals start the seed scan; anyone else gets a quick scan of their own words, and with no words the
    Radar asks first ("what should I start with?") instead of showing AI news to a doctor."""
    if goals and set(goals) <= SEED_GOALS:
        start_scan(lang)
        return "seed"
    if hayal.strip():
        _spawn("quick.py", quick.add(hayal.strip()[:300])["id"])
        return "quick"
    with open(paths.kok("durum", "ilk-sor.txt"), "w", encoding="utf-8") as f:
        f.write(paths.now())
    return "ask"


_DESK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "desk"))


def _masa() -> Any:
    if _DESK not in sys.path:
        sys.path.append(_DESK)  # the desk ships beside the Radar (brain.py reads its agent list the same way)
    from pano_core import teknik_masa  # noqa: PLC0415

    return teknik_masa


def techniques() -> list[dict[str, Any]]:
    m = _masa()
    rows = paths.read_json(paths.veri(m.AD + ".json"), [])
    return [m.goster(k, paths.today()) for k in sorted(rows, key=lambda k: bool(k.get("arsiv")))]


def technique(req: dict[str, Any]) -> dict[str, Any]:
    m = _masa()
    f = paths.veri(m.AD + ".json")
    rows = paths.read_json(f, [])
    if req.get("id"):
        k = m.degistir(rows, str(req["id"]), str(req.get("alan")), str(req.get("deger")))
    else:
        k = m.ekle(rows, req, paths.today())
    paths.write_json(f, rows)
    return m.goster(k, paths.today())


def views(cfg: dict[str, Any]) -> dict[str, Any]:
    if not active(cfg):
        return {}
    _env(cfg)
    summary = topics.summary()
    summary["maliyet"] = cost.estimate(summary["kaynaklar"])
    oncu = paths.read_json(paths.kok("durum", "oncu.json"), {})
    summary["oncu"] = (
        oncu.get("oneri", [])
        + [o for o in oncu.get("takip_oneri", []) if o["kaynak"] not in {x["kaynak"] for x in oncu.get("oneri", [])}][
            -10:
        ]
    )
    summary["profil"] = known_as()
    summary["paketler"] = [
        {"ad": p["ad"], "aciklama": p.get("aciklama", ""), "kaynak": len(p["kaynaklar"])} for p in insights.packs()
    ]
    summary["zaman"] = {}
    for k in [k for k in summary["konular"] if k.get("durum") == "aktif"][:10]:
        t = insights.timeline(k["id"])
        summary["zaman"][k["id"]] = {
            "olaylar": t["olaylar"][:12],
            "dunden_beri": t["dunden_beri"],
            "egri30": archive.curve(k["id"], 30),
            "egri90": archive.curve(k["id"], 90),
        }
    out = {
        "radar_onemli": strongest(),
        "radar_tarama": scan_state(),
        "konular": summary,
        "gundem": paths.read_json(paths.kok("durum", "gundem.json"), {}) or {"liste": [], "hata": []},
        "radar_haftalik": insights.weekly(),
        "radar_arsiv": archive.archive_days(60),
        "radar_kacirilan": stars.missed_list(
            paths.read_json(_latest("puan3-*.json"), []) if _latest("puan3-*.json") else []
        ),
        "radar_yarismalar": paths.read_json(paths.kok("durum", "yarismalar.json"), {}).get("liste", [])[:20],
        "radar_sonuc": outcomes.view(),
        "radar_derin": paths.read_json(paths.kok("durum", "derin-isler.json"), [])[-10:],
        "radar_kanal": (paths.read_json(paths.kok("durum", "kanal.json"), []) or [None])[-1],
        "radar_tarama_ajanlari": session.scan_agents(),
        # the session-copy switch (#410) and the optional SearXNG address
        "radar_erisim": {**erisim.settings(), "ar_var": os.path.exists(xtopla.agent_reach())},
        "radar_teknik": techniques(),
        "radar_bildirim": quick.notices(10),  # finished scans: the desk shows a notice on any screen
        "radar_ajan_durum": {
            r["id"]: quick.agent_state(r, os.environ.get("RADAR_DIL", "tr"))
            for r in paths.read_json(quick._file(), [])[-60:]
            if r.get("ajan")
        },
        "radar_olcusuz": not scale.profile_words(paths.read_json(paths.kok("profil.json"), {}), topics.load()),
        "radar_xmasa": xmasa.view(os.environ.get("RADAR_DIL", "tr")),  # #457 Radar > X desk
    }
    depo = paths.read_json(paths.veri("depo.json"), [])
    for c in out["radar_onemli"].get("liste", []):
        c["ne_olur"] = insights.what_next(c, depo)
    made = {  # a finding turned into a project is processed: the card says so and opens that project (hata avi Y1)
        str(p["kaynak"])[6:]: p
        for p in paths.read_json(paths.veri("projeler.json"), [])
        if isinstance(p, dict) and str(p.get("kaynak") or "").startswith("radar:") and p.get("durum") != "arsiv"
    }
    for c in out["radar_onemli"].get("liste", []) + out["radar_onemli"].get("diger", []):
        p = made.get(str(c.get("id")))
        if p:
            c["proje"] = {"id": p["id"], "ad": str(p.get("ad", ""))[:90]}
            c["akibet"] = c.get("akibet") or f"proje:{p['id']}"
    pulse = paths.read_json(paths.kok("durum", "nabiz.json"), {})
    for c in out["radar_onemli"].get("liste", []) + out["radar_onemli"].get("diger", []):
        c["olcum"] = nabiz.last(str(c.get("id")), pulse)  # newest 6/24/48 h checkpoint: count, per hour, change
    if cfg.get("kind") in LOCAL and _agenda_stale():
        _spawn("agenda.py")
    if cfg.get("kind") in LOCAL and time.time() - _PULSE[0] > 1800 and nabiz.due():
        _PULSE[0] = time.time()
        _spawn("nabiz.py")
    if cfg.get("kind") in LOCAL:  # #457 X3: the X desk's morning run and the 48 h / 7 d measures, when due
        for what in xmasa.due():
            _spawn("xmasa.py", what)
    if cfg.get("kind") in LOCAL:
        out["radar_eklenti"] = {"anahtar": extension_key(), "klasor": os.path.join(HERE, "extension")}
    return out


# ---------------------------------------------------------------- writes
def _kod(path: str) -> str:
    """Our own code ships as .pyc in the packages (#310): the .py here in the repository, the .pyc beside it there."""
    return path if os.path.exists(path) or not os.path.exists(path + "c") else path + "c"


def _pid_alive(pid: int) -> bool:
    if sys.platform == "win32":
        import ctypes

        k = ctypes.windll.kernel32  # type: ignore[attr-defined]
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def scan_running(lock: str, done: str) -> bool:
    """A manual scan holds the button while its process lives (at most RUN_HOURS); a scan that died (closed laptop,
    killed process) frees it at once instead of leaving "Radar is running" for hours (23 Eki #18)."""
    if not os.path.exists(lock) or time.time() - os.path.getmtime(lock) >= RUN_HOURS * 3600:
        return False
    if os.path.exists(done) and os.path.getmtime(done) > os.path.getmtime(lock):
        return False
    with open(lock, encoding="utf-8") as f:
        parts = f.read().split()
    return not (len(parts) > 1 and parts[1].isdigit()) or _pid_alive(int(parts[1]))


RADAR_SIRLAR = ("RADAR_OPENALEX_KEY",)  # the scan's own key (collect._openalex): passed to it by name, d9


def _spawn(script: str, *args: str) -> int:
    os.makedirs(paths.kok("durum"), exist_ok=True)  # a fresh install has radar/ only
    log = open(paths.kok("durum", "son-calisma.log"), "a", encoding="utf-8")  # noqa: SIM115 - handed to the child
    return subprocess.Popen(  # noqa: S603 - fixed interpreter and our own script; the data folder comes from the desk config
        [sys.executable, "-I", _kod(os.path.join(HERE, script)), *args],
        cwd=paths.root(),
        env=ortam.temiz(kendi=True, gecir=RADAR_SIRLAR),  # d9: our settings and the radar's own keys only
        stdout=log,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
    ).pid


def agenda_id(title: str) -> str:
    """The desk's id for an agenda item (radar.js gdKimlik): 31-hash over UTF-16 units, base 36, prefixed "gd-"."""
    h, raw = 0, str(title).encode("utf-16-le")
    for i in range(0, len(raw), 2):
        h = (h * 31 + int.from_bytes(raw[i : i + 2], "little")) & 0xFFFFFFFF
    d = ""
    while True:
        h, r = divmod(h, 36)
        d = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + d
        if not h:
            return "gd-" + d


def _agenda_card(card_id: str) -> dict[str, Any] | None:
    """An agenda item as a finding for Kullan (yazi turu): its words stay data (radar_proje "kaynaktan")."""
    for x in paths.read_json(paths.kok("durum", "gundem.json"), {}).get("liste", []):
        if isinstance(x, dict) and agenda_id(x.get("baslik", "")) == card_id:
            news = [h for h in x.get("haberler", []) if isinstance(h, dict)]
            url = (news[0].get("link") if news else "") or x.get("link", "")
            ozet = " / ".join(str(h.get("baslik", "")) for h in news[:2])
            return {"id": card_id, "baslik": x.get("baslik", ""), "url": url, "ozet": ozet, "koken": "gundem"}
    return None


def find_card(card_id: str) -> dict[str, Any]:
    if card_id.startswith("gd-"):
        agenda = _agenda_card(card_id)
        if agenda is None:
            raise ValueError(paths.msg("e_card_gone"))
        return agenda
    # the Radar shows puan3 cards, or puan2 ones when a desk has only those (an imported desk, 23 Eki #3): look in both
    rows = [c for f in (_latest("puan3-*.json"), _latest("puan2-*.json")) if f for c in paths.read_json(f, [])]
    card = next((c for c in rows if isinstance(c, dict) and c.get("id") == card_id), None)
    if card is None:
        raise ValueError(paths.msg("e_card_gone"))
    return card


def card_for(cfg: dict[str, Any], card_id: str) -> dict[str, Any]:
    """One finding for the desk's own routes (Tur 2a step 7 "Projeye cevir"); only the person's own install."""
    if cfg.get("kind") not in LOCAL or not active(cfg):
        raise PermissionError(paths.msg("d_ornek" if cfg.get("yerel_ornek") else "d_off"))
    _env(cfg)
    card = find_card(card_id)
    learn.record({"tur": "kaydet", "kart": card_id, "koken": card.get("koken", ""), "baslik": card.get("baslik", "")})
    return card


def to_canvas(card_id: str, project: str) -> dict[str, Any]:
    card = find_card(card_id)
    projects = [p for p in paths.read_json(paths.veri("projeler.json"), []) if isinstance(p, dict)]
    pid = (
        project
        or next((p["id"] for p in projects if p.get("id") == "p-gelen"), "")
        or next((p["id"] for p in projects if p.get("durum") not in ("arsiv", "tuttu", "tutmadi")), "")
    )
    if not pid:
        raise ValueError(paths.msg("e_no_project"))
    title = f"{(card.get('tr_baslik') or card.get('baslik') or '')[:150]} \u00b7 {card.get('url', '')}"[:300]
    rec = {
        "id": "prp-radar-" + secrets.token_hex(4),
        "ops": [{"op": "add", "title": title, "stage": 0}],
        "sonuc": [{"i": 0, "op": "add", "ok": True, "why": None}],
        "kimden": "radar",
        "bitis": (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() + 7 * 86400))),
        "durum": "bekliyor",
        "anchor": {"project_id": pid},
        "reason": "Radar",
    }
    rows = paths.read_json(paths.veri("tuval_oneriler.json"), [])
    rows.append(rec)
    paths.write_json(paths.veri("tuval_oneriler.json"), rows)
    learn.record({"tur": "kaydet", "kart": card_id, "koken": card.get("koken", ""), "baslik": card.get("baslik", "")})
    return {"oneri": rec["id"], "proje": pid}


def _key_ok(headers: Any) -> None:
    auth = str(headers.get("Authorization", ""))
    if not secrets.compare_digest(auth.removeprefix("Bearer ").strip(), extension_key()):
        raise PermissionError(paths.msg("e_token"))


def _observe(req: dict[str, Any], headers: Any) -> dict[str, Any]:
    _key_ok(headers)
    url = provenance.clean_url(str(req.get("url", "")))
    host = re.sub(r"^(www\.|m\.)", "", url.split("/")[2].lower()) if url.startswith(("http://", "https://")) else ""
    if not host:
        raise ValueError(paths.msg("e_obs_empty"))
    if host not in OBS_HOSTS:
        raise PermissionError(paths.msg("e_obs_host"))
    meter = paths.read_json(paths.kok("durum", "gozlem-sayac.json"), {})
    minute, day = time.strftime("%Y-%m-%dT%H:%M"), time.strftime("%Y-%m-%d")
    if meter.get(minute, 0) >= PER_MINUTE or meter.get(day, 0) >= PER_DAY:
        raise ValueError(paths.msg("e_obs_rate"))
    meter = {k: v for k, v in meter.items() if k.startswith(day)}
    meter[minute], meter[day] = meter.get(minute, 0) + 1, meter.get(day, 0) + 1
    paths.write_json(paths.kok("durum", "gozlem-sayac.json"), meter)
    text = str(req.get("metin", ""))[:4000]
    counts = {k: int(v) for k, v in (req.get("sayim") or {}).items() if str(k).isidentifier() and str(v).isdigit()}
    social = host in ("x.com", "twitter.com")
    row = {
        "id": hashlib.sha1(url.encode()).hexdigest()[:16],  # noqa: S324 - an id
        "zaman": paths.now(),
        "url": url,
        "site": host,
        "linkler": [u for u in provenance.links(text) if host not in u][:10],
        "sayim": dict(list(counts.items())[:6]),
        # the post text itself is not kept for social sites (link + counts + our own summary only)
        "baslik": "" if social else gate.mask(re.sub(r"@\w{2,}", "@\u2026", str(req.get("baslik", ""))))[:200],
        "guvenlik": gate.check(text)["karar"],
    }
    paths.append_jsonl(paths.kok("durum", "gozlemler.jsonl"), [row])
    return {"ok": True, "mesaj": paths.msg("obs_saved")}


def understand(req: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:
    """scale.understand with the person's context (saved intents, first-run goals, the goal card's purpose), so
    the one question offers a lawyer N11 and a researcher N9, not one fixed list."""
    prof: dict[str, Any] = {}
    if active(cfg):
        _env(cfg)
        prof = paths.read_json(paths.kok("profil.json"), {})
    hedef = req.get("hedef") if isinstance(req.get("hedef"), dict) else {}
    words = str(req.get("metin", ""))[:4000]
    lang = str(req.get("dil") or prof.get("dil") or "tr")
    niyet = str(req.get("niyet") or "")  # the person's pick (or "aynen") shapes the preview, never the box
    niyet = niyet if niyet == quick.AS_WRITTEN or niyet.startswith("N") else ""
    help_ = yardim.helpers(words, prof, niyet, hedef, lang)
    return {**scale.understand(words, context=scale.context_intents(prof, hedef)), **help_}


def settings_mark() -> str:
    """What a manual scan depends on (profile and sources): the same mark means a second run would repeat it."""
    files = (paths.kok("profil.json"), topics.sources_file())
    return "|".join(f"{os.path.getmtime(f):.0f}" if os.path.exists(f) else "-" for f in files)


def start_scan(page: str = "") -> dict[str, Any]:
    """The big scan, right now: never refused for a schedule (the night scan only warms what is there). While one
    runs, one more waits with its own settings and starts when it ends (denetim GECE 15). Pressing again with the
    same settings adds nothing (the same sources would be read twice); a leftover line from a crash is cleared."""
    lock, done = paths.kok("durum", ".elle_tarama"), paths.kok("durum", "tarama-bitti.txt")
    q = paths.kok("durum", "elle-sira.json")
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    mark = settings_mark()
    if scan_running(lock, done):
        running = paths.read_json(paths.kok("durum", "elle-ayar.json"), {}).get("ayar")
        waiting = paths.read_json(q, {})
        if mark == running and not waiting.get("bekleyen"):
            return {"ok": True, "zaten": True}
        paths.write_json(q, {"bekleyen": 1, "ayar": mark, "dil": page, "zaman": paths.now()})
        return {"ok": True, "sirada": 1}
    paths.write_json(q, {"bekleyen": 0, "zaman": paths.now()})  # nothing runs: an old count is stale
    paths.write_json(paths.kok("durum", "elle-ayar.json"), {"ayar": mark, "zaman": paths.now()})
    with open(lock, "w", encoding="utf-8") as f:
        f.write(paths.now())
    if page in ("en", "tr"):
        os.environ["RADAR_DIL"] = page  # hata avi O10: the scan writes in the language the person reads
    pid = _spawn("scan.py", "--elle")
    with open(lock, "w", encoding="utf-8") as f:
        f.write(f"{paths.now()} {pid}")  # the button comes back as soon as this process is gone
    return {"ok": True}


def xmasa_handle(
    path: str, req: dict[str, Any], cfg: dict[str, Any], lang: str, headers: Any, insan: bool = True
) -> tuple[int, dict[str, Any]]:
    """#457 X desk writes. Errors come back in the page's language; nothing here can post to X."""
    try:
        if path == "/api/v2/radar/xmasa/ayar":
            xmasa.ayarla(req)
            return 200, {"ok": True, "xmasa": xmasa.view(lang)}
        if path == "/api/v2/radar/xmasa/hazirla":
            # drafts, translations or "what they did" sentences written by the person's own agent
            if req.get("taslaklar") or req.get("ceviriler") or req.get("ne_yapti"):
                return 200, {"ok": True, "data": xmasa.ajan_teslim(req)}
            if not insan:  # Tur 14 audit: only the person's "Prepare now" collects again; an agent reads the day
                return 200, {"ok": True, "data": {"durum": xmasa.gun_oku(xmasa.son_gun()).get("durum") or "yok"}}
            if not xmasa.kurulu():
                return 200, {"ok": False, "hata": paths.msg("x_gun_yok", lang), "data": {"durum": "kurulum"}}
            if xmasa.masa() is None:
                return 200, {"ok": False, "hata": paths.msg("x_paket_yok", lang), "data": {"durum": "paket_yok"}}
            if not xmasa.calisiyor():
                _spawn("xmasa.py", "gun")
            return 200, {"ok": True, "data": {"durum": "calisiyor"}}
        if path == "/api/v2/radar/xmasa/rapor":
            gun = str(req.get("gun") or xmasa.son_gun())
            page = xmasa.rapor_sayfa(gun, lang)
            folder = os.path.join(xmasa.gun_dir(gun), "rapor")
            os.makedirs(folder, exist_ok=True)
            html_path = os.path.join(folder, f"x-masasi-{gun}.html")
            with open(html_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(page)
            pdf = None
            if req.get("pdf"):
                from pathlib import Path  # noqa: PLC0415

                from pano_core import yapim  # noqa: PLC0415 - the desk's production-file engine prints the PDF

                out = yapim.pdf_yaz(Path(html_path), Path(html_path).with_suffix(".pdf"))
                pdf = str(out) if out else None
            return 200, {"ok": True, "sayfa": page, "html": html_path, "pdf": pdf}
    except ValueError as e:
        return 400, {"ok": False, "hata": paths.msg(str(e), lang)}
    return 404, {}


def xmasa_shared(cfg: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """X5: the person's shared post as one measure row and the words of its project card (the desk writes the card
    through its store, pano_core/xmasa_proje.py). Off where the Radar does not run; errors in the page's language."""
    lang = str(req.get("dil") or "tr")
    if not serves(cfg):
        raise PermissionError(paths.msg("d_off", lang))
    os.makedirs(os.path.join(str(cfg["data"]), "radar"), exist_ok=True)
    _env(cfg)
    try:
        row = xmasa.paylasildi(req)
    except ValueError as e:
        raise ValueError(paths.msg(str(e), lang)) from e
    words = {k: paths.msg(m, lang, adres=row["url"].split("/status/")[-1]) for k, m in
             (("proje", "x_p_ad"), ("kart", "x_p_kart"), ("o48", "x_p_o48"), ("o7", "x_p_o7"))}  # fmt: skip
    return {"satir": row, "metin": words}


def xmasa_read(cfg: dict[str, Any], bolum: str) -> tuple[int, dict[str, Any]]:
    """GET for the MCP read tools; off in a copy where the Radar is off, with its honest message."""
    if not active(cfg) and not serves(cfg):
        pending = {"code": "PENDING", "message": "The X desk runs in the person's own install."}
        return 200, {"ok": False, "error": pending}
    if serves(cfg):
        os.makedirs(os.path.join(str(cfg["data"]), "radar"), exist_ok=True)
    _env(cfg)
    return 200, {"ok": True, "data": xmasa.ajan_oku(bolum if bolum in ("bugun", "taslaklar", "olcum") else "bugun")}


def handle(
    path: str, req: dict[str, Any], cfg: dict[str, Any], headers: Any, insan: bool = True
) -> tuple[int, dict[str, Any]]:
    """(status, body). Errors the desk shows are message texts. ``insan``: the desk's own word on who asks (the
    server passes it; an agent's x_desk_prepare without drafts never starts a new collection)."""
    page = str(req.get("dil") or (headers.get("X-Rota-Dil") if headers is not None else "") or "")  # O10
    lang = page or "tr"
    if path == "/api/v2/radar/anla":  # R1: "understood as" line or one question; rules only, nothing written, so
        return 200, {"ok": True, **understand(req, cfg)}  # it answers when the Radar is off
    if (
        cfg.get("kind") in LOCAL and cfg.get("data") and not cfg.get("live")
    ):  # own install: Radar is on (hata avi #4/#5)
        os.makedirs(os.path.join(str(cfg["data"]), "radar"), exist_ok=True)
    if cfg.get("kind") not in LOCAL or not active(cfg):
        off = paths.msg("d_ornek" if cfg.get("yerel_ornek") else "d_off", lang)  # the sample on this computer
        if path in TOKEN_ROUTES:
            return 403, {"hata": off}
        return 200, {"ok": False, "kapali": True, "hata": off}
    _env(cfg)
    who = "sen \u00b7 Ellipix"
    try:
        if path == TOKEN_ROUTE:
            return 200, _observe(req, headers)
        if path == "/api/v2/radar/oturum/is":  # the person's own agent asks what it may read now
            _key_ok(headers)
            # "atanan": the agent the person picked for own-session reading (Radar > Sources); others leave it
            out = {"ok": True, "isler": session.work(), "kurallar": paths.msg("s_rules", lang)}
            return 200, {**out, "atanan": session.scan_agents()["oturum"]}
        if path == "/api/v2/radar/oturum/sonuc":
            _key_ok(headers)
            return 200, session.report(req)
        if path == "/api/radar-tara":
            return 200, start_scan(page)
        if path == "/api/v2/konu":
            if req.get("islem") == "ekle":
                k = topics.add_topic(
                    req.get("ad", ""), req.get("anahtar", ""), req.get("durum", "aktif"), req.get("neden", ""), who
                )
                return 200, {"ok": True, "konu": k}
            return 200, {
                "ok": True,
                "konu": topics.set_state(
                    str(req.get("id", "")), str(req.get("durum", "")), str(req.get("neden", "")), who
                ),
            }
        if path == "/api/v2/duzen/konu":
            return 200, {"ok": True, "konu": topics.edit_topic(str(req.get("id", "")), req.get("anahtar", ""), who)}
        if path == "/api/v2/duzen/kaynak":
            key = topics.add_source(
                str(req.get("tur", "")),
                str(req.get("deger", "")),
                str(req.get("ad", "")),
                str(req.get("bolge", "")),
                who,
            )
            return 200, {"ok": True, "anahtar": key}
        if path == "/api/v2/radar/isaret":
            row = learn.record(req)
            if row["tur"] in ("izle", "kaydet", "ise_yaradi"):
                card = next(
                    (c for c in paths.read_json(_latest("puan3-*.json"), []) if c.get("id") == row["kart"]), None
                )
                if card:
                    outcomes.track(card)  # T4: from now on "did it catch on" is followed
            topics.log_change(
                row["kart"] or row["koken"],
                row["baslik"] or row["koken"],
                "radar isareti",
                "",
                row["tur"],
                who,
                row.get("neden", ""),
            )
            return 200, {"ok": True}
        if path == "/api/v2/radar/sessiz":
            key, state = str(req.get("anahtar", "")), topics.load()
            if req.get("ac"):
                learn.unmute(state, key)
            else:
                learn.mute(state, key, int(req.get("gun", 7)), str(req.get("neden", "")), who)
            topics.save(state)
            topics.log_change(key, key, "sessize alma", "", "acildi" if req.get("ac") else req.get("gun", 7), who)
            return 200, {"ok": True}
        if path == "/api/v2/radar/tarama-ajan":
            return 200, {"ok": True, "tarama_ajanlari": session.set_scan_agents(req)}
        if path == "/api/v2/radar/erisim":  # one click: session copy on/off (#410), SearXNG address
            keep = ("oturum_kopyasi", "tarayici", "searxng")  # the Agent Reach command is set on this computer only
            out = erisim.set_settings({k: req[k] for k in keep if k in req})
            return 200, {"ok": True, "erisim": {**out, "ar_var": os.path.exists(xtopla.agent_reach())}}
        if path == "/api/v2/radar/oturum/ayar":
            return 200, {"ok": True, **session.set_limits(int(req.get("gunluk", 30)), int(req.get("aralik_sn", 20)))}
        if path == "/api/v2/radar/onizle":
            return 200, {"ok": True, **insights.preview(str(req.get("tur", "")), str(req.get("deger", "")))}
        if path == "/api/v2/radar/paket-ekle":
            return 200, {"ok": True, "eklenen": insights.add_pack(str(req.get("ad", "")), who)}
        if path == "/api/v2/radar/derin/teklif":
            return 200, {
                "ok": True,
                "teklif": insights.offer(
                    str(req.get("soru", "")), str(req.get("seviye", "standart")), bool(req.get("kendi_ajan", True))
                ),
            }
        if path == "/api/v2/radar/derin/baslat":  # the person's yes to the offer card (cap included)
            return 200, {"ok": True, "is": insights.start(str(req.get("id", "")))}
        if path == "/api/v2/radar/derin/is":  # the person's own agent picks up approved research
            _key_ok(headers)
            jobs = [
                j
                for j in paths.read_json(paths.kok("durum", "derin-isler.json"), [])
                if j["durum"] in ("sirada", "calisiyor")
            ]
            return 200, {"ok": True, "isler": jobs}
        if path == "/api/v2/radar/derin/ilerleme":
            _key_ok(headers)
            return 200, {
                "ok": True,
                **insights.progress(str(req.get("id", "")), int(req.get("harcanan", 0)), str(req.get("not", ""))),
            }
        if path == "/api/v2/radar/kanal":
            prof = paths.read_json(paths.kok("profil.json"), {})
            cid = str(req.get("kanal_id") or prof.get("kanal_id") or "")
            return 200, {"ok": True, "kanal": insights.channel(cid)}
        if path == "/api/v2/radar/arsiv":
            return 200, {"ok": True, "tarih": req.get("tarih"), "kartlar": archive.open_day(str(req.get("tarih", "")))}
        if path == "/api/v2/radar/technique":  # K37: a find becomes a technique card; a card's state changes here
            return 200, {"ok": True, "kart": technique(req)}
        if path == "/api/v2/radar/tuvale":  # #268 "Tuvale ekle": a ghost on the canvas; only the person applies it
            return 200, {"ok": True, **to_canvas(str(req.get("kart", "")), str(req.get("proje", "")))}
        if path.startswith("/api/v2/radar/xmasa/"):
            return xmasa_handle(path, req, cfg, lang, headers, insan)
        if path == "/api/v2/hizli-tarama":
            rec = quick.add(
                str(req.get("metin", "")),
                len(req.get("ekler") or []),
                str(req.get("niyet") or ""),
                req.get("hedef"),
                req.get("yalniz"),  # #126 "only these sources"
            )
            quick.save_images(rec["id"], req.get("ekler"))
            _spawn("quick.py", rec["id"])
            return 200, {"ok": True, "id": rec["id"]}
    except PermissionError as e:
        return 403, {"hata": str(e)}
    except KeyError:
        return 400, {"hata": paths.msg("e_value_empty", lang)}
    except ValueError as e:
        return 400, {"hata": str(e)}
    return 404, {}
