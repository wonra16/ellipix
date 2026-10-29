"""Knowledge > Sounds: "Link my sound library" (owner 29 Oct, 0.3.5). The person points at a folder that holds a
katalog.json (a list of {id, ad, yol, kategori, ...}); the desk keeps only the link (veri/sound_library.json) and
serves the catalog and the files from there. Nothing is copied, nothing is written into the linked folder: stars and
notes stay in the desk's own ses/yildizlar.json (the library's old yildizlar.json is copied in once, at link time).

A file is served only when its real path is inside the linked folder (no ../, no link pointing out) and it has an
audio extension. Own install only, the person only (not on the agent allowlist); agents read the link from
session_info (path, count), never through this route.

Also finds a library or an old sources list near the work folder, for the empty pages (E): it only names them.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from pano_core.route_aliases import internal

ROUTE = internal("/api/v2/sounds/library")
SOURCES_FOUND = internal("/api/v2/sources/found")
NAME = "sound_library"  # veri/sound_library.json: {path, count, linked_at}
AUDIO = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac", ".opus", ".aif", ".aiff", ".webm"}


def read_catalog(folder: str | Path) -> list[dict[str, Any]]:
    try:
        data = json.loads((Path(folder) / "katalog.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    return [x for x in data if isinstance(x, dict)] if isinstance(data, list) else []


def inside(path: str, base: str) -> bool:
    real, base = os.path.realpath(path), os.path.realpath(base)
    return real == base or real.startswith(base.rstrip(os.sep) + os.sep)


def file_of(entry: dict[str, Any] | None, base: str) -> str:
    """The playable file of a catalog entry, or '' (outside the folder, not audio, missing)."""
    yol = str((entry or {}).get("yol") or "")
    if not yol:
        return ""
    f = yol if os.path.isabs(yol) else os.path.join(base, yol)
    ok = os.path.splitext(f)[1].lower() in AUDIO and inside(f, base) and os.path.isfile(f)
    return os.path.realpath(f) if ok else ""


def link(folder: str, stars_file: str, now: str) -> dict[str, Any]:
    """Checks the folder and returns the record to keep; copies the library's stars into the desk once."""
    p = Path(os.path.expanduser(folder.strip().strip('"')))
    if p.is_file() and p.name == "katalog.json":
        p = p.parent
    cat = read_catalog(p) if p.is_dir() else []
    if not cat:
        raise ValueError("no katalog.json with sounds in that folder")
    old, mine = p / "yildizlar.json", Path(stars_file)
    if old.is_file() and not mine.is_file():
        try:
            stars = json.loads(old.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            stars = None
        if isinstance(stars, dict):
            mine.parent.mkdir(parents=True, exist_ok=True)
            mine.write_text(json.dumps(stars, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"path": str(p.resolve()), "count": len(cat), "linked_at": now}


def _near(work: str) -> list[Path]:
    """The work folder and the two folders above it (a project folder sits inside the person's projects root)."""
    if not work:
        return []
    p = Path(work)
    return [p, *list(p.parents)[:2]] if p.is_dir() else []


def sounds_found(work: str) -> dict[str, Any] | None:
    """A sound library (a katalog.json of sounds) in or near the work folder, two levels deep at most."""
    for root in _near(work):
        for pat in ("katalog.json", "*/katalog.json", "*/*/katalog.json"):
            for f in sorted(root.glob(pat))[:50]:
                cat = read_catalog(f.parent)
                if cat and any("yol" in x for x in cat[:5]):
                    return {"path": str(f.parent), "count": len(cat)}
    return None


def sources_found(work: str) -> dict[str, Any] | None:
    """An old sources list (pano/veri/depo.json or veri/depo.json) in or near the work folder."""
    for root in _near(work):
        for pat in ("pano/veri/depo.json", "veri/depo.json", "*/pano/veri/depo.json", "*/veri/depo.json"):
            for f in sorted(root.glob(pat))[:20]:
                try:
                    data = json.loads(f.read_text(encoding="utf-8-sig"))
                except (OSError, ValueError):
                    continue
                data = data.get("depo") if isinstance(data, dict) else data  # the import reads both shapes
                if isinstance(data, list) and data:
                    return {"path": str(f), "count": len(data)}
    return None
