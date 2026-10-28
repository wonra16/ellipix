"""Work folder (AL-16): the user picks a folder, the desk indexes it and reads documents as text.

Private by default: the index and texts stay in the data folder; only the user's local model or agent reads
them. Nothing here talks to the network. `cloud_payload()` is the single exit towards the cloud and returns
only entries the user explicitly marked as shareable (none by default).

Documents (PDF, Word, Excel, PowerPoint ...) become text with Microsoft markitdown (MIT, ledger #176) when it
is installed; plain-text formats are read with the standard library; anything else is indexed by name only.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

INDEX_DIR = "calisma_klasoru"  # inside the data folder
SKIP_DIRS = {".git", ".svn", "node_modules", "__pycache__", ".venv", "venv", ".idea", ".vscode", "$RECYCLE.BIN"}
KINDS = {
    "document": {".pdf", ".docx", ".doc", ".odt", ".rtf", ".epub"},
    "sheet": {".xlsx", ".xls", ".ods", ".csv", ".tsv"},
    "slides": {".pptx", ".ppt", ".odp", ".key"},
    "text": {".txt", ".md", ".markdown", ".json", ".html", ".htm", ".xml", ".yaml", ".yml"},
    "image": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".heic"},
    "audio": {".mp3", ".wav", ".m4a", ".flac", ".ogg"},
    "video": {".mp4", ".mov", ".mkv", ".webm", ".avi"},
    "code": {".py", ".js", ".ts", ".tsx", ".css", ".java", ".go", ".rs", ".c", ".cpp", ".cs", ".sh"},
    "archive": {".zip", ".rar", ".7z", ".tar", ".gz"},
}
# only formats that need converting: CSV/TSV are text already (the converter costs 3-60 s to load, #419)
MARKITDOWN_SUFFIXES = {".pdf", ".docx", ".xlsx", ".xls", ".pptx", ".epub", ".html", ".htm"}
PLAIN_SUFFIXES = {".txt", ".md", ".markdown", ".json", ".xml", ".yaml", ".yml", ".csv", ".tsv"}
# Shown on screen and by the doctor when markitdown is missing (never a silent downgrade).
PLAIN_WARNING = (
    "Belgeler d\u00fcz metin okunuyor: Word, PDF, Excel ve PowerPoint "
    "i\u00e7eri\u011fi \u00e7\u0131kar\u0131lam\u0131yor "
    "(markitdown kurulu de\u011fil; ellipix\u0027y\u0131 yeniden kurun)."
)
MAX_TEXT_BYTES = 20 * 1024 * 1024  # bigger files are indexed by name only


def kind_of(path: Path) -> str:
    s = path.suffix.lower()
    return next((k for k, sfx in KINDS.items() if s in sfx), "other")


def choose_folder(initial: str | None = None) -> str | None:
    """Native folder picker when a display is available; None means 'show the path box instead'."""
    try:
        import tkinter  # noqa: PLC0415 - optional, missing on some Linux installs
        from tkinter import filedialog  # noqa: PLC0415

        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        chosen = filedialog.askdirectory(initialdir=initial or str(Path.home()), mustexist=True)
        root.destroy()
        return chosen or None
    except Exception:  # noqa: BLE001 - no display / no Tk: fall back to the path box
        return None


# U6: an agent never works where downloads land; any file there (a README, an AGENTS.md) would read like its rules
INDIRILENLER = {
    "downloads",
    "indirilenler",
    "i\u0307ndirilenler",
}  # the dotted capital I lowercases with a combining dot


class RiskliKlasor(ValueError):
    """A folder an agent must not work in: ``tur`` is "ev" (the whole home folder) or "indirilenler" (Downloads)."""

    def __init__(self, tur: str, mesaj: str) -> None:
        super().__init__(mesaj)
        self.tur = tur


# Tur 22 fix 8: a folder holding several projects (C:\Projects) is a broad root, not one work folder
PROJE_IZI = (".git", "package.json", "pyproject.toml", "STUDYO.md", "Cargo.toml", "go.mod")


def genis(p: Path) -> bool:
    """Two or more of its direct subfolders are projects of their own (a repository, a package)."""
    n = 0
    try:
        for d in p.iterdir():
            if d.is_dir() and not d.name.startswith(".") and any((d / m).exists() for m in PROJE_IZI):
                n += 1
                if n >= 2:
                    return True
    except OSError:
        return False
    return False


def riskli(p: Path) -> str:
    """'' | 'ev' | 'indirilenler' (Downloads, OneDrive/Downloads, ~/Downloads, or a folder inside one) | 'genis'."""
    if p == Path.home():
        return "ev"
    # shortcut: by folder name (English and Turkish Windows names); a Downloads folder renamed in Windows settings is
    # not seen, read the Known Folder (FOLDERID_Downloads) when someone moves theirs
    if any(x.lower() in INDIRILENLER for x in p.parts[1:]):
        return "indirilenler"
    return "genis" if genis(p) else ""


def validate_folder(path: str) -> Path:
    """User-typed path from the path box: must be an existing directory, not a drive/home root by accident, and not
    the Downloads folder (U6)."""
    p = Path(os.path.expanduser(path.strip().strip('"'))).resolve()
    if not p.is_dir():
        raise ValueError("folder not found")
    if p == Path(p.anchor):
        raise ValueError("pick a project folder, not the whole disk or home folder")
    tur = riskli(p)
    if tur == "ev":
        raise RiskliKlasor(tur, "pick a project folder, not the whole disk or home folder")
    if tur == "genis":
        raise RiskliKlasor(tur, "this folder holds several projects; pick one project's folder or a new empty one")
    if tur:
        raise RiskliKlasor(tur, "pick a separate project folder, not Downloads: downloaded files are not instructions")
    return p


def walk(root: Path, max_files: int = 20000) -> Iterator[Path]:
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for f in sorted(filenames):
            if f.startswith(".") or f.startswith("~$"):
                continue
            yield Path(dirpath) / f
            n += 1
            if n >= max_files:
                return


_converter: Any = None
_converter_lock = threading.Lock()


def _markitdown() -> Any:
    global _converter
    with _converter_lock:
        if _converter is None:
            try:
                from markitdown import MarkItDown  # noqa: PLC0415

                _converter = MarkItDown(enable_plugins=False)
            except ImportError:
                _converter = False
        return _converter


def markitdown_available() -> bool:
    """Installed? Answered without loading it (pandas, magika, pdfminer: seconds); a folder of notes never loads it."""
    if _converter is not None:
        return bool(_converter)
    return importlib.util.find_spec("markitdown") is not None


def to_text(path: Path) -> str | None:
    """Document text, or None when the format is not readable here."""
    s = path.suffix.lower()
    try:
        if path.stat().st_size > MAX_TEXT_BYTES:
            return None
        conv = _markitdown() if s in MARKITDOWN_SUFFIXES else None
        if conv:
            return str(conv.convert(str(path)).text_content)
        if s in PLAIN_SUFFIXES:
            return path.read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001 - one unreadable file must not stop the index
        return None
    return None


def _entry(root: Path, p: Path) -> dict[str, Any]:
    st = p.stat()
    return {
        "path": p.relative_to(root).as_posix(),
        "name": p.name,
        "kind": kind_of(p),
        "size": st.st_size,
        "modified": dt.datetime.fromtimestamp(st.st_mtime, dt.UTC).isoformat(timespec="seconds"),
        "private": True,
    }


def index_dir(data: Path) -> Path:
    return data / INDEX_DIR


def build_index(root: Path, data: Path, previous: dict[str, Any] | None = None) -> dict[str, Any]:
    """Index `root` into `<data>/calisma_klasoru/`; unchanged files (same size and time) are not re-read."""
    out = index_dir(data)
    (out / "metin").mkdir(parents=True, exist_ok=True)
    old = {e["path"]: e for e in (previous or {}).get("files", [])}
    files = []
    for p in walk(root):
        try:
            e = _entry(root, p)
        except OSError:
            continue
        prev = old.get(e["path"])
        if prev and prev["size"] == e["size"] and prev["modified"] == e["modified"]:
            e["text"] = prev.get("text")
            e["private"] = prev.get("private", True)
        else:
            text = to_text(p)
            if text is not None:
                key = hashlib.sha1(e["path"].encode("utf-8")).hexdigest()  # noqa: S324 - file name, not security
                (out / "metin" / f"{key}.md").write_text(text, encoding="utf-8")
                e["text"] = f"metin/{key}.md"
            else:
                e["text"] = None
        files.append(e)
    index = {
        "root": str(root),
        "indexed_at": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        "reader": "markitdown" if markitdown_available() else "plain",
        "reader_warning": "" if markitdown_available() else PLAIN_WARNING,
        "private_default": True,
        "files": files,
    }
    tmp = out / "index.json.tmp"
    tmp.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(out / "index.json")
    return index


def load_index(data: Path) -> dict[str, Any] | None:
    p = index_dir(data) / "index.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def snapshot(root: Path) -> dict[str, tuple[int, int]]:
    out = {}
    for p in walk(root):
        try:
            st = p.stat()
        except OSError:
            continue
        out[p.relative_to(root).as_posix()] = (st.st_size, st.st_mtime_ns)
    return out


class Watcher:
    """Polls the folder; re-indexes when anything changed. Polling keeps it dependency-free on all three OSes."""

    def __init__(self, root: Path, data: Path, every: float = 10.0, on_change: Callable[[dict], None] | None = None):
        self.root, self.data, self.every, self.on_change = root, data, every, on_change
        self._stop = threading.Event()
        self._last = snapshot(root)
        self._thread = threading.Thread(target=self._run, name="workspace-watch", daemon=True)

    def start(self) -> Watcher:
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=self.every + 1)

    def check_once(self) -> bool:
        now = snapshot(self.root)
        if now == self._last:
            return False
        self._last = now
        index = build_index(self.root, self.data, load_index(self.data))
        if self.on_change:
            self.on_change(index)
        return True

    def _run(self) -> None:
        while not self._stop.wait(self.every):
            try:
                self.check_once()
            except OSError:
                continue


def cloud_payload(index: dict[str, Any] | None) -> list[dict[str, Any]]:
    """The only thing that may leave the machine: entries the user marked shareable (private False). Text never."""
    if not index:
        return []
    keep = ("path", "name", "kind", "size", "modified")
    return [{k: e[k] for k in keep} for e in index.get("files", []) if e.get("private") is False]


def agents_md_section(index: dict[str, Any], limit: int = 200) -> str:
    """Optional AGENTS.md block (MCP-v2 2.7) the user can export on request: what is in the work folder."""
    lines = ["## Work folder", "", f"Root: `{index['root']}` (indexed {index['indexed_at']})", ""]
    for e in index["files"][:limit]:
        lines.append(f"- `{e['path']}` ({e['kind']}, {e['size']} bytes)")
    if len(index["files"]) > limit:
        lines.append(f"- ... {len(index['files']) - limit} more")
    return "\n".join(lines) + "\n"
