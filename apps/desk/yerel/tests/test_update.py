"""Update rules without a package (A5, docs/updates.md): version order, migrations once and in order, no channel =
no check, https only. The whole flow with a real package: tests/test_portable_windows.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

from yerel import update  # noqa: E402


def test_versions_compare_as_numbers() -> None:
    assert update.newer("0.1.10", "0.1.9") and update.newer("0.2.0", "0.1.99") and not update.newer("0.1.0", "0.1.0")


def test_migrations_run_once_in_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    goc = tmp_path / "goc"
    goc.mkdir()
    for n in ("0002", "0001", "0003"):
        (goc / f"{n}_x.py").write_text(
            f"def run(data):\n    (data / 'sira.txt').open('a').write('{n} ')\n", encoding="utf-8"
        )
    monkeypatch.setattr(update, "GOC", goc)
    data = tmp_path / "veri"
    data.mkdir()
    assert update.migrate(data) == ["0001_x.py", "0002_x.py", "0003_x.py"]
    assert update.migrate(data) == []  # never twice
    assert (data / "sira.txt").read_text() == "0001 0002 0003 "
    assert json.loads((data / "guncelleme.json").read_text(encoding="utf-8"))["veri_surumu"] == 3


def test_default_channel_is_the_release_page_and_https_only(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ROTA_UPDATE_URL", raising=False)
    monkeypatch.setattr(update.runtime, "read_config", lambda: {})
    assert update.manifest_url() == update.DEFAULT_UPDATE_URL  # the release channel by default
    assert update.check() == {"kanal": True, "paket": False, "surum": "", "yeni": None}  # not a package: no check
    with pytest.raises(update.UpdateError):
        update._get("http://example.com/surum.json", 10)
    with pytest.raises(update.UpdateError):
        update._get("file:///C:/x.json", 10)


def test_the_repo_ships_the_baseline_migration() -> None:
    assert [f.name for f in sorted(update.GOC.glob("*.py"))] == ["0001_baslangic.py"]


def test_account_token_goes_only_to_the_account_host(monkeypatch: pytest.MonkeyPatch) -> None:
    from hesap import cloud_link

    monkeypatch.setattr(cloud_link, "_load", lambda: {"url": "https://beta.getrotahq.com", "jeton": "rota_x"})
    assert update._account_token("https://beta.getrotahq.com/indir/Ellipix.zip") == "rota_x"
    assert update._account_token("https://example.com/indir/Ellipix.zip") == ""  # another host never sees it
    monkeypatch.setattr(cloud_link, "_load", lambda: {})
    assert update._account_token("https://beta.getrotahq.com/indir/Ellipix.zip") == ""


def test_check_retries_a_flaky_channel_and_says_whether_the_zip_can_come(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import urllib.error

    monkeypatch.setattr(update, "current", lambda root=None: {"surum": "0.1.0", "paket": True})
    monkeypatch.setattr(update.time, "sleep", lambda s: None)
    man = {"surum": "0.2.0", "paket": {"windows-amd64": {"url": "https://beta.getrotahq.com/indir/R.zip"}}}
    calls = []

    def get(url: str, limit: int, token: str = "") -> bytes:
        calls.append(url)
        if len(calls) < 3:
            raise urllib.error.HTTPError(url, 502, "bad gateway", {}, None)  # type: ignore[arg-type]
        return json.dumps(man).encode()

    monkeypatch.setattr(update, "_get", get)
    monkeypatch.setattr(update, "_account_token", lambda url: "")
    out = update.check()
    assert len(calls) == 3 and out["yeni"] == "0.2.0" and out["giris"] is False and "hata" not in out
    calls.clear()
    monkeypatch.setattr(update, "_get", lambda *a, **k: (_ for _ in ()).throw(update.UpdateError("x")))
    assert update.check()["hata"] == "UpdateError"  # not a server hiccup: no retry, the page shows why


def test_a_desktop_install_refuses_a_package_without_its_window_helper(tmp_path: Path) -> None:
    root, fresh = tmp_path / "kurulu", tmp_path / "yeni"
    for d in (root, fresh):
        (d / "app").mkdir(parents=True)
        (d / "Ellipix.cmd").write_text("", encoding="utf-8")
    assert update.layout_ok(root, fresh)  # portable install: nothing to keep
    (root / "app" / "masaustu").mkdir()
    assert not update.layout_ok(root, fresh)  # the desktop app would lose its window helper
    (fresh / "app" / "masaustu").mkdir()
    (fresh / "app" / "masaustu" / "bilesenler.json").write_text("{}", encoding="utf-8")
    assert update.layout_ok(root, fresh)
