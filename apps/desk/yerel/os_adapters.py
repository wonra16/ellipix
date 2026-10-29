"""The one place for operating-system differences (B29): reveal a file, open the browser, start at login, GPU.

Start at login uses each system's per-user autostart folder (no admin rights, nothing to load by hand):
Windows Startup folder (.cmd), macOS ~/Library/LaunchAgents (.plist, loaded at next login), Linux
~/.config/autostart (.desktop, XDG). Routines themselves run in the desk's own scheduler, not the OS one.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path

from rota_shared import ortam

APP_ID = "com.ellipix.desk"
LEGACY_APP_ID = "com.rotahq.desk"  # the macOS start-at-login label before the rename


def platform_key() -> str:
    return "windows" if sys.platform == "win32" else "macos" if sys.platform == "darwin" else "linux"


def reveal_command(path: Path, system: str | None = None) -> list[str]:
    """Command that shows `path` in the file manager (selected where the system supports it)."""
    system = system or platform_key()
    if system == "windows":
        return ["explorer", f"/select,{path}"]
    if system == "macos":
        return ["open", "-R", str(path)]
    return ["xdg-open", str(path if path.is_dir() else path.parent)]


def reveal(path: Path) -> bool:
    cmd = reveal_command(path)
    if not shutil.which(cmd[0]):
        return False
    subprocess.Popen(  # noqa: S603 - d9: the file window gets no key of this process
        cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ortam.temiz()
    )
    return True


def open_browser(url: str) -> bool:
    return webbrowser.open(url, new=2)


def autostart_file(system: str | None = None, home: Path | None = None, name: str = "Ellipix") -> Path:
    system, home = system or platform_key(), home or Path.home()
    if system == "windows":
        appdata = Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
        return appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / f"{name}.cmd"
    if system == "macos":
        return home / "Library" / "LaunchAgents" / f"{APP_ID if name == 'Ellipix' else LEGACY_APP_ID}.plist"
    return Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "autostart" / f"{name.lower()}.desktop"


def rename_legacy_autostart(system: str | None = None, home: Path | None = None) -> bool:
    """Once after the rename: the start-at-login file made under the old name (RotaHQ) takes the new one. The desktop
    app rewrites its command on start (packaging/desktop/masaustu.py ac); a `ellipix autostart on` entry keeps its own.
    True if renamed."""
    old, new = autostart_file(system, home, "RotaHQ"), autostart_file(system, home)
    if old == new or not old.is_file() or new.exists():
        return False
    text = old.read_text(encoding="utf-8").replace(LEGACY_APP_ID, APP_ID).replace("Name=RotaHQ", "Name=Ellipix")
    new.write_text(text, encoding="utf-8", newline="")
    old.unlink()  # our own launcher file under the old name, not user data
    return True


def autostart_content(command: list[str], system: str | None = None) -> str:
    system = system or platform_key()
    if system == "windows":
        quoted = " ".join(f'"{c}"' for c in command)
        return f'@echo off\r\nstart "" /min {quoted}\r\n'
    if system == "macos":
        args = "".join(f"<string>{c}</string>" for c in command)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
            '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict>'
            f"<key>Label</key><string>{APP_ID}</string><key>ProgramArguments</key><array>{args}</array>"
            "<key>RunAtLoad</key><true/></dict></plist>\n"
        )
    exec_line = " ".join(f'"{c}"' if " " in c else c for c in command)
    return f"[Desktop Entry]\nType=Application\nName=Ellipix\nExec={exec_line}\nX-GNOME-Autostart-enabled=true\n"


def set_autostart(enabled: bool, command: list[str], system: str | None = None, home: Path | None = None) -> Path:
    f = autostart_file(system, home)
    if enabled:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(autostart_content(command, system), encoding="utf-8", newline="")
    elif f.exists():
        f.unlink()  # our own launcher file, not user data
    old = autostart_file(system, home, "RotaHQ")
    if old != f and old.is_file():
        old.unlink()  # the same launcher file under the name before the rename
    return f


def scheduled_tasks_csv() -> str:
    """Windows Task Scheduler's verbose CSV list, read only (a query; nothing is changed), for "bring my computer's
    routines" (yerel/routines.py). '' on other systems or when it cannot be read."""
    tool = shutil.which("schtasks") if sys.platform == "win32" else None
    if not tool:
        return ""
    try:
        return (
            subprocess.run(  # noqa: S603 - a resolved program, fixed argv
                [tool, "/query", "/fo", "csv", "/v"],
                capture_output=True,
                text=True,
                encoding="oem",  # the console code page it writes in
                errors="replace",
                timeout=60,
                creationflags=0x0800_0000,  # no console window
                check=False,
                env=ortam.temiz(),
            ).stdout
            or ""
        )
    except (OSError, subprocess.SubprocessError):
        return ""


def gpu_name() -> str | None:
    """GPU name when an NVIDIA tool is present; silently None otherwise (no GPU is a normal case)."""
    tool = shutil.which("nvidia-smi")
    if not tool:
        return None
    try:
        out = subprocess.run(  # noqa: S603
            [tool, "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
            env=ortam.temiz(),
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return out.splitlines()[0] if out else None
