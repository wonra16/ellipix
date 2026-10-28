"""Folder import: the person picks their work folder (e.g. ``Projects`` with ``pano``, ``radar``, ``STUDYO``)
and every piece of their desk comes into the Ellipix data folder.

- Read only: sources are opened for reading; a SHA-256 of every source file is taken before and after
  (``kaynak_degismedi``). The import never writes there; if another program (a running desk, a routine)
  wrote a file meanwhile, it is named in ``baskasi_yazdi`` so the person can run the import again.
- Lossless: data files are copied byte for byte (no parsing, no rewriting); the result lists every file
  with its SHA-256 in ``aktarma.json``.
- Repeatable: the same sources give the same files (``agac_sha`` is equal); a re-run moves the previous
  data aside instead of deleting it. Account data (``uyelik/``) is never touched.
- Each file keeps its source modification time (a report's date is its file date).
- Derived views (routines, rules trail, rules, Telegram choices, calendar, metrics ...) are captured with one GET
  from a running desk on this computer when there is one (the same as ``snapshot.py``); on a fresh install they are
  computed from the imported files (``derive.py``) into ``hesap.json``. ``agac_sha`` leaves that file out, since
  some views count hours from now.
- Folders are walked with a skip list, not an allowlist of names, so a note the person adds is never dropped.
  Notes no other screen shows are listed for the Documents reader (``belgeler/_aktarilan.json``).
- Only files inside the chosen folder are read, plus Markdown documents the person's own document list names
  (copied with where they came from) and the Telegram key, which goes to the keychain only (``secrets``).
- A selection step (#427, clean start): by default only the desk's own work comes in (projects with their steps
  and notes, decisions, the change log, attachments). Radar, STUDYO notes and old reports each come in only when
  the person ticks them (``PARTS``), always as copies. An old folder can instead be linked to a project as a
  read-only source (``link_source``): never copied or indexed, read one file at a time when needed (``read_source``).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.request
from typing import Any

from . import derive
from .backup import replace_files, tree_sha
from .msg import Fail, t

DERIVED = (
    "takvim radar_tarama metrikler bekci_gecikti denetim uygula bekleyen_degisiklik gundem rutinler tarama_bekci "
    "konular radar_onemli takili nabiz kural karar_izi nobetci telegram_tercih"
).split()
MAX_ATTACHMENT = 8 * 1024 * 1024
ZANAAT_FILES = ("KONTROL", "HATALAR", "BASARILAR", "USTALIK", "KAYNAKLAR", "SORULAR")
SKIP_DIRS = {"arsiv", "__pycache__", "node_modules", "_SILINECEK"}
SKIP_EXT = (".log", ".tmp", ".bak", ".pyc")
# #427: opt-in parts; the desk's own work (pano/veri) always comes. notlar = the old notes folder: knowledge,
# ledgers, the desk's document list, the reminder calendar; radar = profile, sources, archive; raporlar = old reports.
PARTS = ("radar", "notlar", "raporlar")
MAX_SOURCE_READ = 2 * 1024 * 1024
MAX_SOURCE_LIST = 1000  # names in one folder listing of a linked source


class ImportError_(Fail):  # noqa: N801 - not the builtin
    pass


def detect(root: str) -> dict[str, str]:
    """Where the pieces are inside the chosen folder (any may be missing)."""
    root = os.path.realpath(root)
    cand = {
        "pano": [os.path.join(root, "pano", "veri"), os.path.join(root, "veri")],
        "radar": [os.path.join(root, "radar")],
        "studyo": [os.path.join(root, "STUDYO"), os.path.join(root, "studyo")],
    }
    return {k: next((p for p in v if os.path.isdir(p)), "") for k, v in cand.items()}


def _inside(root: str, path: str) -> bool:
    """``path`` is ``root`` or under it. commonpath, not ``root + os.sep``: a drive root already ends in a separator."""
    root, real = os.path.normcase(os.path.realpath(root)), os.path.normcase(os.path.realpath(path))
    try:
        return os.path.commonpath([root, real]) == root
    except ValueError:  # another drive
        return False


def _walk(folder: str, prefix: str, out: dict[str, str], exts: tuple[str, ...] = (".md",)) -> None:
    """Every file under ``folder`` (recursively) with one of ``exts`` (``()`` = any), minus the SKIP list.

    An explicit skip list instead of an allowlist of names: a new note the person adds is never silently dropped."""
    if not os.path.isdir(folder):
        return
    for here, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for n in sorted(names):
            p = os.path.join(here, n)
            if n.startswith(".") or n.endswith(SKIP_EXT) or (exts and not n.endswith(exts)):
                continue
            if os.path.getsize(p) >= MAX_ATTACHMENT:
                continue
            out[prefix + "/" + os.path.relpath(p, folder).replace(os.sep, "/")] = p


def chosen(secim: Any) -> frozenset[str]:
    """The opt-in parts the person ticked (an unknown name is refused, never quietly dropped)."""
    parts = frozenset(str(x) for x in (secim or ()))
    if parts - set(PARTS):
        raise ImportError_("import_bad_part")
    return parts


def plan(root: str, secim: Any = ()) -> tuple[dict[str, str], list[str]]:
    """{data-folder relative path: source path} for every file to bring in, and the skipped links.

    ``secim``: the opt-in PARTS; the desk's own work comes always."""
    root = os.path.realpath(root)
    if not os.path.isdir(root):
        raise ImportError_("import_no_folder")
    parts = chosen(secim)
    found = detect(root)
    if not any(found.values()):
        raise ImportError_("import_unknown")
    pano = found["pano"]
    radar = found["radar"] if "radar" in parts else ""
    studyo = found["studyo"] if "notlar" in parts else ""
    reports = found["radar"] if "raporlar" in parts else ""
    if not (pano or radar or studyo or reports):
        raise ImportError_("import_nothing_chosen")
    src: dict[str, str] = {}
    skipped: list[str] = []
    if reports:
        _walk(os.path.join(reports, "raporlar"), "raporlar", src, (".md", ".json"))  # + each report's source list
    if pano:
        for n in sorted(os.listdir(pano)):
            p = os.path.join(pano, n)
            if (
                os.path.isfile(p)
                and n.endswith((".json", ".jsonl"))
                and not n.startswith((".", "tmp"))
                and not n.endswith((".json.json", ".tmp"))
            ):
                src[f"veri/{n}"] = p
        att = os.path.join(pano, "ekler")
        if os.path.isdir(att):
            for n in sorted(os.listdir(att)):
                p = os.path.join(att, n)
                if os.path.isfile(p) and os.path.getsize(p) < MAX_ATTACHMENT:
                    src[f"veri/ekler/{n}"] = p
        try:  # the desk's document list points at notes (often the notes folder or ~/.claude): they come with "notlar"
            with open(os.path.join(pano, "belgeler.json"), encoding="utf-8") as f:
                docs = json.load(f) if studyo else {}
        except (OSError, ValueError):
            docs = {}
        for k, v in docs.items():
            if k.startswith("_") or not (isinstance(v, list) and len(v) == 2):
                continue
            p = str(v[1])
            # the person's own document list: a note outside the folder (e.g. under ~/.claude) is copied in too,
            # with where it came from; only Markdown, so the list cannot pull in a key file or a binary
            if os.path.isfile(p) and p.lower().endswith(".md") and os.path.getsize(p) < MAX_ATTACHMENT:
                src[f"belgeler/{k}.md"] = p
            else:
                skipped.append(f"belge {k}: {os.path.basename(p)}")
    if radar:
        for n in ("profil.json", "kaynaklar.json", "OTOPSI-SIRASI.md"):
            if os.path.isfile(os.path.join(radar, n)):
                src[f"radar/{n}"] = os.path.join(radar, n)
        arsiv = os.path.join(radar, "arsiv")
        if os.path.isdir(arsiv):
            for n in sorted(x for x in os.listdir(arsiv) if x.endswith(".jsonl"))[-14:]:
                src[f"radar/arsiv/{n}"] = os.path.join(arsiv, n)
        state = os.path.join(radar, "durum")  # scored finds (puan2-*.json), agenda, scan state: the Radar's views
        if os.path.isdir(state):
            for n in sorted(os.listdir(state)):
                p = os.path.join(state, n)
                if os.path.isfile(p) and not n.endswith(SKIP_EXT) and os.path.getsize(p) < MAX_ATTACHMENT:
                    src[f"radar/durum/{n}"] = p
    if studyo:
        _walk(os.path.join(studyo, "bilgi-merkezi"), "bilgi", src, ())  # kararlar, dersler, bolumler, referanslar ...
        projects = os.path.join(studyo, "projeler")
        if os.path.isdir(projects):
            for k in sorted(os.listdir(projects)):
                for n in ("PROJE.md", "KARAR-DEFTERI.md"):
                    p = os.path.join(projects, k, n)
                    if os.path.isfile(p):
                        src[f"projeler/{k}/{n}"] = p
        _walk(os.path.join(studyo, "zanaat"), "zanaat", src)
        for n, rel in (("araclar/kural.json", "kural.json"), ("nabiz.json", "nabiz.json")):
            p = os.path.join(studyo, *n.split("/"))
            if os.path.isfile(p):
                src[f"ayarlar/{rel}"] = p
    for n, rel in (("hatirlatici/takvim.json", "takvim.json"), ("metrikler.md", "metrikler.md")):
        p = os.path.join(root, "ogret", *n.split("/"))
        if studyo and os.path.isfile(p):
            src[f"ayarlar/{rel}"] = p
    return src, skipped


def documents(src: dict[str, str], root: str) -> dict[str, dict[str, str]]:
    """Imported notes no other screen shows, for the Documents reader: {key: {ad, yol (data-relative), kaynak}}.

    The zanaat screen shows the six standard notes of an area, Knowledge shows decisions/lessons/sections; every
    other Markdown file (decision ledgers, shared principles, technique notebooks, references) is listed here."""
    out: dict[str, dict[str, str]] = {}
    for rel in sorted(src):
        parts = rel.split("/")
        if not rel.endswith(".md"):
            continue
        if parts[0] == "projeler" and parts[-1] == "KARAR-DEFTERI.md":
            ad = f"Karar defteri \u00b7 {parts[1]}"
        elif parts[0] == "zanaat" and not (
            len(parts) == 3 and parts[2][:-3] in ZANAAT_FILES and re.fullmatch(r"[a-z0-9-]+", parts[1])
        ):
            ad = "Zanaat \u00b7 " + " / ".join(parts[1:])[:-3]
        elif parts[0] == "bilgi" and not (len(parts) == 3 and parts[1] in ("kararlar", "dersler", "bolumler")):
            ad = "Bilgi \u00b7 " + " / ".join(parts[1:])[:-3]
        elif parts[0] == "belgeler" and not _inside(root, src[rel]):
            out[parts[1][:-3]] = {"yol": rel, "kaynak": _home_short(src[rel])}  # the name stays the person's own
            continue
        else:
            continue
        key = re.sub(r"[^a-z0-9-]+", "-", rel[:-3].lower()).strip("-")
        out[key] = {"ad": ad, "yol": rel, "kaynak": ""}
    return out


def _home_short(p: str) -> str:
    home = os.path.expanduser("~")
    return "~" + p[len(home) :] if p.lower().startswith(home.lower()) else p


def report_kinds(names: list[str]) -> dict[str, str]:
    """The kind each report had on the old desk, where the desk's own rule now says otherwise (kept as it was)."""

    def old(n: str) -> str:
        if n.startswith("x-taslak-"):
            return "taslak"
        if n.startswith("x-"):
            return "x"
        if n.startswith("derin-"):
            return "derin"
        if re.match(r"\d{4}-\d{2}-\d{2}(-puan2)?(-elle-\d{4})?\.md$", n):
            return "radar"
        return "diger"

    def new(n: str) -> str:
        k = old(n)
        return "arastirma" if k == "diger" and re.search(r"(mudur|KARAR|arastirma|rakip)", n) else k

    return {n: old(n) for n in names if old(n) != new(n)}


def secrets(lang: str = "tr") -> str:
    """The Telegram bot key (kept by the old desk outside the folder, in ~/.wonra) goes into the keychain or nowhere.

    Never into the data folder, the import record or a log; the answer is only a sentence for the person."""
    home = os.environ.get("WONRA_EV") or os.path.join(os.path.expanduser("~"), ".wonra")
    try:
        with open(os.path.join(home, "telegram.json"), encoding="utf-8") as f:
            token = str(json.load(f).get("token") or "").strip()
    except (OSError, ValueError, AttributeError):
        return ""
    if not token:
        return ""
    try:
        try:  # the package this module was loaded with (desk.hesap -> desk.pano_core), else the desk's own path
            from desk.pano_core import ajanlar
        except ImportError:
            from pano_core import ajanlar
        ajanlar.anahtarlik().set_password(ajanlar.SERVICE, "telegram", token)
    except Exception:  # noqa: BLE001 - no keychain (or it refused): skip, never fall back to a file
        return t("import_secret_skipped", lang)
    return t("import_secret_saved", lang)


def read_sources(src: dict[str, str]) -> dict[str, bytes]:
    out = {}
    for rel, p in src.items():
        with open(p, "rb") as f:  # read only
            out[rel] = f.read()
    return out


def source_hashes(src: dict[str, str]) -> dict[str, str]:
    out = {}
    for rel in sorted(src):
        with open(src[rel], "rb") as f:
            out[rel] = hashlib.sha256(f.read()).hexdigest()
    return out


def _join(hashes: dict[str, str]) -> str:
    return hashlib.sha256("".join(f"{k} {v}\n" for k, v in sorted(hashes.items())).encode()).hexdigest()


def derived_from(api: str) -> dict[str, Any]:
    """One GET of /api/veri on a desk running on this computer (loopback only). {} when none answers."""
    if not api:
        return {}
    if not api.startswith(("http://127.0.0.1:", "http://localhost:")):
        raise ImportError_("import_local_only")
    base = api.rstrip("/")
    try:  # as the person (the page-load cookie that desk gives): a cookie-less call is an agent, which sees no
        # sensitive project (red line 1), and the import is the person's own
        nav = {"Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document", "Sec-Fetch-Site": "none"}
        page = urllib.request.Request(base + "/v2", headers=nav)  # noqa: S310 - loopback only, checked above
        with urllib.request.urlopen(page, timeout=60) as r:  # noqa: S310
            cookie = str(r.headers.get("Set-Cookie") or "").split(";")[0]
        req = urllib.request.Request(base + "/api/veri", headers={"Cookie": cookie} if cookie else {})  # noqa: S310
        with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 - loopback GET
            full = json.load(r)
    except (OSError, ValueError):
        return {}
    return {k: full[k] for k in DERIVED if k in full}


def _lines(b: bytes | None) -> int:
    return sum(1 for x in (b or b"").splitlines() if x.strip())


def _json(b: bytes | None, empty: Any) -> Any:
    try:
        return json.loads(b) if b else empty
    except ValueError:
        return empty


def strong_finds(files: dict[str, bytes]) -> int:
    """How many "strongest finds" the Radar shows from these files (same rule as the Radar mount)."""
    scored = sorted(k for k in files if re.fullmatch(r"radar/durum/puan2-\d{4}-\d{2}-\d{2}\.json", k))
    if scored:
        rows = _json(files[scored[-1]], [])
        return min(
            12, sum(1 for x in rows if isinstance(x, dict) and (x.get("puan2") or 0) >= 9 and not x.get("elendi"))
        )
    days = sorted(k for k in files if re.fullmatch(r"radar/arsiv/\d{4}-\d{2}-\d{2}\.jsonl", k))
    if days:
        rows = [json.loads(s) for s in files[days[-1]].splitlines() if s.strip()]
        return min(12, sum(1 for x in rows if (x.get("puan") or 0) >= 8))
    return 0


def inventory(files: dict[str, bytes]) -> dict[str, int]:
    """Counts per thing the person sees on their desk (the acceptance list), from a {path: bytes} mapping."""
    projects = _json(files.get("veri/projeler.json"), [])
    projects = projects if isinstance(projects, list) else []
    derived = _json(files.get("hesap.json"), {}) or derive.views(files.get)
    konular = _json(files.get("veri/konular.json"), {})
    agenda = _json(files.get("radar/durum/gundem.json"), {})
    docs = _json(files.get("belgeler/_aktarilan.json"), {})

    def md(pre: str, top: bool = True) -> int:
        # same rule as the desk's lists: "_NAME.md" is a template, kept but not listed; only the folder itself
        return sum(
            1
            for k in files
            if k.startswith(pre)
            and k.endswith(".md")
            and not k.rsplit("/", 1)[-1].startswith("_")
            and (not top or "/" not in k[len(pre) :])
        )

    return {
        "projeler": len(projects),
        "adimlar": sum(len(p.get("adimlar") or []) for p in projects if isinstance(p, dict)),
        "notlar": sum(len(p.get("notlar") or []) for p in projects if isinstance(p, dict)),
        "kararlar": md("bilgi/kararlar/"),
        "karar_izi": len(derived.get("karar_izi") or []),
        "karar_defteri": sum(1 for k in files if k.endswith("/KARAR-DEFTERI.md")),
        "radar_raporlari": md("raporlar/"),
        "radar_bulgulari": strong_finds(files),
        "takip_konulari": len(konular.get("konular") or konular) if isinstance(konular, dict) else len(konular),
        "radar_profili": int("radar/profil.json" in files),
        "radar_kaynaklari": int("radar/kaynaklar.json" in files),
        "gundem": len(agenda.get("liste") or []) if isinstance(agenda, dict) else 0,
        "bilgi_merkezi": len(_json(files.get("veri/depo.json"), [])),
        "bilgi_bolumleri": md("bilgi/bolumler/"),
        "bilgi_dosyalari": sum(1 for k in files if k.startswith("bilgi/")),
        "icerik": len(_json(files.get("veri/icerik.json"), [])),
        "dersler": md("bilgi/dersler/"),
        "kurallar": len(derived.get("kural") or {}),
        "zanaat": sum(1 for k in files if k.startswith("zanaat/") and k.endswith(".md")),
        "belgeler": sum(1 for k in files if k.startswith("belgeler/") and k.endswith(".md"))
        + len([d for d in docs.values() if not str(d.get("yol", "")).startswith("belgeler/")]),
        "rutinler": len(derived.get("rutinler") or []),
        "telegram_tercihleri": len(derived.get("telegram_tercih") or {}),
        "takvim": len((derived.get("takvim") or {}).get("gun") or {}),
        "metrikler": len(derived.get("metrikler") or []),
        "degisiklik_defteri": _lines(files.get("veri/degisiklikler.jsonl")),
    }


def import_folder(root: str, data: str, api: str = "", lang: str = "tr", secim: Any = ()) -> dict[str, Any]:
    root, data = os.path.realpath(root), os.path.realpath(data)
    if _inside(root, data) or _inside(data, root):
        raise ImportError_("import_nested")
    parts = chosen(secim)
    src, skipped = plan(root, parts)
    before = source_hashes(src)
    times = {rel: os.stat(p).st_mtime for rel, p in src.items()}  # report dates are file dates: keep them
    files = read_sources(src)
    # a running desk's views carry Radar and notes too: taken only when every part was chosen, else computed from
    # the chosen files alone, so nothing the person left unticked comes in through a view
    derived = derived_from(api) if parts == set(PARTS) else {}
    kind = "canli" if derived else "dosyalardan"
    derived = derived or derive.views(files.get, lang=lang)  # fresh install: computed from the imported files
    files["hesap.json"] = json.dumps(derived, ensure_ascii=False).encode("utf-8")
    docs = documents(src, root)
    if docs:
        files["belgeler/_aktarilan.json"] = json.dumps(docs, ensure_ascii=False, indent=1).encode("utf-8")
    kinds = report_kinds([k[len("raporlar/") :] for k in src if k.startswith("raporlar/") and k.count("/") == 1])
    if kinds:
        files["raporlar/_turler.json"] = json.dumps(kinds, ensure_ascii=False, indent=1).encode("utf-8")
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
    marker = {"kind": "yerel", "kaynak": "klasor", "date": stamp, "files": len(files)}
    aside = replace_files(data, {**files, "KOPYA.json": json.dumps(marker).encode("utf-8")}, times)  # all or nothing
    after = source_hashes(src)
    changed = sorted(k for k in src if before[k] != after[k])
    notes = [n for n in (secrets(lang),) if n]
    notes += [t("import_doc_from", lang, yer=d["kaynak"]) + f" ({k})" for k, d in docs.items() if d.get("kaynak")]
    result = {
        "zaman": stamp,
        "kok": root,
        "bulunan": detect(root),
        "secim": sorted(parts),
        "dosya": len(files),
        "agac_sha": tree_sha((k, v) for k, v in files.items() if k != "hesap.json"),
        "kaynak_sha_once": _join(before),
        "kaynak_sha_sonra": _join(after),
        "kaynak_degismedi": not changed,
        "baskasi_yazdi": changed,
        "turetilmis": kind,
        "atlanan": skipped,
        "notlar": notes,
        "onceki": aside,
        "sayim": inventory(files),
        "dosyalar": {k: hashlib.sha256(v).hexdigest() for k, v in sorted(files.items())},
    }
    with open(os.path.join(data, "aktarma.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    return {k: v for k, v in result.items() if k != "dosyalar"}


# ---------------------------------------------------------------- an old folder as a project's read-only source
def _store(data: str) -> Any:
    try:  # the package this module was loaded with (desk.hesap -> desk.store), else the desk's own path
        from desk.store import FileStore
    except ImportError:
        from store import FileStore
    return FileStore(os.path.join(data, "veri"))


def _project(data: str, proje: str) -> tuple[Any, int, dict[str, Any]]:
    store = _store(data)
    projects, version = store.oku("projeler")
    p = next((x for x in projects or [] if isinstance(x, dict) and x.get("id") == proje), None)
    if p is None:
        raise ImportError_("source_no_project")
    return projects, version, p


def link_source(data: str, proje: str, folder: str) -> dict[str, Any]:
    """#427: link an old folder to a project. Nothing is copied, indexed or written there; the project keeps the path
    and the desk reads one file from it when asked (``read_source``)."""
    data, folder = os.path.realpath(data), os.path.realpath(folder)
    if not os.path.isdir(folder):
        raise ImportError_("import_no_folder")
    if os.path.dirname(folder) == folder:
        raise ImportError_("source_root")
    if _inside(folder, data) or _inside(data, folder):
        raise ImportError_("import_nested")
    projects, version, p = _project(data, proje)
    links = p.setdefault("kaynak_klasorler", [])
    if not any(isinstance(x, dict) and x.get("yol") == folder for x in links):
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
        links.append({"yol": folder, "salt_okunur": True, "dizin": False, "eklendi": stamp})
        _store(data).yaz("projeler", projects, version)
    return {"proje": proje, "kaynak_klasorler": links}


def unlink_source(data: str, proje: str, folder: str) -> dict[str, Any]:
    """Take a linked folder off a project. Nothing is deleted: the link moves to ``kaynak_arsiv`` with the date."""
    data, folder = os.path.realpath(data), os.path.realpath(folder)
    projects, version, p = _project(data, proje)
    links = [x for x in p.get("kaynak_klasorler") or [] if isinstance(x, dict)]
    gone = [x for x in links if x.get("yol") == folder]
    if not gone:
        raise ImportError_("source_not_linked")
    p["kaynak_klasorler"] = [x for x in links if x.get("yol") != folder]
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
    p.setdefault("kaynak_arsiv", []).extend({**x, "kaldirildi": stamp} for x in gone)
    _store(data).yaz("projeler", projects, version)
    return {"proje": proje, "kaynak_klasorler": p["kaynak_klasorler"]}


def read_source(data: str, proje: str, folder: str, rel: str = "") -> dict[str, Any]:
    """One file (as text) or one folder listing from a linked source, read when asked; only inside that folder."""
    return read_linked(_project(os.path.realpath(data), proje)[2], folder, rel)


def read_linked(p: dict[str, Any], folder: str, rel: str = "") -> dict[str, Any]:
    """``read_source`` for a project record already in hand (the agents' source_read on the desk)."""
    base = os.path.realpath(folder)
    if base not in [x.get("yol") for x in p.get("kaynak_klasorler") or [] if isinstance(x, dict)]:
        raise ImportError_("source_not_linked")
    path = os.path.realpath(os.path.join(base, rel))
    if not _inside(base, path):
        raise ImportError_("source_outside")
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if not n.startswith("."))
        cut = len(names) > MAX_SOURCE_LIST  # one level and a ceiling: a huge folder is never walked
        names = names[:MAX_SOURCE_LIST]
        dirs = [n for n in names if os.path.isdir(os.path.join(path, n))]
        return {"yol": rel, "klasorler": dirs, "dosyalar": [n for n in names if n not in dirs], "kesildi": cut}
    if not os.path.isfile(path):
        raise ImportError_("source_missing")
    with open(path, "rb") as f:  # read only
        raw = f.read(MAX_SOURCE_READ + 1)
    text = raw[:MAX_SOURCE_READ].decode("utf-8", "replace")
    return {"yol": rel, "metin": text, "kesildi": len(raw) > MAX_SOURCE_READ}
