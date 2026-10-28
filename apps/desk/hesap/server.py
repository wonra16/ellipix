"""Ellipix desk with the account page: the desk server (apps/desk/server.py) plus the WS-7 edge
(cloud account link, folder import, backup/restore, radar profile, admin health).

A thin launcher: the desk itself answers the account and admin routes (``Handler.account``, ``hesap/routes.py``);
this file adds the Account page's script through the desk's mount point (``PAGE_SCRIPTS``), opens a clean
computer on an empty data folder and keeps the hourly backup.
``--data`` (``ROTA_DATA_DIR``) picks the data folder; default = the local runtime's
(``%LOCALAPPDATA%\\Ellipix\\veri``, ``~/Library/Application Support/Ellipix/veri``, ``~/.local/share/ellipix/veri``).

    python apps/desk/hesap/server.py [--data <folder>] [--port 7870] [--api http://127.0.0.1:7777]

Who is the person: the desk's own rule (``pano_core/kimlik.py``, WS-1): the HttpOnly + SameSite=Strict cookie a
real browser page load receives (audit fix K1); a script without it is an agent.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import threading
import time
from types import ModuleType

HERE = os.path.dirname(os.path.abspath(__file__))
DESK = os.path.dirname(HERE)
if os.path.dirname(DESK) not in sys.path:  # import as package "desk.hesap" without installing
    sys.path.insert(0, os.path.dirname(DESK))

from desk.hesap import backup, cloud_link  # noqa: E402

SCRIPT = "/v2/bolumler/hesap.js"


def load_desk() -> ModuleType:
    name = "rota_desk_server"
    if name in sys.modules:
        return sys.modules[name]
    src = os.path.join(DESK, "server.py")  # in a package only server.pyc ships (#310)
    spec = importlib.util.spec_from_file_location(name, src if os.path.exists(src) else src + "c")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


desk = load_desk()
if SCRIPT not in desk.PAGE_SCRIPTS:  # the Account page, through the desk's mount point
    desk.PAGE_SCRIPTS.append(SCRIPT)


def default_data() -> str:
    return os.path.join(cloud_link.config_dir(), "veri")


def ensure_data(data: str) -> str:
    """A fresh install gets an empty workspace (the person's own, filled by folder import or a backup)."""
    data = os.path.realpath(data)
    if not os.path.isfile(os.path.join(data, "KOPYA.json")):
        os.makedirs(os.path.join(data, "veri"), exist_ok=True)
        with open(os.path.join(data, "KOPYA.json"), "w", encoding="utf-8") as f:
            json.dump({"kind": "owner", "kaynak": "bos", "date": time.strftime("%Y-%m-%dT%H:%M:%S")}, f)
    return data


def auto_backups(data: str, stop: threading.Event) -> None:
    while not stop.is_set():
        try:
            if os.path.isfile(os.path.join(data, "veri", "projeler.json")):
                backup.auto_backup(data)
        except (OSError, backup.BackupError) as e:  # e.g. over the backup limit: the desk keeps running
            print(f"auto backup failed: {e}", file=sys.stderr, flush=True)
        stop.wait(3600)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Ellipix desk with the account page")
    ap.add_argument("--data", default=os.environ.get("ROTA_DATA_DIR") or default_data())
    ap.add_argument("--port", type=int, default=int(os.environ.get("ROTA_PORT", "7870")))
    ap.add_argument("--host", default=os.environ.get("ROTA_HOST", "127.0.0.1"))
    ap.add_argument(
        "--origin", action="append", default=[o for o in os.environ.get("ROTA_ORIGINS", "").split(",") if o]
    )
    ap.add_argument(
        "--api",
        default=os.environ.get("ROTA_IMPORT_API", ""),
        help="a desk already running on this computer, for live views on folder import (one GET)",
    )
    a = ap.parse_args(argv)
    data = ensure_data(a.data)
    desk.configure(data, a.port, tuple(a.origin))
    link = desk.window_link(a.host, a.port)  # G3: the person's folder: the cookie only with the one-time link
    desk.CFG["api"] = a.api  # folder import's live views (hesap/routes.py reads it from the desk's call)
    stop = threading.Event()
    threading.Thread(target=auto_backups, args=(data, stop), daemon=True).start()
    srv = desk.Server((a.host, a.port), desk.Handler)
    print(f"Ellipix on http://127.0.0.1:{a.port}/v2  (veri: {data})", flush=True)
    if link:
        print(f"Open your desk (one-time link, 2 minutes): {link}", flush=True)
    try:
        srv.serve_forever()
    finally:
        stop.set()


if __name__ == "__main__":
    main()
