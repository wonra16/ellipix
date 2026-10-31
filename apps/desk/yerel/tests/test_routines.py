"""Radar > Routines on the person's own install (28 Oct, owner: "how do I bring my routine scans over here?"):
imported routines come paused and turn on with one click, the scheduler runs the morning radar at its time, a run
missed while the desk was closed runs once at the next start, and the write route is open only on the own desk."""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

from yerel import routines  # noqa: E402

OLD = [  # two rows of the old desk's routines.json, as a folder import brings them (all switched on there)
    {
        "id": "gece-radar",
        "ad": "Gece radar\u0131",
        "tur": "windows",
        "nabiz": "radar",
        "saat": "07:30",
        "siklik": "her g\u00fcn",
    }
    | {"grup": "rutin", "aktif": True},
    {"id": "bekci", "ad": "Bek\u00e7i", "tur": "windows", "siklik": "saatte bir", "grup": "sistem", "aktif": True},
    {
        "id": "aylik",
        "ad": "Ayl\u0131k",
        "tur": "claude",
        "saat": "09:30",
        "siklik": "her ay\u0131n 1\u2019i",
        "grup": "rutin",
    },
]


def test_imported_routines_come_paused_and_one_click_turns_one_on() -> None:
    cards = routines.view([], OLD, "tr", None)
    assert [c["id"] for c in cards] == ["gece-radar", "aylik"]  # system jobs are not offered
    assert not any(c["aktif"] for c in cards) and all(c["teklif"] for c in cards)
    assert cards[0]["runs"] and not cards[1]["runs"]  # monthly: listed honestly, Ellipix cannot run it
    rows, run = routines.change([], OLD, {"id": "gece-radar", "islem": "aktif"}, "tr", "2026-10-28T10:00:00")
    assert run is None and rows[0]["aktif"] and rows[0]["is"] == "radar" and rows[0]["kaynak"] == "aktarilan"
    with pytest.raises(ValueError):
        routines.change([], OLD, {"id": "aylik", "islem": "aktif"}, "tr", "2026-10-28T10:00:00")
    # an empty desk still offers the morning radar, paused
    assert [(c["id"], c["aktif"], c["saat"]) for c in routines.view([], [], "en", None)] == [
        ("gece-radar", False, "07:30")
    ]


def test_new_routine_time_and_run_now() -> None:
    rows, _ = routines.change(
        [], [], {"islem": "yeni", "ad": "Ak\u015fam", "ne": "\u00f6zet", "saat": "21:00"}, "tr", "t1"
    )
    assert rows[0]["aktif"] and rows[0]["is"] == "ajan" and routines.plan(rows[0]) == "daily@21:00"
    rid = rows[0]["id"]
    rows, _ = routines.change(rows, [], {"id": rid, "islem": "saat", "deger": "22:15"}, "tr", "t2")
    assert routines.plan(rows[0]) == "daily@22:15"
    with pytest.raises(ValueError):
        routines.change(rows, [], {"id": rid, "islem": "saat", "deger": "25:00"}, "tr", "t3")
    _, run = routines.change(rows, [], {"id": rid, "islem": "calistir"}, "tr", "t3")
    assert run is not None and run["id"] == rid


class Box:
    def __init__(self, rows: list[dict[str, Any]], now: dt.datetime):
        self.rows, self.now, self.ran = rows, [now], []

    def runner(self) -> routines.Runner:
        return routines.Runner(lambda: self.rows, lambda fn: fn(self.rows), self.run, lambda: "en", lambda: self.now[0])

    def run(self, r: dict[str, Any]) -> str:
        self.ran.append(r["id"])
        return "Radar scan started."


def test_scheduler_runs_the_morning_radar_at_its_time_and_not_when_off() -> None:
    on = {"id": "gece-radar", "is": "radar", "siklik": "her g\u00fcn", "saat": "07:30", "aktif": True}
    box = Box([on | {"acildi": "2026-10-28T06:00:00"}], dt.datetime(2026, 10, 28, 7, 0))
    r = box.runner()
    r.sync()
    assert r.catch_up() == [] and box.ran == []
    box.now[0] = dt.datetime(2026, 10, 28, 7, 30, 5)
    assert r.sched.tick() == ["gece-radar"] and box.ran == ["gece-radar"]
    assert box.rows[0]["son_kosu"] == "2026-10-28T07:30:05" and box.rows[0]["son_not"] == "Radar scan started."
    box.rows[0]["aktif"] = False  # turned off: the next morning nothing runs
    box.now[0] = dt.datetime(2026, 10, 29, 7, 31)
    assert r.sched.tick() == [] and box.ran == ["gece-radar"]


def test_a_run_missed_while_closed_runs_one_time_at_start_and_says_so() -> None:
    row = {"id": "gece-radar", "is": "radar", "siklik": "her g\u00fcn", "saat": "07:30", "aktif": True}
    row |= {"acildi": "2026-10-26T12:00:00", "son_kosu": "2026-10-27T07:30:00"}
    box = Box([row], dt.datetime(2026, 10, 28, 9, 0))  # the desk was closed at 07:30 today
    r = box.runner()
    r.sync()
    assert r.catch_up() == ["gece-radar"] and box.ran == ["gece-radar"]
    assert box.rows[0]["son_not"].startswith("Missed while Ellipix was closed")
    assert r.catch_up() == [] and box.ran == ["gece-radar"]  # once, not again
    paused = {**row, "aktif": False, "son_kosu": ""}
    assert not routines.missed(paused, dt.datetime(2026, 10, 28, 9, 0))  # never a run for one that is off


def _desk(tmp_path: Path, kind: str, monkeypatch: pytest.MonkeyPatch) -> Any:
    import server  # noqa: PLC0415

    data = tmp_path / kind
    (data / "veri").mkdir(parents=True)
    (data / "KOPYA.json").write_text(json.dumps({"kind": kind}), encoding="utf-8")
    (data / "hesap.json").write_text(json.dumps({"rutinler": OLD}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setenv("ROTA_CONFIG_DIR", str(tmp_path / f"cfg-{kind}"))
    server.configure(str(data), 0, ())
    return server, data


def test_the_write_is_open_on_the_own_desk_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    server, data = _desk(tmp_path, "yerel", monkeypatch)
    assert server.own_desk()
    cards = server.all_data()["rutinler"]
    assert cards[0]["id"] == "gece-radar" and not cards[0]["aktif"]
    out = server.w_routine({"id": "gece-radar", "islem": "aktif"})
    assert out["ok"]
    saved = json.loads((data / "veri" / "rutinlerim.json").read_text(encoding="utf-8"))
    assert saved[0]["aktif"] and saved[0]["saat"] == "07:30"
    assert server.all_data()["rutinler"][0]["aktif"]
    assert "rutin" not in server.capabilities()["kapali"]

    server, _ = _desk(tmp_path, "sample", monkeypatch)
    assert not server.own_desk()  # the sample (and the hosted copy) still refuses: the server's elif raises Refused
    assert "rutin" in server.capabilities()["kapali"]


# ---------------------------------------------------------------- the routine's own agent, and bringing the old ones in
class FakeSession:  # the bits of the agent session agent_start reads
    def __init__(self, text: str, ok: bool) -> None:
        self.id, self.durum, self._proc = "ots_fake", "bitti" if ok else "hata", None
        self.sonuc = {"metin": text, "hata": not ok}

    def bekle(self, _s: float) -> bool:
        return True

    def durdur(self) -> None:
        self.durum = "durdu"


def test_an_agent_routine_runs_its_agent_in_its_folder_and_saves_the_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pano_core import dispatch  # noqa: PLC0415

    started: list[dict[str, Any]] = []
    ready = [{"id": "cli:opencode", "ad": "OpenCode", "hazir": False, "neden": "bagla"}]
    monkeypatch.setattr(dispatch, "takilar", lambda store: ready)
    monkeypatch.setattr(dispatch, "ayar", lambda store: {})
    monkeypatch.setattr(dispatch, "_kimlik", lambda store, cli, secim: {"hazir": True})
    outside = [False]  # Settings: may agents reach the outside network? A cloud-model CLI needs the yes
    monkeypatch.setattr(dispatch, "_dis_ag", lambda store: outside[0])
    with pytest.raises(ValueError, match="network"):
        routines.agent_start(None, {"id": "x", "ajan": "opencode", "ne": "hi"}, "en", lambda *a: None)
    outside[0] = True

    def fake_start(store: Any, actor: Any, t: Any, istem: str, **k: Any) -> FakeSession:
        started.append({"istem": istem, **k})
        return FakeSession("wrote ok.txt", ok=True)

    monkeypatch.setattr(dispatch, "_baslat", fake_start)
    row = {"id": "r1", "ad": "Ok file", "ne": "write ok.txt", "siklik": "her g\u00fcn", "saat": "07:30", "aktif": True}
    row |= {"is": "ajan", "ajan": "opencode", "klasor": str(tmp_path), "acildi": "2026-10-28T06:00:00"}
    box = Box([row], dt.datetime(2026, 10, 28, 7, 0))
    ends: list[tuple[str, str, bool]] = []
    box.run = lambda r: routines.agent_start(None, r, "en", lambda *a: ends.append(a))  # type: ignore[method-assign]
    r = box.runner()
    r.sync()
    box.now[0] = dt.datetime(2026, 10, 28, 7, 30, 5)
    assert r.sched.tick() == ["r1"]
    for _ in range(100):  # the waiter thread reports at once (the fake session has ended)
        if ends:
            break
        time.sleep(0.05)
    assert started[0]["cwd"] == str(tmp_path) and started[0]["istem"] == "write ok.txt"
    assert ends and ends[0][0] == "r1" and ends[0][2] and "wrote ok.txt" in ends[0][1]
    assert box.rows[0]["son_not"].startswith("OpenCode started")
    routines.record(lambda fn: fn(box.rows), *ends[0], "2026-10-28T07:31:00")
    assert box.rows[0]["last_status"] == "ok" and "wrote ok.txt" in box.rows[0]["son_not"]
    # an agent that is not on this computer: the card says so and the run is a failure (Today shows it)
    box.rows[0]["ajan"] = "codex"
    assert "not found" in r.fire("r1") and box.rows[0]["last_status"] == "hata"


def test_weekday_routines_skip_the_weekend_and_are_not_missed_there() -> None:
    row = {"id": "w", "is": "ajan", "siklik": "hafta i\u00e7i", "saat": "09:00", "aktif": True, "acildi": "2026-10-01"}
    sat = dt.datetime(2026, 10, 31, 10, 0)  # a Saturday: the last weekday 09:00 was Friday's
    assert not routines.missed({**row, "son_kosu": "2026-10-30T09:00:00"}, sat)
    assert routines.missed({**row, "son_kosu": "2026-10-29T09:00:00"}, sat)
    box = Box([row], dt.datetime(2026, 10, 31, 8, 0))
    r = box.runner()
    r.sync()
    box.now[0] = dt.datetime(2026, 10, 31, 9, 0, 5)
    assert r.sched.tick() == [] and box.ran == []
    box.now[0] = dt.datetime(2026, 11, 2, 9, 0, 5)  # Monday
    assert r.sched.tick() == ["w"]


SKILL = """---
name: sabah-duzen
description: "Her sabah Pano'yu d\u00fczenle"
---

Pano'yu oku ve d\u00fczenle.
"""
# schtasks /query /fo csv /v as Windows writes it: the quotes inside "Task To Run" are not escaped
CSV_HEAD = (
    '"HostName","TaskName","Next Run Time","Status","Logon Mode","Last Run Time","Last Result","Author",'
    '"Task To Run","Start In","Comment","Scheduled Task State","Idle Time","Power Management","Run As User",'
    '"Delete Task If Not Rescheduled","Stop Task If Runs X Hours and X Mins","Schedule","Schedule Type","Start Time",'
    '"Start Date","End Date","Days","Months","Repeat: Every"'
)


def _task(name: str, author: str, action: str, start_in: str, state: str, kind: str, at: str, days: str) -> str:
    f = ["PC", name, "N/A", "Ready", "Interactive only", "N/A", "0", author, action, start_in, "N/A", state]
    f += ["Disabled", "", "me", "Disabled", "72:00:00", "", kind, at, "1.10.2026", "N/A", days, "N/A", "Disabled"]
    return '"' + '","'.join(f) + '"'


def _csv(folder: Path) -> str:
    run = f'wscript.exe "C:\\Windows\\x.vbs" "{folder}\\radar.cmd"'
    week = "MON, TUE, WED, THU, FRI"
    return "\n".join(
        [
            CSV_HEAD,
            _task("\\EkmekRadari", "PC\\me", run, str(folder), "Enabled", "Daily ", "07:30:00", "Every 1 day(s)"),
            _task("\\EkmekRadari", "PC\\me", run, str(folder), "Enabled", "Daily ", "19:30:00", "Every 1 day(s)"),
            _task("\\Rapor", "PC\\me", f"python {folder}\\r.py", "N/A", "Enabled", "Weekly", "09:00:00", week),
            _task("\\Kapali", "PC\\me", f"python {folder}\\k.py", "N/A", "Disabled", "Daily ", "10:00:00", ""),
            _task("\\Microsoft\\Windows\\Defrag", "Microsoft", "C:\\Windows\\defrag.exe", "N/A", "Enabled", "Weekly", "", ""),
            _task("\\Up", "PC\\me", "C:\\Program Files\\S\\up.exe -q", "C:\\Program Files\\S", "Enabled", "At logon", "", ""),
            CSV_HEAD,  # the header repeats per task folder
        ]
    )  # fmt: skip


def _tree(p: Path) -> dict[str, tuple[int, bytes]]:
    return {str(f): (f.stat().st_mtime_ns, f.read_bytes()) for f in p.rglob("*") if f.is_file()}


# ---------------------------------------------------------------- bring the computer's routines (owner 29 Oct, 0.3.5)
# "The routines came, all of them; I cannot delete the one I want; there are several 'ogle derin'; I cannot choose
# which agent does it." Claude Desktop's own list gives each task its name, schedule and folder; what is not a routine
# is left out and counted; bringing again keeps the person's choices; remove/restore; twins are named, not merged.
SECRET = "PLANTED-VALUE-do-not-copy-0000"
OWN = "D:\\Isler"  # the person's own folder in the Windows list (not a system folder; it need not exist here)


def _claude_data(tmp_path: Path) -> Path:
    """Claude Desktop's Claude-Data folder with two task lists (an older and a newer session): the newest wins."""
    base = tmp_path / "Claude-Data"

    def put(session: str, tasks: list[dict[str, Any]], age: int) -> None:
        f = base / "claude_x" / "claude-code-sessions" / session / "s1" / "scheduled-tasks.json"
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({"scheduledTasks": tasks, "recordedSkips": []}), encoding="utf-8")
        os.utime(f, (time.time() - age, time.time() - age))

    perms = {"approvedPermissions": [{"tool": "Bash", "token": SECRET}]}  # never read, never copied
    old = {"id": "studyo-ogle-derin", "displayName": "Old name", "cronExpression": "0 13 * * *", "enabled": True}
    put("a", [old], 3600)
    ogle = {**perms, "id": "studyo-ogle-derin", "displayName": "STUDYO \u00f6\u011fle derin", "cwd": str(tmp_path)}
    ogle |= {"cronExpression": "0 14 * * *", "enabled": True, "filePath": "x"}
    ustun = {**perms, "id": "ustun-cikti-tarama", "displayName": "Haftal\u0131k tarama", "enabled": True}
    ustun["cronExpression"] = "0 10 * * 1,3,6"
    rest = [
        {"id": "aylik", "displayName": "Ayl\u0131k", "cronExpression": "30 9 1 * *", "enabled": True},
        {"id": "kapali", "displayName": "Kapal\u0131", "cronExpression": "0 9 * * *", "enabled": False},
        {"id": "bir-kez", "displayName": "Bir kez", "cronExpression": None, "fireAt": 1791892800000},
    ]
    put("b", [ogle, ustun, *rest], 0)
    return base


def _machine_csv() -> str:
    run = f"python {OWN}\\r.py"
    rows = [
        CSV_HEAD,
        _task("\\STUDYO-ogle-derin", "PC\\me", run, OWN, "Enabled", "Daily ", "14:00:00", "Every 1 day(s)"),
        _task("\\Haftalik", "PC\\me", run, OWN, "Enabled", "Weekly", "09:00:00", "MON, WED, SAT"),
        _task("\\Saatlik", "PC\\me", run, OWN, "Enabled", "One Time Only, Hourly ", "10:00:00", "N/A"),
        _task("\\Kapali", "PC\\me", run, OWN, "Enabled", "Daily ", "10:00:00", "").replace('"Ready"', '"Disabled"'),
        _task("\\Tek", "PC\\me", run, OWN, "Enabled", "One Time Only", "10:00:00", "N/A"),
        _task("\\Servis", "PC\\me", f"wscript {OWN}\\s.vbs", OWN, "Enabled", "At logon time", "N/A", "N/A"),
        _task("\\Acilista", "PC\\me", run, OWN, "Enabled", "At system start up", "N/A", "N/A"),
        _task("\\Dakikalik", "PC\\me", run, OWN, "Enabled", "One Time Only, Minute ", "10:00:00", "N/A"),
        _task("\\Microsoft\\Windows\\Defrag", "Microsoft", "C:\\Windows\\defrag.exe", "N/A", "Enabled", "Weekly", "", ""),
        _task("\\Up", "PC\\me", "C:\\Program Files\\S\\up.exe", "C:\\Program Files\\S", "Enabled", "At logon", "", ""),
    ]  # fmt: skip
    return "\n".join(rows)


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    tasks = tmp_path / "scheduled-tasks"
    for name in ("studyo-ogle-derin", "ustun-cikti-tarama", "eski-silinmis"):
        (tasks / name).mkdir(parents=True)
        (tasks / name / "SKILL.md").write_text(SKILL.replace("sabah-duzen", name), encoding="utf-8")
    monkeypatch.setenv("ROTA_CLAUDE_TASKS", str(tasks))
    monkeypatch.setenv("ROTA_CLAUDE_DATA", str(_claude_data(tmp_path)))
    csv = tmp_path / "tasks.csv"
    csv.write_text(_machine_csv(), encoding="utf-8")
    monkeypatch.setenv("ROTA_TASKS_CSV", str(csv))
    return tmp_path


def test_cron_maps_to_the_routine_frequency_and_time() -> None:
    assert routines.from_cron("0 14 * * *") == {"siklik": "her g\u00fcn", "saat": "14:00"}
    assert routines.from_cron("5 9 * * 1-5") == {"siklik": "hafta i\u00e7i", "saat": "09:05"}
    assert routines.from_cron("0 11 * * 0,6") == {"siklik": "hafta sonu", "saat": "11:00"}
    assert routines.from_cron("0 11 * * SAT,7") == {"siklik": "hafta sonu", "saat": "11:00"}
    assert routines.from_cron("0 10 * * 1,3,6") == {"siklik": "days", "saat": "10:00", "weekdays": [0, 2, 5]}
    assert routines.from_cron("30 * * * *") == {"siklik": "saatte bir", "saat": ""}
    for cannot in ("30 9 1 * *", "10 5,8 24 10 *", "*/5 * * * *", "nonsense"):
        r = routines.from_cron(cannot)
        assert r["siklik"].startswith("cron:") and routines.plan(r) is None  # listed honestly, stays off


def test_bring_reads_claude_desktops_list_and_leaves_out_what_is_not_a_routine(machine: Path) -> None:
    found, left = routines.scan_machine("tr")
    by = {r["ad"]: r for r in found}
    assert set(by) == {
        "STUDYO \u00f6\u011fle derin",
        "Haftal\u0131k tarama",
        "Ayl\u0131k",
        "STUDYO-ogle-derin",
        "Haftalik",
        "Saatlik",
    }
    ogle = by["STUDYO \u00f6\u011fle derin"]  # the newest list wins: its name, time and folder
    assert (ogle["siklik"], ogle["saat"], ogle["klasor"], ogle["ajan"]) == (
        "her g\u00fcn",
        "14:00",
        str(machine),
        "claude_code",
    )
    assert ogle["istem"] == "Pano'yu oku ve d\u00fczenle." and routines.plan(ogle) == "daily@14:00"
    ustun = by["Haftal\u0131k tarama"]
    assert (ustun["siklik"], ustun["weekdays"], routines.plan(ustun)) == ("days", [0, 2, 5], "daily@10:00")
    assert routines.plan(by["Ayl\u0131k"]) is None  # monthly: listed, off
    assert (by["Haftalik"]["siklik"], by["Haftalik"]["weekdays"]) == ("days", [0, 2, 5])
    assert {(x["name"], x["reason"]) for x in left} == {
        ("Kapal\u0131", "disabled"),
        ("Bir kez", "one_time"),
        ("eski-silinmis", "gone"),  # a SKILL.md folder Claude Desktop no longer lists
        ("Kapali", "disabled"),
        ("Tek", "one_time"),
        ("Servis", "service"),
        ("Acilista", "service"),
        ("Dakikalik", "service"),
    }  # Microsoft's and installed programs' jobs are not the person's: not counted at all
    assert SECRET not in json.dumps([found, left]) and "approvedPermissions" not in json.dumps([found, left])
    rows, rep = routines.bring([], (found, left), "tr", "t1")
    assert rep["not"] == (
        "6 rutin getirildi \u00b7 5 kapal\u0131/eski g\u00f6rev ve 3 arka plan hizmeti getirilmedi "
        "(Windows'ta kal\u0131r)"
    )
    assert len(rows) == 6 and not any(r["aktif"] for r in rows)


def test_bringing_again_keeps_the_persons_choices_and_moves_left_out_ones_away(machine: Path) -> None:
    found, left = routines.scan_machine("en")
    rows, _ = routines.bring([], (found, []), "en", "t1")  # as an earlier version brought them: nothing left out
    stale = {"id": routines._id("win-", "\\Tek"), "ad": "Tek", "siklik": "?", "aktif": False, "kaynak": "windows"}
    used = {"id": routines._id("win-", "\\Kapali"), "ad": "Kapali", "siklik": "her g\u00fcn", "saat": "10:00"}
    used |= {"aktif": True, "acildi": "t0", "kaynak": "windows"}  # one the person turned on stays theirs
    rows += [stale, used]
    ogle = next(r for r in rows if r["ad"] == "STUDYO \u00f6\u011fle derin")
    rows, _ = routines.change(rows, [], {"id": ogle["id"], "islem": "ajan", "deger": "codex"}, "en", "t2")
    rows, _ = routines.change(rows, [], {"id": ogle["id"], "islem": "kapsam", "deger": "only Radar"}, "en", "t2")
    rows, _ = routines.change(rows, [], {"id": ogle["id"], "islem": "aktif"}, "en", "t2")
    for r in rows:
        if r["id"] == ogle["id"]:
            r["ad"], r["saat"] = "edited by an old version", "13:00"
    again, rep = routines.bring(rows, (found, left), "en", "t3")
    o = next(r for r in again if r["id"] == ogle["id"])
    got = (o["ad"], o["saat"], o["ajan"], o["kapsam"], o["aktif"])
    assert got == ("STUDYO \u00f6\u011fle derin", "14:00", "codex", "only Radar", True)
    assert next(r for r in again if r["id"] == stale["id"])["removed"]["reason"] == "one_time"
    assert not next(r for r in again if r["id"] == used["id"]).get("removed")  # turned on once: never moved away
    assert rep["moved"] == 1 and rep["added"] == 0 and len(again) == len(rows)


def test_remove_moves_a_routine_to_the_removed_list_and_restore_brings_it_back(machine: Path) -> None:
    rows, _ = routines.bring([], routines.scan_machine("tr"), "tr", "t1")
    rid = rows[0]["id"]
    rows, _ = routines.change(rows, [], {"id": rid, "islem": "remove"}, "tr", "t2")
    assert rows[0]["removed"]["reason"] == "person" and not rows[0]["aktif"] and len(rows) == 6  # nothing deleted
    card = next(c for c in routines.view(rows, [], "tr", None) if c["id"] == rid)
    assert card["removed"] and card["removable"]
    again, _ = routines.bring(rows, routines.scan_machine("tr"), "tr", "t3")
    assert next(r for r in again if r["id"] == rid)["removed"]["reason"] == "person"  # bringing again keeps it out
    rows, _ = routines.change(again, [], {"id": rid, "islem": "restore"}, "tr", "t4")
    assert "removed" not in rows[0]
    with pytest.raises(ValueError):  # the morning radar is turned off, never removed
        routines.change([], [], {"id": routines.RADAR_ID, "islem": "remove"}, "tr", "t5")
    assert not next(c for c in routines.view([], [], "tr", None) if c["id"] == routines.RADAR_ID)["removable"]


def test_twins_from_claude_windows_and_the_old_desk_are_named_not_merged(machine: Path) -> None:
    rows, _ = routines.bring([], routines.scan_machine("tr"), "tr", "t1")
    old = {"id": "studyo-ogle-derin", "ad": "\u00d6\u011fle derin", "tur": "claude", "gorev": "studyo-ogle-derin"}
    old |= {"grup": "rutin", "siklik": "her g\u00fcn", "saat": "14:00"}
    cards = {c["ad"]: c for c in routines.view(rows, [old], "tr", None)}
    assert {t["ad"] for t in cards["STUDYO \u00f6\u011fle derin"]["twins"]} == {
        "\u00d6\u011fle derin",
        "STUDYO-ogle-derin",
    }
    assert {t["group"] for t in cards["\u00d6\u011fle derin"]["twins"]} == {"claude_desktop", "windows"}
    assert cards["Haftal\u0131k tarama"]["twins"] == [] and len(cards) == 8  # all still there (and the radar offer)


def test_a_routine_on_chosen_days_runs_only_on_those_days() -> None:
    req = {"islem": "yeni", "ad": "\u00dcst\u00fcn", "ne": "tara", "siklik": "days", "weekdays": "0,2,5"}
    rows, _ = routines.change([], [], req, "tr", "t")
    rows[0].update(saat="10:00", aktif=True, acildi="2026-10-01T00:00:00")
    assert routines.days(rows[0]) == {0, 2, 5}
    with pytest.raises(ValueError):
        routines.change([], [], {**req, "weekdays": ""}, "tr", "t")
    box = Box(rows, dt.datetime(2026, 11, 2, 9, 0))  # Monday 2 Nov 2026
    r = box.runner()
    r.sync()
    ran = []
    for day in range(2, 9):  # Mon 2 .. Sun 8 November
        box.now[0] = dt.datetime(2026, 11, day, 10, 0, 5)
        if r.sched.tick():
            ran.append(box.now[0].strftime("%a"))
    assert ran == ["Mon", "Wed", "Sat"]
    sun = dt.datetime(2026, 11, 8, 12, 0)  # missed only when the last chosen day's run did not happen
    assert not routines.missed({**rows[0], "son_kosu": "2026-11-07T10:00:05"}, sun)
    assert routines.missed({**rows[0], "son_kosu": "2026-11-04T10:00:05"}, sun)
    rows, _ = routines.change(rows, [], {"id": rows[0]["id"], "islem": "frequency", "siklik": "hafta sonu"}, "tr", "t")
    assert routines.days(rows[0]) == {5, 6} and "weekdays" not in rows[0]


def test_the_desk_brings_them_shows_the_summary_and_writes_nothing_on_the_machine(
    machine: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    server, data = _desk(tmp_path, "yerel", monkeypatch)
    before = _tree(machine / "Claude-Data") | _tree(machine / "scheduled-tasks")
    out = server.w_routine({"islem": "getir"})
    assert out["ok"] and out["found"] == 6 and len(out["left"]) == 8 and out["not"].startswith("6 ")
    saved = json.loads((data / "veri" / "rutinlerim.json").read_text(encoding="utf-8"))
    assert len(saved) == 6 and not any(r["aktif"] for r in saved) and all(r["old_still_on"] for r in saved)
    assert server.w_routine({"islem": "getir"})["ok"]  # again: nothing new
    assert len(json.loads((data / "veri" / "rutinlerim.json").read_text(encoding="utf-8"))) == 6
    assert _tree(machine / "Claude-Data") | _tree(machine / "scheduled-tasks") == before  # only read


def test_without_claude_desktops_list_the_skill_folders_come_with_the_time_unknown(
    machine: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ROTA_CLAUDE_DATA", str(machine / "nowhere"))
    found, left = routines.claude_tasks(machine / "scheduled-tasks", routines.claude_list())
    assert len(found) == 3 and left == [] and all(r["saat"] == "" and routines.needs_time(r) for r in found)
