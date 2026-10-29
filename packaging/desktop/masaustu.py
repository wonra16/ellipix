"""The desktop app's helper: the window (Tauri, src-tauri/src/main.rs) runs this with the package's own Python, hidden.
It reuses the desk's local runtime (apps/desk/yerel), so the app is one more door to the same desk, nothing forked.

    python -I app/masaustu/masaustu.py ac                 -> first run: {"secim": null, "bilesenler": [...]} (chooser)
                                                             otherwise: {"url": ..., "sahip": bool} (desk running)
    python -I app/masaustu/masaustu.py bilesenler         -> {"secim": {...} | null, "bilesenler": [...]}  (Settings)
    python -I app/masaustu/masaustu.py kaydet '<json>' EXE -> stores the choices and sets up only what is ticked
    python -I app/masaustu/masaustu.py onar               -> after the person's yes: last whole data back, desk opens
    python -I app/masaustu/masaustu.py dur [--sahip]      -> stops the desk an app window opened (--sahip: this one did)

Choices live in <platform home>/masaustu.json, beside config.json, never in the program folder (an update keeps them).
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "desk"))
from yerel import os_adapters, runtime  # noqa: E402

OPTIONAL = ("kopru", "acilis")  # the sample and the Chrome extension are offered inside the desk (#295)


def choices_file() -> Path:
    return runtime.platform_home() / "masaustu.json"


def read_choices() -> dict | None:
    try:
        return dict(json.loads(choices_file().read_text(encoding="utf-8"))["secim"])
    except (OSError, ValueError, KeyError):
        return None


def components() -> list[dict]:
    comps = json.loads((HERE / "bilesenler.json").read_text(encoding="utf-8"))["bilesenler"]
    # the Linux package has no agent bridge yet (hazirla.py --linux): a part that is not there is not offered
    return [c for c in comps if c["id"] != "kopru" or importlib.util.find_spec("rota_mcp")]


def clean(raw: dict, comps: list[dict]) -> dict:
    """Only known ids; the desk is always on; an unverified part can be ticked, but never silently (the UI warns)."""
    known = {c["id"] for c in comps}
    return {"masa": True, **{k: bool(raw.get(k)) for k in OPTIONAL if k in known}}


def save(raw: dict, exe: str) -> dict:
    sec = clean(raw, components())
    home = runtime.platform_home()
    os_adapters.set_autostart(bool(sec.get("acilis")), [exe])
    home.mkdir(parents=True, exist_ok=True)
    data = {"secim": sec, "tarih": dt.datetime.now().isoformat(timespec="seconds")}
    choices_file().write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"secim": sec}


def open_desk(sec: dict) -> dict:
    data = runtime.data_dir()
    info = runtime.start(data, mcp=False, kapi="masaustu")
    # one-time ticket signed with the window key only the starter holds (Tur 2a): the desk sets the person's cookie on
    # this load; a desk this window did not start starts again first (before the bridge, which a restart would stop)
    restarted = not info.get("pencere")
    url = runtime.signed_in_url(data, info, mcp=False, kapi="masaustu")
    if sec.get("kopru"):
        # the window waits for the desk only; the MCP server (a slower cold start) comes up behind it, same state file
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) if os.name == "nt" else 0  # detached = no console window
        subprocess.Popen(  # noqa: S603 - this same helper
            [sys.executable, "-I", str(Path(__file__).resolve()), "kopru"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=flags, start_new_session=True,
        )  # fmt: skip
    return {"url": url, "sahip": not info["already"] or restarted, "dil": language(data)}


def language(data: Path) -> str:
    """The desk's language (Settings, ayarlar_v2 "dil"): the tray menu speaks it. Turkish when it cannot be read."""
    try:
        saved = json.loads((data / "veri" / "ayarlar_v2.json").read_text(encoding="utf-8"))
        return "en" if saved.get("dil") == "en" else "tr"
    except (OSError, ValueError, AttributeError):
        return "tr"


def open_or_explain(sec: dict) -> dict:
    """A data folder that cannot open answers a sentence (and, when a whole copy is beside it, a repair offer)."""
    try:
        return open_desk(sec)
    except runtime.DataProblem as e:
        return {"sorun": e.text, "onarilabilir": bool(e.onceki)}


def stop_on_close(owner: bool) -> bool:
    """The window closed: its desk and agent bridge stop too (there is no tray). A desk opened by `ellipix start`
    (the browser package) stays; one an app window opened stops even when this window only joined it."""
    data = runtime.data_dir()
    if owner or runtime._state(data).get("kapi") == "masaustu":  # noqa: SLF001 - the runtime's own state file
        return runtime.stop(data)
    return False


def start_bridge() -> dict:
    data = runtime.data_dir()
    info = runtime.running(data)
    return runtime._ensure_mcp(data, info) if info else {}  # noqa: SLF001 - the desk's own start path, reused as is


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # a pipe gets the ANSI code page otherwise; the window reads UTF-8
    sys.stderr.reconfigure(encoding="utf-8")
    cmd = argv[0] if argv else ""
    if cmd == "ac":
        runtime.move_home()  # once after the rename, before anything reads the per-user folder
        sec = read_choices()
        if len(argv) > 1 and (sec or {}).get("acilis"):
            # the entry names the program file, RotaHQ.exe before the rename: rewritten to this one on every start
            os_adapters.set_autostart(True, [argv[1]])
        os_adapters.rename_legacy_autostart()
        out = open_or_explain(sec) if sec else {"secim": None, "bilesenler": components()}
    elif cmd == "bilesenler":
        out = {"secim": read_choices(), "bilesenler": components()}
    elif cmd == "kaydet":
        out = save(json.loads(argv[1]), argv[2])
    elif cmd == "kopru":
        out = start_bridge()
    elif cmd == "onar":
        runtime.repair(runtime.data_dir())
        out = open_or_explain(read_choices() or {})
    elif cmd == "dur":
        out = {"durdu": stop_on_close("--sahip" in argv)}
    else:
        print(__doc__, file=sys.stderr)  # noqa: T201
        return 2
    print(json.dumps(out, ensure_ascii=False))  # noqa: T201
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
