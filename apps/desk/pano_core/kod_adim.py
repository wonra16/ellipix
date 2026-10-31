"""Code steps (T16): the pack steps that need no model are run by the desk itself, no agent connected.

31 of the packs' 45 agent steps say ``model: gerekmez`` (#450). They used to wait for an outside agent; here the desk
runs each one with code it already has: Radar (cita_topla, OpenAlex, official sources), the packs' own scripts
(atif_kontrol, sure, denetle, kdv_kontrol, plan_kontrol, denetle.mjs, masa), the root record (kok_harita), the
production file (yapim) and ffmpeg (kontrol). Which runner a step has lives in veri_tohum/kod_adimlari.json; a test
fails when a pack gains a model-free agent step without one.

A run reads the plan, the pack and the person's files in the project folder (``girdi/``), writes its output under
``<project>/kod/<step>/`` (the root record under ``kok/``, the production file under ``teslim/``) and ends:

    gecti   the step's output is there and its gate passed: the files go to the card as file evidence, each with
            the sha256 the desk computed itself, and the card waits for the person's acceptance (kabul_bekliyor)
    kaldi   the step ran and its gate found problems: the report is in the folder, the card stays open
    girdi   an input is missing: the card says exactly which file to put where (nothing is made up)
    olmadi  a tool or the network failed: the reason, nothing written as done

Routes (the person's; an agent runs its own steps through the card protocol):
    POST /api/v2/kod-adim/calistir   {work_id}   run one code step card
    POST /api/v2/kod-adim/plan       {plan_id}   run every open code step card of an approved plan, in order
    POST /api/v2/plan/cita-topla     {plan_id}   before approval: collect the plan's quality bar examples by code
    POST /api/v2/yapim/olustur       {proje | plan_id}   the production file (#451) of a project: page, PDF, preview
    POST /api/v2/production-desk/open  {plan_id, ne}  the person's computer opens the page or shows it in its folder
Product words live in veri_tohum/kod_adimlari.json; the source stays ASCII.
"""

from __future__ import annotations

import fnmatch
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

from rota_shared import ortam

from pano_core import kosu, route_aliases
from pano_core.kart import (
    Hata,
    _kanit_dogrula,
    bitti_kaniti,
    degistir,
    insan,
    insan_sart,
    kanit_kalibi,
    kart_bul,
    metin,
    oku,
    olay,
    sha256_json,
    yeni_kart,
    zaman,
    zarf,
)

VERI = Path(__file__).resolve().parents[1] / "veri_tohum" / "kod_adimlari.json"
RADAR = Path(__file__).resolve().parents[2] / "radar"  # apps/radar in the repository, app/radar in an install
ACIK = ("hazir", "calisiyor", "takildi", "review_pending", "taslak")


def kosabilir(c: dict[str, Any]) -> bool:
    """An open card runs; a delivered one runs again (new inputs); an accepted one only after a root change."""
    return c.get("durum") in (*ACIK, "kabul_bekliyor") or (c.get("durum") == "bitti" and bool(c.get("eskidi")))


FFMPEG_SURE = 600
EN_AZ_ORNEK = 5


@lru_cache(maxsize=1)
def veri() -> dict[str, Any]:
    return dict(json.loads(VERI.read_text(encoding="utf-8")))


def kosucu_adi(paket: str, adim: str) -> str | None:
    return (veri()["adimlar"].get(str(paket)) or {}).get(str(adim))


def yazi(key: str, **kw: Any) -> dict[str, str]:
    t = veri()["metinler"][key]
    return {d: t[d].format(**kw) if kw else t[d] for d in ("tr", "en")}


def _radar() -> None:
    if str(RADAR) not in sys.path:
        sys.path.append(str(RADAR))


class Girdi(Exception):  # noqa: N818 - a missing input, said to the person (key in kod_adimlari.json)
    def __init__(self, key: str, **kw: Any) -> None:
        super().__init__(key)
        self.key, self.kw = key, kw


# ---------------------------------------------------------------- one run
class Is:
    """One run's context: the card, its plan and pack, the project folder and the step's output folder."""

    def __init__(
        self,
        store: Any,
        actor: dict[str, Any],
        kart: dict[str, Any],
        plan: dict[str, Any],
        paket: dict[str, Any],
        klasor: Path,
    ) -> None:
        self.store, self.actor, self.kart, self.plan, self.paket = store, actor, kart, plan, paket
        self.klasor = klasor
        self.adim = str((kart.get("kod_adim") or {}).get("adim") or "")
        self.cikti = klasor / "kod" / (self.adim or "adim")
        self.proje = str(kart.get("proje") or plan.get("proje") or "")

    def yaz(self, ad: str, icerik: str | bytes | Any) -> str:
        """Write one output file under kod/<step>/ and return its path relative to the project folder."""
        f = self.cikti / ad
        f.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(icerik, bytes):
            f.write_bytes(icerik)
        elif isinstance(icerik, str):
            f.write_text(icerik, encoding="utf-8", newline="\n")
        else:
            f.write_text(json.dumps(icerik, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return f.relative_to(self.klasor).as_posix()

    def girdi(self, *parca: str) -> Path:
        return self.klasor.joinpath("girdi", *parca)

    def onceki(self, adim: str, ad: str) -> Path:
        return self.klasor / "kod" / adim / ad

    def betik(self, betik: str) -> ModuleType:
        return paket_modulu(str(self.paket.get("ad")), betik)

    def cevap(self, sira: int) -> str:
        """The person's answer to the plan's question number ``sira`` (1-based), '' when none."""
        q = [x for x in self.plan.get("sorular") or [] if isinstance(x, dict)]
        return str(q[sira - 1].get("cevap") or "") if len(q) >= sira else ""


def sonuc(durum: str, dosyalar: list[str] | None = None, **ek: Any) -> dict[str, Any]:
    return {"durum": durum, "dosyalar": list(dosyalar or []), **ek}


def paket_modulu(paket: str, betik: str) -> ModuleType:
    """A pack script loaded in this process (source in a repository, bytecode in an install, rota_shared.paket)."""
    from rota_shared import paket as paket_bicimi  # noqa: PLC0415

    from pano_core import plan  # noqa: PLC0415 - plan imports the card core

    yol = paket_bicimi.betik_yolu(plan.ustalik_kok() / paket, betik)
    if yol is None:
        raise Girdi("girdi_paket_betik")
    return _yukle(str(yol))


@lru_cache(maxsize=32)
def _yukle(yol: str) -> ModuleType:
    ad = "rota_paket_" + hashlib.sha256(yol.encode()).hexdigest()[:12]
    spec = importlib.util.spec_from_file_location(ad, yol)
    if spec is None or spec.loader is None:
        raise Girdi("girdi_paket_betik")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ffmpeg() -> str:
    from pano_core import yapim  # noqa: PLC0415

    ff = yapim.ffmpeg()
    if not ff:
        raise Girdi("girdi_ffmpeg")
    return ff


def _node() -> str:
    # an install carries node/node.exe beside app/ (packaging/windows/portable.py); a repository uses PATH
    yerel = Path(__file__).resolve().parents[3] / "node" / "node.exe"
    n = str(yerel) if yerel.is_file() else shutil.which("node")
    if not n:
        raise Girdi("girdi_node")
    return n


def _md_tablo(sutunlar: list[str], satirlar: list[list[Any]]) -> str:
    def h(x: Any) -> str:
        return str(x if x is not None else "").replace("|", "/").replace("\n", " ")

    out = ["| " + " | ".join(sutunlar) + " |", "|" + "---|" * len(sutunlar)]
    out += ["| " + " | ".join(h(x) for x in r) + " |" for r in satirlar]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- research
def ornekler(paket: dict[str, Any], baslik: str, out: Path) -> dict[str, Any]:
    """The pack's quality bar sources (its cita block; a pack without one searches its own title) through the
    Radar collector, no model. Returns cita_topla's {"ornekler", "notlar"}."""
    _radar()
    import cita_topla  # noqa: PLC0415 - apps/radar

    pk = dict(paket)
    if not (pk.get("cita") or {}).get("kaynaklar"):
        pk["cita"] = {"kaynaklar": [{"tur": "youtube_ara", "sorgu": baslik[:120], "adet": 8}]}
    return dict(cita_topla.topla(pk, out, tool=ORNEK_ARACI))


ORNEK_ARACI: Callable[[list[str], float], tuple[int, str, str]] | Any = None  # tests: a fake yt-dlp


def _olculu(o: dict[str, Any]) -> bool:
    return bool(o.get("link")) and bool(o.get("olculer"))


def r_ornek_topla(i: Is) -> dict[str, Any]:
    if ORNEK_ARACI is None:
        _radar()
        import cita_topla  # noqa: PLC0415

        arac = cita_topla.calistir
    else:
        arac = ORNEK_ARACI
    globals()["ORNEK_ARACI"], eski = arac, ORNEK_ARACI
    try:
        d = ornekler(i.paket, str(i.plan.get("baslik") or ""), i.cikti)
    finally:
        globals()["ORNEK_ARACI"] = eski
    iyi = [o for o in d["ornekler"] if _olculu(o)]
    iyi.sort(key=lambda o: -int((o.get("olculer") or {}).get("izlenme") or 0))
    r = veri()["rapor"]
    md = f"# {r['ornekler_baslik']}\n\n" + _md_tablo(
        r["ornek_sutun"],
        [
            [o["link"], o.get("kaynak"), o.get("tarih"), (o.get("olculer") or {}).get("izlenme"), o.get("baslik")]
            for o in iyi
        ],
    )
    dosyalar = [(i.cikti / "cita.json").relative_to(i.klasor).as_posix(), i.yaz("ornekler.md", md)]
    en_az = int((i.paket.get("cita") or {}).get("en_az_ornek") or EN_AZ_ORNEK)
    if len(iyi) < en_az:
        return sonuc("kaldi", dosyalar, ozet=yazi("ornek_az"), notlar=d["notlar"][:10], sayi=len(iyi))
    return sonuc("gecti", dosyalar, sayi=len(iyi))


def r_kaynak_tara(i: Is) -> dict[str, Any]:
    """Academic source scan: OpenAlex through the Radar collector; a PRISMA-style count table and a BibTeX file
    with only the records that carry a DOI (nothing written from memory)."""
    _radar()
    import collect  # noqa: PLC0415 - apps/radar

    sorgular = [s for s in dict.fromkeys([str(i.plan.get("baslik") or ""), i.cevap(1)]) if len(s) > 3][:2]
    log = collect.Log(fetch=KAYNAK_GETIR) if KAYNAK_GETIR else collect.Log()
    satirlar, kalan, gorulen = [], [], set()
    for q in sorgular:
        bulunan = collect._openalex(collect.plain(q), log, None)
        temiz = [b for b in bulunan if str(b.get("doi") or "").strip() and b["doi"].lower() not in gorulen]
        gorulen |= {b["doi"].lower() for b in temiz}
        kalan += temiz
        satirlar.append([q, "OpenAlex", len(bulunan), len(bulunan) - len(temiz), len(temiz)])
    r = veri()["rapor"]
    md = f"# {r['tarama_baslik']}\n\n" + _md_tablo(r["tarama_sutun"], satirlar)
    bib = "".join(
        f"@article{{k{n},\n  title = {{{b.get('baslik') or b.get('title') or ''}}},\n"
        f"  year = {{{str(b.get('tarih') or '')[:4]}}},\n  doi = {{{b['doi'].removeprefix('https://doi.org/')}}}\n}}\n"
        for n, b in enumerate(kalan, 1)
    )
    dosyalar = [
        i.yaz("tarama.md", md),
        i.yaz("tarama.json", {"satirlar": satirlar, "kayitlar": kalan}),
        i.yaz("bulunan.bib", bib),
    ]
    return sonuc("gecti" if kalan else "kaldi", dosyalar, sayi=len(kalan))


KAYNAK_GETIR: Any = None  # tests: a fake fetch for collect.Log


def r_mevzuat_topla(i: Is) -> dict[str, Any]:
    """Statute and case law from official sources: the draft's own citations, each searched on the official sites
    of rules.json (mevzuat.gov.tr, UYAP Emsal ...); only what an official page answered goes to dogrulanmis.json."""
    _radar()
    import collect  # noqa: PLC0415

    taslak = i.girdi("taslak.md")
    if not taslak.is_file():
        raise Girdi("girdi_taslak")
    metin_ = taslak.read_text(encoding="utf-8")
    madde = sorted(
        set(re.findall(r"\b(?:TBK|TMK|HMK|TTK|\u0130\u0130K|IIK|TCK|CMK|\u0130K|IK|KVKK)\s*m\.\s*\d+(?:/\d+)?", metin_))
    )
    kunye = sorted(
        set(
            re.findall(
                r"\d+\.\s*[A-Z\u00c7\u011e\u0130\u00d6\u015e\u00dc]{1,3}D\s+E\.\s*\d{4}/\d+\s+K\.\s*\d{4}/\d+", metin_
            )
        )
    )
    resmi = collect.official("", "TR")[0]
    siteler = re.findall(r"site:(\S+?)\)?(?:\s|$)", resmi["q"])
    bulunan: dict[str, list[str]] = {"maddeler": [], "kunyeler": []}
    satirlar = []
    for tur, liste in (("maddeler", madde), ("kunyeler", kunye)):
        for x in liste:
            sonuc_ = (MEVZUAT_ARA or collect.news)(f'"{x}" ({" OR ".join("site:" + s for s in siteler)})')
            link = next((str(s.get("url")) for s in sonuc_ or [] if any(h in str(s.get("url")) for h in siteler)), "")
            if link:
                bulunan[tur].append(x)
            satirlar.append([x, link or "-"])
    dosyalar = [
        i.yaz("dogrulanmis.json", bulunan),
        i.yaz("kaynaklar.md", _md_tablo(veri()["rapor"]["sutun"]["kaynaklar"], satirlar)),
    ]
    eksik = [r[0] for r in satirlar if r[1] == "-"]
    return sonuc("kaldi" if eksik else "gecti", dosyalar, bulunamayan=eksik)


MEVZUAT_ARA: Any = None  # tests: a fake search -> [{"url": ...}]


# ---------------------------------------------------------------- root record and cards
def _kok_bos(i: Is) -> dict[str, Any]:
    return {
        "baslik": str(i.plan.get("baslik") or ""),
        "karakterler": {},
        "mekanlar": {},
        "nesneler": {},
        "sahneler": [],
    }


def _video_sahneleri(i: Is) -> list[dict[str, Any]]:
    from pano_core import plan  # noqa: PLC0415

    sn = plan.sure_bul(str(i.plan.get("hayal") or ""))
    n = max(3, round(sn / 5))
    kalan = sn - 3
    out = [{"id": "s1", "baslik": "1", "sure": 3, "kanca": True, "planlar": []}]
    for k in range(2, n + 1):
        sure = round(kalan / (n - 1), 1)
        out.append({"id": f"s{k}", "baslik": str(k), "sure": sure, "planlar": []})
    return out


def r_kok_kayit(i: Is) -> dict[str, Any]:
    """The pack's root record by its kok_turu, completed (never overwritten) from the person's answers and the
    earlier steps' files; what only the person can say stays as a [[PERSON: ...]] field and is listed."""
    from pano_core import kok_harita  # noqa: PLC0415

    ad = str(i.paket.get("ad"))
    simdiki = kok_harita.oku(i.store, i.proje).get("kok")
    kok = json.loads(json.dumps(simdiki)) if simdiki else _kok_bos(i)
    kok["tur"] = i.paket.get("kok_turu")
    kok.setdefault("baslik", str(i.plan.get("baslik") or ""))
    alanlar = dict(veri()["kok"].get(ad) or {})
    doldur: dict[str, Any] = {}
    if ad == "akademik":
        bib = sorted(i.girdi().glob("*.bib")) if i.girdi().is_dir() else []
        doldur = {
            "soru": str(i.plan.get("hayal") or "")[:400],
            "kaynak_kutuphanesi": bib[0].relative_to(i.klasor).as_posix() if bib else "",
            "doi_kayit": "kod/a7/doi_kayit.json" if i.onceki("a7", "doi_kayit.json").is_file() else "",
        }
    elif ad == "hukuk":
        d = i.onceki("a2", "dogrulanmis.json")
        dg = json.loads(d.read_text(encoding="utf-8")) if d.is_file() else {}
        doldur = {
            "dayanak_maddeler": ", ".join(dg.get("maddeler") or []),
            "kunyeler": "; ".join(dg.get("kunyeler") or []),
        }
    elif ad == "muhasebe":
        s = i.girdi("sirket.json")
        sj = json.loads(s.read_text(encoding="utf-8")) if s.is_file() else {}
        d = i.onceki("a2", "donem.json")
        dj = json.loads(d.read_text(encoding="utf-8")) if d.is_file() else {}
        seri = sorted({str(f.get("no", ""))[:3] for f in dj.get("satislar", []) if isinstance(f, dict) and f.get("no")})
        doldur = {
            "vkn": str(sj.get("vkn") or ""),
            "donem": str(sj.get("donem") or dj.get("donem") or ""),
            "fatura_serileri": ", ".join(seri),
        }
    elif ad == "video":
        his = i.cevap(1)
        if his:
            doldur = {"kok_referans": f"{kok['baslik']} \u00b7 {his}"}
        if not kok.get("sahneler"):
            kok["sahneler"] = _video_sahneleri(i)
    elif ad == "animasyon-anlatim":
        ay = ((i.paket.get("yonetmen") or {}).get("ayarlar")) or {}
        doldur = {
            "cozunurluk": ay.get("cozunurluk", ""),
            "fps": ay.get("fps", ""),
            "sure_sn": json.dumps(ay.get("sure_sn", ""), ensure_ascii=False),
            "renkler": ", ".join(f"{r.get('ad')} {r.get('hex')}" for r in ay.get("renkler") or []),
            "ritim": json.dumps(ay.get("ritim", ""), ensure_ascii=False),
            "kamera": json.dumps(ay.get("kamera", ""), ensure_ascii=False),
        }
    for alan, varsayilan in alanlar.items():
        if not str(kok.get(alan) or "").strip():
            kok[alan] = str(doldur.get(alan) or varsayilan or "")
    if ad in veri()["bolumler"] and not kok.get("bolumler"):
        kok["bolumler"] = [dict(b) for b in veri()["bolumler"][ad]]
    adlar = veri()["alan_adlari"]["tr"]
    bos = [adlar.get(a, a) for a in alanlar if not str(kok.get(a) or "").strip()]
    if kok != simdiki:
        kok_harita.kaydet(i.store, i.proje, kok, i.actor, "kod: " + i.adim)
    yol = i.klasor / "kok"
    yol.mkdir(parents=True, exist_ok=True)
    (yol / "kok.json").write_text(json.dumps(kok, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    satir = [f"# {veri()['rapor']['kok_baslik']}: {kok['baslik']}", ""]
    satir += [
        f"- **{adlar.get(a, a)}**: {kok.get(a) or yazi('kisi_doldurur', alan=adlar.get(a, a))['tr']}" for a in alanlar
    ]
    satir += [f"- {b.get('ad') or b.get('baslik') or b.get('id')}" for b in kok.get("bolumler") or kok["sahneler"]]
    (yol / "KOK.md").write_text("\n".join(satir) + "\n", encoding="utf-8", newline="\n")
    dosyalar = ["kok/kok.json", "kok/KOK.md"]
    if bos:  # the record is written; the person's own fields are named on the card
        return sonuc("kaldi", dosyalar, ozet=yazi("girdi_kisi_alanlari"), eksik_alan=bos)
    return sonuc("gecti", dosyalar)


def _rehber(ne: str, olcut: str) -> dict[str, Any]:
    """The person's card always carries its "How do I do this?" box (the plan engine's own words)."""
    from pano_core.plan import m  # noqa: PLC0415

    return {"nasil": [m("rehber_adim", ne=ne), m("rehber_kabul", kabul=olcut)], "cikti": olcut, "yer": m("rehber_yer")}


def r_kartlara_bol(i: Is) -> dict[str, Any]:
    """One card per scene (or per section) of the root record, each bound to its unit (kok_bag) so a root change
    marks exactly the cards it touches. A unit that already has a card keeps it."""
    from pano_core import kok_harita  # noqa: PLC0415

    kok = kok_harita.oku(i.store, i.proje).get("kok")
    if not kok:
        raise Girdi("girdi_kok")
    birimler = kok.get("sahneler") or kok.get("bolumler") or []
    if not birimler:
        raise Girdi("girdi_kok")
    var = {c.get("kok_bag") for c in oku(i.store, "kartlar", []) if c.get("proje") == i.proje and c.get("kok_bag")}
    yeni = []
    for n, b in enumerate(birimler, 1):
        bid = str(b.get("id") or n)
        if bid in var:
            continue
        ad = str(b.get("ad") or b.get("baslik") or bid)
        olcut = str(b.get("bitti") or i.kart.get("olcutler", [{}])[0].get("metin") or ad)
        c = yeni_kart(
            f"{n}. {ad}",
            "sahip",
            [olcut],
            plan_id=str(i.plan.get("id") or ""),
            proje=i.proje,
            son_tarih=str(i.kart.get("son_tarih") or ""),
            kalem=f"{i.adim}:{bid}",
            rehber=_rehber(ad, olcut),
        )
        c["kok_bag"], c["asama"] = bid, "kartlar"
        if b.get("sure"):
            c["sure_sn"] = b["sure"]
        yeni.append(c)
    if yeni:
        degistir(i.store, "kartlar", [], lambda L: L.extend(yeni))
    hepsi = [c for c in oku(i.store, "kartlar", []) if c.get("proje") == i.proje and c.get("kok_bag")]
    md = f"# {veri()['rapor']['kartlar_baslik']}\n\n" + _md_tablo(
        veri()["rapor"]["sutun"]["kartlar"],
        [[c["baslik"], c["kok_bag"], (c.get("olcutler") or [{}])[0].get("metin"), c["durum"]] for c in hepsi],
    )
    return sonuc("gecti", [i.yaz("kartlar.md", md)], yeni=len(yeni), toplam=len(hepsi))


# ---------------------------------------------------------------- plans and dates
def r_son_gun(i: Is) -> dict[str, Any]:
    f = i.girdi("sure.json")
    if not f.is_file():
        raise Girdi("girdi_sure")
    g = json.loads(f.read_text(encoding="utf-8"))
    sure = i.betik("scripts/sure.py")
    tatil = json.loads(Path(sure.VARSAYILAN).read_text(encoding="utf-8"))
    try:
        out = sure.hesapla(
            date.fromisoformat(str(g["baslangic"])), int(g["sure"]), str(g["birim"]), bool(g.get("adli_tatil")), tatil
        )
    except sure.TabloYok as e:  # a year missing from the holiday table: no date is written
        return sonuc("kaldi", [i.yaz("son-gun.json", {"hata": str(e)})])
    md = f"# {out['son_gun']}\n\n" + "\n".join(f"- {x}" for x in out["dayanak"] + out["uyarilar"]) + "\n"
    return sonuc("gecti", [i.yaz("son-gun.json", out), i.yaz("son-gun.md", md)], son_gun=out["son_gun"])


def _is_gunu(g: date) -> date:
    """Next working day from g (weekends and the full holidays of the holiday table the law pack keeps)."""
    try:
        sure = paket_modulu("hukuk", "scripts/sure.py")
        tatil = json.loads(Path(sure.VARSAYILAN).read_text(encoding="utf-8"))
        tam = sure._tablo(tatil, g.year)[0]
    except Exception:  # noqa: BLE001 - no table for the year: weekends only, said in the note
        tam = set()
    while g.weekday() >= 5 or g in tam:
        g += timedelta(days=1)
    return g


def r_kapanis_takvimi(i: Is) -> dict[str, Any]:
    s = i.girdi("sirket.json")
    donem = str((json.loads(s.read_text(encoding="utf-8")) if s.is_file() else {}).get("donem") or "")
    if not re.fullmatch(r"\d{4}-\d{2}", donem):
        raise Girdi("girdi_faturalar")
    y, a = int(donem[:4]), int(donem[5:])
    sonraki = date(y + (a == 12), a % 12 + 1, 1)
    beyan = _is_gunu(sonraki.replace(day=28))
    r = veri()["rapor"]
    gunler = [_is_gunu(sonraki.replace(day=d)) for d in (5, 10, 15, 22)] + [beyan]
    satirlar = [[ad, g.isoformat()] for ad, g in zip(r["takvim_adimlar"], gunler, strict=True)]
    md = f"# {r['takvim_baslik']} {donem}\n\n" + _md_tablo(r["sutun"]["takvim"], satirlar) + f"\n{r['takvim_not']}\n"
    return sonuc("gecti", [i.yaz("takvim.md", md), i.yaz("takvim.json", dict(satirlar))], beyan=beyan.isoformat())


# ---------------------------------------------------------------- the packs' own gates
def r_atif_denetimi(i: Is) -> dict[str, Any]:
    metinler = [p for p in (i.girdi("metin.md"),) if p.is_file()]
    if not metinler:
        raise Girdi("girdi_metin")
    bibs = sorted(i.girdi().glob("*.bib"))
    if not bibs:
        raise Girdi("girdi_bib")
    at, doi = i.betik("scripts/atif_kontrol.py"), i.betik("scripts/doi_topla.py")
    bib = at.bib_oku(bibs[0].read_text(encoding="utf-8"))
    kayit_yol = i.cikti / "doi_kayit.json"
    kayit = json.loads(kayit_yol.read_text(encoding="utf-8")) if kayit_yol.is_file() else {}
    for g in bib.values():
        d = str(g.get("doi", "")).strip().removeprefix("https://doi.org/").lower()
        if d and doi.DOI.match(d) and d not in kayit:
            try:
                kayit[d] = (DOI_GETIR or doi.getir)(d, None)
            except Exception:  # noqa: BLE001, S112 - not collected: the checker reports the DOI, never silent
                continue
    i.yaz("doi_kayit.json", kayit)
    kaynak = i.girdi("kaynak-metin")
    out = at.denetle(
        metinler[0].read_text(encoding="utf-8"),
        bib,
        {k.lower(): v for k, v in kayit.items()},
        kaynak if kaynak.is_dir() else None,
    )
    dosyalar = [(i.cikti / "doi_kayit.json").relative_to(i.klasor).as_posix(), i.yaz("atif-raporu.json", out)]
    return sonuc("kaldi" if out["hatalar"] else "gecti", dosyalar, hata=len(out["hatalar"]))


DOI_GETIR: Any = None  # tests: a fake Crossref


def r_taslak_denetimi(i: Is) -> dict[str, Any]:
    taslak = i.girdi("taslak.md")
    if not taslak.is_file():
        raise Girdi("girdi_taslak")
    d = i.betik("scripts/denetle.py")
    tur = "sozlesme" if "zle" in i.cevap(1).lower() else "dilekce"
    dg = i.onceki("a2", "dogrulanmis.json")
    out = d.denetle(
        taslak.read_text(encoding="utf-8"),
        tur,
        "diger",
        json.loads(dg.read_text(encoding="utf-8")) if dg.is_file() else None,
    )
    return sonuc("kaldi" if out["hatalar"] else "gecti", [i.yaz("denetci-raporu.json", out)], hata=len(out["hatalar"]))


def r_fatura_topla(i: Is) -> dict[str, Any]:
    """The period's e-invoice XML files in girdi/faturalar/, split into sales and purchases by the company's tax
    number, as the period file kdv_kontrol.py reads."""
    s, klasor = i.girdi("sirket.json"), i.girdi("faturalar")
    xmller = sorted(klasor.glob("*.xml")) if klasor.is_dir() else []
    if not s.is_file() or not xmller:
        raise Girdi("girdi_faturalar")
    sj = json.loads(s.read_text(encoding="utf-8"))
    vkn, donem = str(sj.get("vkn") or ""), str(sj.get("donem") or "")
    kdv = i.betik("scripts/kdv_kontrol.py")
    satis, alis, satirlar = [], [], []
    for x in xmller:
        f = kdv._xml_oku(x)
        rel = Path(
            "..", "..", x.relative_to(i.klasor)
        ).as_posix()  # kdv_kontrol reads paths from the period file's folder
        (satis if f.get("satici") == vkn else alis).append({"xml": rel})
        satirlar.append(
            [x.name, f.get("no"), f.get("tarih"), veri()["rapor"]["tur"]["satis" if f.get("satici") == vkn else "alis"]]
        )
    d = {"donem": donem, "devreden_kdv": str(sj.get("devreden_kdv") or "0.00"), "satislar": satis, "alislar": alis}
    dosyalar = [
        i.yaz("donem.json", d),
        i.yaz("faturalar.md", _md_tablo(veri()["rapor"]["sutun"]["faturalar"], satirlar)),
    ]
    return sonuc("gecti", dosyalar, satis=len(satis), alis=len(alis))


def r_kdv_denetimi(i: Is) -> dict[str, Any]:
    d = i.onceki("a2", "donem.json")
    if not d.is_file():
        raise Girdi("girdi_donem")
    kdv = i.betik("scripts/kdv_kontrol.py")
    out = kdv.denetle(json.loads(d.read_text(encoding="utf-8")), d.parent)
    dosyalar = [i.yaz("kdv-raporu.json", out), i.yaz("kdv-ozet.md", kdv.rapor(out))]
    return sonuc("kaldi" if out["hatalar"] else "gecti", dosyalar, hata=len(out["hatalar"]))


def r_banka_mutabakati(i: Is) -> dict[str, Any]:
    b, d = i.girdi("banka.csv"), i.girdi("defter.csv")
    if not b.is_file() or not d.is_file():
        raise Girdi("girdi_banka")
    m = i.betik("scripts/mutabakat.py")  # the pack's own gate (k3): the same code its exam and CLI run
    out = m.mutabakat(m.hareketler(b), m.hareketler(d))
    r = veri()["rapor"]
    md = (
        f"# {r['mutabakat_baslik']}\n\n"
        + _md_tablo(r["sutun"]["mutabakat_toplam"], [[out["banka_toplam"], out["defter_toplam"], out["fark"]]])
        + "\n"
        + _md_tablo(
            r["sutun"]["mutabakat"],
            [[*x, r["tur"]["banka"]] for x in out["yalniz_bankada"]]
            + [[*x, r["tur"]["defter"]] for x in out["yalniz_defterde"]],
        )
    )
    return sonuc(
        "kaldi" if out["hatalar"] else "gecti",
        [i.yaz("mutabakat.json", out), i.yaz("mutabakat.md", md)],
        fark=out["fark"],
    )


def r_tutarlilik_denetimi(i: Is) -> dict[str, Any]:
    mdler = sorted(i.girdi().glob("*.md")) if i.girdi().is_dir() else []
    if not mdler:
        raise Girdi("girdi_senaryo")
    from rota_shared import paket as paket_bicimi  # noqa: PLC0415

    from pano_core import plan  # noqa: PLC0415

    kok = plan.ustalik_kok() / str(i.paket.get("ad"))
    out: dict[str, Any] = {}
    okunamadi = False
    for ad, betik, args in (
        ("denetci", "scripts/denetle.mjs", [str(p) for p in mdler]),
        ("ayrisma", "scripts/ayris.mjs", [str(p) for p in mdler]),
    ):
        if ad == "ayrisma" and len(mdler) < 2:
            continue  # one version: nothing to compare
        yol = paket_bicimi.betik_yolu(kok, betik)
        if yol is None:
            raise Girdi("girdi_paket_betik")
        r = subprocess.run([_node(), str(yol), *args], capture_output=True, timeout=120, check=False, env=ortam.temiz())  # noqa: S603
        try:
            out[ad] = json.loads(r.stdout.decode("utf-8", "replace") or "{}")
        except ValueError:  # audit D14: an answer we cannot read is no pass, whatever the exit code says
            out[ad] = {"hata": r.stderr.decode("utf-8", "replace")[-400:]}
            okunamadi = True
        out[ad + "_kod"] = r.returncode
    gecti = out.get("denetci_kod") == 0 and out.get("ayrisma_kod", 0) == 0
    durum = "olmadi" if okunamadi else "gecti" if gecti else "kaldi"
    return sonuc(durum, [i.yaz("denetim.json", out)])


# ---------------------------------------------------------------- media
def _klipler(klasor: Path, uzanti: tuple[str, ...]) -> list[Path]:
    return sorted(p for p in klasor.iterdir() if p.suffix.lower() in uzanti) if klasor.is_dir() else []


def _ff(args: list[str], cwd: Path) -> None:
    r = subprocess.run(  # noqa: S603 - our own argv: ffmpeg/ffprobe/node on the person's files
        [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *args],
        cwd=cwd,  # noqa: S603
        capture_output=True,
        timeout=FFMPEG_SURE,
        check=False,
        env=ortam.temiz(),  # d9: the child gets no key of the desk
    )
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[-300:])


def r_kurgu(i: Is) -> dict[str, Any]:
    """The scenes in order (girdi/sahneler/01.mp4 ...) joined into one cut at the first clip's size, then measured
    by the desk's own check (pano_core.kontrol: black, silence, clipping, ratio)."""
    from pano_core import kontrol  # noqa: PLC0415

    klipler = _klipler(i.girdi("sahneler"), (".mp4", ".mov", ".webm", ".mkv", ".m4v"))
    if not klipler:
        raise Girdi("girdi_klipler")
    _ffmpeg()
    i.cikti.mkdir(parents=True, exist_ok=True)
    w, h = 1080, 1920
    try:
        _, fp = kontrol.araclar()
        if fp:
            r = subprocess.run(  # noqa: S603 - our own argv: ffmpeg/ffprobe/node on the person's files
                [
                    fp,
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=width,height",  # noqa: S603
                    "-of",
                    "csv=p=0",
                    str(klipler[0]),
                ],
                capture_output=True,
                timeout=60,
                check=False,
                env=ortam.temiz(),  # d9: the child gets no key of the desk
            )
            w, h = (int(x) for x in r.stdout.decode().strip().split(",")[:2])
    except (ValueError, OSError):
        pass
    girdiler: list[str] = []
    for k in klipler:
        girdiler += ["-i", str(k.resolve())]
    n = len(klipler)
    boyut = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
    zincir = "".join(
        f"[{j}:v]{boyut}[v{j}];"
        + (f"[{j}:a]aresample=48000[a{j}];" if _ses_var(k) else f"anullsrc=r=48000:cl=stereo,atrim=0:{_sure(k)}[a{j}];")
        for j, k in enumerate(klipler)
    )
    zincir += "".join(f"[v{j}][a{j}]" for j in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    out = i.cikti / "kurgu.mp4"
    _ff(
        [
            *girdiler,
            "-filter_complex",
            zincir,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            str(out.resolve()),
        ],
        i.cikti,
    )
    kart_ = kontrol.olc(out, i.cikti / "kareler", i.kart.get("format"), ad="kod/" + i.adim + "/kurgu.mp4")
    dosyalar = [out.relative_to(i.klasor).as_posix(), i.yaz("kontrol.json", kart_)]
    return sonuc(olcu_durumu(kart_), dosyalar, kontrol=kart_, **_uyari(kart_))


def olcu_durumu(kart_: dict[str, Any]) -> str:
    """A seeing and hearing card (pano_core.kontrol) through the one verdict rule (teslim_dene.SEVIYE, _kapat): red ->
    kaldi, not measured -> olmadi (never "ready" unseen), only yellow or nothing -> gecti (yellow is said, below)."""
    return {"kaldi": "kaldi", "yapilamadi": "olmadi"}.get(str(kart_.get("sonuc")), "gecti")


def _uyari(kart_: dict[str, Any]) -> dict[str, Any]:
    if kart_.get("sonuc") == "yapilamadi":
        return {"neden": str((kart_.get("neden") or {}).get("en") or "not measured")}
    return (
        {"uyarili": True, "ozet": yazi("uyarili", n=str(kart_.get("sari")))} if kart_.get("sonuc") == "uyarili" else {}
    )


def _ses_var(f: Path) -> bool:
    from pano_core import kontrol  # noqa: PLC0415

    _, fp = kontrol.araclar()
    if not fp:
        return False
    r = subprocess.run(  # noqa: S603 - our own argv: ffmpeg/ffprobe/node on the person's files
        [
            fp,
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",  # noqa: S603
            str(f),
        ],
        capture_output=True,
        timeout=60,
        check=False,
        env=ortam.temiz(),  # d9: the child gets no key of the desk
    )
    return bool(r.stdout.strip())


def _sure(f: Path) -> float:
    from pano_core import kontrol  # noqa: PLC0415

    _, fp = kontrol.araclar()
    r = subprocess.run(  # noqa: S603 - our own argv: ffmpeg/ffprobe/node on the person's files
        [
            fp or "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",  # noqa: S603
            str(f),
        ],
        capture_output=True,
        timeout=60,
        check=False,
        env=ortam.temiz(),  # d9: the child gets no key of the desk
    )
    try:
        return float(r.stdout.decode().strip())
    except ValueError:
        return 1.0


def r_render(i: Is) -> dict[str, Any]:
    """The shot frames (girdi/cizim/, one PNG per shot in order) rendered at the director card's resolution and
    frame rate, each for its shot's length from the root record (even split when the root has none)."""
    kareler = _klipler(i.girdi("cizim"), (".png", ".jpg", ".jpeg"))
    if not kareler:
        raise Girdi("girdi_cizim")
    ay = ((i.paket.get("yonetmen") or {}).get("ayarlar")) or {}
    w, h = (int(x) for x in str(ay.get("cozunurluk") or "1920x1080").split("x"))
    fps = int(ay.get("fps") or 30)
    from pano_core import kok_harita  # noqa: PLC0415

    kok = kok_harita.oku(i.store, i.proje).get("kok") or {}
    planlar = [p for s in kok.get("sahneler") or [] for p in s.get("planlar") or []]
    en_az = float(((ay.get("sure_sn") or {}).get("en_az")) or len(kareler) * 3)
    sureler = [float(planlar[j].get("sure") or 0) if j < len(planlar) else 0 for j in range(len(kareler))]
    eksik = [j for j, s in enumerate(sureler) if s <= 0]
    for j in eksik:
        sureler[j] = round(max(en_az - sum(sureler), len(eksik)) / len(eksik), 2)
    i.cikti.mkdir(parents=True, exist_ok=True)
    liste = "".join(f"file '{k.resolve().as_posix()}'\nduration {s}\n" for k, s in zip(kareler, sureler, strict=True))
    liste += f"file '{kareler[-1].resolve().as_posix()}'\n"  # the concat demuxer drops the last duration otherwise
    (i.cikti / "kareler.txt").write_text(liste, encoding="utf-8")
    out = i.cikti / "render.mp4"
    _ff(
        [
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "kareler.txt",
            "-vf",
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "render.mp4",
        ],
        i.cikti,
    )
    toplam = round(sum(sureler), 2)
    aralik = ay.get("sure_sn") or {}
    icinde = float(aralik.get("en_az") or 0) <= toplam <= float(aralik.get("en_cok") or 10**6)
    dosyalar = [
        out.relative_to(i.klasor).as_posix(),
        i.yaz("render.json", {"sure": toplam, "cozunurluk": f"{w}x{h}", "fps": fps, "aralikta": icinde}),
    ]
    return sonuc("gecti" if icinde else "kaldi", dosyalar, sure=toplam)


def r_olculu_kontrol(i: Is) -> dict[str, Any]:
    """The render measured against the director card: length range, frame size, frame rate (ffprobe through
    pano_core.kontrol) and the house rules over every logged prompt (istem_kontrol, k1)."""
    from rota_shared import paket as paket_bicimi  # noqa: PLC0415

    from pano_core import kok_harita, kontrol  # noqa: PLC0415

    render = next((p for p in (i.onceki("a6", "render.mp4"), i.girdi("render.mp4")) if p.is_file()), None)
    if render is None:
        raise Girdi("girdi_render")
    ay = ((i.paket.get("yonetmen") or {}).get("ayarlar")) or {}
    oran = "16:9" if str(ay.get("cozunurluk", "1920x1080")).startswith("1920") else "9:16"
    kart_ = kontrol.olc(render, i.cikti / "kareler", oran, ad=render.relative_to(i.klasor).as_posix())
    kurallar = (i.paket.get("yonetmen") or {}).get("ev_kurallari") or []
    istemler = [r for r in kok_harita.gunluk(i.store, i.proje) if r.get("tur", "istem") == "istem" and r.get("istem")]
    bozuk = {str(r.get("plan")): paket_bicimi.ev_kurali_denetle(kurallar, str(r["istem"])) for r in istemler}
    bozuk = {k: v for k, v in bozuk.items() if v}
    aralik = ay.get("sure_sn") or {}
    sure_ok = float(aralik.get("en_az") or 0) <= float(kart_.get("sure") or 0) <= float(aralik.get("en_cok") or 10**6)
    boyut_ok = not ay.get("cozunurluk") or kart_.get("boyut") == ay.get("cozunurluk")
    durum = olcu_durumu(kart_)
    if durum == "gecti" and not (sure_ok and boyut_ok and not bozuk):
        durum = "kaldi"
    out = {"kontrol": kart_, "ev_kurali": bozuk, "sure_aralikta": sure_ok, "boyut_tutuyor": boyut_ok,
           "gecti": durum == "gecti"}  # fmt: skip
    return sonuc(durum, [i.yaz("kontrol.json", out)], **(_uyari(kart_) if durum != "kaldi" else {}))


# ---------------------------------------------------------------- the production file (#451)
def tarif_yeri(store: Any, plan: dict[str, Any]) -> str:
    """Where a shot is made: the tools the approved plan names on its recipe step (the item the person makes
    outside, yol "tarif"), as the plan card shows them. '' when the plan names none: the delivery gate then says the
    recipe's place is missing (never a made-up tool). End-to-end run 27 Oct: a code-built recipe had no place, so
    the delivery gate could never pass."""
    from pano_core import plan as plan_motoru  # noqa: PLC0415

    kart_ = ((plan.get("surumler") or [{}])[-1]).get("kart") or {}
    kalem = next((k for a in kart_.get("asamalar") or [] for k in a.get("kalemler") or [] if k.get("yol") == "tarif"),
                 {})  # fmt: skip
    adlar = {str(c.get("id")): str(c.get("ad") or "").split(" (")[0] for c in plan_motoru._kartlar(store)}
    return " \u00b7 ".join([adlar[i] for i in kalem.get("yetenekler") or [] if adlar.get(i)][:3])


def teslim_filmi(kartlar: list[dict[str, Any]], klasor: Path) -> str:
    """The film a card of this plan delivered and that is on disk. A code step's cut is not one: the video pack's own
    line takes its shots' frames from that cut, so the shots are still the work (test_kod_adim_video_uctan). Nor is a
    research or check card's clip: a reference is not the delivery."""
    from pano_core import work_rules  # noqa: PLC0415 - work_rules reads the card core

    for c in kartlar:
        if c.get("durum") not in ("kabul_bekliyor", "bitti") or c.get("olcum") or c.get("kod_adim"):
            continue
        if work_rules.tur(c) != "uretim":
            continue
        for e in c.get("kanitlar") or []:
            v = str(e.get("value") or "")
            film = e.get("type") == "file" and re.search(r"\.(mp4|webm|mov|m4v)$", v, re.I)
            icimizden = Path(v).name == "onizleme.mp4" or v.startswith(("kontrol/", ARSIV))
            if film and not icimizden and (klasor / v).is_file():
                return v
    return ""


def _masa_imzasi(p: dict[str, Any]) -> str:
    """A shot as the desk opened it; what the desk itself adds later (the recipe's place and ratio) is not a change."""
    tarif = {a: v for a, v in (p.get("tarif") or {}).items() if a not in ("nerede", "oran")}
    return sha256_json({**{a: v for a, v in p.items() if a != "masa_imza"}, "tarif": tarif})


def _masanin_bos_plani(p: dict[str, Any], teslim: Path) -> bool:
    """A shot this desk opened by itself (below), still as it opened it, with no file dropped for it. Only that one
    can go: a person's shot never does, and one with no mark (older files) stays (audit K4)."""
    if not p.get("masa_imza") or p["masa_imza"] != _masa_imzasi(p):
        return False
    ad = str(p.get("id")).lower()
    return not any(
        f.is_file() and (f.stem.lower() == ad or f.stem.lower().startswith(ad + "-"))
        for g in (teslim / "gelen", teslim.parent / "gelen") if g.is_dir() for f in g.iterdir()
    )  # fmt: skip


def yapim_kur(store: Any, plan: dict[str, Any], paket: dict[str, Any], klasor: Path) -> Path:
    """<project>/teslim/yapim.json from what the project already has, when the folder has none: the plan's credits,
    one shot per scene or section of the root record (with its recipe and drop place), the cards and their
    evidence as a table. An existing yapim.json keeps the person's shots; only the tables and credits refresh."""
    from pano_core import kok_harita, yapim  # noqa: PLC0415

    t = klasor / "teslim"
    t.mkdir(parents=True, exist_ok=True)
    try:
        y = yapim.oku(t)
    except (OSError, ValueError):
        y = {}
    kok = kok_harita.oku(store, str(plan.get("proje") or "")).get("kok") or {}
    ref = str(kok.get("kok_referans") or "")
    yer = tarif_yeri(store, plan)
    kartlar = [c for c in oku(store, "kartlar", []) if c.get("plan_id") == plan.get("id")]
    film = teslim_filmi(kartlar, klasor)
    if film:  # a finished film asks for no picture: only a shot someone wrote stays, and it asks for what it names
        y["planlar"] = [p for p in y.get("planlar") or [] if not _masanin_bos_plani(p, t)]
    elif not y.get("planlar"):
        birimler = kok.get("sahneler") or kok.get("bolumler") or [{"id": "p1", "ad": plan.get("baslik")}]
        y["planlar"] = [
            {
                "id": f"p{n}",
                "no": n,
                "sure": b.get("sure") or 4,
                "ne_olur": b.get("ad") or b.get("baslik") or "",
                "kanca": bool(b.get("kanca")),
                "tarif": {
                    "istem": " \u00b7 ".join(x for x in (ref, str(b.get("ad") or b.get("baslik") or "")) if x),
                    "tur": "gorsel",
                    "birak": f"gelen/p{n}.png",
                },
            }
            for n, b in enumerate(birimler, 1)
        ]
        for p in y["planlar"]:
            p["masa_imza"] = _masa_imzasi(p)
    teslim = dict(paket.get("teslim") or {"bolumler": ["kunye", "planlar", "tablolar"], "gorsel_zorunlu": False})
    if film:  # the film is the delivery: a section with nothing to say is no gap, and no frame is owed
        teslim.update(gorsel_zorunlu=False, film=film)
        teslim["bolumler"] = [b for b in teslim.get("bolumler") or [] if b in ("kunye", "tablolar") or y.get(b)]
    # credits and tables a person or an agent wrote are kept (28 Oct: a rebuild replaced the Nosferatu credits with
    # an inner plan id); ours are merged in by name, and the cards table only when the package asks for tables
    bizim = [
        {"ad": "Tarih", "deger": zaman()[:10]},
        *(
            {"ad": veri()["alan_adlari"]["tr"].get(a, a), "deger": str(kok.get(a))}
            for a in (veri()["kok"].get(str(paket.get("ad"))) or {})
            if kok.get(a)
        ),
    ]
    kunye = [k for k in y.get("kunye") or [] if k.get("ad") != "Plan"]  # an inner id is no credit (older files)
    adlar = {k.get("ad") for k in kunye}
    kunye = [next((b for b in bizim if b["ad"] == k.get("ad")), k) for k in kunye] + [
        b for b in bizim if b["ad"] not in adlar
    ]
    cards_title = veri()["rapor"]["kartlar_baslik"]
    tablolar = [t for t in y.get("tablolar") or [] if t.get("baslik") != cards_title]
    if "tablolar" in (teslim.get("bolumler") or []):
        tablolar.append(
            {
                "baslik": cards_title,
                "sutunlar": veri()["rapor"]["sutun"]["yapim_kartlar"],
                "satirlar": [
                    [c["baslik"], c["durum"], ", ".join(str(e.get("value")) for e in c.get("kanitlar") or [])]
                    for c in kartlar
                ],
            }
        )
    y.update(
        bicim=1,
        paket=paket.get("ad") or "",
        baslik=str(y.get("baslik") or plan.get("baslik") or ""),
        alt_baslik=str(y.get("alt_baslik") or paket.get("baslik") or ""),
        teslim=teslim,
        kunye=kunye,
        tablolar=tablolar,
    )
    for p in y["planlar"]:  # every recipe without a place gets the plan's; a place the person wrote is kept
        if p.get("tarif") and not str(p["tarif"].get("nerede") or "").strip():
            p["tarif"]["nerede"] = yer
    if paket.get("ad") == "video":  # the plan gate reads these (packages/ustalik/video/scripts/plan_kontrol.py)
        oran = next((x for x in ("9:16", "16:9", "1:1", "4:5") if x in json.dumps(plan.get("sorular") or [])), "9:16")
        for p in y["planlar"]:
            p.setdefault("tarif", {})["oran"] = p["tarif"].get("oran") or oran
        y["video"] = {"hedef_sure": sum(float(p.get("sure") or 0) for p in y["planlar"]), "oran": oran, "kok": ref}
    yapim.yaz(t, y)
    return t


def yapim_olustur(
    store: Any, plan: dict[str, Any], paket: dict[str, Any], klasor: Path, keep_old: bool = True
) -> dict[str, Any]:
    """Build the production file. keep_old: the file as it was is first kept under teslim/eski/<time>/ (out["eski"])."""
    from pano_core import yapim  # noqa: PLC0415

    eski = yapim.keep_old(klasor / "teslim") if keep_old and (klasor / "teslim").is_dir() else None
    t = yapim_kur(store, plan, paket, klasor)
    yapim.topla(t)
    out = yapim.olustur(t)
    out["klasor"] = "teslim"
    out["eski"] = f"teslim/{eski}" if eski else None
    return out


def r_yapim_dosyasi(i: Is) -> dict[str, Any]:
    out = yapim_olustur(i.store, i.plan, i.paket, i.klasor)
    dosyalar = [f"teslim/{x}" for x in ("yapim.json", out["sayfa"], out.get("pdf"), out.get("onizleme")) if x]
    return sonuc(
        "gecti" if out["gecti"] else "kaldi", dosyalar, yapim={k: out[k] for k in ("durum", "kare_orani", "sorun")}
    )


def r_teslim_paketi(i: Is) -> dict[str, Any]:
    """Plan gate (k1) and delivery gate (k2) on the production file, then the sharing pack: description, time and
    cover. Sharing itself is the person's click."""
    from pano_core import yapim  # noqa: PLC0415

    if (i.klasor / "teslim").is_dir():
        yapim.keep_old(i.klasor / "teslim")  # kept once, before the build below writes
    t = yapim_kur(i.store, i.plan, i.paket, i.klasor)
    sorun = i.betik("scripts/plan_kontrol.py").kontrol(yapim.oku(t))
    out = yapim_olustur(i.store, i.plan, i.paket, i.klasor, keep_old=False)
    r = veri()["rapor"]
    kapak = next((Path(p) for p in out.get("gorsel") or []), None)
    if kapak is not None:
        shutil.copy2(t / kapak, t / ("kapak" + kapak.suffix))
    saat = (
        i.cevap(3)
        if re.search(r"\d{1,2}[:.]\d{2}", i.cevap(3))
        else yazi("kisi_doldurur", alan=r["paylasim_saat"])["tr"]
    )
    md = (
        f"# {r['paylasim_baslik']}\n\n**{r['paylasim_aciklama']}:** {i.plan.get('baslik')}\n\n"
        f"**{r['paylasim_saat']}:** {saat}\n\n**{r['paylasim_kapak']}:** "
        f"{('kapak' + kapak.suffix) if kapak else yazi('kisi_doldurur', alan=r['paylasim_kapak'])['tr']}\n\n"
        f"{r['paylasim_not']}\n"
    )
    (t / "paylasim.md").write_text(md, encoding="utf-8", newline="\n")
    gecti = not sorun and bool(out["gecti"])
    rapor = i.yaz(
        "kapilar.json", {"plan_kapisi": sorun, "teslim_kapisi": out["sorun"], "durum": out["durum"], "gecti": gecti}
    )
    dosyalar = ["teslim/paylasim.md", rapor, f"teslim/{out['sayfa']}"]
    return sonuc("gecti" if gecti else "kaldi", dosyalar, plan_kapisi=sorun, yapim=out["durum"])


# ---------------------------------------------------------------- the X desk (#457)
def _xmasa() -> ModuleType:
    _radar()
    import xmasa  # noqa: PLC0415 - apps/radar

    return xmasa


def r_x_toplama(i: Is) -> dict[str, Any]:
    x = _xmasa()
    if not x.kurulu():
        raise Girdi("girdi_x_kurulum")
    gun = date.today().isoformat()
    d = X_HAZIRLA(gun) if X_HAZIRLA else x.hazirla(gun)
    kaynak = Path(x.gun_dir(gun))
    dosyalar = []
    for ad in ("toplama.json", "gun.json"):
        if (kaynak / ad).is_file():
            dosyalar.append(i.yaz(ad, (kaynak / ad).read_bytes()))
    return sonuc("gecti" if (kaynak / "toplama.json").is_file() else "kaldi", dosyalar, durum_x=d.get("durum"))


X_HAZIRLA: Any = None  # tests: a day without the network


def r_x_kaliplar(i: Is) -> dict[str, Any]:
    t = i.onceki("a3", "toplama.json")
    if not t.is_file():
        raise Girdi("girdi_x_gun")
    m = i.betik("scripts/masa.py")
    hedef = int((_xmasa().ayar().get("esik") or {}).get("hedef_hit") or 12)
    out = m.gun(json.loads(t.read_text(encoding="utf-8")), hedef)
    return sonuc("gecti", [i.yaz("masa.json", out)], kalip=len(out["kaliplar"]))


def r_x_taslak_kartlari(i: Is) -> dict[str, Any]:
    f = i.onceki("a4", "masa.json")
    if not f.is_file():
        raise Girdi("girdi_x_gun")
    masa = json.loads(f.read_text(encoding="utf-8"))
    ilk10 = sorted(masa.get("neden_tuttu") or [], key=lambda w: -int(w.get("views") or 0))[:10]
    var = {c.get("kok_bag") for c in oku(i.store, "kartlar", []) if c.get("proje") == i.proje}
    yeni = []
    for w in ilk10:
        bag = "x:" + str(w.get("id"))
        if bag in var:
            continue
        bicim = "video" if w.get("video") else "gorsel" if w.get("gorsel") or w.get("hukum") == "gorsel" else "metin"
        ad = f"{w.get('hukum')} \u00b7 {str(w.get('text') or w.get('id'))[:80]}"
        olcut = yazi("x_taslak_olcut", bicim=bicim, kaynak=str(w.get("url") or w.get("id")), hukum=str(w.get("hukum")))
        c = yeni_kart(
            ad,
            "sahip",
            [olcut["tr"]],
            plan_id=str(i.plan.get("id") or ""),
            proje=i.proje,
            son_tarih=str(i.kart.get("son_tarih") or ""),
            kalem=f"{i.adim}:{w.get('id')}",
            rehber=_rehber(ad, olcut["tr"]),
        )
        c["kok_bag"] = bag
        yeni.append(c)
    if yeni:
        degistir(i.store, "kartlar", [], lambda L: L.extend(yeni))
    md = _md_tablo(
        veri()["rapor"]["sutun"]["x_ilk10"],
        [[w.get("url") or w.get("id"), w.get("hukum"), w.get("views")] for w in ilk10],
    )
    return sonuc("gecti" if ilk10 else "kaldi", [i.yaz("ilk10.md", md)], yeni=len(yeni))


def r_x_deney(i: Is) -> dict[str, Any]:
    k, f = i.girdi("kendi.json"), i.onceki("a4", "masa.json")
    if not k.is_file():
        raise Girdi("girdi_x_kendi")
    if not f.is_file():
        raise Girdi("girdi_x_gun")
    m = i.betik("scripts/masa.py")
    masa = json.loads(f.read_text(encoding="utf-8"))
    bas = str(i.kart.get("tarih") or zaman())[:19]
    out = m.deney(json.loads(k.read_text(encoding="utf-8")), masa.get("kaliplar") or [], bas, zaman()[:19])
    return sonuc("gecti", [i.yaz("deney.json", out)], hukum=out["hukum"])


KOSUCULAR: dict[str, Callable[[Is], dict[str, Any]]] = {
    "ornek_topla": r_ornek_topla,
    "kaynak_tara": r_kaynak_tara,
    "mevzuat_topla": r_mevzuat_topla,
    "kok_kayit": r_kok_kayit,
    "kartlara_bol": r_kartlara_bol,
    "son_gun": r_son_gun,
    "kapanis_takvimi": r_kapanis_takvimi,
    "atif_denetimi": r_atif_denetimi,
    "taslak_denetimi": r_taslak_denetimi,
    "fatura_topla": r_fatura_topla,
    "kdv_denetimi": r_kdv_denetimi,
    "banka_mutabakati": r_banka_mutabakati,
    "tutarlilik_denetimi": r_tutarlilik_denetimi,
    "kurgu": r_kurgu,
    "render": r_render,
    "olculu_kontrol": r_olculu_kontrol,
    "yapim_dosyasi": r_yapim_dosyasi,
    "teslim_paketi": r_teslim_paketi,
    "x_toplama": r_x_toplama,
    "x_kaliplar": r_x_kaliplar,
    "x_taslak_kartlari": r_x_taslak_kartlari,
    "x_deney": r_x_deney,
}


# ---------------------------------------------------------------- running a card
def _sha(f: Path) -> str:
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _plan_ve_paket(store: Any, plan_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    from pano_core import plan  # noqa: PLC0415

    p = next((x for x in oku(store, "planlar", []) if isinstance(x, dict) and x.get("id") == plan_id), None)
    if p is None:
        raise Hata("NOT_FOUND", f"No plan {plan_id}.", field="plan_id")
    return p, dict(plan.paket_kaynagi().get(str(p.get("paket"))) or {"ad": p.get("paket")})


def _kanitlar(k: dict[str, Any], r: dict[str, Any], klasor: Path | None) -> list[dict[str, Any]]:
    """The run's file evidence, one per criterion, checked by the same rule an agent's delivery meets (kart.
    _kanit_dogrula with the step's done evidence, d5): the file is the step's done file when the pack names one.
    When it does not hold, the run is "kaldi" with the reason (r is changed in place) and there is no evidence."""
    bk = bitti_kaniti(k)
    adaylar = [d for d in r["dosyalar"] if not bk or fnmatch.fnmatchcase(d["yol"], str(bk["dosya"]))]
    if not adaylar:
        r.update(durum="kaldi", ozet=yazi("kanit_tutmadi"), neden=f"no output file is {bk['dosya'] if bk else '?'}")
        return []
    d = adaylar[0]
    out = []
    for o in k.get("olcutler") or []:
        e = {"criterion_id": o["id"], "type": "file", "value": d["yol"], "sha256": d["sha256"]}
        why = _kanit_dogrula(e, o.get("metin", ""), klasor, kanit_kalibi(k, o["id"]), bk)
        if why:
            r.update(durum="kaldi", ozet=yazi("kanit_tutmadi"), neden=why)
            return []
        out.append(e)
    return out


ARSIV = "_eski-teslim"  # projeler/<folder>/_eski-teslim/<time>/<file>: an archived delivery's files, as delivered


def _yedekle(k: dict[str, Any], klasor: Path) -> tuple[Path | None, dict[str, str]]:
    """A delivered card's evidence files, copied before a run again may write over them: when the run does not pass,
    the archived delivery still opens as it was (its sha256 holds). (folder, {file: its copy}) relative to klasor."""
    if k.get("durum") not in ("kabul_bekliyor", "bitti"):
        return None, {}
    yer = klasor / ARSIV / re.sub(r"\D", "", zaman())[:14]
    out: dict[str, str] = {}
    for e in k.get("kanitlar") or []:
        y = str(e.get("value") or "")
        if e.get("type") != "file" or y in out or not (klasor / y).is_file() or _sha(klasor / y) != e.get("sha256"):
            continue
        (yer / y).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(klasor / y, yer / y)
        out[y] = (yer / y).relative_to(klasor).as_posix()
    return (yer if out else None), out


def _sirada(k: dict[str, Any]) -> bool:
    """Waiting for the plan's order. The mark stays on a card the person archived; that card is removed, not waiting."""
    return bool(k.get("bag_kilit")) and k.get("durum") == "kilitli"


def kos(store: Any, actor: dict[str, Any], wid: str) -> dict[str, Any]:
    """Run one code step card; write what happened on the card (and, when it passed, its file evidence)."""
    k = kart_bul(oku(store, "kartlar", []), wid)
    ka = k.get("kod_adim")
    if not isinstance(ka, dict) or ka.get("kosucu") not in KOSUCULAR:
        raise Hata("INVALID_INPUT", "This card is not a code step.", field="work_id")
    if not kosabilir(k) and not (_sirada(k) and actor.get("kind") == "human"):
        # the person's run reaches a step the plan's order still holds: its gate is its input files, and what comes
        # after it waits for the whole chain (kart.bag_kilidi_ac); an agent never takes it (kart.work_claim)
        raise Hata("INVALID_INPUT", f"This card is {k.get('durum')}; only an open card runs.", field="work_id")
    if k.get("kira"):  # an agent holds it: the desk does not run the same step beside it
        raise Hata("SCOPE_LOCKED", "An agent is working on this card.", field="work_id")
    klasor = kosu.proje_klasoru(store, str(k.get("proje") or ""))
    plan_, paket = _plan_ve_paket(store, str(k.get("plan_id") or ""))
    yedek_yeri, yedek = None, {}
    if klasor is None:
        r = sonuc("girdi", eksik=[yazi("girdi_klasor_yok")])
    else:
        klasor.mkdir(parents=True, exist_ok=True)
        yedek_yeri, yedek = _yedekle(k, klasor)
        try:
            r = KOSUCULAR[ka["kosucu"]](Is(store, actor, k, plan_, paket, klasor))
        except Girdi as e:
            r = sonuc("girdi", eksik=[yazi(e.key, **e.kw)])
        except Exception as e:  # noqa: BLE001 - a tool or network failure is said on the card, never a crash
            r = sonuc("olmadi", neden=f"{type(e).__name__}: {str(e)[:300]}")
    r.setdefault("ozet", yazi(r["durum"]) if r["durum"] in ("gecti", "kaldi", "girdi") else yazi("olmadi"))
    r["dosyalar"] = [{"yol": y, "sha256": _sha(klasor / y)} for y in r["dosyalar"] if klasor and (klasor / y).is_file()]
    r["tarih"], r["kosucu"] = zaman(), ka["kosucu"]
    r["klasor"] = klasor.name if klasor else ""  # projeler/<this>: where the card's files open for a preview (T17)
    kanitlar = _kanitlar(k, r, klasor) if r["durum"] == "gecti" and r["dosyalar"] else []

    from pano_core import kart as kart_core  # noqa: PLC0415 - only a delivery needs the chain's lock

    def fn(L: list[dict[str, Any]]) -> None:
        c = kart_bul(L, wid)
        c["kod_kosu"] = {x: v for x, v in r.items() if x != "kontrol"}
        if r["durum"] == "gecti" and kanitlar:
            # file evidence the desk hashed itself, one per criterion; the person still accepts (kabul)
            c["kanitlar"] = kanitlar
            c["teslim"] = {
                "tarih": zaman(),
                "ajan": "masa",
                "ajan_ad": "masa",
                "eksik": [],
                "reddedilen": [],
                "ozet": r["ozet"]["tr"],
                "olcut_sayisi": len(c.get("olcutler") or []),
                "kod": True,
            }
            if r.get("kontrol"):
                c["teslim"]["kontrol"] = [r["kontrol"]]
            c["durum"], c["kilit"] = "kabul_bekliyor", ""
            c.pop("bag_kilit", None)
            c["onay_kapisi"] = c["id"] in kart_core.onay_kapilari(store)  # as work_submit: the person's gate holds
            c.pop("eskidi", None)  # a fresh run is the answer to a root change
            kart_core.bag_uyari_temizle(L, wid)
            kart_core.bag_kilidi_ac(L, oku(store, "bagimliliklar", []))  # delivered: the chain goes on (test_zincir)
        elif c["durum"] in (
            "kabul_bekliyor",
            "bitti",
        ):  # a run again that did not pass: the old evidence no longer holds, so it moves to the card's archive
            # (audit T16-17 #5: it was dropped, with the person's written reason for passing it)
            eski = {a: c.pop(a) for a in ("kanitlar", "teslim") if a in c}
            for e in eski.get("kanitlar") or []:  # where its file opens as delivered (the run may have changed it)
                if e.get("value") in yedek:
                    e["arsiv"] = yedek[e["value"]]
            c.setdefault("eski_teslimler", []).append(
                {**eski, "durum": c["durum"], "kaldirildi": zaman(), "neden": f"{ka['kosucu']}: {r['durum']}"}
            )
            c["durum"] = "hazir"
            kart_core.sirasina_don(c, L, oku(store, "bagimliliklar", []))

    degistir(store, "kartlar", [], fn)
    if yedek_yeri and r["durum"] == "gecti" and kanitlar:  # a new delivery replaced it: the copy was ours, not kept
        shutil.rmtree(yedek_yeri, ignore_errors=True)
    olay(store, actor, "kod_adim", wid, f"{ka['kosucu']}: {r['durum']}", sonuc=r["durum"])
    return r


def calistir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "run a code step")
    return zarf(kos(store, actor, metin(req, "work_id", 3, 40)))


def plan_calistir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The automatic run: every open (or out-of-date) code step card of one plan, in plan order; a step waiting for
    input does not stop the next."""
    insan_sart(actor, "run the code steps")
    pid = metin(req, "plan_id", 3, 40)
    sira = [
        c
        for c in oku(store, "kartlar", [])
        if c.get("plan_id") == pid
        and isinstance(c.get("kod_adim"), dict)
        and (c.get("durum") in ACIK or _sirada(c) or (c.get("eskidi") and kosabilir(c)))
    ]
    return zarf({"plan_id": pid, "sonuclar": [{"work_id": c["id"], **kos(store, actor, c["id"])} for c in sira]})


def cita_topla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Before approval: the plan's quality bar examples collected by code and added to its board (bulgu 7)."""
    insan_sart(actor, "collect the plan's examples")
    from pano_core import plan  # noqa: PLC0415

    pid = metin(req, "plan_id", 3, 40)
    p, paket = _plan_ve_paket(store, pid)
    kok = kosu.proje_klasoru(store, str(p.get("proje") or "")) or kosu.proje_klasoru(store, "plan-" + pid)
    if kok is None:
        raise Hata("INVALID_INPUT", "This workspace has no folder to keep the collected examples.", field="plan_id")
    d = ornekler(paket, str(p.get("baslik") or ""), kok / "cita" / pid)
    iyi = [o for o in d["ornekler"] if _olculu(o)]
    if not iyi:
        return zarf({"plan_id": pid, "eklenen": 0, "notlar": d["notlar"][:10], "ozet": yazi("ornek_az")})
    out = plan.cita_ekle(store, actor, {"plan_id": pid, "ornekler": iyi[:50]})
    return zarf({**out["data"], "eklenen": len(iyi[:50]), "notlar": d["notlar"][:10]})


def _production_plan(store: Any, req: dict[str, Any]) -> dict[str, Any]:
    pid = str(req.get("plan_id") or "").strip()
    proje = str(req.get("proje") or req.get("project_id") or "").strip()
    planlar = [x for x in oku(store, "planlar", []) if isinstance(x, dict) and x.get("durum") == "acildi"]
    p = next((x for x in planlar if x.get("id") == pid or (proje and x.get("proje") == proje)), None)
    if p is None:
        raise Hata("NOT_FOUND", "No approved plan for this project.", field="plan_id")
    return p


def production_open(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The person's own computer shows the built production file: ne "dosya" opens the page in the default browser,
    "klasor" shows it selected in the file manager. 28 Oct: the desktop window does not open a new tab for the page,
    so the desk asks the system (yerel.os_adapters, as the folder button does). /api/v2/yapim is desk-only."""
    insan_sart(actor, "open the production file")
    p = _production_plan(store, req)
    klasor = kosu.proje_klasoru(store, str(p.get("proje") or ""))
    from pano_core import yapim  # noqa: PLC0415

    f = klasor / "teslim" / yapim.SAYFA if klasor is not None else None
    if f is None or not f.is_file():
        raise Hata("NOT_FOUND", "The production file is not built yet.", field="plan_id")
    try:
        from yerel import os_adapters  # noqa: PLC0415 - own install only
    except ImportError as e:
        raise Hata("INVALID_INPUT", "Files open only on the person's own computer.", field="ne") from e
    ne = str(req.get("ne") or "dosya")
    acildi = os_adapters.reveal(f) if ne == "klasor" else os_adapters.open_browser(f.resolve().as_uri())
    return zarf({"acildi": bool(acildi), "ne": ne, "dosya": f"teslim/{yapim.SAYFA}"})


def yapim_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The production file of a project (#451): the button on the plan and the agent's delivery_build tool."""
    p = _production_plan(store, req)
    if not insan(actor):  # an agent builds it only while holding a card of that project
        from pano_core import kok_harita  # noqa: PLC0415

        kok_harita._cagir(lambda: kok_harita._yazabilir(store, str(p.get("proje") or ""), actor))
    klasor = kosu.proje_klasoru(store, str(p.get("proje") or ""))
    if klasor is None:
        raise Hata("INVALID_INPUT", "This workspace has no project folder.", field="proje")
    _, paket = _plan_ve_paket(store, str(p["id"]))
    out = yapim_olustur(store, p, paket, klasor)
    sayfa = (klasor / "teslim" / out["sayfa"]).read_text(encoding="utf-8")
    olay(store, actor, "yapim_dosyasi", str(p["id"]), f"production file: {out['durum']}")
    return zarf(
        {
            **out,
            "plan_id": p["id"],
            "proje": p.get("proje"),
            "sayfa_html": sayfa if insan(actor) else None,
            "ozet": yazi("yapim_tamam"),
        }
    )


ROUTES = {
    ("POST", "/api/v2/kod-adim/calistir"): calistir,
    ("POST", "/api/v2/kod-adim/plan"): plan_calistir,
    ("POST", "/api/v2/plan/cita-topla"): cita_topla,
    ("POST", "/api/v2/yapim/olustur"): yapim_rota,
    ("POST", route_aliases.internal("/api/v2/production-desk/open")): production_open,
}
