"""The free built-in music maker (31 Oct, row 9): when no producer can make music, production_start still leaves a file.

A small synthesiser in the standard library plus ffmpeg (loudness to -14 LUFS, a little room), with no account and no
licence question: the notes are written here. Three moods, the same seed gives the same file. NOBODY HAS LISTENED to
what
it makes, so everything that shows it carries the muzik_etiket words of ses_yolu.json; it is a working stand-in, never
called good. A plucked string, a soft bass, a bell and a pad over a small chord loop.
"""

from __future__ import annotations

import math
import random
import re
import subprocess
from array import array
from pathlib import Path
from typing import Any

from rota_shared import ortam, yetenek

from pano_core import kontrol, ses_ara

SR = 22050  # ffmpeg brings it to 44.1 kHz; half the rate keeps a 30 s film under a few seconds of pure Python
LUFS, TEPE = -13.6, -2.0  # measured from the finished file: about -14 LUFS; AAC adds up to 1 dB to the peak
EN_AZ_SN, EN_COK_SN = 5.0, 180.0
# bpm: the tempo before fitting whole bars to the length; akorlar: MIDI notes low to high; desen: which string each
# eighth plucks; davul: kick and hat on or off; parlak: how bright the string is
PRESETLER: dict[str, dict[str, Any]] = {
    "sicak": {"bpm": 96, "parlak": 0.35, "davul": True, "hihat": 0.4, "ezgi": True,
              "akorlar": [[50, 57, 62, 66, 69, 76], [47, 54, 59, 62, 66, 74], [43, 50, 59, 62, 66, 74], [45, 52, 59, 62,
                  67, 76]],
              "desen": [0, 3, 1, 4, 2, 5, 3, 4]},
    "enerjik": {"bpm": 124, "parlak": 0.65, "davul": True, "hihat": 1.0, "ezgi": True,
                "akorlar": [[45, 52, 57, 60, 64, 69], [41, 48, 57, 60, 65, 69], [48, 55, 60, 64, 67, 72], [43, 50, 59,
                    62, 67, 71]],
                "desen": [0, 2, 3, 4, 0, 5, 3, 4]},
    "sakin": {"bpm": 72, "parlak": 0.2, "davul": False, "hihat": 0.0, "ezgi": False,
              "akorlar": [[48, 55, 60, 64, 67, 72], [45, 52, 57, 60, 64, 69], [41, 48, 57, 60, 65, 72], [43, 50, 59, 62,
                  67, 74]],
              "desen": [0, 3, 2, 4, 1, 5, 2, 4]},
}  # fmt: skip
TAKMA = {"warm": "sicak", "energetic": "enerjik", "calm": "sakin", "hizli": "enerjik", "dinamik": "enerjik",
         "samimi": "sicak", "huzurlu": "sakin", "yumusak": "sakin"}  # fmt: skip


def preset_sec(metin: str) -> str:
    """The mood a prompt names, in the person's words; a warm bed when it names none."""
    t = yetenek.anahtar(str(metin or ""))
    for s in t.split():
        if s in PRESETLER:
            return s
        if s in TAKMA:
            return TAKMA[s]
    return "sicak"


def _hz(n: float) -> float:
    return 440.0 * 2 ** ((n - 69) / 12)


def _tel(n: int, sn: float, parlak: float, rng: random.Random) -> array:
    """A plucked string (Karplus-Strong): a burst of noise fed back through a soft filter."""
    adet, p = int(SR * sn), max(2, int(SR / _hz(n)))
    y = array("f", [rng.uniform(-1, 1) for _ in range(p)]) + array("f", bytes(4 * max(0, adet - p)))
    a, b = 0.5 * (1 + parlak), 0.5 * (1 - parlak)
    for i in range(p, adet):
        y[i] = 0.9965 * (a * y[i - p] + b * y[i - p - 1])
    return y


def _bas(n: int, sn: float) -> array:
    w, out = 2 * math.pi * _hz(n) / SR, array("f")
    for i in range(int(SR * sn)):
        t = i / SR
        out.append((math.sin(w * i) + 0.45 * math.sin(2 * w * i)) * math.exp(-t * 2.6) * min(1.0, t / 0.006))
    return out


def _can(n: int, sn: float) -> array:
    w, out = 2 * math.pi * _hz(n) / SR, array("f")
    for i in range(int(SR * sn)):
        t = i / SR
        out.append(
            math.sin(w * i + 1.6 * math.exp(-t * 7) * math.sin(3.51 * w * i)) * math.exp(-t * 3.4) * min(1.0, t / 0.002)
        )
    return out


def _yatak(notalar: list[int], sn: float) -> array:
    wler, out = [2 * math.pi * _hz(n) / SR for n in notalar], array("f")
    for i in range(int(SR * sn)):
        t = i / SR
        zarf_ = min(1.0, t / 0.35) * max(0.0, min(1.0, (sn - t) / 0.5))
        out.append(sum(math.sin(w * i) for w in wler) / len(wler) * zarf_)
    return out


def _davul() -> array:
    out, faz = array("f"), 0.0
    for i in range(int(SR * 0.28)):
        t = i / SR
        faz += 2 * math.pi * (52 + 70 * math.exp(-t * 38)) / SR
        out.append(math.sin(faz) * math.exp(-t * 13))
    return out


def _zil(rng: random.Random) -> array:
    onceki, out = 0.0, array("f")
    for i in range(int(SR * 0.05)):
        x = rng.uniform(-1, 1)
        out.append((x - onceki) * math.exp(-i / SR * 70))  # a first difference: the noise's high end
        onceki = x
    return out


def _ekle(yol: list[array], x: array, t: float, g: float, pan: float = 0.0) -> None:
    i = int(t * SR)
    if i >= len(yol[0]):
        return
    sol, sag = g * math.cos((pan + 1) * math.pi / 4), g * math.sin((pan + 1) * math.pi / 4)
    a, b = yol
    for j in range(min(len(x), len(a) - i)):
        v = x[j]
        a[i + j] += v * sol
        b[i + j] += v * sag


def _ham(preset: str, sn: float, seed: int) -> array:
    """The notes as interleaved 32-bit floats."""
    d, rng = PRESETLER[preset], random.Random(f"{preset}:{seed}")  # noqa: S311 (muzik tohumu, guvenlik degil)
    olcu_sn = 4 * 60.0 / d["bpm"]
    olcu = max(2, round(sn / olcu_sn))
    olcu_sn = sn / olcu  # whole bars fill the length: the last chord lands on the end
    vurus = olcu_sn / 4
    adet = int((sn + 0.5) * SR)
    yol = [array("f", bytes(4 * adet)), array("f", bytes(4 * adet))]
    tel = {(n, b): _tel(n, b, d["parlak"], rng) for ch in d["akorlar"] for n in ch for b in (1.5,)}
    bas = {ch[0]: _bas(ch[0], min(1.0, vurus * 2)) for ch in d["akorlar"]}
    kick, hat = _davul(), [_zil(rng) for _ in range(3)]
    for no in range(olcu):
        ch, t0, son = d["akorlar"][no % len(d["akorlar"])], no * olcu_sn, no == olcu - 1
        if son:  # the close: one chord, let ring, no rhythm
            for i, n in enumerate(ch):
                _ekle(yol, tel[(n, 1.5)], t0 + i * 0.035, 0.5, (i - 2.5) * 0.1)
            _ekle(yol, bas[ch[0]], t0, 0.5)
            continue
        for i, s in enumerate(d["desen"]):
            t = t0 + i * vurus / 2 + rng.gauss(0, 0.003) + (0.018 if i % 2 else 0)
            _ekle(
                yol,
                tel[(ch[s], 1.5)],
                max(0.0, t),
                0.42 + (0.08 if i % 4 == 0 else 0) + rng.gauss(0, 0.02),
                (s - 2.5) * 0.14,
            )
        if no >= 1 or not d["davul"]:
            _ekle(yol, bas[ch[0]], t0, 0.6)
        if no >= 2:
            _ekle(yol, _yatak(ch[2:5], olcu_sn + 0.3), t0, 0.14)
        if d["davul"] and no >= 1:
            for k in (0, 2.5) if d["bpm"] < 110 else (0, 1, 2, 3):
                _ekle(yol, kick, t0 + k * vurus, 0.5)
            for k in range(8):
                _ekle(yol, hat[k % 3], t0 + k * vurus / 2, 0.05 * d["hihat"], 0.25)
        if d["ezgi"] and no >= 2:
            _ekle(yol, _can(ch[-1], 1.3), t0, 0.26, 0.15)
            _ekle(yol, _can(ch[-2], 1.3), t0 + vurus * 2, 0.22, 0.15)
    tepe = max(1e-6, max(max(abs(x) for x in yol[0]), max(abs(x) for x in yol[1])))
    out = array("f", bytes(8 * adet))
    out[0::2], out[1::2] = yol[0], yol[1]
    for i, x in enumerate(out):
        out[i] = math.tanh(1.1 * x / tepe) * 0.8  # a soft edge, never a clipped one
    return out


def _calis(argv: list[str], girdi: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(argv, input=girdi, capture_output=True, timeout=300, check=False, env=ortam.temiz())  # noqa: S603 - fixed argv


def olc(ff: str, f: Path) -> dict[str, float | None]:
    """Loudness and true peak, measured from the finished file."""
    e = _calis(
        [ff, "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"]
    ).stderr.decode("utf-8", "replace")
    s = e[e.rfind("Summary:") :] if "Summary:" in e else ""
    i, p = re.findall(r"I:\s+(-?[\d.]+) LUFS", s), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return {"lufs": float(i[-1]) if i else None, "tepe": float(p[-1]) if p else None}


def yap(cikti: Path, preset: str = "sicak", sn: float = 30.0, seed: int = 16) -> dict[str, Any]:
    """Writes the file and measures it. Raises RuntimeError when ffmpeg is missing or fails: the caller says so."""
    ff, _ = kontrol.araclar()
    if not ff:
        raise RuntimeError("ffmpeg_yok")
    preset = preset if preset in PRESETLER else "sicak"
    sn = max(EN_AZ_SN, min(EN_COK_SN, float(sn)))
    ham = _ham(preset, sn, seed).tobytes()
    gir = [ff, "-hide_banner", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0"]
    oda = "aecho=0.8:0.6:45|90:0.18|0.10,highpass=f=55,lowpass=f=10000,"
    bitis = f"afade=t=out:st={max(0.0, sn - 0.9):.3f}:d=0.9,atrim=0:{sn:.3f}"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    gecici = cikti.with_name(cikti.stem + ".tmp" + cikti.suffix)
    r = _calis(
        [
            *gir,
            "-af",
            f"{oda}{bitis},loudnorm=I={LUFS}:TP={TEPE}:LRA=11,aresample=44100,alimiter=limit=0.75:level=disabled",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-y",
            str(gecici),
        ],
        ham,
    )
    if r.returncode != 0 or not gecici.is_file():
        raise RuntimeError("ffmpeg_hata")
    o = olc(ff, gecici)
    # loudnorm drifts on a short piece: one correction from the file; the limiter, not less gain, holds the peak
    # (a quiet piece with one high note stayed at -15.6 LUFS)
    if o["lufs"] is not None and o["tepe"] is not None:
        kazanc = -14.0 - o["lufs"]
        if abs(kazanc) >= 0.2:
            r = _calis(
                [
                    ff,
                    "-hide_banner",
                    "-v",
                    "error",
                    "-i",
                    str(gecici),
                    "-af",
                    f"volume={kazanc:.2f}dB,alimiter=limit=0.84:level=disabled",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-y",
                    str(cikti),
                ]
            )
            if r.returncode != 0:
                raise RuntimeError("ffmpeg_hata")
            gecici.unlink()
    if gecici.is_file():
        gecici.replace(cikti)
    return {"preset": preset, "sn": sn, **olc(ff, cikti), "etiket": ses_ara.sozler()["muzik_etiket"]}
