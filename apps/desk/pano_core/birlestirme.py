"""Merge gate (birlestirme kapisi, pillar 2): a project's parts come from different cards and routes; before they are
put together, a model-free check that every planned step has its part and each part is the kind it says it is.

    kapi(adimlar, parcalar, klasor=None) -> {"tamam", "adimlar": [...], "bekliyor": [step ids], "sorunlar": [...]}

adimlar: the planned steps [{"id", "ne", "cikti_turu"?}] (cikti_turu: rota_shared.kosu.TURLER; none = any kind).
parcalar: the run log's records of this plan (rota_shared.kosu.temiz); a step's latest record counts, and only a done
one ("tamam") delivers. With the project folder, a part's file must be inside it (yapim._icinde) and its bytes must be
its kind (yapim.icerik_turu for pictures and video); a folder with yapim.json also passes the production gate
(yapim.kapi), so its waiting shots stay "bekliyor" too. Steps of the measure stage come after delivery and are left out.

A made file nobody uses is not delivered (d4, after ohmygame's "a generated file is not part of the game until the game
uses it"): once a final delivery exists (yapim.json, or a text file a check-stage step delivered), every production
step's file must be named in it. One that is not becomes advice (``tavsiyeler``, ``kullanilmayan``), never a failure:
the person may have left it out on purpose. ``teslim`` lists the files that were searched, so the advice says how it
was checked. A step's done evidence (pack ``bitti_kaniti``, d5) is read from the folder the same way: advice, not a
failure, and the row says what was found.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rota_shared import kosu as kosu_bicimi
from rota_shared import paket

from pano_core import belge_ac, teslim_dene, yapim
from pano_core.kart import m

SONRA = ("olcum",)  # stages that follow the delivery
URETIM = "uretim"  # the stage whose files must end up in the delivery
TESLIM = ("kontrol",)  # the stages whose delivered text is the final delivery (with yapim.json)
METIN_SINIR = 2 * 1024 * 1024  # a delivery text bigger than this is not searched


def _gercek_tur(f: Path, tur: str) -> bool:
    """The file's bytes are the kind it claims: magic bytes for pictures and video, UTF-8 text, parseable JSON."""
    if tur in yapim.TURLER or tur == "svg":
        return yapim.icerik_turu(f) == tur
    if tur in ("docx", "xlsx", "pptx", "ses"):  # G19: the file really opens, whatever its name says
        bilgi = belge_ac.ac(f)
        return bilgi["tur"] == tur and bilgi["acildi"] and not belge_ac.bos_mu(bilgi)
    if tur == "pdf":
        return bool(teslim_dene.pdf_sayfalari(f.read_bytes()))
    try:
        metin = f.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    if tur == "json":
        try:
            json.loads(metin)
        except ValueError:
            return False
        return True
    return bool(metin.strip())


def _parca_sorun(p: dict[str, Any], a: dict[str, Any], klasor: Path | None) -> str | None:
    ne, beklenen, gelen = a.get("ne") or a["id"], a.get("cikti_turu"), p.get("tur")
    if beklenen and gelen != beklenen:
        return m("birlestir_tur", ne=ne, beklenen=m("cikti_" + beklenen), gelen=m("cikti_" + gelen) if gelen else "-")
    if not p.get("dosya"):
        return None
    if not kosu_bicimi.dosya_gecerli(p["dosya"]):  # Tur 14 audit: checked with or without the project folder
        return m("birlestir_dosya_ad", ne=ne, dosya=str(p["dosya"])[:160])
    if klasor is None:
        return None
    f = yapim._icinde(klasor, str(p["dosya"]))
    if f is None or not f.is_file():
        return m("birlestir_dosya_yok", ne=ne, dosya=p["dosya"])
    if gelen and not _gercek_tur(f, gelen):
        return m("birlestir_dosya_tur", ne=ne, dosya=p["dosya"], tur=m("cikti_" + gelen))
    return None


def kapi(adimlar: list[dict[str, Any]], parcalar: list[dict[str, Any]], klasor: Path | None = None) -> dict[str, Any]:
    klasor = klasor.resolve() if klasor is not None else None
    son: dict[str, dict[str, Any]] = {}
    asil = {str(x["id"]).lower(): str(x["id"]) for x in adimlar}  # a run row writes its step id lower case
    for p in parcalar:  # the log is in time order: the latest record of a step wins
        son[asil.get(str(p.get("adim")).lower(), str(p.get("adim")))] = p
    plan_ids = {str(a["id"]) for a in adimlar}
    satirlar, sorunlar, bekliyor = [], [], []
    for a in adimlar:
        aid = str(a["id"])
        if a.get("asama") in SONRA:
            continue
        parca = son.get(aid)
        satir = {
            "id": aid,
            "ne": a.get("ne", ""),
            "kart": parca.get("kart") if parca else None,
            "yol": parca.get("yol") if parca else None,
        }
        if not parca or parca.get("sonuc") != "tamam":
            satir["durum"] = "bekliyor"
            bekliyor.append(aid)
            sorunlar.append(m("birlestir_bekliyor", ne=a.get("ne") or aid))
        elif parca.get("yazan") == "ajan" and not parca.get("dosya"):
            # Tur 14 audit: an agent's own "done" with nothing delivered is not ready; a file or the person's yes is
            satir["durum"] = "bekliyor"
            bekliyor.append(aid)
            sorunlar.append(m("birlestir_kanitsiz", ne=a.get("ne") or aid))
        else:
            sorun = _parca_sorun(parca, a, klasor)
            satir["durum"] = "uyumsuz" if sorun else "hazir"
            if sorun:
                satir["sorun"] = sorun
                sorunlar.append(sorun)
        satirlar.append(satir)
    sorunlar += [m("birlestir_fazla", adim=s) for s in son if s not in plan_ids]
    adlar = {str(a["id"]): str(a.get("ne") or a["id"]) for a in adimlar}  # what a person reads for a step or a shot
    if klasor is not None and (klasor / yapim.YAPIM).is_file():
        y = yapim.oku(klasor)
        bekliyor += [str(p["id"]) for p in yapim.bekleyenler(y) if str(p["id"]) not in bekliyor]
        adlar |= {str(p["id"]): str(p.get("ne_olur") or p.get("kadraj") or p["id"]) for p in yapim.bekleyenler(y)}
        sorunlar += yapim.kapi(klasor, y)
    out = {"tamam": not (sorunlar or bekliyor), "adimlar": satirlar, "bekliyor": bekliyor, "sorunlar": sorunlar}
    out["adlar"] = adlar
    out |= kullanilmayan(adimlar, son, satirlar, klasor)
    out["tavsiyeler"] += kanit_tavsiyeleri(adimlar, satirlar, klasor)
    return out


def kanit_tavsiyeleri(adimlar: list[dict[str, Any]], satirlar: list[dict[str, Any]], klasor: Path | None) -> list[str]:
    """d5: a step's done evidence (bitti_kaniti) against its row. Done without evidence, or evidence without a done
    record, is advice; the row carries what was found (``kanit``)."""
    out: list[str] = []
    satir = {s["id"]: s for s in satirlar}
    for a in adimlar:
        bk, s = a.get("bitti_kaniti"), satir.get(str(a["id"]))
        if not isinstance(bk, dict) or s is None:
            continue
        k = paket.kanit_bak(bk, klasor)
        if k["var"] is None:
            continue
        s["kanit"] = k
        ne = a.get("ne") or a["id"]
        if k["var"] is False and s["durum"] == "hazir":
            neden = m("kanit_" + k["neden"]) + (f" ({k['rapor']})" if k["rapor"] else "")
            out.append(m("birlestir_kanit_yok", ne=ne, kalip=bk["dosya"], neden=neden))
        elif k["var"] and s["durum"] == "bekliyor":
            out.append(m("birlestir_kanit_kayitsiz", ne=ne, dosya=", ".join(k["dosyalar"][:3])))
    return out


def _teslim_metni(adimlar: list[dict[str, Any]], son: dict[str, dict[str, Any]], klasor: Path) -> dict[str, str]:
    """{file: text} of the final delivery: yapim.json and the text files the check-stage steps delivered."""
    adaylar = [yapim.YAPIM] if (klasor / yapim.YAPIM).is_file() else []
    for a in adimlar:
        p = son.get(str(a["id"]))
        if a.get("asama") in TESLIM and p and p.get("sonuc") == "tamam" and p.get("dosya"):
            adaylar.append(str(p["dosya"]))
    out: dict[str, str] = {}
    for rel in dict.fromkeys(adaylar):
        f = yapim._icinde(klasor, rel) if kosu_bicimi.dosya_gecerli(rel) else None
        if f is None or not f.is_file() or f.stat().st_size > METIN_SINIR:
            continue
        try:
            out[rel] = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue  # a video or picture delivery names nothing
    return out


def kullanilmayan(
    adimlar: list[dict[str, Any]],
    son: dict[str, dict[str, Any]],
    satirlar: list[dict[str, Any]],
    klasor: Path | None,
) -> dict[str, Any]:
    """d4: production files the final delivery never names. Advice only; empty when there is no delivery yet."""
    metin = _teslim_metni(adimlar, son, klasor) if klasor is not None else {}
    bos: dict[str, Any] = {"tavsiyeler": [], "kullanilmayan": [], "teslim": sorted(metin)}
    if not metin:
        return bos
    hazir = {s["id"] for s in satirlar if s.get("durum") == "hazir"}
    hepsi = "\n".join(metin.values()).replace("\\", "/")
    for a in adimlar:
        p = son.get(str(a["id"]))
        if a.get("asama") != URETIM or str(a["id"]) not in hazir or not p or not p.get("dosya"):
            continue
        dosya = str(p["dosya"]).replace("\\", "/")
        if dosya in hepsi or Path(dosya).name in hepsi:  # the path, or the name a copy in the delivery keeps
            continue
        bos["kullanilmayan"].append(str(a["id"]))
        bos["tavsiyeler"].append(
            m("birlestir_kullanilmayan", ne=a.get("ne") or a["id"], dosya=dosya, nerede=", ".join(sorted(metin)))
        )
    return bos
