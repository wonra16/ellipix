"""Learning profile (RADAR-3 2.3, 2.4, 4.2): explainable counters, no model training.

Signals live in <kok>/durum/isaretler.jsonl (one line each, never rewritten): skip (reason required), save, watch,
worked (the card became content / a plan / a job / a deep review), dispute (one criterion too high / too low),
forget (the person removes what the Radar learned about a source), liked / not liked (thumbs under an answer
on the phone). Mutes live in <veri>/konular.json "sessiz".
The scan uses the counters only after 20 signals ("I do not know you yet" before that).
"""

from __future__ import annotations

import json
import math
import time
from datetime import date, timedelta
from typing import Any

import paths

WEIGHT = {"ise_yaradi": 3.0, "kaydet": 2.0, "izle": 2.0, "ac": 0.5, "begendi": 1.0, "begenmedi": -1.0}
SKIP_REASONS = ("zaten_biliyordum", "alanim_degil", "kanit_zayif", "bayat", "baska")
SKIP_WEIGHT = {"alanim_degil": -2.0, "kanit_zayif": -1.0}
KINDS = (*WEIGHT, "atla", "itiraz", "unut")
CRITERIA = ("alaka", "kanit", "tazelik", "uygulanabilirlik", "firsat")
MIN_SIGNALS = 20
DECAY = 0.9  # per month


def _file() -> str:
    return paths.kok("durum", "isaretler.jsonl")


def signals() -> list[dict[str, Any]]:
    try:
        with open(_file(), encoding="utf-8") as f:
            rows = [json.loads(s) for s in f if s.strip()]
    except (OSError, ValueError):
        rows = []
    return rows + _desk_reactions()


def _desk_reactions() -> list[dict[str, Any]]:
    """The desk's own card answers (veri/ayarlar_v2.json radar_profil.tepkiler, WS-4 route /api/v2/radar-tepki) count
    in the same profile, so one card works whichever route wrote the answer (read only here)."""
    cards = ((paths.read_json(paths.veri("ayarlar_v2.json"), {}) or {}).get("radar_profil") or {}).get("tepkiler") or {}
    out = []
    for cid, t in cards.items():
        kind = {"izle": "izle", "atla": "atla"}.get(str(t.get("tur")), "")
        if kind:
            out.append(
                {
                    "zaman": str(t.get("tarih", "")) or paths.now(),
                    "tur": kind,
                    "kart": str(cid),
                    "koken": "",
                    "kaynak": "",
                    "baslik": str(t.get("baslik", "")),
                    **({"neden": "baska"} if kind == "atla" else {}),
                }
            )
    return out


def record(req: dict[str, Any]) -> dict[str, Any]:
    kind = str(req.get("tur", ""))
    if kind not in KINDS:
        raise ValueError(paths.msg("e_signal"))
    row = {
        "zaman": paths.now(),
        "tur": kind,
        "kart": str(req.get("kart", ""))[:40],
        "koken": str(req.get("koken", ""))[:120],
        "kaynak": str(req.get("kaynak", ""))[:120],
        "baslik": str(req.get("baslik", ""))[:160],
    }
    if kind == "atla":
        if req.get("neden") not in SKIP_REASONS:
            raise ValueError(paths.msg("e_skip_reason"))
        row["neden"] = req["neden"]
    if kind == "itiraz":
        if req.get("olcut") not in CRITERIA or req.get("yon") not in ("yuksek", "dusuk"):
            raise ValueError(paths.msg("e_dispute"))
        row["olcut"], row["yon"] = req["olcut"], req["yon"]
    if kind == "unut" and not row["koken"]:
        raise ValueError(paths.msg("e_value_empty"))
    paths.append_jsonl(_file(), [row])
    return row


def profile(rows: list[dict[str, Any]] | None = None, today: date | None = None) -> dict[str, Any]:
    """{n, ready, koken: {origin: net weight}, gizli: card ids skipped, itiraz: {card: {criterion: +-3}}}."""
    rows = signals() if rows is None else rows
    today = today or date.today()
    net: dict[str, float] = {}
    hidden: set[str] = set()
    disputes: dict[str, dict[str, int]] = {}
    forgotten: dict[str, str] = {}
    for r in rows:
        if r["tur"] == "unut":
            forgotten[r["koken"]] = r["zaman"]
    n = 0
    for r in rows:
        k = r.get("koken") or ""
        if r["tur"] == "unut":
            continue
        n += 1
        try:
            months = (today - date.fromisoformat(r["zaman"][:10])).days / 30
        except ValueError:
            months = 0
        w = WEIGHT.get(r["tur"], 0.0)
        if r["tur"] == "atla":
            hidden.add(r["kart"])
            w = SKIP_WEIGHT.get(r.get("neden", ""), 0.0)
        if r["tur"] == "itiraz":
            disputes.setdefault(r["kart"], {})[r["olcut"]] = -3 if r["yon"] == "yuksek" else 3
            if r["olcut"] == "kanit" and r["yon"] == "yuksek":
                w = -1.0
        if k and w and r["zaman"] > forgotten.get(k, ""):
            net[k] = net.get(k, 0.0) + w * DECAY**months
    return {"n": n, "ready": n >= MIN_SIGNALS, "koken": net, "gizli": sorted(hidden), "itiraz": disputes}


def nudge(origin: str, prof: dict[str, Any]) -> int:
    """Relevance shift for a source's cards: -3..+3, only once the Radar knows the person."""
    if not prof.get("ready"):
        return 0
    v = prof["koken"].get(origin, 0.0)
    return max(-3, min(3, int(math.copysign(math.floor(abs(v) / 2), v))))


# ---------------------------------------------------------------- mutes (<veri>/konular.json "sessiz")
def mute(topics_state: dict[str, Any], key: str, days: int, why: str = "", who: str = "") -> dict[str, Any]:
    if not key:
        raise ValueError(paths.msg("e_value_empty"))
    if days not in (0, 7, 30):
        raise ValueError(paths.msg("e_mute_days"))
    until = "" if days == 0 else (date.today() + timedelta(days=days)).isoformat()
    m = topics_state.setdefault("sessiz", {})
    m[key] = {"bitis": until, "neden": why, "kim": who, "tarih": paths.now()}
    return m[key]


def unmute(topics_state: dict[str, Any], key: str) -> None:
    """Ends a mute today; the record stays (nothing is deleted)."""
    m = (topics_state.get("sessiz") or {}).get(key)
    if m:
        m["bitis"] = (date.today() - timedelta(days=1)).isoformat()
        m["acildi"] = paths.now()


def muted(topics_state: dict[str, Any], today: str | None = None) -> dict[str, dict[str, Any]]:
    today = today or time.strftime("%Y-%m-%d")
    return {k: v for k, v in (topics_state.get("sessiz") or {}).items() if not v.get("bitis") or v["bitis"] >= today}
