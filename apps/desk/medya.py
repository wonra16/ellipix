"""Project media for the desk, read-only (port of the Pano project page rules; no ffmpeg, no subprocess).

Roots are folders given by the data marker (owner live mode: the original project and share folders;
copy mode: <data>/projeler, <data>/paylasim). Every path is checked to stay inside its root.
"""

from __future__ import annotations

import hashlib
import os
import re
import time
from typing import Any

KINDS = {
    "kare": (".jpg", ".jpeg", ".png", ".webp", ".gif"),
    "klip": (".mp4", ".mov", ".webm", ".m4v"),
    "ses": (".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac"),
    "metin": (".md", ".txt"),
}
MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".webm": "video/webm",
    ".m4v": "video/mp4",
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
    ".aac": "audio/aac",
    ".aif": "audio/aiff",
    ".aiff": "audio/aiff",
    ".md": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".json": "text/plain; charset=utf-8",  # shown as text, never run
}
MUSIC = re.compile(r"(muzik|m\u00fczik|music|lyria|score|soundtrack|suno)", re.I)
SKIP = {"node_modules", ".git", "__pycache__", "engine", "snapshots", "tools", ".cache", "onbellek"}
STAGE_RULES = {
    1: re.compile(r"(^|/)(0-brif|proje|treatment|brif)[^/]*\.md$"),
    2: re.compile(r"(^|/)1-arastirma/|arastirma[^/]*\.md$"),
    3: re.compile(r"(^|/)2-secim|adaylar|stil-secim|karar[^/]*\.(md|jpg|png)$"),
    4: re.compile(r"(senaryo|hikaye|plan|planlar|istem|tretman)[^/]*\.md$|(^|/)3-kurgu/|(^|/)kit/"),
    5: re.compile(r"(^|/)(4-ornek|ornek)/|ornek[^/]*\.(mp4|jpg|png)$"),
    6: re.compile(r"(^|/)(uretim|kurgu|hf|tam|r1|renders|v[0-9])/.*\.(mp4|mov|webm|jpg|png|wav)$|-v[0-9]+[^/]*\.mp4$"),
    7: re.compile(r"(^|/)(6-inceleme|kontrol|kanit)/|izgara|taze-goz|denetim"),
    8: re.compile(r"(^|/)paylasim/"),
    10: re.compile(r"(^|/)ders[^/]*\.md$|otopsi"),
}
_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def kind_of(rel: str) -> str | None:
    ext = os.path.splitext(rel)[1].lower()
    for k, exts in KINDS.items():
        if ext in exts:
            return "muzik" if k == "ses" and MUSIC.search(rel) else k
    return None


def safe_path(base: str, rel: str) -> str:
    """base + relative path; anything leaving base (.., drive, hidden parts) is refused."""
    base = os.path.realpath(base)
    rel = str(rel or "").replace("\\", "/").lstrip("/")
    if not rel or ":" in rel or any(p in ("..", "") or p.startswith(".") for p in rel.split("/")):
        raise ValueError("yol")
    full = os.path.realpath(os.path.join(base, rel))
    if not full.lower().startswith(base.lower() + os.sep):
        raise ValueError("yol")
    return full


def folder_key(pid: str) -> str:
    """The name of a project's folder under projeler/ (p-kafe-pera -> kafe-pera): the one rule the folder button,
    the media list, the delivery pack, the code steps and this-computer-only moves all use."""
    return re.sub(r"[^a-z0-9-]", "", re.sub(r"^p-", "", str(pid)))


def assets(projects_root: str, pid: str) -> list[dict[str, Any]]:
    """Media and text files of a project folder, newest first; 20 s cache."""
    root = os.path.join(projects_root, folder_key(pid))
    hit = _cache.get(root)
    if hit and time.time() - hit[0] < 20:
        return hit[1]
    out: list[dict[str, Any]] = []
    if folder_key(pid) and os.path.isdir(root):
        for d, subs, files in os.walk(root):
            subs[:] = [s for s in subs if s not in SKIP and not s.startswith((".", "_"))]
            for name in files:
                rel = os.path.relpath(os.path.join(d, name), root).replace("\\", "/")
                k = kind_of(rel)
                if not k or name.startswith("."):
                    continue
                try:
                    st = os.stat(os.path.join(d, name))
                except OSError:
                    continue
                out.append({"p": rel, "t": k, "b": st.st_size, "z": int(st.st_mtime)})
    out.sort(key=lambda x: -x["z"])
    _cache[root] = (time.time(), out)
    return out


def job_of(rel: str, jobs: list[dict[str, Any]]) -> str:
    for j in jobs:
        for k in j.get("klasorler") or []:
            if k and (rel == k or rel.startswith(k.rstrip("/") + "/")):
                return str(j["id"])
    return next((str(j["id"]) for j in jobs if "" in (j.get("klasorler") or [])), "")


def stage_outputs(job: dict[str, Any], files: list[dict[str, Any]], n: int) -> list[dict[str, Any]]:
    rule = STAGE_RULES.get(n)
    if not rule:
        return []
    folders = job.get("klasorler") or [""]
    out = []
    for x in files:
        f = next((k for k in folders if k == "" or x["p"].startswith(k.rstrip("/") + "/")), None)
        if f is None:
            continue
        inner = x["p"][len(f.rstrip("/")) + 1 :] if f else x["p"]
        if rule.search(inner.lower()):
            out.append(dict(x))
    order = {"klip": 0, "kare": 1, "muzik": 2, "ses": 2}
    return sorted(out, key=lambda x: (order.get(x.get("t"), 3), -x.get("z", 0)))


def thumbnail(cache_dir: str, full: str, width: int = 480) -> str | None:
    """The Pano's own cached thumbnail for this file, if it made one (same name rule); never creates one."""
    if not cache_dir:
        return None
    st = os.stat(full)
    name = hashlib.sha1(f"{full}|{st.st_mtime}|{st.st_size}|{width}|k2".encode(), usedforsecurity=False).hexdigest()
    p = os.path.join(cache_dir, name + ".jpg")
    return p if os.path.isfile(p) else None
