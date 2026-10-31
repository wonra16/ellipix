"""Whole-repo test setup: no test, and no desk a test starts, ever writes the person's real OS keychain."""

import os
import subprocess
import tempfile
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

os.environ["ROTA_KASA"] = "bellek"  # pano_core.ajanlar.BellekKasa (inherited by desk subprocesses)
# the person's home (~/.claude.json, ~/.ellipix, the per-user Ellipix folder) is this temp folder for every desk and
# helper a test starts; a desk that sees ROTA_TEST_RUN without a home refuses to start (server.configure)
os.environ["ELLIPIX_HOME"] = tempfile.mkdtemp(prefix="rota-ev-test-")
os.environ["ROTA_TEST_RUN"] = "1"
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


def _close_programs_run_from(base: Path) -> None:
    """A desk a packaged test starts is a grandchild: left running, each run took ports until the desk's own picks ran
    out (31 Oct, 33 of them on the CI machine). Only what runs from this run's own temp folder."""
    if os.name == "nt":
        bul = f"$_.CommandLine -like '*{base}{os.sep}*' -and $_.ProcessId -ne $PID"
        kapat = "Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue"
        komut = f"Get-CimInstance Win32_Process | Where-Object {{ {bul} }} | ForEach-Object {{ {kapat} }}"
        subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True, check=False)  # noqa: S603, S607
    else:
        subprocess.run(["pkill", "-f", f"{base}{os.sep}"], capture_output=True, check=False)  # noqa: S603, S607


@pytest.fixture(scope="session", autouse=True)
def _no_process_left_behind(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """U8, P5: what a test started and forgot (a desk on a port, a stuck agent double) is closed at the end of the run,
    and the run goes red naming the test. First in, last out: every other session fixture has closed its own by then.
    shortcut: sees the children of this process only, not a grandchild whose parent already exited; upgrade when a
    leftover appears that this misses."""
    started: list[tuple[subprocess.Popen[Any], str]] = []
    real_init = subprocess.Popen.__init__

    def tracked(self: subprocess.Popen[Any], *a: Any, **k: Any) -> None:
        real_init(self, *a, **k)
        started.append((self, os.environ.get("PYTEST_CURRENT_TEST", "(no test)")))

    subprocess.Popen.__init__ = tracked  # type: ignore[method-assign]
    yield
    subprocess.Popen.__init__ = real_init  # type: ignore[method-assign]
    end = time.monotonic() + 10  # a background job (the plan sheet's picture) finishing is not a forgotten program
    while time.monotonic() < end and any(p.poll() is None for p, _ in started):
        time.sleep(0.2)
    left = [(p, who) for p, who in started if p.poll() is None]
    _close_programs_run_from(tmp_path_factory.getbasetemp())
    for p, _ in left:
        if os.name == "nt":  # a venv's python.exe is a launcher: the tree goes with it
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, check=False)  # noqa: S603, S607
        else:
            p.kill()
        p.wait(timeout=20)
    if left:
        pytest.fail("still running after the tests: " + "; ".join(f"{who}: {p.args}" for p, who in left), pytrace=False)


@pytest.fixture(autouse=True)
def _platform_home_isolated(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """No test, and no desk a test starts, writes the person's real Ellipix per-machine folder (config, machine id,
    "this computer" places; #441 audit M6). A test that needs its own sets it again."""
    home = tmp_path_factory.getbasetemp() / "platform-home"
    real = os.environ.get("LOCALAPPDATA")
    if real and not os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):  # the browsers stay where they are installed
        monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", os.path.join(real, "ms-playwright"))
    monkeypatch.setenv(
        "ELLIPIX_HOME", str(tmp_path_factory.mktemp("ev"))
    )  # one test's desk state never meets another's
    monkeypatch.setenv("LOCALAPPDATA", str(home))
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
