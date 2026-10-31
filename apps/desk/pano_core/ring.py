"""The reference ring (Y1): the quality bar of a job as numbers measured from the best real examples of its kind.

A ring is the same shape for every kind of job (veri_tohum/ring/<kind>.json): the words that find it, its examples
with their measured rows, the limits of the kind. The launch film is the first data; a new kind is a new file, no
code. Bands are always computed from the examples (bant): a typed band cannot exist, and a row with no measurement
says "not measured".

A job with no seeded ring starts empty; its research card drops example films into plan/ring/ and the desk measures
them itself (proje_olc), so an agent never reports a number of its own.

    plan/cita.json   what the delivery check reads: the ring's kind, the loudness target, the project's measurements
    plan/CITA.md     the same bar in words, for the agent and the person

The measures are the 29 Oct ring method in plain Python + ffmpeg (no numpy, nothing to install beyond ffmpeg):
tests/contract/test_ring_olcum.py holds them to the recorded numbers. Measures: ffprobe, then 8 grey frames a second
at 320 px wide.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from array import array
from collections import deque
from functools import lru_cache
from operator import sub
from pathlib import Path
from statistics import median, pstdev
from typing import Any

from rota_shared import ortam, yetenek

from pano_core import kontrol

TOHUM = Path(__file__).resolve().parents[1] / "veri_tohum" / "ring"
CITA_MD = "plan/CITA.md"
CITA_JSON = "plan/cita.json"
ORNEK_KLASOR = "plan/ring"
MD_IZ = "<!-- ellipix ring -->"  # a CITA.md without this line is someone's own writing and is never overwritten
TAM_ORAN = 0.7  # the core band: the narrowest range holding 7 of 10 examples (the ring's rule)
EN_AZ_ORNEK = 3  # fewer measured examples than this give no band
FPS, GENISLIK, PENCERE_SN, PENCERE_ADIM = 8, 320, 2, 4
OLAY_TABAN, OLAY_KAT = 12, 2  # a frame change this big, and this many times the motion in the second around it
EN_COK_SN = 600  # shortcut: a longer file is measured on its first 10 minutes, measure it whole when one needs it
EN_COK_ORNEK = 10
ZAMAN_ASIMI = 300
SES_HZ = 8000
_DIL = ("tr", "en")
EN_AZ, EN_COK = "\u2265 ", "\u2264 "


@lru_cache(maxsize=1)
def _metinler() -> dict[str, dict[str, str]]:
    return json.loads((TOHUM / "metin.json").read_text(encoding="utf-8"))


def yazi(key: str, **kw: Any) -> dict[str, str]:
    return {d: _metinler()[d][key].format(**{k: (v[d] if isinstance(v, dict) else v) for k, v in kw.items()})
            for d in _DIL}  # fmt: skip


@lru_cache(maxsize=1)
def _katalog() -> tuple[dict[str, Any], ...]:
    return tuple(json.loads((TOHUM / "olculer.json").read_text(encoding="utf-8"))["video"])


@lru_cache(maxsize=1)
def _halkalar() -> tuple[dict[str, Any], ...]:
    return tuple(
        json.loads(f.read_text(encoding="utf-8"))
        for f in sorted(TOHUM.glob("*.json"))
        if f.stem not in ("olculer", "metin", "ses")
    )


@lru_cache(maxsize=1)
def _ses_turleri() -> tuple[dict[str, Any], ...]:
    return tuple(json.loads((TOHUM / "ses.json").read_text(encoding="utf-8"))["turler"])


# ---------------------------------------------------------------- the bar
def bant(degerler: list[float], yon: str) -> dict[str, float] | None:
    """The core band of the measured values: both ends for aralik, one for en_az / en_cok. Too few values: None."""
    v = sorted(x for x in degerler if isinstance(x, (int, float)) and not isinstance(x, bool))
    if len(v) < EN_AZ_ORNEK:
        return None
    k = math.ceil(len(v) * TAM_ORAN)
    if yon == "en_az":
        return {"min": v[len(v) - k]}
    if yon == "en_cok":
        return {"max": v[k - 1]}
    i = min(range(len(v) - k + 1), key=lambda j: v[j + k - 1] - v[j])
    return {"min": v[i], "max": v[i + k - 1]}


def _bos(tur: str = "genel") -> dict[str, Any]:
    return {"tur": tur, "ad": yazi("bu_is"), "ornekler": [], "sinirlar": {}, "gozle": []}


def _olculer(r: dict[str, Any]) -> list[dict[str, Any]]:
    """The ring's rows: the catalog + the ring's limits + the band computed from its examples."""
    out = []
    ornek = r.get("ornekler") or []
    for o in _katalog():
        deger = [(e.get("olculer") or {}).get(o["kod"]) for e in ornek]
        satir = {**o, **(r.get("sinirlar") or {}).get(o["kod"], {})}
        if o["yon"] == "var":
            var = [x for x in deger if x is not None]
            satir["var"], satir["n"] = sum(1 for x in var if x), len(var)
        else:
            satir["bant"] = bant(deger, o["yon"])
        out.append(satir)
    return out


def bul(metin: str, kind: str = "") -> dict[str, Any]:
    """The ring of a job from its own words: a seeded one when its words match, else an empty one of the job's kind.
    A film job measures even with an empty ring, so it gets the rows; another job has none until it has a measurer."""
    t = yetenek.anahtar(str(metin or ""))
    r = next((h for h in _halkalar() if re.search(h["anahtar"], t)), None)
    r = dict(r) if r else _bos(kind or "genel")
    if r.get("olcer") or kind == "video":
        r["olculer"] = _olculer(r)
    else:
        r["olculer"] = []
    # the kind's own sound first (a local business film inside the launch ring), then the ring's, then the job's words
    alt = next((s for s in r.get("ses_turleri") or [] if re.search(s["anahtar"], t)), None)
    r["ses"] = {k: alt[k] for k in ("lufs", "pay", "tepe")} if alt else r.get("ses") or ses_hedefi(metin)
    for x in r["olculer"] if alt else []:  # the table shows that one bar, not a band of its own beside it
        if x["kod"] == "lufs":
            x["bant"], x["hedef"] = {"min": alt["lufs"] - alt["pay"], "max": alt["lufs"] + alt["pay"]}, True
        elif x["kod"] == "tepe_dbtp":
            x["bant"], x["hedef"] = {"max": alt["tepe"]}, True
    return r


def ses_hedefi(metin: str) -> dict[str, Any]:
    """G21: the loudness target by kind of job. {} = the check's short-video default."""
    t = yetenek.anahtar(str(metin or ""))
    h = next((s for s in _ses_turleri() if re.search(s["anahtar"], t)), None)
    return {k: h[k] for k in ("lufs", "pay", "tepe")} if h else {}


def dolu_mu(r: dict[str, Any]) -> bool:
    return any(s.get("bant") or s.get("n") for s in r.get("olculer") or [])


def _sayi(x: float, s: dict[str, Any], dil: str) -> str:
    x = x * s.get("carpan", 1)
    t = f"{x:.2f}".rstrip("0").rstrip(".") if abs(x) < 10 else f"{x:.1f}".removesuffix(".0")
    return t.replace(".", ",") if dil == "tr" else t


def _birlikte(t: str, s: dict[str, Any], dil: str) -> str:
    b = (s.get("birim") or {}).get(dil, "")
    return f"{s.get('on_ek', '')}{t}" + (f" {b}" if b and not b.startswith("/") else b)


def _yazili_deger(x: Any, s: dict[str, Any]) -> dict[str, str]:
    if x is None:
        return yazi("olculmedi")
    if s["yon"] == "var":
        return yazi("ses_var" if x else "ses_yok")
    return {d: _birlikte(_sayi(float(x), s, d), s, d) for d in _DIL}


def cita_yazisi(s: dict[str, Any]) -> dict[str, str]:
    """One bar row in words: "27-54 s", "at least %76", "yes in 10 of 10"."""
    if s["yon"] == "var":
        if not s.get("n"):
            return yazi("olculmedi")
        return yazi("cita_var", n=s["n"], var=s["var"])
    if s.get("yalniz_sinir"):  # every example sits at the same edge: the band says nothing, the floor is the bar
        return _sinir_yazisi(s)
    b = s.get("bant")
    if not b:
        return yazi("olculmedi")
    out = {}
    for d in _DIL:
        if "min" in b and "max" in b:
            aralik = f"{_sayi(b['min'], s, d)} \u2013 {_sayi(b['max'], s, d)}"
            out[d] = _birlikte(aralik, s, d)
        elif "min" in b:
            out[d] = EN_AZ + _birlikte(_sayi(b["min"], s, d), s, d)
        else:
            out[d] = EN_COK + _birlikte(_sayi(b["max"], s, d), s, d)
    return out


def _sinir_yazisi(s: dict[str, Any]) -> dict[str, str]:
    if "alt" in s:
        return {d: EN_AZ + _birlikte(_sayi(float(s["alt"]), s, d), s, d) for d in _DIL}
    if "ust" in s:
        return {d: EN_COK + _birlikte(_sayi(float(s["ust"]), s, d), s, d) for d in _DIL}
    return yazi("ses_sart", sn=s["zorunlu_sure"])


def durum(s: dict[str, Any], x: Any, olcum: dict[str, Any]) -> str:
    """olculmedi / bilgi / alt (below the kind's floor) / disinda (off the core band) / icinde."""
    if x is None:
        return "olculmedi"
    if s["yon"] == "var":
        if x:
            return "icinde"
        return "alt" if (olcum.get("sure") or 0) > s.get("zorunlu_sure", math.inf) else "disinda"
    if s.get("kapi") is False:
        return "bilgi"
    if ("alt" in s and x < s["alt"]) or ("ust" in s and x > s["ust"]):
        return "alt"
    if s.get("yalniz_sinir"):
        return "icinde"
    b = s.get("bant")
    if not b:
        return "olculmedi"
    return "disinda" if x < b.get("min", -math.inf) or x > b.get("max", math.inf) else "icinde"


def kiyasla(r: dict[str, Any], olcum: dict[str, Any]) -> list[dict[str, Any]]:
    """The delivery beside the bar: one row per measure, numbers as measured, nothing filled in."""
    out = []
    for s in r.get("olculer") or []:
        x = (olcum or {}).get(s["kod"])
        out.append({"kod": s["kod"], "ad": s["ad"], "cita": cita_yazisi(s), "deger": _yazili_deger(x, s), "ham": x,
                    "durum": durum(s, x, olcum or {}), "hedef": bool(s.get("hedef"))})  # fmt: skip
    return out


def _ozet_yonlu(r: dict[str, Any], o: dict[str, Any], ozet: dict[str, str]) -> dict[str, str]:
    """A vertical film held to horizontal examples hears it beside its numbers; the verdict does not change."""
    if not o.get("dikey") or r.get("ornek_yonu") != "yatay":
        return ozet
    uyari = _metinler()
    return {d: f"{ozet[d]} {uyari[d]['dikey_uyari']}" for d in ozet}


def ekran(r: dict[str, Any], kontrol_kartlari: list[Any] | None = None) -> dict[str, Any]:
    """What the card shows: the bar, its examples, every measured delivery beside it. Ready words, both languages."""
    ornek = r.get("ornekler") or []
    teslim = []
    for c in kontrol_kartlari or []:
        o = c.get("ring_olcum") if isinstance(c, dict) else None
        if not isinstance(o, dict):
            continue
        satir = kiyasla(r, o)
        olculen = [x for x in satir if x["durum"] in ("icinde", "disinda", "alt")]
        teslim.append({
            "dosya": c.get("dosya", ""),
            "satirlar": satir,
            "ozet": _ozet_yonlu(r, o, yazi("teslim_ozet", dosya=str(c.get("dosya", "")), n=len(olculen),
                         icinde=sum(1 for x in olculen if x["durum"] == "icinde"),
                         alt=sum(1 for x in olculen if x["durum"] == "alt"))),
        })  # fmt: skip
    return {
        "tur": r.get("tur"),
        "dolu": dolu_mu(r),
        "baslik": yazi("baslik", tur=r["ad"]),
        "alt": yazi("alt_dolu", n=len(ornek)) if dolu_mu(r) else yazi("alt_bos"),
        "sutun": {k: yazi("sutun_" + k) for k in ("olcu", "cita", "teslim")},
        "durum_ad": {k: yazi(k) for k in ("icinde", "disinda", "alt", "olculmedi", "bilgi")},
        "satirlar": [
            {"kod": s["kod"], "ad": s["ad"], "nedir": s.get("nedir"), "cita": cita_yazisi(s)}
            for s in r.get("olculer") or []
        ],  # fmt: skip
        "gozle": [{**g, "neden": yazi("gozle_kim")} for g in r.get("gozle") or []],
        "olcum_not": yazi("olcum_not"),
        "ornekler_baslik": yazi("ornekler"),
        "ornekler": [{f: e.get(f) for f in ("ad", "yapan", "tarih", "link") if e.get(f)} for e in ornek[:EN_COK_ORNEK]],
        "teslim": teslim,
    }


def istem(r: dict[str, Any]) -> list[str]:
    """The prompt lines of a ring with numbers. The examples are data."""
    L = [f"Measured quality bar ({len(r.get('ornekler') or [])} real examples; also in {CITA_MD}). The desk measures "
         "the delivered film itself and puts it beside these; a value under a floor holds the delivery:"]  # fmt: skip
    for s in r.get("olculer") or []:
        c = cita_yazisi(s)["en"]
        taban = f"; floor {_sinir_yazisi(s)['en']}" if "alt" in s or "ust" in s or "zorunlu_sure" in s else ""
        L.append(f"- {s['ad']['en']}: {c}{taban}")
    L += [f"- {g['ad']['en']}: {g['cita']['en']} (not measured by the desk; the reviewer looks)"
          for g in r.get("gozle") or []]  # fmt: skip
    L.append(yazi("olcum_not")["en"])
    return L


# ---------------------------------------------------------------- the project folder
def md(r: dict[str, Any]) -> str:
    """The bar in words, in the person's language first; the agent reads the numbers."""
    t = _metinler()["tr"]
    L = [MD_IZ, t["md_baslik"].format(tur=r["ad"]["tr"]), "", t["md_ust"], "", t["md_tablo"], "|---|---|---|"]
    for s in r.get("olculer") or []:
        taban = _sinir_yazisi(s)["tr"] if "alt" in s or "ust" in s or "zorunlu_sure" in s else "-"
        L.append(f"| {s['ad']['tr']} | {cita_yazisi(s)['tr']} | {taban} |")
    if r.get("gozle"):
        L += ["", t["md_gozle"]]
        L += [f"- {g['ad']['tr']}: {g['cita']['tr']}" for g in r["gozle"]]
    L += ["", t["olcum_not"]]
    if r.get("ornek_yonu") == "yatay":
        L += ["", t["dikey_uyari"]]
    L += ["", t["md_ornek"]]
    for e in r.get("ornekler") or []:
        adlar = (e.get("ad") or e.get("dosya"), e.get("yapan"), e.get("tarih"), e.get("link"))
        L.append("- " + " \u00b7 ".join(x for x in adlar if x))
    return "\n".join(L) + "\n"


def _json_oku(f: Path) -> dict[str, Any]:
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def proje_olc(kok: Path) -> list[dict[str, Any]]:
    """Measure the example films the research card dropped into plan/ring/, each once (name + size)."""
    eski = {(e.get("dosya"), e.get("boyut")): e for e in _json_oku(kok / CITA_JSON).get("ornekler") or []
            if isinstance(e, dict)}  # fmt: skip
    out = []
    klasor = kok / ORNEK_KLASOR
    icerik = klasor.iterdir() if klasor.is_dir() else ()
    dosyalar = sorted(f for f in icerik if f.is_file() and kontrol.medya_mi(f.name))
    for f in dosyalar[:EN_COK_ORNEK]:
        k = (f.name, f.stat().st_size)
        out.append(eski.get(k) or {"ad": f.name, "dosya": f.name, "boyut": k[1], "kanit": "A", "olculer": olc_video(f)})
    return out


def proje_ring(r: dict[str, Any], kok: Path | None) -> dict[str, Any]:
    """The ring with the project's own measured examples added (read only). Bands follow them."""
    ek = _json_oku(kok / CITA_JSON).get("ornekler") or [] if kok else []
    if not ek:
        return r
    out = {**r, "ornekler": [*(r.get("ornekler") or []), *[e for e in ek if isinstance(e, dict)]], "olcer": "video"}
    out["olculer"] = _olculer(out)
    return out


def projeye_yaz(kok: Path, r: dict[str, Any]) -> dict[str, Any]:
    """plan/cita.json and, when there are numbers, plan/CITA.md. Same bytes, no write; a person's or the research
    card's own CITA.md is left alone."""
    (kok / "plan").mkdir(parents=True, exist_ok=True)
    ek = proje_olc(kok)
    veri = {"tur": r.get("tur"), "ses": r.get("ses") or {}, "ornekler": ek}
    metin = json.dumps(veri, ensure_ascii=False, indent=1)
    f = kok / CITA_JSON
    if not f.is_file() or f.read_text(encoding="utf-8") != metin:
        f.write_text(metin, encoding="utf-8")
    r2 = proje_ring(r, kok)
    m = kok / CITA_MD
    if dolu_mu(r2) and (not m.is_file() or m.read_text(encoding="utf-8").startswith(MD_IZ)):
        yeni = md(r2)
        if not m.is_file() or m.read_text(encoding="utf-8") != yeni:
            m.write_text(yeni, encoding="utf-8")
    return r2


def plan_onayinda(store: Any, plan: dict[str, Any], kok: Path) -> None:
    """For the plan's approval: the job's bar is in its folder before any card starts (the first card's prompt writes
    it otherwise)."""
    projeye_yaz(kok, bul(str(plan.get("hayal") or ""), str(plan.get("tur") or "")))


def kok_bul(kare_klasoru: Path) -> Path | None:
    """The project folder of a delivery check (<project>/kontrol/<work>/...). A code step's rough cut (<...>/kareler)
    is not a delivery: None, so a rough cut is not held to the finished film's bar."""
    p = Path(kare_klasoru).parts
    if "kontrol" not in p:
        return None
    i = len(p) - 1 - p[::-1].index("kontrol")
    return Path(*p[:i]) if i else None


def proje_citasi(kare_klasoru: Path) -> dict[str, Any] | None:
    """What a delivery check holds this file to.
    shortcut: read from the project folder, which an agent can write; the card's own table (work_rules.ozet) is
    computed from the plan and cannot be edited, move this to work_rules.kapi_karti when kart.py passes the store."""
    kok = kok_bul(kare_klasoru)
    if not kok or not (kok / CITA_JSON).is_file():
        return None
    v = _json_oku(kok / CITA_JSON)
    tur = str(v.get("tur") or "genel")
    seed = next((dict(h) for h in _halkalar() if h.get("tur") == tur), None) or _bos(tur)
    if seed.get("olcer") or v.get("ornekler"):
        seed["olculer"] = _olculer(seed)
    else:
        seed["olculer"] = []
    r = proje_ring(seed, kok)
    r["ses"] = v.get("ses") or {}
    r["_cita_var"] = (kok / CITA_MD).is_file()
    return r


def madde(kod: str, seviye: str, **kw: Any) -> dict[str, Any]:
    s = yazi(kod, **kw)
    return {"kod": kod, "seviye": seviye, "tr": s["tr"], "en": s["en"], "duzelt": yazi(kod + "_duzelt", **kw)}


def maddeler(r: dict[str, Any], olcum: dict[str, Any]) -> list[dict[str, Any]]:
    """The check items of a delivered film against its ring. Loudness and peak are said once, by pano_core.kontrol."""
    if not dolu_mu(r) and (r.get("olculer") or not r.get("_cita_var")):  # a film's bar is measured, never just written
        return [madde("cita_yok", "kirmizi")]
    out = []
    for x in kiyasla(r, olcum):
        if x["kod"] in ("lufs", "tepe_dbtp"):
            continue
        s = next(a for a in r["olculer"] if a["kod"] == x["kod"])
        if s["yon"] == "var":  # no sound on a short film is already said by the check (ses_yok)
            if x["durum"] == "alt":
                out.append(madde("ses_zorunlu", "kirmizi"))
        elif x["durum"] == "alt":
            # the floor decides red; the person reads one bar, the table's
            out.append(madde("cita_alt", "kirmizi", ad=x["ad"], deger=x["deger"], cita=x["cita"]))
        elif x["durum"] == "disinda":
            out.append(madde("cita_disi", "sari", ad=x["ad"], deger=x["deger"], cita=x["cita"]))
    return out


# ---------------------------------------------------------------- the measures
def _bilgi(fp: str, f: Path) -> tuple[int, int, float, bool] | None:
    r = subprocess.run(  # noqa: S603 - fixed argv, the file is a path the desk chose
        [fp, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", str(f)],
        capture_output=True, timeout=60, check=False, env=ortam.temiz(),
    )  # fmt: skip
    d = json.loads(r.stdout or b"{}")
    akis = d.get("streams") or []
    v = next((s for s in akis if s.get("codec_type") == "video"), None)
    if not v or not v.get("width"):
        return None
    sure = float((d.get("format") or {}).get("duration") or 0)
    return int(v["width"]), int(v["height"]), sure, any(s.get("codec_type") == "audio" for s in akis)


def _fark(a: bytes, b: bytes) -> float:
    return sum(map(abs, map(sub, a, b))) / len(a)


def _olay_sn(d: list[float]) -> float:
    """Sudden changes a second: a frame that stands out from the motion around it. Steady motion, however fast, has no
    peak, so it is not counted (a film slowed down to lower the old count of every big frame change only got worse)."""
    n = 0
    for i, x in enumerate(d):
        kom = d[max(0, i - FPS) : i] + d[i + 1 : i + 1 + FPS]
        if x > OLAY_TABAN and kom and x >= max(d[max(0, i - 1) : i + 2]) and x >= OLAY_KAT * median(kom):
            n += 1
    return round(n / (len(d) / FPS), 2)


def kapanis_payi(sure: float, tut: float = 0.0) -> float:
    """How much of a film's end may stand still as its closing: the last tenth, or what the film itself holds."""
    return max(sure * 0.1, tut)


def tutma_sn(kok: Path) -> float:
    """The longest data-hold the project's film page declares (seconds), 0 when it declares none."""
    en = 0.0
    for f in [*kok.glob("*.html"), *kok.glob("*/*.html")]:
        try:
            en = max(
                [en, *(float(x) for x in re.findall(r"data-hold=[\"']([\d.]+)[\"']", f.read_text("utf-8", "replace")))]
            )
        except (OSError, ValueError):
            continue
    return en


def _kare_olcu(ff: str, f: Path, w: int, h: int, tut: float | None = None) -> dict[str, Any]:
    """Frame measures from a stream of grey frames; only the last 2 seconds stay in memory."""
    yuk = round(h * GENISLIK / w / 2) * 2
    n = GENISLIK * yuk
    pr = subprocess.Popen(  # noqa: S603 - fixed argv
        [ff, "-v", "error", "-t", str(EN_COK_SN), "-i", str(f), "-vf", f"fps={FPS},scale={GENISLIK}:{yuk},format=gray",
         "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=ortam.temiz(),
    )  # fmt: skip
    pencere_n = PENCERE_SN * FPS
    son: deque[bytes] = deque(maxlen=pencere_n + 1)
    d: list[float] = []
    ch: list[float] = []
    ilk_std, kare = None, 0
    assert pr.stdout is not None  # noqa: S101 - PIPE above
    with pr.stdout as cik:
        while len(buf := cik.read(n)) == n:
            if son:
                d.append(_fark(son[-1], buf))
            else:
                ilk_std = pstdev(buf)
            son.append(buf)
            if kare >= pencere_n and (kare - pencere_n) % PENCERE_ADIM == 0:
                ch.append(_fark(son[0], buf))
            kare += 1
    pr.wait(timeout=30)
    if not d:
        return {}
    uzun = cur = 0
    # a delivery's closing hold is not a frozen stretch; the ring's examples are measured whole (lansman.json is
    # the record)
    for x in d if tut is None else d[: len(d) - round(kapanis_payi(len(d) / FPS, tut) * FPS)]:
        cur = cur + 1 if x < 0.5 else 0
        uzun = max(uzun, cur)
    ilk = next((i for i, x in enumerate(d) if x > 0.35), None)
    bas = d[: 3 * FPS]
    out = {
        "olay_sn": _olay_sn(d),
        "donuk_sn": round(uzun / FPS, 2),
        "ilk_hareket_sn": round(ilk / FPS, 2) if ilk is not None else None,
        "ilk3_hareket": round(sum(bas) / len(bas), 2),
        "ilk_kare_std": round(ilk_std or 0, 1),
    }
    if ch:
        out["t6"] = round(sum(1 for c in ch if c > 6) / len(ch), 2)
        out["t12"] = round(sum(1 for c in ch if c > 12) / len(ch), 2)
    return out


def _kesimler(ff: str, f: Path) -> list[float]:
    r = subprocess.run(  # noqa: S603 - fixed argv
        [ff, "-hide_banner", "-t", str(EN_COK_SN), "-i", str(f), "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f",
         "null", "-"],
        capture_output=True, timeout=ZAMAN_ASIMI, check=False, env=ortam.temiz(),
    )  # fmt: skip
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", (r.stderr or b"").decode("utf-8", "replace"))]


def _ses_sicramalari(ff: str, f: Path) -> list[float]:
    """When the sound jumps: a rise in loudness (10 ms steps, against 30 ms before) well above the film's usual
    rises."""
    r = subprocess.run(  # noqa: S603 - fixed argv
        [ff, "-hide_banner", "-loglevel", "error", "-t", str(EN_COK_SN), "-i", str(f), "-vn", "-ac", "1", "-ar",
         str(SES_HZ), "-f", "s16le", "-"],
        capture_output=True, timeout=ZAMAN_ASIMI, check=False, env=ortam.temiz(),
    )  # fmt: skip
    x = array("h", r.stdout[: len(r.stdout) // 2 * 2])
    if sys.byteorder == "big":
        x.byteswap()
    adim = SES_HZ // 100
    e = [math.sqrt(sum(v * v for v in x[i : i + adim]) / adim) for i in range(0, len(x) - adim + 1, adim)]
    art = [max(0.0, e[i] - e[i - 3]) for i in range(3, len(e))]
    if not art or not max(art):
        return []
    esik = sum(art) / len(art) + 2 * pstdev(art)
    out: list[float] = []
    for i, v in enumerate(art):  # the first step over the line, once per 100 ms: that is where the hit starts
        t = (i + 3) * 0.01
        if v >= esik and (not out or t - out[-1] >= 0.1):
            out.append(t)
    return out


def _vurus_kare(kesim: list[float], sicrama: list[float]) -> float | None:
    """How far a hard cut sits from the sound's nearest jump, in frames at 30 fps (the median). From the finished file:
    the music's beat grid is a calculation, and in one measured film it was 8 frames off the heard drum."""
    if len(kesim) < 2 or not sicrama:
        return None
    return round(median(min(abs(c - s) for s in sicrama) * 30 for c in kesim), 1)


def _ses_olcu(ff: str, f: Path) -> dict[str, Any]:
    r = subprocess.run(  # noqa: S603 - fixed argv
        [ff, "-hide_banner", "-nostats", "-t", str(EN_COK_SN), "-i", str(f), "-af", "ebur128=peak=true", "-f", "null",
         "-"],
        capture_output=True, timeout=ZAMAN_ASIMI, check=False, env=ortam.temiz(),
    )  # fmt: skip
    e = (r.stderr or b"").decode("utf-8", "replace")
    s = e[e.rfind("Summary:") :] if "Summary:" in e else ""
    i, p = re.findall(r"I:\s+(-?[\d.]+) LUFS", s), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return {"lufs": float(i[-1]) if i else None, "tepe_dbtp": float(p[-1]) if p else None}


def olc_video(dosya: Path, tut: float | None = None) -> dict[str, Any]:
    """The ring's measures of one film. A failure leaves its rows out: they read "not measured", never a guess."""
    ff, fp = kontrol.araclar()
    if not ff or not fp:
        return {}
    f = Path(dosya).resolve()
    try:
        b = _bilgi(fp, f)
        if not b:
            return {}
        w, h, sure, ses = b
        out: dict[str, Any] = {"sure": round(sure, 1), "ses_var": ses, "dikey": h > w, **_kare_olcu(ff, f, w, h, tut)}
        kesim = _kesimler(ff, f)
        out["sert_kesim_sn"] = round(len(kesim) / min(sure, EN_COK_SN), 3) if sure > 0 else None
        if ses:
            out.update(_ses_olcu(ff, f))
            out["vurus_kare"] = _vurus_kare(kesim, _ses_sicramalari(ff, f))
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return {}
    return out
