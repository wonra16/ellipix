"""Production file (yapim dosyasi, #451 U3) and the recipe card / "waiting on you" flow (#445 U4).

A package run leaves one folder with yapim.json; this module turns it into the delivery:

    yapim-dosyasi.html   one self-contained page (images inlined), print styles for paper
    yapim-dosyasi.pdf    the same page printed by a local Chrome/Edge (--print-to-pdf); skipped when none is found
    onizleme.mp4         the animatic (ffmpeg): an opening card, the shot frames in order for their durations with
                         number, framing and action in a corner, planned fades, a clock; a shot without a frame shows
                         a "waiting" slate with its recipe, never a made-up picture
    eski/<time>/         the previous version, kept before every rebuild (keep_old); never deleted

The page is what the person sends to a director: what nobody filled is left out, no inner paths, no pipeline words;
yapim.json keeps the honest detail for the desk. Large frames are inlined as smaller JPEGs, the originals stay.

yapim.json (bicim 1), every key but planlar optional:
    {"bicim": 1, "paket": "<package>", "baslik": "...", "alt_baslik": "...",
     "teslim": {"gorsel_zorunlu": true, "bolumler": ["kunye", "planlar", "oyunculuk", "sesler"]},  # from paket.json
     "kunye": [{"ad": "...", "deger": "..."}],
     "planlar": [{"id": "p1", "no": 1, "kadraj": "...", "aci": "...", "lens": "...", "isik": "...", "hareket": "...",
                  "sure": 7, "ne_olur": "...", "ses": "...", "gecis": "...",
                  "ara_yazi": "text of an intertitle shot (its frame is the text itself, drawn here)",
                  "kare": "kareler/p1.png" | null, "kare_bilgi": {"sha256", "boyut", "kaynak", "zaman"},
                  "tarif": {"nerede": "site or tool", "istem": "exact prompt", "olumsuz": "...", "oran": "4:3",
                            "tur": "gorsel" | "video", "birak": "gelen/p1.png"}}],
     "oyunculuk": [{"karakter": "...", "vuruslar": [{"vurus": "V1", "planlar": ["p4"], "kosullar", "hedef",
                    "engel", "eylem", "alt_metin", "beden", "bakis", "ses_nefes", "kamera", "almalar"}]}],
     "sesler": [{"plan": "p1", "not": "..."}],
     "gorseller": [{"yol": "mekan-plani.svg", "aciklama": "..."}],
     "tablolar": [{"baslik": "...", "sutunlar": [...], "satirlar": [[...]]}],
     "kanit": [{"ad": "...", "url": "..."}],
     "metinler": [{"ad": "kanca A", "metin": "..."}],          # copy drafts: the slop gate reads them (#455)
     "tarif_kabul": {"kim": "...", "tarih": "..."},           # the person accepts recipe cards in place of frames
     "mekan": {...},                                           # floor plan data, drawn by pano_core.mekan
     "cita": {"pafta": {...rota_shared.cita.pafta}, "puanlar": [{"olcut": "...", "insan": 1-5 | null}]}}

Honest status (owner, 26 Oct): a package that asks for visuals is "taslak" (a draft, not deliverable) until every
shot has its frame, or until the person accepts the recipe cards in place of the missing frames (tarif_kabul); the
page shows the frame ratio. Gate problems make it "kaldi"; only "gecti" goes out.

Production routes (#456): every recipe card lists its routes, not one: elle (free site, ready prompt, drop the
file), yerel (the person's own computer, e.g. ComfyUI: free, needs a graphics card; "not installed or not running"
when it is not found), bulut (a paid service, the TL estimate shown before) and hazir (a public-domain or licensed
reference, only when the card names one). Each route shows quality, time and TL; the recommended one is the route
whose tool the quality bar board's top work used (#455); with no evidence a free route before a paid one, then
the better quality, then the cheaper.

Quality bar jury (#455): the page puts the board's top examples beside our output and, once a person scored them,
a scoring table (criteria from the package; a model's score is never called here).

Recipe card (U4): a shot whose step is `kim: tarif` carries "tarif": where to make it, the exact prompt and where to
drop the file. The person drops the file there (or into gelen/ named after the shot id); topla() attaches each file
to its shot through birak(), which checks the file's real type (magic bytes, not the name), its size and the shot.
The delivery gate (kapi) re-checks every attached frame (still there, unchanged since the drop, right type, right
place) and fails a delivery whose package asks for visuals (teslim.gorsel_zorunlu) when it has none.

CLI:  python -m pano_core.yapim olustur <folder>      gate + page + PDF + preview; exit 1 when the gate fails
      python -m pano_core.yapim topla <folder>        attach dropped files from gelen/ and the recipe drop places
      python -m pano_core.yapim birak <folder> <shot> <file>
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared import cita as cita_motoru
from rota_shared import cop, ortam

from pano_core import fiyat, mekan

YAPIM = "yapim.json"
SAYFA, PDF, ONIZLEME = "yapim-dosyasi.html", "yapim-dosyasi.pdf", "onizleme.mp4"
GELEN = "gelen"
METIN_DOSYA = Path(__file__).resolve().parents[1] / "veri_tohum" / "yapim_metin.json"
# file kinds a recipe may ask for: extensions, a size cap and the magic-byte check
TURLER: dict[str, dict[str, Any]] = {
    "gorsel": {"uzanti": (".png", ".jpg", ".jpeg", ".webp"), "mb": 15},
    "video": {"uzanti": (".mp4", ".webm", ".mov"), "mb": 300},
}
GORSEL_EK = (".png", ".jpg", ".jpeg", ".webp", ".svg")
MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}
TARIF_ALANLARI = ("nerede", "istem", "birak")
VURUS_ALANLARI = (
    "kosullar",
    "hedef",
    "engel",
    "eylem",
    "alt_metin",
    "beden",
    "bakis",
    "ses_nefes",
    "kamera",
    "almalar",
)
PLAN_ALANLARI = ("kadraj", "aci", "lens", "isik", "hareket", "sure", "gecis")
W, H, FPS = 1280, 720, 25  # landscape; a vertical video ("video": {"oran": "9:16"}) swaps them
BROWSER_TIMEOUT, FFMPEG_TIMEOUT = 120, 600
MEKAN_SVG = "mekan-plani.svg"
COMFYUI = os.environ.get("ROTA_COMFYUI", "http://127.0.0.1:8188")
YOL_TURLERI = ("elle", "yerel", "bulut", "hazir")
KALITE = {"dusuk": 1, "orta": 2, "yuksek": 3}
# default route facts per file kind: quality, minutes, the price table row of the paid route and its card id
YOL_VARSAYILAN: dict[str, dict[str, Any]] = {
    "gorsel": {"elle": ("orta", 10), "yerel": ("yuksek", 15), "bulut": ("yuksek", 5), "hazir": ("orta", 5),
               "fiyat": "gemini_gorsel", "miktar": 4, "yerel_kart": "comfyui", "bulut_kart": "gemini-gorsel"},
    "video": {"elle": ("orta", 20), "yerel": ("orta", 40), "bulut": ("yuksek", 10), "hazir": ("orta", 5),
              "fiyat": "kling_std_sn", "miktar": None, "yerel_kart": "comfyui", "bulut_kart": "kling-3-x"},
}  # fmt: skip


@lru_cache(maxsize=1)
def _metinler() -> dict[str, str]:
    return dict(json.loads(METIN_DOSYA.read_text(encoding="utf-8"))["metinler"])


def m(key: str, **kw: Any) -> str:
    t = _metinler()[key]
    return t.format(**kw) if kw else t


class YapimHata(Exception):
    pass


# ---------------------------------------------------------------- reading and writing
def oku(klasor: Path) -> dict[str, Any]:
    return dict(json.loads((klasor / YAPIM).read_text(encoding="utf-8")))


def yaz(klasor: Path, y: dict[str, Any]) -> None:
    """Atomic write: a crash mid-write never leaves half a yapim.json."""
    fd, tmp = tempfile.mkstemp(dir=klasor, prefix=".yapim-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(y, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, klasor / YAPIM)


ESKI = "eski"


def keep_old(klasor: Path) -> str | None:
    """Before a rebuild: the production file as it is now (yapim.json, page, PDF, preview, floor plan) copied to
    eski/<UTC time>/ beside it; nothing is ever deleted. Returns that folder relative to klasor, or None when there
    was nothing yet. 28 Oct: pressing the button again could write over a 14-shot file an agent had placed."""
    var = [klasor / a for a in (YAPIM, SAYFA, PDF, ONIZLEME, MEKAN_SVG) if (klasor / a).is_file()]
    if not var:
        return None
    ad = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    hedef, n = klasor / ESKI / ad, 1
    while hedef.exists():  # two rebuilds in one second
        n += 1
        hedef = klasor / ESKI / f"{ad}-{n}"
    hedef.mkdir(parents=True)
    for f in var:
        shutil.copy2(f, hedef / f.name)
    return hedef.relative_to(klasor).as_posix()


def _icinde(klasor: Path, rel: str) -> Path | None:
    """rel resolved inside the project folder, or None (a recipe must never point outside it)."""
    if not rel or Path(rel).is_absolute():
        return None
    p = (klasor / rel).resolve()
    return p if p.is_relative_to(klasor.resolve()) else None


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


# what may stand before an SVG's root element: the XML declaration, comments, a doctype, whitespace
_SVG_ONU = re.compile(rb"\A(?:\s+|<\?xml[^>]*\?>|<!--.*?-->|<!DOCTYPE[^>]*>)*", re.S)


def icerik_turu(p: Path) -> str:
    """'gorsel', 'video', 'svg' or '' from the first bytes: a renamed text file is not a picture. An SVG needs the
    .svg name AND an <svg> root (audit Tur 13: an invoice XML is not a picture and is never inlined into a page)."""
    with p.open("rb") as f:
        b = f.read(4096)
    if b.startswith(b"\x89PNG\r\n\x1a\n") or b.startswith(b"\xff\xd8\xff") or (b[:4] == b"RIFF" and b[8:12] == b"WEBP"):
        return "gorsel"
    if b[4:8] == b"ftyp" or b.startswith(b"\x1a\x45\xdf\xa3"):
        return "video"
    if p.suffix.lower() == ".svg":
        govde = b.removeprefix(b"\xef\xbb\xbf")
        on = _SVG_ONU.match(govde)
        if re.match(rb"<svg[\s>/]", govde[on.end() if on else 0 :]):
            return "svg"
    return ""


def _dosya(klasor: Path, rel: Any) -> Path | None:
    """A file the project lists, only when it is inside the project folder and exists (never an outside path)."""
    f = _icinde(klasor, str(rel or ""))
    return f if f is not None and f.is_file() else None


def _kod_karesi(p: dict[str, Any]) -> bool:
    """An intertitle frame drawn by code: only an ara_yazi shot may carry one (audit Tur 13)."""
    return bool(p.get("ara_yazi")) and (p.get("kare_bilgi") or {}).get("kaynak") == "kod"


def _plan(y: dict[str, Any], pid: str) -> dict[str, Any]:
    for p in y.get("planlar") or []:
        if p.get("id") == pid:
            return dict(p)
    raise YapimHata(m("plan_yok", plan=pid))


def _beklenen_tur(p: dict[str, Any]) -> str:
    return str((p.get("tarif") or {}).get("tur") or "gorsel")


# ---------------------------------------------------------------- U4: drop a file on its shot
def birak(klasor: Path, pid: str, kaynak: Path, kim: str = "kisi") -> dict[str, Any]:
    """Attach a dropped file to shot pid: real type, size cap, copied to the recipe's place, fingerprint kept."""
    klasor = klasor.resolve()  # ffmpeg runs in a temp folder: every path it gets is absolute
    y = oku(klasor)
    p = _plan(y, pid)
    if not kaynak.is_file():
        raise YapimHata(m("kaynak_yok", yol=kaynak.name))
    tur = _beklenen_tur(p)
    spec = TURLER[tur]
    if icerik_turu(kaynak) != tur or kaynak.suffix.lower() not in spec["uzanti"]:
        raise YapimHata(m("kare_tur", plan=pid, tur=m("tur_" + tur)))
    mb = kaynak.stat().st_size / 1e6
    if mb > spec["mb"]:
        raise YapimHata(m("kare_buyuk", plan=pid, mb=round(mb, 1), sinir=spec["mb"]))
    yer = (p.get("tarif") or {}).get("birak") or f"kareler/{pid}{kaynak.suffix.lower()}"
    yer = str(Path(yer).with_suffix(kaynak.suffix.lower()).as_posix())
    hedef = _icinde(klasor, yer)
    if hedef is None:
        raise YapimHata(m("tarif_yer", plan=pid, yol=yer))
    hedef.parent.mkdir(parents=True, exist_ok=True)
    if hedef.resolve() != kaynak.resolve():
        shutil.copyfile(kaynak, hedef)
    bilgi = {"sha256": _sha(hedef), "boyut": hedef.stat().st_size, "kaynak": kim, "zaman": _simdi()}
    for q in y["planlar"]:
        if q.get("id") == pid:
            q["kare"], q["kare_bilgi"] = yer, bilgi
    yaz(klasor, y)
    return {"plan": pid, "kare": yer, **bilgi}


def topla(klasor: Path) -> dict[str, Any]:
    """Attach every waiting file: the recipe's own drop place first, then gelen/<shot id>[-anything].<ext>."""
    klasor = klasor.resolve()  # ffmpeg runs in a temp folder: every path it gets is absolute
    y = oku(klasor)
    ids = sorted((str(p["id"]) for p in y.get("planlar") or []), key=len, reverse=True)  # p10 before p1
    oturan: list[dict[str, Any]] = []
    sorun: list[str] = []
    for p in y.get("planlar") or []:
        yer = (p.get("tarif") or {}).get("birak")
        if p.get("kare") or not yer:
            continue
        for ek in TURLER[_beklenen_tur(p)]["uzanti"]:
            f = _icinde(klasor, str(Path(yer).with_suffix(ek).as_posix()))
            if f is not None and f.is_file():
                try:
                    oturan.append(birak(klasor, str(p["id"]), f))
                except YapimHata as e:
                    sorun.append(str(e))
                break
    # one incoming folder: teslim/gelen/; an older project's root gelen/ is read too (owner 29 Oct)
    eski = klasor.parent / GELEN if klasor.name == "teslim" else None
    incoming_dirs = [g for g in (klasor / GELEN, eski) if g is not None and g.is_dir()]
    for f in [f for g in incoming_dirs for f in sorted(g.iterdir())]:
        if not f.is_file() or any(o["kare"] == f"{GELEN}/{f.name}" for o in oturan):
            continue
        ad = f.stem.lower()
        pid = next((i for i in ids if ad == i.lower() or ad.startswith(i.lower() + "-")), None)
        if pid is None:
            sorun.append(m("plan_bilinmiyor", ad=f.name))
            continue
        try:
            oturan.append(birak(klasor, pid, f))
        except YapimHata as e:
            sorun.append(str(e))
    return {"oturan": oturan, "sorun": sorun, "bekleyen": [p["id"] for p in bekleyenler(oku(klasor))]}


def bekleyenler(y: dict[str, Any]) -> list[dict[str, Any]]:
    """Shots still waiting on the person: a recipe and no frame yet."""
    return [p for p in y.get("planlar") or [] if p.get("tarif") and not p.get("kare")]


# ---------------------------------------------------------------- the gate
def gorseller(klasor: Path, y: dict[str, Any], gercek: bool = False) -> list[Path]:
    """Visuals of the delivery inside the project folder: attached shot frames and listed pictures on disk.
    gercek: only what counts toward teslim.gorsel_zorunlu, i.e. nothing code-drawn (an intertitle card, an SVG such
    as the floor plan or a safe-area sheet, a listed picture marked kaynak: kod). Audit Tur 13: drawings our code
    makes alone never make a delivery "has visuals"."""
    adaylar = [(p["kare"], (p.get("kare_bilgi") or {}).get("kaynak") == "kod")
               for p in y.get("planlar") or [] if p.get("kare")]  # fmt: skip
    adaylar += [(g["yol"], g.get("kaynak") == "kod") for g in y.get("gorseller") or [] if g.get("yol")]
    out = []
    for rel, kod in adaylar:
        f = _dosya(klasor, rel)
        tur = icerik_turu(f) if f is not None else ""
        if f is None or tur not in ("gorsel", "video", "svg"):
            continue
        # shortcut: every SVG counts as code-drawn, so a hand-drawn SVG never fills gorsel_zorunlu; upgrade when a
        # pack delivers vector art (then the gorseller row names the drawing's origin, as frames carry kare_bilgi).
        if gercek and (kod or tur == "svg"):
            continue
        out.append(f)
    return out


def kapi(klasor: Path, y: dict[str, Any] | None = None) -> list[str]:
    """Problems that stop the delivery; [] means it may go out."""
    klasor = klasor.resolve()  # ffmpeg runs in a temp folder: every path it gets is absolute
    y = y if y is not None else oku(klasor)
    teslim = y.get("teslim") or {}
    sorun = [m("bolum_eksik", bolum=b) for b in teslim.get("bolumler") or [] if not y.get(b)]
    for p in y.get("planlar") or []:
        pid = str(p.get("id"))
        tarif = p.get("tarif")
        if not p.get("kare") and not tarif and not p.get("ara_yazi"):
            sorun.append(m("plan_bos", plan=pid))
        if tarif:
            sorun += [m("tarif_eksik", plan=pid, alan=a) for a in TARIF_ALANLARI if not str(tarif.get(a) or "").strip()]
            if tarif.get("birak") and _icinde(klasor, str(tarif["birak"])) is None:
                sorun.append(m("tarif_yer", plan=pid, yol=tarif["birak"]))
        if p.get("kare"):
            sorun += _kare_sorun(klasor, p)
    for g in y.get("gorseller") or []:
        if g.get("yol") and _icinde(klasor, str(g["yol"])) is None:
            sorun.append(m("gorsel_disari", yol=g["yol"]))
    if teslim.get("gorsel_zorunlu") and not gorseller(klasor, y, gercek=True):
        sorun.append(m("gorsel_yok"))
    sorun += [f"{b['yer']}: {b['neden']}" for b in cop_bulgulari(y)]
    return sorun


def metin_parcalari(y: dict[str, Any]) -> list[tuple[str, str]]:
    """The text parts of a production file the slop gate reads: copy drafts, the subtitle, every shot's action and
    its recipe prompt. Sameness is asked only among the copy drafts (prompts share the root reference on purpose)."""
    out = [(m("alt_baslik_yer"), str(y["alt_baslik"]))] if y.get("alt_baslik") else []
    for p in y.get("planlar") or []:
        if p.get("ne_olur"):
            out.append((f"{m('plan')} {p.get('no', p.get('id'))}", str(p["ne_olur"])))
        if (p.get("tarif") or {}).get("istem"):
            out.append((f"{m('plan')} {p.get('no', p.get('id'))} {m('istem')}", str(p["tarif"]["istem"])))
    return out


def cop_bulgulari(y: dict[str, Any]) -> list[dict[str, str]]:
    taslak = [(str(t.get("ad") or i + 1), str(t.get("metin") or "")) for i, t in enumerate(y.get("metinler") or [])]
    return cop.denetle(taslak) + [
        f for yer, t in metin_parcalari(y) for f in cop.bul(t, yer) if f["kod"] != "somut_yok"
    ]


def kare_orani(klasor: Path, y: dict[str, Any]) -> tuple[int, int]:
    """(shots with their real frame on disk, shots that need one): an intertitle's frame is its own text, so it is
    neither a ready frame nor a missing one (audit Tur 13: "1/14" was shown with 0 real frames)."""
    planlar = [p for p in y.get("planlar") or [] if not p.get("ara_yazi")]
    hazir = sum(1 for p in planlar if p.get("kare") and _dosya(klasor, p["kare"]))
    return hazir, len(planlar)


def durum(klasor: Path, y: dict[str, Any], sorun: list[str]) -> str:
    """kaldi (the gate failed), taslak (visuals wanted and frames missing, recipe cards not accepted) or gecti.
    A file whose only problem is "no real visual yet" while recipe cards still wait on the person is a draft, not a
    failure; once the cards are accepted in place of frames, no real visual at all fails (audit Tur 13)."""
    hazir, hepsi = kare_orani(klasor, y)
    bekliyor = (y.get("teslim") or {}).get("gorsel_zorunlu") and hazir < hepsi and not y.get("tarif_kabul")
    if sorun and not (bekliyor and sorun == [m("gorsel_yok")] and bekleyenler(y)):
        return "kaldi"
    return "taslak" if bekliyor else "gecti"


# ---------------------------------------------------------------- #456: production routes on a recipe card
def yerel_durum(url: str = COMFYUI) -> bool:
    """True when a local ComfyUI answers on this computer (one short local request, never outside)."""
    import urllib.request  # noqa: PLC0415 - only the route check needs it

    if not url.startswith(("http://127.0.0.1", "http://localhost")):
        return False
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/system_stats", timeout=2) as r:  # noqa: S310 - local only
            return bool(r.status == 200)
    except OSError:
        return False


def yollar(p: dict[str, Any], yerel: bool, kanit: dict[str, float]) -> list[dict[str, Any]]:
    """The routes of one recipe card, recommended one first. A route the card itself gives (tarif.yollar) wins."""
    t = p.get("tarif") or {}
    tur = _beklenen_tur(p)
    v = YOL_VARSAYILAN[tur]
    ozel = {str(r.get("tur")): r for r in t.get("yollar") or [] if isinstance(r, dict)}
    miktar = v["miktar"] or max(1, int(float(p.get("sure") or 5)))
    bulut = fiyat.tahmin(str(ozel.get("bulut", {}).get("fiyat") or v["fiyat"]), miktar)
    out: list[dict[str, Any]] = [
        {"tur": "elle", "nerede": t.get("nerede"), "kart": t.get("kart"), "kalite": v["elle"][0], "dk": v["elle"][1],
         "tl": 0.0, "hazir": True},
        {"tur": "yerel", "nerede": m("yol_yerel_nerede"), "kart": v["yerel_kart"], "kalite": v["yerel"][0],
         "dk": v["yerel"][1], "tl": 0.0, "hazir": yerel, "durum": m("yol_yerel_var" if yerel else "yol_yerel_yok")},
        {"tur": "bulut", "nerede": bulut["arac"], "kart": v["bulut_kart"], "kalite": v["bulut"][0], "dk": v["bulut"][1],
         "tl": bulut["tl"], "hazir": True, "fiyat_etiketi": bulut["fiyat_etiketi"]},
    ]  # fmt: skip
    if t.get("hazir"):
        h = t["hazir"]
        out.append({"tur": "hazir", "nerede": h.get("link"), "lisans": h.get("lisans"), "kart": None,
                    "kalite": v["hazir"][0], "dk": v["hazir"][1], "tl": 0.0, "hazir": True})  # fmt: skip
    for r in out:
        r.update({k: x for k, x in ozel.get(r["tur"], {}).items() if k not in ("tur", "hazir", "durum")})
        r["kanit"] = float(kanit.get(str(r.get("kart") or ""), 0.0))
    sira = sorted(
        out,
        key=lambda r: (
            not r["hazir"],
            -r["kanit"],
            float(r["tl"]) > 0,  # no evidence for a paid tool: a free route first (production stays free/local)
            -KALITE.get(str(r["kalite"]), 0),
            float(r["tl"]),
            r["dk"],
        ),
    )
    sira[0]["onerilen"] = True
    sira[0]["neden"] = m("yol_neden_kanit" if sira[0]["kanit"] else "yol_neden_kalite")
    return sira


def yollari_doldur(y: dict[str, Any], yerel: bool) -> None:
    pf = (y.get("cita") or {}).get("pafta") or {}
    kanit = cita_motoru.kanit_agirligi(pf) if pf else {}
    for p in y.get("planlar") or []:
        if p.get("tarif"):
            p["tarif"]["yol_listesi"] = yollar(p, yerel, kanit)


def _kare_sorun(klasor: Path, p: dict[str, Any]) -> list[str]:
    pid, yer = str(p["id"]), str(p["kare"])
    f = _icinde(klasor, yer)
    if f is None or not f.is_file():
        return [m("kare_yok", plan=pid, yol=yer)]
    bilgi = p.get("kare_bilgi") or {}
    if _kod_karesi(p):
        return []  # an intertitle frame drawn from the shot's own text, rebuilt on every run
    out = []
    tur = _beklenen_tur(p)
    if icerik_turu(f) != tur:
        out.append(m("kare_tur", plan=pid, tur=m("tur_" + tur)))
    sinir = TURLER[tur]["mb"]
    if f.stat().st_size / 1e6 > sinir:
        out.append(m("kare_buyuk", plan=pid, mb=round(f.stat().st_size / 1e6, 1), sinir=sinir))
    beklenen = (p.get("tarif") or {}).get("birak")
    if beklenen and Path(yer).with_suffix("") != Path(str(beklenen)).with_suffix(""):
        out.append(m("kare_yer", plan=pid, yol=yer, beklenen=beklenen))
    if bilgi.get("sha256") != _sha(f):
        out.append(m("kare_degisti", plan=pid))
    return out


# ---------------------------------------------------------------- tools on this machine
def tarayici() -> str | None:
    """A Chromium browser for --print-to-pdf: ROTA_BROWSER, then Chrome, Edge, Chromium where they install."""
    env = os.environ.get("ROTA_BROWSER")
    adaylar = [env] if env else []
    for kok in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
        if kok:
            adaylar += [
                os.path.join(kok, "Google", "Chrome", "Application", "chrome.exe"),
                os.path.join(kok, "Microsoft", "Edge", "Application", "msedge.exe"),
            ]
    adaylar += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for c in adaylar:
        if c and Path(c).is_file():
            return c
    for ad in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        if shutil.which(ad):
            return shutil.which(ad)
    return None


def ffmpeg() -> str | None:
    return os.environ.get("ROTA_FFMPEG") or shutil.which("ffmpeg")


# ---------------------------------------------------------------- intertitle frames (the shot is its own text)
def _boyut(y: dict[str, Any]) -> tuple[int, int]:
    return (H, W) if str((y.get("video") or {}).get("oran")) == "9:16" else (W, H)


def ara_yazi_kareleri(klasor: Path, y: dict[str, Any]) -> None:
    """An intertitle shot's frame is its text on a card: drawn here, so it is real, not a stand-in."""
    exe = ffmpeg()
    if exe is None:
        return
    w, h = _boyut(y)
    for p in y.get("planlar") or []:
        if not p.get("ara_yazi") or (p.get("kare") and (p.get("kare_bilgi") or {}).get("kaynak") != "kod"):
            continue
        yer = f"kareler/{p['id']}.png"
        out = klasor / yer
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            yazi = _yazi_tipi(Path(tmp))
            satirlar, boy = card_text(str(p["ara_yazi"]), w, h)
            vf = "drawbox=x=60:y=60:w=iw-120:h=ih-120:color=0xb89a64@0.9:t=3," + _ortali(
                Path(tmp), yazi, "t", satirlar, boy, h // 2, "0xefe6d2"
            )
            try:
                _calistir(
                    [exe, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                     f"color=c=0x16130f:s={w}x{h}", "-vf", vf, "-frames:v", "1", str(out)],
                    Path(tmp),
                )  # fmt: skip
            except YapimHata:
                if yazi:
                    raise
                continue  # no font on this machine at all: the shot keeps its text, no card is drawn
        p["kare"], p["kare_bilgi"] = yer, {"kaynak": "kod", "zaman": _simdi()}


def _ortali(tmp: Path, yazi: str, ad: str, satirlar: list[str], boy: int, orta: int, renk: str, ek: str = "") -> str:
    """drawtext filters for lines centred one by one around the height orta (each line in its own text file)."""
    aralik = int(boy * 1.4)
    ust = orta - len(satirlar) * aralik // 2 + (aralik - boy) // 2
    out = []
    for i, s in enumerate(satirlar):
        (tmp / f"{ad}{i}.txt").write_text(s, encoding="utf-8")
        out.append(f"drawtext={yazi}textfile={ad}{i}.txt:expansion=none:fontcolor={renk}:fontsize={boy}:"
                   f"x=(w-text_w)/2:y={ust + i * aralik}{ek}")  # fmt: skip
    return ",".join(out)


# a system font with Turkish letters, handed to drawtext by file: fontconfig is not set up on every machine
# (a CI runner: "Cannot load default config file"), and a file path keeps the picture the same everywhere
# (28 Oct: an agent's run said "could not find the font": a process started with a trimmed environment has no WINDIR,
# so SystemRoot and the fixed Windows folder are asked too)
_WINDIR = os.environ.get("WINDIR") or os.environ.get("SystemRoot") or ""  # always set on Windows
YAZI_TIPLERI = (
    *(
        (Path(_WINDIR, "Fonts", n) for n in ("segoeui.ttf", "arial.ttf", "tahoma.ttf", "calibri.ttf"))
        if _WINDIR
        else ()
    ),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/TTF/DejaVuSans.ttf"),
    Path("/usr/share/fonts/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    Path("/Library/Fonts/Arial.ttf"),
)


def _yazi_tipi(tmp: Path) -> str:
    """drawtext's font option: the first system font found, copied next to the text (no drive colon in the filter),
    or "" so fontconfig chooses (the callers draw without text when that fails too)."""
    f = next((x for x in YAZI_TIPLERI if x.is_file()), None)
    if f is None:
        return ""
    shutil.copyfile(f, tmp / "yazi.ttf")
    return "fontfile=yazi.ttf:"


def card_text(metin: str, w: int, h: int) -> tuple[list[str], int]:
    """An intertitle's lines and font size that fit inside its card (60 px frame + 50 px air on each side). Nosferatu
    p13 (28 Oct): the second line ran below the card. A character is taken as 0.62 of the size (wider than Segoe UI,
    Arial and DejaVu Sans, the fonts drawn with), a line as 1.4 of it; the size steps down until every line fits."""
    inner_w, inner_h = w - 2 * 110, h - 2 * 110
    boy = max(24, h // 15)
    while True:
        satirlar = textwrap.wrap(" ".join(metin.split()), max(8, int(inner_w / (boy * 0.62)))) or [" "]
        if (len(satirlar) * boy * 1.4 <= inner_h and max(map(len, satirlar)) * boy * 0.62 <= inner_w) or boy <= 18:
            return satirlar, boy
        boy -= 2


def _sar(t: str, n: int) -> str:
    return "\n".join(textwrap.wrap(" ".join(t.split()), n)) or " "


def _calistir(cmd: list[str], cwd: Path, timeout: int = FFMPEG_TIMEOUT) -> None:
    r = subprocess.run(  # noqa: S603 - fixed argv; d9: ffmpeg and the browser get no key of the desk
        cmd, cwd=cwd, capture_output=True, timeout=timeout, check=False, env=ortam.temiz()
    )
    if r.returncode != 0:
        raise YapimHata(r.stderr.decode("utf-8", "replace")[-600:])


# ---------------------------------------------------------------- preview video
OPENING_S, KARARMA_SN = 2.5, 0.5


def _kararir(p: dict[str, Any]) -> bool:
    """The shot ends in a fade to black (gecis: kararma / fade); any other transition is a cut."""
    g = str(p.get("gecis") or "").casefold()
    return "karar" in g or "fade" in g


def onizleme(klasor: Path, y: dict[str, Any], out: Path) -> Path | None:
    """The animatic: an opening card, then the frames in shot order for their durations with the shot's number,
    framing and action in a corner, the planned fades, a running clock. A waiting shot is a slate with its card,
    never a fake frame; an intertitle is its own card. No sound is made up. Owner, 28 Oct: "only pictures in a row,
    what is it for?" - it is for feeling the scene's rhythm and length before the shoot."""
    exe = ffmpeg()
    planlar = [p for p in y.get("planlar") or [] if float(p.get("sure") or 0) > 0]
    if exe is None or not planlar:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        gecici = Path(tmp) / "o.mp4"
        yazi = _yazi_tipi(Path(tmp))
        try:
            _calistir(_animatik(exe, klasor, y, planlar, Path(tmp), yazi, gecici), Path(tmp))
        except YapimHata:
            if yazi:
                raise
            # no font file and no fontconfig on this machine: the same cut without any text
            _calistir(_animatik(exe, klasor, y, planlar, Path(tmp), None, gecici), Path(tmp))
        shutil.copyfile(gecici, out)
    return out


def _animatik(
    exe: str, klasor: Path, y: dict[str, Any], planlar: list[dict[str, Any]], tmp: Path, yazi: str | None, out: Path
) -> list[str]:
    """ffmpeg's argv for the animatic. yazi None: no text at all (frames, slates' frames, fades only)."""
    w, h = _boyut(y)
    norm = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,"
    norm += f"setsar=1,fps={FPS},format=yuv420p"
    toplam = sum(float(p["sure"]) for p in planlar)
    args = ["-f", "lavfi", "-t", f"{OPENING_S:.2f}", "-i", f"color=c=0x16130f:s={w}x{h}:r={FPS}"]
    acilis = f"drawbox=x=60:y=60:w=iw-120:h=ih-120:color=0xb89a64@0.9:t=3,{norm}"
    if yazi is not None:
        satir = [m("animatic_title"), str(y.get("baslik") or ""),
                 m("animatik_alt", n=len(planlar), sn=f"{toplam:.0f}")]  # fmt: skip
        boylar = (max(24, h // 14), max(18, h // 26), max(16, h // 34))
        orta = (h // 2 - h // 9, h // 2, h // 2 + h // 11)
        for i, (s, b, o) in enumerate(zip(satir, boylar, orta, strict=True)):
            if s.strip():
                acilis += "," + _ortali(tmp, yazi, f"a{i}_", _shorten(s, int((w - 240) / (b * 0.62))), b, o, "0xefe6d2")
    filt = [f"[0:v]{acilis},fade=t=out:st={OPENING_S - KARARMA_SN:.2f}:d={KARARMA_SN:.2f}[v0]"]
    kose = max(16, h // 34)  # the corner text's size
    for i, p in enumerate(planlar, 1):
        d = float(p["sure"])
        f = _dosya(klasor, p.get("kare"))
        if f is not None and icerik_turu(f) in ("gorsel", "video"):
            args += (["-loop", "1"] if icerik_turu(f) == "gorsel" else []) + ["-t", f"{d:.2f}", "-i", str(f)]
            zincir = f"[{i}:v]{norm},trim=duration={d:.2f},setpts=PTS-STARTPTS"
            if yazi is not None and not p.get("ara_yazi"):  # an intertitle is its own text: nothing over it
                bh = int(kose * 1.4) * 2 + 24
                bas = " \u00b7 ".join(x for x in (f"{m('plan')} {p.get('no', p.get('id'))}", str(p.get("kadraj") or ""),
                                                  f"{p['sure']} {m('sn')}") if x)  # fmt: skip
                n = int((w - 60) / (kose * 0.62))
                (tmp / f"k{i}a.txt").write_text(_shorten(bas, n)[0], encoding="utf-8")
                (tmp / f"k{i}b.txt").write_text(_shorten(str(p.get("ne_olur") or ""), n)[0], encoding="utf-8")
                zincir += (
                    f",drawbox=x=0:y=ih-{bh}:w=iw:h={bh}:color=black@0.55:t=fill"
                    f",drawtext={yazi}textfile=k{i}a.txt:expansion=none:fontcolor=0xe0c48c:fontsize={kose}:"
                    f"x=24:y=h-{bh - 12}"
                    f",drawtext={yazi}textfile=k{i}b.txt:expansion=none:fontcolor=0xefe6d2:fontsize={kose}:"
                    f"x=24:y=h-{bh - 12 - int(kose * 1.4)}"
                )
        else:
            args += ["-f", "lavfi", "-t", f"{d:.2f}", "-i", f"color=c=0x16130f:s={w}x{h}:r={FPS}"]
            zincir = f"[{i}:v]"
            if yazi is not None:
                (tmp / f"s{i}.txt").write_text(_levha(p, (w - 180) // 16), encoding="utf-8")
                zincir += (f"drawtext={yazi}textfile=s{i}.txt:expansion=none:fontcolor=0xefe6d2:fontsize=26:"
                           f"line_spacing=8:x=90:y=max(70\\,(h-text_h)/2),")  # fmt: skip
            zincir += f"drawbox=x=40:y=40:w=iw-80:h=ih-80:color=0x8a6d3b:t=2,{norm}"
        if i > 1 and _kararir(planlar[i - 2]):
            zincir += f",fade=t=in:st=0:d={KARARMA_SN:.2f}"
        if _kararir(p):
            zincir += f",fade=t=out:st={max(0.0, d - KARARMA_SN):.2f}:d={min(d, KARARMA_SN):.2f}"
        filt.append(zincir + f"[v{i}]")
    n = len(planlar) + 1
    son = "[out]" if yazi is None else "[cik];[cik]"
    filt.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0{son}")
    if yazi is not None:  # the scene's clock, from the first shot on
        filt[-1] += (f"drawtext={yazi}text='%{{pts\\:hms\\:-{OPENING_S}}}':fontcolor=0xefe6d2@0.85:"
                     f"fontsize={kose}:box=1:boxcolor=black@0.45:boxborderw=6:x=w-text_w-20:y=18:"
                     f"enable='gte(t\\,{OPENING_S})'[out]")  # fmt: skip
    # -xerror: a frame with bytes after its PNG end made ffmpeg loop forever, 79 MB of errors in 20 s (U2 report)
    # the graph goes inline: -filter_complex_script is gone in ffmpeg 8, "-/filter_complex" is 7.1+
    return [exe, "-hide_banner", "-loglevel", "error", "-y", "-xerror", *args, "-filter_complex", ";".join(filt),
            "-map", "[out]", "-c:v", "libx264", "-preset", "medium", "-crf", "26", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(out)]  # fmt: skip


def _shorten(t: str, n: int) -> list[str]:
    """t as one line of at most n characters, cut at a word with an ellipsis."""
    t = " ".join(t.split())
    if len(t) <= n:
        return [t]
    k = t[: n - 1]
    return [(k[: k.rfind(" ")] if k.rfind(" ") > n // 3 else k).rstrip(" ,.;:\u00b7") + "\u2026"]


def _levha(p: dict[str, Any], n: int) -> str:
    """n: characters per line that fit the frame (about 16 px a character at size 26)."""
    bas = f"{m('plan')} {p.get('no', p.get('id'))}  |  {p.get('kadraj', '')}  |  {p.get('sure')} {m('sn')}"
    satir = [bas, f"[ {m('kare_bekliyor')} ]", _sar(str(p.get("ne_olur") or ""), n)]
    tarif = p.get("tarif") or {}
    if tarif.get("nerede"):
        satir += [_sar(f"{m('nerede')}: {tarif['nerede']}", n), f"{m('birak')}: {tarif.get('birak', '')}"]
    return "\n".join(satir)


# ---------------------------------------------------------------- the page
def _e(x: Any) -> str:
    return html.escape("" if x is None else str(x))


INLINE_EDGE, INLINE_BYTES = 1600, 400_000  # an inlined picture: long side in px; smaller files go as they are


def _veri_url(f: Path) -> str:
    """A picture inlined into the page. A large frame goes in as a smaller JPEG (long side 1600 px); the original
    stays in the folder untouched. Nosferatu, 28 Oct: 13 full-size frames made the page 60 MB and the PDF 45 MB."""
    st = f.stat()
    kucuk = _shrink(str(f), st.st_mtime_ns, st.st_size) if st.st_size > INLINE_BYTES else None
    if kucuk is not None:
        return "data:image/jpeg;base64," + base64.b64encode(kucuk).decode()
    ek = f.suffix.lower()
    return f"data:{MIME.get(ek, 'application/octet-stream')};base64," + base64.b64encode(f.read_bytes()).decode()


@lru_cache(maxsize=64)
def _shrink(yol: str, _mtime: int, _boyut: int) -> bytes | None:
    """The picture at yol as a JPEG whose long side is at most INLINE_EDGE (quality about 82), or None when it is no
    raster picture, ffmpeg is missing or fails, or the result is not smaller (the page then carries the original)."""
    f, exe = Path(yol), ffmpeg()
    if exe is None or icerik_turu(f) != "gorsel":
        return None
    k = INLINE_EDGE
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "k.jpg"
        try:
            _calistir(
                [exe, "-hide_banner", "-loglevel", "error", "-y", "-i", str(f), "-frames:v", "1", "-vf",
                 f"scale='if(gt(iw,ih),min({k},iw),-2)':'if(gt(iw,ih),-2,min({k},ih))',format=yuvj420p",
                 "-q:v", "4", str(out)],
                Path(tmp), 60,
            )  # fmt: skip
        except (YapimHata, OSError, subprocess.TimeoutExpired):
            return None
        b = out.read_bytes() if out.is_file() else b""
    return b if b[:3] == b"\xff\xd8\xff" and len(b) < f.stat().st_size else None


def _tablo(sutunlar: list[str], satirlar: list[list[Any]], cls: str = "") -> str:
    th = "".join(f"<th>{_e(s)}</th>" for s in sutunlar)
    tr = "".join("<tr>" + "".join(f"<td>{_e(c)}</td>" for c in r) + "</tr>" for r in satirlar)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _tarif_karti(p: dict[str, Any]) -> str:
    t = p.get("tarif") or {}
    tur = _beklenen_tur(p)
    satir = [
        (m("nerede"), t.get("nerede")),
        (m("istem"), t.get("istem")),
        (m("olumsuz"), t.get("olumsuz")),
        (m("oran"), t.get("oran")),
        (m("tur"), m("tur_" + tur)),
        (m("birak"), t.get("birak")),
    ]
    dl = "".join(f"<dt>{_e(a)}</dt><dd{' class=istem' if a == m('istem') else ''}>{_e(b)}</dd>" for a, b in satir if b)
    return f'<div class="tarif"><div class="etiket">{_e(m("tarif_karti"))}</div><dl>{dl}</dl>{_yol_tablosu(t)}</div>'


def _yol_tablosu(t: dict[str, Any]) -> str:
    """#456: the routes of a recipe card with quality, time and TL; the recommended one is marked."""
    rows = []
    for r in t.get("yol_listesi") or []:
        ad = m("yol_" + r["tur"]) + (" \u2605 " + m("yol_onerilen") if r.get("onerilen") else "")
        nerede = str(r.get("nerede") or "") + (f" ({r['durum']})" if r.get("durum") else "")
        if r.get("lisans"):
            nerede += f" ({r['lisans']})"
        rows.append(
            f"<tr class='{'oner' if r.get('onerilen') else ''}{' kapali' if not r.get('hazir') else ''}'>"
            f"<td>{_e(ad)}</td><td>{_e(nerede)}</td><td>{_e(m('kalite_' + str(r['kalite'])))}</td>"
            f"<td>{_e(r['dk'])} {_e(m('dk'))}</td><td>{float(r['tl']):.0f} \u20ba</td></tr>"
        )
    if not rows:
        return ""
    neden = next((r.get("neden") for r in t["yol_listesi"] if r.get("onerilen")), "")
    th = "".join(f"<th>{_e(m(k))}</th>" for k in ("yol", "nerede", "kalite", "sure", "ucret"))
    return (
        f"<div class='yollar'><div class='etiket'>{_e(m('yollar'))}</div><div class='tw'><table><thead><tr>{th}"
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div><p class='neden'>{_e(neden)}</p></div>"
    )


def cita_bolumu(klasor: Path, y: dict[str, Any]) -> str:
    """#455 jury: the board's top examples beside our output, then the scoring table (a person scores; a model's
    score is only flagged as needed, never computed here)."""
    c = y["cita"]
    pf = c["pafta"]
    kartlar = []
    for o in pf.get("ornekler", [])[:3]:
        olc = " &middot; ".join(
            f"{_e(k)} {_e(f'{v:,}'.replace(',', '.'))}" for k, v in (o.get("olculer") or {}).items()
        )
        # a field nobody filled is left out: the page goes to other people (owner, 28 Oct: "model gerekir" looked
        # unfinished); yapim.json keeps what is missing for the desk
        ek = "".join(f"<p><b>{_e(m(a))}:</b> {_e(o[k])}</p>"
                     for k, a in (("yontem", "cita_yontem"), ("tepki", "cita_tepki")) if o.get(k))  # fmt: skip
        kartlar.append(
            f"<article class='ornek'><div class='puan'>{float(o.get('puan', 0)):.2f}</div>"
            f"<h3><a href='{_e(o['link'])}'>{_e(o.get('baslik') or o['link'])}</a></h3>"
            f"<p class='bilgi'>{_e(o.get('kaynak'))} &middot; {_e(o.get('tarih'))}</p><p class='bilgi'>{olc}</p>"
            f"{ek}</article>"
        )
    bizim = [f for g in c.get("bizim") or [] if (f := _dosya(klasor, g))] or gorseller(klasor, y)[:2]
    figs = "".join(
        f"<figure><img src='{_veri_url(f)}' alt=''><figcaption>{_e(f.name)}</figcaption></figure>"
        for f in bizim
        if icerik_turu(f) in ("gorsel", "svg")
    )
    ust = (
        f"<div class='cita-yan'><div class='cita-ornekler'>{''.join(kartlar)}</div>"
        f"<div class='cita-bizim'><div class='etiket'>{_e(m('cita_bizim'))}</div>"
        f"{figs or _e(m('kare_bekliyor'))}</div></div>"
    )
    puan = {str(r.get("olcut")): r for r in c.get("puanlar") or []}
    satirlar = [  # only the criteria a person scored; no table at all while none is scored
        [o, m("cita_ust_ornekler", n=min(3, pf.get("gercek", 0))), puan[o]["insan"]]
        for o in pf.get("olcutler") or []
        if (puan.get(o) or {}).get("insan")
    ]
    tablo = _tablo([m("cita_olcut"), m("cita_cita"), m("cita_insan")], satirlar) if satirlar else ""
    return f"<section class='cita'><h2>{_e(m('cita'))}</h2><p>{_e(m('cita_not'))}</p>{ust}{tablo}</section>"


def sayfa(klasor: Path, y: dict[str, Any], sorun: list[str], video: Path | None) -> str:
    planlar = list(y.get("planlar") or [])
    bekleyen = bekleyenler(y)
    toplam = sum(float(p.get("sure") or 0) for p in planlar)
    hazir, hepsi = kare_orani(klasor, y)
    parca: list[str] = []
    parca.append(
        f"<header><div class='ust'>{_e(m('yapim_dosyasi'))}</div><h1>{_e(y.get('baslik'))}</h1>"
        f"<p class='alt'>{_e(y.get('alt_baslik'))}</p><div class='olcu'>"
        f"<div><b>{len(planlar)}</b><span>{_e(m('plan_sayisi'))}</span></div>"
        f"<div><b>{toplam:.0f} {_e(m('sn'))}</b><span>{_e(m('toplam_sure'))}</span></div>"
        f"<div><b>{hazir}/{hepsi}</b><span>{_e(m('kare_sayisi'))}</span></div></div></header>"
    )
    d = durum(klasor, y, sorun)
    kabul = y.get("tarif_kabul") or {}
    if d == "gecti":  # a delivery: the page is what goes to a director, so no gate box; one quiet line at most
        if kabul:
            ek = m("tarif_kabul_not", kim=kabul.get("kim", ""), tarih=kabul.get("tarih", ""))
            parca.append(f"<p class='sessiz'>{_e(ek)}</p>")
    else:  # a draft or a failed gate: the person works on it, so it says what is missing
        li = "".join(f"<li>{_e(s)}</li>" for s in sorun)
        parca.append(
            f"<section class='kapi {d}'><h2>{_e(m('kapi'))}</h2>"
            f"<p><b>{_e(m('kapi_' + d))}</b> {_e(m('kare_orani', hazir=hazir, hepsi=hepsi))}</p>"
            f"{f'<ul>{li}</ul>' if li else ''}</section>"
        )
    bek = "".join(
        f"<li><a href='#{_e(p['id'])}'>{_e(m('plan'))} {_e(p.get('no', p['id']))}</a> &middot; "
        f"{_e((p.get('tarif') or {}).get('nerede'))} &rarr; <code>{_e((p.get('tarif') or {}).get('birak'))}</code></li>"
        for p in bekleyen
    )
    if bekleyen and d != "gecti":
        parca.append(
            f"<section class='bekliyor-kutu'><h2>{_e(m('senden_bekliyor'))}</h2>"
            f"<p>{_e(m('senden_bekliyor_ozet', n=len(bekleyen)))}</p><ol>{bek}</ol></section>"
        )
    if (y.get("cita") or {}).get("pafta"):
        parca.append(cita_bolumu(klasor, y))
    if y.get("kunye"):
        dl = "".join(f"<dt>{_e(k.get('ad'))}</dt><dd>{_e(k.get('deger'))}</dd>" for k in y["kunye"])
        parca.append(f"<section><h2>{_e(m('kunye'))}</h2><dl class='kunye'>{dl}</dl></section>")
    sut = [m("plan"), m("kadraj"), m("aci"), m("lens"), m("isik"), m("hareket"), m("sure"), m("gecis"), m("kare")]
    satirlar = [[p.get("no", p["id"]), *(p.get(a, "") for a in PLAN_ALANLARI), _kare_durum(klasor, p)] for p in planlar]
    parca.append(f"<section><h2>{_e(m('planlar'))}</h2>{_tablo(sut, satirlar, 'cekim')}</section>")
    kartlar = []
    for p in planlar:
        f = _dosya(klasor, p.get("kare"))
        if f is not None and icerik_turu(f) in ("gorsel", "svg"):  # who made the frame stays in yapim.json
            gorsel = f"<figure><img src='{_veri_url(f)}' alt=''></figure>"
        elif f is not None:
            gorsel = f"<div class='video-not'>{_e(p['kare'])}</div>"
        else:
            gorsel = f"<div class='bos'><span>{_e(m('kare_bekliyor'))}</span></div>"
        isik = f"<p class='isik'><b>{_e(m('isik'))}:</b> {_e(p['isik'])}</p>" if p.get("isik") else ""
        bilgi = " &middot; ".join(_e(p.get(a)) for a in ("kadraj", "aci", "lens", "hareket") if p.get(a))
        kartlar.append(
            f"<article class='plan' id='{_e(p['id'])}'><div class='kare'>{gorsel}</div><div class='yan'>"
            f"<h3>{_e(m('plan'))} {_e(p.get('no', p['id']))} <small>{_e(p.get('sure'))} {_e(m('sn'))}</small></h3>"
            f"<p class='bilgi'>{bilgi}</p><p>{_e(p.get('ne_olur'))}</p>"
            f"{isik}"
            f"{_tarif_karti(p) if p.get('tarif') and not p.get('kare') else ''}</div></article>"
        )
    parca.append(f"<section><h2>{_e(m('kareler'))}</h2>{''.join(kartlar)}</section>")
    if y.get("oyunculuk"):
        bloklar = []
        for k in y["oyunculuk"]:
            sut = [m("vurus"), *(m(a) for a in VURUS_ALANLARI)]
            rows = [
                [f"{v.get('vurus', '')} ({', '.join(v.get('planlar') or [])})", *(v.get(a, "") for a in VURUS_ALANLARI)]
                for v in k.get("vuruslar") or []
            ]
            bloklar.append(f"<h3>{_e(k.get('karakter'))}</h3>{_tablo(sut, rows, 'reji')}")
        parca.append(f"<section><h2>{_e(m('oyunculuk'))}</h2>{''.join(bloklar)}</section>")
    if y.get("sesler"):
        rows = [[s.get("plan", ""), s.get("not", "")] for s in y["sesler"]]
        parca.append(f"<section><h2>{_e(m('sesler'))}</h2>{_tablo([m('plan'), m('ses')], rows)}</section>")
    for t in y.get("tablolar") or []:
        parca.append(f"<section><h2>{_e(t.get('baslik'))}</h2>{_tablo(t['sutunlar'], t['satirlar'])}</section>")
    gor = [(g, f) for g in y.get("gorseller") or [] if (f := _dosya(klasor, g.get("yol")))]
    gor = [(g, f) for g, f in gor if icerik_turu(f) in ("gorsel", "svg")]  # inside the folder, a real picture only
    if gor:
        figs = "".join(
            f"<figure class='genis'><img src='{_veri_url(f)}' alt='{_e(g.get('aciklama'))}'>"
            f"<figcaption>{_e(g.get('aciklama'))}</figcaption></figure>"
            for g, f in gor
        )
        parca.append(f"<section><h2>{_e(m('gorseller'))}</h2>{figs}</section>")
    if video is not None:
        parca.append(
            f"<section class='onizleme'><h2>{_e(m('onizleme'))}</h2><p>{_e(m('onizleme_not'))}</p>"
            f"<video controls preload='metadata' src='{_e(video.name)}'></video>"
            f"<p class='yalniz-baski'>{_e(m('onizleme_pdf', dosya=video.name))}</p></section>"
        )
    if y.get("kanit"):  # sources: a web address is a link, a file of ours is only its name (no inner paths)
        li = "".join(
            f"<li><a href='{_e(k.get('url'))}'>{_e(k.get('ad'))}</a></li>"
            if str(k.get("url") or "").startswith(("http://", "https://"))
            else f"<li>{_e(k.get('ad'))}</li>"
            for k in y["kanit"]
        )
        parca.append(f"<section><h2>{_e(m('kanit'))}</h2><ul class='kanit'>{li}</ul></section>")
    parca.append(f"<footer>{_e(m('olusturma', tarih=_simdi()[:10]))}</footer>")
    return SABLON.replace("{baslik}", _e(y.get("baslik"))).replace("{govde}", "\n".join(parca))


def _kare_durum(klasor: Path, p: dict[str, Any]) -> str:
    if p.get("kare") and _dosya(klasor, p["kare"]):
        return "\u2713"
    return m("bekliyor") if p.get("tarif") else "-"


def pdf_yaz(sayfa_yolu: Path, out: Path) -> Path | None:
    exe = tarayici()
    if exe is None:
        return None
    with tempfile.TemporaryDirectory() as profil:  # a throwaway profile: never the person's own browser data
        _calistir(
            [exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profil}",
             "--no-pdf-header-footer", f"--print-to-pdf={out}", sayfa_yolu.resolve().as_uri()],
            sayfa_yolu.parent, BROWSER_TIMEOUT,
        )  # fmt: skip
    return out if out.is_file() and out.stat().st_size > 0 else None


def png_write(page: Path, out: Path, width: int = 1400, height: int = 1900) -> Path | None:
    """A picture of a local page with the same headless browser (the plan sheet's .png)."""
    exe = tarayici()
    if exe is None:
        return None
    with tempfile.TemporaryDirectory() as profile:
        _calistir(
            [exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
             "--hide-scrollbars", f"--window-size={width},{height}", f"--screenshot={out}", page.resolve().as_uri()],
            page.parent, BROWSER_TIMEOUT,
        )  # fmt: skip
    return out if out.is_file() and out.stat().st_size > 0 else None


def olustur(klasor: Path) -> dict[str, Any]:
    """Gate + page + PDF + preview for one run folder. The page is written even when the gate fails (it shows why)."""
    klasor = klasor.resolve()  # ffmpeg runs in a temp folder: every path it gets is absolute
    y = oku(klasor)
    ara_yazi_kareleri(klasor, y)
    yollari_doldur(y, yerel_durum())
    if y.get("mekan"):
        (klasor / MEKAN_SVG).write_text(mekan.ciz(y["mekan"], _metinler())[0], encoding="utf-8", newline="\n")
    yaz(klasor, y)
    sorun = kapi(klasor, y)
    d = durum(klasor, y, sorun)
    video = onizleme(klasor, y, klasor / ONIZLEME)
    (klasor / SAYFA).write_text(sayfa(klasor, y, sorun, video), encoding="utf-8", newline="\n")
    pdf = pdf_yaz(klasor / SAYFA, klasor / PDF)
    hazir, hepsi = kare_orani(klasor, y)
    return {
        "gecti": d == "gecti",
        "durum": d,
        "kare_orani": f"{hazir}/{hepsi}",
        "sorun": sorun,
        "sayfa": SAYFA,
        "pdf": pdf.name if pdf else None,
        "onizleme": video.name if video else None,
        "planlar": len(y.get("planlar") or []),
        "bekleyen": [p["id"] for p in bekleyenler(y)],
        "gorsel": [p.relative_to(klasor).as_posix() for p in gorseller(klasor, y)],
    }


def _simdi() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


SABLON = """<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{baslik}</title>
<style>
:root{--z:#f6f1e7;--k:#fffdf8;--y:#1d1915;--s:#6b6155;--c:#d9cfbe;--v:#8a5a1f;--ok:#2f6b3a;--no:#9b2c1f}
*{box-sizing:border-box}body{margin:0;background:var(--z);color:var(--y);font:15px/1.55 Georgia,"Times New Roman",serif}
main{max-width:1080px;margin:0 auto;padding:32px 16px 64px}
header{border-bottom:2px solid var(--y);padding-bottom:18px;margin-bottom:22px}
.ust{font:600 12px/1 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--v)}
h1{font-size:34px;line-height:1.15;margin:8px 0 4px}.alt{color:var(--s);margin:0 0 14px}
.olcu{display:flex;gap:28px;flex-wrap:wrap}.olcu b{display:block;font-size:22px}
.olcu span{font:12px system-ui,sans-serif;color:var(--s)}
h2{font:700 13px/1.2 system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--v);
 border-top:1px solid var(--c);padding-top:18px;margin:30px 0 12px}
h3{font-size:19px;margin:0 0 6px}h3 small{font:13px system-ui,sans-serif;color:var(--s)}
.kapi{border-left:5px solid var(--no);background:var(--k);padding:4px 16px 8px}
.kapi.gecti{border-color:var(--ok)}.kapi.taslak{border-color:#b7791f;background:#fff8e8}
.yollar{margin-top:10px}.yollar .etiket{font:700 11px system-ui,sans-serif;letter-spacing:.14em;
 text-transform:uppercase;color:var(--v)}.yollar tr.oner td{background:#f1f7ee;font-weight:600}
.yollar tr.kapali td{color:var(--s)}
.yollar .neden{font:12px system-ui,sans-serif;color:var(--s);margin:4px 0 0}
.cita-yan{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:16px;margin:10px 0 14px}
.cita-ornekler{display:grid;gap:10px}.ornek{background:var(--k);border:1px solid var(--c);padding:10px 12px;
 position:relative}.ornek h3{font-size:15px;margin:0 32px 4px 0}.ornek p{margin:2px 0;font-size:13px}
.ornek .puan{position:absolute;right:10px;top:8px;font:700 15px system-ui,sans-serif;color:var(--v)}
.cita-bizim{background:var(--k);border:1px solid var(--v);padding:10px}.cita-bizim .etiket{font:700 11px
 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--v);margin-bottom:6px}
.cita-bizim img{width:100%;display:block;border:1px solid var(--c);margin-bottom:6px}
.sessiz{font:13px system-ui,sans-serif;color:var(--s)}
.uyari{color:var(--no);font-weight:600}.kapi h2{border:0;padding-top:8px;margin:6px 0}
.bekliyor-kutu{background:#fbf3e2;border:1px dashed var(--v);padding:4px 16px 10px;margin-top:16px}
.bekliyor-kutu h2{border:0;padding-top:8px;margin:6px 0}
dl.kunye{display:grid;grid-template-columns:180px 1fr;gap:6px 16px;margin:0}
dl.kunye dt{color:var(--s)}dl.kunye dd{margin:0}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;background:var(--k);font:13px/1.4 system-ui,sans-serif}
th,td{border:1px solid var(--c);padding:6px 8px;text-align:left;vertical-align:top}th{background:#efe6d6}
.plan{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:18px;background:var(--k);
 border:1px solid var(--c);padding:14px;margin:0 0 14px;break-inside:avoid}
.kare img{width:100%;display:block;border:1px solid var(--c)}figure{margin:0}
figcaption{font:12px system-ui,sans-serif;color:var(--s);margin-top:4px}
.bos{aspect-ratio:4/3;border:2px dashed var(--c);display:grid;place-items:center;background:
 repeating-linear-gradient(45deg,#f3ecdf 0 12px,#efe7d8 12px 24px)}
.bos span{font:700 13px system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--v)}
.bilgi{font:13px system-ui,sans-serif;color:var(--s);margin:0 0 6px}.isik{font-size:14px}
.tarif{border:1px solid var(--v);background:#fffaf0;padding:10px 12px;margin-top:10px}
.tarif .etiket{font:700 11px system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--v)}
.tarif dl{margin:6px 0 0;font:13px/1.45 system-ui,sans-serif}.tarif dt{color:var(--s);margin-top:6px}.tarif dd{margin:0}
.tarif dd.istem{font-family:ui-monospace,Consolas,monospace;font-size:12px;background:#f4eee2;padding:6px 8px;
 white-space:pre-wrap;word-break:break-word}
code{font-family:ui-monospace,Consolas,monospace;font-size:12px;background:#efe6d6;padding:1px 4px}
figure.genis img{width:100%;background:var(--k);border:1px solid var(--c)}
video{width:100%;max-width:960px;background:#000;display:block}.yalniz-baski{display:none}
ul.kanit{font:14px system-ui,sans-serif}footer{margin-top:40px;font:12px system-ui,sans-serif;color:var(--s)}
@media (max-width:720px){.plan,.cita-yan{grid-template-columns:1fr}dl.kunye{grid-template-columns:1fr}
 h1{font-size:27px}}
@media print{body{background:#fff;font-size:11pt}main{padding:0;max-width:none}video{display:none}
 .yalniz-baski{display:block}.plan{border-color:#ccc}h2{break-after:avoid}section{break-inside:auto}
 @page{size:A4;margin:14mm}}
</style></head><body><main>
{govde}
</main></body></html>
"""


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] in ("olustur", "topla"):
        klasor = Path(argv[1])
        out = olustur(klasor) if argv[0] == "olustur" else topla(klasor)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if argv[0] == "topla" or out["gecti"] else 1
    if len(argv) == 4 and argv[0] == "birak":
        try:
            print(json.dumps(birak(Path(argv[1]), argv[2], Path(argv[3])), ensure_ascii=False, indent=2))
        except YapimHata as e:
            print(str(e), file=sys.stderr)
            return 1
        return 0
    print(__doc__.split("CLI:", 1)[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    raise SystemExit(main(sys.argv[1:]))
