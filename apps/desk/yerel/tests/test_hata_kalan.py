"""Hat G (hata avi kalanlari): backup and restore from the command line (Y5), the person stays signed in across an
update's restart (restart, guncelleme 401), and an unreachable update server is never "up to date"."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
from pathlib import Path
from typing import Any

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

import cli  # noqa: E402
from yerel import runtime, update  # noqa: E402


def _workspace(data: Path) -> None:
    (data / "veri").mkdir(parents=True)
    (data / "veri" / "projeler.json").write_text('[{"id": "p-1", "ad": "Kafe"}]', encoding="utf-8")
    (data / "notlar.md").write_text("ilk not", encoding="utf-8")
    (data / "KOPYA.json").write_text('{"kind": "yerel"}', encoding="utf-8")


def test_backup_then_break_then_restore_brings_the_data_back(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    data = tmp_path / "veri-klasoru"
    _workspace(data)
    assert cli.main(["--data", str(data), "yedek"]) == 0
    made = Path(capsys.readouterr().out.splitlines()[0])
    assert made.parent == data / "yedekler" and made.suffix == ".ellipix" and made.stat().st_size > 0

    # break it: one file changed, one gone, one stranger added
    (data / "veri" / "projeler.json").write_text("BOZUK", encoding="utf-8")
    (data / "notlar.md").unlink()
    (data / "yabanci.txt").write_text("x", encoding="utf-8")

    assert cli.main(["--data", str(data), "geri-yukle", str(made)]) == 0
    res = json.loads(capsys.readouterr().out)
    assert json.loads((data / "veri" / "projeler.json").read_text(encoding="utf-8"))[0]["ad"] == "Kafe"
    assert (data / "notlar.md").read_text(encoding="utf-8") == "ilk not"
    assert not (data / "yabanci.txt").exists()
    assert made.is_file()  # the backup itself stays where it was
    aside = Path(res["onceki"])  # nothing deleted: the broken state was moved aside
    assert (aside / "yabanci.txt").is_file() and (aside / "veri" / "projeler.json").read_text() == "BOZUK"


def test_restore_waits_for_the_desk_to_close_and_a_broken_file_changes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    data = tmp_path / "veri-klasoru"
    _workspace(data)
    assert cli.main(["--data", str(data), "backup"]) == 0
    made = capsys.readouterr().out.splitlines()[0]
    monkeypatch.setattr(runtime, "running", lambda d: {"port": 8199})
    assert cli.main(["--data", str(data), "restore", made]) == 1
    assert "ellipix stop" in capsys.readouterr().out
    monkeypatch.setattr(runtime, "running", lambda d: None)
    bad = tmp_path / "bozuk.ellipix"
    bad.write_bytes(b"not a backup")
    assert cli.main(["--data", str(data), "geri-yukle", str(bad)]) == 1
    assert (data / "notlar.md").read_text(encoding="utf-8") == "ilk not"  # untouched


def test_the_desk_an_update_restarts_keeps_the_persons_cookie_key(tmp_path: Path) -> None:
    key = "k" * 43
    code = (
        "import os, sys; sys.path.insert(0, sys.argv[1]); import server; "
        "print(server.SECRET == sys.argv[2], 'ROTA_INSAN_SIRRI' in os.environ)"
    )
    env = {**os.environ, runtime.HUMAN_KEY_ENV: key}
    out = subprocess.run(
        [sys.executable, "-c", code, str(DESK), key], env=env, capture_output=True, text=True, timeout=60, check=True
    )
    assert out.stdout.split() == ["True", "False"]  # same key, and gone from the environment its children get
    env[runtime.HUMAN_KEY_ENV] = "short"
    out = subprocess.run(
        [sys.executable, "-c", code, str(DESK), "short"],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    assert out.stdout.split() == ["False", "False"]  # a weak key is never taken


def test_the_updater_carries_the_key_and_the_mcp_server_never_sees_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[dict[str, Any]] = []

    class Proc:
        pid = 1

        def __init__(self, *a: Any, **kw: Any) -> None:
            seen.append(kw.get("env") or {})

    monkeypatch.setattr(update.subprocess, "Popen", Proc)
    monkeypatch.setattr(update.shutil, "copytree", lambda *a, **k: None)
    monkeypatch.setattr(update, "work_home", lambda: tmp_path / "is")
    update.launch(tmp_path, tmp_path / "veri", "https://example.com/surum.json", human_key="k" * 43)
    assert seen[-1][runtime.HUMAN_KEY_ENV] == "k" * 43

    monkeypatch.setattr(runtime.subprocess, "Popen", Proc)
    monkeypatch.setattr(runtime.importlib.util, "find_spec", lambda n: object())
    monkeypatch.setenv(runtime.HUMAN_KEY_ENV, "k" * 43)
    monkeypatch.setattr(runtime, "platform_home", lambda: tmp_path / "ev")
    (tmp_path / "veri").mkdir()
    runtime._spawn_mcp(tmp_path / "veri", 8199)
    assert runtime.HUMAN_KEY_ENV not in seen[-1]


class _Proc:
    def __init__(self, pid: int) -> None:
        self.pid = pid


def _dead_pid() -> int:
    p = subprocess.Popen([sys.executable, "-c", ""])  # noqa: S603 - a process that has ended
    p.wait()
    return p.pid


def test_a_second_update_click_while_one_runs_is_refused_and_moves_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Audit Tur 12: a second click while the first copied the updater moved the calistirici folder under it.
    One start at a time in the desk; while the detached updater works (its pid alive) a click is refused too."""
    import threading  # noqa: PLC0415

    gate, copies = threading.Event(), []
    monkeypatch.setattr(update, "work_home", lambda: tmp_path / "is")
    monkeypatch.setattr(update.subprocess, "Popen", lambda *a, **k: _Proc(os.getpid()))  # the updater: alive

    def slow(src: Any, dst: Any, **k: Any) -> None:
        copies.append(dst)
        assert gate.wait(10)

    monkeypatch.setattr(update.shutil, "copytree", slow)
    first = update.start(tmp_path, tmp_path / "veri", "https://example.com/surum.json")
    with pytest.raises(update.Busy):  # same desk, copy in flight
        update.start(tmp_path, tmp_path / "veri", "https://example.com/surum.json")
    gate.set()
    first.join(10)
    assert len(copies) == 2 and update.running()  # python + app copied once; the updater now works
    for asama in ("yedek", "indiriliyor", "degistiriliyor", "geri_donuluyor"):
        update._status(asama=asama, pid=os.getpid())
        with pytest.raises(update.Busy):
            update.start(tmp_path, tmp_path / "veri", "https://example.com/surum.json")
    assert len(copies) == 2 and not list((tmp_path / "is").glob("calistirici-*"))  # the updater folder never moved


def test_a_stage_whose_process_is_gone_reads_as_an_error_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Audit Tur 12: the desk closed mid-copy left "basliyor" and the page said "starting" for minutes."""
    monkeypatch.setattr(update, "work_home", lambda: tmp_path / "is")
    update._status(asama="basliyor", pid=_dead_pid())
    st = update.status()
    assert st["asama"] == "hata" and "basliyor" in st["hata"] and not update.running()
    assert json.loads((tmp_path / "is" / "durum.json").read_text(encoding="utf-8"))["asama"] == "hata"
    update._status(asama="indiriliyor", pid=os.getpid())  # a live updater keeps its stage
    assert update.status()["asama"] == "indiriliyor"


def test_the_update_click_answers_before_the_slow_copy_and_a_failed_copy_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """CI 40300800210: copying the package's python inside the request outlasted the click on a busy Windows runner.
    The click now answers at once ("basliyor"); the copy runs beside it, and a copy that fails is the update's error."""
    import threading  # noqa: PLC0415

    gate, started = threading.Event(), []
    monkeypatch.setattr(update, "work_home", lambda: tmp_path / "is")
    dead = _dead_pid()
    monkeypatch.setattr(update.subprocess, "Popen", lambda *a, **k: started.append(a) or _Proc(dead))

    def slow(*a: Any, **k: Any) -> None:
        assert gate.wait(10)

    monkeypatch.setattr(update.shutil, "copytree", slow)
    t = update.start(tmp_path, tmp_path / "veri", "https://example.com/surum.json")
    status = tmp_path / "is" / "durum.json"
    assert t.is_alive() and json.loads(status.read_text(encoding="utf-8"))["asama"] == "basliyor" and not started
    gate.set()
    t.join(10)
    assert started

    def broken(*a: Any, **k: Any) -> None:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(update.shutil, "copytree", broken)
    update.start(tmp_path, tmp_path / "veri", "https://example.com/surum.json").join(10)
    assert json.loads(status.read_text(encoding="utf-8"))["asama"] == "hata"


def test_an_unreachable_update_server_is_an_error_not_up_to_date(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(update, "current", lambda: {"surum": "0.2.0", "paket": True})
    monkeypatch.setattr(update, "manifest_url", lambda: "https://example.com/surum.json")
    monkeypatch.setattr(update.time, "sleep", lambda s: None)

    def down(url: str, limit: int) -> bytes:
        raise urllib.error.URLError("offline")

    monkeypatch.setattr(update, "_get", down)
    out = update.check()
    assert out["hata"] and out["yeni"] is None
    text = (DESK / "web" / "sade.js").read_text(encoding="utf-8")
    assert "Güncelleme kontrol edilemedi, sonra tekrar denenecek." in text
    assert "Could not check for updates; it will try again later." in text


def test_the_own_install_takes_its_daily_backup_and_it_restores(tmp_path: Path) -> None:
    import threading

    import server
    from hesap import backup

    data = tmp_path / "veri-klasoru"
    _workspace(data)
    stop = threading.Event()
    stop.set()  # one round, then return
    server.daily_backups(str(data), stop)
    made = list((data / "yedekler").glob("ellipix-*.ellipix"))
    assert len(made) == 1
    (data / "notlar.md").write_text("BOZUK", encoding="utf-8")
    with made[0].open("rb") as f:
        backup.restore(str(data), f)
    assert (data / "notlar.md").read_text(encoding="utf-8") == "ilk not"
