"""Notification rules ("Calm" mode), one source for both modes: the cloud outbox (rota_api.notify) and the
desk's own quiet hours (kural_motoru.quiet) call these functions.

Calm mode (decision K6 / V-#194): urgent, critical, approvals and questions go out at once; everything
else waits for the digest at 09:00 and 18:00; quiet hours 23:00-08:00. During quiet hours an urgent and a
critical message each have their own one-per-night pass (one does not use up the other); anything else
waits until the quiet hours end. Push: at most 3 instant messages a day (V-6.7), the rest go to the digest.
Broken preferences fall back to the defaults instead of muting everything (D5).

Pure functions: no I/O, no clock of their own (the caller passes ``at``).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

INSTANT = ("urgent", "critical", "approval", "question")
NIGHT_PASS = ("urgent", "critical")  # each kind its own pass per night
KINDS = (*INSTANT, "info", "digest")
DEFAULT_PREFS: dict[str, Any] = {
    "calm": True,
    "digest_times": ["09:00", "18:00"],
    "quiet": ["23:00", "08:00"],
    "push_daily_cap": 3,
    "tz": "Europe/Istanbul",
    "answerer": "none",  # who answers free messages from the phone (V-#205): none | agent
}


def _hhmm(value: Any) -> time | None:
    try:
        h, m = str(value).split(":")
        return time(int(h), int(m))
    except (ValueError, TypeError):
        return None


def normalize_prefs(raw: Any) -> dict[str, Any]:
    """Any broken value falls back to its default (D5: a bad preference must never silence the phone)."""
    p = dict(DEFAULT_PREFS)
    if not isinstance(raw, dict):
        return p
    if isinstance(raw.get("calm"), bool):
        p["calm"] = raw["calm"]
    times = raw.get("digest_times")
    if isinstance(times, list) and 1 <= len(times) <= 4 and all(_hhmm(t) for t in times):
        p["digest_times"] = sorted(str(t) for t in times)
    quiet = raw.get("quiet")
    if isinstance(quiet, list) and len(quiet) == 2 and all(_hhmm(t) for t in quiet):
        p["quiet"] = [str(quiet[0]), str(quiet[1])]
    cap = raw.get("push_daily_cap")
    if isinstance(cap, int) and not isinstance(cap, bool) and 0 <= cap <= 3:
        p["push_daily_cap"] = cap
    if raw.get("answerer") in ("none", "agent"):
        p["answerer"] = raw["answerer"]
    tz = raw.get("tz")
    if isinstance(tz, str):
        try:
            ZoneInfo(tz)
            p["tz"] = tz
        except (ZoneInfoNotFoundError, ValueError):
            pass
    return p


def local_now(prefs: dict[str, Any], at: datetime) -> datetime:
    return at.astimezone(ZoneInfo(prefs["tz"]))


def in_quiet(prefs: dict[str, Any], at_local: datetime) -> bool:
    start, end = (_hhmm(t) for t in prefs["quiet"])
    assert start and end  # normalize_prefs guarantees valid times
    t = at_local.time()
    return (start <= t or t < end) if start > end else (start <= t < end)


def quiet_end(prefs: dict[str, Any], at_local: datetime) -> datetime:
    end = _hhmm(prefs["quiet"][1])
    assert end
    candidate = at_local.replace(hour=end.hour, minute=end.minute, second=0, microsecond=0)
    return candidate if candidate > at_local else candidate + timedelta(days=1)


def night_key(prefs: dict[str, Any], at_local: datetime) -> str:
    """The night a quiet-hours moment belongs to (after midnight still counts as the evening before)."""
    end = _hhmm(prefs["quiet"][1])
    assert end
    day = at_local.date() - timedelta(days=1) if at_local.time() < end else at_local.date()
    return day.isoformat()


@dataclass(frozen=True)
class Decision:
    action: str  # send | hold | digest
    counter: str = ""  # which counter a successful send moves
    until: datetime | None = None


def decide(kind: str, channel: str, prefs: dict[str, Any], at: datetime, sent: dict[str, int]) -> Decision:
    """Pure rule. ``sent`` = counters already moved (key -> count), e.g. 'night:urgent:2026-10-21'."""
    p = normalize_prefs(prefs)
    at_local = local_now(p, at)
    if kind == "digest":
        return Decision("send", "digest:" + at_local.date().isoformat())
    if not p["calm"]:
        return Decision("send", "all:" + at_local.date().isoformat())
    if kind not in INSTANT:
        return Decision("digest")
    if in_quiet(p, at_local):
        if kind in NIGHT_PASS:
            key = f"night:{kind}:{night_key(p, at_local)}"
            if sent.get(key, 0) < 1:
                return Decision("send", key)
        return Decision("hold", until=quiet_end(p, at_local).astimezone(UTC))
    if channel == "push" and kind not in NIGHT_PASS:
        key = "push:" + at_local.date().isoformat()
        if sent.get(key, 0) >= p["push_daily_cap"]:
            return Decision("digest")
        return Decision("send", key)
    return Decision("send", "day:" + at_local.date().isoformat())
