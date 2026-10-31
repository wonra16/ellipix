"""The rename RotaHQ -> Ellipix, round 2: every bridge that keeps a 0.3.x install working. Old backups restore, a desk of
the old name is seen in the shared folder, old keychain entries and vaults are found, old agent entries and hooks still
run, the old start-at-login entry and package layout keep working. Everything runs in temp folders."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import secrets
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[2]
REPO = DESK.parents[1]
sys.path.insert(0, str(DESK))

from hesap import backup  # noqa: E402
from pano_core import ajanlar, kasa  # noqa: E402
from rota_shared import dot_path  # noqa: E402
from yerel import esitleme, os_adapters, runtime, update  # noqa: E402


def _load(name: str, path: Path):  # type: ignore[no-untyped-def]
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- backups ---------------------------------------------------------------------------------------------------
def _as_legacy(blob: bytes) -> bytes:
    """The same backup the way 0.3.x wrote it: format name rotahq-yedek."""
    src, out = zipfile.ZipFile(io.BytesIO(blob)), io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n in src.namelist():
            raw = src.read(n)
            if n == "manifest.json":
                raw = json.dumps({**json.loads(raw), "bicim": backup.LEGACY_FORMAT}).encode("utf-8")
            z.writestr(n, raw)
    return out.getvalue()


def test_a_backup_made_before_the_rename_restores(tmp_path: Path) -> None:
    files = {"veri/projeler.json": b'[{"ad": "eski"}]'}
    old = _as_legacy(backup.build(files))
    assert json.loads(zipfile.ZipFile(io.BytesIO(old)).read("manifest.json"))["bicim"] == "rotahq-yedek"
    data = tmp_path / "veri"
    data.mkdir()
    assert backup.restore(str(data), old)["ok"]
    assert (data / "veri" / "projeler.json").read_bytes() == files["veri/projeler.json"]


@pytest.mark.skipif(not backup.crypto_available(), reason="cryptography is not installed")
def test_an_encrypted_backup_made_before_the_rename_opens_with_its_password(tmp_path: Path) -> None:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    raw, pw = _as_legacy(backup.build({"a.txt": b"gizli"})), "parola-123"
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    m = backup.LEGACY_MAGIC  # 0.3.x: ROTAHQ-SIFRELI header, also the authenticated data
    blob = m + salt + nonce + AESGCM(backup._key(pw, salt)).encrypt(nonce, raw, m)  # noqa: SLF001
    _, files = backup.read(blob, pw)
    assert files["a.txt"] == b"gizli"
    with pytest.raises(backup.BackupError):
        backup.read(blob, "wrong")


def test_daily_backups_of_both_names_rotate_together_and_are_listed(tmp_path: Path) -> None:
    data = tmp_path / "veri"
    folder = Path(backup.backup_dir(str(data)))
    folder.mkdir(parents=True)
    for d in range(1, 8):  # a week of 0.3.x backups
        (folder / f"rotahq-2026-10-0{d}.rotahq").write_bytes(backup.build({}))
    backup.auto_backup(str(data), "2026-10-27")
    left = sorted(p.name for p in folder.iterdir() if p.is_file())
    assert len(left) == backup.KEEP and "ellipix-2026-10-27.ellipix" in left
    assert "rotahq-2026-10-01.rotahq" not in left  # the oldest went aside, whatever its name
    names = {r.get("ad") or r.get("name") or json.dumps(r) for r in backup.listing(str(data))}
    assert any("rotahq-2026-10-07.rotahq" in n for n in names)


# ---- the running desk, the shared folder -----------------------------------------------------------------------
def test_a_desk_started_before_the_rename_is_seen(tmp_path: Path) -> None:
    (tmp_path / runtime.LEGACY_STATE_FILE).write_text(json.dumps({"pid": 1, "port": 7}), encoding="utf-8")
    assert runtime._state(tmp_path)["port"] == 7  # noqa: SLF001
    (tmp_path / runtime.STATE_FILE).write_text(json.dumps({"pid": 2, "port": 8}), encoding="utf-8")
    assert runtime._state(tmp_path)["port"] == 8  # noqa: SLF001 - the new note first


def test_two_computers_on_two_versions_see_each_other(tmp_path: Path) -> None:
    other = {"id": "other-pc", "ad": "Ofis"}
    beat = {**other, "ts": esitleme._now(), "zaman": "10:00"}  # noqa: SLF001
    (tmp_path / esitleme.LEGACY_HEARTBEAT).write_text(json.dumps(beat), encoding="utf-8")  # a 0.3.x desk
    me = {"id": "me", "ad": "Ev"}
    assert esitleme.other_active(tmp_path, me) == {"ad": "Ofis", "zaman": "10:00"}
    esitleme._write_beat(tmp_path, me)  # noqa: SLF001 - and it sees us under the only name it reads
    for name in (esitleme.HEARTBEAT, esitleme.LEGACY_HEARTBEAT):
        assert json.loads((tmp_path / name).read_text(encoding="utf-8"))["id"] == "me"


def test_the_folder_keeps_its_id_from_before_the_rename(tmp_path: Path) -> None:
    (tmp_path / esitleme.LEGACY_FOLDER_ID).write_text(json.dumps({"id": "0123456789abcdef"}), encoding="utf-8")
    assert esitleme.folder_id(tmp_path) == "0123456789abcdef"
    fresh = tmp_path / "yeni"
    fresh.mkdir()
    v = esitleme.folder_id(fresh)
    assert v and json.loads((fresh / esitleme.LEGACY_FOLDER_ID).read_text(encoding="utf-8"))["id"] == v


# ---- keychain, vault, dot folder -------------------------------------------------------------------------------
class _Keys:
    def __init__(self) -> None:
        self.d: dict[tuple[str, str], str] = {}

    def set_password(self, service: str, user: str, secret: str) -> None:
        self.d[(service, user)] = secret

    def get_password(self, service: str, user: str) -> str | None:
        return self.d.get((service, user))

    def delete_password(self, service: str, user: str) -> None:
        if (service, user) not in self.d:
            raise KeyError(user)
        del self.d[(service, user)]


def test_a_key_saved_before_the_rename_is_found_and_a_delete_takes_both() -> None:
    k = _Keys()
    k.set_password("rotahq", "agt_1", "sk-old")
    g = ajanlar.Gecis(k)
    assert g.get_password(ajanlar.SERVICE, "agt_1") == "sk-old"
    assert k.d[("ellipix", "agt_1")] == "sk-old"  # copied forward once
    g.delete_password(ajanlar.SERVICE, "agt_1")
    assert g.get_password(ajanlar.SERVICE, "agt_1") is None and not k.d  # never comes back from the old name
    assert g.get_password(ajanlar.SERVICE, "missing") is None


def test_a_vault_made_before_the_rename_stays_where_it_is(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ROTA_KASA_DIR", raising=False)
    monkeypatch.delenv("ELLIPIX_HOME")  # this file tests the per-user folder itself
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    now, old = (
        (tmp_path / "Ellipix-kasa", tmp_path / "RotaHQ-kasa")
        if sys.platform == "win32"
        else (tmp_path / ".ellipix-kasa", tmp_path / ".rotahq-kasa")
    )
    assert kasa.kasa_dir() == now  # a fresh computer
    old.mkdir()
    assert kasa.kasa_dir() == old
    now.mkdir()
    assert kasa.kasa_dir() == now


def test_the_old_dot_folder_is_read_where_it_is(tmp_path: Path) -> None:
    assert Path(dot_path(tmp_path, "memory")) == tmp_path / ".ellipix" / "memory"
    (tmp_path / ".rotahq" / "memory").mkdir(parents=True)
    assert Path(dot_path(tmp_path, "memory")) == tmp_path / ".rotahq" / "memory"
    (tmp_path / ".ellipix" / "memory").mkdir(parents=True)
    assert Path(dot_path(tmp_path, "memory")) == tmp_path / ".ellipix" / "memory"


# ---- what old agent entries and hooks run ----------------------------------------------------------------------
def test_old_entry_and_hook_names_run_the_new_code(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ELLIPIX_HOME")  # this file tests the per-user folder itself
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    if sys.platform == "darwin":
        monkeypatch.setattr(Path, "home", lambda: tmp_path)
    b = runtime.install_bin(REPO)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ROTA_", "ROTAHQ_", "ELLIPIX_"))}
    home, work = tmp_path / "ev", tmp_path / "proj"  # an install whose work folder is where the agent runs
    (work / "memory").mkdir(parents=True)
    (work / "memory" / "PERSON.md").write_text("- Dil: Türkçe\n", encoding="utf-8")
    home.mkdir()
    (home / "config.json").write_text(json.dumps({"work_folder": str(work)}), encoding="utf-8")
    env.update(HOME=str(tmp_path), USERPROFILE=str(tmp_path), ELLIPIX_DIR=str(work), ELLIPIX_PLATFORM_HOME=str(home))
    env["ELLIPIX_MEMORY_DIR"] = str(work / "memory")

    def node(script: str, *args: str, stdin: str = "") -> str:
        r = subprocess.run(
            ["node", str(b / script), *args], input=stdin, capture_output=True, encoding="utf-8", env=env, timeout=60
        )
        assert r.returncode == 0, r.stderr
        return r.stdout + r.stderr  # usage goes to stderr

    assert node("rotahq.mjs", "--help") == node("ellipix.mjs", "--help") and "connect" in node("rotahq.mjs", "--help")
    event = json.dumps({"cwd": str(tmp_path / "proj"), "hook_event_name": "SessionStart"})
    said = node("rotahq_hook.mjs", "session", stdin=event)
    assert "Türkçe" in said and said == node("ellipix_hook.mjs", "session", stdin=event)


# ---- start at login, package layout ----------------------------------------------------------------------------
@pytest.mark.parametrize("system", ["macos", "linux"])
def test_the_old_start_at_login_file_takes_the_new_name(tmp_path: Path, system: str) -> None:
    old = os_adapters.autostart_file(system, tmp_path, "RotaHQ")
    old.parent.mkdir(parents=True)
    old.write_text(
        os_adapters.autostart_content(["/opt/x"], system)
        .replace("Ellipix", "RotaHQ")
        .replace(os_adapters.APP_ID, os_adapters.LEGACY_APP_ID),
        encoding="utf-8",
    )
    assert os_adapters.rename_legacy_autostart(system, tmp_path)
    new = os_adapters.autostart_file(system, tmp_path)
    text = new.read_text(encoding="utf-8")
    assert not old.exists() and "/opt/x" in text and "RotaHQ" not in text and os_adapters.LEGACY_APP_ID not in text


@pytest.mark.skipif(sys.platform != "win32", reason="the Windows start-at-login file")
def test_the_app_points_the_old_start_at_login_entry_at_its_new_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("ELLIPIX_HOME")  # this file tests the per-user folder itself
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    m = _load("masaustu_kopru", REPO / "packaging" / "desktop" / "masaustu.py")
    monkeypatch.setattr(m, "open_or_explain", lambda sec: {"acik": True})
    old = os_adapters.autostart_file("windows", None, "RotaHQ")
    old.parent.mkdir(parents=True)
    old.write_text('@echo off\r\nstart "" "C:\\Programs\\RotaHQ\\RotaHQ.exe"\r\n', encoding="utf-8")
    m.choices_file().parent.mkdir(parents=True, exist_ok=True)
    m.choices_file().write_text(json.dumps({"secim": {"acilis": True}}), encoding="utf-8")
    m.main(["ac", r"C:\Programs\RotaHQ\Ellipix.exe"])
    capsys.readouterr()
    new = os_adapters.autostart_file("windows")
    assert not old.exists() and "Ellipix.exe" in new.read_text(encoding="utf-8")
    assert "RotaHQ.exe" not in new.read_text(encoding="utf-8")


def test_the_release_zip_opens_for_a_0_3_desk_and_this_one(tmp_path: Path) -> None:
    portable = _load("portable_kopru", REPO / "packaging" / "windows" / "portable.py")
    root = tmp_path / "Ellipix"
    (root / "app").mkdir(parents=True)
    for name in ("Ellipix.cmd", "RotaHQ.cmd", "surum.json"):
        (root / name).write_text("x", encoding="utf-8")
    z = portable.zip_package(root, str(tmp_path / "paket"))
    names = zipfile.ZipFile(z).namelist()
    assert "RotaHQ/RotaHQ.cmd" in names and all(n.startswith("RotaHQ/") for n in names)  # what 0.3.x opens
    # this version takes a package of either name, and a folder a 0.3.x desk updated itself into (RotaHQ.cmd only)
    fresh = tmp_path / "eski-dizilim"
    (fresh / "app").mkdir(parents=True)
    (fresh / "RotaHQ.cmd").write_text("x", encoding="utf-8")
    assert update.layout_ok(tmp_path / "kurulu", fresh) and update._launcher(fresh)  # noqa: SLF001
    (fresh / "RotaHQ.cmd").unlink()
    assert not update.layout_ok(tmp_path / "kurulu", fresh)


@pytest.mark.parametrize(
    "script",
    ["packages/connect/bin/ellipix.mjs", "packages/deneyim/hooks/ellipix_hook.mjs", "packages/deneyim/install.mjs"],
)
def test_old_setting_names_still_count_in_the_node_side(script: str) -> None:
    code = f"await import({json.dumps((REPO / script).as_uri())}); console.log(process.env.ELLIPIX_LANG + '|' + process.env.ELLIPIX_HOME)"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ROTAHQ_", "ELLIPIX_"))}
    env.update(ROTAHQ_LANG="en", ROTAHQ_HOME="/old", ELLIPIX_HOME="/new")
    r = subprocess.run(
        ["node", "--input-type=module", "-e", code], input="", capture_output=True, text=True, env=env, timeout=60
    )
    assert r.stdout.strip() == "en|/new", r.stderr  # the old name alone counts; the new one wins
