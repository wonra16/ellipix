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
    ".pdf": "application/pdf",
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


FILES_ROUTE = "/api/v2/project-files"


def folder_key(pid: str) -> str:
    """The name of a project's folder under projeler/ (p-kafe-pera -> kafe-pera): the one rule the folder button,
    the media list, the delivery pack, the code steps and this-computer-only moves all use."""
    return re.sub(r"[^a-z0-9-]", "", re.sub(r"^p-", "", str(pid)))


AYRILMIS = frozenset({"p-gelen", "p-studyo"})  # the desk's own inbox projects
TR_ASCII = str.maketrans("\u00e7\u011f\u0131\u00f6\u015f\u00fc\u00c7\u011eI\u00d6\u015e\u00dc\u0130", "cgiosucgiosui")


def name_key(ad: str) -> str:
    """A project title as a readable folder name: lowercase ASCII, Turkish letters as their plain twins, other
    accents dropped, anything else a dash ("Nosferatu 1922 - 1. sahne" -> nosferatu-1922-1-sahne,
    "Cicek Bahcesi" (with Turkish letters) -> cicek-bahcesi).
    ASCII on purpose: the id carries it, and ids pass ASCII-only checks (kok_harita.KEY_RE)."""
    import unicodedata  # noqa: PLC0415

    s = unicodedata.normalize("NFKD", str(ad).translate(TR_ASCII)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]", "-", s)).strip("-")[:48].strip("-")


WINDOWS_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
WINDOWS_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(10)), *(f"lpt{i}" for i in range(10))}


def readable_folder(root: str, title: str) -> str:
    """A new project's folder under ``root`` named like its title (Turkish letters kept, characters Windows forbids
    dropped, at most 60 characters); a taken name gets " (2)", " (3)"... The folder is not made here."""
    base = re.sub(r"\s+", " ", WINDOWS_BAD.sub(" ", str(title))).strip().rstrip(". ")[:60].rstrip(". ") or "Project"
    if base.split(".")[0].strip().lower() in WINDOWS_RESERVED:
        base = "_" + base
    name, n = base, 1
    while os.path.exists(os.path.join(root, name)):
        n += 1
        name = f"{base} ({n})"
    return os.path.join(root, name)


def new_project_id(ad: str, var: Any) -> str:
    """A new project's id from its title (its folder is folder_key of it, so the folder reads like the title);
    var(pid) -> True when that id or its folder is taken: then -2, -3... A title with nothing readable keeps the
    old time-based id (owner, Nosferatu run: '20261028145642-beae' said nothing)."""
    import secrets  # noqa: PLC0415

    slug = name_key(ad)
    if not slug:
        return f"p-{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2)}"
    for n in range(1, 500):
        pid = f"p-{slug}" if n == 1 else f"p-{slug}-{n}"
        if pid not in AYRILMIS and not var(pid):
            return pid
    return f"p-{slug}-{secrets.token_hex(3)}"


def assets(projects_root: str, pid: str) -> list[dict[str, Any]]:
    """Media and text files of a project folder, newest first; 20 s cache."""
    return assets_in(os.path.join(projects_root, folder_key(pid))) if folder_key(pid) else []


def assets_in(root: str) -> list[dict[str, Any]]:
    """The same for a project folder given by its path (a new project's own folder in Documents)."""
    hit = _cache.get(root)
    if hit and time.time() - hit[0] < 20:
        return hit[1]
    out: list[dict[str, Any]] = []
    if os.path.isdir(root):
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
