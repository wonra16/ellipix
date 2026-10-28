"""Project folder history: a snapshot per turn, Undo and Redo of the files an agent changed (Tur 16 d2).

Method after OhMyGame's turn checkpoints (Apache-2.0, docs/checkpoints.md; no code copied): a snapshot before and
after each agent turn, without git, content addressed, the folder's .gitignore obeyed, pruned at most once a day.

Storage, beside the project folders and never inside one: <root>/dosya-gecmisi/<project>/
    nesne/ab/<sha256>    each file content once (zlib), named by its hash: the same content is stored once
    anlik/<id>.json      a snapshot: {path: {h, b}}; its id is the hash of that map, so an unchanged folder adds nothing
    turlar.json          the turns: who, when, before and after snapshot, changed files with line counts
    durum.json           the last snapshot, the open turns, the day of the last prune
    onbellek.json        size + mtime -> hash, so an unchanged file is not read again

What a snapshot leaves out (POLITIKA, shown to the person on the project page): what the folder's .gitignore files
ignore (git's rules: the deepest file decides, ! re-includes, nothing below an ignored folder is read); names that
start with "." or "_" and the tool folders of medya.SKIP (our own list, the same one the media list and safe_path
use); symbolic links and junctions (never followed); files over SINIR_BAYT (their change is listed, their content is
not kept, so they cannot be put back); more than MAX_DOSYA files.

The turn API (for the in-app agent driver, branch t16-ajan-surucu, and anything else that changes project files):
    tid = tur_baslat(store, proje, kim="Claude Code", kaynak="ajan")   # before the agent runs
    ... the agent changes files ...
    tur_bitir(store, proje, tid)                                       # after; the turn row, or None if nothing changed
or `with tur(store, proje, kim): ...`. Changes found at tur_baslat that no turn made are recorded first as their own
row (kaynak "dis", or "mcp_oncesi" with the connected agent's name when an MCP call finds them), so every change has
a row. Both calls never raise for a folder problem: a turn that could not be recorded returns None and the reason is
kept in durum.json (son_hata) and shown. MCP write tools (kart.cevapla, POST from an agent) are wrapped by mcp_turu.

Claude Agent SDK note: the SDK's own rewind (rewindFiles) restores only files its Edit/Write tools touched in that
session. It works beside this history: a driver that calls it inside a tur_baslat/tur_bitir pair gets the rewind as
an ordinary turn (undoable here too); called outside one, the next tur_baslat records it as an outside change.

Undo writes only inside the project folder: every path goes through medya.safe_path (no "..", no drive, no hidden
part, realpath inside the folder) and no part of it may be a symbolic link or junction; files are written whole
(store.atomic_write). An undo is itself a turn, so it can be undone (that is Redo).
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import threading
import zlib
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from pano_core.kart import Hata, baglanti_adi, degistir, insan_sart, metin, oku, olay, yeni_id, zaman, zarf

SINIR_BAYT = 50 * 1024 * 1024  # a larger file is listed when it changes, its content is not kept
MAX_DOSYA = 20_000  # files per snapshot; more are listed as left out
ONIZLEME = 256 * 1024  # text diff per side
GITIGNORE_TAVAN = 1024 * 1024
SAKLAMA = (7, 30, 90, 365)  # days a turn is kept (Settings on the history panel); default 30
VARSAYILAN_GUN = 30
ACIK_TUR_OMRU = timedelta(minutes=10)  # an open turn older than this (a crashed agent) no longer blocks Undo
POLITIKA = {
    "sinir_mb": SINIR_BAYT // (1024 * 1024),
    "max_dosya": MAX_DOSYA,
    "yok_sayilan": [".gitignore", "nokta_alt_cizgi", "arac_klasorleri", "baglantilar", "buyuk"],
}
_KILITLER: dict[str, threading.Lock] = {}
_KILITLER_KILIT = threading.Lock()


# ---------------------------------------------------------------- places
def _anahtar(proje: str) -> str:
    from medya import folder_key  # noqa: PLC0415 - the folder the person opens

    return folder_key(proje)


def yerler(store: Any, proje: str) -> tuple[Path, Path] | None:
    """(history root, project folder), or None when the workspace has no folders (in-memory or cloud store)."""
    root = getattr(store, "root", None)
    key = _anahtar(proje)
    if not root or not key:
        return None
    here = store.yer_kok(proje) if hasattr(store, "yer_kok") else None  # #441 a project kept on this computer
    base = Path(str(here) if here is not None else os.path.dirname(root))
    return base / "dosya-gecmisi" / key, base / "projeler" / key


def _kilit(kok: Path) -> threading.Lock:
    with _KILITLER_KILIT:
        return _KILITLER.setdefault(str(kok), threading.Lock())


def _json(f: Path, bos: Any) -> Any:
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return bos


def _yaz(f: Path, data: Any) -> None:
    from store import atomic_write  # noqa: PLC0415 - the desk's store package, only where there are folders

    atomic_write(str(f), data)


# ---------------------------------------------------------------- .gitignore (git's rules, no git)
def _desen(p: str) -> re.Pattern[str]:
    out, i = "", 0
    while i < len(p):
        if p.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif p.startswith("/**", i) and i + 3 == len(p):
            out, i = out + "/.*", i + 3
        elif p.startswith("**", i):
            out, i = out + ".*", i + 2
        elif p[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif p[i] == "?":
            out, i = out + "[^/]", i + 1
        elif p[i] == "[" and (j := p.find("]", i + 2)) > 0:
            cls = p[i + 1 : j].replace("\\", "\\\\")
            out, i = out + "[" + ("^" + cls[1:] if cls.startswith("!") else cls) + "]", j + 1
        elif p[i] == "\\" and i + 1 < len(p):
            out, i = out + re.escape(p[i + 1]), i + 2
        else:
            out, i = out + re.escape(p[i]), i + 1
    return re.compile(out)


def kurallar(metin_: str) -> list[tuple[re.Pattern[str], bool, bool, bool]]:
    """(pattern, negated, folders only, anchored) per line of one .gitignore."""
    out = []
    for raw in metin_.splitlines():
        s = raw.rstrip()
        if not s or s.startswith("#"):
            continue
        neg = s.startswith("!")
        s = s[1:] if neg else s.removeprefix("\\")
        klasor = s.endswith("/")
        s = s.rstrip("/")
        if not s:
            continue
        anchored = "/" in s
        out.append((_desen(s.lstrip("/")), neg, klasor, anchored))
    return out


def yok_sayilir(rel: str, klasor: bool, yigin: list[tuple[str, list[Any]]]) -> bool:
    """Is `rel` (from the project folder) ignored by the .gitignore files above it? The last match wins, deeper
    files after shallower ones."""
    sonuc = False
    for base, rules in yigin:
        if not rel.startswith(base):
            continue
        sub = rel[len(base) :]
        name = sub.rsplit("/", 1)[-1]
        for pat, neg, only_dir, anchored in rules:
            if only_dir and not klasor:
                continue
            if pat.fullmatch(sub if anchored else name):
                sonuc = not neg
    return sonuc


# ---------------------------------------------------------------- objects and snapshots
def _nesne_yolu(kok: Path, h: str) -> Path:
    return kok / "nesne" / h[:2] / h


def nesne_yaz(kok: Path, data: bytes) -> str:
    h = hashlib.sha256(data).hexdigest()
    f = _nesne_yolu(kok, h)
    if not f.is_file():  # content addressed: the same content is written once
        _yaz(f, zlib.compress(data, 1))
    return h


def nesne_oku(kok: Path, h: str) -> bytes:
    data = zlib.decompress(_nesne_yolu(kok, h).read_bytes())
    if hashlib.sha256(data).hexdigest() != h:
        raise Hata("INTERNAL", "A stored copy is damaged; it was not written back.", status=500)
    return data


def _ozel_mi(e: os.DirEntry[str] | Path) -> bool:
    """A symbolic link or a Windows junction (is_junction: Python 3.12+; on 3.11 safe_path's realpath still keeps a
    junction that leads out of the folder from being written through)."""
    return e.is_symlink() or bool(getattr(e, "is_junction", lambda: False)())


def tara(klasor: Path) -> tuple[dict[str, os.stat_result], list[dict[str, str]]]:
    """Every file a snapshot records, with its stat, and what was left out for a reason the person should see."""
    from medya import SKIP  # noqa: PLC0415 - our own list of tool folders

    dosyalar: dict[str, os.stat_result] = {}
    atlanan: list[dict[str, str]] = []

    def gez(d: Path, rel: str, yigin: list[tuple[str, list[Any]]]) -> None:
        gi = d / ".gitignore"
        try:
            if gi.is_file() and not gi.is_symlink() and gi.stat().st_size <= GITIGNORE_TAVAN:
                yigin = [*yigin, (rel, kurallar(gi.read_text(encoding="utf-8", errors="replace")))]
            entries = sorted(os.scandir(d), key=lambda e: e.name)
        except OSError:
            atlanan.append({"yol": rel or ".", "neden": "okunamadi"})
            return
        for e in entries:
            r = rel + e.name
            if e.name.startswith((".", "_")) or e.name in SKIP:
                continue
            if _ozel_mi(e):
                atlanan.append({"yol": r, "neden": "baglanti"})  # never followed
                continue
            kl = e.is_dir(follow_symlinks=False)
            if yok_sayilir(r, kl, yigin):
                continue
            if kl:
                gez(Path(e.path), r + "/", yigin)
            elif e.is_file(follow_symlinks=False):
                if len(dosyalar) >= MAX_DOSYA:
                    atlanan.append({"yol": r, "neden": "sayi"})
                    continue
                dosyalar[r] = e.stat(follow_symlinks=False)

    if klasor.is_dir() and not klasor.is_symlink():
        gez(klasor, "", [])
    return dosyalar, atlanan


def anlik_al(kok: Path, klasor: Path) -> str:
    """Take a snapshot of the project folder; its id. Unchanged files are not read again (size + mtime, settled)."""
    onb = _json(kok / "onbellek.json", {})
    dosyalar, atlanan = tara(klasor)
    man: dict[str, dict[str, Any]] = {}
    yeni: dict[str, list[Any]] = {}
    oturdu = (datetime.now() - timedelta(seconds=2)).timestamp() * 1e9
    for r, st in dosyalar.items():
        if st.st_size > SINIR_BAYT:
            man[r] = {"b": st.st_size, "h": f"buyuk-{st.st_size}-{st.st_mtime_ns}", "buyuk": True}
            continue
        c = onb.get(r)
        if c and c[:2] == [st.st_size, st.st_mtime_ns] and st.st_mtime_ns < oturdu and _nesne_yolu(kok, c[2]).is_file():
            h = c[2]
        else:
            try:
                h = nesne_yaz(kok, (klasor / r).read_bytes())
            except OSError:
                atlanan.append({"yol": r, "neden": "okunamadi"})
                continue
        man[r] = {"b": st.st_size, "h": h}
        yeni[r] = [st.st_size, st.st_mtime_ns, h]
    sid = hashlib.sha256(json.dumps(man, sort_keys=True).encode()).hexdigest()[:24]
    f = kok / "anlik" / f"{sid}.json"
    if not f.is_file():
        _yaz(f, {"dosyalar": man, "atlanan": atlanan[:200], "zaman": zaman()})
    if yeni != onb:
        _yaz(kok / "onbellek.json", yeni)
    return sid


def anlik(kok: Path, sid: str) -> dict[str, dict[str, Any]]:
    return _json(kok / "anlik" / f"{sid}.json", {}).get("dosyalar", {}) if sid else {}


def _metin_mi(data: bytes) -> bool:
    if b"\0" in data or len(data) > ONIZLEME:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def _satirlar(kok: Path, rec: dict[str, Any] | None) -> list[str] | None:
    if rec is None:
        return []
    if rec.get("buyuk"):
        return None
    data = nesne_oku(kok, rec["h"])
    return data.decode("utf-8").splitlines() if _metin_mi(data) else None


def farklar(kok: Path, once: str, sonra: str) -> list[dict[str, Any]]:
    """The changed files between two snapshots, with added and removed line counts for text (None for others)."""
    a, b = anlik(kok, once), anlik(kok, sonra)
    out = []
    for p in sorted(set(a) | set(b)):
        if (a.get(p) or {}).get("h") == (b.get(p) or {}).get("h"):
            continue
        durum = "eklendi" if p not in a else "silindi" if p not in b else "degisti"
        x, y = _satirlar(kok, a.get(p)), _satirlar(kok, b.get(p))
        arti = eksi = None
        if x is not None and y is not None:
            d = list(difflib.unified_diff(x, y, lineterm="", n=0))[2:]
            arti = sum(1 for s in d if s.startswith("+"))
            eksi = sum(1 for s in d if s.startswith("-"))
        buyuk = bool((a.get(p) or {}).get("buyuk") or (b.get(p) or {}).get("buyuk"))
        out.append({"yol": p, "durum": durum, "arti": arti, "eksi": eksi, "buyuk": buyuk})
    return out


# ---------------------------------------------------------------- turns
def _durum(kok: Path) -> dict[str, Any]:
    d = _json(kok / "durum.json", {})
    return d if isinstance(d, dict) else {}


def _turlar(kok: Path) -> list[dict[str, Any]]:
    t = _json(kok / "turlar.json", [])
    return t if isinstance(t, list) else []


def _tur_kaydet(kok: Path, once: str, sonra: str, **ek: Any) -> dict[str, Any] | None:
    degisen = farklar(kok, once, sonra)
    if not degisen:
        return None
    rec = {"id": yeni_id("dt", 10), "bitis": zaman(), "once": once, "sonra": sonra, "degisen": degisen, **ek}
    _yaz(kok / "turlar.json", [*_turlar(kok), rec])
    return rec


def saklama_gun(store: Any) -> int:
    try:
        g = int((oku(store, "ayarlar_v2", {}) or {}).get("dosya_gecmisi_gun") or VARSAYILAN_GUN)
    except (TypeError, ValueError, Hata):
        g = VARSAYILAN_GUN
    return g if g in SAKLAMA else VARSAYILAN_GUN


def buda(kok: Path, gun: int, simdi: datetime | None = None) -> dict[str, int]:
    """Drop the turns older than `gun` days and every snapshot and object no kept turn (or the last snapshot) needs.
    Only this history's own files are removed; the project folder is never touched."""
    simdi = simdi or datetime.now()
    sinir = (simdi - timedelta(days=gun)).isoformat(timespec="seconds")
    turlar = _turlar(kok)
    kalan = [t for t in turlar if str(t.get("bitis", "")) >= sinir]
    d = _durum(kok)
    gerekli = {s for t in kalan for s in (t.get("once"), t.get("sonra"))} | {d.get("son")}
    if len(kalan) != len(turlar):
        _yaz(kok / "turlar.json", kalan)
    n_anlik = n_nesne = 0
    nesneler: set[str] = set()
    for f in sorted((kok / "anlik").glob("*.json")) if (kok / "anlik").is_dir() else []:
        if f.stem in gerekli:
            nesneler |= {v["h"] for v in anlik(kok, f.stem).values()}
        else:
            f.unlink()
            n_anlik += 1
    for f in sorted((kok / "nesne").glob("*/*")) if (kok / "nesne").is_dir() else []:
        if f.name not in nesneler:
            f.unlink()
            n_nesne += 1
    return {"tur": len(turlar) - len(kalan), "anlik": n_anlik, "nesne": n_nesne}


def _belki_buda(store: Any, kok: Path, d: dict[str, Any]) -> None:
    bugun = zaman()[:10]
    if d.get("budama") != bugun:  # at most once a day
        d["budama"] = bugun
        _yaz(kok / "durum.json", d)
        buda(kok, saklama_gun(store))


def _kim(actor: dict[str, Any]) -> str:
    ident = str(actor.get("id") or "")
    return baglanti_adi(ident) or ident or "ajan"


def tur_baslat(
    store: Any, proje: str, kim: str, kaynak: str = "ajan", arac: str = "", once_kim: str = ""
) -> str | None:
    """Open a turn on the project folder (snapshot before). Changes found now that no turn made get their own row
    first (kim `once_kim`, or unknown). The turn id, or None when there is no folder or the snapshot failed."""
    y = yerler(store, proje)
    if y is None or not y[1].is_dir():
        return None
    kok, klasor = y
    with _kilit(kok):
        d = _durum(kok)
        try:
            sid = anlik_al(kok, klasor)
            if d.get("son") and d["son"] != sid:
                _tur_kaydet(kok, d["son"], sid, kim=once_kim, kaynak="mcp_oncesi" if once_kim else "dis",
                            baslangic=d.get("son_zaman") or "")  # fmt: skip
        except (OSError, ValueError, Hata) as e:
            d["son_hata"] = {"zaman": zaman(), "neden": type(e).__name__}
            _yaz(kok / "durum.json", d)
            return None
        tid = yeni_id("dt", 10)
        acik = {k: v for k, v in (d.get("acik") or {}).items() if isinstance(v, dict)}
        acik[tid] = {"kim": str(kim)[:60], "kaynak": kaynak, "arac": str(arac)[:80], "baslangic": zaman()}
        d.update(son=sid, son_zaman=zaman(), acik=acik)
        _yaz(kok / "durum.json", d)
        return tid


def tur_bitir(store: Any, proje: str, tur_id: str | None) -> dict[str, Any] | None:
    """Close a turn (snapshot after); its row, or None when nothing changed or the turn is not open."""
    y = yerler(store, proje)
    if y is None or not tur_id:
        return None
    kok, klasor = y
    with _kilit(kok):
        d = _durum(kok)
        acik = d.get("acik") or {}
        bilgi = acik.pop(tur_id, None)
        if bilgi is None:
            return None
        rec = None
        try:
            sid = anlik_al(kok, klasor)
            # the base is the last snapshot, not this turn's start: a turn that ended in between keeps its own rows
            rec = _tur_kaydet(kok, d.get("son") or sid, sid, **{**bilgi, "id_acik": tur_id})
            d.update(son=sid, son_zaman=zaman())
        except (OSError, ValueError, Hata) as e:
            d["son_hata"] = {"zaman": zaman(), "neden": type(e).__name__}
        d["acik"] = acik
        _yaz(kok / "durum.json", d)
        try:
            _belki_buda(store, kok, d)
        except OSError as e:
            d["son_hata"] = {"zaman": zaman(), "neden": "budama " + type(e).__name__}
            _yaz(kok / "durum.json", d)
        return rec


@contextmanager
def tur(store: Any, proje: str, kim: str, kaynak: str = "ajan", arac: str = "") -> Iterator[str | None]:
    tid = tur_baslat(store, proje, kim, kaynak, arac)
    try:
        yield tid
    finally:
        tur_bitir(store, proje, tid)


@contextmanager
def mcp_turu(store: Any, actor: dict[str, Any], req: dict[str, Any], path: str) -> Iterator[None]:
    """Around one MCP write call of a connected agent (kart.cevapla, inside kira_baglami): the project is the one the
    call names, else the card the agent holds. Changes found at the start are put under this agent's name, marked as
    found before its call (it most likely made them with its own tools, but that is not certain)."""
    if actor.get("kind") != "agent" or getattr(store, "root", None) is None:
        yield
        return
    from pano_core.kart import Koken  # noqa: PLC0415

    try:
        proje = str(Koken(store).bul({k: v for k, v in req.items() if not str(k).startswith("_")}).get("proje") or "")
    except (OSError, ValueError, Hata):
        proje = ""
    ad = _kim(actor)
    tid = tur_baslat(store, proje, ad, "mcp", path.rsplit("/api/v2/", 1)[-1], once_kim=ad) if proje else None
    try:
        yield
    finally:
        if tid:
            tur_bitir(store, proje, tid)


# ---------------------------------------------------------------- undo and redo
def _guvenli(klasor: Path, rel: str) -> Path:
    """The path to write: inside the project folder (medya.safe_path) and no symbolic link or junction on the way."""
    from medya import safe_path  # noqa: PLC0415

    try:
        full = Path(safe_path(str(klasor), rel))
    except ValueError:
        raise Hata("SCOPE_DENIED", "This path leaves the project folder; nothing was written.", field="yol") from None
    p = klasor
    for part in Path(rel.replace("\\", "/")).parts:
        p = p / part
        if _ozel_mi(p):
            raise Hata("SCOPE_DENIED", "A link is on this path; links are never followed.", field="yol")
    return full


def _geri_alinmis(turlar: dict[str, dict[str, Any]], t: dict[str, Any], yol: str, derin: int = 0) -> bool:
    u = (t.get("geri_alinan") or {}).get(yol)
    return bool(u and u in turlar and derin < 50 and not _geri_alinmis(turlar, turlar[u], yol, derin + 1))


def _uygula(store: Any, actor: dict[str, Any], proje: str, hedef_id: str, yollar: list[str] | None, zorla: bool,
            kaynak: str) -> dict[str, Any]:  # fmt: skip
    y = yerler(store, proje)
    if y is None or not y[1].is_dir():
        raise Hata("NOT_FOUND", "This project has no folder on this computer.", field="proje")
    kok, klasor = y
    with _kilit(kok):
        d = _durum(kok)
        simdi = datetime.now()
        basla = [
            datetime.fromisoformat(str(v.get("baslangic") or "2000-01-01")) for v in (d.get("acik") or {}).values()
        ]
        canli = [v for v, b in zip((d.get("acik") or {}).values(), basla, strict=True) if simdi - b < ACIK_TUR_OMRU]
        if canli:
            raise Hata("SCOPE_LOCKED", "An agent is working in this folder now; try again when it is done.",
                       data={"calisan": [v.get("kim") for v in canli]})  # fmt: skip
        turlar = _turlar(kok)
        T = next((t for t in turlar if t.get("id") == hedef_id), None)
        if T is None:
            raise Hata("NOT_FOUND", "No such turn (it may have been pruned).", field="tur")
        hepsi = [c["yol"] for c in T.get("degisen") or []]
        istenen = [p for p in hepsi if yollar is None or p in yollar]
        if yollar is not None and not istenen:
            raise Hata("NOT_FOUND", "This file is not in that turn.", field="yol")
        eski, yeni_ = anlik(kok, T["once"]), anlik(kok, T["sonra"])
        sid = anlik_al(kok, klasor)
        if d.get("son") and d["son"] != sid:  # outside changes first, so the undo row holds only the undo
            _tur_kaydet(kok, d["son"], sid, kim="", kaynak="dis", baslangic=d.get("son_zaman") or "")
            d.update(son=sid, son_zaman=zaman())
            _yaz(kok / "durum.json", d)
        su_an = anlik(kok, sid)
        # a large file's content is not kept: putting one back, or replacing one, could lose it for good
        buyuk = [p for p in istenen if any((m.get(p) or {}).get("buyuk") for m in (eski, yeni_, su_an))]
        istenen = [p for p in istenen if p not in buyuk]
        if not istenen:
            raise Hata("INVALID_INPUT", "Large files are not kept, so they cannot be put back.", data={"buyuk": buyuk})
        catisma = [p for p in istenen if (su_an.get(p) or {}).get("h") != (yeni_.get(p) or {}).get("h")]
        if catisma and not zorla:
            raise Hata("SCOPE_LOCKED", "These files changed after that turn; undoing would overwrite the later change.",
                       data={"catisma": catisma})  # fmt: skip
        hedefler = [(p, _guvenli(klasor, p)) for p in istenen]  # every path is checked before anything is written
        for p, f in hedefler:
            if p in eski:
                _yaz(f, nesne_oku(kok, eski[p]["h"]))
            elif f.is_file():
                f.unlink()  # added by that turn; its content stays in this history, Redo brings it back
        son = anlik_al(kok, klasor)
        rec = _tur_kaydet(kok, sid, son, kim="", insan=True, kaynak=kaynak, hedef=hedef_id, yollar=istenen,
                          baslangic=zaman())  # fmt: skip
        turlar = _turlar(kok)
        for t in turlar:
            if t.get("id") == hedef_id and rec is not None:
                t["geri_alinan"] = {**(t.get("geri_alinan") or {}), **dict.fromkeys(istenen, rec["id"])}
        _yaz(kok / "turlar.json", turlar)
        d = {**_durum(kok), "son": son, "son_zaman": zaman()}
        _yaz(kok / "durum.json", d)
    olay(store, actor, "dosya_" + kaynak, proje, f"{len(istenen)} file(s) of turn {hedef_id}")
    return {"tur": rec, "yollar": istenen, "buyuk": buyuk}


def _istek(req: dict[str, Any]) -> tuple[str, str, list[str] | None, bool]:
    yol = str(req.get("yol") or "")
    return metin(req, "proje", 1, 80), metin(req, "tur", 3, 40), [yol] if yol else None, bool(req.get("zorla"))


def geri_al(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/dosya-gecmisi/geri-al {proje, tur, yol?, zorla?}: put the files of one turn (or one file of it)
    back as they were before it. Refused, naming them, when a file changed after the turn (zorla: overwrite)."""
    insan_sart(actor, "undo file changes")
    proje, tid, yollar, zorla = _istek(req)
    return zarf(_uygula(store, actor, proje, tid, yollar, zorla, "geri_al"))


def yeniden(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/dosya-gecmisi/yeniden {proje, tur, yol?, zorla?}: Redo = undo the undo turns of that turn."""
    insan_sart(actor, "redo file changes")
    proje, tid, yollar, zorla = _istek(req)
    y = yerler(store, proje)
    if y is None:
        raise Hata("NOT_FOUND", "This project has no folder on this computer.", field="proje")
    turlar = {str(t.get("id")): t for t in _turlar(y[0])}
    T = turlar.get(tid)
    if T is None:
        raise Hata("NOT_FOUND", "No such turn (it may have been pruned).", field="tur")
    by: dict[str, list[str]] = {}
    for p, u in (T.get("geri_alinan") or {}).items():
        if (yollar is None or p in yollar) and _geri_alinmis(turlar, T, p):
            by.setdefault(u, []).append(p)
    if not by:
        raise Hata("INVALID_INPUT", "Nothing of this turn is undone.", field="tur")
    out = [_uygula(store, actor, proje, u, ps, zorla, "yeniden") for u, ps in by.items()]
    return zarf({"tur": out[-1]["tur"], "yollar": [p for o in out for p in o["yollar"]]})


# ---------------------------------------------------------------- reading
def listele(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/dosya-gecmisi?proje=: the turns, newest first, with what is undone; the policy and the size."""
    insan_sart(actor, "read the file history")
    proje = metin(req, "proje", 1, 80)
    y = yerler(store, proje)
    pol = {**POLITIKA, "saklama_gun": saklama_gun(store), "secenekler": list(SAKLAMA)}
    if y is None:
        return zarf({"var": False, "turlar": [], "politika": pol})
    kok, klasor = y
    turlar = _turlar(kok)
    by = {str(t.get("id")): t for t in turlar}
    out = []
    for t in reversed(turlar[-200:]):
        rows = [{**c, "geri_alindi": _geri_alinmis(by, t, c["yol"])} for c in t.get("degisen") or []]
        out.append({k: t.get(k) for k in ("id", "kim", "kaynak", "arac", "baslangic", "bitis", "hedef", "insan")}
                   | {"degisen": rows})  # fmt: skip
    d = _durum(kok)
    boyut = sum(f.stat().st_size for f in kok.rglob("*") if f.is_file()) if kok.is_dir() else 0
    son = _json(kok / "anlik" / f"{d.get('son')}.json", {}) if d.get("son") else {}
    return zarf({"var": klasor.is_dir(), "turlar": out, "politika": pol, "boyut_bayt": boyut,
                 "atlanan": (son.get("atlanan") or [])[:20], "son_hata": d.get("son_hata")})  # fmt: skip


def fark(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/dosya-gecmisi/fark?proje=&tur=&yol=: one file's change in one turn as a unified diff."""
    insan_sart(actor, "read the file history")
    proje, tid, yol = metin(req, "proje", 1, 80), metin(req, "tur", 3, 40), metin(req, "yol", 1, 500)
    y = yerler(store, proje)
    T = next((t for t in _turlar(y[0]) if t.get("id") == tid), None) if y else None
    if T is None:
        raise Hata("NOT_FOUND", "No such turn.", field="tur")
    kok = y[0] if y else Path()
    a, b = anlik(kok, T["once"]).get(yol), anlik(kok, T["sonra"]).get(yol)
    x, z = _satirlar(kok, a), _satirlar(kok, b)
    if x is None or z is None:
        return zarf({"yol": yol, "ikili": True, "buyuk": bool((a or {}).get("buyuk") or (b or {}).get("buyuk"))})
    d = list(difflib.unified_diff(x, z, "once/" + yol, "sonra/" + yol, lineterm="", n=2))
    return zarf({"yol": yol, "satirlar": d[:2000], "kesildi": len(d) > 2000})


def saklama(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/dosya-gecmisi/saklama {gun}: how many days turns are kept (the person's setting)."""
    insan_sart(actor, "change how long file history is kept")
    try:
        gun = int(req.get("gun") or 0)
    except (TypeError, ValueError):
        gun = 0
    if gun not in SAKLAMA:
        raise Hata("INVALID_INPUT", f"gun must be one of {list(SAKLAMA)}.", field="gun")

    def fn(a: dict[str, Any]) -> None:
        a["dosya_gecmisi_gun"] = gun

    degistir(store, "ayarlar_v2", {}, fn)
    olay(store, actor, "dosya_gecmisi_saklama", "ayarlar_v2", f"keep {gun} days")
    return zarf({"saklama_gun": gun})


ROUTES = {
    ("GET", "/api/v2/dosya-gecmisi"): listele,
    ("GET", "/api/v2/dosya-gecmisi/fark"): fark,
    ("POST", "/api/v2/dosya-gecmisi/geri-al"): geri_al,
    ("POST", "/api/v2/dosya-gecmisi/yeniden"): yeniden,
    ("POST", "/api/v2/dosya-gecmisi/saklama"): saklama,
}
