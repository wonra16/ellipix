"""ellipix (or its old name, rotahq): run the desk on your own computer.

    ellipix start [--data DIR] [--port N] [--no-browser]   start in the background and open the browser
    ellipix stop | open | status
    ellipix repair                                         a half-finished import/restore: put the last whole copy back
    ellipix doctor [--fresh]                               health checks (cached 10 min)
    ellipix backup | yedek                                 dated backup: <data>/yedekler/ellipix-<time>.ellipix
    ellipix restore | geri-yukle FILE                      put a backup back (desk stopped; current data moved aside)
    ellipix folder [PATH]                                  pick and index your work folder (private)
    ellipix autostart on|off                               start at login (per-user, no admin)
    ellipix update check|apply|rollback                    new version: backup first, rollback on failure
    ellipix migrate                                        run this version's data migrations (once each)
    ellipix connect [--client claude|codex|cursor] [...]   connect your agent to this desk's MCP server (asks first)

Everything stays on this computer; the server listens on 127.0.0.1 only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

# The desk folder holds server.py, web/ and yerel/; same layout in the repo and in the installed package.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rota_shared import ortam  # noqa: E402
from yerel import doctor as doctor_mod  # noqa: E402
from yerel import os_adapters, runtime, update, workspace  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="ellipix", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--data", help="data folder (remembered after start)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start")
    s.add_argument("--port", type=int)
    s.add_argument("--no-browser", action="store_true")
    for name in ("stop", "open", "status", "repair"):
        sub.add_parser(name)
    sub.add_parser("backup", aliases=["yedek"])
    r = sub.add_parser("restore", aliases=["geri-yukle"])
    r.add_argument("file")
    d = sub.add_parser("doctor")
    d.add_argument("--fresh", action="store_true")
    f = sub.add_parser("folder")
    f.add_argument("path", nargs="?")
    a = sub.add_parser("autostart")
    a.add_argument("state", choices=["on", "off"])
    u = sub.add_parser("update")
    u.add_argument("step", choices=["check", "apply", "rollback"])
    u.add_argument("--root", help="package folder (default: the one this program runs from)")
    u.add_argument("--manifest", help="release manifest address (default: ROTA_UPDATE_URL / config update_url)")
    sub.add_parser("migrate")
    sub.add_parser("connect", add_help=False)  # the rest goes to packages/connect (ellipix.mjs connect --help)
    args, extra = ap.parse_known_args(argv)
    if extra and args.cmd != "connect":
        ap.error(f"unrecognized arguments: {' '.join(extra)}")
    runtime.move_home()  # once after the rename: the old RotaHQ folder is copied to the Ellipix one (desk closed)
    data = runtime.data_dir(args.data)

    if args.cmd == "connect":
        return connect(data, extra)

    if args.cmd == "start":
        info = runtime.start(data, args.port)
        if args.data:
            runtime.save_config(data_dir=str(data))
        print(("Already running: " if info["already"] else "Ellipix is running: ") + info["url"])
        if not args.no_browser:  # the person's cookie comes only with the starter's one-time ticket (Tur 2a)
            os_adapters.open_browser(runtime.signed_in_url(data, info, port=args.port))
        return 0
    if args.cmd == "stop":
        print("stopped" if runtime.stop(data) else "not running")
        return 0
    if args.cmd == "repair":
        print(json.dumps(runtime.repair(data), ensure_ascii=False))
        return 0
    if args.cmd in ("open", "status"):
        st = runtime.running(data)
        if not st:
            print("not running (ellipix start)")
            return 1
        print(st["url"])
        if args.cmd == "open":  # only the starter holds the window key: the desk starts again to sign the person in
            os_adapters.open_browser(runtime.signed_in_url(data, st))
        return 0
    if args.cmd == "doctor":
        rep = doctor_mod.doctor(data, fresh=args.fresh)
        for c in rep["checks"]:
            print(f"{'ok ' if c['ok'] else 'NO '} {c['ad']:<16} {c['detay']}")
        return 0 if rep["ok"] else 1
    if args.cmd in ("backup", "yedek", "restore", "geri-yukle"):
        return backup_cmd(data, getattr(args, "file", None))
    if args.cmd == "folder":
        chosen = args.path or workspace.choose_folder()
        if not chosen:
            print("no folder chosen; pass a path: ellipix folder <path>")
            return 1
        root = workspace.validate_folder(chosen)
        index = workspace.build_index(root, data, workspace.load_index(data))
        runtime.save_config(work_folder=str(root))
        print(json.dumps({"root": str(root), "files": len(index["files"]), "reader": index["reader"]}))
        if index["reader_warning"]:
            print(index["reader_warning"])
        return 0
    if args.cmd == "migrate":
        print(json.dumps({"ran": update.migrate(data), "veri_surumu": update.data_version(data)}))
        return 0
    if args.cmd == "update":
        if args.step == "check":
            print(json.dumps(update.check(), ensure_ascii=False))
            return 0
        if args.step == "rollback":
            print(json.dumps(update.rollback(), ensure_ascii=False))
            return 0
        root = Path(args.root) if args.root else update.package_root()
        url = args.manifest or update.manifest_url()
        if root is None or not url:
            print("update needs the portable package and a manifest address (docs/updates.md)")
            return 1
        try:
            print(json.dumps(update.apply(root, data, url), ensure_ascii=False))
        except (update.UpdateError, OSError, ValueError, KeyError) as e:
            update._status(asama="hata", hata=str(e)[:300])
            print(f"update stopped before anything changed: {e}")
            return 1
        return 0
    if args.cmd == "autostart":
        target = os_adapters.set_autostart(
            args.state == "on", [sys.executable, str(Path(__file__).resolve()), "start", "--no-browser"]
        )
        print(f"autostart {args.state}: {target}")
        return 0
    return 2


def backup_cmd(data: Path, restore_from: str | None) -> int:
    """Y5: a dated backup in the same format the desk's own Settings > Backup reads (manifest + SHA-256 per file), and
    the way back. Restoring never deletes: the current data goes aside to <data>.onceki-<time> (hesap/backup.py)."""
    from hesap import backup  # noqa: PLC0415 - the desk's backup format, one place

    try:
        if restore_from is None:
            folder = Path(backup.backup_dir(str(data)))
            folder.mkdir(parents=True, exist_ok=True)
            out = folder / f"ellipix-{dt.datetime.now():%Y%m%d-%H%M%S}.ellipix"
            tmp = out.with_suffix(".tmp")
            tmp.write_bytes(backup.build(backup.folder_files(str(data))))
            tmp.replace(out)  # a half-written backup never carries the real name
            print(out)
            print(f'restore: ellipix --data "{data}" restore "{out}"')
            return 0
        if runtime.running(data):  # files swapped under a running desk would be overwritten by it
            print("Ellipix is running on this folder: close it first (ellipix stop), then restore.")
            return 1
        with open(restore_from, "rb") as f:
            res = backup.restore(str(data), f)
    except backup.BackupError as e:
        print(f"backup error: {e}")
        return 1
    except OSError as e:
        print(f"backup error: {e.strerror or e}")
        return 1
    print(json.dumps({"dosya": res["dosya"], "yedek_tarihi": res["yedek_tarihi"], "onceki": res["onceki"]}))
    return 0


# AGENTS.md / CLAUDE.md belong to the work folder; until one is chosen the pack installs the rest
NO_FOLDER_PACK = "skill,agent,hook,memory,tool,doc"


def _imported_folder(data: Path) -> str | None:
    """The work folder the person chose on the desk's Account page (hesap/importer.py records it as kok)."""
    try:
        return str(json.loads((data / "aktarma.json").read_text(encoding="utf-8"))["kok"])
    except (OSError, ValueError, KeyError):
        return None


def connect(data: Path, extra: list[str]) -> int:
    """The connect command of packages/connect, run by the package's own node.exe against this desk's MCP server."""
    root = Path(__file__).resolve().parents[2]  # the package folder (or the repository)
    script = root / "packages" / "connect" / "bin" / "ellipix.mjs"
    bundled = root / "node" / "node.exe"
    node = str(bundled) if bundled.is_file() else shutil.which("node")
    words = json.loads((Path(__file__).parent / "messages.json").read_text(encoding="utf-8"))
    say = words["tr" if "tr" in extra else "en"]
    if not node or not script.is_file():
        print(say["baglan_yok"])
        return 1
    if "--uninstall-pack" in extra:
        return subprocess.call([node, str(script), "connect", *extra], env=ortam.temiz(kendi=True))  # noqa: S603
    info = runtime.start(data)
    if not info.get("mcp_url") or not runtime.wait_mcp(info):
        print(f"MCP server did not start: {data / 'ellipix-mcp.log'}")
        return 1
    folder = runtime.read_config().get("work_folder") or _imported_folder(data)
    cmd = [node, str(script), "connect", "--local", info["mcp_url"], *extra]
    if not folder or not Path(folder).is_dir():
        folder = None
        cmd += ["--pack-only", NO_FOLDER_PACK]
        print(say["baglan_klasor_yok"], flush=True)
    runtime.install_bin(root)  # Tur 2a: the entry runs the launcher from <platform home>/bin (no key, no port in it)
    env = {  # d9: the launcher (and the claude CLI it runs) never sees an API key or token of this process
        **ortam.temiz(kendi=True),
        "ROTA_LOCAL_TOKEN": runtime.local_token(),  # only to check the MCP server answers; never written into an entry
        "ROTA_PLATFORM_HOME": str(runtime.platform_home()),
        "ELLIPIX_MEMORY_DIR": str(runtime.memory_dir(data)),
    }
    if bundled.is_file():
        undo = root / "Ellipix-Paketi-Geri-Al.cmd"  # a package a 0.3.x desk updated itself into has the old name only
        env["ELLIPIX_UNDO"] = str(undo if undo.is_file() else root / "RotaHQ-Paketi-Geri-Al.cmd")
    return subprocess.call(cmd, cwd=folder or str(Path.home()), env=env)  # noqa: S603 - our own script


if __name__ == "__main__":
    raise SystemExit(main())
