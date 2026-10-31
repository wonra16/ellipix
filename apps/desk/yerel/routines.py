"""Own install routines (Radar > Routines): the person's list lives in ``veri/rutinlerim.json`` and runs while the
desk is open (yerel.scheduler). Old routines from a folder import are only offered, paused; the person turns each
one on. A run that fell while the desk was closed runs once at the next start and says so.

What a routine does: ``radar`` presses the same "Run radar now" the Radar page has; one with an agent (``ajan``:
claude_code / codex / opencode) starts that agent headless in the routine's folder with its prompt, through the same
session machinery as a card (pano_core.dispatch: env allowlist, the connection's MCP entry and levels), and its answer
and end state become the routine's last run; one without an agent becomes a message in the person's agent inbox.
Ellipix runs "every day / on weekdays / at weekends / on chosen days at HH:MM" and "every hour"; any other frequency
(a monthly one, a cron it cannot read) is listed honestly and stays off.

"Bring my computer's routines" (``scan_machine``) only READS: Claude Desktop's own task list (its
scheduled-tasks.json: name, cron, on/off, folder; the prompt from ~/.claude/scheduled-tasks/*/SKILL.md) and Windows
Task Scheduler jobs whose action points into the person's own folders. Each becomes a routine here, switched off, with
the note that the old one is still on. What is not a routine is left out and counted: a disabled or one-time task,
and a Windows job that starts at logon or boot (a background service: it stays in Windows). Bringing again updates
the name and schedule and keeps the person's own choices (agent, folder, scope, on/off). Nothing is ever deleted:
"remove" moves a routine to the removed list, where it can be brought back.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pano_core.route_aliases import internal

from yerel.scheduler import Routine, Scheduler

NAME = "rutinlerim"  # not the old name: a folder import copies the old desk's routines file byte for byte (all on)
ROUTE = internal("/api/v2/layout/routine")  # the desk layout family keeps its old handler names
RADAR_ID = "gece-radar"  # the old desk's 07:30 scan has this id too, so the import offer and the ready one are one card
DAILY = {"her g\u00fcn", "herg\u00fcn", "her gun", "g\u00fcnl\u00fck", "gunluk", "every day", "daily"}
HOURLY = {"saatte bir", "her saat", "hourly", "every hour"}
WEEKDAYS = {"hafta i\u00e7i", "hafta ici", "weekdays", "every weekday"}
WEEKEND = {"hafta sonu", "weekend", "weekends"}
DAYSET = {"days", "chosen days"}  # with "weekdays": [0..6] (0 = Monday), e.g. a cron "0 10 * * 1,3,6"
DAY_BASED = DAILY | WEEKDAYS | WEEKEND | DAYSET
FIXED = ("xmasa",)  # the X desk's routine (drawn by the page) and the radar (is_radar) are turned off, never removed
AGENTS = ("claude_code", "codex", "opencode")  # the agent driver's CLI list (not imported here: tests stay light)
RUN_LIMIT_S = 2 * 3600  # an unattended agent run is stopped after this
OLD_KEYS = {"son_durum": "last_status", "eski_acik": "old_still_on"}  # saved under these names before Tur 25


def m(lang: str, key: str) -> str:
    from hesap.msg import t  # noqa: PLC0415 - product text lives in hesap/messages.json (source stays ASCII)

    return t("routine_" + key, lang)


def _frequency(r: dict[str, Any]) -> str:
    return " ".join(str(r.get("siklik") or "").lower().split())


def _weekdays(r: dict[str, Any]) -> frozenset[int]:
    got = r.get("weekdays")
    return frozenset(d for d in got if isinstance(d, int) and 0 <= d <= 6) if isinstance(got, list) else frozenset()


def plan(r: dict[str, Any]) -> str | None:
    """The scheduler's schedule for this routine, or None when Ellipix cannot run its frequency."""
    s = _frequency(r)
    if s in DAYSET and not _weekdays(r):
        return None
    if s in DAY_BASED and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(r.get("saat") or "")):
        return f"daily@{r['saat']}"
    return "hourly" if s in HOURLY else None


def days(r: dict[str, Any]) -> frozenset[int]:
    """The weekdays (0 = Monday) a daily routine runs on."""
    s = _frequency(r)
    if s in DAYSET:
        return _weekdays(r)
    return frozenset(range(5)) if s in WEEKDAYS else frozenset((5, 6)) if s in WEEKEND else frozenset(range(7))


def needs_time(r: dict[str, Any]) -> bool:
    """A day-based frequency with no time yet (an imported Claude Desktop task): the card asks for one."""
    return _frequency(r) in DAY_BASED and (_frequency(r) not in DAYSET or bool(_weekdays(r))) and plan(r) is None


def removable(r: dict[str, Any]) -> bool:
    built_in = is_radar(r) or (r.get("is") == "radar" and r.get("kaynak") != "sen")  # the ready or old desk radar
    return not built_in and r.get("id") not in FIXED


def is_radar(r: dict[str, Any]) -> bool:
    """An old routine that is the radar scan (the old desk's EkmekRadari task, the sample's morning radar)."""
    task = str(r.get("gorev")).lower()
    return r.get("id") == RADAR_ID or r.get("nabiz") == "radar" or task in ("radar", "ekmekradari")


def ready(lang: str) -> dict[str, Any]:
    """The morning radar every desk offers, paused, until the person turns it on."""
    r = {"id": RADAR_ID, "ad": m(lang, "radar_name"), "ne": m(lang, "radar_what")}
    return {**r, "siklik": "her g\u00fcn", "saat": "07:30"}


def offers(own: list[dict[str, Any]], imported: list[dict[str, Any]], lang: str) -> list[dict[str, Any]]:
    """Imported routines (system jobs left out) plus the ready morning radar, minus the ones the person already has."""
    have = {r.get("id") for r in own}
    rows = [r for r in imported if isinstance(r, dict) and r.get("id") and r.get("grup") != "sistem"]
    if not any(is_radar(r) for r in rows):  # the old desk's own radar scan wins over the ready one
        rows.insert(0, ready(lang))
    return [r for r in rows if r["id"] not in have]


def _last_due(sched: str, now: dt.datetime) -> dt.datetime:
    if sched == "hourly":
        return now.replace(minute=0, second=0, microsecond=0)
    hh, mm = (int(x) for x in sched[6:].split(":"))
    at = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    return at if at <= now else at - dt.timedelta(days=1)


def missed(r: dict[str, Any], now: dt.datetime) -> bool:
    """On and schedulable, and its last due time came after both its last run and the moment it was turned on."""
    sched = plan(r)
    if not r.get("aktif") or not sched:
        return False
    at = _last_due(sched, now)
    for _ in range(7):  # the last due time on one of its days
        if at.weekday() in days(r):
            break
        at -= dt.timedelta(days=1)
    since = max(str(r.get("son_kosu") or ""), str(r.get("acildi") or ""))
    return since < at.isoformat(timespec="seconds")


def _target(r: dict[str, Any]) -> str:
    """What the routine starts on this computer (claude:<task id> / windows:<task name>), for twins."""
    if r.get("target"):
        return str(r["target"])
    tur, gorev = str(r.get("tur") or ""), str(r.get("gorev") or "").lstrip("\\").lower()
    return f"{tur}:{gorev}" if tur in ("claude", "windows") and gorev else ""


def group(r: dict[str, Any]) -> str:
    """Where a routine came from, for the page's source filter: claude_desktop, windows or ellipix."""
    k = str(r.get("kaynak") or "")
    if k in ("claude_desktop", "windows"):
        return k
    t = _target(r).split(":", 1)[0]
    return {"claude": "claude_desktop", "windows": "windows"}.get(t, "ellipix")


FOLD = str.maketrans("\u00e7\u011f\u0131\u00f6\u015f\u00fc\u00e2\u00ee\u00fb", "cgiosuaiu")
NOISE = {"studyo", "wonra", "rotahq", "ellipix", "gunluk", "her", "gun"}


def _short(name: str) -> str:
    """A routine's name without case, accents, brackets and the house prefixes: twins share it."""
    s = re.sub(r"\([^)]*\)", " ", str(name).casefold().replace("\u0130".casefold(), "i").translate(FOLD))
    return " ".join(w for w in re.split(r"[^a-z0-9]+", s) if w and w not in NOISE)


def _keys(c: dict[str, Any]) -> set[str]:
    t, n = _target(c), _short(c.get("ad") or "")
    return {k for k in ("t:" + t if t else "", "n:" + n if n else "") if k}


def _twins(cards: list[dict[str, Any]]) -> None:
    """Obvious twins (the same Claude or Windows task, or the same name once the house prefixes are gone) get each
    other's names in "twins", so the person picks one; nothing is merged."""
    keys = [_keys(c) for c in cards]
    for i, c in enumerate(cards):
        same = [o for j, o in enumerate(cards) if j != i and keys[i] & keys[j]]
        c["twins"] = [{"id": o["id"], "ad": o.get("ad"), "group": o.get("group")} for o in same]


def view(
    own: list[dict[str, Any]], imported: list[dict[str, Any]], lang: str, sched: Scheduler | None
) -> list[dict[str, Any]]:
    """The cards Radar > Routines draws: the person's own first, then the paused offers; a removed one carries
    "removed" (the page lists it at the bottom). Flags, not sentences: the page words them in the language it reads
    (a GET does not carry the page's language)."""
    out = []
    for saved in own:
        r = dict(saved)
        for old, new in OLD_KEYS.items():
            if old in r:
                r.setdefault(new, r.pop(old))
        due, sc = (sched.routines.get(r["id"]) if sched else None), plan(r)
        at = (
            due.next_due
            if due and due.next_due
            else Routine(r["id"], sc, lambda: None).due_after(dt.datetime.now())
            if sc
            else None
        )
        # the scheduler's clock knows the hour, not the chosen weekdays (G39: a Monday routine said Sunday)
        while at and at.weekday() not in days(r):
            at += dt.timedelta(days=1)
        nxt = (
            at.isoformat(timespec="seconds") if at and r.get("aktif") else ""
        )  # just turned on: planned before the next poll
        out.append({**r, "grup": "rutin", "runs": plan(r) is not None, "needs_time": needs_time(r), "sonraki": nxt})
        out[-1].update(group=group(r), removable=removable(r))
    for r in offers(own, imported, lang):
        row = {k: r.get(k) for k in ("id", "ad", "ne", "siklik", "saat", "son_kosu", "weekdays")}
        row.update(grup="rutin", aktif=False, teklif=True, runs=plan(r) is not None, target=_target(r))
        row.update(aktarilan=bool(r.get("tur")), hazir=not r.get("tur"))  # only imported rows carry the old "tur"
        row.update(group=group(r), removable=removable(r))
        out.append(row)
    _twins([c for c in out if not c.get("removed")])
    return out


def _folder(value: Any, lang: str) -> str:
    """'' (the work folder) or an existing folder on this computer."""
    path = str(value or "").strip().strip('"')[:400]
    if path and not os.path.isdir(path):
        raise ValueError(m(lang, "folder"))
    return path


def _frequency_of(req: dict[str, Any], lang: str) -> dict[str, Any]:
    """{siklik[, weekdays]} from the form: one of the named frequencies, or "days" with the chosen weekdays."""
    siklik = " ".join(str(req.get("siklik") or "her g\u00fcn").split())[:40]
    if siklik not in DAYSET:
        return {"siklik": siklik}
    raw = req.get("weekdays")
    got = raw if isinstance(raw, list) else str(raw or "").replace(" ", "").split(",")
    try:
        picked = sorted({int(d) for d in got if str(d) != ""})
    except ValueError:
        picked = []
    if not picked or not all(0 <= d <= 6 for d in picked):
        raise ValueError(m(lang, "pick_days"))
    return {"siklik": "days", "weekdays": picked}


def change(
    own: list[dict[str, Any]],
    imported: list[dict[str, Any]],
    req: dict[str, Any],
    lang: str,
    now: str,
    scan: Callable[[str], Scan] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    """One edit from the routine card. Returns the new list and the routine to run now ("calistir"), if any.
    ``scan`` reads the computer's own routines for "getir" (default: scan_machine; tests pass a fake)."""
    islem, rid = str(req.get("islem") or ""), str(req.get("id") or "")
    rows = [dict(r) for r in own]
    if islem == "getir":  # bring the computer's routines (the server takes the summary from bring itself)
        return bring(rows, (scan or scan_machine)(lang), lang, now)[0], None
    if islem == "yeni":
        ad, ne = str(req.get("ad") or "").strip()[:80], str(req.get("ne") or "").strip()[:4000]
        if not ad or not ne:
            raise ValueError(m(lang, "empty"))
        r = {"id": "r-" + re.sub(r"[^0-9]", "", now)[-12:] + str(len(rows)), "ad": ad, "ne": ne}
        r.update(_frequency_of(req, lang), saat=str(req.get("saat") or "")[:5])
        r.update(kapsam="", gecmis=[], klasor=_folder(req.get("klasor"), lang))
        kind = str(req.get("is") or "")
        r["is"] = "radar" if kind == "radar" else "ajan"
        r["ajan"] = kind if kind in AGENTS else ""
        r.update(aktif=plan(r) is not None, acildi=now, kaynak="sen")
        rows.append(r)
        _log(r, now, "olu\u015fturuldu" if lang == "tr" else "created")
        return rows, None
    r = next((x for x in rows if x.get("id") == rid), None)
    if r is None:  # an offer: the person's click on it is what brings it in (never on its own)
        src = next((x for x in offers(own, imported, lang) if x["id"] == rid), None)
        if src is None:
            raise ValueError(m(lang, "not_found"))
        r = {k: src.get(k) for k in ("id", "ad", "ne", "siklik", "saat")}
        r.update(kapsam="", gecmis=[], aktif=False, kaynak="aktarilan" if src.get("tur") else "hazir")
        r["is"] = "radar" if is_radar(src) else "ajan"
        if _target(src):
            r["target"] = _target(src)
        rows.append(r)
    if islem in ("aktif", "pasif"):
        if islem == "aktif" and plan(r) is None:
            raise ValueError(m(lang, "pick_time" if needs_time(r) else "no_frequency"))
        r["aktif"] = islem == "aktif"
        if r["aktif"]:
            r["acildi"] = now  # a run due before this moment is not "missed"
            r.pop("removed", None)
    elif islem == "saat":
        saat = str(req.get("deger") or "")
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", saat):
            raise ValueError(m(lang, "time"))
        r["saat"], r["acildi"] = saat, now
    elif islem == "frequency":
        r.pop("weekdays", None)
        r.update(_frequency_of(req, lang), acildi=now)
        if r.get("aktif") and plan(r) is None:
            r["aktif"] = False  # a frequency Ellipix cannot run (or no time yet) is off until it can
    elif islem == "remove":  # house rule: nothing is deleted; the removed list at the bottom brings it back
        if not removable(r):
            raise ValueError(m(lang, "cannot_remove"))
        r.update(aktif=False, removed={"at": now, "reason": "person"})
    elif islem == "restore":
        r.pop("removed", None)
    elif islem == "kapsam":
        r["kapsam"] = str(req.get("deger") or "").strip()[:500]
    elif islem == "klasor":
        r["klasor"] = _folder(req.get("deger"), lang)
    elif islem == "ajan":
        r["ajan"] = str(req.get("deger")) if req.get("deger") in AGENTS else ""
    elif islem != "calistir":
        raise ValueError(m(lang, "not_found"))
    _log(r, now, islem)
    return rows, (r if islem == "calistir" else None)


def _log(r: dict[str, Any], now: str, what: str) -> None:
    r["gecmis"] = [*(r.get("gecmis") or []), {"tarih": now, "kim": "sen", "ne": what}][-30:]


Update = Callable[[Callable[[list[dict[str, Any]]], None]], None]


def mark_running(rows: list[dict[str, Any]], rid: str) -> None:
    for x in rows:
        if x.get("id") == rid:
            x["kosuyor"] = True


def record(update: Update, rid: str, note: str, ok: bool | None, at: str) -> None:
    """A run's note on its card: last run, last note, and (once known) whether it went well."""

    def put(rows: list[dict[str, Any]]) -> None:
        for x in rows:
            if x.get("id") == rid:
                x.update(son_kosu=at, son_not=note[:600])
                if ok is not None:
                    x["last_status"] = "ok" if ok else "hata"
                    x.pop("son_durum", None)
                    x.pop("kosuyor", None)
                x["gecmis"] = [*(x.get("gecmis") or []), {"tarih": at, "kim": "Ellipix", "ne": note[:200]}][-30:]

    update(put)


# ---------------------------------------------------------------- a routine's agent run
def agent_start(
    store: Any,
    r: dict[str, Any],
    lang: str,
    done: Callable[[str, str, bool], None],
    limit: float = RUN_LIMIT_S,
    running: Callable[[str], None] | None = None,
) -> str:
    """Starts the routine's agent headless (the card's own session path: pano_core.dispatch) and returns at once;
    ``done(id, note, ok)`` gets the agent's answer and end state when it finishes. Raises ValueError when it cannot."""
    from pano_core import dispatch  # noqa: PLC0415 - desk only; dispatch imports the whole agent layer

    cli = str(r.get("ajan") or "")
    t = next((x for x in dispatch.takilar(store) if x["id"] == "cli:" + cli), None)
    if t is None:
        raise ValueError(m(lang, "no_agent").format(ajan=cli))
    if not t["hazir"]:  # no connection ("bagla"): it runs without our MCP tools, but every other check still holds
        kim = dispatch._kimlik(store, cli, (dispatch.ayar(store).get("kimlik") or {}).get(cli))
        why = "kimlik" if not kim["hazir"] else "dis_ag" if not dispatch._dis_ag(store) else t["neden"]
        if why != "bagla":
            # the code is not for the person
            neden = m(lang, "why_" + (why if why in ("kimlik", "dis_ag") else "diger"))
            raise ValueError(m(lang, "agent_not_ready").format(ajan=t["ad"], neden=neden))
    folder = str(r.get("klasor") or "")
    if folder and not os.path.isdir(folder):
        raise ValueError(m(lang, "folder"))
    prompt = "\n\n".join(x for x in (str(r.get("istem") or r.get("ne") or ""), str(r.get("kapsam") or "")) if x)
    actor = {"kind": "system", "id": "rutin", "ad": "Ellipix"}
    gorunen = {"kod": "rutin", "baslik": str(r.get("ad") or "")[:200]}
    o = dispatch._baslat(
        store, actor, t, prompt, gizli=False, rol="rutin", kart="rutin:" + str(r["id"]), cwd=folder, gorunen=gorunen
    )

    def wait() -> None:
        if running:  # here, not before the thread: "run now" comes under the desk's lock
            running(str(r["id"]))
        try:
            finish()
        except Exception:  # noqa: BLE001 - a card must never stay "running"
            done(str(r["id"]), m(lang, "run_diger").format(ajan=t["ad"]), False)

    def finish() -> None:
        end = time.monotonic() + limit
        while not o.bekle(1.0):
            if o.durum == "hazir" or time.monotonic() > end:  # Claude Code waits for a next turn: one turn here
                o.durdur()
                o.bekle(30)
                break
        res = o.sonuc or {}
        ok = bool(res) and not res.get("hata")
        if ok:  # the agent's answer; an error is one plain sentence (the raw text stays on the session screen)
            note = str(res.get("metin") or "").strip() or m(lang, "run_tamam").format(ajan=t["ad"])
        else:
            note = m(lang, "run_" + (dispatch._bitis_kodu(o) or "diger")).format(ajan=t["ad"])
        done(str(r["id"]), note, ok)

    threading.Thread(target=wait, name="routine-agent", daemon=True).start()
    return m(lang, "started").format(ajan=t["ad"], oturum=o.id)


# ---------------------------------------------------------------- bring the computer's routines (read only)
def _id(prefix: str, key: str) -> str:
    return prefix + hashlib.sha256(key.lower().encode("utf-8")).hexdigest()[:10]


def _frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    meta: dict[str, str] = {}
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return meta, "\n".join(lines[i + 1 :])
        k, sep, v = line.partition(":")
        if sep and k.strip():
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return {}, text


def claude_list(base: Path | None = None) -> dict[str, dict[str, Any]] | None:
    """Claude Desktop's own task list (scheduled-tasks.json under its Claude-Data folder), id -> the few fields read
    here; more than one file: the newest one wins for an id. None when there is no such file (an older Claude
    Desktop): the SKILL.md folders alone are read then. Its permission lists are never read."""
    if base is None:
        own = os.environ.get("ROTA_CLAUDE_DATA")  # tests: a folder that stands for Claude-Data
        app = os.environ.get("LOCALAPPDATA")
        base = Path(own) if own else Path(app) / "Claude-Data" if app else None
    files = []
    for f in base.glob("*/claude-code-sessions/*/*/scheduled-tasks.json") if base and base.is_dir() else []:
        try:
            files.append((f.stat().st_mtime, f))
        except OSError:
            continue
    if not files:
        return None
    out: dict[str, dict[str, Any]] = {}
    for _, f in sorted(files):
        try:
            data = json.loads(f.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        for t in (data.get("scheduledTasks") or []) if isinstance(data, dict) else []:
            if isinstance(t, dict) and isinstance(t.get("id"), str) and t["id"]:
                out[t["id"]] = {k: t.get(k) for k in CLAUDE_FIELDS}
    return out


CLAUDE_FIELDS = ("id", "displayName", "cronExpression", "enabled", "cwd", "fireAt")
DOW = {"SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6}  # cron's numbers (0 and 7 = Sunday)


def _cron_days(field: str) -> frozenset[int] | None:
    """Cron's day-of-week field as Python weekdays (0 = Monday); None when it cannot be read."""
    out: set[int] = set()
    for part in field.upper().split(","):
        a, _, b = part.partition("-")
        try:
            lo, hi = (DOW[x] if x in DOW else int(x) for x in (a, b or a))
        except (KeyError, ValueError):
            return None
        if not (0 <= lo <= hi <= 7):
            return None
        out.update((d - 1) % 7 for d in range(lo, hi + 1))
    return frozenset(out)


def from_cron(expr: str) -> dict[str, Any]:
    """{siklik, saat[, weekdays]} for a 5-field cron in local time. What Ellipix cannot run keeps its own words
    ("cron: 30 9 1 * *") and stays off."""
    f = str(expr or "").split()
    if len(f) == 5 and f[0].isdigit() and int(f[0]) < 60 and f[2] == f[3] == "*":
        if f[1] == "*" and f[4] == "*":
            return {"siklik": "saatte bir", "saat": ""}
        got = frozenset(range(7)) if f[4] == "*" else _cron_days(f[4])
        if f[1].isdigit() and int(f[1]) < 24 and got:
            return {**_named(got), "saat": f"{int(f[1]):02d}:{int(f[0]):02d}"}
    return {"siklik": f"cron: {expr}"[:40], "saat": ""}


def _named(got: frozenset[int]) -> dict[str, Any]:
    named = {
        frozenset(range(7)): "her g\u00fcn",
        frozenset(range(5)): "hafta i\u00e7i",
        frozenset((5, 6)): "hafta sonu",
    }
    return {"siklik": named[got]} if got in named else {"siklik": "days", "weekdays": sorted(got)}


def claude_tasks(
    root: Path, listed: dict[str, dict[str, Any]] | None = None
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Claude Desktop's scheduled tasks: (routines, left out). With its own list (``claude_list``) each task gets its
    name, schedule and folder; a disabled or one-time task is left out, and so is a SKILL.md folder the list no longer
    has. Without the list, every SKILL.md folder comes with the time unknown (the card asks for one)."""
    out, skipped = [], []
    folders = {f.parent.name: f for f in sorted(root.glob("*/SKILL.md"))} if root.is_dir() else {}
    for key in sorted(set(folders) | set(listed or {})):
        t = (listed or {}).get(key)
        f = folders.get(key)
        rid = _id("cd-", key)
        meta, body = {}, ""
        if f is not None:
            try:
                meta, body = _frontmatter(f.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                pass
        name = str((t or {}).get("displayName") or meta.get("name") or key)[:80]
        why = (
            "gone" if listed is not None and t is None
            else "" if t is None
            else "one_time" if t.get("fireAt") or not t.get("cronExpression")
            else "disabled" if t.get("enabled") is False
            else ""
        )  # fmt: skip
        if why:
            skipped.append({"id": rid, "name": name, "source": "claude_desktop", "reason": why})
            continue
        r = {"id": rid, "ad": name, "ne": (meta.get("description") or name)[:500], "istem": body.strip()[:20000]}
        cwd = str((t or {}).get("cwd") or "")
        r.update(from_cron(str(t["cronExpression"])) if t else {"siklik": "her g\u00fcn", "saat": ""})
        r.update(klasor=cwd if cwd and os.path.isdir(cwd) else "", ajan="claude_code", kaynak="claude_desktop")
        r.update(eski=str(f.parent) if f else key, target="claude:" + key.lower(), old_still_on=True)
        r["is"] = "ajan"
        out.append(r)
    return out, skipped


def _system_roots() -> tuple[str, ...]:
    env = os.environ
    names = ("WINDIR", "SYSTEMROOT", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432", "PROGRAMDATA")
    roots = [env.get(k, "") for k in (*names, "LOCALAPPDATA", "APPDATA")]  # installed apps' updaters live in AppData
    return tuple(r.rstrip("\\").lower() + "\\" for r in roots if r)


# Windows' own folders on any drive: the task list always comes from Windows, so they hold where the variables above
# are not set (CI 40824344275: on Linux an installed program's logon job counted as the person's)
WINDOWS_DIRS = ("\\windows\\", "\\program files\\", "\\program files (x86)\\", "\\programdata\\")


def _system_path(p: str, system: tuple[str, ...]) -> bool:
    low = p.lower()
    return low.startswith(system) or low[2:].startswith(WINDOWS_DIRS)  # [2:]: past the drive letter and colon


WEEK = {"MON": 0, "TUE": 1, "WED": 2, "THU": 3, "FRI": 4, "SAT": 5, "SUN": 6}
SERVICE = ("logon", "startup", "start up", "boot", "event", "idle", "oturum a\u00e7", "ba\u015flang\u0131", "olay")
OFF = ("disabled", "devre d\u0131\u015f\u0131")


def _win_schedule(kind: str, start: str, day_text: str) -> dict[str, Any]:
    """{siklik, saat[, weekdays]} from the Task Scheduler's Schedule Type / Start Time / Days; anything else keeps its
    own words (and stays off)."""
    kind = kind.strip().lower()
    at = start.strip()[:5] if re.fullmatch(r"\d\d:\d\d(:\d\d)?", start.strip()) else ""
    if kind in ("daily", "g\u00fcnl\u00fck"):
        return {"siklik": "her g\u00fcn", "saat": at}
    if kind.endswith(("hourly", "saatlik")):  # "One Time Only, Hourly": a start that repeats every hour
        return {"siklik": "saatte bir", "saat": ""}
    if kind in ("weekly", "haftal\u0131k"):
        got = frozenset(WEEK[d] for d in re.findall(r"[A-Z]{3}", day_text.upper()) if d in WEEK)
        return {**_named(got), "saat": at} if got else {"siklik": f"{kind}: {day_text.strip()}"[:40], "saat": at}
    return {"siklik": kind or "?", "saat": at}


def _win_skip(kind: str, status: str, state: str) -> str:
    """Why a Task Scheduler job is not a routine here ('' when it is one)."""
    kind = kind.strip().lower()
    if status.strip().lower() in OFF or state.strip().lower() in OFF:
        return "disabled"
    if any(w in kind for w in SERVICE) or kind.endswith(("minute", "dakika")):  # runs at start or every few minutes
        return "service"
    if kind.startswith(("one time only", "bir kez")) and not kind.endswith(("hourly", "saatlik")):
        return "one_time"
    return ""


def windows_tasks(csv_text: str, lang: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Task Scheduler jobs (its verbose CSV list, os_adapters.scheduled_tasks_csv) whose action or start folder is in
    the person's own folders: (routines, left out). Microsoft's and installed programs' (Windows, Program Files,
    ProgramData, AppData) are not the person's and are not counted; a disabled one, one that starts at logon or boot
    (a background service: it stays in Windows) and a one-time one are left out and counted. The columns are read by
    position (their names follow the Windows language); the list does not escape the quotes inside a field, so a row
    is split on '","', not by a CSV reader."""
    system, out, skipped, seen = _system_roots(), [], [], set()
    for line in csv_text.splitlines():
        line = line.strip()
        if not (line.startswith('"') and line.endswith('"')):
            continue
        f = line[1:-1].split('","')
        if len(f) < 23 or f[0] == "HostName" or f[1] == "TaskName":  # the header repeats per folder
            continue
        name, author, action, start_in = f[1], f[7], f[8], f[9]
        if name.lower().startswith("\\microsoft\\") or "microsoft" in author.lower():
            continue
        paths = re.findall(r"[A-Za-z]:\\[^\"<>|*?]*", action + '"' + start_in)
        if not any(not _system_path(p, system) for p in paths):
            continue
        rid = _id("win-", name)
        if rid in seen:  # one row per trigger: the first one is the routine
            continue
        seen.add(rid)
        why = _win_skip(f[18], f[3], f[11])
        if why:
            skipped.append({"id": rid, "name": name.lstrip("\\")[:80], "source": "windows", "reason": why})
            continue
        folder = start_in if os.path.isdir(start_in) else ""
        r = {"id": rid, "ad": name.lstrip("\\")[:80], "ne": action[:500], **_win_schedule(f[18], f[19], f[22])}
        r.update(istem=m(lang, "win_prompt").format(komut=action, klasor=start_in), klasor=folder, ajan="claude_code")
        r.update(kaynak="windows", eski=name, target="windows:" + name.lstrip("\\").lower(), old_still_on=True)
        r["is"] = "ajan"
        out.append(r)
    return out, skipped


def tasks_csv() -> str:
    saved = os.environ.get("ROTA_TASKS_CSV")  # tests and the e2e desk: a saved list instead of this computer's
    if saved:
        return Path(saved).read_text(encoding="utf-8")
    from yerel import os_adapters  # noqa: PLC0415 - the one place for operating-system calls (B29)

    return os_adapters.scheduled_tasks_csv()


Scan = tuple[list[dict[str, Any]], list[dict[str, Any]]]


def scan_machine(lang: str) -> Scan:
    """Claude Desktop's scheduled tasks plus the person's Windows tasks: (routines, left out). Never writes."""
    root = Path(os.environ.get("ROTA_CLAUDE_TASKS") or Path.home() / ".claude" / "scheduled-tasks")
    c, cs = claude_tasks(root, claude_list())
    w, ws = windows_tasks(tasks_csv(), lang)
    return c + w, cs + ws


KEEP = ("aktif", "acildi", "ajan", "klasor", "kapsam", "gecmis", "son_kosu", "son_not", "last_status")


def bring(own: list[dict[str, Any]], scan: Scan, lang: str, now: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Bring my computer's routines: new ones come switched off; one brought before gets its new name and schedule
    and keeps the person's own choices (KEEP, and a removal they made); one brought before that is now left out and
    was never turned on moves to the removed list with the reason. Returns the list and the summary the page shows."""
    found, skipped = scan
    rows = [dict(r) for r in own]
    by = {r.get("id"): r for r in rows}
    added = 0
    for r in found:
        cur = by.get(r["id"])
        if cur is None:
            rows.append({**r, "aktif": False, "kapsam": "", "gecmis": []})
            by[r["id"]] = rows[-1]
            _log(rows[-1], now, "getirildi" if lang == "tr" else "brought in")
            added += 1
            continue
        mine = {k: cur[k] for k in KEEP if k in cur}
        removed = cur.get("removed")
        if removed and removed.get("auto"):  # left out by an earlier rule only: it is a routine again
            removed = None
        cur.clear()
        cur.update({**r, **mine, **({"removed": removed} if removed else {})})
    left = {s["id"]: s for s in skipped}
    moved = 0
    for cur in rows:
        s = left.get(cur.get("id"))
        if s and not cur.get("aktif") and not cur.get("acildi") and not cur.get("removed"):
            cur["removed"] = {"at": now, "reason": s["reason"], "auto": True}
            _log(cur, now, s["reason"])
            moved += 1
    off = sum(s["reason"] != "service" for s in skipped)
    note = m(lang, "import_summary").format(n=len(found), off=off, services=len(skipped) - off)
    return rows, {"not": note, "found": len(found), "added": added, "moved": moved, "left": skipped}


class Runner:
    """The desk's scheduler for the person's routines. ``read()`` gives the saved list, ``update(fn)`` applies fn to it
    under the desk lock and saves, ``run(r)`` does the routine's work and returns its note."""

    def __init__(
        self,
        read: Callable[[], list[dict[str, Any]]],
        update: Callable[[Callable[[list[dict[str, Any]]], None]], None],
        run: Callable[[dict[str, Any]], str],
        lang: Callable[[], str],
        clock: Callable[[], dt.datetime] = dt.datetime.now,
        poll: float = 20.0,
    ):
        self.read, self.update, self.run, self.lang = read, update, run, lang
        self.sched = Scheduler(clock=clock, poll=poll)
        self._stop = threading.Event()

    def _on(self, rid: str) -> bool:
        wd = self.sched.clock().weekday()
        return any(r.get("id") == rid and r.get("aktif") and wd in days(r) for r in self.read())

    def sync(self) -> None:
        """The scheduler follows the saved list: new routines join, a changed time or frequency is re-planned."""
        rows = {r["id"]: r for r in self.read() if r.get("id") and plan(r)}
        with self.sched._lock:
            for gone in [k for k in self.sched.routines if k not in rows]:
                del self.sched.routines[gone]
        for rid, r in rows.items():
            cur = self.sched.routines.get(rid)
            if cur is None or cur.schedule != plan(r):
                self.sched.add(
                    Routine(rid, str(plan(r)), lambda rid=rid: self.fire(rid), lambda rid=rid: self._on(rid))
                )

    def fire(self, rid: str, prefix: str = "") -> str:
        r = next((x for x in self.read() if x.get("id") == rid), None)
        if r is None:
            return ""
        ok: bool | None = None  # an agent run says how it went later (agent_start's done)
        try:
            note = prefix + self.run(r)
        except Exception as e:  # noqa: BLE001 - a failing routine is recorded on its card, the desk keeps going
            note, ok = prefix + ("hata" if self.lang() == "tr" else "error") + f": {e}", False
        record(self.update, rid, note, ok, self.sched.clock().isoformat(timespec="seconds"))
        return note

    def catch_up(self) -> list[str]:
        """At start: every routine whose time passed while the desk was closed runs once, and its card says so."""
        now = self.sched.clock()
        ran = [r["id"] for r in self.read() if missed(r, now)]
        for rid in ran:
            self.fire(rid, m(self.lang(), "missed"))
        return ran

    def settle(self) -> None:
        """At start: a run the closed desk left behind has no one left to end it; its card must not say running."""
        at = self.sched.clock().isoformat(timespec="seconds")
        for r in self.read():
            if r.get("kosuyor"):
                record(self.update, r["id"], m(self.lang(), "run_yarida"), False, at)

    def loop(self) -> None:
        self.settle()
        self.sync()
        self.catch_up()
        while not self._stop.wait(self.sched.poll):
            self.sync()
            self.sched.tick()

    def start(self) -> Runner:
        threading.Thread(target=self.loop, name="routines", daemon=True).start()
        return self

    def stop(self) -> None:
        self._stop.set()
