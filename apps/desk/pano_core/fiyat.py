"""Cost estimates from the dated price table (veri_tohum/fiyat_tablosu.json), without a model.

Every estimate carries the table date and a confidence label; a low-confidence row is shown as a +-30% range.
Money is integer kurus inside and rounded TL on screen. budget_estimate (MCP) reads plans and cards from here.

U3 cheap draft, paid finish: ``kiyas`` prices a draft route and a finish route side by side (a route with no table row
says "estimate, low confidence" and carries no number); ``korunan`` is what the draft saved, by code: the same number
of tries made straight on the finish route minus the draft tries plus one finish.
"""

from __future__ import annotations

import json
import os
import re
from datetime import date
from functools import lru_cache
from typing import Any

from pano_core.kart import Hata, m, oku, zarf

TOHUM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "veri_tohum", "fiyat_tablosu.json")
LOW_BAND = 0.30
MID_BAND = 0.15


@lru_cache(maxsize=1)
def tablo() -> dict[str, Any]:
    with open(TOHUM, encoding="utf-8") as f:
        return json.load(f)


def satir(fid: str) -> dict[str, Any]:
    for r in tablo()["kalemler"]:
        if r["id"] == fid:
            return r
    raise KeyError(fid)


def tahmin(fid: str, miktar: float) -> dict[str, Any]:
    """One item's estimate: TL (rounded), range, table date, confidence and source."""
    t = tablo()
    r = satir(fid)
    kurus = round(float(r["usd"]) * float(t["kur"]["USD_TRY"]) * float(miktar) * 100)
    band = LOW_BAND if r["guven"] == "dusuk" else MID_BAND
    tl = kurus / 100
    return {
        "tl": round(tl, 2),
        "aralik": [round(tl * (1 - band), 2), round(tl * (1 + band), 2)],
        "guven": r["guven"],
        "etiket": m("guven_dusuk") if r["guven"] == "dusuk" else m("guven_orta"),
        "fiyat_tarihi": t["tarih"],
        "fiyat_etiketi": t["etiket_tr"],
        "arac": r["arac"],
        "birim": r["birim"],
        "miktar": miktar,
        "kaynak": r["kaynak"],
        "fiyat_id": fid,
    }


def _model_adi(model: str) -> str:
    """One spelling for ids: "anthropic/claude-sonnet-4.5" (OpenRouter) and "claude-sonnet-4-5" are the same model."""
    return model.lower().rsplit("/", 1)[-1].replace(".", "-")


TARIHLI = re.compile(r"-(\d{8}|\d{4}-\d{2}-\d{2})$")  # a dated snapshot of the same model: claude-...-20250929


def model_fiyati(model: str, bugun: str | None = None) -> dict[str, float] | None:
    """USD per 1M tokens {girdi, cikti} for a model id from the table's ``modeller`` rows, or None (price unknown).
    The id must be a row's model or that model plus a date; "gpt-5" never prices "gpt-5.7" or "gpt-5-codex". A row's
    ``sonra`` (a price change the official page announces) applies from its date on."""
    ad = _model_adi(model)
    satirlar = {_model_adi(r["model"]): r for r in tablo().get("modeller", [])}
    r = satirlar.get(ad) or satirlar.get(TARIHLI.sub("", ad))
    if not r or r.get("bilinmiyor"):
        return None
    s = r.get("sonra")
    if s and (bugun or date.today().isoformat()) >= s["tarih"]:
        r = s
    return {"girdi": float(r["girdi_usd_1m"]), "cikti": float(r["cikti_usd_1m"])}


VARSAYILAN_DENEME = 4  # tries when the person does not say: "15 s Seedance, 4 tries, 6 $" (USTUN-CIKTI 26 Eki, 6)
DENEME_SN = 5  # a capability card's compare line prices one try of one 5-second shot


def yol_tahmini(yol: dict[str, Any] | None, miktar: float) -> dict[str, Any]:
    """One route of a tool (onizleme_yolu / bitis_yolu): its estimate, or tl None when the table has no row."""
    yol = yol or {}
    fid, ad = yol.get("fiyat"), str(yol.get("ad") or "")
    try:
        t = tahmin(str(fid), miktar) if fid else None
    except KeyError:
        t = None
    if t is None:
        return {"ad": ad, "fiyat_id": fid, "tl": None, "guven": "dusuk", "etiket": m("tahmin_yok")}
    return {"ad": ad or t["arac"], "fiyat_id": fid, "tl": t["tl"], "aralik": t["aralik"], "guven": t["guven"],
            "etiket": t["etiket"]}  # fmt: skip


def _tl_metni(y: dict[str, Any]) -> str:
    if y["tl"] is None:
        return m("kiyas_tl_yok", ad=y["ad"])
    return m("kiyas_tl", tl=f"{y['tl']:.0f}", ad=y["ad"])


def kiyas(onizleme: dict[str, Any] | None, bitis: dict[str, Any] | None, miktar: float) -> dict[str, Any]:
    """Draft and finish side by side for the same amount (seconds of video)."""
    o, b = yol_tahmini(onizleme, miktar), yol_tahmini(bitis, miktar)
    return {
        "onizleme": o,
        "bitis": b,
        "miktar": miktar,
        "birim": "saniye",
        "fiyat_tarihi": tablo()["tarih"],
        "satir": m("kiyas_satir", taslak=_tl_metni(o), bitis=_tl_metni(b), miktar=f"{miktar:g}", birim="sn"),
    }


def _tl(kurus: int) -> str:
    return f"{kurus / 100:.0f}"


def korunan(k: dict[str, Any], deneme: int = VARSAYILAN_DENEME) -> dict[str, Any]:
    """What the draft route saved: n tries straight on the finish route (n x finish) against n draft tries plus one
    finish (n x draft + finish), never below 0. No model; the assumption is written out with the numbers."""
    n = max(1, int(deneme))
    t, b = (k.get("onizleme") or {}).get("tl"), (k.get("bitis") or {}).get("tl")
    if t is None or b is None:
        return {"tl": None, "deneme": n, "varsayim": "", "satir": m("korunan_yok")}
    tk, bk = round(float(t) * 100), round(float(b) * 100)
    dogrudan, taslakla = n * bk, n * tk + bk
    kor = max(0, dogrudan - taslakla)
    return {
        "tl": kor / 100,
        "deneme": n,
        "dogrudan_tl": dogrudan / 100,
        "taslakla_tl": taslakla / 100,
        "varsayim": m("korunan_varsayim", n=n, b=_tl(bk), d=_tl(dogrudan), t=_tl(tk), y=_tl(taslakla), k=_tl(kor)),
        "satir": m("korunan_satir", tl=_tl(kor)),
    }


def toplam(kalemler: list[dict[str, Any]]) -> dict[str, Any]:
    tl = sum(float((k.get("tahmin") or {}).get("tl", 0)) for k in kalemler)
    lo = sum(float((k.get("tahmin") or {}).get("aralik", [0, 0])[0]) for k in kalemler)
    hi = sum(float((k.get("tahmin") or {}).get("aralik", [0, 0])[1]) for k in kalemler)
    dusuk = any((k.get("tahmin") or {}).get("guven") == "dusuk" for k in kalemler)
    return {
        "tl": round(tl, 2),
        "aralik": [round(lo, 2), round(hi, 2)],
        "dusuk_guven": dusuk,
        "fiyat_tarihi": tablo()["tarih"],
        "fiyat_etiketi": tablo()["etiket_tr"],
    }


def butce_tahmini(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """budget_estimate: no target -> what is left today; pln_/wrk_ -> estimate (and actual when done)."""
    target = str(req.get("target") or "")
    b = oku(store, "butce", {"gunluk_tavan": 0, "harcanan_bugun": 0})
    if not target:
        return zarf(
            {
                "credits_left": max(0, b.get("gunluk_tavan", 0) - b.get("harcanan_bugun", 0)),
                "day_cap": b.get("gunluk_tavan", 0),
                "spent_today": b.get("harcanan_bugun", 0),
                "own_agent_note": "Your own agent's steps cost 0 credits; they use your own quota.",
            }
        )
    if target.startswith("pln_"):
        for p in oku(store, "planlar", []):
            if p.get("id") == target:
                kart = (p.get("surumler") or [{}])[-1].get("kart") or {}
                kal = [k for a in kart.get("asamalar", []) for k in a.get("kalemler", [])]
                top = toplam(kal)
                tokens = sum(int((k.get("tahmin") or {}).get("istemci_jeton", 0)) for k in kal)
                return zarf(
                    {
                        "tl": top["tl"],
                        "range": top["aralik"],
                        "low_confidence": top["dusuk_guven"],
                        "price_date": top["fiyat_tarihi"],
                        "client_tokens": tokens,
                        "credits": 0,
                    }
                )
    if target.startswith("wrk_"):
        for k in oku(store, "kartlar", []):
            if k.get("id") == target:
                t = k.get("tahmin") or {}
                d: dict[str, Any] = {
                    "tl": t.get("tl", 0),
                    "range": t.get("aralik"),
                    "price_date": t.get("fiyat_tarihi"),
                    "client_tokens": t.get("istemci_jeton", 0),
                    "credits": 0,
                }
                if k.get("durum") == "bitti":
                    u = k.get("kullanim", [])
                    d["actual"] = {
                        "client_tokens": sum(int(x.get("tokens_in", 0)) + int(x.get("tokens_out", 0)) for x in u),
                        "turns": sum(int(x.get("turns", 0)) for x in u),
                        "retries": sum(k.get("deneme", {}).values()),
                        "handoffs": len(k.get("devirler", [])),
                        "source": "client_report",
                    }
                return zarf(d)
    raise Hata("NOT_FOUND", f"No plan or work item {target}.", field="target")


ROUTES = {("GET", "/api/v2/butce"): butce_tahmini}
