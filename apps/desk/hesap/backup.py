"""Backup and restore: one ``.ellipix`` file with all workspace data and settings, secrets left out.

Format (version 1): a zip with ``manifest.json`` first and the data folder's files under ``veri/``.
``manifest.json`` = {bicim: "ellipix-yedek", surum: 1, olusturma, uygulama, dosyalar: [{yol, boyut, sha256}],
haric: [...]}. Encrypted variant: ``MAGIC + salt(16) + nonce(12) + AES-256-GCM(zip)``, key = scrypt(password).

The archive works on a ``{relative path: bytes}`` mapping, so the cloud (rows of PgStore, one per file)
can build and read the very same file: local -> cloud and cloud -> local are one format.
Restore never deletes: the previous data folder is moved aside first (the backup folder stays in place).
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import secrets
import shutil
import time
import zipfile
from collections.abc import Iterable
from datetime import UTC, datetime
from typing import IO, Any

from .msg import Fail

FORMAT, VERSION = "ellipix-yedek", 1
MAGIC = b"ELLIPIX-SIFRELI\x01"
# a backup made before the rename (RotaHQ -> Ellipix): a .rotahq file, this format name and this header; still restored
LEGACY_FORMAT, LEGACY_MAGIC = "rotahq-yedek", b"ROTAHQ-SIFRELI\x01"
EXTENSIONS = (".ellipix", ".rotahq")
KEEP = 7
APP = "Ellipix desk 0.1"
# Left out of every backup: our own backup folder, the running-server state, temp files, and any file that
# looks like a secret store (sign-in and agent keys live in the per-user config folder, never in the data folder).
SKIP_DIRS = {"yedekler", "__pycache__"}
# corrections.jsonl: the person's own words to their agent, kept on this computer only (Tur 2a, d.2)
SKIP_NAMES = {
    ".env",
    "secrets.json",
    "anahtar.json",
    "lisans_anahtar.json",
    "bulut.json",
    "ellipix-calisiyor.json",
    "rotahq-calisiyor.json",
    ".baslatiliyor",
    "corrections.jsonl",
}
SKIP_SUFFIX = (".tmp", ".lock", ".pyc")
# G37: the secret that signs the browser sign-in (server.SECRET_FILE) and its kept older copies never leave
SKIP_PREFIX = (".insan-oturum",)
MAX_FILE = 64 * 1024 * 1024
# The one limit for a whole backup: what build() makes, restore() takes, and the desk server lets in (server.py).
MAX_BACKUP = 512 * 1024 * 1024


class BackupError(Fail):
    pass


def crypto_available() -> bool:
    try:
        import cryptography  # noqa: F401
    except ImportError:
        return False
    return True


def skipped(rel: str) -> bool:
    parts = rel.split("/")
    return (
        parts[0] in SKIP_DIRS
        or parts[-1] in SKIP_NAMES
        or parts[-1].endswith(SKIP_SUFFIX)
        or parts[-1].startswith(SKIP_PREFIX)
    )


def folder_files(data: str, left_out: list[str] | None = None) -> dict[str, bytes]:
    """With left_out (the daily backup), what would not fit stays out, older copies and the biggest first, and is named
    there: the person's work always gets a backup, whatever one video weighs."""
    found: dict[str, tuple[str, int]] = {}
    for root, dirs, names in os.walk(data):
        rel_root = os.path.relpath(root, data).replace(os.sep, "/")
        dirs[:] = [d for d in dirs if not (rel_root == "." and d in SKIP_DIRS)]
        for n in names:
            rel = n if rel_root == "." else f"{rel_root}/{n}"
            full = os.path.join(root, n)
            if skipped(rel):
                continue
            size = os.path.getsize(full)
            if size <= MAX_FILE:
                found[rel] = (full, size)
            elif left_out is not None:
                left_out.append(rel)
    if left_out is not None:
        total = sum(size for _, size in found.values())

        def goes_first(k: str) -> tuple[bool, int]:  # older copies before the work: a delivery outlives its own history
            return k.startswith("dosya-gecmisi/") or "/eski/" in k, found[k][1]

        for rel in sorted(found, key=goes_first, reverse=True):
            if total <= MAX_BACKUP - MAX_BACKUP // 50:  # the zip's own headers need room too
                break
            total -= found.pop(rel)[1]
            left_out.append(rel)
    out: dict[str, bytes] = {}
    for rel, (full, _) in found.items():
        with open(full, "rb") as f:
            out[rel] = f.read()
    return out


def build(files: dict[str, bytes], password: str = "", left_out: Iterable[str] = ()) -> bytes:
    manifest = {
        "bicim": FORMAT,
        "surum": VERSION,
        "uygulama": APP,
        "olusturma": datetime.now(UTC).isoformat(timespec="seconds"),
        "dosyalar": [
            {"yol": k, "boyut": len(v), "sha256": hashlib.sha256(v).hexdigest()} for k, v in sorted(files.items())
        ],
        "haric": sorted(SKIP_DIRS | SKIP_NAMES),
        "disarida": sorted(left_out),
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1))
        for k, v in sorted(files.items()):
            z.writestr("veri/" + k, v)
    raw = buf.getvalue()
    if len(raw) > MAX_BACKUP:  # a backup that could not go back in is not made
        raise BackupError("backup_too_big", mb=MAX_BACKUP // (1024 * 1024))
    return encrypt(raw, password) if password else raw


def _key(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**15, r=8, p=1, maxmem=64 * 1024 * 1024, dklen=32)


def encrypt(raw: bytes, password: str) -> bytes:
    if not crypto_available():
        raise BackupError("backup_no_crypto")
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    return MAGIC + salt + nonce + AESGCM(_key(password, salt)).encrypt(nonce, raw, MAGIC)


def _magic(head: bytes) -> bytes:
    return next((m for m in (MAGIC, LEGACY_MAGIC) if head.startswith(m)), b"")


def decrypt(blob: bytes, password: str) -> bytes:
    magic = _magic(blob)
    if not magic:
        return blob
    if not password:
        raise BackupError("backup_needs_password")
    if not crypto_available():
        raise BackupError("backup_crypto_missing")
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    n = len(magic)
    salt, nonce = blob[n : n + 16], blob[n + 16 : n + 28]
    try:
        return AESGCM(_key(password, salt)).decrypt(nonce, blob[n + 28 :], magic)
    except InvalidTag as e:
        raise BackupError("backup_bad_password") from e


def read(blob: bytes | IO[bytes], password: str = "") -> tuple[dict[str, Any], dict[str, bytes]]:
    """Open and verify a backup (bytes, or a file the upload was written to): format, safe paths, every file's
    SHA-256. Returns (manifest, files)."""
    if not isinstance(blob, (bytes, bytearray)):
        head = blob.read(len(MAGIC))
        blob.seek(0)
        # shortcut: an encrypted backup is opened whole (AES-GCM is one shot); a chunked format would stream it too
        if _magic(head):
            blob = blob.read()
    src = io.BytesIO(decrypt(blob, password)) if isinstance(blob, (bytes, bytearray)) else blob
    try:
        z = zipfile.ZipFile(src)
        manifest = json.loads(z.read("manifest.json"))
    except (zipfile.BadZipFile, KeyError, ValueError) as e:
        raise BackupError("backup_not_ours") from e
    if manifest.get("bicim") not in (FORMAT, LEGACY_FORMAT) or int(manifest.get("surum", 0)) > VERSION:
        raise BackupError("backup_newer")
    files: dict[str, bytes] = {}
    for row in manifest.get("dosyalar", []):
        rel = str(row["yol"])
        if rel.startswith(("/", "\\")) or ".." in rel.replace("\\", "/").split("/") or ":" in rel or skipped(rel):
            raise BackupError("backup_unsafe_path", rel=rel)
        try:
            body = z.read("veri/" + rel)
        except KeyError as e:
            raise BackupError("backup_missing_file", rel=rel) from e
        if hashlib.sha256(body).hexdigest() != row["sha256"]:
            raise BackupError("backup_broken_file", rel=rel)
        files[rel] = body
    return manifest, files


# Files of the running app (its logs, its "I am running" note): the MCP server and the desk keep them open, so
# they stay where they are when the workspace is moved aside (23 Oct: a held log stopped an import half way).
RUNNING_NAMES = {"ellipix-calisiyor.json", "rotahq-calisiyor.json"}
RUNNING_SUFFIX = (".log", ".lock")


def _stays(name: str) -> bool:
    return name in SKIP_DIRS or name in RUNNING_NAMES or name.endswith(RUNNING_SUFFIX)


def _free(base: str) -> str:
    path, n = base, 1
    while os.path.exists(path):
        n += 1
        path = f"{base}-{n}"
    return path


def _rename_all(src: str, dst: str, names: list[str]) -> None:
    """Rename each entry of ``src`` into ``dst``; if one cannot move, the ones already moved go back, then raise."""
    moved: list[str] = []
    try:
        for name in names:
            os.rename(os.path.join(src, name), os.path.join(dst, name))
            moved.append(name)
    except OSError:
        for done in reversed(moved):
            os.rename(os.path.join(dst, done), os.path.join(src, done))
        raise


def move_aside(data: str, kind: str = "onceki") -> str:
    """Move the workspace files of ``data`` (not the account folder) to ``<data>.<kind>-<time>``; '' if empty.

    All or nothing: each entry is renamed next door (no half-copied file); if one cannot move, the ones already
    moved come back and nothing has changed."""
    names = sorted(n for n in os.listdir(data) if not _stays(n)) if os.path.isdir(data) else []
    if not names:
        return ""
    aside = _free(f"{data}.{kind}-" + time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(aside)
    try:
        _rename_all(data, aside, names)
    except OSError as e:
        os.rmdir(aside)  # the empty folder made just above
        raise BackupError("move_aside_busy", ad=os.path.basename(e.filename or "")) from e
    return aside


def replace_files(data: str, files: dict[str, bytes], times: dict[str, float] | None = None) -> str:
    """Make ``files`` the workspace of ``data``, all or nothing; returns where the old workspace went ('' if none).

    The new files are written into a folder beside ``data`` first (a full disk or a refused folder stops here and
    nothing has changed), then the old workspace is moved aside and the new one renamed in, KOPYA.json last: a
    folder with the marker is always whole. A failure during the swap puts the old workspace back (23 Oct: an import
    stopped half way and the app no longer opened)."""
    data = os.path.realpath(data)
    stage = _free(data + ".yeni-" + time.strftime("%Y%m%d-%H%M%S"))
    try:
        os.makedirs(data, exist_ok=True)
        os.makedirs(stage)
        for rel, body in files.items():
            if "/" not in rel and _stays(rel):
                continue  # a log of the running app: the one in place stays
            full = os.path.realpath(os.path.join(stage, *rel.split("/")))
            if not full.startswith(stage + os.sep):
                raise BackupError("backup_unsafe_path", rel=rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as f:
                f.write(body)
            if times and rel in times:
                os.utime(full, (times[rel], times[rel]))
    except OSError as e:
        shutil.rmtree(stage, ignore_errors=True)  # only the copies written just now; the workspace is untouched
        raise BackupError("replace_write_failed", hata=e.strerror or type(e).__name__) from e
    except BackupError:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    aside = move_aside(data)
    names = sorted(os.listdir(stage), key=lambda n: (n == "KOPYA.json", n))  # the marker comes in last
    try:
        _rename_all(stage, data, names)
    except OSError as e:
        if aside:
            _rename_all(aside, data, sorted(os.listdir(aside)))
            os.rmdir(aside)
        shutil.rmtree(stage, ignore_errors=True)
        raise BackupError("move_aside_busy", ad=os.path.basename(e.filename or "")) from e
    os.rmdir(stage)
    return aside


def restore(data: str, blob: bytes | IO[bytes], password: str = "") -> dict[str, Any]:
    """Replace the workspace files of ``data`` with the backup's; account folder stays; old files moved aside."""
    manifest, files = read(blob, password)
    files.setdefault("KOPYA.json", json.dumps({"kind": "yerel", "kaynak": "yedek"}).encode("utf-8"))
    aside = replace_files(data, files)
    return {"ok": True, "dosya": len(files), "yedek_tarihi": manifest.get("olusturma"), "onceki": aside}


def backup_dir(data: str) -> str:
    return os.path.join(data, "yedekler")  # same place as `ellipix backup` (WS-6); never inside a backup


def auto_backup(data: str, today: str | None = None) -> str:
    """Once a day: write <data>/yedekler/ellipix-<date>.ellipix; keep the newest 7 (older ones moved aside)."""
    folder = backup_dir(data)
    os.makedirs(folder, exist_ok=True)
    day = today or time.strftime("%Y-%m-%d")
    target = os.path.join(folder, f"ellipix-{day}.ellipix")
    if not os.path.exists(target):
        left_out: list[str] = []
        raw = build(folder_files(data, left_out), left_out=left_out)  # before the file opens: a failure leaves nothing
        with open(target + ".tmp", "wb") as f:
            f.write(raw)
        os.replace(target + ".tmp", target)
    rotate(folder)
    return target


def _day(name: str) -> str:
    """The date of a daily backup: ellipix-<date>.ellipix, or rotahq-<date>.rotahq from before the rename."""
    for pre, ext in (("ellipix-", ".ellipix"), ("rotahq-", ".rotahq")):
        if name.startswith(pre) and name.endswith(ext):
            return name[len(pre) : -len(ext)]
    return ""


def rotate(folder: str) -> list[str]:
    names = [n for _, n in sorted((_day(n), n) for n in os.listdir(folder) if _day(n))]
    old = names[:-KEEP]
    if old:
        aside = os.path.join(folder, "silinecek")  # no delete: the person clears this folder when they want
        os.makedirs(aside, exist_ok=True)
        for n in old:
            os.replace(os.path.join(folder, n), os.path.join(aside, n))
    return old


def _left_out(path: str) -> list[str]:
    try:
        with zipfile.ZipFile(path) as z:
            return list(json.loads(z.read("manifest.json")).get("disarida") or [])
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):  # an encrypted or older backup names nothing
        return []


def listing(data: str) -> list[dict[str, Any]]:
    folder = backup_dir(data)
    if not os.path.isdir(folder):
        return []
    out = []
    # by time, not name: a backup from before the rename ("rotahq-...") must not stay "the last one" for good
    for n in sorted(os.listdir(folder), key=lambda x: os.path.getmtime(os.path.join(folder, x)), reverse=True):
        p = os.path.join(folder, n)
        if n.endswith(EXTENSIONS) and os.path.isfile(p):
            out.append(
                {
                    "ad": n,
                    "boyut": os.path.getsize(p),
                    "zaman": datetime.fromtimestamp(os.path.getmtime(p)).isoformat(timespec="minutes"),
                    "disarida": _left_out(p),
                }
            )
    return out


def tree_sha(files: Iterable[tuple[str, bytes]]) -> str:
    h = hashlib.sha256()
    for k, v in sorted(files):
        h.update(k.encode() + b"\0" + hashlib.sha256(v).digest())
    return h.hexdigest()
