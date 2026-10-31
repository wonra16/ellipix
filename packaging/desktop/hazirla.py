"""Stage what the desktop app bundles, after `python packaging/windows/portable.py` (and dogrula.py) ran.

    python packaging/desktop/hazirla.py [--root build/portable/Ellipix]

- build/desktop/ui: the app's own pages (ui/) plus the desk's fonts.css and karakter.js (one look, one mascot)
- <root>/app/masaustu: the helper the window runs (masaustu.py) and the verified component list (bilesenler.json)
Then: cd packaging/desktop && npm ci && npx tauri build
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WEB = REPO / "apps" / "desk" / "web"


def stage(root: Path) -> None:
    m = json.loads((HERE / "bilesenler.json").read_text(encoding="utf-8"))
    if "paket" not in m:
        raise SystemExit("bilesenler.json has not been verified yet: run packaging/desktop/dogrula.py first")
    surum = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    if m["paket"].get("surum") != surum:  # the list of the last release must not ship with this one
        raise SystemExit(
            f"bilesenler.json is for {m['paket'].get('surum')}, this is {surum}: run dogrula.py on this package"
        )
    ui = REPO / "build" / "desktop" / "ui"
    if ui.exists():
        shutil.rmtree(ui)  # our own build output
    shutil.copytree(HERE / "ui", ui)
    for name in ("fonts.css", "karakter.js"):
        shutil.copy2(WEB / name, ui / name)
    app = root / "app" / "masaustu"
    app.mkdir(parents=True, exist_ok=True)
    for name in ("masaustu.py", "bilesenler.json"):
        shutil.copy2(HERE / name, app / name)
    if (root / "python" / "python.exe").is_file():  # Windows: the helper ships as .pyc too (#310)
        sys.path.insert(0, str(REPO / "packaging" / "windows"))
        import portable

        portable.bytecode_only(
            root, ["app/masaustu"], "arm64" if "arm" in portable.platform.machine().lower() else "amd64"
        )
    print(ui, app)  # noqa: T201


def linux_root() -> Path:
    """Linux: the desk's code without a bundled interpreter (the system python3 runs it; the desk is stdlib only).
    shortcut: no agent bridge on Linux yet (its wheels are per-Python-version); bundle a venv when Linux users ask."""
    sys.path.insert(0, str(REPO / "packaging" / "windows"))
    import portable

    root = REPO / "build" / "linux" / "Ellipix"
    if root.exists():
        shutil.rmtree(root)  # our own build output
    portable.kod(root)  # owner 29 Oct: the same layout as Windows (shared code, skills, helper agents, packs)
    (root / "LICENSE").write_text(portable.app_licence(), encoding="utf-8", newline="\n")
    shutil.copy2(REPO / "THIRD-PARTY-NOTICES", root / "THIRD-PARTY-NOTICES")
    return root


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(REPO / "build" / "portable" / "Ellipix"))
    ap.add_argument("--linux", action="store_true", help="stage build/linux/Ellipix (system python3, no bridge)")
    ap.add_argument("--zip", action="store_true", help="then write the update zip of the staged root (Windows)")
    ap.add_argument("--manifest", metavar="BASE_URL", help="with --zip: write surum.json for BASE_URL/<zip name>")
    ap.add_argument("--notes-tr", default="")
    ap.add_argument("--notes-en", default="")
    a = ap.parse_args()
    root = linux_root() if a.linux else Path(a.root)
    stage(root)
    if a.zip:  # the update zip must carry app/masaustu, or an installed app loses its window helper on update
        sys.path.insert(0, str(REPO / "packaging" / "windows"))
        import portable

        arch = "arm64" if "arm" in portable.platform.machine().lower() else "amd64"
        z = portable.zip_package(root, str(root.parent / f"Ellipix-{portable.version()}-windows-{arch}"))
        print(z)  # noqa: T201
        if a.manifest:
            print(portable.manifest(z, a.manifest, arch, {"tr": a.notes_tr, "en": a.notes_en}))  # noqa: T201
