"""Seeing and hearing check before delivery (U1, skeleton step 7): the desk watches and listens to a delivered video or
audio file itself and gives a critique card: what is broken, at which second, how to fix it (TR + EN).

Measured with ffmpeg/ffprobe (the verifier's checks, packages/deneyim/agents/verifier.md; the criteria idea from
earshot's critique card, MIT, method only): length and size, key frames as PNG into the card's folder, loudness
(about -14 LUFS for short video, or the target of the job's kind: pano_core.ring), silence, clipping, black and
frozen frames, and the aspect ratio the job asked for
(the card's "format", e.g. "9:16"). No ffmpeg: the card says "not measured" (durum "yapilamadi"), nothing crashes.

Red items (kirmizi) hold the delivery button at "waiting for the check" (pano_core.kart.kabul); the person may still
accept with a written reason. A separate reviewer's note comes through kart.kontrol_notu; the agent that produced the
work can never review its own work.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared import ortam

METIN_DOSYA = Path(__file__).resolve().parents[1] / "veri_tohum" / "kontrol_metin.json"
MEDYA = frozenset({".mp4", ".mov", ".webm", ".mkv", ".m4v", ".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"})
HEDEF_LUFS, LUFS_PAY = -14.0, 3.0  # short video target; outside +-3 LU is a yellow item
HEDEF_TEPE, SARI = -1.0, "sari"  # true peak limit (G21)
# peaks over -1 dBFS for 2+ audio frames: clipped (a lossy codec smears a 0 dBFS square down to -0.2..-0.8)
KIRPMA_DB = -1.0
KARE_SAYISI, ZAMAN_ASIMI = 4, 600


@lru_cache(maxsize=1)
def _metinler() -> dict[str, dict[str, str]]:
    d = json.loads(METIN_DOSYA.read_text(encoding="utf-8"))
    return {"tr": d["tr"], "en": d["en"]}


def _sn(x: float, dil: str) -> str:
    s = f"{x:.1f}".removesuffix(".0")
    return s.replace(".", ",") if dil == "tr" else s


def _yazi(key: str, **kw: Any) -> dict[str, str]:
    """One text in both languages; seconds are written the way each language writes them."""
    out = {}
    for dil, t in _metinler().items():
        out[dil] = t[key].format(**{k: _sn(v, dil) if isinstance(v, float) else v for k, v in kw.items()})
    return out


def _madde(kod: str, seviye: str = "", bas: float | None = None, son: float | None = None, **kw: Any) -> dict[str, Any]:
    """One item; its level comes from the one table (teslim_dene.SEVIYE) unless a caller overrides it."""
    if not seviye:
        from pano_core.teslim_dene import SEVIYE  # noqa: PLC0415 - teslim_dene imports this module

        seviye = SEVIYE[kod]
    zaman = {} if bas is None else {"bas": round(bas, 2), "son": round(son if son is not None else bas, 2)}
    sorun = _yazi(kod, **({"bas": bas, "son": son} if bas is not None else {}), **kw)
    duzelt = _yazi(kod + "_duzelt", **kw)
    return {"kod": kod, "seviye": seviye, **zaman, "tr": sorun["tr"], "en": sorun["en"], "duzelt": duzelt}


def araclar() -> tuple[str | None, str | None]:
    """ffmpeg and ffprobe: ROTA_FFMPEG / ROTA_FFPROBE first (the same switch pano_core.yapim reads), else the PATH,
    else ffprobe next to the ffmpeg found."""
    ff = os.environ.get("ROTA_FFMPEG") or shutil.which("ffmpeg")
    fp = os.environ.get("ROTA_FFPROBE") or shutil.which("ffprobe")
    if ff and not fp:
        yan = Path(ff).with_name("ffprobe" + Path(ff).suffix)
        fp = str(yan) if yan.is_file() else None
    return ff, fp


def yapilamadi(key: str, dosya: str = "", **kw: Any) -> dict[str, Any]:
    return {"dosya": dosya, "durum": "yapilamadi", "neden": _yazi(key, dosya=dosya, **kw), "maddeler": [], "kirmizi": 0,
            "sari": 0, "sonuc": "yapilamadi"}  # fmt: skip


def _araliklar(zamanlar: list[float], adim: float) -> list[tuple[float, float]]:
    """Clipped audio-frame times -> ranges (frames closer than 0.25 s join); a single frame alone is not a range."""
    out: list[list[float]] = []
    n: list[int] = []
    for t in sorted(zamanlar):
        if out and t - out[-1][1] <= 0.25:
            out[-1][1] = t
            n[-1] += 1
        else:
            out.append([t, t])
            n.append(1)
    return [(a, b + adim) for (a, b), c in zip(out, n, strict=True) if c >= 2]


def _oran_metni(w: int, h: int) -> str:
    from math import gcd

    g = gcd(w, h) or 1
    return f"{w // g}:{h // g}"


def _oran(fmt: str) -> float | None:
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[:x/]\s*(\d+(?:\.\d+)?)\s*", str(fmt or ""))
    return float(m.group(1)) / float(m.group(2)) if m and float(m.group(2)) else None


def olc(dosya: Path, kare_klasoru: Path, format: str | None = None, ad: str = "") -> dict[str, Any]:  # noqa: A002
    """The critique card of one file. kare_klasoru gets the key frames (PNG); ad is the name shown on the card."""
    from pano_core import ring  # noqa: PLC0415 - ring reads this module's tools

    ad = ad or dosya.name
    cita = ring.proje_citasi(kare_klasoru)  # the job's bar, on a delivery check of a job that has one
    ff, fp = araclar()
    if not ff or not fp:
        return yapilamadi("yok_ffmpeg", ad)
    if not dosya.is_file():
        return yapilamadi("yok_dosya", ad)
    dosya = dosya.resolve()  # ffmpeg runs in a temp folder: every path it gets is absolute
    try:
        r = subprocess.run(  # noqa: S603 - fixed argv, the file is a path inside the project folder
            [fp, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,sample_aspect_ratio",
             "-of", "json", str(dosya)],
            capture_output=True, timeout=60, check=False, env=ortam.temiz(),  # d9: no key reaches ffprobe
        )  # fmt: skip
        bilgi = json.loads(r.stdout or b"{}")
    except (OSError, subprocess.TimeoutExpired, ValueError) as e:
        return yapilamadi("okunamadi", ad, neden=type(e).__name__)
    akis = bilgi.get("streams") or []
    v = next((s for s in akis if s.get("codec_type") == "video"), None)
    a = next((s for s in akis if s.get("codec_type") == "audio"), None)
    try:
        sure = float((bilgi.get("format") or {}).get("duration") or 0)
    except ValueError:
        sure = 0.0
    if not (v or a) or sure <= 0:
        return yapilamadi("okunamadi", ad, neden=(r.stderr or b"").decode("utf-8", "replace").strip()[-160:] or "?")
    kart: dict[str, Any] = {"dosya": ad, "durum": "olculdu", "sure": round(sure, 2), "maddeler": [], "kareler": []}
    maddeler: list[dict[str, Any]] = kart["maddeler"]
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [ff, "-hide_banner", "-nostats", "-i", str(dosya)]
        if v:
            cmd += ["-vf", "blackdetect=d=0.2:pix_th=0.10,freezedetect=n=0.003:d=1"]
        if a:  # loudness, silence and per-frame peaks in one pass; the peaks go to a file next to it (cwd = tmp)
            cmd += ["-af", "ebur128=peak=true,silencedetect=n=-50dB:d=0.5,astats=metadata=1:reset=1,"
                    "ametadata=mode=print:key=lavfi.astats.Overall.Peak_level:file=tepe.txt"]  # fmt: skip
        try:
            r = subprocess.run(  # noqa: S603 - fixed argv
                [*cmd, "-f", "null", "-"],
                cwd=tmp,
                capture_output=True,
                timeout=ZAMAN_ASIMI,
                check=False,
                env=ortam.temiz(),
            )
        except (OSError, subprocess.TimeoutExpired) as e:
            return yapilamadi("okunamadi", ad, neden=type(e).__name__)
        log = (r.stderr or b"").decode("utf-8", "replace")
        tepe = (Path(tmp) / "tepe.txt").read_text(encoding="utf-8", errors="replace") if a else ""
    siyah = [(float(x), float(y)) for x, y in re.findall(r"black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)", log)]
    for b, s in siyah:
        maddeler.append(_madde("siyah", bas=b, son=s))
    bas = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", log)]
    bit = [float(x) for x in re.findall(r"freeze_end:\s*([\d.]+)", log)]
    kok = ring.kok_bul(kare_klasoru)
    kapanis = sure - ring.kapanis_payi(sure, ring.tutma_sn(kok) if kok else 0.0)
    for i, b in enumerate(bas):
        s = bit[i] if i < len(bit) else sure
        # a hold that ends the film is a closing up to its allowance; only what is before it is frozen
        if s >= sure - 0.25:
            s = min(s, kapanis)
            if s - b < 1.0:  # freezedetect's own minimum (d=1 above)
                continue
        if not any(b < ys and s > yb for yb, ys in siyah):  # a black stretch is also "frozen": say it once
            maddeler.append(_madde("donuk", bas=b, son=s))
    if v:
        w, h = int(v.get("width") or 0), int(v.get("height") or 0)
        sar = _oran(str(v.get("sample_aspect_ratio") or "1:1").replace("0:1", "1:1")) or 1.0
        kart["boyut"] = f"{w}x{h}"
        iste = _oran(format or "")
        if iste and w and h and abs(w * sar / h - iste) / iste > 0.02:
            maddeler.append(_madde("oran", var=_oran_metni(round(w * sar), h), iste=str(format).strip()))
        kart["kareler"] = _kareler(ff, dosya, sure, kare_klasoru)
    if a:
        sb = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", log)]
        se = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", log)]
        for i, b in enumerate(sb):
            s = se[i] if i < len(se) else sure
            if s - b >= 1.0:  # a breath is not a hole
                maddeler.append(_madde("sessiz", bas=max(0.0, b), son=s))
        times = re.findall(r"pts_time:([\d.]+)\s*\n\s*lavfi\.astats\.Overall\.Peak_level=(-?[\d.]+|-?inf)", tepe)
        kirp = [float(t) for t, p in times if "inf" not in p and float(p) >= KIRPMA_DB]
        for b, s in _araliklar(kirp, 0.03):
            maddeler.append(_madde("kirpma", bas=b, son=min(s, sure)))
        lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)  # the summary is the last one
        ses = (cita or {}).get("ses") or {}  # G21: the target of this kind of job; none: short video
        if lufs:
            kart["lufs"] = float(lufs[-1])
            hedef, pay = float(ses.get("lufs", HEDEF_LUFS)), float(ses.get("pay", LUFS_PAY))
            if abs(kart["lufs"] - hedef) > pay:
                maddeler.append(
                    ring.madde("lufs_tur", SARI, lufs=str(kart["lufs"]), hedef=str(int(hedef)))
                    if ses
                    else _madde("lufs", lufs=str(kart["lufs"]), hedef=str(int(hedef)))
                )
        tepe = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)  # true peak, in the same summary
        if tepe:
            kart["tepe"] = float(tepe[-1])
            sinir = float(ses.get("tepe", HEDEF_TEPE))
            if kart["tepe"] > sinir and not any(m["kod"] == "kirpma" for m in maddeler):
                maddeler.append(ring.madde("tepe", SARI, tepe=str(kart["tepe"]), sinir=str(int(sinir))))
    elif v:
        maddeler.append(_madde("ses_yok"))
    if v:  # the ring's measures (T6, event rate, hook); the card puts them beside the job's bar (work_rules.ozet)
        kart["ring_olcum"] = ring.olc_video(dosya, ring.tutma_sn(kok) if kok else 0.0)
        if cita:
            maddeler += ring.maddeler(cita, kart["ring_olcum"])
    maddeler.sort(key=lambda x: (x.get("bas", -1), x["kod"]))
    from pano_core.teslim_dene import _kapat  # noqa: PLC0415 - the one verdict rule (red, yellow, none)

    return _kapat(kart)


def _kareler(ff: str, dosya: Path, sure: float, klasor: Path) -> list[str]:
    """KARE_SAYISI frames spread over the video, as PNG; their names (inside klasor). A failure leaves none."""
    try:
        klasor.mkdir(parents=True, exist_ok=True)
        for eski in klasor.glob("kare_*.png"):
            eski.unlink()
        subprocess.run(  # noqa: S603 - fixed argv
            [ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(dosya), "-vf",
             f"fps={KARE_SAYISI}/{max(sure, 0.1):.3f}", "-frames:v", str(KARE_SAYISI), "kare_%02d.png"],
            cwd=klasor, capture_output=True, timeout=ZAMAN_ASIMI, check=False, env=ortam.temiz(),
        )  # fmt: skip
    except (OSError, subprocess.TimeoutExpired):
        return []
    return sorted(p.name for p in klasor.glob("kare_*.png"))


def medya_mi(yol: str) -> bool:
    return Path(str(yol)).suffix.lower() in MEDYA
