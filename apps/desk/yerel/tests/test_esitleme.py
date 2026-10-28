"""#338: the data folder in OneDrive / Google Drive / Dropbox / iCloud, the same folder open on two computers, the sync
app's conflict copies, and writes that survive a sync app holding the file. Temp folders and fake env vars only."""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

import store  # noqa: E402
from yerel import doctor, esitleme  # noqa: E402

HOME = {"id": "ev0000000000000a", "ad": "EV-PC"}
OFFICE = {"id": "ofis00000000000b", "ad": "OFIS-LAPTOP"}


@pytest.fixture(autouse=True)
def no_real_onedrive(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer"):
        monkeypatch.delenv(name, raising=False)


def _workspace(data: Path) -> Path:
    (data / "veri").mkdir(parents=True)
    (data / "KOPYA.json").write_text('{"kind": "yerel"}', encoding="utf-8")
    (data / "veri" / "isler.json").write_text('[{"id": "i1", "baslik": "Evde yazdim"}]', encoding="utf-8")
    return data


# ---------------------------------------------------------------- 1. synced folder
@pytest.mark.parametrize(
    ("parts", "want"),
    [
        (("OneDrive", "Belgeler", "Ellipix"), "onedrive"),
        (("OneDrive - Acme A.S.", "Ellipix"), "onedrive"),
        (("Library", "CloudStorage", "OneDrive-Personal", "Ellipix"), "onedrive"),
        (("Google Drive", "Ellipix"), "google_drive"),
        (("My Drive", "Ellipix"), "google_drive"),
        (("Drive'ım", "Ellipix"), "google_drive"),
        (("Library", "CloudStorage", "GoogleDrive-ali@example.com", "My Drive", "Ellipix"), "google_drive"),
        (("Dropbox", "Ellipix"), "dropbox"),
        (("Dropbox (Acme)", "Ellipix"), "dropbox"),
        (("iCloudDrive", "Ellipix"), "icloud"),
        (("Library", "Mobile Documents", "com~apple~CloudDocs", "Ellipix"), "icloud"),
        (("Belgeler", "Ellipix"), None),
        (("OneDriveYedek-degil", "Ellipix"), None),
    ],
)
def test_the_sync_app_is_recognised_by_its_folder(tmp_path: Path, parts: tuple[str, ...], want: str | None) -> None:
    assert esitleme.provider(tmp_path.joinpath(*parts)) == want


def test_onedrive_by_its_environment_variable_even_with_a_renamed_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "Bulut" / "Isim"  # a business OneDrive folder the company named freely
    monkeypatch.setenv("OneDriveCommercial", str(root))
    assert esitleme.provider(root / "Ellipix") == "onedrive"
    assert esitleme.provider(tmp_path / "Bulut" / "Baska") is None


# ---------------------------------------------------------------- 2. two computers
def test_second_computer_starts_read_only_and_writes_nothing(tmp_path: Path) -> None:
    data = _workspace(tmp_path / "OneDrive" / "Ellipix")
    home = esitleme.Guard(data, HOME).start(beat=False)
    assert home.read_only is False and esitleme.read_beat(data)["id"] == HOME["id"]

    office = esitleme.Guard(data, OFFICE).start(beat=False)
    assert office.read_only is True and office.other == {"ad": "EV-PC", "zaman": esitleme.read_beat(data)["zaman"]}
    st = store.FileStore(str(data / "veri"))
    st.blocked = lambda: office.read_only
    before = (data / "veri" / "isler.json").read_bytes()
    with pytest.raises(store.ReadOnly):
        st.yaz("isler", [], None)
    with pytest.raises(store.ReadOnly):
        st.olay({"ne": "x"})
    assert (data / "veri" / "isler.json").read_bytes() == before
    assert esitleme.read_beat(data)["id"] == HOME["id"]  # the read-only computer did not touch the heartbeat


def test_take_over_then_the_first_computer_turns_read_only_on_its_next_beat(tmp_path: Path) -> None:
    data = _workspace(tmp_path / "Dropbox" / "Ellipix")
    home = esitleme.Guard(data, HOME).start(beat=False)
    office = esitleme.Guard(data, OFFICE).start(beat=False)
    office.take_over()
    assert office.read_only is False and esitleme.read_beat(data)["id"] == OFFICE["id"]
    home.tick()
    assert home.read_only is True and home.other["ad"] == "OFIS-LAPTOP"
    office.tick()  # still the office's: it renews, stays writable
    assert office.read_only is False and esitleme.read_beat(data)["id"] == OFFICE["id"]


def test_an_old_heartbeat_or_a_clean_exit_is_not_a_second_computer(tmp_path: Path) -> None:
    data = _workspace(tmp_path / "Ellipix")
    home = esitleme.Guard(data, HOME).start(beat=False)
    home.release()  # closed cleanly
    assert esitleme.Guard(data, OFFICE).start(beat=False).read_only is False
    beat = json.loads((data / esitleme.HEARTBEAT).read_text(encoding="utf-8"))
    beat.update(id=HOME["id"], ts=time.time() - esitleme.FRESH - 5)  # the home computer crashed long ago
    (data / esitleme.HEARTBEAT).write_text(json.dumps(beat), encoding="utf-8")
    assert esitleme.Guard(data, OFFICE).start(beat=False).read_only is False


def test_the_desk_refuses_writes_and_continue_here_lets_them_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import server  # noqa: PLC0415

    data = _workspace(tmp_path / "OneDrive" / "Ellipix")
    esitleme.Guard(data, HOME).start(beat=False)  # the home computer has it open
    monkeypatch.setattr(esitleme, "machine", lambda **_: OFFICE)
    monkeypatch.setattr(server, "GUARD", None)
    server.configure(str(data), 0)
    server.start_guard()
    server.GUARD._stop.set()  # no background beat in the test
    assert server.GUARD.read_only is True
    with pytest.raises(store.ReadOnly):
        server.STORE.yaz("isler", [], None)
    with pytest.raises(store.ReadOnly):
        server.write_json(str(data / "kisi.json"), {})
    code, st = esitleme.handle({"islem": "durum"}, server.GUARD, server.STORE, server.LOCK, data, data / "veri")
    assert code == 200 and st["salt_okunur"] and st["diger"]["ad"] == "EV-PC" and st["saglayici"] == "onedrive"
    rows = {r["kod"]: r for r in server.sync_rows()}
    assert rows["iki_bilgisayar"]["durum"] == "uyari" and rows["esitleme"]["durum"] == "bilgi"
    code, st = esitleme.handle({"islem": "devral"}, server.GUARD, server.STORE, server.LOCK, data, data / "veri")
    assert st["salt_okunur"] is False and esitleme.read_beat(data)["id"] == OFFICE["id"]
    server.STORE.yaz("isler", [{"id": "i2"}], None)
    assert json.loads((data / "veri" / "isler.json").read_text(encoding="utf-8")) == [{"id": "i2"}]


def test_a_read_only_second_computer_takes_no_daily_backup_into_the_shared_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Audit K4: STORE.blocked stops the store; the hourly backup thread writes yedekler/ itself, so it checks too."""
    import threading  # noqa: PLC0415

    import server  # noqa: PLC0415

    data = _workspace(tmp_path / "OneDrive" / "Ellipix")
    (data / "veri" / "projeler.json").write_text("[]", encoding="utf-8")
    esitleme.Guard(data, HOME).start(beat=False)
    monkeypatch.setattr(esitleme, "machine", lambda **_: OFFICE)
    monkeypatch.setattr(server, "GUARD", None)
    server.configure(str(data), 0)
    server.start_guard()
    server.GUARD._stop.set()
    assert server.GUARD.read_only is True
    once = threading.Event()
    once.set()  # one round, then return
    server.daily_backups(str(data), once)
    assert not list((data / "yedekler").glob("*"))  # nothing written while read-only
    esitleme.handle({"islem": "devral"}, server.GUARD, server.STORE, server.LOCK, data, data / "veri")
    server.daily_backups(str(data), once)
    assert len(list((data / "yedekler").glob("ellipix-*.ellipix"))) == 1  # continue here: the backup comes back


# ---------------------------------------------------------------- 3. conflict copies
COPIES = [
    "isler-OFIS-LAPTOP.json",  # OneDrive
    "isler (1).json",  # Google Drive
    "isler (Ali's conflicted copy 2026-10-25).json",  # Dropbox
    "isler 2.json",  # iCloud
]


def test_conflict_copies_are_found_with_both_times_and_nothing_else(tmp_path: Path) -> None:
    data = _workspace(tmp_path / "Ellipix")
    veri = data / "veri"
    for name in COPIES:
        (veri / name).write_text('[{"id": "i1", "baslik": "Ofiste yazdim"}]', encoding="utf-8")
    (veri / "yalniz-kopya (1).json").write_text("[]", encoding="utf-8")  # no main file next to it: not ours
    (veri / "projeler.json").write_text("[]", encoding="utf-8")
    found = esitleme.conflicts(veri)
    assert sorted(c["kopya"] for c in found) == sorted(COPIES)
    assert all(c["ad"] == "isler" and c["bizim_zaman"] and c["kopya_zaman"] for c in found)


@pytest.mark.parametrize("winner", ["bizim", "kopya"])
def test_the_person_picks_and_the_loser_is_archived_never_deleted(tmp_path: Path, winner: str) -> None:
    data = _workspace(tmp_path / "Ellipix")
    veri = data / "veri"
    copy = veri / "isler-OFIS-LAPTOP.json"
    copy.write_text('[{"id": "i1", "baslik": "Ofiste yazdim"}]', encoding="utf-8")
    st = store.FileStore(str(veri))
    out = esitleme.resolve(data, veri, st, "isler", copy.name, winner)
    kept = json.loads((veri / "isler.json").read_text(encoding="utf-8"))[0]["baslik"]
    arsiv = Path(out["arsiv"])
    assert arsiv.parent == data / "arsiv" / "esitleme" and not copy.exists()
    assert (arsiv / copy.name).is_file()  # the copy file itself is never deleted
    if winner == "bizim":
        assert kept == "Evde yazdim"
    else:
        assert kept == "Ofiste yazdim"
        assert "Evde yazdim" in (arsiv / "isler.json").read_text(encoding="utf-8")  # ours, as it was
        assert st.gecmis("isler")  # and in the history (undo)
    assert esitleme.conflicts(veri) == []


def test_a_broken_copy_changes_nothing(tmp_path: Path) -> None:
    data = _workspace(tmp_path / "Ellipix")
    veri = data / "veri"
    (veri / "isler (1).json").write_text("{yarim", encoding="utf-8")
    with pytest.raises(ValueError):
        esitleme.resolve(data, veri, store.FileStore(str(veri)), "isler", "isler (1).json", "kopya")
    assert (veri / "isler (1).json").is_file()
    assert "Evde yazdim" in (veri / "isler.json").read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        esitleme.resolve(data, veri, store.FileStore(str(veri)), "isler", "yok.json", "bizim")


# ---------------------------------------------------------------- 4. writes while a sync app holds the file
def test_a_held_file_is_retried_and_written_whole(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = tmp_path / "isler.json"
    target.write_text('["eski"]', encoding="utf-8")
    real, calls = os.replace, []

    def held_twice(src: str, dst: str) -> None:  # Windows: sharing violation while OneDrive uploads
        calls.append(dst)
        if len(calls) <= 2:
            raise PermissionError(32, "The process cannot access the file")
        real(src, dst)

    from rota_shared import json_io  # noqa: PLC0415

    monkeypatch.setattr(json_io, "RETRY", True)  # the Windows behaviour, on every runner (Linux never refuses a swap)
    monkeypatch.setattr(store.os, "replace", held_twice)
    monkeypatch.setattr(store.time, "sleep", lambda s: None)
    store.atomic_write(str(target), ["yeni"])
    assert json.loads(target.read_text(encoding="utf-8")) == ["yeni"] and len(calls) == 3
    assert [p.name for p in tmp_path.iterdir()] == ["isler.json"]  # no temp file left behind


def test_a_file_held_for_good_keeps_the_old_content_untruncated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "isler.json"
    target.write_text('["eski"]', encoding="utf-8")

    def always_held(src: str, dst: str) -> None:
        raise PermissionError(32, "The process cannot access the file")

    monkeypatch.setattr(store.os, "replace", always_held)
    monkeypatch.setattr(store.time, "sleep", lambda s: None)
    with pytest.raises(PermissionError):
        store.FileStore(str(tmp_path)).yaz("isler", ["yeni"])
    assert target.read_text(encoding="utf-8") == '["eski"]'
    assert not [p for p in tmp_path.iterdir() if p.suffix == ".tmp"]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows file sharing: another handle blocks a replace")
def test_a_real_open_handle_on_windows_is_waited_out(tmp_path: Path) -> None:
    import threading  # noqa: PLC0415

    target = tmp_path / "isler.json"
    target.write_text('["eski"]', encoding="utf-8")
    handle = open(target, encoding="utf-8")  # noqa: SIM115 - held like a sync client holds it
    threading.Timer(0.5, handle.close).start()
    store.atomic_write(str(target), ["yeni"])
    assert json.loads(target.read_text(encoding="utf-8")) == ["yeni"]


# ---------------------------------------------------------------- 5. the doctor
def test_the_doctor_reports_synced_folder_second_computer_and_copies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = _workspace(tmp_path / "Google Drive" / "Ellipix")
    esitleme.Guard(data, HOME).start(beat=False)
    monkeypatch.setattr(esitleme, "machine", lambda **_: OFFICE)
    (data / "veri" / "isler (1).json").write_text("[]", encoding="utf-8")
    checks = {c["ad"]: c for c in doctor.run_checks(data)}
    assert checks["synced_folder"] == {"ad": "synced_folder", "ok": True, "detay": "google_drive"}
    assert checks["second_computer"]["ok"] is False and "EV-PC" in checks["second_computer"]["detay"]
    assert checks["conflict_copies"]["ok"] is False and "isler (1).json" in checks["conflict_copies"]["detay"]
