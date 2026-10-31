"""Run log (kosu gunlugu, pillar 2) in the Store: every use of a capability card on a plan step, how it ended, what it
cost (TL) and how long it took. Shape and learning live in rota_shared.kosu; this module stores and serves them.

    POST /api/v2/kosu             record one run (a person or an agent)   {proje, plan?, adim, kart, yol, sonuc, ...}
    GET  /api/v2/kosu             ?proje=  the project's runs (newest last, at most 200), what each card learned and
                                  the per-tool summary of the project ("how are the tools doing")
    GET  /api/v2/kosu/birlestir   ?plan_id=  the merge gate for one plan, from its runs (pano_core.birlestirme),
                                  checking the files in the project's own folder when the workspace has one

The card flow writes runs by itself (karttan): a card accepted -> tamam, stuck -> basarisiz, its tool changed ->
degisti for the old tool. The tool is the card's chosen one (yetenek_secilen) or the first the picker offered.
No personal data: ids and numbers only (rota_shared.kosu.temiz drops everything else); the record does not say who.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Any

from rota_shared import kosu as kosu_bicimi
from rota_shared import yetenek

from pano_core import birlestirme
from pano_core.kart import Hata, degistir, insan, m, oku, olay, simdi, yeni_id, zaman, zarf

KAYIT = "kosu_gunlugu"
GOSTER = 200


def gunluk(store: Any) -> list[dict[str, Any]]:
    data = oku(store, KAYIT, [])
    return [r for r in data if isinstance(r, dict)] if isinstance(data, list) else []


def ogrenme_gunlugu(store: Any) -> list[dict[str, Any]]:
    """The log for learning: every row marked proje_var (does its project exist in this workspace), so only real
    projects can promote a card (rota_shared.kosu.basari_projeleri). Copies; the stored rows are not changed."""
    return _gunluk_oku(lambda n, e: oku(store, n, e))


def _gunluk_oku(read: Any) -> list[dict[str, Any]]:
    P = read("projeler", [])
    rows = P.get("projeler", []) if isinstance(P, dict) else P
    var = {str(x.get("id")).lower() for x in rows if isinstance(x, dict)} if isinstance(rows, list) else set()
    data = read(KAYIT, [])
    log = [r for r in data if isinstance(r, dict)] if isinstance(data, list) else []
    return [{**r, "proje_var": str(r.get("proje")) in var} for r in log]


def ogrenme_oku(read: Any, proje: str | None = None) -> dict[str, dict[str, Any]]:
    """ogrenme for a caller that holds only a read function (the catalog's routes)."""
    return kosu_bicimi.ogren(_gunluk_oku(read), simdi(), proje)


def ogrenme(store: Any, proje: str | None = None) -> dict[str, dict[str, Any]]:
    """What the log taught, per card: the whole workspace, or one project's view (its own runs plus the cards that
    worked in TERFI projects, rota_shared.kosu.ogren, E3)."""
    return kosu_bicimi.ogren(ogrenme_gunlugu(store), simdi(), proje)


def _kb(bayt: int) -> str:
    return f"{max(0.1, bayt / 1024):.1f}".replace(".", ",")  # the seed texts are Turkish: decimal comma


def neden_satiri(kart: dict[str, Any], n: dict[str, Any]) -> str:
    """'Why this tool' in plain words: the card's own evidence, its record with us (this project's or every
    project's) and how much the agent reads before using it (U5)."""
    kanit = m("neden_kanit", kanit=n["kanit"]) if n.get("kanit") else m("neden_kanit_yok")
    k = n.get("kullanim")
    kullanim = m("neden_yeni")
    if k:
        kullanim = m("neden_kullanim", n=k["n"], basarili=k["basarili"], yuzde=k["yuzde"])
        if k.get("kapsam") == "proje":
            kullanim += m("neden_kapsam_proje")
        elif int(k.get("projeler") or 0) >= kosu_bicimi.TERFI:
            kullanim += m("neden_kapsam_genel", projeler=k["projeler"])
    b = n.get("baglam")
    baglam = ""
    if b:
        kb = _kb(b["bayt"])
        baglam = m("neden_baglam_arac", kb=kb, arac=b["arac"]) if "arac" in b else m("neden_baglam", kb=kb)
        if "govde" in b:  # a skill: the body is read only when it is used
            baglam += m("neden_baglam_govde", govde=_kb(b["govde"]))
    ad = str(kart.get("ad", "")).split(" (")[0][:40]
    return m("neden_satir", ad=ad, kanit=kanit, kullanim=kullanim, baglam=baglam)


def _ekle(store: Any, actor: dict[str, Any], kayitlar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    # who wrote the row comes from the desk's own actor, never the request (Tur 14 audit): the merge gate and the
    # learning treat an agent's self-report apart from the person's acceptance
    yazan = "kisi" if insan(actor) else "ajan"
    rows = [{"id": yeni_id("ks", 10), "zaman": zaman(), **r, "yazan": yazan} for r in kayitlar]

    def fn(L: list[dict[str, Any]]) -> None:
        L.extend(rows)
        del L[: max(0, len(L) - kosu_bicimi.EN_FAZLA)]  # the oldest go first

    if rows:
        degistir(store, KAYIT, [], fn)
    for r in rows:
        olay(store, actor, "kosu", r["proje"], f"{r['adim']} {r['kart']} {r['sonuc']}")
    return rows


def kaydet(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    try:
        r = kosu_bicimi.temiz(req)
    except kosu_bicimi.KosuHata as e:
        raise Hata("INVALID_INPUT", f"{e.alan} is missing or not valid.", field=e.alan) from None
    return zarf({"kosu": _ekle(store, actor, [r])[0]})


def kullanilan(k: dict[str, Any]) -> str | None:
    """The tool a card works with: the one chosen on it, else the picker's first, else the plan's first."""
    ar = k.get("araclar") if isinstance(k.get("araclar"), list) else []
    sec = k.get("yetenek_secilen") or next(iter(k.get("yetenekler") or []), None) or (ar[0].get("id") if ar else None)
    return str(sec) if sec else None


def _kullanildi(k: dict[str, Any], arac: str) -> bool:
    """Did the agent's own session mention this card (id or name) in a call it made? The desk read the calls itself
    (dispatch.gercek_araclar); the agent's word does not count.
    shortcut: a name match in the call's text, so a tool used under another name reads as unused; upgrade when the
    card carries the command or tool names it runs as."""
    ad = next((str(x.get("ad") or "") for x in k.get("araclar") or [] if x.get("id") == arac), "")
    izler = [arac.lower(), *([ad.split(" (")[0].strip().lower()] if ad else [])]
    metin_ = " ".join(f"{c.get('ad')} {c.get('ozet')}" for c in k["gercek_araclar"]).lower()
    return any(i and i in metin_ for i in izler)


def _sure(k: dict[str, Any]) -> float | None:
    try:
        return max(0.0, (simdi() - datetime.fromisoformat(str(k["basladi"]))).total_seconds())
    except (KeyError, TypeError, ValueError):
        return None  # a card nobody claimed has no start: time unknown, never zero


def karttan(
    store: Any, actor: dict[str, Any], k: dict[str, Any], sonuc: str, arac: str | None = None, **ek: Any
) -> list[dict[str, Any]]:
    """The run log rows for a card that ended (one per plan step it covers). A card without a project or a tool
    writes nothing: it was not a capability step. ek: yerine, tl (when the person gave it)."""
    if not arac and isinstance(k.get("gercek_araclar"), list):  # two tools on a card: the one the agent really called
        arac = next(
            (str(x["id"]) for x in k.get("araclar") or [] if x.get("id") and _kullanildi(k, str(x["id"]))), None
        )
    arac = arac or kullanilan(k)
    if not arac or not k.get("proje"):
        return []
    yol = "tarif" if k.get("yol") == "tarif" else "ajan" if k.get("kim") == "ajan" else "kisi"
    adimlar = [a for a in str(k.get("kalem") or k.get("id") or "").split("+") if a]
    temel = {"proje": k["proje"], "plan": k.get("plan_id"), "kart": arac, "yol": yol, "sonuc": sonuc}
    temel |= {"sure_sn": _sure(k), "adaylar": list(k.get("yetenekler") or [])[: yetenek.EN_COK] or None, **ek}
    if isinstance(k.get("gercek_araclar"), list):  # the desk saw this session; an outside agent's stays unsaid
        temel["kullanildi"] = _kullanildi(k, arac)
    # the delivered part: the first accepted file evidence (a path relative to the project folder) and, per step, the
    # kind the plan asked for, so the merge gate checks the real bytes (pano_core.birlestirme)
    dosya = next(
        (str(e["value"]) for e in k.get("kanitlar") or [] if e.get("type") in ("file", "frame", "screenshot")), None
    )
    turler = k.get("cikti_turu") if isinstance(k.get("cikti_turu"), dict) else {}
    rows = []
    for a in adimlar:
        parca = {"tur": turler.get(a), "dosya": dosya} if sonuc == "tamam" else {}
        try:
            rows.append(kosu_bicimi.temiz(temel | {"adim": a} | {x: v for x, v in parca.items() if v}))
        except kosu_bicimi.KosuHata:
            continue  # the card's own fields do not fit the log's alphabet: the card's decision stands, no run row
    return _ekle(store, actor, rows)


def _ort(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 2) if xs else None


def araclar(rows: list[dict[str, Any]], bilgi: dict[str, dict[str, Any]], store: Any = None) -> list[dict[str, Any]]:
    """Per tool used in one project: uses, success %, average TL and time (only of runs that said them), and the
    'why this tool' line. Most used first."""
    from pano_core import plan  # noqa: PLC0415 - plan imports this module

    kart = {str(c["id"]): c for c in plan._kartlar(store)}  # the person's own cards too
    grup: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        grup.setdefault(str(r["kart"]), []).append(r)
    out = []
    for kid, L in grup.items():
        c = kart.get(kid) or {"id": kid, "ad": kid}
        tamam = sum(1 for r in L if kosu_bicimi.deger(r) >= 0.5)
        out.append(
            {
                "kart": kid,
                "ad": str(c.get("ad", kid)).split(" (")[0][:60],
                "kullanim": len(L),
                "yuzde": round(100 * tamam / len(L)),
                "ort_tl": _ort([float(r["tl"]) for r in L if r.get("tl") is not None]),
                "ort_sure_sn": _ort([float(r["sure_sn"]) for r in L if r.get("sure_sn") is not None]),
                "neden": neden_satiri(c, kosu_bicimi.neden(c, bilgi.get(kid))),
            }
        )
    return sorted(out, key=lambda a: (-a["kullanim"], a["ad"]))


def listele(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    proje = str(req.get("proje") or "").strip()
    if not proje:
        raise Hata("MISSING_FIELD", "proje is required.", field="proje")
    rows = [r for r in gunluk(store) if r.get("proje") == proje]
    bilgi = ogrenme(store)
    burada = ogrenme(store, proje)
    kartlar = {str(r.get("kart")) for r in rows}
    return zarf(
        {
            "kosular": rows[-GOSTER:],
            "ogrenme": {k: v for k, v in bilgi.items() if k in kartlar},
            "ogrenme_proje": {k: v for k, v in burada.items() if k in kartlar},  # E3: this project's view
            "araclar": araclar(rows, burada, store),
        }
    )


def proje_klasoru(store: Any, proje: str) -> Path | None:
    """The project's folder the desk already uses: <data>/projeler/<medya.folder_key(id)>, the one the folder button
    opens (p-kafe-pera -> kafe-pera); this computer's place for a project kept here (#441). None: the workspace has no
    folder (in-memory store), so only the declared kinds are checked."""
    from medya import folder_key  # noqa: PLC0415 - the folder button's own rule, one place (T17)

    root, ad = getattr(store, "root", None), folder_key(proje)
    if not root or not ad:
        return None
    here = store.yer_kok(proje) if hasattr(store, "yer_kok") else None
    if here is None:  # owner 29 Oct: a new project keeps its own folder (Documents/Ellipix/<name>) on its row
        row = next((p for p in oku(store, "projeler", []) or [] if isinstance(p, dict) and p.get("id") == proje), None)
        stored = str((row or {}).get("klasor") or "")
        if stored and os.path.isabs(stored):
            return Path(stored)
    return Path(str(here) if here is not None else os.path.dirname(root)) / "projeler" / ad


def _plan_adimlari(p: dict[str, Any]) -> list[dict[str, Any]]:
    kart = (p.get("surumler") or [{}])[-1].get("kart") or {}
    return [
        {
            "id": k["id"],
            "ne": k.get("ne", ""),
            "asama": a.get("asama"),
            "cikti_turu": k.get("cikti_turu"),
            "bitti_kaniti": k.get("bitti_kaniti"),
        }
        for a in kart.get("asamalar") or []
        for k in a.get("kalemler") or []
    ]


def birlestir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    pid = str(req.get("plan_id") or "").strip()
    p = next((x for x in oku(store, "planlar", []) if isinstance(x, dict) and x.get("id") == pid), None)
    if p is None:
        raise Hata("NOT_FOUND", f"No plan {pid}.", field="plan_id")
    parcalar = [r for r in gunluk(store) if r.get("plan") == pid]
    proje = str(p.get("proje") or next((r["proje"] for r in parcalar), ""))
    return zarf(birlestirme.kapi(_plan_adimlari(p), parcalar, proje_klasoru(store, proje)))


def _kabul_parcasi(c: dict[str, Any], adim: str) -> dict[str, Any]:
    dosya = next(
        (e["value"] for e in c.get("kanitlar") or [] if e.get("type") in ("file", "frame", "screenshot")), None
    )
    turler = c.get("cikti_turu") if isinstance(c.get("cikti_turu"), dict) else {}
    return {"adim": adim, "sonuc": "tamam", "yazan": "kisi", "dosya": dosya, "tur": turler.get(adim)}


def last_delivery_gate(store: Any, wid: str) -> dict[str, Any] | None:
    """K7 (#445 "the parts are merged at the end"): when this card is its plan's last work card and the plan made more
    than one part, the merge gate (merge_gate) runs before the final delivery; the delivery records it and a gate
    that is not tamam holds it (kart.kontrol_bekliyor). None: not a final delivery, or one part only."""
    from pano_core import work_rules  # noqa: PLC0415 - work_rules reads the card core

    L = [c for c in oku(store, "kartlar", []) if isinstance(c, dict)]
    k = next((c for c in L if c.get("id") == wid), None)
    pid = str((k or {}).get("plan_id") or "")
    is_ = [c for c in L if pid and c.get("plan_id") == pid and not c.get("olcum") and c.get("durum") != "arsiv"]
    if not is_ or is_[-1].get("id") != wid or sum(work_rules.tur(c) == "uretim" for c in is_) < 2:
        return None
    p = next((x for x in oku(store, "planlar", []) if isinstance(x, dict) and x.get("id") == pid), None)
    if p is None:
        return None
    kendi = set(str((k or {}).get("kalem") or "").split("+"))  # this delivery's own steps are what it delivers now
    parcalar = [r for r in gunluk(store) if r.get("plan") == pid]
    proje = str(p.get("proje") or next((r["proje"] for r in parcalar), ""))
    kayitli = {str(r.get("adim")) for r in parcalar}
    for c in is_:  # an accepted card with no tool writes no run row (karttan): its acceptance is its record
        if c.get("durum") == "bitti":
            parcalar += [_kabul_parcasi(c, a) for a in str(c.get("kalem") or "").split("+") if a and a not in kayitli]
    adimlar = [a for a in _plan_adimlari(p) if str(a["id"]) not in kendi]
    g = birlestirme.kapi(adimlar, parcalar, proje_klasoru(store, proje))
    return {"tamam": g["tamam"], "bekliyor": g["bekliyor"][:20], "sorunlar": [str(x) for x in g["sorunlar"]][:8]}


ROUTES = {
    ("POST", "/api/v2/kosu"): kaydet,
    ("GET", "/api/v2/kosu"): listele,
    ("GET", "/api/v2/kosu/birlestir"): birlestir,
}
