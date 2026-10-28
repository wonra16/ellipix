"""MCP skills extension (SEP-2640, ``io.modelcontextprotocol/skills``): our skills for clients without a skills folder.

One source: the folders on disk (``packages/deneyim/skills`` and the mastery doors in ``packages/deneyim/kapilar``),
no second list. Listed: the free general skills (manifest items of kind ``skill`` without ``optional``) and the doors of
the mastery packs this account holds. #415 G-06: who holds what comes from the server (the desk's verified licence,
GET /api/v2/yontem/haklar), never from this process's environment; a door holds no method, only how to ask the
server for one step at a time (MCP resource ``rota://yontem/<name>/<n>``).
URIs: ``skill://ellipix/<name>/<file>``; the last path segment is the frontmatter ``name``.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

EXTENSION = "io.modelcontextprotocol/skills"
SCHEME = "skill://ellipix/"
LEGACY_SCHEME = "skill://rotahq/"  # what an agent connected before the rename (RotaHQ -> Ellipix) may still hold


def _current(uri: str) -> str:
    """An old URI, and the workspace skill's old name, read as the new ones."""
    if uri.startswith(LEGACY_SCHEME):
        uri = SCHEME + uri[len(LEGACY_SCHEME) :]
    old = SCHEME + "rotahq-workspace/"
    return SCHEME + "ellipix-workspace/" + uri[len(old) :] if uri.startswith(old) else uri


MAX_FILE = 1_000_000  # bytes; a bigger file is left out of the skill


def _root() -> Path:
    given = os.environ.get("ROTA_SKILLS_ROOT", "")
    if given:
        return Path(given)
    for p in Path(__file__).resolve().parents:
        if (p / "packages" / "deneyim" / "manifest.json").is_file():
            return p
    return Path(__file__).resolve().parents[4]


def opened_masteries() -> set[str]:
    """The packs this account holds, from the desk (which verified the server's signed licence). No desk, no answer,
    or any error: none (fail closed)."""
    from rota_mcp import backend  # noqa: PLC0415 - backend imports nothing of ours at module level

    try:
        b = backend.from_env()
        if b is None:
            return set()
        code, env = backend._request(b, "GET", "/api/v2/yontem/haklar", {})
    except (OSError, ValueError):
        return set()
    data = env.get("data") if code == 200 and isinstance(env, dict) else None
    return {str(n) for n in (data or {}).get("haklar") or []} if isinstance(data, dict) else set()


def _free_dirs(root: Path) -> list[Path]:
    try:
        manifest = json.loads((root / "packages" / "deneyim" / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = manifest.get("items", [])
    return [
        root / "packages" / "deneyim" / i["source"] for i in items if i.get("kind") == "skill" and not i.get("optional")
    ]


def _frontmatter(text: str) -> dict[str, str]:
    # shortcut: flat "key: value" lines only (all our SKILL.md files today); use a YAML parser if nesting appears
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep and not line.startswith((" ", "\t")):
            out[key.strip()] = value.strip().strip("\"'")
    return out


def _link(folder: Path, f: Path) -> bool:
    """f, or a folder between the skill folder and f, is a symbolic link (or a Windows junction)."""
    p = f
    while p != folder:
        if p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction()):
            return True
        p = p.parent
    return False


def _skill(folder: Path) -> dict[str, Any] | None:
    if folder.is_symlink():
        return None  # d9: a linked skill folder is not ours to serve
    try:
        front = _frontmatter((folder / "SKILL.md").read_text(encoding="utf-8"))
    except OSError:
        return None
    name = front.get("name", "")
    if name != folder.name:  # the URI's last segment must equal the frontmatter name
        return None
    files = []
    kok = folder.resolve()
    for f in sorted(folder.rglob("*"), key=lambda p: p.relative_to(folder).as_posix()):  # same order on every OS
        rel = f.relative_to(folder).as_posix()
        if not f.is_file() or "__pycache__" in rel or any(part.startswith(".") for part in rel.split("/")):
            continue
        if _link(folder, f) or not f.resolve().is_relative_to(kok):
            continue  # d9: a link (to ~/.ssh, a .env) never carries a file out with the skill
        data = f.read_bytes()
        if len(data) > MAX_FILE:
            continue
        files.append(
            {"uri": f"{SCHEME}{name}/{rel}", "digest": "sha256:" + hashlib.sha256(data).hexdigest(), "size": len(data)}
        )
    return {"uri": f"{SCHEME}{name}/SKILL.md", "frontmatter": front, "resources": files, "_name": name, "_dir": folder}


def catalog(opened: set[str] | None = None) -> list[dict[str, Any]]:
    """Every skill this person may see, sorted by name (a stable order keeps client caches warm).

    ``opened=set()`` gives the free list only: what the launcher answers while Ellipix is closed.
    """
    root = _root()
    opened = opened_masteries() if opened is None else opened
    doors = root / "packages" / "deneyim" / "kapilar"
    masteries = [d for d in sorted(doors.glob("*")) if d.is_dir() and d.name in opened]
    found = [s for s in (_skill(d) for d in [*_free_dirs(root), *masteries]) if s]
    return sorted(found, key=lambda s: s["_name"])


def public(skill: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in skill.items() if not k.startswith("_")}


def find(uri: str) -> dict[str, Any] | None:
    """The skill a URI belongs to, if this person may see it (a closed mastery is 'not found', never 'locked')."""
    uri = _current(uri)
    if not uri.startswith(SCHEME):
        return None
    name = uri[len(SCHEME) :].split("/", 1)[0]
    return next((s for s in catalog() if s["_name"] == name), None)


def read(uri: str) -> tuple[bytes, str] | None:
    """Bytes and mime type of one listed file; only files in the skill's own listing are ever read."""
    uri = _current(uri)
    skill = find(uri)
    if not skill or uri not in {f["uri"] for f in skill["resources"]}:
        return None
    rel = uri[len(SCHEME) + len(skill["_name"]) + 1 :]
    path = skill["_dir"] / rel
    mime = "text/markdown" if rel.endswith(".md") else "text/plain"
    return path.read_bytes(), mime
