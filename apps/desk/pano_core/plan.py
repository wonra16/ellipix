"""Plan engine: dream -> skeleton plan with TL in <= 2 s (no model) -> questions -> versions -> human approval -> cards.

- ``hayal``: kind (video / software / general) from the dream text, a 6-stage template, items with a TL estimate from
  the dated price table, at most 3 option questions (the first is recommended, with a reason) and pre-mortem cards.
  When the dream names an opened mastery's pack (its trigger words, then its sectors), the pack replaces the template:
  its 8 stages, its first 3 questions and its "did it work" measure (rota_shared.paket, U6).
- Every item carries three lines (who / how / TL): how = 3 capability cards from the map (rota_shared.yetenek).
- If an agent is connected, next_action tells it to plan the dream; the agent fills the draft with ``plan_create``
  (MCP prompt ``make_plan``). An agent's draft is a new version; it never approves.
- Answers go to the decision ledger ("you chose: ... because: ..."); "fix" = a new version, old ones kept; every
  version gets a model-free final-check badge.
- "Approve plan" is the person's only: items become cards with acceptance criteria (owner items carry a help box and
  go to the person's list; agent items go to the queue); a card without a criterion is never assignable;
  in a video plan the production card stays locked until the person approves the first frame.
- Quality bar (#455 U8): a pack with a ``cita`` block puts its board (rota_shared.cita) in the plan; examples come
  by code from the radar (apps/radar/cita_topla.py) or by hand from the board's recipe card (``plan_cita``, a new
  version each time). Tools the board's top work used rank first in every item's how line. The plan is not approved
  while the board has fewer real examples than the pack's en_az_ornek: the refusal names how many are missing and
  carries the recipe card.
- A plan without a "did it work" measure is never approved; approval opens one measure card per time (48 h, 7 days)
  and puts the plan report inside the project (a new one when the plan named none).
"""

from __future__ import annotations

import json
import os
import re
import time
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared import cita as cita_motoru
from rota_shared import kosu as kosu_bicimi
from rota_shared import ozen as ozen_tablo
from rota_shared import paket as paket_bicimi
from rota_shared import yetenek

from pano_core import dispatch, fiyat, kosu
from pano_core.kart import (
    Hata,
    adim,
    degistir,
    insan,
    insan_sart,
    m,
    metin,
    oku,
    olay,
    yeni_id,
    yeni_kart,
    zaman,
    zarf,
)

KINDS = ("video", "yazilim", "genel")
PACK_ROOT_KIND = {"medya": "video"}  # a shut pack whose root is media still fits the video template
QUESTION_FIELDS = ("amac", "kitle", "cikti", "his", "bitti", "malzeme")  # what a question settles on the plan sheet
# the plan talk (owner 28 Oct): an agent writes a short "who did this, how" note before it plans
RESEARCH_FIRST = (
    "An agent is connected: first a short research note, who did this and how, with 3-5 sources you opened, "
    'sent as card.research = {"note": "...", "sources": [{"title": "", "link": "", "what": ""}]}. '
    "Then for each step of the skeleton, capability_search the tool that does it and send your pick as card.tools = "
    '{"<item id>": ["<card id>", ...]} (1-3 each); the person connects the missing ones at approval.'
)
# d11 (after CCGS /start): where the person starts; the intent step asks that start's questions first
BASLANGIC = ("fikir_yok", "belirsiz", "net", "mevcut")
SIFIRDAN = ("fikir_yok", "belirsiz")  # starts that say there is no work yet
KAPSAM_SINIR = 7  # d12: a first delivery past this many items is objected to (the person may still go on)
HAZIRLIK = ("niyet", "arastirma", "plan", "olcum")  # pack stages that deliver nothing to the person
MCP_KIND = {"video": "video", "yazilim": "software", "genel": "general"}
SURE_RE = re.compile(r"(\d{1,3})\s*(sn|saniye|sec|s\b|dk|dakika|min)", re.I)
TOHUM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "veri_tohum", "plan_sablonlari.json")
REPO = Path(__file__).resolve().parents[3]
# G-06: a repo (or ROTA_YONTEM_KOK) has the packs and the map on disk. Since T16 an install carries each pack's running
# parts too (packages/ustalik: paket.json, scripts as bytecode, data; packaging/windows/portable.py) so its code steps
# run; the capability map still comes from the door data the server signs (hesap.yontem.iskelet). A pack opens only
# when the licence says so (ayarlar.opened_masteries), on disk or not.
YETENEK_YOL = REPO / "packages" / "yetenek" / "kartlar.json"


def ustalik_kok() -> Path:
    env = os.environ.get("ROTA_YONTEM_KOK")
    return (Path(env) if env else REPO / "packages") / "ustalik"


@lru_cache(maxsize=4)
def _paketler(kok: str) -> dict[str, dict[str, Any]]:
    return paket_bicimi.yukle(Path(kok))[0]  # a pack that fails the format is never offered


@lru_cache(maxsize=1)
def _kartlar_diskten(yol: str) -> list[dict[str, Any]]:
    return yetenek.yukle(Path(yol))


def _sunucu_iskeleti() -> dict[str, Any]:
    try:
        from hesap import yontem  # noqa: PLC0415 - the desk's account side (same seam as ayarlar.opened_masteries)
    except ImportError:
        return {}
    return yontem.iskelet()


def paket_kaynagi() -> dict[str, dict[str, Any]]:
    """The packs a plan can use: the folder's own when it is on disk, else the server's signed skeleton (G-06)."""
    kok = ustalik_kok()
    if kok.is_dir():
        return _paketler(str(kok))
    return dict(_sunucu_iskeleti().get("paketler") or {})


def _kartlar(store: Any = None) -> list[dict[str, Any]]:
    """The capability map; with a store also the person's own cards (tools they brought, pano_core.getir), so the
    picker, the tool-change button (yetenek_secilen) and the run log see them like any map card."""
    base = (
        _kartlar_diskten(str(YETENEK_YOL))
        if YETENEK_YOL.is_file()
        else [k for k in _sunucu_iskeleti().get("kartlar") or [] if isinstance(k, dict)]
    )
    if store is None:
        return base
    from pano_core import getir  # noqa: PLC0415 - getir reaches plan lazily too

    return [*base, *getir.kartlar(store)]


@lru_cache(maxsize=1)
def sablonlar() -> dict[str, Any]:
    with open(TOHUM, encoding="utf-8") as f:
        return json.load(f)


def tur_bul(hayal: str) -> str:
    k = sablonlar()["tur_kaliplari"]
    v, s = len(re.findall(k["video"], hayal, re.I)), len(re.findall(k["yazilim"], hayal, re.I))
    if v and v >= s:
        return "video"
    if s:
        return "yazilim"
    return "genel"


def sure_bul(hayal: str, varsayilan: int = 30) -> int:
    m = SURE_RE.search(hayal)
    if not m:
        return varsayilan
    n = int(m.group(1))
    return max(5, min(n * 60 if m.group(2).lower().startswith(("dk", "dak", "min")) else n, 600))


def _doldur(v: Any, ctx: dict[str, Any]) -> Any:
    if isinstance(v, str):
        return v.format(**ctx) if "{" in v else v
    if isinstance(v, list):
        return [_doldur(x, ctx) for x in v]
    if isinstance(v, dict):
        return {k: _doldur(x, ctx) for k, x in v.items()}
    return v


def _kalem(k: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    miktar = k["miktar"] if isinstance(k["miktar"], (int, float)) else ctx[k["miktar"]]
    t = fiyat.tahmin(k["fiyat"], miktar)
    if k.get("jeton"):
        t["istemci_jeton"] = k["jeton"]
    out = {
        "id": k["id"],
        "ne": _doldur(k["ne"], ctx),
        "kim": k["kim"],
        "yol": "sen_uret",
        "arac": t["arac"],
        "tahmin": t,
    }
    out["olcut"] = _doldur(k["olcut"], ctx)
    if k.get("onizleme"):  # U3: a cheap draft route first; the paid finish waits for the person's yes on the draft
        out["kiyas"] = fiyat.kiyas(k["onizleme"], {"ad": t["arac"], "fiyat": k["fiyat"]}, miktar)
    for f in ("rehber", "kilit", "cikti"):
        if k.get(f):
            out[f] = _doldur(k[f], ctx)
    if k.get("uretim"):  # a making item: ready assets are matched on the dream too ("3D nesne" in the dream)
        out["uretim"], out["hayal"] = True, ctx.get("hayal", "")
    return out


def _satirlar(
    k: dict[str, Any],
    sektorler: list[str],
    asama: str = "",
    kanit: dict[str, float] | None = None,
    gunluk: list[dict[str, Any]] | None = None,
    harita: list[dict[str, Any]] | None = None,
    proje: str | None = None,
) -> dict[str, str]:
    """V3: the three lines under a card (who / how / TL). How = capability cards when the step has a sector (a pack
    step): the quality bar board's evidence first (``kanit``), then what the run log taught (``gunluk``); a template
    item says how with its help box's first line. The first three cards carry "why this tool" (yetenek_neden).
    harita: the cards to pick from (_kartlar(store): the map plus the person's own); default the map alone.
    proje: the plan's project, so the run log teaches what worked here (rota_shared.kosu.ogren, E3)."""
    kanit = kanit or {}
    secim = (
        kosu_bicimi.sec(
            _kartlar() if harita is None else harita,
            k["ne"],
            k.get("yetenek"),
            sektorler,
            asama,
            gunluk or (),
            kanit=kanit,
            proje=proje or None,
        )
        if sektorler
        else {}
    )
    secilen = secim.get("kartlar") or []
    k["yetenekler"] = [c["id"] for c in secilen]
    _maliyet(k, secilen[:3], _kartlar() if harita is None else harita)
    if secilen:
        k["yetenek_neden"] = [kosu.neden_satiri(c, n) for c, n in zip(secilen[:3], secim["neden"], strict=False)]
    adlar = m("kalem_onlem_sep").join(
        str(c["ad"]).split(" (")[0][:40] + (m("satir_kanitli") if kanit.get(str(c["id"])) else "") for c in secilen[:3]
    )
    if not adlar and (k.get("rehber") or {}).get("nasil"):
        adlar = str(k["rehber"]["nasil"][0])
    kim = "satir_kim_tarif" if k.get("yol") == "tarif" else "satir_kim_ajan" if k["kim"] == "ajan" else "satir_kim_sen"
    t = k.get("tahmin") or {}
    k["satirlar"] = {
        "kim": m(kim) + (m("satir_model_yok") if k.get("model") == "gerekmez" else ""),
        "nasil": m("satir_nasil", araclar=adlar) if adlar else m("satir_nasil_bos"),
        "tl": m("satir_tl", tl=f"{float(t.get('tl', 0)):.0f}", arac=t.get("arac", "")),
    }
    return dict(k["satirlar"])


def hazir_satirlari(harita: list[dict[str, Any]], metin_: str) -> list[dict[str, Any]]:
    """U3 step zero for one piece of work: the ready-asset sources that fit, each 0 TL with its licence and credit
    line, a link and a recipe (we never download)."""
    return [
        {f: c.get(f) for f in ("id", "ad", "link", "lisans", "atif", "bicim", "tarif")}
        | {"tl": 0, "satir": m("hazir_bulundu", ad=c["ad"], lisans=c["lisans"]), "soru": m("hazir_soru")}
        for c in yetenek.hazir_varlik(harita, metin_)
    ]


def _maliyet(k: dict[str, Any], secilen: list[dict[str, Any]], harita: list[dict[str, Any]]) -> None:
    """U3 on one item. Step zero: ready assets that fit the step (``hazir``: 0 TL with licence and credit line, a link
    and a recipe, nothing downloaded). Then a tool on the how line that has a draft and a finish route gives the item
    its side-by-side TL (``kiyas``, one try of fiyat.DENEME_SN seconds) unless the template set one."""
    hz = hazir_satirlari(harita, k["ne"] + (" " + k["hayal"] if k.get("uretim") and k.get("hayal") else ""))
    if hz:
        k["hazir"] = hz
    else:
        k.pop("hazir", None)
    if not k.get("kiyas"):
        c = next((c for c in secilen if c.get("onizleme_yolu") and c.get("bitis_yolu")), None)
        if c:
            k["kiyas"] = fiyat.kiyas(c["onizleme_yolu"], c["bitis_yolu"], fiyat.DENEME_SN) | {"kart": c["id"]}


def pick_tools(store: Any, kart: dict[str, Any], dream_: str, secim: dict[str, Any] | None = None) -> int:
    """Research/plan phase (owner 28 Oct: "the agent chooses the tools, the person does not have to remember"). Each
    step gets at most 2 real cards (``araclar``: kind, free / paid / not checked, connected, why) only when it makes
    something (source_catalog.step_categories: video, image, voice, music, cut, research...) and a card is in that
    category with a confident score (connected, learned, evidence A/B); a thinking, brief, plan or check step gets no
    tool line. ``secim`` {item id: [card ids]} is the agent's own pick from plan_create and wins ("ajan secti").
    ``arac_durumu`` says which: ajan / katalog / arastirmada (a making step nothing confident fits: the research
    card picks) / yok. dream_ is kept for the callers (the dream no longer picks tools by its words). Returns how
    many steps got tools."""
    from pano_core import source_catalog as kk  # noqa: PLC0415 - source_catalog reads the map through this module

    read = lambda n, e: oku(store, n, e)  # noqa: E731
    pool = kk.benimkiler(read) + kk.katalog(read)
    by_id, bag, n = {c["id"]: c for c in pool}, kk.bagli(read), 0
    ogr = kosu.ogrenme(store, str(kart.get("proje") or "") or None)
    for a in kart.get("asamalar") or []:
        for k in a.get("kalemler") or []:
            k.pop("araclar", None)
            if k.get("kod"):  # the desk runs it itself (T16): no tool to connect
                k["arac_durumu"] = "yok"
                continue
            kat = kk.step_categories(k, str(a.get("asama") or ""))
            ids = [str(i) for i in (secim or {}).get(k["id"]) or [] if str(i) in by_id][: kk.EN_COK_ARAC]
            neden, durum = [m("tool_reason_agent")] * len(ids), "ajan"
            if not ids and kat:
                durum = "katalog"
                # a pack's picker cards stay only when they are in the step's category
                ids = [i for i in k.get("yetenekler") or [] if i in by_id and kk.card_categories(by_id[i]) & kat]
                ids = ids[: kk.EN_COK_ARAC] or [c["id"] for c in kk.step_tools(pool, kat, bag, ogr)]
                neden = []
            if not ids:
                k["arac_durumu"] = "arastirmada" if kat else "yok"
                continue
            k["arac_durumu"] = durum
            k["araclar"] = [
                kk.plan_card(by_id[i], bag, neden[j] if j < len(neden) else by_id[i]["what_for"][:120])
                for j, i in enumerate(ids)
            ]
            adlar = m("kalem_onlem_sep").join(x["ad"].split(" (")[0][:40] for x in k["araclar"])
            k.setdefault("satirlar", {})["nasil"] = m("satir_nasil", araclar=adlar)
            n += 1
    return n


def refresh_connected(store: Any, kart: dict[str, Any]) -> list[dict[str, Any]]:
    """The plan's tools with "connected" read now (a tool may have been connected since the draft): updates the
    flags in place and returns the ones still not connected, each once."""
    from pano_core import source_catalog as kk  # noqa: PLC0415

    bag, eksik = kk.bagli(lambda n, e: oku(store, n, e)), {}
    for a in kart.get("asamalar") or []:
        for k in a.get("kalemler") or []:
            for x in k.get("araclar") or []:
                x["bagli"] = bool(x.get("bagli")) or x["id"] in bag
                if x.get("baglanir") and not x["bagli"]:
                    eksik.setdefault(x["id"], x)
    return list(eksik.values())


def _sablon(tur: str, hayal: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    sn = sure_bul(hayal)
    ctx = {"sn": sn, "sahne": max(3, round(sn / 5)), "ses_bin_karakter": max(1, sn * 15 / 1000), "hayal": hayal}
    t = sablonlar()["sablonlar"][tur]
    asamalar = [
        {"no": i, "ad": a["ad"], "kalemler": [_kalem(k, ctx) for k in a["kalemler"]]}
        for i, a in enumerate(t["asamalar"], 1)
    ]
    for a in asamalar:
        for k in a["kalemler"]:
            _satirlar(k, [])
            k.pop("hayal", None)  # only for the match: the plan card already carries the dream once
    return asamalar, [dict(q) for q in t["sorular"]], [dict(r) for r in t["on_olum"]]


def _paket_asamalar(
    pk: dict[str, Any],
    kanit: dict[str, float] | None = None,
    gunluk: list[dict[str, Any]] | None = None,
    harita: list[dict[str, Any]] | None = None,
    proje: str | None = None,
) -> list[dict[str, Any]]:
    """A pack's road map as plan stages: its 8 stages in order, each step an item with TL, criterion and lines.
    kisi and tarif steps are the person's (tarif = made in an outside tool from a recipe card); model: gerekmez stays
    on the item so no model is called for it (#450)."""
    out = []
    for no, s in enumerate(paket_bicimi.ASAMALAR, 1):
        kal = []
        for a in (x for x in pk["adimlar"] if x["asama"] == s):
            kim = "ajan" if a["kim"] == "ajan" else "sahip"
            t = fiyat.tahmin("kendi_ajan_adim" if kim == "ajan" else "insan_saat", 1)
            k: dict[str, Any] = {
                "id": a["id"],
                "ne": a["ad"],
                "kim": kim,
                "yol": "tarif" if a["kim"] == "tarif" else "sen_uret",
                "arac": t["arac"],
                "tahmin": t,
                "olcut": a["kabul"],
                "model": a["model"],
                "yetenek": list(a.get("yetenek") or []),
                "kapilar": list(a.get("kapilar") or []),
            }
            if a.get("cikti_turu"):  # what the step delivers (rota_shared.kosu.TURLER): the merge gate checks it
                k["cikti_turu"] = a["cikti_turu"]
            if a.get("bitti_kaniti"):  # d5: how the step's done shows on disk (rota_shared.paket.kanit_bak)
                k["bitti_kaniti"] = dict(a["bitti_kaniti"])
            if kim == "ajan" and a["model"] == "gerekmez":  # T16: the desk runs it itself (pano_core.kod_adim)
                from pano_core.kod_adim import kosucu_adi  # noqa: PLC0415 - kod_adim imports the card core

                k["kod"] = kosucu_adi(pk.get("ad", ""), a["id"])
            satir = _satirlar(k, pk["sektorler"], s, kanit, gunluk, harita, proje)
            if kim == "sahip":
                nasil = [m("rehber_adim", ne=a["ad"])]
                if k["yetenekler"]:
                    nasil.append(satir["nasil"])
                nasil.append(m("rehber_kabul", kabul=a["kabul"]))
                k["rehber"] = {"nasil": nasil, "cikti": a["kabul"], "yer": m("rehber_yer")}
            kal.append(k)
        out.append({"no": no, "ad": m("asama_" + s), "asama": s, "kalemler": kal})
    return out


def paket_bul(store: Any, hayal: str, sektor: str = "") -> dict[str, Any] | None:
    """The opened pack the dream names: most trigger words found (at a word start), a named sector breaks ties.
    The licence gate is unchanged: a pack whose mastery is not opened is never picked (ayarlar.opened_masteries)."""
    hepsi = paket_kaynagi()
    adaylar = pack_candidates(hayal, sektor, best_only=True)
    if not adaylar:
        return None  # no pack named: the licence is not even asked, the skeleton stays model- and network-free
    from pano_core import ayarlar  # noqa: PLC0415 - ayarlar imports the first-run module, which imports this one

    acik = ayarlar.opened_masteries(lambda k, d: oku(store, k, d))
    # owner 28 Oct (Nosferatu): only the packs the words name best compete; a shut best pack never hands the job to
    # a weaker open one (a production-file sentence became a 30 s ad plan)
    return next((hepsi[ad] for ad in adaylar if ad in acik), None)


def closed_pack(store: Any, hayal: str, sektor: str = "") -> dict[str, Any] | None:
    """The best-named pack when it is not open here: {ad, baslik} for the one plain line the person sees."""
    if paket_bul(store, hayal, sektor):
        return None
    ad = next(iter(pack_candidates(hayal, sektor, best_only=True)), None)
    pk = paket_kaynagi().get(ad) if ad else None
    return {"ad": pk["ad"], "baslik": pk["baslik"], "kok_turu": pk.get("kok_turu", "")} if pk else None


def pack_candidates(hayal: str, sektor: str = "", best_only: bool = False) -> list[str]:
    """The packs the dream's words name, best first, licence not asked (the proposal says when the best is shut).
    best_only: only those with the top score (ties stay, a named sector first)."""
    h = yetenek.anahtar(hayal)
    puanli = []
    for ad, pk in paket_kaynagi().items():
        n = sum(1 for t in pk["tetik"] if re.search(r"(?<![a-z0-9])" + re.escape(yetenek.anahtar(t)), h))
        if n:
            puanli.append((-n, sektor not in pk["sektorler"], ad))
    puanli.sort()
    if best_only and puanli:
        puanli = [x for x in puanli if x[0] == puanli[0][0]]
    return [ad for *_, ad in puanli]


def iskelet(
    hayal: str,
    tur: str | None = None,
    pk: dict[str, Any] | None = None,
    gunluk: list[dict[str, Any]] | None = None,
    harita: list[dict[str, Any]] | None = None,
    proje: str | None = None,
    soru: int = paket_bicimi.GOSTERILEN_SORU,
) -> dict[str, Any]:
    tur = tur if tur in KINDS else tur_bul(hayal)
    if pk:
        asamalar = _paket_asamalar(pk, gunluk=gunluk, harita=harita, proje=proje)
        sorular, on_olum = paket_bicimi.sorular(pk, soru), []
        olcu = dict(pk["olcu"])
    else:
        asamalar, sorular, on_olum = _sablon(tur, hayal)
        olcu = dict(sablonlar()["sablonlar"][tur]["olcu"])
    kal = [k for a in asamalar for k in a["kalemler"]]
    ek: dict[str, Any] = {}
    if pk:
        ek["paket"] = {f: pk[f] for f in ("ad", "surum", "baslik", "kok_turu", "teslim")}
        ek["tr_kapilari"] = list(pk.get("tr_kapilari") or [])
        if pk.get("cita"):
            ek["cita"] = cita_ozeti(pk["cita"], [])
    return {
        "tur": tur,
        "kart": {
            **ek,
            "olcu": olcu,
            "baslik": hayal.split("\n")[0][:90],
            "hayal": {"temiz": hayal[:600]},
            "asamalar": asamalar,
            "toplam": fiyat.toplam(kal),
            "on_olum": on_olum,
            "hak_bayraklari": hak_bayraklari(hayal),
            "fiyat_tablosu": {
                "tarih": fiyat.tablo()["tarih"],
                "etiket": fiyat.tablo()["etiket_tr"],
                "guven_notu": fiyat.tablo()["guven_notu_tr"],
            },
        },
        "sorular": [dict(s, cevap="") for s in sorular[:soru]],
    }


def cita_ozeti(blok: dict[str, Any], ornekler: list[Any]) -> dict[str, Any]:
    """The board a plan carries: the pack's block, the examples as given, the scored board and the recipe card."""
    return {
        "blok": blok,
        "ornekler": ornekler,
        "pafta": cita_motoru.pafta(ornekler, blok, _kartlar()),
        "tarif": cita_motoru.tarif(blok),
    }


def _cita_rapor(c: dict[str, Any]) -> str:
    pf = c["pafta"]
    L = [m("rapor_cita", gercek=pf["gercek"], en_az=pf["en_az"], olculer=", ".join(pf["olculer"]))]
    for o in pf["ornekler"][:10]:
        olc = ", ".join(f"{k} {v:,}".replace(",", ".") for k, v in o["olculer"].items())
        L.append(
            m("rapor_cita_ornek", puan=f"{o['puan']:.2f}", baslik=o.get("baslik", ""), kaynak=o["kaynak"],
              tarih=o["tarih"], olculer=olc, link=o["link"])
        )  # fmt: skip
    if not pf["tamam"]:
        t = c["tarif"]
        L.append(m("rapor_cita_eksik", metin=cita_motoru.eksik_metni(pf)))
        adimlar = "\n".join(f"{i}. {a}" for i, a in enumerate(t["adimlar"], 1))
        L.append(m("rapor_cita_tarif", baslik=t["baslik"], adimlar=adimlar, nerede="; ".join(t["nerede"])))
    return "\n".join(L)


def _zaman(z: str) -> str:
    return m("zaman_sa", n=z[:-2]) if z.endswith("sa") else m("zaman_g", n=z[:-1])


def _gun(z: str) -> int:
    return -(-int(z[:-2]) // 24) if z.endswith("sa") else int(z[:-1])  # 48 sa -> 2 days


def rapor(p: dict[str, Any], kart: dict[str, Any]) -> str:
    """V2: the plan report (no model): questions and choices, each item with its three lines and criterion, the
    measure and the total. It lands in the project on approval."""
    L = [m("rapor_baslik", baslik=p.get("baslik", ""))]
    pk = kart.get("paket")
    if pk:
        L.append(m("rapor_paket", baslik=pk.get("baslik", ""), ad=pk.get("ad", ""), surum=pk.get("surum", "")))
    L.append(m("rapor_hayal", hayal=str(p.get("hayal", ""))[:600]))
    if p.get("sorular"):
        L.append(m("rapor_sorular"))
        L += [m("rapor_soru", soru=q["soru"], cevap=q.get("cevap") or m("rapor_cevapsiz")) for q in p["sorular"]]
    if kart.get("cita"):
        L.append(_cita_rapor(kart["cita"]))
    for a in kart.get("asamalar") or []:
        L.append(m("rapor_asama", no=a.get("no", ""), ad=a.get("ad", "")))
        for k in a.get("kalemler") or []:
            s = k.get("satirlar") or _satirlar(dict(k), [])
            L.append(m("rapor_kalem", ne=k["ne"], kim=s["kim"], nasil=s["nasil"], tl=s["tl"], olcut=k.get("olcut", "")))
    o = kart.get("olcu") or {}
    if str(o.get("ne", "")).strip():
        L.append(m("rapor_olcu", ne=o["ne"], zaman=", ".join(_zaman(z) for z in o.get("ne_zaman") or [])))
    t = kart.get("toplam") or {}
    if t:
        L.append(m("rapor_toplam", tl=f"{float(t.get('tl', 0)):.0f}", etiket=t.get("fiyat_etiketi", "")))
    return "\n\n".join(L)


def hak_bayraklari(hayal: str) -> list[dict[str, str]]:
    """V-2.6: real person, brand or music risk seen before anything is made (model-free keyword table)."""
    out = []
    for tur, k in sablonlar().get("hak_kaliplari", {}).items():
        hit = re.search(r"(?<!\w)" + k["desen"], hayal, re.I)  # word start: "g-unl-uk" is not "unlu"
        if hit:
            out.append({"tur": tur, "bulunan": hit.group(0), "metin": k["metin"]})
    return out


ZAMAN_RE = re.compile(r"^[1-9][0-9]*(sa|g)$")


def olcu_tamam(o: Any) -> bool:
    """V4: a measure says what is looked at and when (48sa, 7g ...)."""
    return (
        isinstance(o, dict)
        and bool(str(o.get("ne", "")).strip())
        and bool(o.get("ne_zaman"))
        and all(isinstance(z, str) and ZAMAN_RE.match(z) for z in o["ne_zaman"])
    )


# ---------------------------------------------------------------- final check (no model) on every version
def son_kontrol(kart: dict[str, Any]) -> dict[str, Any]:
    sorun = []
    if not kart.get("asamalar") and not kart.get("items"):
        sorun.append(m("k_bos"))
    for a in kart.get("asamalar") or []:
        for k in a.get("kalemler") or []:
            if not str(k.get("olcut", "")).strip():
                sorun.append(m("k_olcut", id=k.get("id")))
            if k.get("kim") == "sahip" and not (k.get("rehber") or {}).get("nasil"):
                sorun.append(m("k_rehber", id=k.get("id")))
            if "tahmin" not in k:
                sorun.append(m("k_tl", id=k.get("id")))
    if not olcu_tamam(kart.get("olcu")):
        sorun.append(m("k_olcu"))
    if kart.get("cita") and not kart["cita"]["pafta"]["tamam"]:
        sorun.append(cita_motoru.eksik_metni(kart["cita"]["pafta"]))
    if kart.get("items") is not None or kart.get("master_prompt"):  # an agent's full card (make_plan schema)
        from araclar import plan_masasi

        sorun.extend(plan_masasi.check(kart))
    return {
        "durum": "tamam" if not sorun else "eksik",
        "sorunlar": sorun[:12],
        "tarih": zaman(),
        "kim": "server (no model)",
    }


def _risk(k: dict[str, Any]) -> dict[str, Any]:
    """d12: how risky one item is, from what the plan already knows: each reason a code the desk names."""
    neden = []
    if k.get("kiyas"):
        neden += ["ucretli", "ucretli"]  # a paid finish route weighs double
    if k.get("yol") == "tarif":
        neden.append("dis_arac")
    if (k.get("tahmin") or {}).get("guven") == "dusuk":
        neden.append("fiyat_belirsiz")
    if k.get("kim") == "ajan" and k.get("model") != "gerekmez":
        neden.append("model")
    if k.get("kim") == "ajan" and "yetenekler" in k and not k["yetenekler"]:
        neden.append("yeni_arac")
    return {"puan": len(neden), "neden": sorted(set(neden))}


def kapsam(kart: dict[str, Any]) -> dict[str, Any]:
    """d12 (after CCGS scope-check): the first delivery list, the items past the limit to cut (the person's own
    order is the priority) and the build order riskiest first. A person-written list (ilk_teslim_kisi) wins."""
    if kart.get("ilk_teslim_kisi"):
        liste = [dict(x, risk={"puan": 0, "neden": []}) for x in kart["ilk_teslim_kisi"]]
    else:
        liste = [
            {"id": k["id"], "ne": k["ne"], "risk": _risk(k)}
            for a in (kart.get("asamalar") or [])[1:]  # stage 1 is the intent: it delivers nothing
            if a.get("asama") not in HAZIRLIK
            for k in a.get("kalemler") or []
        ]
    kalan, kes = liste[:KAPSAM_SINIR], liste[KAPSAM_SINIR:]
    sira = [x["id"] for _, x in sorted(enumerate(kalan), key=lambda t: (-t[1]["risk"]["puan"], t[0]))]
    return {"sinir": KAPSAM_SINIR, "sayi": len(liste), "fazla": len(kes) > 0, "liste": liste, "kes": kes, "sira": sira}


def _surum(
    p: dict[str, Any], kart: dict[str, Any], kaynak: str, actor: dict[str, Any], notlar: list[str] | None = None
) -> dict[str, Any]:
    kart["ilk_teslim"] = kapsam(kart)
    V = p.setdefault("surumler", [])
    v = {
        "no": len(V) + 1,
        "tarih": zaman(),
        "kaynak": kaynak,
        "kim": actor.get("kind"),
        "kart": kart,
        "son_kontrol": son_kontrol(kart),
        "notlar": notlar or [],
    }
    V.append(v)
    return v


def _bul(L: list[dict[str, Any]], pid: str) -> dict[str, Any]:
    for p in L:
        if p.get("id") == pid:
            return p
    raise Hata("NOT_FOUND", f"No plan {pid}.", field="plan_id", fix_hint="Use a plan id from next_action or item_get.")


def baslangic_uyarisi(store: Any, bas: str, proje: str) -> dict[str, Any] | None:
    """d11: the start the person picked against what is already there, said once at creation. 'No idea' or 'vague'
    with open plans or project files already there, or 'existing work' with none: a warning, never a block."""
    acik = [
        x
        for x in oku(store, "planlar", [])
        if isinstance(x, dict)
        and x.get("durum") in ("soru", "hazir", "acildi")
        and (not proje or x.get("proje") == proje)
    ]
    klasor = kosu.proje_klasoru(store, proje) if proje else None
    dosya = sum(1 for f in klasor.rglob("*") if f.is_file()) if klasor is not None and klasor.is_dir() else 0
    if bas in SIFIRDAN and (acik or dosya):
        return {"kod": "var", "plan": len(acik), "dosya": dosya}
    if bas == "mevcut" and not acik and not dosya:
        return {"kod": "yok", "plan": 0, "dosya": 0}
    return None


def ajan_bagli(store: Any) -> bool:
    """An agent is connected that will be told to plan (next_action -> plan_create). 0.3.2 #10: the agent apps
    "Bagla" connects are bag_* records in baglantilar; reading only ajanlar never asked them."""
    from pano_core import baglantilar  # noqa: PLC0415 - baglantilar imports kart, as this module does

    return any(a.get("durum") == "bagli" for a in oku(store, "ajanlar", [])) or any(
        str(k.get("id", "")).startswith("bag_") and k.get("durum") == "bagli" for k in baglantilar.kayitlar(store)
    )


def netlestirme_sayisi(store: Any, proje: str) -> int:
    """How many clarifying questions a new plan asks: the care table's netlestirme_sorusu at the project's level,
    else the account's (Hizli 1, Dengeli 3 as #118, En iyisi 5)."""
    return int(ozen_tablo.deger("netlestirme_sorusu", dispatch.ozen_coz(store, "", proje)[0]))


# ---------------------------------------------------------------- handlers
def hayal(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/plan/hayal -> skeleton in well under 2 s, no model."""
    t0 = time.perf_counter()
    bas = str(req.get("baslangic") or "net")
    if bas not in BASLANGIC:
        raise Hata("INVALID_INPUT", f"baslangic must be one of {', '.join(BASLANGIC)}.", field="baslangic")
    if bas == "fikir_yok" and len(str(req.get("hayal") or "").strip()) < 8:
        h = m("baslangic_bos_hayal")  # no idea yet: the questions find it, the dream box may stay empty
    else:
        h = metin(req, "hayal", 8, 4000)
    pk = paket_bul(store, h, str(req.get("sektor") or ""))
    # a shut pack: the honest general skeleton, never another kind's template (owner 28 Oct, Nosferatu: a film
    # production file became the 30 s ad template); only a media pack's own kind (video) keeps its template
    kapali = None if pk else closed_pack(store, h, str(req.get("sektor") or ""))
    kind0 = req.get("tur") if req.get("tur") in KINDS else tur_bul(h)
    if kapali and PACK_ROOT_KIND.get(kapali["kok_turu"]) == kind0:
        kapali = None
    proje = str(req.get("proje") or req.get("project_id") or "")[:60]
    soru = netlestirme_sayisi(store, proje)
    sk = iskelet(
        h,
        "genel" if kapali else req.get("tur"),
        pk,
        kosu.ogrenme_gunlugu(store) if pk else None,
        _kartlar(store) if pk else None,
        proje,
        soru,
    )
    if kapali:
        sk["kart"]["closed_pack"] = kapali
    pick_tools(store, sk["kart"], h)
    # the intent step (stage 1) asks the start's own questions first; the pack's or template's fill the rest
    ilk = [dict(q, cevap="") for q in sablonlar()["baslangic"][bas]["sorular"]]
    sk["sorular"] = (ilk + sk["sorular"])[:soru]
    sk["kart"]["baslangic"] = bas
    uyari = baslangic_uyarisi(store, bas, proje)
    pid = yeni_id("pln", 10)
    p: dict[str, Any] = {
        "id": pid,
        "tarih": zaman(),
        "guncel": zaman(),
        "baslik": sk["kart"]["baslik"],
        "hayal": h,
        "link": str(req.get("link", ""))[:500],
        "kaynak": str(req.get("kaynak", "yeni"))[:120],
        "tur": sk["tur"],
        "tur_mcp": MCP_KIND[sk["tur"]],
        "paket": pk["ad"] if pk else None,
        "proje": proje,
        "durum": "soru" if sk["sorular"] else "hazir",
        "sorular": sk["sorular"],
        "baslangic": bas,
        "baslangic_uyari": uyari,
        "surumler": [],
        "notlar": [],
        "malzeme_durum": {},
        "gecmis": [],
        "ajan_istegi": ajan_bagli(store),
    }
    v = _surum(p, sk["kart"], "iskelet", actor)
    degistir(store, "planlar", [], lambda L: L.append(p))
    olay(store, actor, "plan_hayal", pid, f"skeleton {p['tur']} TL {v['kart']['toplam']['tl']:.0f}")
    ms = round((time.perf_counter() - t0) * 1000)
    ns = (
        adim("plan_create", RESEARCH_FIRST + " Then fill the plan draft.", base_plan_id=pid)
        if p["ajan_istegi"]
        else None
    )
    return zarf({"plan": p, "rapor": rapor(p, v["kart"]), "ms": ms, "agent_will_plan": p["ajan_istegi"]}, next_step=ns)


def cevap(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Answers are decisions: only a person answers; each lands in the decision ledger with its reason."""
    insan_sart(actor, "answer the plan questions")
    pid = metin(req, "plan_id", 3, 40)
    cev = req.get("cevaplar") or {}
    if not isinstance(cev, dict) or not cev:
        raise Hata("MISSING_FIELD", "cevaplar is required.", field="cevaplar")
    kayitlar: list[dict[str, Any]] = []

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        p = _bul(L, pid)
        for q in p.get("sorular") or []:
            c = cev.get(q["id"])
            if c is None:
                continue
            secim = str(c.get("secim") if isinstance(c, dict) else c).strip()[:400]
            neden = str(c.get("neden", "") if isinstance(c, dict) else "").strip()[:400]
            if not secim:
                continue
            q["cevap"], q["cevap_neden"], q["cevap_tarih"] = secim, neden, zaman()
            kayitlar.append(
                {
                    "id": yeni_id("krr", 8),
                    "tarih": zaman(),
                    "plan": pid,
                    "soru": q["soru"],
                    "secenekler": q.get("secenekler", []),
                    "secilen": secim,
                    "neden": neden or q.get("neden", ""),
                    "satir": m("defter_satir", secim=secim, neden=neden or q.get("neden", "")),
                    "kim": actor.get("id"),
                }
            )
        if all(q.get("cevap") for q in p.get("sorular") or []):
            p["durum"] = "hazir"
        p["guncel"] = zaman()
        return {"plan_id": pid, "status": p["durum"], "logged": len(kayitlar)}

    out = degistir(store, "planlar", [], fn)
    degistir(store, "karar_defteri", [], lambda D: D.extend(kayitlar))
    for k in kayitlar:
        olay(store, actor, "karar", pid, k["satir"][:200])
    return zarf({**out, "ledger": [k["satir"] for k in kayitlar]})


def taslak(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """plan_create: from a goal (new plan) or onto a skeleton (base_plan_id). Always a draft version."""
    base = str(req.get("base_plan_id") or "")
    kart = req.get("card") if isinstance(req.get("card"), dict) else None
    if not base:
        goal = metin(req, "goal", 20, 600)
        r = hayal(
            store,
            actor,
            {
                "hayal": goal,
                "tur": {"video": "video", "software": "yazilim"}.get(str(req.get("kind")), None),
                "kaynak": "ajan",
            },
        )
        base = r["data"]["plan"]["id"]
        if not kart:
            return zarf(
                {"plan_id": base, "status": "draft", "version": 1, "approval": "a person approves; you cannot"},
                next_step=adim("item_get", "Read the skeleton, then send the full card with base_plan_id.", id=base),
            )

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        p = _bul(L, base)
        if p.get("durum") == "acildi":
            raise Hata(
                "INVALID_INPUT", "This plan is already approved; open a new plan for changes.", field="base_plan_id"
            )
        onceki = (p.get("surumler") or [{}])[-1].get("kart") or {}
        yeni = dict(onceki)
        if kart:
            for k_, v_ in kart.items():
                locked = p.get("stil_kilit") and k_ in ("style", "characters", "stil", "karakterler")
                if k_ not in ("asamalar", "toplam", "fiyat_tablosu", "onay", "hak_bayraklari") and not locked:
                    yeni[k_] = v_
        if req.get("change_request"):
            yeni.setdefault("degisiklik_istekleri", []).append(str(req["change_request"])[:600])
        if kart and "research" in kart:
            yeni["research"] = p["research"] = research_note(kart["research"])
        if kart and isinstance(kart.get("tools"), dict):  # the agent's capability_search pick per step (item id)
            yeni["asamalar"] = json.loads(json.dumps(yeni.get("asamalar") or []))
            pick_tools(store, yeni, str(p.get("hayal") or ""), kart["tools"])
        v = _surum(p, yeni, "ajan", actor)
        p["ajan_istegi"] = False
        p["guncel"] = zaman()
        return {
            "plan_id": base,
            "status": "draft",
            "version": v["no"],
            "check": v["son_kontrol"],
            "approval": "a person approves; you cannot",
        }

    out = degistir(store, "planlar", [], fn)
    olay(store, actor, "plan_create", base, f"draft v{out['version']}", reason=req.get("reason"))
    return zarf(out, next_step=adim("next_action", "Wait for the person to approve the plan.", context="idle"))


def research_note(r: Any) -> dict[str, Any]:
    """An agent's short "who did this, how" note: the text and at most 5 sources, each title / link / what."""
    r = r if isinstance(r, dict) else {"note": str(r or "")}
    kaynak = [x for x in r.get("sources") or [] if isinstance(x, dict)][:5]
    return {
        "note": str(r.get("note") or "").strip()[:3000],
        "sources": [{f: str(x.get(f) or "").strip()[:300] for f in ("title", "link", "what")} for x in kaynak],
        "date": zaman(),
    }


def ask_questions(store: Any, pid: str, sorular: Any, kaynak: str = "beyin") -> bool:
    """Job-specific questions from the person's assistant (3-5, ready options + their own answer) replace the
    template's while none is answered yet. False when they are unusable or the person already answered."""
    if not isinstance(sorular, list):
        return False
    temiz = []
    for i, q in enumerate(sorular[:5], 1):
        if not isinstance(q, dict) or not str(q.get("soru") or "").strip():
            continue
        sec = [str(x).strip()[:120] for x in q.get("secenekler") or [] if str(x).strip()][:5]
        alan = str(q.get("alan") or "")
        temiz.append(
            {
                "id": f"b{i}",
                "soru": str(q["soru"]).strip()[:300],
                "secenekler": sec,
                "onerilen": 0,
                "neden": str(q.get("neden") or "").strip()[:300],
                "alan": alan if alan in QUESTION_FIELDS else "",
                "cevap": "",
            }
        )
    if len(temiz) < 3:
        return False

    def fn(L: list[dict[str, Any]]) -> bool:
        p = _bul(L, pid)
        p.pop("questions_pending", None), p.pop("sorular_bekliyor", None)  # the old name, stored before Tur 25
        if p.get("durum") != "soru" or any(q.get("cevap") for q in p.get("sorular") or []):
            return False
        p["sorular"], p["sorular_kaynak"], p["guncel"] = temiz, kaynak, zaman()
        return True

    return bool(degistir(store, "planlar", [], fn))


def questions_done(store: Any, pid: str) -> None:
    """The assistant's question round ended without usable questions: the template's stay."""
    old = ("questions_pending", "sorular_bekliyor")  # the old name, stored before Tur 25
    degistir(store, "planlar", [], lambda L: [_bul(L, pid).pop(k, None) for k in old])


def duzelt(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Fix = a new version with the person's note; old versions and notes stay."""
    pid = metin(req, "plan_id", 3, 40)
    n = metin(req, "not", 3, 2000)

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        p = _bul(L, pid)
        onceki = dict((p.get("surumler") or [{}])[-1].get("kart") or {})
        onceki.setdefault("degisiklik_istekleri", []).append(n)
        p.setdefault("notlar", []).append(
            {"tarih": zaman(), "metin": n, "surum": len(p.get("surumler") or []), "islendi": False}
        )
        v = _surum(p, onceki, "duzelt", actor, [n])
        p["ajan_istegi"] = ajan_bagli(store)
        p["guncel"] = zaman()
        return {"plan_id": pid, "version": v["no"], "versions": len(p["surumler"])}

    out = degistir(store, "planlar", [], fn)
    olay(store, actor, "plan_duzelt", pid, n[:120])
    return zarf(out)


def kapsam_karar(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/plan/kapsam. Only a person: writes the first delivery list (liste), takes the cut ("kes": the
    items past the limit wait for the next delivery) or goes on past the limit ("devam"). Each lands in the ledger;
    approval is never blocked by the limit."""
    insan_sart(actor, "decide the first delivery scope")
    pid = metin(req, "plan_id", 3, 40)
    karar, yeni = str(req.get("karar") or ""), req.get("liste")
    if karar not in ("", "kes", "devam") or (not karar and not isinstance(yeni, list)):
        raise Hata("INVALID_INPUT", "Send liste (a list of lines) or karar kes|devam.", field="karar")
    satirlar: list[str] = []

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        p = _bul(L, pid)
        kart = dict((p.get("surumler") or [{}])[-1].get("kart") or {})
        if isinstance(yeni, list):
            ne = [str(x).strip()[:200] for x in yeni if str(x).strip()][:60]
            if not ne:
                raise Hata("MISSING_FIELD", "liste needs at least one line.", field="liste")
            kart["ilk_teslim_kisi"] = [{"id": f"t{i}", "ne": x} for i, x in enumerate(ne, 1)]
            satirlar.append(m("kapsam_defter_liste", n=len(ne)))
        k = kapsam(kart)
        if karar == "kes" and k["fazla"]:
            kart["ilk_teslim_kisi"] = [{"id": x["id"], "ne": x["ne"]} for x in k["liste"][: k["sinir"]]]
            kart["sonraki_teslim"] = [
                *(kart.get("sonraki_teslim") or []),
                *({"id": x["id"], "ne": x["ne"]} for x in k["kes"]),
            ]
            satirlar.append(m("kapsam_defter_kes", liste=", ".join(x["ne"] for x in k["kes"])))
        if karar == "devam":
            kart["kapsam_karar"] = "devam"
            satirlar.append(m("kapsam_defter_devam", n=k["sayi"], sinir=k["sinir"]))
        v = _surum(p, kart, "kapsam", actor)
        p["guncel"] = zaman()
        return {"plan_id": pid, "version": v["no"], "ilk_teslim": v["kart"]["ilk_teslim"]}

    out = degistir(store, "planlar", [], fn)
    kayit = [
        {"id": yeni_id("krr", 8), "tarih": zaman(), "plan": pid, "satir": x, "kim": actor.get("id")} for x in satirlar
    ]
    degistir(store, "karar_defteri", [], lambda D: D.extend(kayit))
    for x in satirlar:
        olay(store, actor, "karar", pid, x[:200])
    return zarf({**out, "ledger": satirlar})


def _groups(kart: dict[str, Any], biz: list[str]) -> list[list[tuple[dict[str, Any], dict[str, Any], str]]]:
    """The cards approval makes: consecutive agent items, at most 2 per card; the person's items, locked items and
    code steps stay alone."""
    duz = [
        (a, k, "ajan" if k["id"] in biz else k["kim"])
        for a in kart.get("asamalar") or []
        for k in a.get("kalemler") or []
    ]
    gruplar: list[list[tuple[dict[str, Any], dict[str, Any], str]]] = []
    for x in duz:
        son = gruplar[-1] if gruplar else None
        if (
            son
            and x[2] == "ajan"
            and son[-1][2] == "ajan"
            and len(son) < 2
            and not x[1].get("kilit")
            and not son[-1][1].get("kilit")
            and not x[1].get("kod")
            and not son[-1][1].get("kod")  # a code step is its own card: one run, one output, one evidence
        ):
            son.append(x)
        else:
            gruplar.append([x])
    return gruplar


def approval_preview(p: dict[str, Any], store: Any = None) -> dict[str, Any]:
    """What "Approve" will do, for the one sentence next to the button: how many cards (work + measure), the card
    the agent starts with (else the first card, the person's) and, with the store, the plan's tools that are not
    connected yet (each with its one-click start, or none: the person starts that one first)."""
    kart = json.loads(json.dumps((p.get("surumler") or [{}])[-1].get("kart") or {}))
    g = _groups(kart, [])
    baslik = [" + ".join(f"{a['ad']}: {k['ne']}" for a, k, _ in x) for x in g]
    first_agent_title = next((b for b, x in zip(baslik, g, strict=True) if x[0][2] == "ajan"), "")
    return {
        "cards": len(g) + len((kart.get("olcu") or {}).get("ne_zaman") or []),
        "first_agent": first_agent_title,
        "first": baslik[0] if baslik else "",
        "tools_missing": [
            {f: x.get(f) for f in ("id", "ad", "tur", "ucret", "calistir", "nasil")}
            for x in (refresh_connected(store, kart) if store is not None else [])
        ],
    }


def _son_tarih(gun: int) -> str:
    return (date.today() + timedelta(days=gun)).isoformat()


def onayla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Only a person approves. Items become cards with acceptance criteria; owner items carry a help box.
    No measure, no approval (V4); the measure cards (48 h, 7 days ...) are made with the others but wait, with no
    due date, until the work is delivered (olcum_baslat: every work card accepted, or the person leaves the
    published link); a window counted from the approval day opened "48 h views" before the video was shot (audit
    Tur 13). The plan report goes into the plan's project, or into a new project made from the plan."""
    insan_sart(actor, "approve a plan")
    pid = metin(req, "plan_id", 3, 40)

    # the job's own care level (T17 section 4.3, third layer): '' = the project's, else the account's
    is_ozen = str(req.get("ozen") or "")
    if is_ozen and ozen_tablo.seviye(is_ozen) != is_ozen:
        raise Hata("INVALID_INPUT", "ozen: hizli | dengeli | en_iyisi.", field="ozen")
    yeni: list[dict[str, Any]] = []
    olcum: list[dict[str, Any]] = []
    P = oku(store, "projeler", [])
    var = {str(x.get("id")) for x in (P.get("projeler", []) if isinstance(P, dict) else P) if isinstance(x, dict)}
    from pano_core.asistan import kisa_ad  # noqa: PLC0415 - asistan imports this module
    from pano_core.kart import new_project_id  # noqa: PLC0415 - a readable folder name (owner, Nosferatu run)

    dream0 = next((str(x.get("hayal") or "") for x in oku(store, "planlar", []) if x.get("id") == pid), "")
    ad0 = kisa_ad(dream0) if dream0.strip() else ""  # a short readable name, never the whole sentence
    ctx: dict[str, Any] = {"yeni_proje": new_project_id(store, ad0), "ad": ad0}

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        yeni.clear()  # degistir runs fn again after a lost race: never twice the cards
        olcum.clear()
        p = _bul(L, pid)
        if p.get("durum") == "acildi":
            raise Hata("INVALID_INPUT", "This plan is already approved.", field="plan_id")
        v = p["surumler"][-1]
        kart = v["kart"]
        olcu = dict(req["olcu"]) if isinstance(req.get("olcu"), dict) else kart.get("olcu")  # the person may set it
        if isinstance(req.get("olcu"), dict):  # the windows are the person's too; empty = the plan's own
            olcu["ne_zaman"] = olcu.get("ne_zaman") or (kart.get("olcu") or {}).get("ne_zaman") or ["48sa", "7g"]
        if not olcu_tamam(olcu):
            raise Hata(
                "INVALID_INPUT",
                "A plan without a 'did it work' measure cannot be approved.",
                field="olcu",
                fix_hint="Send olcu: {ne: what you will look at, ne_zaman: ['48sa', '7g']} (hours 'sa', days 'g').",
            )
        c_ = kart.get("cita")
        if c_ and not c_["pafta"]["tamam"]:  # #455: no plan rests on fewer than the pack's real examples
            raise Hata(
                "INVALID_INPUT",
                cita_motoru.eksik_metni(c_["pafta"]),
                field="cita",
                fix_hint="Add real examples with POST /api/v2/plan/cita {plan_id, ornekler: [...]}.",
                data={"eksik": c_["pafta"]["eksik"], "gercek": c_["pafta"]["gercek"], "tarif": c_["tarif"],
                      "reddedilen": c_["pafta"]["reddedilen"]},
            )  # fmt: skip
        kart["olcu"] = olcu = {
            "ne": str(olcu["ne"]).strip()[:300],
            "ne_zaman": list(dict.fromkeys(olcu["ne_zaman"]))[:4],
            "kaynak": "api" if olcu.get("kaynak") == "api" else "beyan",
        }
        proje = str(p.get("proje") or "")
        proje = proje if proje in var else ctx["yeni_proje"]
        risk = {}
        for r in kart.get("on_olum") or []:
            risk.setdefault(r.get("kalem"), []).append(m("onlem", risk=r["risk"], onlem=r["onlem"]))
        biz = req.get("biz_uretelim") or []  # items the person moved to "we make it (with your own key)"
        gruplar = _groups(kart, biz)
        kilit_kart: dict[str, str] = {}
        for gun, g in enumerate(gruplar, 1):
            kim = g[0][2]
            items = [k for _, k, _ in g]
            ids = [k["id"] for k in items]
            tl = [k["tahmin"] for k in items if k.get("tahmin")]
            tahmin = dict(tl[0]) if tl else {}
            if len(tl) > 1:
                tahmin["tl"] = round(sum(t["tl"] for t in tl), 2)
                tahmin["aralik"] = [
                    round(sum(t["aralik"][0] for t in tl), 2),
                    round(sum(t["aralik"][1] for t in tl), 2),
                ]
                tahmin["istemci_jeton"] = sum(int(t.get("istemci_jeton", 0)) for t in tl)
                tahmin["guven"] = "dusuk" if any(t["guven"] == "dusuk" for t in tl) else tahmin.get("guven")
            c = yeni_kart(
                " + ".join(f"{a['ad']}: {k['ne']}" for a, k, _ in g),
                kim,
                [k["olcut"] for k in items if str(k.get("olcut", "")).strip()],
                plan_id=pid,
                proje=proje,
                son_tarih=_son_tarih(gun),
                rehber=items[0].get("rehber") if kim == "sahip" else None,
                rol=items[0].get("rol", ""),
                tahmin=tahmin,
                onlemler=[r for i in ids for r in risk.get(i, [])],
                kilit=items[0].get("kilit", ""),
                kalem="+".join(ids),
                yol="biz_uretelim" if any(i in biz for i in ids) else items[0].get("yol", ""),
            )
            if any(i in biz for i in ids):
                c["anahtar_gerekli"] = True
            c["asama"] = g[0][0].get("asama", "")
            if is_ozen:
                c["ozen"] = is_ozen
            if items[0].get("kod") and items[0]["id"] not in biz:
                c["kod_adim"] = {"paket": p.get("paket"), "adim": items[0]["id"], "kosucu": items[0]["kod"]}
            bk = items[0].get("bitti_kaniti")
            if len(items) == 1 and isinstance(bk, dict):  # d5: the desk's run and an agent's delivery, one pattern
                c["bitti_kaniti"] = dict(bk)
                if bk.get("icerik"):
                    c["kanit_kalibi"] = {o["id"]: str(bk["icerik"]) for o in c["olcutler"]}
            satir = dict(items[0].get("satirlar") or _satirlar(dict(items[0]), []))
            satir["tl"] = m("satir_tl", tl=f"{float(tahmin.get('tl', 0)):.0f}", arac=tahmin.get("arac", ""))
            if c.get("kod_adim"):  # T16: the desk runs it; no agent is picked for it
                satir.update(kim=m("satir_kim_kod"), nasil=m("satir_nasil_kod"))
            c["satirlar"] = satir  # V3: who / how / TL under every card
            c["model_gerekmez"] = all(k.get("model") == "gerekmez" for k in items)
            c["kapilar"] = [g_ for k in items for g_ in k.get("kapilar") or []]
            c["yetenekler"] = [y for k in items for y in k.get("yetenekler") or []]
            ar = [x for k in items for x in k.get("araclar") or []]
            if ar:  # the step's chosen tools travel to the card (dispatch names them in the agent's prompt)
                c["araclar"] = ar
            hz = [h for k in items for h in k.get("hazir") or []]
            if hz:
                c["hazir"] = hz
            ky = next((k["kiyas"] for k in items if k.get("kiyas")), None)
            if ky:  # U3: the paid finish route stays shut until the person approves the draft (uretim.baslat)
                c["kiyas"] = ky
                c["taslak_kapisi"] = {"durum": "bekliyor"}
            if any(k.get("cikti_turu") for k in items):  # step -> kind, for the run log row the card writes
                c["cikti_turu"] = {k["id"]: k["cikti_turu"] for k in items if k.get("cikti_turu")}
            if kim == "ajan" and not c.get("kod_adim"):  # who does it: role -> agent, model (defter #254)
                from pano_core import ajanlar

                try:
                    pick = ajanlar.kim_yapar(store, is_turu=f"plan:{p.get('tur')}", metin=c["baslik"], ref=c["id"])
                    c["kim_yapar"] = {
                        "rol": pick["role"],
                        "ajan": pick["agent"],
                        "model": None if c["model_gerekmez"] else pick.get("model"),  # #450: code only
                        "satir": pick["line_tr"],
                        "kat": pick["layer"],
                    }
                except Hata:
                    c["kim_yapar"] = None  # no agent set up yet: the card waits for one
            for i in ids:
                kilit_kart[i] = c["id"]
            yeni.append(c)
        # frame lock: the locked production card opens when the person accepts the frame card (K03 in video)
        if p.get("tur") == "video":
            for c in yeni:
                if c["durum"] == "kilitli":
                    c["kilit_acan"] = kilit_kart.get("K03")
        for z in olcu["ne_zaman"]:  # V4: one measure card per time, the person's (a number or an answer)
            c = yeni_kart(
                m("olcum_baslik", zaman=_zaman(z), ne=olcu["ne"]),
                "sahip",
                [m("olcum_olcut", zaman=_zaman(z), ne=olcu["ne"])],
                plan_id=pid,
                proje=proje,
                rehber={"nasil": [m("olcum_1"), m("olcum_2")], "cikti": m("olcum_cikti"), "yer": m("rehber_yer")},
                kilit=m("olcum_bekliyor"),
                kalem="olcum-" + z,
            )  # no due date: the window starts at delivery (olcum_baslat)
            c["olcum"] = {
                "ne": olcu["ne"],
                "ne_zaman": z,
                "zaman_ad": _zaman(z),
                "kaynak": olcu["kaynak"],
                "baslangic": None,
            }
            if is_ozen:  # the job's care covers its "did it work?" card too
                c["ozen"] = is_ozen
            olcum.append(c)
        p["durum"] = "acildi"
        p["onay"] = {"kim": actor.get("id"), "tarih": zaman(), "surum": v["no"]}
        p["kartlar"] = [c["id"] for c in yeni]
        p["olcum_kartlari"] = [c["id"] for c in olcum]
        p["proje"] = proje
        ctx.update(proje=proje, baslik=p.get("baslik", ""), hayal=p.get("hayal", ""), olcu=olcu, paket=p.get("paket"))
        ctx["rapor"] = {"plan_id": pid, "tarih": zaman(), "surum": v["no"], "metin": rapor(p, kart)}
        return {"plan_id": pid, "status": "acildi", "version": v["no"], "project_id": proje}

    out = degistir(store, "planlar", [], fn)
    # owner 29 Oct: a project the plan opens gets its own folder in Documents/Ellipix/<name>, so the row comes first
    evi = getattr(store, "proje_evi", None)
    ctx["klasor"] = evi(str(ctx.get("ad") or ctx["baslik"])[:90]) if callable(evi) else ""
    degistir(store, "projeler", [], lambda P: _proje_raporu(P, ctx))
    # owner 28 Oct: the first thing after the yes is the project folder with the plan inside it, then the cards
    klasor = _plan_folder(store, pid, ctx["proje"], "en" if req.get("dil") == "en" else "tr")
    degistir(store, "kartlar", [], lambda K: K.extend([*yeni, *olcum]))
    bible = ((paket_kaynagi().get(str(ctx.get("paket"))) or {}).get("yonetmen") or {}).get("bible")
    if isinstance(bible, dict):  # Tur 15 U4: the pack's bible becomes the project's root record, once
        from pano_core import kok_harita  # noqa: PLC0415 - kok_harita imports the card core

        kok_harita.bible_tohumla(store, ctx["proje"], bible, actor, ctx["baslik"])
    olay(store, actor, "plan_onay", pid, f"{len(yeni)} cards, {len(olcum)} measure cards")
    kartlar = [
        {
            "id": c["id"],
            "baslik": c["baslik"],
            "kim": "sen" if c["kim"] == "sahip" else "ajan",
            "ne_kadar": m(
                "ne_kadar",
                tl=f"{(c.get('tahmin') or {}).get('tl', 0):.0f}",
                etiket=c["tahmin"].get("fiyat_etiketi", ""),
            )
            if c.get("tahmin")
            else "",
            "bitti_olcutu": [o["metin"] for o in c["olcutler"]],
            "durum": c["durum"],
            "son_tarih": c["son_tarih"],
        }
        for c in yeni
    ]
    return zarf(
        {
            **out,
            "cards": kartlar,
            "owner_items": sum(c["kim"] == "sahip" for c in yeni),
            "agent_items": sum(c["kim"] == "ajan" for c in yeni),
            "measure_cards": [
                {
                    "id": c["id"],
                    "baslik": c["baslik"],
                    "son_tarih": c["son_tarih"] or None,
                    "bekliyor": m("olcum_bekliyor"),
                }
                for c in olcum
            ],  # fmt: skip
            "rapor": ctx["rapor"]["metin"],
            "folder": klasor,
        }
    )


def _plan_folder(store: Any, pid: str, proje: str, lang: str) -> dict[str, Any] | None:
    """Open the project's folder and write the plan into its plan/ (PLAN.md, the sheet, the conversation); the
    plan remembers where. None when the workspace has no folders (the in-memory store)."""
    from pano_core import plan_sheet  # noqa: PLC0415

    kok = kosu.proje_klasoru(store, proje)
    if kok is None:
        return None
    kok.mkdir(parents=True, exist_ok=True)
    p = _bul(oku(store, "planlar", []), pid)
    out = {"key": kok.name, "path": str(kok), "files": plan_sheet.write(kok, p, lang)}
    degistir(store, "planlar", [], lambda L: _bul(L, pid).update(klasor=out))
    return out


def olcum_baslat(L: list[dict[str, Any]], plan_id: str, neden: str) -> list[str]:
    """Start a plan's waiting measure windows from today (the delivery day): each gets its due date and opens.
    Runs inside a kartlar write; a window already started keeps its day. Returns the started card ids."""
    acilan = []
    for c in L:
        o = c.get("olcum")
        if c.get("plan_id") != plan_id or not isinstance(o, dict) or o.get("baslangic") or "baslangic" not in o:
            continue  # cards from before this rule carry no "baslangic" key: their dates stay as they were
        o.update(baslangic=date.today().isoformat(), neden=neden)
        c["son_tarih"] = _son_tarih(_gun(str(o["ne_zaman"])))
        if c.get("durum") == "kilitli":
            c["durum"], c["kilit"] = "hazir", ""
        acilan.append(str(c["id"]))
    return acilan


def teslim_oldu_mu(L: list[dict[str, Any]], plan_id: str) -> bool:
    """The plan's work is delivered: every work card (not a measure card) is accepted by the person."""
    is_ = [c for c in L if c.get("plan_id") == plan_id and not c.get("olcum") and c.get("durum") != "arsiv"]
    return bool(is_) and all(c.get("durum") == "bitti" for c in is_)


def yayin(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/plan/yayin {plan_id, link}: the person leaves the published link; the measure windows start."""
    insan_sart(actor, "leave the published link")
    pid = metin(req, "plan_id", 3, 40)
    link = metin(req, "link", 8, 600).strip()
    if not re.match(r"^https?://\S+$", link):
        raise Hata("INVALID_INPUT", "link must be the published page's http(s) address.", field="link")
    planlar = oku(store, "planlar", [])
    if _bul(planlar, pid).get("durum") != "acildi":
        raise Hata("INVALID_INPUT", "Approve the plan first; measures start after delivery.", field="plan_id")
    degistir(store, "planlar", [], lambda L: _bul(L, pid).update(yayin={"link": link, "tarih": zaman()}))
    acilan = degistir(store, "kartlar", [], lambda K: olcum_baslat(K, pid, "yayin"))
    olay(store, actor, "plan_yayin", pid, f"{len(acilan)} measure window(s) started")
    return zarf({"plan_id": pid, "started": acilan})


def _proje_raporu(P: Any, ctx: dict[str, Any]) -> None:
    """V2: the approved plan's report lives in its project; a plan that named no project gets one of its own."""
    rows = P.setdefault("projeler", []) if isinstance(P, dict) else P
    hedef = next((x for x in rows if isinstance(x, dict) and x.get("id") == ctx["proje"]), None)
    if hedef is None:
        hedef = {
            "id": ctx["proje"],
            "ad": str(ctx.get("ad") or ctx["baslik"])[:90],
            "amac": str(ctx["hayal"])[:300],
            "his": "",
            "durum": "fikir",
            "asama": 1,
            "baslangic": zaman()[:10],
            "olcut": "",
            "raporlar": [],
            "depo": [],
            "notlar": [],
            "adimlar": [],
            "kaynak": "plan:" + ctx["rapor"]["plan_id"],
            "sonuc": "",
            "sonuc_notu": "",
            "sonuc_tarih": "",
        }
        if ctx.get("klasor"):
            hedef["klasor"] = ctx["klasor"]
        rows.append(hedef)
    hedef.setdefault("plan_raporlari", []).append(ctx["rapor"])
    if not hedef.get("olcut"):
        hedef["olcut"] = ctx["olcu"]["ne"]


def kare_kilidi_ac(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The person approves the first frame: locked production cards of that plan open."""
    insan_sart(actor, "approve the first frame")
    wid = metin(req, "work_id", 3, 40)

    def fn(K: list[dict[str, Any]]) -> list[str]:
        acilan = []
        for c in K:
            if c.get("durum") == "kilitli" and c.get("kilit_acan") == wid:
                c["durum"], c["kilit"] = "hazir", ""
                acilan.append(c["id"])
        return acilan

    acilan = degistir(store, "kartlar", [], fn)
    olay(store, actor, "kare_onay", wid, f"{len(acilan)} card(s) unlocked")
    return zarf({"unlocked": acilan})


def onizleme_onay(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/plan/onizleme-onay {work_id, deneme?}: the person liked the cheap draft; the card's paid finish
    route opens (uretim.baslat checks taslak_kapisi) and the card says what the draft saved (fiyat.korunan, with
    ``deneme`` tries, default fiyat.VARSAYILAN_DENEME). Only a person: approving is never an agent's."""
    insan_sart(actor, "approve the draft")
    wid = metin(req, "work_id", 3, 40)
    try:
        deneme = int(req.get("deneme") or fiyat.VARSAYILAN_DENEME)
    except (TypeError, ValueError):
        raise Hata("INVALID_INPUT", "deneme must be a whole number of tries.", field="deneme") from None
    if not 1 <= deneme <= 100:
        raise Hata("INVALID_INPUT", "deneme must be between 1 and 100.", field="deneme")

    def fn(K: list[dict[str, Any]]) -> dict[str, Any]:
        c = next((x for x in K if x.get("id") == wid), None)
        if c is None:
            raise Hata("NOT_FOUND", f"No work item {wid}.", field="work_id")
        if not c.get("taslak_kapisi"):
            raise Hata("INVALID_INPUT", "This card has no draft step.", field="work_id")
        if c.get("durum") == "kilitli":
            raise Hata("SCOPE_LOCKED", "Approve the first frame first; the draft comes after it.", field="work_id")
        kor = fiyat.korunan(c.get("kiyas") or {}, deneme)
        c["taslak_kapisi"] = {"durum": "onaylandi", "kim": actor.get("id"), "tarih": zaman(), "korunan": kor}
        return {"work_id": wid, "draft": "onaylandi", "korunan": kor}

    out = degistir(store, "kartlar", [], fn)
    olay(store, actor, "taslak_onay", wid, out["korunan"]["satir"])
    return zarf(out)


def stil_kilitle(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """V-3.5: the person locks the style and character sheet; later agent drafts cannot change them."""
    insan_sart(actor, "lock the style and character sheet")
    pid = metin(req, "plan_id", 3, 40)
    kilit = bool(req.get("kilit", True))
    degistir(store, "planlar", [], lambda L: _bul(L, pid).update(stil_kilit=kilit, guncel=zaman()))
    olay(store, actor, "stil_kilit", pid, "locked" if kilit else "unlocked")
    return zarf({"plan_id": pid, "style_locked": kilit})


def cita_ekle(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/plan/cita {plan_id, ornekler}: examples from the radar collector or from the person's recipe card.
    A new version: the board is scored again and every item's how line re-ranks tools by the board's evidence.
    Adding evidence is not approving, so an agent may send it too."""
    pid = metin(req, "plan_id", 3, 40)
    gelen = req.get("ornekler")
    if not isinstance(gelen, list) or not gelen or len(gelen) > 200:
        raise Hata("MISSING_FIELD", "ornekler must be a list of 1-200 examples.", field="ornekler")
    ekleyen = "kisi" if insan(actor) else "ajan"
    # who added it comes from the desk's own actor, never from the request body (Tur 14 audit)
    gelen = [dict(o, ekleyen=ekleyen) if isinstance(o, dict) else o for o in gelen]
    gunluk, harita = kosu.ogrenme_gunlugu(store), _kartlar(store)  # run log and the person's own cards, as at plan time
    paketler = paket_kaynagi()  # the folder's packs or the server's skeleton: a shipped desk has no pack folder

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        p = _bul(L, pid)
        if p.get("durum") == "acildi":
            raise Hata("INVALID_INPUT", "This plan is already approved.", field="plan_id")
        kart = json.loads(json.dumps((p.get("surumler") or [{}])[-1].get("kart") or {}))
        if not kart.get("cita"):
            raise Hata("INVALID_INPUT", "This plan's pack has no quality bar board.", field="plan_id")
        c_ = cita_ozeti(kart["cita"]["blok"], [*kart["cita"]["ornekler"], *gelen])
        kart["cita"] = c_
        kanit = cita_motoru.kanit_agirligi(c_["pafta"])
        pk = paketler.get(str(p.get("paket")))
        for a in kart.get("asamalar") or []:
            for k in a.get("kalemler") or []:
                sk_ = list((pk or {}).get("sektorler") or [])
                _satirlar(k, sk_, a.get("asama", ""), kanit, gunluk, harita, str(p.get("proje") or ""))
        v = _surum(p, kart, "cita", actor)
        p["guncel"] = zaman()
        pf = c_["pafta"]
        return {
            "plan_id": pid,
            "version": v["no"],
            "gercek": pf["gercek"],
            "en_az": pf["en_az"],
            "eksik": pf["eksik"],
            "tamam": pf["tamam"],
            "reddedilen": pf["reddedilen"],
            "satir": m("cita_eklendi", n=len(gelen), gercek=pf["gercek"]),
        }

    out = degistir(store, "planlar", [], fn)
    olay(store, actor, "plan_cita", pid, f"board {out['gercek']}/{out['en_az']}")
    return zarf(out)


def plan_getir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    p = _bul(oku(store, "planlar", []), metin(req, "plan_id", 3, 40))
    return zarf({**p, "rapor": rapor(p, (p.get("surumler") or [{}])[-1].get("kart") or {})})


def sheet(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/plan/sheet?plan_id=&version=&lang=: the plan sheet page (one version, 0 = the latest) and what
    approval will do."""
    from pano_core import plan_sheet  # noqa: PLC0415

    p = _bul(oku(store, "planlar", []), metin(req, "plan_id", 3, 40))
    try:
        no = int(req.get("version") or 0)
    except (TypeError, ValueError):
        raise Hata("INVALID_INPUT", "version must be a whole number.", field="version") from None
    lang = "en" if req.get("lang") == "en" else "tr"
    p = json.loads(json.dumps(p))  # the connected marks are read now, on a copy
    for v in p.get("surumler") or []:
        refresh_connected(store, v.get("kart") or {})
    d = plan_sheet.data(p, no)
    return zarf(
        {
            "plan_id": p["id"],
            "version": d["version"],
            "versions": d["versions"],
            "steps": len(d["steps"]),
            "html": plan_sheet.html_page(d, lang),
            "approve": approval_preview(p, store),
        }
    )


def eski_islem(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Pano's POST /api/v2/plan {islem: ...} kept for the existing screen code."""
    isl = req.get("islem")
    r = dict(req)
    r.setdefault("plan_id", req.get("id"))
    if isl == "yeni":
        return hayal(store, actor, r)
    if isl == "cevap":
        return cevap(store, actor, r)
    if isl == "duzelt":
        return duzelt(store, actor, r)
    if isl == "isac":
        return onayla(store, actor, r)
    if isl == "arsiv":
        insan_sart(actor, "archive a plan")
        degistir(store, "planlar", [], lambda L: _bul(L, r["plan_id"]).update(durum="arsiv", guncel=zaman()))
        return zarf({"plan_id": r["plan_id"], "status": "arsiv"})
    if isl == "malzeme":
        insan_sart(actor, "mark an owner item")

        def fn(L: list[dict[str, Any]]) -> None:
            p = _bul(L, r["plan_id"])
            if r.get("durum") not in ("yapildi", "bekliyor", "atla"):
                raise Hata("INVALID_INPUT", "durum must be yapildi, bekliyor or atla.", field="durum")
            p.setdefault("malzeme_durum", {})[str(r.get("mid"))] = {"durum": r["durum"], "tarih": zaman()}

        degistir(store, "planlar", [], fn)
        return zarf({"plan_id": r["plan_id"]})
    raise Hata("INVALID_INPUT", "islem must be yeni, cevap, duzelt, isac, arsiv or malzeme.", field="islem")


ROUTES = {
    ("POST", "/api/v2/plan/hayal"): hayal,
    ("POST", "/api/v2/plan/cevap"): cevap,
    ("POST", "/api/v2/plan/taslak"): taslak,
    ("POST", "/api/v2/plan/duzelt"): duzelt,
    ("POST", "/api/v2/plan/onayla"): onayla,
    ("POST", "/api/v2/plan/kapsam"): kapsam_karar,
    ("POST", "/api/v2/plan/kare-onay"): kare_kilidi_ac,
    ("POST", "/api/v2/plan/onizleme-onay"): onizleme_onay,
    ("GET", "/api/v2/plan/getir"): plan_getir,
    ("GET", "/api/v2/plan/sheet"): sheet,
    ("POST", "/api/v2/plan/stil-kilit"): stil_kilitle,
    ("POST", "/api/v2/plan/cita"): cita_ekle,
    ("POST", "/api/v2/plan/yayin"): yayin,
    ("POST", "/api/v2/plan"): eski_islem,
}

__all__ = ["ROUTES", "insan", "iskelet", "son_kontrol", "tur_bul"]
