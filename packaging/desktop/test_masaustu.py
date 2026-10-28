"""The chooser's text reaches the window unchanged: masaustu.py writes UTF-8 to its pipe whatever the console code page
(the first prototype showed broken letters in "Ajan kopru" because a Windows pipe defaulted to the ANSI code page)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def test_turkish_round_trips_through_the_pipe(tmp_path: Path) -> None:
    app = tmp_path / "app"
    shutil.copytree(REPO / "apps" / "desk" / "yerel", app / "desk" / "yerel")  # the package layout masaustu.py expects
    (app / "masaustu").mkdir()
    for name in ("masaustu.py", "bilesenler.json"):
        shutil.copy2(HERE / name, app / "masaustu" / name)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
    env |= {"LOCALAPPDATA": str(tmp_path / "lad"), "XDG_DATA_HOME": str(tmp_path / "xdg"), "HOME": str(tmp_path)}
    out = subprocess.run(  # noqa: S603 - our own helper
        [sys.executable, "-I", str(app / "masaustu" / "masaustu.py"), "bilesenler"],
        capture_output=True,
        env=env,
        check=True,
    ).stdout
    got = json.loads(out.decode("utf-8"))  # strict: a cp1254/cp1252 byte would fail here
    names = {c["id"]: c["ad"] for c in got["bilesenler"]}
    assert names["kopru"] == "Ajan k\u00f6pr\u00fcs\u00fc"
    assert names["acilis"] == "A\u00e7\u0131l\u0131\u015fta ba\u015flat"
    assert set(names) == {"masa", "kopru", "acilis"}  # only technical parts at install (#295)
    assert got["secim"] is None
