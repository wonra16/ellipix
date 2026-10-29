"""Whole-repo test setup: no test, and no desk a test starts, ever writes the person's real OS keychain."""

import os
import tempfile

import pytest

os.environ["ROTA_KASA"] = "bellek"  # pano_core.ajanlar.BellekKasa (inherited by desk subprocesses)
# the vault's file fallback (pano_core.kasa) stays out of the person's folders too, even with a broken stub keychain
os.environ.setdefault("ROTA_KASA_DIR", tempfile.mkdtemp(prefix="rota-kasa-test-"))
# agent apps (claude, codex, opencode) are looked up in an empty folder: no desk a test starts runs the machine's
# real CLIs (a cold `--version` of an npm CLI took seconds and timed requests out on a loaded Windows runner);
# a test that needs a CLI passes its own `which`
os.environ.setdefault("ROTA_CLI_PATH", tempfile.mkdtemp(prefix="rota-cli-test-"))


def pytest_configure(config: pytest.Config) -> None:
    """pytest 9.1 drops a folder's conftest fixtures for files of that folder named on the command line after a file
    of another folder (`tests/contract/a.py tests/b.py tests/contract/c.py`: c.py loses `store`, 'fixture not
    found'). That was the 'test_gizli_is ERRORs when run with other tests' (Tur 11 audit). Keep each folder's
    arguments together; the order inside a folder and the node ids stay as given."""
    config.args[:] = sorted(config.args, key=lambda a: os.path.normcase(os.path.abspath(a.split("::")[0])))


@pytest.fixture(autouse=True)
def _platform_home_isolated(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """No test, and no desk a test starts, writes the person's real Ellipix per-machine folder (config, machine id,
    "this computer" places; #441 audit M6). A test that needs its own sets it again."""
    home = tmp_path_factory.getbasetemp() / "platform-home"
    real = os.environ.get("LOCALAPPDATA")
    if real and not os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):  # the browsers stay where they are installed
        monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", os.path.join(real, "ms-playwright"))
    monkeypatch.setenv("LOCALAPPDATA", str(home))
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
