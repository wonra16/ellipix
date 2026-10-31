"""The delivery desk under a film in Studio (#508, #509): what is left in the person's hand. Nothing here publishes.

    GET  /api/v2/teslim-masa?project_id=&dosya=  the measured bar, the platform copies, the editable project, results
    POST /api/v2/teslim-masa/kopya   {project_id, dosya}          9:16, 16:9, 1:1, a cover and a description, by ffmpeg
    POST /api/v2/teslim-masa/surum   {project_id, degerler}       a new version from a HyperFrames project's text
    POST /api/v2/teslim-masa/sonuc   {project_id, dosya, yer, link, izlenme}  what the person says happened

ffmpeg and a render can run long: they work in a thread and never hold the desk's write lock (the screen polls the
GET). Finished files appear by a rename, so a half-written copy is never listed. Words live in the screen
(web/bolumler/cikti.js): this module answers with codes and names, plus the ring's own ready words.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from rota_shared import ortam, yetenek

from pano_core import kontrol, kosu, ring, work_rules
from pano_core.kart import Hata, degistir, insan_sart, kartlar, m, metin, oku, yeni_id, zaman, zarf

GALLERY_ROUTE = "/api/v2/style-gallery"
VIDEO = re.compile(r"\.(mp4|webm|mov|m4v)$", re.IGNORECASE)
OLCULER = ("sert_kesim_sn", "ilk3_hareket", "lufs")  # cuts, the first 3 seconds, loudness
KOPYA_KOK = "teslim/kopyalar"
SURUM_KOK = "teslim/surumler"
# (kind, file part, width, height); the fill is the film's own frame, blurred, so no colour is brought in
BICIMLER = (
    ("dikey", "reels-tiktok-9x16", 1080, 1920),
    ("yatay", "youtube-16x9", 1920, 1080),
    ("kare", "kare-1x1", 1080, 1080),
)
KAPAK, ACIKLAMA = "kapak.jpg", "aciklama.txt"
ACIKLAMA_EN_COK = 150
SINIR_SN = 1800
# every HyperFrames command the desk runs, one place. Only names the desk made itself go on this line: npx is a .cmd
# on Windows, where cmd.exe re-reads the arguments, so the person's text travels in the variables file, never here.
HF_KOMUT = {"render": ("render", ".", "--output", "{cikti}", "--variables-file", "{degerler}", "--quiet")}
HF_ATLA = {"teslim", "kontrol", "plan", "renders", "node_modules"}

_ISLER: dict[tuple[str, str], dict[str, Any]] = {}  # shortcut: in memory, a restart forgets a failure; the files stay
_KILIT = threading.Lock()


class IsHatasi(Exception):
    def __init__(self, kod: str, detay: str = "") -> None:
        super().__init__(kod)
        self.kod, self.detay = kod, detay


def _baslat(anahtar: tuple[str, str], fn: Any) -> bool:
    """One job of a kind per project at a time; False when it is already running."""
    with _KILIT:
        if (_ISLER.get(anahtar) or {}).get("durum") == "calisiyor":
            return False
        _ISLER[anahtar] = {"durum": "calisiyor"}

    def kos() -> None:
        try:
            fn()
            son: dict[str, Any] = {"durum": "bitti"}
        except IsHatasi as e:
            son = {"durum": "hata", "kod": e.kod, "detay": e.detay}
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            son = {"durum": "hata", "kod": "olmadi", "detay": str(e)[:200]}
        with _KILIT:
            _ISLER[anahtar] = son

    threading.Thread(target=kos, daemon=True).start()
    return True


def _is(pid: str, tur: str) -> dict[str, Any]:
    with _KILIT:
        return dict(_ISLER.get((pid, tur)) or {})


def _ad(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "film"


def _satirlar(data: Any) -> list[dict[str, Any]]:
    rows = data.get("projeler", []) if isinstance(data, dict) else data
    return [x for x in rows or [] if isinstance(x, dict)]


def _proje(store: Any, pid: str) -> dict[str, Any]:
    p = next((x for x in _satirlar(oku(store, "projeler", [])) if x.get("id") == pid), None)
    if p is None:
        raise Hata("NOT_FOUND", f"No project {pid}.", field="project_id")
    return p


def _kok(store: Any, pid: str) -> Path:
    kok = kosu.proje_klasoru(store, pid)
    if kok is None:
        raise Hata("NOT_FOUND", "This workspace has no project folder.", field="project_id")
    return kok


def _film(kok: Path, rel: str) -> Path:
    from medya import safe_path  # noqa: PLC0415 - the desk's own guard, the one the file route uses

    try:
        f = Path(safe_path(str(kok), rel))
    except ValueError as e:
        raise Hata("INVALID_INPUT", "That path is outside the project.", field="dosya") from e
    if not VIDEO.search(f.name) or not f.is_file():
        raise Hata("NOT_FOUND", f"No video at {rel}.", field="dosya")
    return f


def _kopya_yeri(kok: Path, rel: str) -> Path:
    return kok / KOPYA_KOK / _ad(rel.rsplit(".", 1)[0])


# ---------- the measured bar ----------
def _ring(store: Any, p: dict[str, Any], kok: Path) -> dict[str, Any]:
    """The job's ring, as the card reads it; a job with no card yet: from the project's own sentence."""
    k = next((c for c in kartlar(store) if c.get("proje") == p.get("id")), None)
    if k is not None:
        r = work_rules._ring(store, k, work_rules._plan(store, k))  # noqa: SLF001 - one rule for a job's ring
    else:
        r = ring.proje_ring(ring.bul(str(p.get("hayal") or p.get("ad") or ""), str(p.get("tur") or "")), kok)
    return r if r.get("olculer") else {**r, "olculer": ring._olculer(r)}  # noqa: SLF001


def _olcum_yeri(store: Any, pid: str, rel: str) -> Path:
    """Where the desk keeps a film's measure: in its own data, since an agent writes in the project folder and can
    hash the film as well as we can, so nothing it can write there could say "the desk measured this"."""
    return Path(store.root) / "olcumler" / _ad(pid) / _ad(rel.rsplit(".", 1)[0])


def _olcum_oku(f: Path, yer: Path) -> dict[str, Any] | None:
    """The stored measure of exactly this file (name, size, date); another file's numbers never stand in."""
    try:
        d = json.loads((yer / "olcum.json").read_text(encoding="utf-8"))
        s = f.stat()
        return d["olcum"] if d["boyut"] == s.st_size and d["tarih"] == s.st_mtime else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _olc(f: Path, yer: Path) -> None:
    o = ring.olc_video(f, 0.0)
    if not o:  # a failure stays "not measured" and is tried again next time
        raise IsHatasi("olculemedi")
    yer.mkdir(parents=True, exist_ok=True)
    s = f.stat()
    (yer / "olcum.json").write_text(json.dumps({"boyut": s.st_size, "tarih": s.st_mtime, "olcum": o}), encoding="utf-8")


def _olcum(store: Any, p: dict[str, Any], kok: Path, f: Path, rel: str) -> dict[str, Any]:
    r, yer = _ring(store, p, kok), _olcum_yeri(store, str(p["id"]), rel)
    o = _olcum_oku(f, yer)
    is_, kod = _is(str(p["id"]), "olcum:" + rel), ""
    if o is None and not all(kontrol.araclar()):
        kod = "ffmpeg_yok"
    elif o is None and is_.get("durum") == "hata":
        kod = str(is_.get("kod") or "olculemedi")
    elif o is None:
        _baslat((str(p["id"]), "olcum:" + rel), lambda: _olc(f, yer))
    yok = ring.yazi("olculmedi")
    rows = [{**x, "citasi_var": x["cita"] != yok} for x in ring.kiyasla(r, o or {}) if x["kod"] in OLCULER]
    return {
        "durum": "olculdu" if o else "olculmedi" if kod else "olculuyor",
        "kod": kod,
        "satirlar": rows,
        "ornek": len(r.get("ornekler") or []),
        "durum_ad": {k: ring.yazi(k) for k in ("icinde", "disinda", "alt", "bilgi")},
    }


# ---------- the platform copies ----------
def _ff(ff: str, *args: str) -> None:
    r = subprocess.run(  # noqa: S603 - fixed argv, absolute paths
        [ff, "-y", "-nostdin", "-loglevel", "error", *args],
        capture_output=True,
        env=ortam.temiz(),
        text=True,  # noqa: S603 - fixed argv, absolute paths
        encoding="utf-8",
        errors="replace",
        timeout=SINIR_SN,
        check=False,
    )
    if r.returncode:
        raise IsHatasi("ffmpeg_hata", (r.stderr.strip().splitlines() or [""])[-1][:200])


def _doldur(w: int, h: int) -> str:
    """The film whole in the middle, never stretched; behind it the same frame, filling and blurred."""
    return (
        f"[0:v]split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=40:2[bg];"
        f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
        "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[v]"
    )


def aciklama_yaz(p: dict[str, Any]) -> str:
    """A short text from the job's own sentence; no agent wrote it and nothing is added to it."""
    t = " ".join(str(p.get("amac") or p.get("hayal") or p.get("ad") or "").split())
    return t if len(t) <= ACIKLAMA_EN_COK else t[: ACIKLAMA_EN_COK - 1].rsplit(" ", 1)[0] + "\u2026"


def kopyala(f: Path, yer: Path, ad: str, aciklama: str) -> None:
    """The copies of one master into its own folder. The master is only read."""
    ff, _ = kontrol.araclar()
    if not ff:
        raise IsHatasi("ffmpeg_yok")
    yer.mkdir(parents=True, exist_ok=True)
    kaynak = str(f.resolve())
    for _tur, parca, w, h in BICIMLER:
        son = yer / f"{ad}-{parca}.mp4"
        ara = son.with_suffix(".part.mp4")
        _ff(
            ff,
            "-i",
            kaynak,
            "-filter_complex",
            _doldur(w, h),
            "-map",
            "[v]",
            "-map",
            "0:a?",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(ara),
        )
        os.replace(ara, son)
    kapak = yer / f"{ad}-{KAPAK}"
    ara = kapak.with_suffix(".part.jpg")
    # the most typical frame, not a black first one
    _ff(ff, "-i", kaynak, "-vf", "thumbnail=120", "-frames:v", "1", "-q:v", "2", str(ara))
    os.replace(ara, kapak)
    (yer / f"{ad}-{ACIKLAMA}").write_text(aciklama, encoding="utf-8")


def _kopyalar(kok: Path, rel: str, pid: str) -> dict[str, Any]:
    yer, ad = _kopya_yeri(kok, rel), _ad(Path(rel).stem)
    dosyalar = []
    for tur, parca in [*[(b[0], f"{b[1]}.mp4") for b in BICIMLER], ("kapak", KAPAK), ("aciklama", ACIKLAMA)]:
        f = yer / f"{ad}-{parca}"
        if f.is_file():
            dosyalar.append({"tur": tur, "ad": f.name, "rel": f.relative_to(kok).as_posix()})
    d = yer / f"{ad}-{ACIKLAMA}"
    return {
        "dosyalar": dosyalar,
        "aciklama": d.read_text(encoding="utf-8") if d.is_file() else "",
        "is": _is(pid, "kopya"),
    }


def kopya(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "make the platform copies")
    pid, rel = metin(req, "project_id", 1, 80), metin(req, "dosya", 1, 400)
    p, kok = _proje(store, pid), _kok(store, pid)
    f = _film(kok, rel)
    _baslat((pid, "kopya"), lambda: kopyala(f, _kopya_yeri(kok, rel), _ad(Path(rel).stem), aciklama_yaz(p)))
    return zarf({"is": _is(pid, "kopya")})


# ---------- the editable delivery ----------
class _Degiskenler(HTMLParser):
    """data-var-text elements and their written text, and the <html> declarations (labels, defaults)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.metinler: dict[str, str] = {}
        self.bildirim: list[Any] = []
        self.acik: list[tuple[str, int]] = []
        self.derin = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "html" and a.get("data-composition-variables"):
            try:
                self.bildirim = json.loads(a["data-composition-variables"] or "[]")
            except ValueError:
                self.bildirim = []
        if tag in ("area", "br", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"):
            return
        self.derin += 1
        if a.get("data-var-text"):
            self.acik.append((str(a["data-var-text"]), self.derin))
            self.metinler.setdefault(str(a["data-var-text"]), "")

    def handle_endtag(self, tag: str) -> None:
        self.acik = [x for x in self.acik if x[1] < self.derin]
        self.derin = max(0, self.derin - 1)

    def handle_data(self, data: str) -> None:
        for vid, _ in self.acik:
            self.metinler[vid] += data


def _alt_klasorler(d: Path, kok: Path) -> list[Path]:
    """The folders right under d that really are inside the project: a link or junction out of it is not followed."""
    try:
        return sorted(x for x in d.iterdir() if x.is_dir() and x.name not in HF_ATLA and not x.name.startswith(".")
                      and x.resolve().is_relative_to(kok.resolve()))  # fmt: skip
    except OSError:
        return []


def _hf_yerleri(kok: Path) -> list[Path]:
    """Where a film's index.html can be: the project, a folder right under it, and a card's outputs (kod/<card>/, the
    card rule's place: kart.folder_path) with the folders right under that, the newest film first."""
    if not kok.is_dir():
        return []
    kod = _alt_klasorler(kok / "kod", kok) if (kok / "kod").is_dir() else []
    kart_yerleri = [*kod, *[y for d in kod for y in _alt_klasorler(d, kok)]]

    def tarih(d: Path) -> float:
        f = d / "index.html"
        return f.stat().st_mtime if f.is_file() else 0.0

    return [kok, *_alt_klasorler(kok, kok), *sorted(kart_yerleri, key=tarih, reverse=True)]


RESIM_RX = re.compile(r"<(?:img|video|image|picture)\b|background(?:-image)?\s*:[^;\"']*url\(", re.IGNORECASE)


def resimsiz_film(kok: Path) -> bool:
    """The job's film is drawn by code from text and shapes: its project is here and shows no picture or clip. Such a
    film has no hands or faces to look at; with any picture in it, nobody can say so without seeing it."""
    bulunan = hf_proje(kok)
    if not bulunan:
        return False
    try:
        return not RESIM_RX.search((bulunan[0] / "index.html").read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return False


def _surum_ad(d: Path, kok: Path) -> str:
    """A version's file name: the job's, for a film in the project itself or under a card's outputs (a card id is no
    name a person reads); else its own folder's."""
    return _ad(kok.name if d == kok or (kok / "kod") in d.parents else d.name)


def hf_proje(kok: Path) -> tuple[Path, list[dict[str, str]]] | None:
    """The job's HyperFrames project: the first index.html with text variables in the places _hf_yerleri lists."""
    for d in _hf_yerleri(kok):
        f = d / "index.html"
        if not f.is_file():
            continue
        try:
            p = _Degiskenler()
            p.feed(f.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if p.metinler:
            bil = {str(x.get("id")): x for x in p.bildirim if isinstance(x, dict)}
            return d, [
                {
                    "id": v,
                    "ad": str(bil.get(v, {}).get("label") or v),
                    "deger": str(bil.get(v, {}).get("default", " ".join(t.split()))),
                }
                for v, t in p.metinler.items()
            ]
    return None


def _surumler(yer: Path, ad: str) -> list[tuple[int, Path]]:
    out = []
    for f in yer.glob(f"{ad}-v*.mp4") if yer.is_dir() else []:
        m = re.fullmatch(re.escape(ad) + r"-v(\d+)\.mp4", f.name)
        if m:
            out.append((int(m.group(1)), f))
    return sorted(out)


def hf_komut(komut: str, **yer: str) -> list[str]:
    npx = shutil.which("npx")
    if not npx:
        raise IsHatasi("npx_yok")
    return [npx, "--yes", "hyperframes", *[a.format(**yer) for a in HF_KOMUT[komut]]]


def _calistir(argv: list[str], cwd: Path) -> None:
    r = subprocess.run(  # noqa: S603 - only names the desk made
        argv,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",  # noqa: S603 - names the desk made
        errors="replace",
        timeout=SINIR_SN,
        check=False,
        env={**ortam.temiz(), "HYPERFRAMES_NO_TELEMETRY": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1"},  # nothing leaves
    )
    if r.returncode:
        satir = [x for x in (r.stderr or r.stdout or "").strip().splitlines() if x.strip()]
        raise IsHatasi("render_hata", (satir or [""])[-1][:200])


UZUN_YOL = 120  # hyperframes failed with mkdtemp ENOENT on a 189 character project path (31 Oct)


def kisa_yol(kok: Path) -> Path:
    """A short name for a long project folder (a Windows junction or a symlink under the temp folder); the same folder,
    never a copy. Cannot be made: the long path, as it was."""
    if len(str(kok)) <= UZUN_YOL:
        return kok
    y = Path(tempfile.gettempdir()) / "elx" / hashlib.sha256(str(kok).encode()).hexdigest()[:10]
    if len(str(y)) > UZUN_YOL:
        return kok
    if os.path.lexists(y):
        return y if y.resolve() == kok.resolve() else kok
    try:
        y.parent.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            subprocess.run(  # noqa: S603 - both paths are the desk's
                ["cmd", "/c", "mklink", "/J", str(y), str(kok)],  # noqa: S607
                capture_output=True,
                check=True,
                timeout=20,
                env=ortam.temiz(),
            )
        else:
            y.symlink_to(kok, target_is_directory=True)
    except (OSError, subprocess.SubprocessError):
        return kok
    return y


def render(d: Path, kok: Path, degerler: dict[str, str]) -> Path:
    """A new version beside the old ones; nothing that exists is overwritten. The values stay with it as a record."""
    yer, ad = kok / SURUM_KOK, _surum_ad(d, kok)
    yer.mkdir(parents=True, exist_ok=True)
    onceki = _surumler(yer, ad)
    n = (onceki[-1][0] if onceki else 1) + 1  # v1 is the film the job delivered
    son, kayit = yer / f"{ad}-v{n}.mp4", yer / f"{ad}-v{n}.json"
    ara = son.with_suffix(".part.mp4")
    kayit.write_text(json.dumps(degerler, ensure_ascii=False), encoding="utf-8")
    _calistir(
        hf_komut("render", cikti=os.path.relpath(ara, d), degerler=os.path.relpath(kayit, d)),
        kisa_yol(kok) / d.relative_to(kok),
    )
    if not ara.is_file():
        raise IsHatasi("render_hata")
    os.replace(ara, son)
    return son


def _duzenlenebilir(kok: Path, pid: str) -> dict[str, Any] | None:
    bulunan = hf_proje(kok)
    if not bulunan:
        return None
    d, degisken = bulunan
    yer, ad = kok / SURUM_KOK, _surum_ad(d, kok)
    surum = _surumler(yer, ad)
    if surum:  # the screen opens on the words of the latest version
        try:
            son = json.loads(surum[-1][1].with_suffix(".json").read_text(encoding="utf-8"))
            degisken = [{**v, "deger": str(son.get(v["id"], v["deger"]))} for v in degisken]
        except (OSError, ValueError):
            pass
    return {
        "degiskenler": degisken,
        "is": _is(pid, "surum"),
        "surumler": [{"no": n, "ad": f.name, "rel": f.relative_to(kok).as_posix()} for n, f in surum],
    }


def surum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "render a new version")
    pid = metin(req, "project_id", 1, 80)
    _proje(store, pid)
    kok, gelen = _kok(store, pid), req.get("degerler")
    bulunan = hf_proje(kok)
    if not bulunan:
        raise Hata("NOT_FOUND", "This job has no editable project.", field="project_id")
    d, degisken = bulunan
    if not isinstance(gelen, dict) or not set(gelen) <= {v["id"] for v in degisken}:
        raise Hata("INVALID_INPUT", "Only this project's text variables can be set.", field="degerler")
    degerler = {v["id"]: str(gelen.get(v["id"], v["deger"]))[:500] for v in degisken}
    _baslat((pid, "surum"), lambda: render(d, kok, degerler))
    return zarf({"is": _is(pid, "surum")})


# ---------- what the person says happened ----------
def sonuc(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The one result form: the row stays with the job, and the measure card that is due closes with it (Studio and
    the card send the same fields; pano_core.olcum holds the card's own close). A card not due yet stays as it is."""
    from pano_core import olcum  # noqa: PLC0415 - olcum reads the card core, like this module; only this needs it

    insan_sart(actor, "write how a delivery did")
    pid = metin(req, "project_id", 1, 80)
    _proje(store, pid)
    link = metin(req, "link", 0, 500, required=False)
    if link and not re.match(r"https?://", link):
        raise Hata("INVALID_INPUT", "A link starts with http:// or https://.", field="link", data={"kod": "link"})
    ham = str(req.get("izlenme") if req.get("izlenme") is not None else "").strip()
    if ham and not re.fullmatch(r"\d{1,12}", ham):
        raise Hata("INVALID_INPUT", "Views is a whole number.", field="izlenme", data={"kod": "izlenme"})
    satir = {
        "id": yeni_id("sn", 8),
        "tarih": zaman(),
        "dosya": metin(req, "dosya", 0, 400, required=False),
        "yer": metin(req, "yer", 1, 80),
        "link": link,
        "izlenme": int(ham) if ham else None,
        "yazan": "kisi",
    }
    k = olcum.sonraki(store, pid, str(req.get("work_id") or ""))
    karar = None
    if k is not None and olcum.ozet(k)["vakti"]:
        hedef, sayi = k["olcum"].get("hedef_sayi"), satir["izlenme"]
        karar = req.get("tuttu") if isinstance(req.get("tuttu"), bool) else None
        if karar is None and isinstance(hedef, (int, float)) and sayi is not None:
            karar = sayi >= hedef
        if karar is None:  # asked before anything is written: never half a record
            raise Hata("MISSING_FIELD", m("sonuc_karar_yok"), field="tuttu", data={"kod": "tuttu"})
        satir["kart"] = k["id"]
        satir["gercek"] = metin(req, "gercek", 0, 200, required=False) or " \u00b7 ".join(
            x for x in (satir["yer"], str(sayi) if sayi is not None else "", link) if x
        )

    def fn(data: Any) -> None:
        next(x for x in _satirlar(data) if x.get("id") == pid).setdefault("teslim_sonuclari", []).append(satir)

    degistir(store, "projeler", [], fn)
    if karar is not None:
        olcum.kapat_kayitli(store, actor, str(satir["kart"]), str(satir["gercek"]), bool(karar))
    return zarf({**satir, "kapanan": satir.get("kart"), "olcum_karti": _olcum_karti(store, pid)})


def dersler(store: Any, pid: str, n: int = 3) -> list[dict[str, Any]]:
    """The newest results a person wrote for this project, for its next plan (pano_core.plan)."""
    p = next((x for x in _satirlar(oku(store, "projeler", [])) if x.get("id") == pid), None)
    return [
        {f: r.get(f) for f in ("yer", "izlenme", "link", "dosya")}
        for r in ((p or {}).get("teslim_sonuclari") or [])[-n:]
    ]


def masa(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "open the delivery desk")
    pid, rel = metin(req, "project_id", 1, 80), metin(req, "dosya", 1, 400)
    p, kok = _proje(store, pid), _kok(store, pid)
    f = _film(kok, rel)
    return zarf(
        {
            "olcum": _olcum(store, p, kok, f, rel),
            "kopyalar": _kopyalar(kok, rel, pid),
            "duzenle": _duzenlenebilir(kok, pid),
            "sonuclar": p.get("teslim_sonuclari") or [],
            "olcum_karti": _olcum_karti(store, pid),
        }
    )


def _olcum_karti(store: Any, pid: str) -> dict[str, Any] | None:
    from pano_core import olcum  # noqa: PLC0415 - see sonuc

    k = olcum.sonraki(store, pid)
    return olcum.ozet(k) if k else None


# ---------- the person's pick: what the earlier cards made, on the card that asks to choose ----------
SES = re.compile(r"\.(mp3|wav|m4a|ogg|flac|aac)$", re.IGNORECASE)
RESIM = re.compile(r"\.(png|jpe?g|webp|gif)$", re.IGNORECASE)
TESLIM_EDILDI = ("kabul_bekliyor", "review_pending", "bitti")
SECIM_EN_COK = 12


# shortcut: known by the title's words, an unusual title gets no list; upgrade to a plan step field (docs/BORC.md)
def secim_turu(k: dict[str, Any]) -> str | None:
    """A person's card that asks to listen and pick (ses) or to look and approve (gorsel), by its own words."""
    if k.get("kim") != "sahip" or isinstance(k.get("olcum"), dict):
        return None
    t = yetenek.anahtar(str(k.get("baslik") or ""))
    if re.search(r"muzi|music|parca|track", t) and re.search(r"dinle|sec|listen|pick|choose", t):
        return "ses"
    if re.search(r"stil|kare|gorsel|kapak|style|frame|picture|cover", t) and re.search(r"onay|sec|approve|pick", t):
        return "gorsel"
    return None


def secim(store: Any, k: dict[str, Any]) -> dict[str, Any] | None:
    """What this card can choose from, relative to the project folder: files the cards before it delivered and the ones
    beside them in a card's outputs folder, plus what the person dropped in teslim/gelen. Never outside the project,
    never the desk's own check pictures. None: this card asks for no pick."""
    from medya import safe_path  # noqa: PLC0415 - the desk's own guard, the one the file route uses

    tur = secim_turu(k)
    if tur is None:
        return None
    uyar = SES if tur == "ses" else RESIM
    kok = kosu.proje_klasoru(store, str(k.get("proje") or ""))
    adaylar: list[str] = []
    if kok is not None:
        for c in kartlar(store):
            if c.get("id") == k.get("id"):
                break  # only what came before this card
            if c.get("proje") != k.get("proje") or c.get("durum") not in TESLIM_EDILDI:
                continue
            for e in c.get("kanitlar") or []:
                v = str(e.get("value") or "") if e.get("type") in ("file", "frame", "screenshot") else ""
                adaylar.append(v)
                if v.startswith("kod/"):  # an agent offering three tracks delivers one and leaves the others beside it
                    try:
                        adaylar += sorted(f"{Path(v).parent.as_posix()}/{x.name}" for x in (kok / v).parent.iterdir())
                    except OSError:
                        pass
        gelen = kok / "teslim" / "gelen"
        adaylar += sorted(f"teslim/gelen/{x.name}" for x in gelen.iterdir()) if gelen.is_dir() else []
    dosyalar: list[dict[str, str]] = []
    for rel in dict.fromkeys(adaylar):
        if not uyar.search(rel) or rel.startswith("kontrol/") or kok is None:
            continue
        try:
            if Path(safe_path(str(kok), rel)).is_file():
                dosyalar.append({"rel": rel, "ad": Path(rel).name})
        except ValueError:
            continue
    return {"tur": tur, "dosyalar": dosyalar[:SECIM_EN_COK], "secilen": k.get("secim")}


ROUTES = {
    ("GET", "/api/v2/teslim-masa"): masa,
    ("POST", "/api/v2/teslim-masa/kopya"): kopya,
    ("POST", "/api/v2/teslim-masa/surum"): surum,
    ("POST", "/api/v2/teslim-masa/sonuc"): sonuc,
}
