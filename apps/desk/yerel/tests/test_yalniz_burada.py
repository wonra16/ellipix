"""#441 (ADR 0004): a data folder in OneDrive. By default every project, sensitive included, is in the folder and
syncs. Ellipix's own per-machine secrets never are. The optional "keep on this computer only" switch takes one project's
content out of the folder (lossless, archived, never deleted). Temp folders and a fake OneDrive root only."""

from __future__ import annotations

import base64
import gzip
import hashlib
import io
import json
import shutil
import sys
import threading
import time
import zipfile
from pathlib import Path
from typing import Any

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

from yerel import esitleme, yalniz_burada  # noqa: E402

CANARY = "KANARYA-7c1e-hasta-notu"
PID = "p-gizli-is"


def _texts(root: Path) -> dict[str, bytes]:
    """Every file under the synced root, opened up: gzip and zip (backups) are read inside, so nothing hides."""
    out: dict[str, bytes] = {}
    for f in root.rglob("*"):
        if not f.is_file():
            continue
        raw = f.read_bytes()
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        if raw[:2] == b"PK":
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                raw = b"".join(z.read(n) for n in z.namelist())
        out[str(f.relative_to(root))] = raw
    return out


def _has(root: Path, text: str) -> list[str]:
    return sorted(k for k, v in _texts(root).items() if text.encode("utf-8") in v)


@pytest.fixture
def desk(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:
    """The person's own desk on a data folder inside a fake OneDrive, with a sensitive project full of content."""
    import server  # noqa: PLC0415

    onedrive = tmp_path / "OneDrive"
    for name in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("OneDrive", str(onedrive))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "appdata"))  # never the person's real Ellipix folder
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "appdata"))
    data = onedrive / "Ellipix"
    (data / "veri" / "ekler").mkdir(parents=True)
    (data / "KOPYA.json").write_text('{"kind": "yerel"}', encoding="utf-8")
    (data / "veri" / "ekler" / "tarama.png").write_bytes(b"\x89PNG " + CANARY.encode())
    (data / "projeler" / "gizli-is").mkdir(parents=True)
    (data / "projeler" / "gizli-is" / "PROJE.md").write_text(f"# {CANARY}\n", encoding="utf-8")
    monkeypatch.setattr(server, "GUARD", None)
    monkeypatch.setattr(server, "KEYS_DIR", None)
    server.configure(str(data), 0)
    st = server.STORE
    assert isinstance(st, yalniz_burada.YerelStore)
    st.bekleme = 0.05  # a held file is tried again quickly here (30 s on a desk)
    st.yaz("projeler", [
        {"id": "p-acik", "ad": "Kafe lansmani", "durum": "aktif"},
        {"id": PID, "ad": f"Hasta takibi {CANARY}", "durum": "aktif", "hassas": True,
         "notlar": [{"metin": f"ilk not {CANARY}", "ekler": ["tarama.png"]}]},
    ], None)  # fmt: skip
    st.yaz("projeler", st.oku("projeler")[0], None)  # a second write: a kept version of the first (.gecmis)
    st.yaz(
        "kart_isler",
        [{"id": "k1", "proje": PID, "baslik": f"kart {CANARY}"}, {"id": "k2", "proje": "p-acik", "baslik": "Reels"}],
        None,
    )
    st.yaz("onaylar_v2", [{"id": "o1", "proje": PID, "baslik": f"onay {CANARY}"}], None)
    st.olay({"zaman": server.now(), "liste": "projeler", "id": PID, "ne": "not", "yeni": CANARY})
    st.olay({"liste": "projeler", "id": "p-acik", "ne": "not", "yeni": "acik is"})
    with open(data / "veri" / server.UNDO_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"id": "dg-1", "yazilar": [{"ad": "projeler", "proje": PID, "eski": CANARY}]}) + "\n")
    return server, data, onedrive


def _merged(st: Any) -> dict[str, str]:
    names = ("projeler", "kart_isler", "onaylar_v2")
    out = {}
    for n in names:
        rows = st.oku(n)[0]
        if n == "projeler":
            rows = [{k: v for k, v in r.items() if k != "yalniz_burada"} for r in rows]
        out[n] = yalniz_burada.digest(rows)
    return out


def _toggle(server: Any, on: bool, seen: Any = "now", wait: bool = True) -> None:
    """The page's switch: the write names the projects version the page read (audit L5); the move then runs in the
    background (audit M2) and, unless `wait` is False, the test waits for it."""
    server.REQ.client = {"projeler": server.STORE.oku("projeler")[1]} if seen == "now" else seen
    server.REQ.versions = {}
    try:
        server.w_save({"liste": "projeler", "id": PID, "alanlar": {"yalniz_burada": on}})
    finally:
        server.REQ.client, server.REQ.versions = None, {}
    if wait:
        assert server.STORE.bekle(30)


def _restart(server: Any, data: Path) -> Any:
    """A new desk process on the same folder (after a crash): the store is made again from disk; a pending move
    goes on by itself."""
    st = server.keep_here_store(str(data), str(data / "veri"))
    st.bekleme = 0.05
    assert st.bekle(30)
    return st


def test_by_default_a_sensitive_project_is_in_the_folder_and_syncs(desk: Any) -> None:
    _server, _data, onedrive = desk
    found = _has(onedrive, CANARY)
    assert any(x.endswith("projeler.json") for x in found) and any(x.endswith("kart_isler.json") for x in found)


def test_keep_here_takes_every_trace_out_of_the_synced_folder_without_loss(desk: Any) -> None:
    server, data, onedrive = desk
    st = server.STORE
    before = _merged(st)
    png = hashlib.sha256((data / "veri" / "ekler" / "tarama.png").read_bytes()).hexdigest()
    _toggle(server, True)
    assert _has(onedrive, CANARY) == []  # every file, history and ledger included
    assert _merged(st) == before  # the desk reads exactly what it had (hash)
    kok = esitleme.bu_bilgisayar(data)
    assert not str(kok.resolve()).startswith(str(onedrive.resolve()))
    assert hashlib.sha256((kok / "ekler" / "tarama.png").read_bytes()).hexdigest() == png
    assert CANARY in (kok / "projeler" / "gizli-is" / "PROJE.md").read_text(encoding="utf-8")
    assert list((kok / "arsiv").rglob("kart_isler.json"))  # the synced copy is archived here, never deleted
    assert any(CANARY in r.get("yeni", "") for r in server.changes())  # the history screen still shows it
    assert any(r.get("id") == "dg-1" for r in server.undo_rows())
    st.olay({"liste": "projeler", "id": PID, "ne": "not", "yeni": CANARY + " sonra"})  # new writes stay here
    rows = st.oku("kart_isler")[0]
    st.yaz("kart_isler", [*rows, {"id": "k3", "proje": PID, "baslik": f"yeni kart {CANARY}"}], None)
    assert _has(onedrive, CANARY) == []
    # its daily backup lands on this computer; the folder's backup carries only the stub
    once = threading.Event()
    once.set()
    server.daily_backups(str(data), once)
    assert list((kok / "yedekler").glob("ellipix-*.ellipix"))
    assert list((data / "yedekler").glob("ellipix-*.ellipix")) and _has(onedrive, CANARY) == []
    # switched off: the content comes back into the folder, whole
    _toggle(server, False)
    assert any(x.endswith("kart_isler.json") for x in _has(onedrive, CANARY))
    assert len([r for r in st.oku("kart_isler")[0] if r.get("proje") == PID]) == 2


def test_another_computer_sees_only_the_stub_and_keeps_it(desk: Any, tmp_path: Path) -> None:
    server, data, _onedrive = desk
    _toggle(server, True)
    other = yalniz_burada.YerelStore(
        str(data / "veri"), tmp_path / "laptop", "laptop0000000000", lambda: "Bu proje başka bir bilgisayarda"
    )
    projects = other.oku("projeler")[0]
    stub = next(p for p in projects if p["id"] == PID)
    assert stub["uzak"] and stub["ad"] == "Bu proje başka bir bilgisayarda" and CANARY not in json.dumps(projects)
    assert [k["id"] for k in other.oku("kart_isler")[0]] == ["k2"]
    other.yaz("projeler", [*projects, {"id": "p-yeni", "ad": "Laptoptan"}], None)  # the laptop saves its own work
    mine = {p["id"]: p for p in server.STORE.oku("projeler")[0]}
    assert CANARY in mine[PID]["ad"] and "p-yeni" in mine  # this computer still has it whole


def test_per_machine_secrets_are_never_under_the_synced_root(desk: Any) -> None:
    server, data, onedrive = desk
    (data / server.SECRET_FILE).write_text("eski-surumden-kalan-sir-" + "x" * 20, encoding="utf-8")  # older version
    server.remember_secret(str(data))
    assert not (data / server.SECRET_FILE).exists()
    assert (esitleme.bu_bilgisayar(data) / server.SECRET_FILE).read_text(encoding="utf-8") == server.SECRET
    assert server.PREVIOUS == ("eski-surumden-kalan-sir-" + "x" * 20,)  # the open page survives the move
    from yerel import runtime  # noqa: PLC0415

    (runtime.platform_home() / runtime.KEYS_DIR).mkdir(parents=True)  # connection keys: one file each, made here
    keys = server.connection_keys()
    assert keys is not None and not str(Path(keys).resolve()).startswith(str(onedrive.resolve()))
    for secret in (server.SECRET, server.PENCERE, server.AGENT_KEY):
        assert not secret or _has(onedrive, secret) == []


# ---------------------------------------------------------------- audit Tur 12, second pass (L1-L5)
HUMAN = {"kind": "human", "id": "sahip"}


def test_every_row_a_kept_project_makes_stays_off_the_synced_folder(desk: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """L1: rows that name only a card (ledger, notes, questions, work log, undo), the canvas keyed by project id,
    attachments, the work folder's search index, Drive text and generated results: after every kind of write the
    whole synced folder is scanned for the project's text."""
    from pano_core import drive, kart, uretim  # noqa: PLC0415
    from yerel import workspace  # noqa: PLC0415

    server, data, onedrive = desk
    st = server.STORE
    workspace.build_index(data / "projeler", data)  # the work folder (its projects) is indexed: their text
    assert _has(data / workspace.INDEX_DIR, CANARY)
    _toggle(server, True)
    assert _has(onedrive, CANARY) == [], "switch"

    def clean(kind: str) -> None:
        assert _has(onedrive, CANARY) == [], kind

    wid = kart.work_create(st, HUMAN, {"title": f"kart {CANARY}", "project_id": PID})["data"]["work_id"]
    clean("card created (card + ledger line + work log)")
    kart.work_update(st, HUMAN, {"work_id": wid, "fields": {"baslik": f"yeni baslik {CANARY}"}})
    clean("card title changed")
    card = next(k for k in st.oku("kartlar")[0] if k["id"] == wid)
    server.log_change("kartlar", card, "baslik", "", f"eski {CANARY}", f"yeni {CANARY}")  # old and new values
    clean("change ledger with old and new values")
    kart.not_ekle(st, HUMAN, {"ref": wid, "text": f"not {CANARY}"})
    clean("note on the card")
    kart.human_ask(st, HUMAN, {"kind": "decision", "work_id": wid,
                               "decision": {"question": f"soru {CANARY}", "options": ["a", "b"]}})  # fmt: skip
    clean("question on the card")
    kart.olay(st, HUMAN, "deneme", wid, f"gunluk {CANARY}")
    clean("work log line")
    server.undo_record([{"ad": "kartlar", "id": wid, "eski": {"baslik": CANARY}}], "/api/v2/is/guncelle")
    clean("undo record")
    png = "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + CANARY.encode()).decode()
    server.canvas_routes.save(server.MountIO(), {"proje": PID, "parca": "tahta",
                              "veri": {"kartlar": [{"src": png, "metin": f"tahta {CANARY}"}]}}, {})  # fmt: skip
    clean("canvas keyed by project id, with a pasted picture")
    owner = next(p for p in st.oku("projeler")[0] if p["id"] == PID)
    names = server.save_attachments([{"veri": png}], owner)
    assert names and not (data / "veri" / "ekler" / names[0]).exists()  # written here first, never the folder
    clean("note attachment")
    j: dict[str, Any] = {"id": "ur_kanarya1", "work_id": wid, "ad": "gorsel", "servis": "deneme"}
    uretim._sonuc(st, HUMAN, j, {"durum": "bitti", "dosya": CANARY.encode(), "uzanti": "txt"})
    clean("generated result file")
    monkeypatch.setattr(drive, "_erisim", lambda _s: "jeton")
    monkeypatch.setattr(drive, "_istek", lambda *a, **k: {"id": "drv12345", "name": "rapor", "mimeType": "text/plain"})
    monkeypatch.setattr(drive, "_metin", lambda _j, _f: f"drive {CANARY}")
    drive.ekle(st, HUMAN, {"proje": PID, "dosyalar": ["drv12345"]}, str(data))
    clean("Drive file text")

    # and the desk still shows all of it on this computer
    assert any(CANARY in json.dumps(r, ensure_ascii=False) for r in server.changes())
    assert any(n.get("ref") == wid for n in st.oku("notlar")[0])
    assert any(q.get("is") == wid for q in st.oku("sorular")[0])
    assert PID in st.oku("tuval")[0]
    kok = esitleme.bu_bilgisayar(data)
    assert (kok / "ekler" / names[0]).is_file() and list((kok / "ciktilar" / "uretim").glob("ur_kanarya1.*"))
    assert any(w.get("id") == wid for r in server.undo_rows() for w in r.get("yazilar", []))


def test_a_card_moved_to_an_open_project_goes_back_to_the_folder(desk: Any) -> None:
    """L1, the other way: a card's own id keeps nothing here once it no longer names a kept project."""
    server, _data, onedrive = desk
    st = server.STORE
    _toggle(server, True)
    rows = st.oku("kart_isler")[0]
    st.yaz("kart_isler", [{**r, "proje": "p-acik"} if r["id"] == "k1" else r for r in rows], None)
    assert any(x.endswith("kart_isler.json") for x in _has(onedrive, "kart " + CANARY))


def test_a_write_cut_between_its_two_halves_loses_nothing_and_leaks_nothing(
    desk: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """L2: this computer's half is written first; the process dies before the folder's half. Nothing reaches the
    folder, and the next start shows the card (the journal finishes the write)."""
    server, data, onedrive = desk
    st = server.STORE
    _toggle(server, True)
    rows = st.oku("kart_isler")[0]
    real = yalniz_burada.FileStore._yaz

    def power_cut(self: Any, name: str, d: Any, v: Any) -> int:
        if isinstance(self, yalniz_burada.YerelStore):
            raise KeyboardInterrupt("power cut between the two halves")
        return real(self, name, d, v)

    monkeypatch.setattr(yalniz_burada.FileStore, "_yaz", power_cut)
    with pytest.raises(KeyboardInterrupt):
        st.yaz("kart_isler", [*rows, {"id": "k9", "proje": PID, "baslik": f"kesik {CANARY}"}], None)
    monkeypatch.setattr(yalniz_burada.FileStore, "_yaz", real)
    assert _has(onedrive, CANARY) == []
    again = _restart(server, data)
    cards = [c["id"] for c in again.oku("kart_isler")[0]]
    assert cards.count("k9") == 1 and cards.count("k1") == 1 and cards.count("k2") == 1
    assert _has(onedrive, CANARY) == []


def test_a_switch_cut_half_way_finishes_on_the_next_start(desk: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """L2: the move dies after the collections and before the ledger lines and folders; the next start resumes it."""
    server, data, onedrive = desk
    st = server.STORE
    before = _merged(st)
    st.otomatik = False  # the move is run by hand here, so the power cut lands in this thread
    _toggle(server, True)
    real = yalniz_burada.YerelStore._move_lines

    def power_cut(self: Any, *a: Any) -> None:
        raise KeyboardInterrupt("power cut during the move")

    monkeypatch.setattr(yalniz_burada.YerelStore, "_move_lines", power_cut)
    with pytest.raises(KeyboardInterrupt):
        st.tasi()
    monkeypatch.setattr(yalniz_burada.YerelStore, "_move_lines", real)
    again = _restart(server, data)
    assert _merged(again) == before
    assert _has(onedrive, CANARY) == []
    assert any(CANARY in str(r.get("yeni", "")) for r in server.changes())


def test_moving_the_folder_keeps_this_computers_place(desk: Any) -> None:
    """L3: the place is bound to the folder's id: a moved folder (or a new drive letter) still owns its kept project
    and its secret; a folder whose id file was replaced (a restore) finds it by path."""
    server, data, onedrive = desk
    _toggle(server, True)
    server.remember_secret(str(data))
    kok = esitleme.bu_bilgisayar(data)
    secret = (kok / server.SECRET_FILE).read_text(encoding="utf-8")
    moved = onedrive / "Belgeler" / "Ellipix"
    moved.parent.mkdir()
    shutil.move(str(data), str(moved))
    assert esitleme.bu_bilgisayar(moved) == kok
    assert Path(server.secret_file(str(moved))).read_text(encoding="utf-8") == secret
    assert CANARY in json.dumps(_restart(server, moved).oku("projeler")[0], ensure_ascii=False)
    (moved / esitleme.FOLDER_ID).write_text('{"id": "0123456789abcdef"}', encoding="utf-8")  # a restored copy
    assert esitleme.bu_bilgisayar(moved) == kok


def test_a_renamed_computer_still_sees_its_project_once(desk: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """L4: the machine id is made once and kept; a new host name (and network card) is not "another computer"."""
    server, data, _onedrive = desk
    _toggle(server, True)
    monkeypatch.setattr(esitleme.socket, "gethostname", lambda: "YENI-ADLI-PC")
    monkeypatch.setattr(esitleme.uuid, "getnode", lambda: 0xA1B2C3)
    projects = _restart(server, data).oku("projeler")[0]
    mine = [p for p in projects if p["id"] == PID]
    assert len(mine) == 1 and not mine[0].get("uzak") and CANARY in mine[0]["ad"]


def test_the_switch_is_refused_on_a_version_the_page_did_not_see(desk: Any) -> None:
    """L5: no version, or an old one: 409 (VersionConflict), and nothing moves."""
    server, _data, onedrive = desk
    seen = server.STORE.oku("projeler")[1]
    for stale in ({}, {"projeler": seen - 1}):
        with pytest.raises(server.VersionConflict):
            _toggle(server, True, stale)
        assert server.STORE.ids() == set() and _has(onedrive, CANARY)
    _toggle(server, True, {"projeler": seen})
    assert server.STORE.ids() == {PID}


# ---------------------------------------------------------------- audit Tur 12, third pass (M1-M6)
def _laptop(data: Path, tmp_path: Path) -> Any:
    return yalniz_burada.YerelStore(
        str(data / "veri"), tmp_path / "laptop", "laptop0000000000", lambda: "Bu proje başka bir bilgisayarda"
    )


def test_open_project_work_and_workspace_records_stay_in_the_folder(desk: Any, tmp_path: Path) -> None:
    """M1: a connection scoped to the locked "Hasta" and the open "Kafe", the open "Kafe afişi" card that names
    that connection, and the agent's work-log line: none of them moves. The second computer sees all three; it
    still sees nothing of the locked project."""
    server, data, onedrive = desk
    st = server.STORE
    bag = {"id": "bag_claude_a1b2c3", "ad": "Claude Code", "projeler": [PID, "p-acik"]}
    st.yaz("baglantilar", [bag], None)
    st.yaz("ajanlar", [{"id": "agt_claude", "baglanti": bag["id"], "projeler": [PID, "p-acik"]}], None)
    afis = {"id": "wrk_kafe01", "proje": "p-acik", "baslik": "Kafe afişi", "baglanti": bag["id"], "kim": "ajan"}
    st.yaz("kartlar", [afis, {"id": "wrk_hasta1", "proje": PID, "baslik": f"hasta karti {CANARY}"}], None)
    st.yaz("calisma_gunlugu", [{"id": "ev_kafe1", "ref": bag["id"], "ozet": "ajan baglandi"},
                               {"id": "ev_kafe2", "ref": "wrk_kafe01", "ozet": "afis taslagi"}], None)  # fmt: skip
    _toggle(server, True)
    assert _has(onedrive, CANARY) == []
    other = _laptop(data, tmp_path)
    assert other.oku("baglantilar")[0] == [bag]
    assert [k["id"] for k in other.oku("kartlar")[0]] == ["wrk_kafe01"]
    assert {e["id"] for e in other.oku("calisma_gunlugu")[0]} == {"ev_kafe1", "ev_kafe2"}
    assert other.oku("ajanlar")[0][0]["id"] == "agt_claude"


def test_a_held_file_never_breaks_reading_and_the_move_finishes_after(
    desk: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """M2: a file of the project folder is held open (an editor, OneDrive offline). The switch returns, every read
    keeps working, the project says "a file is open: PROJE.md"; once the file is let go the move finishes."""
    server, _data, onedrive = desk
    st = server.STORE
    held = threading.Event()
    held.set()
    real = yalniz_burada.shutil.move

    def move(src: str, dst: str) -> Any:
        if held.is_set() and src.endswith("PROJE.md"):
            raise PermissionError(13, "The process cannot access the file", src)
        return real(src, dst)

    monkeypatch.setattr(yalniz_burada.shutil, "move", move)
    _toggle(server, True, wait=False)  # the request returns; the move is in the background

    def state() -> dict[str, Any]:
        return next(p for p in st.oku("projeler")[0] if p["id"] == PID).get("tasima") or {}

    deadline = time.time() + 10
    while state().get("acik") != "PROJE.md" and time.time() < deadline:
        time.sleep(0.02)
    assert state() == {"acik": "PROJE.md"}
    assert st.oku("kart_isler")[0] and server.changes() is not None  # reads keep working while it waits
    held.clear()
    assert st.bekle(10)
    assert state() == {} and _has(onedrive, CANARY) == []


def test_a_copied_folder_gets_its_own_place_and_is_told_once(desk: Any) -> None:
    """M3: a copy of the data folder on the same computer carries the same folder id. Seen at a second path while
    the first still holds it, the copy gets a new id, its own place and secret, and one note for the person."""
    server, data, onedrive = desk
    _toggle(server, True)
    server.remember_secret(str(data))
    kok = esitleme.bu_bilgisayar(data)
    copy = onedrive / "Ellipix kopya"
    shutil.copytree(data, copy)
    assert esitleme.bu_bilgisayar(copy) != kok
    assert esitleme._read_id(copy) != esitleme._read_id(data)
    assert esitleme.bu_bilgisayar(data) == kok  # the original keeps its place
    assert Path(server.secret_file(str(copy))).parent != kok
    assert CANARY not in json.dumps(_restart(server, copy).oku("projeler")[0], ensure_ascii=False)
    assert esitleme.copy_note(copy) == str(data.resolve())
    esitleme.copy_seen(copy)
    assert esitleme.copy_note(copy) is None and esitleme.bu_bilgisayar(copy) != kok  # told once, still its own


def test_a_card_another_computers_write_cut_short_is_offered_back(
    desk: Any, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """M4: the power goes between the halves, the laptop writes the same list meanwhile; on the next start the new
    card is not silently gone: it is a recovered row the person can put back (plain TR/EN on the strip)."""
    server, data, _onedrive = desk
    st = server.STORE
    _toggle(server, True)
    rows = st.oku("kart_isler")[0]
    real = yalniz_burada.FileStore._yaz

    def power_cut(self: Any, name: str, d: Any, v: Any) -> int:
        if isinstance(self, yalniz_burada.YerelStore) and self is st:
            raise KeyboardInterrupt("power cut between the two halves")
        return real(self, name, d, v)

    monkeypatch.setattr(yalniz_burada.FileStore, "_yaz", power_cut)
    with pytest.raises(KeyboardInterrupt):
        st.yaz("kart_isler", [*rows, {"id": "k9", "proje": PID, "baslik": f"yeni kart {CANARY}"}], None)
    monkeypatch.setattr(yalniz_burada.FileStore, "_yaz", real)
    laptop = _laptop(data, tmp_path)
    theirs = laptop.oku("kart_isler")[0]
    laptop.yaz("kart_isler", [*theirs, {"id": "k-laptop", "proje": "p-acik", "baslik": "laptoptan"}], None)
    again = _restart(server, data)
    assert "k9" not in [c["id"] for c in again.oku("kart_isler")[0]]
    import types  # noqa: PLC0415

    guard = types.SimpleNamespace(read_only=False, state=dict)
    code, body = esitleme.handle({"islem": "durum"}, guard, again, threading.Lock(), data, data / "veri")
    assert code == 200 and [k["baslik"] for k in body["kurtarilan"]] == [f"yeni kart {CANARY}"]
    code, body = esitleme.handle({"islem": "geri_koy", "id": body["kurtarilan"][0]["id"]}, guard, again,
                                 threading.Lock(), data, data / "veri")  # fmt: skip
    assert code == 200 and body["kurtarilan"] == []
    cards = [c["id"] for c in again.oku("kart_isler")[0]]
    assert cards.count("k9") == 1 and "k-laptop" in cards


def test_a_read_in_the_middle_of_a_write_waits_for_it(desk: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """M5: this computer's half is written, the folder's not yet: a read at that moment waits and then sees the
    whole write once, never the new local half against the old folder half."""
    server, _data, _onedrive = desk
    st = server.STORE
    _toggle(server, True)
    rows = st.oku("kart_isler")[0]
    real = yalniz_burada.FileStore._yaz
    seen: list[Any] = []

    def slow(self: Any, name: str, d: Any, v: Any) -> int:
        if self is st and name == "kart_isler":
            reader = threading.Thread(target=lambda: seen.append(st.oku("kart_isler")[0]))
            reader.start()
            reader.join(0.3)
            assert reader.is_alive()  # it waits for the write
            out = real(self, name, d, v)
            st._mid = reader  # type: ignore[attr-defined]
            return out
        return real(self, name, d, v)

    monkeypatch.setattr(yalniz_burada.FileStore, "_yaz", slow)
    st.yaz("kart_isler", [*rows, {"id": "k9", "proje": PID, "baslik": "yeni"}], None)
    st._mid.join(5)  # type: ignore[attr-defined]
    assert [c["id"] for c in seen[0]].count("k9") == 1 and len(seen[0]) == len(rows) + 1


def test_a_move_that_does_not_settle_says_so(desk: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """M6: the rounds that let what is kept here settle are counted; running out is an error, never a quiet stop."""
    server, _data, _onedrive = desk
    st = server.STORE
    st.otomatik = False
    _toggle(server, True)
    n = iter(range(10_000))
    monkeypatch.setattr(yalniz_burada.YerelStore, "owned", lambda self: self.ids() | {f"x{next(n)}"})
    with pytest.raises(RuntimeError, match="did not settle"):
        st.tasi()


def test_an_undo_line_written_during_a_move_is_not_lost(desk: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """Audit Tur 12: the mover rewrites geri_al.jsonl under the folder lock while the server appended without it, so
    a line written in between was gone. The append now waits for the move and lands in the moved file."""
    server, data, _onedrive = desk
    st = server.STORE
    st.otomatik = False  # the move runs in this thread
    _toggle(server, True)
    real = yalniz_burada.YerelStore._move_lines
    writers: list[threading.Thread] = []

    def during(self: Any, synced: Path, local: Path, archive: Path) -> None:
        if synced.name == server.UNDO_LOG and not writers:
            w = threading.Thread(target=lambda: server.undo_record([{"ad": "projeler", "surum": 9}], "/api/v2/kaydet"))
            w.start()
            w.join(0.3)
            assert w.is_alive()  # it waits for the folder lock the mover holds
            writers.append(w)
        real(self, synced, local, archive)

    monkeypatch.setattr(yalniz_burada.YerelStore, "_move_lines", during)
    st.tasi()
    writers[0].join(10)
    lines = [
        json.loads(x)
        for f in (data / "veri" / server.UNDO_LOG, Path(st.kasa.root) / server.UNDO_LOG)
        if f.is_file()
        for x in f.read_text(encoding="utf-8").splitlines()
    ]
    assert [r["uc"] for r in lines if r.get("uc") == "/api/v2/kaydet"] == ["/api/v2/kaydet"]
    assert any(r.get("id") == "dg-1" for r in lines)  # the moved line is there too, once
