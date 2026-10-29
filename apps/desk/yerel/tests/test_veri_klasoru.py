"""Settings > Your data folder: which folders the desk may move to; system folders and broken choices are refused,
an empty folder starts fresh, an Ellipix folder opens, a full folder gets its own Ellipix subfolder. Nothing is moved."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

from yerel import runtime  # noqa: E402
from yerel import veri_klasoru as vk  # noqa: E402


@pytest.fixture
def current(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(runtime, "platform_home", lambda: tmp_path / "home")
    data = tmp_path / "veri"
    data.mkdir()
    (data / "KOPYA.json").write_text('{"kind": "yerel"}', encoding="utf-8")
    return data


def code(raw: str, current: Path) -> str:
    with pytest.raises(ValueError) as e:
        vk.check(raw, current)
    return str(e.value)


def test_refuses_system_and_program_folders(current: Path) -> None:
    for d in vk.system_dirs():
        assert code(str(d), current) == "sistem"
        assert code(str(d / "Ellipix"), current) == "sistem"  # inside one too
    assert code(str(Path(current.anchor)), current) == "sistem"  # a whole disk
    assert code(str(Path.home()), current) == "sistem"
    assert code(str(vk.PROGRAM / "veri"), current) == "sistem"  # the program folder an update replaces


def test_refuses_the_named_folders_of_this_system(current: Path) -> None:
    named = (
        [r"C:\Windows\System32", r"C:\Program Files\Ellipix"] if sys.platform == "win32" else ["/etc/ellipix", "/usr"]
    )
    for raw in named:
        assert code(raw, current) == "sistem"


def test_refuses_unclear_choices(current: Path, tmp_path: Path) -> None:
    assert code("  ", current) == "bos_yol"
    assert code("relative/folder", current) == "tam_yol"
    assert code(str(current), current) == "ayni"
    assert code(str(current / "inside"), current) == "ic_ice"
    assert code(str(runtime.sample_dir()), current) == "ic_ice"
    f = tmp_path / "a.txt"
    f.write_text("x", encoding="utf-8")
    assert code(str(f), current) == "dosya"
    assert code(str(tmp_path / "no" / "such" / "place"), current) == "yok"


def test_states_and_nothing_written(current: Path, tmp_path: Path) -> None:
    empty = tmp_path / "bos"
    empty.mkdir()
    assert vk.check(str(empty), current) == (empty.resolve(), "bos")
    new = tmp_path / "yeni"  # not there yet: its parent exists, it is made on the move
    assert vk.check(f'"{new}"', current) == (new.resolve(), "bos")
    assert not new.exists()
    ws = tmp_path / "alan"
    ws.mkdir()
    (ws / "KOPYA.json").write_text("{}", encoding="utf-8")
    assert vk.check(str(ws), current) == (ws.resolve(), "alan")
    full = tmp_path / "Belgeler"
    full.mkdir()
    (full / "rapor.docx").write_text("x", encoding="utf-8")
    assert vk.check(str(full), current) == ((full / "Ellipix").resolve(), "bos")
    (full / "Ellipix").mkdir()
    (full / "Ellipix" / "baska.txt").write_text("x", encoding="utf-8")
    assert code(str(full), current) == "dolu"
    assert sorted(p.name for p in full.iterdir()) == ["Ellipix", "rapor.docx"]  # checking touched nothing


def test_unwritable_folder_is_refused(current: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def deny(*a: object, **k: object) -> None:
        raise PermissionError("denied")

    monkeypatch.setattr(vk.tempfile, "TemporaryFile", deny)
    assert code(str(tmp_path), current) == "yazilamaz"


def test_handle_answers_codes_not_errors(current: Path) -> None:
    assert vk.handle({"islem": "bilgi"}, current) == (
        200,
        {"ok": True, "klasor": str(current), "esitleme": None, "projects_root": ""},
    )
    assert vk.handle({"islem": "denetle", "klasor": str(Path.home())}, current) == (
        200,
        {"ok": False, "sorun": "sistem"},
    )
    assert vk.handle({"islem": "?"}, current)[0] == 400
