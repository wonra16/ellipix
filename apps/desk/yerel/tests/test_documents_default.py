"""Owner, 28 Oct: a new install keeps its work in Documents\\Ellipix; an install that has its data keeps it."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from yerel import runtime  # noqa: E402

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="the Documents default is Windows only")


@pytest.fixture
def ev(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.delenv("ROTA_DATA_DIR", raising=False)
    monkeypatch.setenv("ELLIPIX_HOME", str(tmp_path / "kullanıcı"))  # the temp home decides Documents
    monkeypatch.setattr(runtime, "platform_home", lambda: tmp_path / "Local" / "Ellipix")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path / "kullan\u0131c\u0131"))
    return tmp_path


def test_a_new_install_puts_the_data_in_documents_and_remembers_it(ev: Path) -> None:
    want = ev / "kullan\u0131c\u0131" / "Documents" / "Ellipix"
    assert runtime.data_dir() == want
    assert runtime.read_config()["data_dir"] == str(want)  # the launcher and `connect` read the same folder
    assert not (ev / "Local" / "Ellipix" / "veri").exists()
    assert runtime.data_dir() == want  # and stays there


def test_an_install_with_its_data_keeps_it_where_it_is(ev: Path) -> None:
    old = ev / "Local" / "Ellipix" / "veri"
    old.mkdir(parents=True)
    assert runtime.data_dir() == old
    assert "data_dir" not in runtime.read_config()  # nothing written, nothing moved
    assert not (ev / "kullan\u0131c\u0131" / "Documents").exists()


def test_a_saved_or_given_folder_wins(ev: Path) -> None:
    runtime.save_config(data_dir=str(ev / "se\u00e7ti\u011fim"))
    assert runtime.data_dir() == ev / "se\u00e7ti\u011fim"
    assert runtime.data_dir(str(ev / "verilen")) == (ev / "verilen").resolve()
