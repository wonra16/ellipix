"""The agent panel (#471 J, L2, UN1): who is at work, on what, in which file, where they are stuck, from real events.

Every field is read from the session's own tool events and the file on disk, never from what the agent says about
itself (K4, K5). A finished run that wrote nothing shows that; a file it wrote that is gone shows that too.

    GET  /api/v2/agent-panel            desks (the person, the agents), the files' story, open file conflicts
    POST /api/v2/agent-panel/steer      {session, text}: a direction from the person (a turn or a new run; see steer)
    POST /api/v2/agent-panel/conflict   {id, keep}: file_lock.choose
    POST /api/v2/agent-panel/stop-all   stop every running agent

Words live in the screen (web/bolumler/ajan-panel.js): this module answers with codes and names, no sentences.
"""

from __future__ import annotations

import os
import re
import time
from datetime import datetime
from typing import Any

from pano_core import ajan_surucu, file_lock, kart, tuval
from pano_core.kart import Hata, insan_sart, metin, oku, simdi, zarf

SHOWN_FINISHED = 6
STORY = 40
ASKING = ("onay_bekliyor",)
WORKING = ("basliyor", "calisiyor")
READS = re.compile(r"^(read|glob|grep|list|ls)", re.IGNORECASE)
RUNS = re.compile(r"^(bash|powershell|shell|command|exec)", re.IGNORECASE)
WEB = re.compile(r"^(webfetch|websearch|fetch|search)", re.IGNORECASE)
GONE_ON = "\n\nYou already worked on this and were stopped by the person."  # where a direction prompt's own words start
SAID = "Direction from the person (their own words):\n"
VIDEO_ROOMS = (
    ("script", ("senaryo", "script", "metin yaz")),
    ("visual", ("gorsel", "visual", "video uret", "kare")),
    ("edit", ("kurgu", "montaj", "edit", "ses ve muzik")),
)
TEAM_MEMBERS = "team_members"  # person-agent-teammate model (#302, BAG-117); sharing comes later, nothing writes it yet


def _room(card: dict[str, Any]) -> str:
    """Which room of the office a card's work happens in: the canvas's own lane for that card (tuval.card_lane), with
    its delivery lane split into check and delivery. '' for a run without a card (a short job)."""
    if not card:
        return ""
    stage = tuval._fold(card.get("asama") or str(card.get("baslik") or "").split(":", 1)[0])  # noqa: SLF001 - one folding rule
    # a video job's own stages, when the card names one; anything else keeps the canvas's lane
    if not card.get("olcum"):
        for room, words in VIDEO_ROOMS:
            if stage.startswith(words):
                return room
    lane = tuval.card_lane(card)
    if lane == 4:
        key = card.get("asama") or str(card.get("baslik") or "").split(":", 1)[0]
        return "check" if tuval._fold(key) in ("kontrol", "test") else "delivery"  # noqa: SLF001 - one folding rule
    return {0: "research", 2: "plan", 5: "result"}.get(3 if lane is None else lane, "make")


def _verb(tool: str) -> str:
    if file_lock.WRITE_TOOL.match(tool):
        return "wrote"
    if READS.match(tool):
        return "read"
    if RUNS.match(tool):
        return "ran"
    if WEB.match(tool):
        return "web"
    return "ellipix" if re.search("rota|ellipix", tool, re.IGNORECASE) else "tool"


def _file_of(verb: str, summary: str) -> str:
    """A person reads the file's name; glob patterns and commands are no file."""
    if verb not in ("read", "wrote") or not summary or re.search(r"[*?\n]", summary):
        return ""
    return summary.replace("\\", "/").rsplit("/", 1)[-1]


def _since(date: Any) -> int | None:
    try:
        return max(0, int((simdi() - datetime.fromisoformat(str(date))).total_seconds()))
    except (TypeError, ValueError):
        return None


def _read_events(events: list[dict[str, Any]], folder: str) -> dict[str, Any]:
    """The story, the files and the last move of one run, from its events."""
    story: list[dict[str, Any]] = []
    files: dict[str, dict[str, Any]] = {}
    calls = {"read": 0, "wrote": 0, "ran": 0, "web": 0, "tool": 0, "ellipix": 0}
    failed: set[Any] = set()
    last: dict[str, Any] = {}
    for e in events:
        t = e.get("tur")
        if t == "arac_sonuc" and e.get("hata"):
            failed.add(e.get("id"))
    for e in events:
        t, at = e.get("tur"), e.get("t")
        if t == "arac":
            verb = _verb(str(e.get("ad") or ""))
            name = _file_of(verb, str(e.get("ozet") or ""))
            bad = e.get("id") in failed and e.get("id") is not None
            calls[verb] += 0 if bad else 1
            row = {"at": at, "kind": "failed" if bad else verb, "file": name}
            story.append(row)
            last = row
            if name:
                f = files.setdefault(name, {"file": name, "read": 0, "wrote": 0, "at": at, "path": str(e.get("ozet"))})
                if not bad:
                    f["wrote" if verb == "wrote" else "read"] += 1
                f["at"] = at
        elif t in ("is_ozet", "kisi"):
            text = str(e.get("baslik") or e.get("metin") or "")
            story.append({"at": at, "kind": "given", "text": text.split(GONE_ON)[0][:160]})
            if SAID in text:
                story.append({"at": at, "kind": "directed", "text": text.split(SAID, 1)[1][:160]})
        elif t == "metin" and not e.get("acik"):
            last = {"at": at, "kind": "said"}
        elif t == "metin":
            last = {"at": at, "kind": "writing"}
        elif t == "onay":
            row = {"at": at, "kind": "asked", "text": str(e.get("arac") or "")}
            story.append(row)
            last = row
        elif t == "onay_sonuc":
            story.append({"at": at, "kind": "allowed" if e.get("karar") == "evet" else "denied"})
        elif t == "kilit":
            row = {"at": at, "kind": "locked", "file": e.get("dosya"), "text": e.get("tutan")}
            story.append(row)
            last = row
        elif t == "hata":
            story.append({"at": at, "kind": "error", "code": e.get("kod") or "diger"})
        elif t == "sonuc":
            story.append({"at": at, "kind": "error" if e.get("hata") else "answered"})
        elif t == "teslim":
            story.append({"at": at, "kind": "delivery", "code": e.get("durum")})
    for f in files.values():  # K5: "wrote" is what the event says; whether the file is there is what the disk says
        p = f.pop("path")
        p = p if os.path.isabs(p) or not folder else os.path.join(folder, p)
        f["there"] = os.path.isfile(p) if f["wrote"] else None
    return {
        "story": story[-STORY:],
        "files": sorted(files.values(), key=lambda f: -(f["at"] or 0)),
        "calls": calls,
        "last": last,
    }


def _stuck(state: str, events: list[dict[str, Any]], result: dict[str, Any] | None, conflict: dict[str, Any] | None) -> dict[str, Any] | None:  # fmt: skip  # noqa: E501
    """Where it stopped, as one of the driver's reason codes (quota, sign-in, model, network, frozen, other).
    A file conflict counts only while the person has not answered it."""
    if state in WORKING and conflict:
        return {"code": "locked", "file": conflict.get("file"), "holder": (conflict.get("holder") or {}).get("name")}
    if state == "kesildi":
        return {"code": "kesildi"}
    if state == "hata" or (result or {}).get("hata"):
        e = next((e for e in reversed(events) if e.get("tur") == "hata"), None) or {}
        return {"code": str((result or {}).get("kod") or e.get("kod") or "diger")}
    return None


def _group(state: str, stuck: dict[str, Any] | None) -> str:
    if state in ASKING:
        return "needs_you"
    if state in WORKING:
        return "stuck" if stuck else "working"
    if state == "hazir":  # a Claude Code session between turns: it waits for the next message, it has not ended
        return "ready"
    if stuck:
        return "stuck"
    return "stopped" if state == "durdu" else "done"


def _desk(store: Any, raw: dict[str, Any], names: dict[str, str], cards: dict[str, dict[str, Any]],
          waiting: dict[str, dict[str, Any]], approvals: list[dict[str, Any]], conflicts: list[dict[str, Any]]) -> dict[str, Any]:  # fmt: skip  # noqa: E501
    events = raw.get("olaylar") or []
    state = str(raw.get("durum") or "")
    folder = str(raw.get("folder") or "")
    read = _read_events(events, folder)
    conflict = next((c for c in conflicts if (c.get("newcomer") or {}).get("session") == raw["oturum"]), None)
    stuck = _stuck(state, events, raw.get("sonuc"), conflict)
    wid = str(raw.get("kart") or "")
    card = cards.get(wid) or {}
    given = next((e for e in events if e.get("tur") in ("is_ozet", "kisi")), {})
    title = str(card.get("baslik") or raw.get("baslik") or given.get("baslik") or given.get("metin") or "").split(
        GONE_ON
    )[0]
    if read["last"].get("kind") == "locked" and not conflict:  # settled: what is left of that move is the write
        read["last"] = {**read["last"], "kind": "wrote", "text": None}
    w = waiting.get(wid)
    ids = {e.get("onay") for e in events if e.get("tur") == "onay"}
    first = next((e.get("t") for e in events if e.get("t")), None)
    end = next((e.get("t") for e in reversed(events) if e.get("t")), None)
    now = time.time()
    return {
        "type": "agent",
        "id": raw["oturum"],
        "live": bool(raw.get("live")),
        "cli": raw.get("cli"),
        "attachment": raw.get("taki"),
        "name": names.get(str(raw.get("taki") or ""))
        or str(ajan_surucu.CLILER.get(str(raw.get("cli")), {}).get("ad") or raw.get("cli") or ""),
        "card": wid,
        "project": card.get("proje") or "",
        "room": _room(card),
        "card_state": card.get("durum"),
        "title": title[:160],
        "group": _group(state, stuck),
        "state": state,
        "stuck": stuck,
        "waiting": {"state": w.get("durum"), "next": w.get("sonraki"), "backup": w.get("yedek")} if w else None,
        "approvals": [{"id": c["id"], "title": c.get("baslik", "")} for c in approvals if c.get("id") in ids],
        "seconds": int((now if raw.get("live") else end or now) - first) if first else None,
        "silent": int(now - end) if raw.get("live") and end else 0,
        "ended_ago": int(now - end) if not raw.get("live") and end else None,
        "wrote_nothing": not read["calls"]["wrote"],
        **read,
    }


def _is_check(run: dict[str, Any]) -> bool:
    """ "Get the first answer" on Connections: its row there says how it went; it is nobody's job and no stuck agent
    (B3)."""
    return any(
        e.get("tur") == "kisi" and str(e.get("metin") or "").startswith(ajan_surucu.CONNECTION_CHECK)
        for e in run.get("olaylar") or []
    )


def _runs(store: Any) -> list[dict[str, Any]]:
    """Live sessions, then the runs on disk (a restart loses nothing); newest last."""
    from pano_core import dispatch  # noqa: PLC0415 - dispatch imports the card core this module imports

    live = []
    for o in list(ajan_surucu.OTURUMLAR.values()):
        v = o.gorunum(0)
        v["live"] = not o._bitti.is_set()  # noqa: SLF001 - the session's own end flag
        v["folder"] = file_lock._base(store, o)  # noqa: SLF001 - one rule for a session's folder
        live.append(v)
    seen = {r["oturum"] for r in live}
    return [
        r
        for r in [*[r for r in oku(store, dispatch.KOSU, []) if r.get("oturum") not in seen], *live]
        if not _is_check(r)
    ]


def waiting_recipes(store: Any) -> list[dict[str, Any]]:
    """What only the person can make, one row each, for Today's list and the office alike: a project's production file
    speaks shot by shot (yapim.bekleyenler); without one, its open recipe cards count."""
    from pano_core import kosu, yapim  # noqa: PLC0415 - kosu imports kart; yapim reads the folder only here

    cards = [k for k in kart.kartlar(store) if k.get("durum") not in ("bitti", "iptal", "arsiv")]
    rows: list[dict[str, Any]] = []
    for pid in sorted({str(k.get("proje") or "") for k in cards}):
        mine = [k for k in cards if str(k.get("proje") or "") == pid and k.get("yol") == "tarif" and k.get("kim") == "sahip" and k.get("durum") in ("hazir", "calisiyor")]  # fmt: skip  # noqa: E501
        shots: list[dict[str, Any]] = []
        root = kosu.proje_klasoru(store, pid) if pid else None
        for folder in (root, root / "teslim") if root else ():
            if (folder / yapim.YAPIM).is_file() and not shots:
                try:
                    shots = yapim.bekleyenler(yapim.oku(folder))
                # a broken production file says so on its own screen; the list still answers
                except (OSError, ValueError):
                    shots = []
        first = mine[0]["id"] if mine else ""
        rows += [{"id": first, "project": pid, "title": str(p.get("kadraj") or p.get("ne_olur") or p.get("id") or ""), "shot": p.get("no", p.get("id"))} for p in shots]  # fmt: skip  # noqa: E501
        if not shots:
            rows += [{"id": k["id"], "project": pid, "title": k.get("baslik", "")} for k in mine]
    return rows


def _person(store: Any, conflicts: list[dict[str, Any]], asks: int) -> dict[str, Any]:
    own = [k for k in kart.kartlar(store) if k.get("kim") == "sahip" and k.get("durum") in ("hazir", "calisiyor")]
    own.sort(key=lambda k: k.get("yol") != "tarif")  # a recipe card goes first: the job stops until the person makes it
    recipes = len(waiting_recipes(store))
    return {
        "type": "person",
        "id": "person",
        "waiting": asks + len(conflicts) + recipes,
        "approvals": asks,
        "conflicts": len(conflicts),
        "recipes": recipes,
        "own_cards": [
            {
                "id": k["id"],
                "title": k.get("baslik", ""),
                "project": k.get("proje", ""),
                "recipe": k.get("yol") == "tarif",
            }
            for k in own[:5]
        ],
        "own_total": len(own),
    }


def _lease_of_run(card: dict[str, Any] | None, run: dict[str, Any], log: list[dict[str, Any]]) -> bool:
    """The card's lease began before this run ended: an agent who took the card later is its own figure, and so is
    the same agent going on from its own app: the lease stays as it was, a step logged after the end says so."""
    kira = (card or {}).get("kira") or {}
    tarih = kira.get("tarih")
    if run.get("ended_ago") is None or not tarih or (_since(tarih) or 0) < int(run["ended_ago"]):
        return False
    return not any(
        e.get("ref") == (card or {}).get("id")
        and isinstance(e.get("kim"), dict)
        and e["kim"].get("id") == kira.get("ajan")  # the person's note on the card is no sign of the agent
        and (_since(e.get("tarih")) or 0) < int(run["ended_ago"])
        for e in log
    )


def _outside(store: Any, seen_cards: set[str]) -> list[dict[str, Any]]:
    """An agent working from its own app (over MCP): the desk has no session, only its lease and its logged steps."""
    ev = oku(store, "calisma_gunlugu", [])
    out = []
    for k in kart.kartlar(store):
        if k.get("durum") != "calisiyor" or k.get("kim") == "sahip" or k["id"] in seen_cards:
            continue
        lease = k.get("kira") or {}
        mine = [e for e in ev if e.get("ref") == k["id"]][-8:]
        out.append(
            {
                "type": "agent",
                "id": "card:" + k["id"],
                "live": True,
                "outside": True,
                "name": str(lease.get("ajan") or k.get("kim") or ""),
                "card": k["id"],
                "project": k.get("proje") or "",
                "room": _room(k),
                "card_state": k.get("durum"),
                "title": str(k.get("baslik") or "")[:160],
                "group": "working",
                "state": "calisiyor",
                "stuck": None,
                "waiting": None,
                "approvals": [],
                "seconds": _since(lease.get("tarih")) if lease.get("tarih") else None,
                "silent": _since(mine[-1].get("tarih")) if mine else 0,
                "wrote_nothing": False,
                "story": [{"at": None, "kind": "logged", "text": str(e.get("ozet") or "")[:160]} for e in mine],
                "files": [{"file": str(p).replace("\\", "/").rsplit("/", 1)[-1], "read": 0, "wrote": 0, "at": None,
                    "there": None, "claimed": True} for p in lease.get("yollar") or []],
                "calls": {},
                "last": {},
            }
        )  # fmt: skip
    return out


def _profile(store: Any, d: dict[str, Any]) -> dict[str, Any]:
    """D-34: one card for one agent: its job, what it may touch, when it asks. From the connection's own levels."""
    from pano_core import dispatch  # noqa: PLC0415

    bag = dispatch._cli_baglanti(store, str(d.get("cli") or "")) if d.get("cli") in ajan_surucu.CLILER else ""  # noqa: SLF001
    levels = dispatch._izinler(store, bag) if bag else {}  # noqa: SLF001 - the same levels the gate reads
    return {"write": levels.get("yaz"), "outside": levels.get("dis"), "mode": dispatch.onay_kipi(store)}


def _members(store: Any) -> list[dict[str, Any]]:
    rows = oku(store, TEAM_MEMBERS, [])
    return [
        {"type": "teammate", "id": r["id"], "name": r.get("ad", "")}
        for r in rows
        if isinstance(r, dict) and r.get("id")
    ]


def may_touch(store: Any, member_id: str, project: str) -> bool:
    """BAG-117: a teammate touches only the areas the owner opened to them. Nobody listed: the person's own desk."""
    r = next((x for x in oku(store, TEAM_MEMBERS, []) if isinstance(x, dict) and x.get("id") == member_id), None)
    return bool(r) and (project in (r.get("alanlar") or []))


def _file_story(desks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Per file, across the agents: who read or wrote it, newest first."""
    out: dict[str, dict[str, Any]] = {}
    for d in desks:
        for f in d.get("files") or []:
            row = out.setdefault(f["file"], {"file": f["file"], "at": f["at"], "by": []})
            row["by"].append({"session": d["id"], "name": d["name"], "title": d["title"][:60], "read": f["read"], "wrote": f["wrote"], "at": f["at"], "there": f.get("there"), "claimed": f.get("claimed", False)})  # fmt: skip  # noqa: E501
            row["at"] = max(row["at"] or 0, f["at"] or 0)
    return sorted(out.values(), key=lambda r: -(r["at"] or 0))[:30]


def _waiting_rooms(store: Any) -> dict[str, int]:
    """How many cards wait their turn in each room: what an empty room can honestly say."""
    out: dict[str, int] = {}
    for k in kart.kartlar(store):
        if k.get("durum") == "hazir" and k.get("kim") != "sahip" and not k.get("olcum"):
            room = _room(k)
            out[room] = out.get(room, 0) + 1
    return out


def panel(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    from pano_core import dispatch  # noqa: PLC0415

    insan_sart(actor, "watch the agents")
    file_lock.scan(store)
    conflicts = file_lock.conflicts(store)
    cards = {k["id"]: k for k in kart.kartlar(store)}
    doers = dispatch.takilar(store)
    names = {t["id"]: t["ad"] for t in doers}
    waiting = {str(b.get("kart")): b for b in oku(store, dispatch.BEKLEYEN, [])}
    approvals = [c for c in oku(store, "onaylar_v2", []) if isinstance(c, dict) and c.get("durum") == "bekliyor"]
    all_runs = [_desk(store, r, names, cards, waiting, approvals, conflicts) for r in _runs(store) if r.get("oturum")]
    active = [d for d in all_runs if d["group"] in ("working", "needs_you") or d["live"]]
    ended = [d for d in all_runs if d not in active][-SHOWN_FINISHED:]
    # a run that just ended still holds its card's lease for a moment: not a second figure, working, beside its own
    log = oku(store, "calisma_gunlugu", [])
    biten = {d["card"] for d in ended if d["card"] and _lease_of_run(cards.get(d["card"]), d, log)}
    outside = _outside(store, {d["card"] for d in active if d["card"]} | biten)
    agents = [*active, *outside, *reversed(ended)]
    for d in agents:
        d["profile"] = _profile(store, d)
    return zarf(
        {
            "person": _person(store, conflicts, len(approvals)),
            "agents": agents,
            "teammates": _members(store),
            "helper_ready": any(t.get("hazir") for t in doers),
            "working": sum(d["group"] == "working" for d in agents),
            "needs_you": sum(d["group"] == "needs_you" for d in agents),
            "stuck": sum(d["group"] == "stuck" for d in agents),
            "conflicts": conflicts,
            "rooms": _waiting_rooms(store),
            "holds": file_lock.holds(),
            "files": _file_story(agents),
            "stop_after": ajan_surucu.DONMUS_SN,
            "poll_after_ms": 1000 if active or outside else 4000,
        }
    )


def _direction_prompt(raw: dict[str, Any], text: str) -> str:
    """A new run that goes on from a stopped one: its first request, the files it already wrote, the direction."""
    events = raw.get("olaylar") or []
    first = next((str(e.get("metin") or "") for e in events if e.get("tur") == "kisi"), "").split(GONE_ON)[0]
    read = _read_events(events, "")
    wrote = [f["file"] for f in read["files"] if f["wrote"]]
    lines = [first + GONE_ON]
    if wrote:
        lines.append("Files you wrote so far: " + ", ".join(wrote))
    lines.append(SAID + text)
    return "\n".join(lines)


def steer(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """A safe direction (#471 J): only a person sends it and it changes the work, never the permissions; whatever it
    leads to passes the same gate, and delete, pay and send outside are still asked.
    A Claude Code session takes it as its next message. OpenCode and Codex take one prompt per run, so the run stops
    and a new one goes on with the direction; on a card the direction is written as the person's note on that card."""
    from pano_core import dispatch  # noqa: PLC0415

    insan_sart(actor, "give an agent a direction")
    sid, text = str(req.get("session") or ""), metin(req, "text", 1, 4000)
    o = ajan_surucu.OTURUMLAR.get(sid)
    if o is None:
        raise Hata("NOT_FOUND", "No such session (it may have ended with a restart).", field="session")
    ended = o._bitti.is_set()  # noqa: SLF001 - the session's own end flag
    if o.cli == "claude_code" and not ended:
        if o.durum == "hazir":
            o.gonder(text)
        else:
            o.ekle("kisi", metin=text)
            o.yaz({"type": "user", "message": {"role": "user", "content": text}, "parent_tool_use_id": None, "session_id": "default"})  # fmt: skip  # noqa: E501
        return zarf({"mode": "message", "session": o.id})

    def go_on(_: Any = None) -> None:
        if o.kart:
            kart.not_ekle(store, actor, {"ref": o.kart, "metin": text, "reason": "direction from the agent panel"})
            dispatch.kart_yurut(store, actor, {"work_id": o.kart, "taki": o.taki})
        else:
            dispatch.baslat(
                store, actor, {"istem": _direction_prompt(o.gorunum(0), text), "taki": o.taki, "etiket": "public"}
            )

    if ended:
        go_on()
    else:
        o.bitince.append(go_on)
        o.durdur()
    return zarf({"mode": "new_run", "session": o.id})


def stop_all(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "stop the agents")
    ajan_surucu.hepsini_durdur()
    return zarf({"stopped": True})


ROUTES = {
    ("GET", "/api/v2/agent-panel"): panel,
    ("POST", "/api/v2/agent-panel/steer"): steer,
    ("POST", "/api/v2/agent-panel/conflict"): file_lock.choose,
    ("POST", "/api/v2/agent-panel/stop-all"): stop_all,
}
