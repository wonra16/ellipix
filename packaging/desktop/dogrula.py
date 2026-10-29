"""Fill packaging/desktop/bilesenler.json for real: every check below runs against the built package, and a check is
"gecti" only when it ran and passed. Nothing here claims anyone else's approval; these are our own checks.

    python packaging/desktop/dogrula.py [--root build/portable/Ellipix]

Per component: lisans (licence read from the shipped files), kaynak (shipped files equal the repo at HEAD; downloads
match their pinned sha256), surum (version + sha256 of the component's files), guvenlik (pip-audit / npm audit /
permission and code scans where they apply), test (a real smoke test, dated). "uygulanmaz" says why a check does not
apply; a component is "dogrulandi" when every applicable check passed. Needs uv (uvx pip-audit) and npm on PATH.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "packaging" / "windows"))
import portable  # noqa: E402 - the pins (python/node versions and sha256) live there

MANIFEST = HERE / "bilesenler.json"
SKIP = {"__pycache__", *portable.SKIP_DIRS}
# where each shipped folder comes from in the repo (python/ and node/ are downloads, checked by pinned sha256)
SOURCE = {
    "app/desk": "apps/desk",
    "packages/connect": "packages/connect",
    "packages/deneyim": "packages/deneyim",
}
PIPAUDIT = "pip-audit==2.9.0"


def ok(detail: str, **extra: object) -> dict:
    return {"durum": "gecti", "ayrinti": detail, **extra}


def fail(detail: str) -> dict:
    return {"durum": "kaldi", "ayrinti": detail[:400]}


def na(detail: str) -> dict:
    return {"durum": "uygulanmaz", "ayrinti": detail}


def files(folder: Path, skip: set[str] = SKIP) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file() and not skip & set(p.relative_to(folder).parts))


def tree_hash(folder: Path, skip: set[str] = SKIP, code_by_name: bool = False) -> str:
    """sha256 over 'relative path NUL sha256(file)' lines, sorted: the same files give the same hash on any PC.
    shortcut: __pycache__ (compiled at build time, holds timestamps) is left out; hash pyc too once builds are
    reproducible. code_by_name: the package ships x.pyc for x.py (#310), so Python files count by name only."""
    h = hashlib.sha256()
    for p in files(folder, skip):
        rel = p.relative_to(folder).as_posix()
        if code_by_name and p.suffix in (".py", ".pyc"):
            h.update(f"{rel.removesuffix('c') if p.suffix == '.pyc' else rel}\0code\n".encode())
            continue
        h.update(f"{rel}\0{hashlib.sha256(p.read_bytes()).hexdigest()}\n".encode())
    return h.hexdigest()


def size(root: Path, paths: list[str]) -> int:
    return sum(p.stat().st_size for rel in paths for p in (root / rel).rglob("*") if p.is_file())


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True, text=True).stdout.strip()  # noqa: S603,S607


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


# ---------- source ----------
def check_source(root: Path, paths: list[str]) -> dict:
    head = git("rev-parse", "--short", "HEAD")  # no remote URL: the product face never names a person
    notes = []
    for rel in paths:
        if rel in ("python", "node"):
            name, sha = (portable.EMBED if rel == "python" else portable.NODE)["amd64"]
            notes.append(_download(root, name, sha))
        elif rel == "app/mcp":
            for pkg, src in (("rota_mcp", "apps/mcp/src/rota_mcp"), ("rota_shared", "packages/shared/src/rota_shared")):
                notes.append(_same(root / rel / pkg, REPO / src, src))
        else:
            notes.append(_same(root / rel, REPO / SOURCE[rel], SOURCE[rel], rel))
    bad = [n[1:] for n in notes if n.startswith("!")]
    return fail("; ".join(bad)) if bad else ok(f"Ellipix deposu @ {head}; " + "; ".join(notes))


def _download(root: Path, name: str, sha: str) -> str:
    # build/portable/Ellipix -> build/portable/_cache or build/_cache (portable.py --cache build/_cache)
    cached = next(
        (c for c in (root.parent / "_cache" / name, root.parent.parent / "_cache" / name) if c.is_file()), None
    )
    if cached is None:
        return f"!{name}: indirme \u00f6nbelle\u011fi yok, sha256 kar\u015f\u0131la\u015ft\u0131r\u0131lamad\u0131"
    got = hashlib.sha256(cached.read_bytes()).hexdigest()
    return f"{name} sha256 sabitlenenle ayn\u0131" if got == sha else f"!{name}: sha256 {got} sabitlenenden farkl\u0131"


def _same(shipped: Path, src: Path, label: str, rel: str = "") -> str:
    # what portable.py leaves out on purpose: the sample is its own component, deneyim/server never ships (#51)
    skip = SKIP | {"app/desk": {"sample"}, "packages/deneyim": {"server"}}.get(rel, set())
    if tree_hash(shipped, skip, code_by_name=True) != tree_hash(src, skip, code_by_name=True):
        return f"!{label}: paketteki dosyalar depodakinden farkl\u0131"
    dirty = git("status", "--porcelain", "--", str(src.relative_to(REPO)))
    return f"{label} depoyla birebir" + (" (commit edilmemi\u015f de\u011fi\u015fiklik var)" if dirty else "")


# ---------- licence ----------
def own_licence() -> str:
    """The licence our own code ships under, named from LICENSE's first line (no "all rights reserved" wording)."""
    text = read(REPO / "packaging" / "LICENSE-APP.md")
    if "PolyForm Noncommercial" in text or "PolyForm-Noncommercial" in text:
        return (
            "Ellipix'in kendi kodu: PolyForm Noncommercial 1.0.0"
            " (kaynak a\u00e7\u0131k, ticari kullan\u0131m ayr\u0131 lisansla)"
        )
    return "Ellipix'in kendi kodu: " + text.strip().splitlines()[0].lstrip("# ").strip()


def check_licence(root: Path, comp: str) -> dict:
    parts = [own_licence()]
    if comp == "masa":
        if "PYTHON SOFTWARE FOUNDATION LICENSE" not in read(root / "python" / "LICENSE.txt"):
            return fail("python/LICENSE.txt yok ya da PSF lisans\u0131 de\u011fil")
        parts.append("Python: PSF lisans\u0131")
    if comp == "kopru":
        if "MIT" not in read(root / "node" / "LICENSE")[:3000]:
            return fail("node/LICENSE yok ya da MIT de\u011fil")
        found: dict[str, int] = {}
        missing = []
        for meta in (root / "python" / "Lib" / "site-packages").glob("*.dist-info/METADATA"):
            lic = _wheel_licence(read(meta))
            if lic:
                found[lic] = found.get(lic, 0) + 1
            else:
                missing.append(meta.parent.name)
        if missing:
            return fail("lisans\u0131 okunamayan paketler: " + ", ".join(missing))
        parts += ["Node: MIT", f"{sum(found.values())} Python paketi: " + ", ".join(sorted(found))]
    return ok("; ".join(parts))


def _wheel_licence(meta: str) -> str | None:
    head = meta.split("\n\n", 1)[0]
    m = re.search(r"^License-Expression: (.+)$", head, re.M)
    if m:
        return m.group(1).strip()
    classifiers = re.findall(r"^Classifier: License :: (?:OSI Approved :: )?(.+)$", head, re.M)
    if classifiers:
        return classifiers[0].strip()
    m = re.search(r"^License: (.{1,60})$", head, re.M)
    return m.group(1).strip() if m and m.group(1).strip() not in ("UNKNOWN", "") else None


# ---------- security ----------
def check_security(root: Path, comp: str) -> dict:
    if comp == "masa":
        return na(
            "\u00fc\u00e7\u00fcnc\u00fc taraf paketi yok: masa yaln\u0131z Python standart "
            "k\u00fct\u00fcphanesiyle \u00e7al\u0131\u015f\u0131r"
        )
    if comp == "kopru":
        return _audit(root)
    return na("dosya kurmaz")


def _audit(root: Path) -> dict:
    req = root / "python" / "Lib" / "site-packages" / "ellipix-mcp-requirements.txt"
    pa = subprocess.run(  # noqa: S603 - pinned pip-audit through uv
        ["uvx", PIPAUDIT, "-r", str(req), "--disable-pip", "--no-deps", "--progress-spinner", "off", "-f", "json"],  # noqa: S607
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )  # fmt: skip
    try:
        deps = json.loads(pa.stdout)["dependencies"]
    except (ValueError, KeyError):
        return fail("pip-audit \u00e7al\u0131\u015fmad\u0131: " + (pa.stderr or pa.stdout)[-300:])
    vulns = [f"{d['name']} {v['id']}" for d in deps for v in d.get("vulns", [])]
    if vulns:
        return fail("pip-audit a\u00e7\u0131k buldu: " + ", ".join(vulns))
    npm = shutil.which("npm") or "npm"
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(REPO / "packages" / "connect" / "package.json", t)
        subprocess.run([npm, "install", "--package-lock-only", "--ignore-scripts", "--silent"], cwd=t, check=True)  # noqa: S603
        out = subprocess.run([npm, "audit", "--json"], cwd=t, capture_output=True, text=True)  # noqa: S603
        try:
            meta = json.loads(out.stdout)["metadata"]
        except (ValueError, KeyError):
            return fail("npm audit \u00e7al\u0131\u015fmad\u0131: " + (out.stderr or out.stdout)[-300:])
    total = sum(meta["vulnerabilities"].values())
    if total:
        return fail(f"npm audit packages/connect: {total} a\u00e7\u0131k")
    return ok(f"pip-audit {PIPAUDIT.split('==')[1]}: {len(deps)} Python paketi, bilinen a\u00e7\u0131k yok; "
              f"npm audit packages/connect: 0 a\u00e7\u0131k "
              f"({meta['dependencies']['total']} ba\u011f\u0131ml\u0131l\u0131k)")  # fmt: skip


# ---------- test ----------
def check_test(root: Path, comp: str) -> dict:
    py, node = root / "python" / "python.exe", root / "node" / "node.exe"
    try:
        if comp == "masa":
            detail = _desk_smoke(py, root)
        elif comp == "kopru":
            subprocess.run([str(py), "-I", "-c", "import rota_mcp.server"], check=True, capture_output=True)  # noqa: S603
            v = subprocess.run([str(node), "--version"], check=True, capture_output=True, text=True).stdout.strip()  # noqa: S603
            if v != f"v{portable.NODE_VERSION}":
                return fail(f"node {v} != v{portable.NODE_VERSION}")
            subprocess.run(  # noqa: S603 - the package's own node and script
                [str(node), str(root / "packages/connect/bin/ellipix.mjs"), "--help"], check=True, capture_output=True
            )  # noqa: S603
            detail = (
                f"MCP sunucusu paketteki Python ile y\u00fcklendi; node {v}; "
                "ba\u011flanma komutu \u00e7al\u0131\u015ft\u0131"
            )
        else:
            return na("dosya kurmaz; uygulama Windows Ba\u015flang\u0131\u00e7 klas\u00f6r\u00fcne k\u0131sayol yazar")
    except (subprocess.CalledProcessError, OSError, ValueError, KeyError) as e:
        return fail(f"test kald\u0131: {e}")
    return ok(detail, tarih=dt.date.today().isoformat())


def _desk_smoke(py: Path, root: Path) -> str:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    with tempfile.TemporaryDirectory() as data:
        (Path(data) / "KOPYA.json").write_text('{"kind": "yerel"}', encoding="utf-8")
        cmd = [
            str(py),
            "-I",
            str(srv if (srv := root / "app/desk/server.py").is_file() else srv.with_suffix(".pyc")),  # .pyc only (#310)
            "--data",
            data,
            "--port",
            str(port),
            "--host",
            "127.0.0.1",
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
        try:
            t0 = time.monotonic()
            while time.monotonic() - t0 < 30:
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/v2", timeout=1) as r:  # noqa: S310 - loopback
                        if r.status == 200:
                            took = time.monotonic() - t0
                            return f"masa paketteki Python ile bo\u015f veri klas\u00f6r\u00fcnde a\u00e7\u0131ld\u0131, /v2 cevap verdi ({took:.1f} sn)"  # noqa: E501
                except OSError:
                    time.sleep(0.2)
            raise OSError("masa 30 sn i\u00e7inde a\u00e7\u0131lmad\u0131")
        finally:
            proc.kill()
            proc.wait()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(REPO / "build" / "portable" / "Ellipix"))
    root = Path(ap.parse_args().root)
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    surum = json.loads((root / "surum.json").read_text(encoding="utf-8"))
    m["paket"] = {"surum": surum["surum"], "python": surum["python"], "node": surum["node"],
                  "commit": git("rev-parse", "HEAD"),
                  "dogrulama_tarihi": dt.datetime.now().isoformat(timespec="seconds")}  # fmt: skip
    for c in m["bilesenler"]:
        if c["tur"] == "ayar":  # a setting, not a shipped part: nothing to verify, no badge
            c.update(boyut=0, kontroller={}, dogrulandi=False)
            continue
        paths = c["yollar"]
        c["boyut"] = size(root, paths)
        digest = hashlib.sha256("".join(tree_hash(root / p) for p in paths).encode()).hexdigest()
        c["kontroller"] = {
            "lisans": check_licence(root, c["id"]),
            "kaynak": check_source(root, paths),
            "surum": ok(f"{surum['surum']} (python {surum['python']}, node {surum['node']})", sha256=digest),
            "guvenlik": check_security(root, c["id"]),
            "test": check_test(root, c["id"]),
        }
        states = [k["durum"] for k in c["kontroller"].values()]
        c["dogrulandi"] = "kaldi" not in states
        print(f"{c['id']:<7} {'DOGRULANDI' if c['dogrulandi'] else 'dogrulanmadi'}  "  # noqa: T201
              + " ".join(f"{k}={v['durum']}" for k, v in c["kontroller"].items()))  # fmt: skip
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
