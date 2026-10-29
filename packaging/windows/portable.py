"""Build the portable Windows package: Python's official embeddable package + the desk, nothing to install.

    python packaging/windows/portable.py [--arch amd64|arm64] [--out build/portable] [--cache DIR] [--zip]

Result: <out>/Ellipix/ with Ellipix.cmd (double-click: starts the desk and the local MCP server on 127.0.0.1:7798,
opens the browser), Ellipix-Baglan.cmd (connects Claude Code / Codex / Cursor, offers the experience pack),
python/ (embedded: pinned, SHA256-checked python.org download, plus the MCP server's wheels from uv.lock with their
hashes in python/Lib/site-packages), node/ (node.exe from nodejs.org, pinned and SHA256-checked: runs the connect
command, the pack installer and the pack's hooks), app/ (desk + Radar + MCP code) and packages/ (connect +
experience pack). The person installs nothing: no Python, no Node, no uv, no admin rights. Their data goes to the
usual per-user folder, never into the package folder, so a new package (update, docs/updates.md) replaces the folder
and keeps the data. Building needs uv on PATH (it reads uv.lock).

markitdown (Word/PDF text) is not bundled: the desk says honestly that documents are read as plain text.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PYTHON_VERSION = "3.14.8"  # 30 Sep 2026; pinned, bump together with the hashes below
# SHA256 from python.org's release files API (release 1126), checked before anything is unpacked.
EMBED = {
    "amd64": ("python-3.14.8-embed-amd64.zip", "a93abe456ab01bd96d7a085b3cdb6566b3063f4241360d114142fbdb07f0a310"),
    "arm64": ("python-3.14.8-embed-arm64.zip", "155be84ccb57c6331cf0e39001c78a1dfac3be62f403f3ff5f2e29b80dda7ebe"),
}
BASE_URL = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/"
NODE_VERSION = "24.21.0"  # LTS, 7 Sep 2026; SHA256 from nodejs.org/dist/v24.21.0/SHASUMS256.txt
NODE = {
    "amd64": ("node-v24.21.0-win-x64.zip", "158f7685b44de51f6c0df1d153526cbcd3e1bc739a8dfc607721cef75de9e541"),
    "arm64": ("node-v24.21.0-win-arm64.zip", "8779b1bde1d39f8d420e3b57aa657b39891af434d3de44a919044cec06785921"),
}
NODE_URL = f"https://nodejs.org/dist/v{NODE_VERSION}/"
UV_PLATFORM = {"amd64": "x86_64-pc-windows-msvc", "arm64": "aarch64-pc-windows-msvc"}
# what the desk needs at run time (apps/desk + apps/radar), without tests, browser tests and build leftovers
APPS = ("desk", "radar")
# connect + experience pack (first run reads deneyim/starter). #415 G-06: the method parts (packages/yontem) and the
# packs' method text stay on the server; an agent gets one step at a time (apps/api rota_api.yontem)
PACKAGES = ("connect", "deneyim")
# T16 (#451, #457, #415 G-06): what of each paid pack ships, so the desk runs its code steps, its gates and the X desk
# itself: paket.json, scripts/ (bytecode) and the data files the scripts read. Never SKILL.md, README, the method's
# references (.md) or the exams (evals/); a pack still opens only from the server's signed licence.
USTALIK = REPO / "packages" / "ustalik"
USTALIK_PARCA = ("paket.json", "scripts", "references/*.json")
SKIP_DIRS = {"tests", "e2e", "node_modules", "__pycache__", ".pytest_cache", "test-results"}
LAUNCHER = (
    "@echo off\r\n"
    "rem Ellipix: double-click to open your desk. Nothing is installed; your data stays in your user folder.\r\n"
    'start "" "%~dp0python\\pythonw.exe" "%~dp0app\\desk\\cli.pyc" start %*\r\n'
)
CONNECT = (
    "@echo off\r\n"
    "rem Ellipix: connect your agent (Claude Code, Codex, Cursor). Shows what it will write and asks first.\r\n"
    "chcp 65001 >nul\r\n"
    '"%~dp0python\\python.exe" "%~dp0app\\desk\\cli.pyc" connect --lang tr %*\r\n'
    "set rc=%errorlevel%\r\n"
    "pause\r\n"
    "exit /b %rc%\r\n"
)
UNDO = (
    "@echo off\r\n"
    "rem Ellipix: take the experience pack back out of your agent (its files go to an archive, nothing is deleted).\r\n"
    "chcp 65001 >nul\r\n"
    '"%~dp0python\\python.exe" "%~dp0app\\desk\\cli.pyc" connect --uninstall-pack %*\r\n'
    "set rc=%errorlevel%\r\n"
    "pause\r\n"
    "exit /b %rc%\r\n"
)


LEGACY = "RotaHQ"  # the product's name before the rename (0.3.x)


def app_licence() -> str:
    """The downloaded app's licence (owner decision 28 Oct): PolyForm Noncommercial 1.0.0, licensor Ellipix (#738)."""
    text = (REPO / "packaging" / "LICENSE-APP.md").read_text(encoding="utf-8").rstrip()
    return text + "\n\nRequired Notice: Copyright (c) 2026 Ellipix\n"


def zip_package(root: Path, base: str) -> Path:
    """<base>.zip of the package. The folder inside keeps the name before the rename: a 0.3.x desk's updater opens
    <zip>/RotaHQ/ and nothing else (update.py apply of that version); this version's updater takes either."""
    out = Path(base + ".zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(root.rglob("*")):
            z.write(p, f"{LEGACY}/{p.relative_to(root).as_posix()}")
    return out


class ChecksumMismatch(Exception):
    pass


def fetch(name: str, sha256: str, cache: Path, base: str = BASE_URL) -> bytes:
    """The pinned file from python.org / nodejs.org (or the cache), only if its SHA256 matches."""
    cached = cache / name
    hit = cached.is_file()
    if hit:
        data = cached.read_bytes()
    else:
        with urllib.request.urlopen(base + name, timeout=300) as r:  # noqa: S310 - fixed https hosts
            data = r.read()
    got = hashlib.sha256(data).hexdigest()
    if got != sha256:
        raise ChecksumMismatch(f"{name}: sha256 {got} != pinned {sha256}")
    if not hit:  # a cache hit is never rewritten: a parallel build reading it would see a half-written file
        cache.mkdir(parents=True, exist_ok=True)
        tmp = cached.with_name(f"{name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_bytes(data)
        os.replace(tmp, cached)
    return data


def _pth(python: Path) -> None:
    """The embedded interpreter reads only the paths in its ._pth file: add the desk and the Radar code."""
    pth = next(python.glob("python3*._pth"))
    lines = [x for x in pth.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
    # pywin32 (the MCP SDK imports it on Windows) has its own .pth, which an embedded interpreter does not read
    site = [r"Lib\site-packages", r"Lib\site-packages\win32", r"Lib\site-packages\win32\lib"]
    extra = [*site, r"Lib\site-packages\pythonwin", r"..\app\desk", r"..\app\radar", r"..\app\mcp"]
    pth.write_text("\n".join([*lines, *extra]) + "\n", encoding="utf-8")


def _wheels(python: Path, arch: str) -> None:
    """The MCP server's dependencies exactly as pinned in uv.lock; uv checks every wheel against its lock hash."""
    req = subprocess.run(  # noqa: S603 - fixed argv, the builder's own uv
        ["uv", "export", "--package", "rota-mcp", "--no-dev", "--no-emit-workspace", "--frozen", "--no-header",  # noqa: S607
         "--no-annotate"],
        cwd=REPO, check=True, capture_output=True, text=True,
    ).stdout  # fmt: skip
    site = python / "Lib" / "site-packages"
    site.mkdir(parents=True)
    reqfile = site / "ellipix-mcp-requirements.txt"  # stays in the package: what is inside, for audits
    reqfile.write_text(req, encoding="utf-8")
    py = ".".join(PYTHON_VERSION.split(".")[:2])
    subprocess.run(  # noqa: S603 - fixed argv, the builder's own uv
        ["uv", "pip", "install", "--quiet", "--target", str(site), "--no-deps", "--require-hashes",  # noqa: S607
         "--only-binary", ":all:", "--python-platform", UV_PLATFORM[arch], "--python-version", py, "-r", str(reqfile)],
        cwd=REPO, check=True,
    )  # fmt: skip
    shutil.rmtree(site / "bin", ignore_errors=True)  # console scripts, not used


def _node(root: Path, arch: str, cache: Path) -> None:
    """node.exe and its licence only: the connect command, the pack installer and its hooks need nothing else."""
    name, sha = NODE[arch]
    with zipfile.ZipFile(io.BytesIO(fetch(name, sha, cache, NODE_URL))) as z:
        (root / "node").mkdir()
        for want in ("/node.exe", "/LICENSE"):
            member = next(n for n in z.namelist() if n.endswith(want) and n.count("/") == 1)
            (root / "node" / want[1:]).write_bytes(z.read(member))


def build(out: Path, arch: str = "amd64", cache: Path | None = None, embed_zip: bytes | None = None) -> Path:
    name, sha = EMBED[arch]
    cache = cache or out / "_cache"
    data = embed_zip if embed_zip is not None else fetch(name, sha, cache)
    if embed_zip is not None and hashlib.sha256(data).hexdigest() != sha:
        raise ChecksumMismatch(f"{name}: given bytes do not match the pinned sha256")
    root = out / "Ellipix"
    if root.exists():
        shutil.rmtree(root)  # our own build output, rebuilt from the repository every time
    python = root / "python"
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(python)
    _pth(python)
    _wheels(python, arch)
    _node(root, arch, cache)
    kod(root)
    for name, text in (
        ("Ellipix.cmd", LAUNCHER),
        ("Ellipix-Baglan.cmd", CONNECT),
        ("Ellipix-Paketi-Geri-Al.cmd", UNDO),
    ):
        (root / name).write_bytes(text.encode("ascii"))
        # the same file under the name before the rename: a 0.3.x desk updates itself only into a package that has
        # RotaHQ.cmd, and moves only the parts it knows (apps/desk/yerel/update.py PACKAGE_PARTS of that version)
        (root / name.replace("Ellipix", LEGACY)).write_bytes(text.encode("ascii"))
    (root / "LICENSE").write_text(app_licence(), encoding="utf-8", newline="\n")  # the app's own licence (28 Oct)
    shutil.copy2(REPO / "THIRD-PARTY-NOTICES", root / "THIRD-PARTY-NOTICES")  # the shipped components' licences (#310)
    readme = (Path(__file__).parent / "BENI-OKU.txt").read_text(encoding="utf-8")
    (root / "BENI-OKU.txt").write_bytes(readme.replace("\n", "\r\n").encode("utf-8-sig"))  # Notepad-friendly
    if _runs_here(arch):
        # bytecode made by the package's own interpreter: the first double-click does not compile ~60 MB of code
        py = [str(python / "python.exe"), "-I", "-m", "compileall", "-q", "-j", "0"]
        subprocess.run([*py, str(python / "Lib")], check=True)  # noqa: S603 - our own interpreter
    bytecode_only(root, ["app", "packages/ustalik"], arch)
    meta = {
        "surum": version(),
        "python": PYTHON_VERSION,
        "node": NODE_VERSION,
        "arch": arch,
    }  # the updater reads this (docs/updates.md)
    (root / "surum.json").write_text(json.dumps(meta), encoding="utf-8")
    return root


def kod(root: Path) -> Path:
    """The code layout of an install (app/ + packages/), as sources; build() turns ours into bytecode afterwards.
    Tests start a desk from this layout to see what an installed desk finds (tests/test_kurulu_paket.py, e2e
    bos-urun.spec.mjs)."""
    for app in APPS:
        shutil.copytree(REPO / "apps" / app, root / "app" / app, ignore=_skip)
    for src in (REPO / "apps" / "mcp" / "src" / "rota_mcp", REPO / "packages" / "shared" / "src" / "rota_shared"):
        shutil.copytree(src, root / "app" / "mcp" / src.name, ignore=_skip)
    for pkg in PACKAGES:  # deneyim/server is the server-side research method: never shipped (#51)
        shutil.copytree(REPO / "packages" / pkg, root / "packages" / pkg, ignore=lambda d, n: _skip(d, n) | {"server"})
    ustalik(root / "packages" / "ustalik")
    return root


def ustalik(out: Path) -> None:
    """Each pack's running parts (USTALIK_PARCA) and the marker that tells the pack loader it is an install.
    The packs are not in every checkout (the public mirror leaves them out): then the install has no packs folder."""
    if not USTALIK.is_dir():
        return
    for pk in sorted(d for d in USTALIK.iterdir() if (d / "paket.json").is_file()):
        for parca in USTALIK_PARCA:
            for f in sorted(pk.glob(parca)):
                hedef = out / pk.name / f.relative_to(pk)
                if f.is_dir():
                    shutil.copytree(f, hedef, ignore=_skip)
                else:
                    hedef.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, hedef)
    (out / "KURULUM.json").write_text(json.dumps({"bicim": 1, "yontem": "sunucuda"}) + "\n", encoding="utf-8")


def _runs_here(arch: str) -> bool:
    return platform.machine().lower() in {"amd64": ("amd64", "x86_64"), "arm64": ("arm64", "aarch64")}[arch]


def bytecode_only(root: Path, own: list[str], arch: str) -> None:
    """Defter #310: our own code ships as .pyc for the bundled Python only, no .py sources; vendor code (python/, the
    wheels in python/Lib/site-packages, node/) stays as it is. Legacy layout (x.pyc beside where x.py was), which the
    interpreter imports without the source. Another architecture's build compiles with the same Python version
    via uv."""
    py = (
        [str(root / "python" / "python.exe")]
        if _runs_here(arch)
        else ["uv", "run", "--no-project", "--python", PYTHON_VERSION, "python"]
    )
    for rel in own:
        d = root / rel
        if not d.is_dir():  # packages/ustalik is absent in a checkout without the packs
            continue
        subprocess.run([*py, "-I", "-m", "compileall", "-q", "-b", "-j", "0", str(d)], check=True)  # noqa: S603 - fixed argv
        for f in d.rglob("*.py"):
            if f.with_suffix(".pyc").is_file():
                f.unlink()
        for c in [c for c in d.rglob("__pycache__") if c.is_dir()]:
            shutil.rmtree(c)


def _skip(d: str, names: list[str]) -> set[str]:
    return SKIP_DIRS & set(names)


def version() -> str:
    import tomllib

    meta = tomllib.loads((REPO / "packaging" / "uv" / "pyproject.toml").read_text(encoding="utf-8"))
    return str(meta["project"]["version"])


def size_mb(folder: Path) -> float:
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) / 1e6


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arch", choices=sorted(EMBED), default="amd64")
    ap.add_argument("--out", default=str(REPO / "build" / "portable"))
    ap.add_argument("--cache")
    ap.add_argument("--zip", action="store_true", help="also write Ellipix-<version>-windows-<arch>.zip")
    ap.add_argument("--manifest", metavar="BASE_URL", help="with --zip: write surum.json for BASE_URL/<zip name>")
    ap.add_argument("--notes-tr", default="", help="release notes in Turkish (surum.json)")
    ap.add_argument("--notes-en", default="", help="release notes in English (surum.json)")
    ap.add_argument("--kod", metavar="OUT", help="only the code layout into OUT/Ellipix (no Python, no Node; tests)")
    a = ap.parse_args()
    if a.kod:
        hedef = Path(a.kod) / "Ellipix"
        if hedef.exists():
            ap.error(f"{hedef} exists; give an empty folder")
        print(kod(hedef))  # noqa: T201
        return 0
    root = build(Path(a.out), a.arch, Path(a.cache) if a.cache else None)
    print(f"{root}  {size_mb(root):.1f} MB (python {size_mb(root / 'python'):.1f} MB)")  # noqa: T201
    if a.zip:
        z = zip_package(root, str(Path(a.out) / f"Ellipix-{version()}-windows-{a.arch}"))
        print(z)  # noqa: T201
        if a.manifest:
            m = manifest(Path(z), a.manifest, a.arch, {"tr": a.notes_tr, "en": a.notes_en})
            print(m, json.loads(m.read_text(encoding="utf-8"))["paket"])  # noqa: T201
    return 0


def manifest(z: Path, base_url: str, arch: str, notes: dict[str, str]) -> Path:
    """surum.json beside the zip: what the desk's update channel reads (apps/desk/yerel/update.py). No secrets."""
    if not base_url.startswith("https://"):
        raise ValueError("the release address must be https")
    # Turkish dotless i, s-cedilla, g-breve passed through a Windows code page arrive as the Latin-1 letters at the same
    # byte (y-acute, thorn, eth): 0.3.0 shipped them to every desk (owner 26 Oct)
    if any(c in "\u00fd\u00fe\u00f0\u00dd\u00de\u00d0" for c in "".join(notes.values())):
        raise ValueError("release notes carry broken Turkish letters: pass them as UTF-8")
    data = z.read_bytes()
    m = {
        "surum": version(),
        "tarih": dt.date.today().isoformat(),
        "notlar": notes,
        "paket": {
            f"windows-{arch}": {
                "url": f"{base_url.rstrip('/')}/{z.name}",
                "sha256": hashlib.sha256(data).hexdigest(),
                "boyut": len(data),
            }
        },
    }
    out = z.parent / "surum.json"
    out.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    sys.exit(main())
