"""Local runtime (AL-15 parts, K3, M2, C2): start/stop on a Turkish path with spaces, routine switch obeyed
by the in-process scheduler, cached doctor, per-OS reveal and autostart, backup."""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

import cli  # noqa: E402
from yerel import doctor, os_adapters, runtime  # noqa: E402
from yerel.scheduler import Routine, Scheduler  # noqa: E402

# These start real desks (main + sample) on picked ports: two xdist workers at once took each other's port
# (CI 24 Oct). One worker runs this file in order.
pytestmark = pytest.mark.xdist_group("masa_baslat")


def _bos_port() -> int:
    import socket

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    home = tmp_path / "home"
    monkeypatch.setenv("LOCALAPPDATA", str(home))
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
    monkeypatch.setattr(runtime, "platform_home", lambda: home / "Ellipix")
    # Test desks never scan from the person's ports (7860 desk, 7861 sample, 7798 MCP): on this PC the person's own
    # desk and the CI runner's test runs use that range at the same time, and two runs picked the same port there
    # (test_first_start / test_local_start failed once each, 24-26 Oct). Each test starts from a port the OS gave.
    monkeypatch.setattr(runtime, "DEFAULT_PORT", _bos_port())
    monkeypatch.setattr(runtime, "MCP_PORT", _bos_port())
    return tmp_path / "ğüşİı klasör" / "Gökçe Şahin" / "veri"


def test_local_start(data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["--data", str(data), "start", "--no-browser", "--port", str(runtime.DEFAULT_PORT)]) == 0
    try:
        st = runtime.running(data)
        assert st and st["url"].startswith("http://127.0.0.1:")
        with urllib.request.urlopen(st["url"], timeout=5) as r:  # noqa: S310 - loopback
            assert r.status == 200 and b"Ellipix" in r.read()
        assert (data / "KOPYA.json").is_file()  # first start seeds the sample workspace
        again = runtime.start(data)
        assert again["already"] and again["port"] == st["port"]
        assert cli.main(["--data", str(data), "status"]) == 0
        assert runtime.read_config()["data_dir"] == str(data.resolve())
    finally:
        assert cli.main(["--data", str(data), "stop"]) == 0
    assert runtime.running(data) is None
    assert "Ellipix is running" in capsys.readouterr().out


def test_port_is_picked_when_taken() -> None:
    import socket

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        taken = s.getsockname()[1]
        assert runtime.pick_port(taken) != taken


def test_a_port_another_program_answers_on_is_not_free() -> None:
    """CI on the owner's PC: on Windows 127.0.0.1:7798 still binds while someone else's server listens on 0.0.0.0:7798,
    so our MCP looked started and the test got that server's 401. port_free also asks whether anything answers; that
    check is tested on loopback (a test listening on 0.0.0.0 makes Windows ask about its firewall, #99 K-44)."""
    import socket

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        taken = s.getsockname()[1]
        assert runtime._listening(taken)  # the check that catches the 0.0.0.0 case, whatever bind() said
        assert not runtime.port_free(taken)


def test_the_sample_never_takes_the_main_desks_port(data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Hata avi 24 Eki: with the main desk closed, "Look at the sample first" opened the sample on 7860, the port
    the person's own desk comes back on. Every port counts as free here and nothing is really started."""

    class Stop(Exception):
        pass

    def no_start(argv: list[str], **_kw: object) -> None:
        raise Stop(argv[argv.index("--port") + 1])

    monkeypatch.setattr(runtime, "port_free", lambda _p: True)
    monkeypatch.setattr(runtime.subprocess, "Popen", no_start)
    with pytest.raises(Stop) as sample:
        runtime.start(data.parent / "ornek", sample=True, mcp=False)
    assert int(str(sample.value)) != runtime.DEFAULT_PORT
    with pytest.raises(Stop) as own:
        runtime.start(data, mcp=False)
    assert int(str(own.value)) == runtime.DEFAULT_PORT  # the person's own desk keeps its port


def test_first_start_is_an_empty_real_workspace_and_the_sample_has_its_own_desk(data: Path) -> None:
    """Owner decision 22 Oct: a real install starts empty (first run, no sample strip); the sample is optional,
    on its own desk and in its own folder, and stops with the main desk."""
    assert cli.main(["--data", str(data), "start", "--no-browser"]) == 0
    try:
        st = runtime.running(data)
        assert st
        base = st["url"].split("/v2")[0]
        assert json.loads((data / "KOPYA.json").read_text(encoding="utf-8"))["kind"] == "yerel"
        with pytest.raises(urllib.error.HTTPError) as stranger:  # Tur 1: a script without the local key
            urllib.request.urlopen(base + "/api/v2/ilk-deneyim", timeout=5)  # noqa: S310 - loopback
        assert stranger.value.code == 401
        key = {"Authorization": f"Bearer {runtime.local_token()}"}
        with urllib.request.urlopen(urllib.request.Request(base + "/api/v2/oturum", headers=key), timeout=5) as r:  # noqa: S310
            assert r.status == 200  # the key opens the agent's own routes...
        with pytest.raises(
            urllib.error.HTTPError
        ) as agent:  # ...and only those (ADR 0003): the first run is the person's
            urllib.request.urlopen(urllib.request.Request(base + "/api/v2/ilk-deneyim", headers=key), timeout=5)  # noqa: S310
        assert agent.value.code == 403
        sample = runtime.start_sample()
        assert sample["port"] != st["port"] and "mcp_url" not in sample
        assert runtime.sample_dir() != data and (runtime.sample_dir() / "veri" / "projeler.json").is_file()
        with urllib.request.urlopen(sample["url"].split("/v2")[0] + "/healthz", timeout=5) as r:  # noqa: S310
            assert r.status == 200  # its own desk is up
        assert json.loads((runtime.sample_dir() / "KOPYA.json").read_text(encoding="utf-8"))["kind"] == "sample"
        assert not (data / "veri" / "projeler.json").exists()  # the person's data stays untouched
        assert runtime.start_sample()["already"]
    finally:
        cli.main(["--data", str(data), "stop"])
    assert runtime.running(runtime.sample_dir()) is None  # stopping the desk stops the sample desk too


def test_refuses_a_non_empty_foreign_folder(tmp_path: Path) -> None:
    (tmp_path / "belge.txt").write_text("x", encoding="utf-8")
    with pytest.raises(SystemExit):
        runtime.ensure_data(tmp_path)


def test_routine_toggle_real_scheduler() -> None:
    now = [dt.datetime(2026, 11, 4, 9, 30)]
    sched = Scheduler(clock=lambda: now[0])
    switch = {"on": True}
    runs: list[dt.datetime] = []
    sched.add(Routine("haber_denetle", "hourly", lambda: runs.append(now[0]), enabled=lambda: switch["on"]))
    now[0] = dt.datetime(2026, 11, 4, 10, 0, 5)
    assert sched.tick() == ["haber_denetle"]
    switch["on"] = False  # user turns it off in Control > Routines
    now[0] = dt.datetime(2026, 11, 4, 11, 0, 5)
    assert sched.tick() == [] and len(runs) == 1
    switch["on"] = True
    now[0] = dt.datetime(2026, 11, 4, 12, 0, 5)
    assert sched.tick() == ["haber_denetle"] and len(runs) == 2
    # computer was off for a day: one run, not 24
    now[0] = dt.datetime(2026, 11, 5, 12, 30)
    assert sched.tick() == ["haber_denetle"] and len(runs) == 3
    assert sched.run_now("haber_denetle") == "ok"


def test_failing_routine_is_recorded_and_daily_schedule() -> None:
    now = [dt.datetime(2026, 11, 4, 20, 0)]
    sched = Scheduler(clock=lambda: now[0])
    r = sched.add(Routine("gun_sonu", "daily@21:00", lambda: 1 / 0))
    assert r.next_due == dt.datetime(2026, 11, 4, 21, 0)
    now[0] = dt.datetime(2026, 11, 4, 21, 0)
    sched.tick()
    assert r.history[-1][1].startswith("error") and r.next_due == dt.datetime(2026, 11, 5, 21, 0)


def test_doctor_cached(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    first = doctor.doctor(tmp_path)
    assert first["cached"] is False and {c["ad"] for c in first["checks"]} >= {"python", "data_writable", "gpu"}
    # a cached answer runs no check at all (a wall-clock bound measured the CI host's load: CI 40401435111, 228 ms)
    monkeypatch.setattr(doctor, "run_checks", lambda _d: pytest.fail("the cached answer re-ran the checks"))
    assert doctor.doctor(tmp_path)["cached"] is True
    monkeypatch.undo()
    assert doctor.doctor(tmp_path, fresh=True)["cached"] is False


@pytest.mark.parametrize(
    ("system", "head"), [("windows", ["explorer"]), ("macos", ["open", "-R"]), ("linux", ["xdg-open"])]
)
def test_reveal_per_os(system: str, head: list[str], tmp_path: Path) -> None:
    f = tmp_path / "a.txt"
    f.write_text("x", encoding="utf-8")
    cmd = os_adapters.reveal_command(f, system)
    assert cmd[: len(head)] == head
    assert str(f) in cmd[-1] or (system == "linux" and cmd[-1] == str(tmp_path))


@pytest.mark.parametrize("system", ["windows", "macos", "linux"])
def test_autostart_per_os(system: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APPDATA", raising=False)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    cmd = ["/opt/py thon/python", "cli.py", "start", "--no-browser"]
    f = os_adapters.set_autostart(True, cmd, system, tmp_path)
    assert f.is_file() and tmp_path in f.parents
    body = f.read_text(encoding="utf-8")
    assert "start" in body and ("py thon" in body)
    os_adapters.set_autostart(False, cmd, system, tmp_path)
    assert not f.exists()


def test_backup_zips_data_without_earlier_backups(tmp_path: Path) -> None:
    (tmp_path / "veri").mkdir()
    (tmp_path / "veri" / "projeler.json").write_text("[]", encoding="utf-8")
    first = runtime.backup(tmp_path)
    second = runtime.backup(tmp_path)
    names = zipfile.ZipFile(second).namelist()
    assert "veri/projeler.json" in names and not any(n.startswith("yedekler/") for n in names)
    assert first.parent == second.parent == tmp_path / "yedekler"


def test_a_port_taken_between_pick_and_bind_is_never_reported_as_our_desk(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Root cause of the start flakiness: pick_port says free, another desk binds it a moment later, our desk cannot
    bind and exits, and start() used to report the desk that answered there (someone else's) as ours. Now only a
    desk serving this folder counts, and a desk that lost its port starts again on the next free one."""
    import http.server
    import threading

    class Baska(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - stdlib name
            body = json.dumps({"veri": runtime.fingerprint(data.parent / "baska")}).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(body if self.path == "/api/v2/kimlik" else b"Ellipix")

        def log_message(self, *a: object) -> None:
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Baska)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    taken = srv.server_address[1]
    gercek = runtime.pick_port
    sira = [taken]  # the first pick is the stale one: the other desk took it after the check
    monkeypatch.setattr(runtime, "pick_port", lambda p=0: sira.pop(0) if sira else gercek(p))
    try:
        info = runtime.start(data, mcp=False)
        try:
            assert info["port"] != taken and runtime.ours(info["port"], data)
            assert runtime.running(data)["port"] == info["port"]
        finally:
            runtime.stop(data)
    finally:
        srv.shutdown()


def test_a_desk_for_another_folder_on_the_remembered_port_is_not_ours(tmp_path: Path) -> None:
    """The state file remembers port N; another desk (a test desk, the sample) now answers there. Joining it would show
    someone else's workspace, where the folder change is refused ("off in this copy"). Only a matching hash counts."""
    import http.server
    import threading

    data = tmp_path / "veri"
    data.mkdir()
    answer: dict[str, object] = {}

    class Desk(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - stdlib name
            if self.path == "/api/v2/kimlik" and answer:
                body = json.dumps(answer).encode()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_response(200 if self.path == "/v2" else 404)
                self.end_headers()

        def log_message(self, *a: object) -> None:
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Desk)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        port = srv.server_address[1]
        (data / runtime.STATE_FILE).write_text(json.dumps({"pid": 1, "port": port}), encoding="utf-8")
        answer.update(veri=runtime.fingerprint(tmp_path / "baska"))
        assert runtime.running(data) is None  # someone else's desk
        answer.update(veri=runtime.fingerprint(data))
        assert runtime.running(data)["port"] == port  # ours
        answer.clear()
        assert runtime.running(data) is None  # any server answering 404 on the identity page is not our desk
    finally:
        srv.shutdown()


def test_install_bin_puts_the_launcher_where_no_update_moves_it(data: Path) -> None:
    """Tur 2a §d.1: agents run ellipix.mjs + its tool list + the hook from <platform home>/bin; a second call copies
    nothing new, a changed source replaces the copy."""
    root = data.parent / "paket"
    for rel, _ in runtime.BIN_FILES:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(rel, encoding="utf-8")
    dest = runtime.install_bin(root)
    assert dest == runtime.platform_home() / "bin"
    assert sorted(p.name for p in dest.iterdir()) == sorted(name for _, name in runtime.BIN_FILES)
    (root / "packages/connect/bin/ellipix.mjs").write_text("v2", encoding="utf-8")
    runtime.install_bin(root)
    assert (dest / "ellipix.mjs").read_text(encoding="utf-8") == "v2" and not list(dest.glob("*.yeni"))


def test_connect_claude_code_asks_for_the_whole_pack_and_undo_takes_it_back(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tur 2a step 4: one yes = connection + skills + sub-agents + hooks for Claude Code; undo always takes the pack."""
    import subprocess

    from yerel import ajan_bagla

    calls: list[list[str]] = []
    monkeypatch.setattr(runtime, "start", lambda d: {"mcp_url": "http://127.0.0.1:1"})
    monkeypatch.setattr(runtime, "wait_mcp", lambda info, t: True)
    monkeypatch.setattr(runtime, "install_bin", lambda root: root)
    monkeypatch.setattr(
        ajan_bagla, "_run", lambda args: calls.append(args) or subprocess.CompletedProcess(args, 0, "[]", "")
    )
    assert ajan_bagla.handle({"islem": "bagla", "ajan": "claude"}, data)[0] == 200
    assert ajan_bagla.handle({"islem": "geri_al", "ajan": "claude"}, data)[0] == 200
    assert ajan_bagla.handle({"islem": "bagla", "ajan": "codex"}, data)[0] == 200
    assert calls[0][calls[0].index("--pack-only") + 1] == "mcp,skill,agent,hook"
    assert "--skills" in calls[1] and "--no-pack" in calls[2]


def test_skills_only_clients_come_from_clients_json(data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tur 2 §5.2: the desk's client list is packages/deneyim/clients.json; VS Code and Antigravity (no MCP entry
    writer yet) are listed and get the pack's skills only, never a connect call."""
    import subprocess

    from yerel import ajan_bagla

    assert {"vscode", "antigravity"} <= set(ajan_bagla.SKILLS_ONLY) <= set(ajan_bagla.CLIENTS)
    calls: list[list[str]] = []
    monkeypatch.setattr(
        ajan_bagla, "_run", lambda args, **k: calls.append(args) or subprocess.CompletedProcess(args, 0, "[]", "")
    )
    monkeypatch.setattr(ajan_bagla, "_contacts", dict)
    monkeypatch.setattr(ajan_bagla, "one_record", lambda agents, d: None)
    code, body = ajan_bagla.handle({"islem": "liste"}, data)
    assert code == 200 and {a["id"] for a in body["ajanlar"]} >= {"vscode", "antigravity"}
    assert ajan_bagla.handle({"islem": "bagla", "ajan": "vscode"}, data)[0] == 200
    assert ajan_bagla.handle({"islem": "geri_al", "ajan": "antigravity"}, data)[0] == 200
    assert calls[1][:3] == ["pack", "--client", "vscode"] and "skill" in calls[1]
    assert calls[2][:3] == ["pack", "--client", "antigravity"] and "--uninstall-pack" in calls[2]


def _stages(monkeypatch: pytest.MonkeyPatch, agent: dict[str, object], probe: bool, contact: str | None) -> object:
    import subprocess

    from yerel import ajan_bagla

    listing = json.dumps([{"id": "claude", **agent}])
    monkeypatch.setattr(ajan_bagla, "_run", lambda a, timeout=120: subprocess.CompletedProcess(a, 0, listing, ""))
    monkeypatch.setattr(ajan_bagla, "_probe", lambda ident, wait: probe)
    monkeypatch.setattr(ajan_bagla, "_contacts", lambda: {"bag_claude_aaaaaa": contact} if contact else {})
    return ajan_bagla.test_connection("claude", Path("."))


def test_connection_test_stops_at_the_first_red_with_its_own_fix(data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tur 2a step 5 (§b.5): 4 stages; green only when the agent app itself reached Ellipix after connecting."""
    keys = runtime.platform_home() / "anahtarlar"
    keys.mkdir(parents=True)
    (keys / "bag_claude_aaaaaa").write_text("k" * 43, encoding="utf-8")
    ok = {"kurulu": True, "bagli": True, "eski": False, "baglanti": "bag_claude_aaaaaa"}
    later = (dt.datetime.now() + dt.timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%S")
    before = (dt.datetime.now() - dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")

    def shape(r: object) -> tuple[str, list[tuple[int, str, str]]]:
        assert isinstance(r, dict)
        return r["sonuc"], [(s["asama"], s["durum"], s["onar"]) for s in r["asamalar"]]

    assert shape(_stages(monkeypatch, {"kurulu": False, "bagli": False}, True, later)) == (
        "kirmizi", [(1, "kirmizi", "rehber")])  # fmt: skip
    assert shape(_stages(monkeypatch, {**ok, "eski": True}, True, later))[1][-1] == (2, "kirmizi", "onar")
    assert shape(_stages(monkeypatch, ok, False, later))[1][-1] == (3, "kirmizi", "yeniden_baslat")
    assert shape(_stages(monkeypatch, ok, True, None)) == ("sari", [(1, "yesil", ""), (2, "yesil", ""), (3, "yesil", ""), (4, "bekliyor", "tekrar")])  # fmt: skip
    assert shape(_stages(monkeypatch, ok, True, before))[0] == "sari"  # a contact from before this connection
    assert shape(_stages(monkeypatch, ok, True, later))[0] == "yesil"


def test_connection_test_waits_ten_seconds_at_most(data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import subprocess

    from yerel import ajan_bagla

    waited: list[float] = []

    def slow(a: list[str], timeout: float = 120) -> subprocess.CompletedProcess[str]:
        waited.append(timeout)
        raise subprocess.TimeoutExpired(a, timeout)

    monkeypatch.setattr(ajan_bagla, "_run", slow)
    r = ajan_bagla.test_connection("claude", Path("."))
    assert r == {"asamalar": [{"asama": 1, "durum": "zaman", "onar": "tekrar"}], "sonuc": "kirmizi"} and waited == [10]


def test_stage_two_sees_a_hook_whose_file_is_gone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from yerel import ajan_bagla

    monkeypatch.setenv("ELLIPIX_HOME", str(tmp_path))
    script = tmp_path / "bin" / "ellipix_hook.mjs"
    hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": f'"node" "{script.as_posix()}" proof'}]}]}}
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "settings.json").write_text(json.dumps(hooks), encoding="utf-8")
    (tmp_path / "node").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert ajan_bagla.hooks_in_place("claude") is False
    script.parent.mkdir()
    script.write_text("", encoding="utf-8")
    assert ajan_bagla.hooks_in_place("claude") is True and ajan_bagla.hooks_in_place("codex") is True


def test_the_launcher_reaches_the_real_desk_as_its_own_connection(
    data: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tur 2a steps 3 + 5 against the real desk and MCP server: the connection's own key reaches the desk under its
    own id; the desk's test call is not counted as the agent's contact, the agent's own call is."""
    import shutil
    import subprocess

    from yerel import ajan_bagla

    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    monkeypatch.setenv("ELLIPIX_HOME", str(tmp_path / "ev"))  # where the MCP server notes contact (not the real home)
    info = runtime.start(data, port=7863)
    try:
        assert runtime.wait_mcp(info, 60)
        runtime.install_bin(DESK.parents[1])
        ph, ident = runtime.platform_home(), "bag_claude_abcdef"
        (ph / "anahtarlar").mkdir(parents=True, exist_ok=True)
        (ph / "anahtarlar" / ident).write_text("c" * 43, encoding="utf-8")
        assert ajan_bagla._probe(ident, 30) and not ajan_bagla.reached_after_connect(ident)
        call = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "session_info", "arguments": {}}}
        p = subprocess.run(  # noqa: S603 - the agent app's own launcher
            [node, str(ph / "bin" / "ellipix.mjs"), "mcp", "--local", "--baglanti", ident, "--home", str(ph)],
            input=json.dumps(call) + "\n", capture_output=True, text=True, encoding="utf-8", timeout=60, check=False,
        )  # fmt: skip
        body = json.loads(json.loads(p.stdout.splitlines()[-1])["result"]["content"][0]["text"])
        assert body["data"]["member"]["id"] == ident and ajan_bagla.reached_after_connect(ident)
        (ph / "anahtarlar" / ident).rename(ph / "anahtarlar" / "eski")  # "Undo": next call is refused
        assert not ajan_bagla._probe(ident, 30)
    finally:
        runtime.stop(data)


def test_assignment_leaves_a_note_the_session_hook_names_and_the_rules_go_and_come_back(
    data: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tur 2a step 8: "Ata › Claude Code" writes <platform home>/kuyruk/<bag>.json (a done item leaves it); Claude Code's
    SessionStart hook names the work; the first assignment puts the Ellipix section in the work folder's AGENTS.md
    through the pack's receipt, and "Geri al" takes it back out."""
    import os
    import shutil
    import subprocess

    from yerel import ajan_bagla

    ph, work, ev = runtime.platform_home(), tmp_path / "is klasörü", tmp_path / "ev"
    work.mkdir()
    ev.mkdir()
    ph.mkdir(parents=True, exist_ok=True)
    (ph / "config.json").write_text(json.dumps({"work_folder": str(work)}), encoding="utf-8")
    monkeypatch.setenv("ELLIPIX_HOME", str(ev))  # the agent's own folders: a temporary home, never the real one
    monkeypatch.setenv(ajan_bagla.QUEUE_ENV, str(ph / "kuyruk"))
    bag = "bag_claude_a1b2c3"
    card = {"id": "wrk_1", "baslik": "Trend özeti", "durum": "hazir", "atanan": bag}
    ajan_bagla.after_work("/api/v2/kart/ata", {"kim": "ajan", "baglanti": bag}, [card])
    assert (
        json.loads((ph / "kuyruk" / f"{bag}.json").read_text(encoding="utf-8"))["isler"][0]["baslik"] == "Trend özeti"
    )
    agents_md = work / "AGENTS.md"
    assert ajan_bagla.SECTION_MARK in agents_md.read_text(encoding="utf-8")
    assert "@AGENTS.md" in (work / "CLAUDE.md").read_text(encoding="utf-8")

    node = shutil.which("node")
    assert node
    hook = DESK.parents[1] / "packages" / "deneyim" / "hooks" / "ellipix_hook.mjs"
    env = {**os.environ, "ELLIPIX_PLATFORM_HOME": str(ph), "ELLIPIX_MEMORY_DIR": str(tmp_path / "hafiza")}
    out = subprocess.run(  # noqa: S603 - our own hook
        [node, str(hook), "session"], input="{}", capture_output=True, text=True, encoding="utf-8", cwd=work, env=env,
        check=False, timeout=30,
    )  # fmt: skip
    said = json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"]
    assert '"Trend özeti"' in said and "next_action" in said

    ajan_bagla.after_work("/api/v2/kart/teslim", {}, [{**card, "durum": "kabul_bekliyor"}])  # delivered: off the list
    assert json.loads((ph / "kuyruk" / f"{bag}.json").read_text(encoding="utf-8"))["isler"] == []
    out = subprocess.run(  # noqa: S603 - our own hook
        [node, str(hook), "session"], input="{}", capture_output=True, text=True, encoding="utf-8", cwd=work, env=env,
        check=False, timeout=30,
    )  # fmt: skip
    assert "next_action now" not in out.stdout

    assert ajan_bagla.handle({"islem": "geri_al", "ajan": "claude"}, data)[0] == 200
    assert not agents_md.exists() and not (work / "CLAUDE.md").exists()  # both were new: moved to the archive


def test_a_desk_not_started_by_the_app_leaves_nothing_outside_its_folder(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from yerel import ajan_bagla

    monkeypatch.delenv(ajan_bagla.QUEUE_ENV, raising=False)
    ajan_bagla.after_work("/api/v2/kart/ata", {"kim": "ajan", "baglanti": "bag_claude_a1b2c3"}, [{"atanan": "x"}])
    assert not (runtime.platform_home() / "kuyruk").exists()


def test_private_layer_is_outside_the_data_folder_and_its_backup(data: Path) -> None:
    runtime.ensure_data(data)
    p = runtime.private_dir("proje-7", data)
    assert p == runtime.platform_home() / "gizli" / "proje-7" and p.is_dir()
    (p / "not.md").write_text("gizli not", encoding="utf-8")
    with zipfile.ZipFile(runtime.backup(data)) as z:
        assert not any("gizli" in n for n in z.namelist())
    for bad in ("../dis", "", "a/b", "x" * 65):
        with pytest.raises(ValueError):
            runtime.private_dir(bad, data)
    with pytest.raises(ValueError):  # a data folder that would hold the private layer is refused
        runtime.private_dir("proje-7", runtime.platform_home())


def test_doctor_sees_a_server_reachable_from_the_network(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """listen_loopback: a server bound to 127.0.0.1 is not reachable on the LAN address; one that answers there is
    reported. (The test never binds 0.0.0.0: that would itself raise the Windows firewall prompt.)"""
    import socket

    with socket.socket() as srv:
        srv.bind(("127.0.0.1", 0))
        srv.listen()
        port = srv.getsockname()[1]
        ip = doctor._lan_ip()
        if ip:
            assert doctor.loopback_only([port])[0]  # bound to loopback: not reachable on the LAN address
        monkeypatch.setattr(doctor, "_lan_ip", lambda: "127.0.0.1")  # pretend loopback is the LAN address
        ok, detail = doctor.loopback_only([port])
        assert not ok and str(port) in detail
    assert {c["ad"] for c in doctor.run_checks(tmp_path)} >= {"listen_loopback"}


def test_a_newcomer_with_no_work_folder_gets_the_suggested_one(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """G17 (29 Oct): with no folder picked the first agent card failed with "No work folder is set"."""
    from yerel import ajan_bagla

    ph, yeni = runtime.platform_home(), tmp_path / "Ellipix"
    ph.mkdir(parents=True, exist_ok=True)
    (ph / "config.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(ajan_bagla, "new_empty_folder", lambda: yeni)
    assert ajan_bagla._work_folder() == str(yeni) and yeni.is_dir()
    assert runtime.read_config()["work_folder"] == str(yeni)  # kept: the next card uses the same folder
    runtime.save_config(work_folder=str(tmp_path / "takili-disk-yok"))
    assert ajan_bagla._work_folder() == ""  # a chosen folder that is gone is never swapped silently


def test_a_desk_started_directly_is_known_so_connecting_never_opens_a_second_one(data: Path) -> None:
    """31 Oct, real click: "Bagla" on a desk started without `start` found no state note, so runtime.start opened a
    second desk on 7861 over the same data folder (G7, G34). Any desk notes itself when it binds its port."""
    import subprocess
    import time

    runtime.ensure_data(data, False)
    port = _bos_port()
    proc = subprocess.Popen(  # noqa: S603 - our own server
        [
            sys.executable,
            "-I",
            str(DESK / "server.py"),
            "--data",
            str(data),
            "--port",
            str(port),
            "--host",
            "127.0.0.1",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        end = time.monotonic() + 30
        while time.monotonic() < end and not runtime.ours(port, data):
            time.sleep(0.2)
        assert runtime.ours(port, data), "the desk did not come up"
        st = runtime.running(data)
        assert st and st["port"] == port  # no pid check: on Windows the venv python is a launcher with a child
        again = runtime.start(data, mcp=False)
        assert again["already"] is True and again["port"] == port
    finally:
        runtime.stop(data)  # the note's pid, the real server: terminating the launcher alone would leave it running
        proc.terminate()
        proc.wait(10)


def _slow_mcp(monkeypatch: pytest.MonkeyPatch, answers_after: float) -> tuple[list[int], list[int]]:
    """A recorded MCP server that answers after a while on a fake clock; returns (spawned, killed)."""
    clock = {"now": 0.0}
    fake = SimpleNamespace(
        monotonic=lambda: clock["now"], sleep=lambda s: clock.__setitem__("now", clock["now"] + max(s, 1))
    )
    spawned: list[int] = []
    killed: list[int] = []
    monkeypatch.setattr(runtime, "time", fake)
    monkeypatch.setattr(runtime, "_listening", lambda _p: clock["now"] >= answers_after)
    monkeypatch.setattr(runtime, "_spawn_mcp", lambda _d, _p: spawned.append(1))
    monkeypatch.setattr(runtime.os, "kill", lambda pid, _s: killed.append(pid))
    monkeypatch.setattr(runtime, "_save_state", lambda *_a: None)
    return spawned, killed


def test_a_slow_mcp_server_gets_no_second_one_beside_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """31 Oct, packaged desk: a cold server not up in 5 s got a second one on the same port; that one exited and the
    state file lost the address (the agent's bridge "gone"), or it took the next port and the first ran on for ever."""
    spawned, killed = _slow_mcp(monkeypatch, answers_after=10)
    info = {"port": 7861, "mcp_pid": 11, "mcp_port": 7798, "mcp_url": "u", "mcp_anahtar": True}
    assert runtime._ensure_mcp(tmp_path, info)["mcp_port"] == 7798
    assert not spawned and not killed


def test_a_server_that_never_answers_is_replaced_not_joined(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    spawned, killed = _slow_mcp(monkeypatch, answers_after=10_000)
    info = {"port": 7861, "mcp_pid": 11, "mcp_port": 7798, "mcp_url": "u", "mcp_anahtar": True}
    runtime._ensure_mcp(tmp_path, info)
    assert killed == [11] and spawned == [1]


def test_a_stop_waits_for_a_start_on_the_same_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """31 Oct: a stop in the middle of a start left two desks and two MCP servers; an update could not move the files."""
    monkeypatch.setattr(runtime, "sample_dir", lambda: tmp_path)  # no sample desk in this test
    bitti = threading.Event()
    with runtime._one_at_a_time(tmp_path):  # noqa: SLF001 - a start in progress
        t = threading.Thread(target=lambda: (runtime.stop(tmp_path), bitti.set()))
        t.start()
        assert not bitti.wait(1.0)
    assert bitti.wait(10.0)
    t.join()
    assert not (tmp_path / runtime.START_LOCK).exists()


def test_a_lock_left_by_a_crash_does_not_hold_the_desk(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lock = tmp_path / runtime.START_LOCK
    lock.write_text("", encoding="utf-8")
    eski = time.time() - runtime.START_LOCK_WAIT - 5
    os.utime(lock, (eski, eski))
    with runtime._one_at_a_time(tmp_path):  # noqa: SLF001
        assert lock.exists()
    assert not lock.exists()
    assert runtime.START_LOCK not in {i.filename for i in zipfile.ZipFile(runtime.backup(tmp_path)).infolist()}


def test_a_folder_we_may_not_write_does_not_hold_the_start(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """No lock file to wait for: Windows and Linux both say PermissionError, and the start waited the whole 90 s."""

    def denied(*_a: object, **_k: object) -> int:
        raise PermissionError

    monkeypatch.setattr(runtime.os, "open", denied)
    t0 = time.monotonic()
    with runtime._one_at_a_time(tmp_path):  # noqa: SLF001
        pass
    assert time.monotonic() - t0 < 10
