"""The rename RotaHQ -> Ellipix (ELLIPIX-GECIS layer B): the per-user folder moves once, the old one stays as a backup,
never while a desk of the old folder runs; launchers written before the move follow it; old setting names still work.
Everything runs in temp folders (LOCALAPPDATA / XDG_DATA_HOME of the test)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

from yerel import os_adapters, runtime  # noqa: E402

pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="macOS keeps the folder under the real home")
REPO = DESK.parents[1]


@pytest.fixture
def ev(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.delenv("ELLIPIX_HOME")  # this file tests the per-user folder itself
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    return tmp_path


def _old_install(old: Path) -> None:
    """An install from before the rename: config pointing at its own data folder, a workspace, a connection key."""
    (old / "veri" / "hafiza").mkdir(parents=True)
    (old / "veri" / "KOPYA.json").write_text('{"kind": "yerel"}', encoding="utf-8")
    (old / "veri" / "hafiza" / "kart.md").write_text("Ayşe, kısa cevap sever.", encoding="utf-8")
    (old / "anahtarlar").mkdir()
    (old / "anahtarlar" / "bag_claude_abcdef").write_text("k" * 43, encoding="utf-8")
    cfg = {"data_dir": str(old / "veri"), "work_folder": "C:/is"}
    (old / "config.json").write_text(json.dumps(cfg), encoding="utf-8")


def test_a_sandboxed_desk_never_reaches_the_real_folders(ev: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A test desk with ELLIPIX_HOME wrote its address, keys and launcher into the person's real folders: the agents
    connected there then reached the test desk (31 Eki)."""
    from hesap import cloud_link  # noqa: PLC0415
    from pano_core import kasa  # noqa: PLC0415

    real = runtime.platform_home()
    (real / "veri").mkdir(parents=True)
    old = runtime.legacy_home()
    old.mkdir()
    (old / runtime.MOVED_FILE).write_text("{}", encoding="utf-8")
    sand = ev / "kum"
    monkeypatch.setenv("ELLIPIX_HOME", str(sand))
    monkeypatch.delenv("ROTA_CONFIG_DIR", raising=False)
    monkeypatch.delenv("ROTA_KASA_DIR", raising=False)

    for p in (runtime.platform_home(), *runtime._homes(), Path(cloud_link.config_dir()), kasa.kasa_dir()):
        assert p.is_relative_to(sand), p
    assert runtime.move_home() != "tasindi" and not (real / runtime.MOVED_FILE).exists()


def test_old_folder_moves_once_and_stays_as_backup(ev: Path) -> None:
    old, new = runtime.legacy_home(), ev / ("Ellipix" if sys.platform == "win32" else "ellipix")
    _old_install(old)
    assert runtime.platform_home() == old  # before the move the desk keeps the old folder (never an empty new one)

    assert runtime.move_home() == "tasindi"
    assert runtime.platform_home() == new
    assert (new / "veri" / "hafiza" / "kart.md").read_text(encoding="utf-8") == "Ayşe, kısa cevap sever."
    assert (new / "anahtarlar" / "bag_claude_abcdef").is_file()
    cfg = json.loads((new / "config.json").read_text(encoding="utf-8"))
    assert Path(cfg["data_dir"]) == new / "veri" and cfg["work_folder"] == "C:/is"  # the data folder moved with it
    assert cfg["baslangic_sor"] is True  # Tur 22 fix 8: the copied work waits for the person's choice (hesap/temiz.py)
    assert runtime.data_dir() == new / "veri"
    # the old folder is untouched, plus the note saying where everything went
    assert (old / "veri" / "hafiza" / "kart.md").is_file() and (old / "anahtarlar" / "bag_claude_abcdef").is_file()
    assert json.loads((old / "config.json").read_text(encoding="utf-8"))["data_dir"] == str(old / "veri")
    assert json.loads((old / runtime.MOVED_FILE).read_text(encoding="utf-8"))["nereye"] == str(new)

    # second start: nothing happens, even after the new folder changed
    (new / "veri" / "yeni.txt").write_text("x", encoding="utf-8")
    assert runtime.move_home() == ""
    assert (new / "veri" / "yeni.txt").is_file() and not (old / "veri" / "yeni.txt").exists()


def test_running_desk_of_the_old_folder_is_never_moved(ev: Path) -> None:
    old = runtime.legacy_home()
    _old_install(old)
    (old / "veri" / runtime.STATE_FILE).write_text(json.dumps({"pid": os.getpid(), "port": 1}), encoding="utf-8")
    assert runtime.move_home() == "calisiyor"
    assert runtime.platform_home() == old and not (old / runtime.MOVED_FILE).exists()
    assert not any(p.name.lower().startswith("ellipix") for p in ev.iterdir())  # not even a half copy
    # the desk closed (its pid is gone): the next start moves
    (old / "veri" / runtime.STATE_FILE).write_text(json.dumps({"pid": 999_999_999, "port": 1}), encoding="utf-8")
    assert runtime.move_home() == "tasindi"


def test_fresh_computer_uses_the_new_name(ev: Path) -> None:
    assert runtime.move_home() == ""
    assert runtime.platform_home().name.lower() == "ellipix"
    assert not runtime.legacy_home().exists()


def test_old_launcher_follows_the_move(ev: Path) -> None:
    """An agent entry written before the rename runs the launcher with --home <old folder>; it reads the new one."""
    old = runtime.legacy_home()
    _old_install(old)
    runtime.move_home()
    runtime.install_bin(REPO)  # the old entries run the launcher from the old bin/: it gets the current one
    for name in ("ellipix.mjs", "rotahq.mjs"):  # rotahq.mjs: the name old entries run, a bridge to ellipix.mjs
        assert (old / "bin" / name).read_bytes() == (runtime.platform_home() / "bin" / name).read_bytes()
    script = REPO / "packages" / "connect" / "bin" / "ellipix.mjs"
    code = f"import({json.dumps(script.as_uri())}).then(m => console.log(m.movedHome(process.argv[1]) + '|' + m.platformHome()))"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ROTA_", "ROTAHQ_", "ELLIPIX_"))}
    out = subprocess.run(
        ["node", "-e", code, str(old)], capture_output=True, text=True, env=env, check=True, timeout=60
    )
    moved, home = out.stdout.strip().split("|")
    assert Path(moved) == runtime.platform_home() and Path(home) == runtime.platform_home()


def test_autostart_file_takes_the_new_name(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APPDATA", raising=False)
    old = os_adapters.autostart_file("windows", tmp_path, "RotaHQ")
    old.parent.mkdir(parents=True)
    old.write_text("@echo off\r\n", encoding="utf-8")
    assert os_adapters.rename_legacy_autostart("windows", tmp_path)
    assert not old.exists() and os_adapters.autostart_file("windows", tmp_path).name == "Ellipix.cmd"
    old.write_text("@echo off\r\n", encoding="utf-8")  # turning it off removes the old-name file as well
    os_adapters.set_autostart(False, ["x"], "windows", tmp_path)
    assert not old.exists() and not os_adapters.autostart_file("windows", tmp_path).exists()


def test_new_setting_names_come_first(monkeypatch: pytest.MonkeyPatch) -> None:
    code = "import os, rota_shared; print(os.environ.get('ELLIPIX_LANG'))"
    env = {**os.environ, "ELLIPIX_LANG": "tr", "ROTAHQ_LANG": "en"}
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True, timeout=60)
    assert out.stdout.strip() == "tr"
    env.pop("ELLIPIX_LANG")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True, timeout=60)
    assert out.stdout.strip() == "en"  # the old name alone still works


def test_old_work_moves_beside_a_program_the_installer_laid_first(ev: Path) -> None:
    """Audit 28 Eki: the Windows installer creates the new per-user folder with the program in it before the first
    start, so a folder that only holds the program is not a home yet; the old work still comes over."""
    old, new = runtime.legacy_home(), ev / ("Ellipix" if sys.platform == "win32" else "ellipix")
    _old_install(old)
    (old / "uninstall.exe").write_text("old", encoding="utf-8")
    new.mkdir()
    (new / "Ellipix.exe").write_text("program", encoding="utf-8")
    (new / "uninstall.exe").write_text("new", encoding="utf-8")
    assert runtime.platform_home() == old
    assert runtime.move_home() == "tasindi"
    assert runtime.platform_home() == new and runtime.data_dir() == new / "veri"
    assert (new / "veri" / "hafiza" / "kart.md").is_file() and (new / "anahtarlar" / "bag_claude_abcdef").is_file()
    assert (new / "uninstall.exe").read_text(encoding="utf-8") == "new"  # never over the new program's files
    assert (new / "Ellipix.exe").read_text(encoding="utf-8") == "program"
    assert (old / "veri" / "hafiza" / "kart.md").is_file() and (old / runtime.MOVED_FILE).is_file()
    assert not new.with_name(new.name + ".tasiniyor").exists()
