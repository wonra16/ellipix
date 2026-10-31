"""Revision spread (U7, #453): a screenplay's root record, its link map, typed diffs and suggestions per scene.

The question it answers: "I fixed one scene by hand; does the rest of the screenplay follow?" Everything here is code,
no model call (#450). What lives where: one Store collection ``kok_harita``, keyed by project:

    surumler           every save of the root, whole (version n is ``surumler[n-1]``); nothing is overwritten
    kilitli            shot ids a person wrote by hand; a suggestion never touches them, an agent save may not either
    oneriler           one suggestion per affected scene: bekliyor / kabul / red / eskidi (a newer save replaced it)
    yonetmen_defteri   what the person accepted or turned down, counted per (field, value); used as later defaults
    (the prompt and take log lives in its own collection per project, yonetmen_gunluk_<hash>; see below)

Root shape (the screenplay):
    {"baslik", "karakterler": {id: {...}}, "mekanlar": {id: {...}}, "nesneler": {id: {...}},
     "duygu_cizgisi": [{"sahne", "his"}],
     "sahneler": [{"id", "baslik", "mekan", "tempo", "vurus", "duygu",
                   "planlar": [{"id", "metin", "karakterler": [], "nesneler": [], "olcek", "kamera", "sure", "tempo",
                                "duygu"}]}]}

Function API (only the prompt and take log has desk routes, see ROUTES; the rest is called from Python):
    harita(kok)                         link map: scene -> what it depends on, and the reverse index
    fark(eski, yeni, inceltici=None)    typed changes between two roots (yerel / karakter / ton-ritim / orgu)
    yay(kok, farklar, kilitli, defter)  suggestions, one per affected scene (pure; writes nothing)
    kaydet(store, pid, kok, kim)        save a version, lock hand edits, create suggestions
    karar(store, pid, oneri_id, kabul, kim)   the person accepts or turns down; the notebook learns
    oku(store, pid) / surum(store, pid, n)    the current view / one kept version
    istem_kaydet / cekim_kaydet / gunluk      log a shot's prompt (house rules checked) and its takes; read the log
    bible_tohumla(store, pid, bible, kim)     a project opened with a pack starts its root from the pack's bible, once
Product strings live in the shared dictionary (rota_shared/i18n, keys ``revision.*``); the source stays ASCII.
"""

from __future__ import annotations

import copy
import difflib
import hashlib
import re
from collections.abc import Callable
from datetime import datetime
from pathlib import PureWindowsPath
from typing import Any

from rota_shared import paket as paket_bicim
from rota_shared.i18n import t as ceviri

from pano_core import defter as kayit
from pano_core.kart import Hata, insan_sart, metin, zarf
from pano_core.kart import _aktif_kira as kart_aktif_kira
from pano_core.kart import degistir as kart_degistir
from pano_core.kart import oku as kart_oku

KOLEKSIYON = "kok_harita"
KEY_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
TURLER = ("yerel", "karakter", "ton-ritim", "orgu")

# rules first: which field change is which kind (an unknown field is "yerel" and asks for a model)
PLAN_TUR = {
    "metin": "yerel",
    "olcek": "yerel",
    "kamera": "yerel",
    "nesneler": "yerel",
    "sure": "ton-ritim",
    "tempo": "ton-ritim",
    "duygu": "ton-ritim",
    "karakterler": "karakter",
}
SAHNE_TUR = {"baslik": "yerel", "tempo": "ton-ritim", "duygu": "ton-ritim", "mekan": "orgu", "vurus": "orgu"}
TERCIH_ALAN = ("tempo", "olcek")  # categorical fields the director's notebook can learn
ORAN = (0.5, 2.0)  # a duration change spreads at most x2 / x0.5: one slow shot is not a reason to triple a scene
METIN_ESIK = 0.5  # a shot text rewritten below this similarity may carry a character or plot turn: model decides


def _t(key: str, **params: Any) -> str:
    """Product text from the shared TR/EN dictionary (rota_shared/i18n), keys ``revision.*``."""
    return ceviri("revision." + key, **{k: str(v) for k, v in params.items()})


def _tur_ad(tur: str) -> str:
    return _t("kind." + tur)


def _alan_ad(alan: str) -> str:
    return _t("field." + alan) if alan in ("tempo", "olcek", "sure") else alan


# ---------------------------------------------------------------- root record


def _key(v: Any) -> str:
    s = str(v or "")
    if not KEY_RE.match(s):
        raise ValueError(_t("error.bad"))
    return s


def _kontrol(kok: Any) -> None:
    """Trust boundary: the shape the rest of the module relies on; ids unique across the whole root."""
    if not isinstance(kok, dict) or not isinstance(kok.get("sahneler"), list):
        raise ValueError(_t("error.bad"))
    for k in ("karakterler", "mekanlar", "nesneler"):
        if not isinstance(kok.get(k, {}), dict):
            raise ValueError(_t("error.bad"))
    gorulen: set[str] = set()
    for s in kok["sahneler"]:
        if not isinstance(s, dict) or not isinstance(s.get("planlar", []), list):
            raise ValueError(_t("error.bad"))
        for x in [s, *s.get("planlar", [])]:
            if not isinstance(x, dict) or _key(x.get("id")) in gorulen:
                raise ValueError(_t("error.bad"))
            gorulen.add(x["id"])
            for liste in ("karakterler", "nesneler"):
                if x is not s and not isinstance(x.get(liste, []), list):
                    raise ValueError(_t("error.bad"))
    if not isinstance(kok.get("bolumler", []), list):
        raise ValueError(_t("error.bad"))
    for b in kok.get("bolumler", []):  # sections share the id space: a card binds to one by id (kok_bag)
        if not isinstance(b, dict) or _key(b.get("id")) in gorulen:
            raise ValueError(_t("error.bad"))
        gorulen.add(b["id"])


def _sahne_karakterleri(s: dict[str, Any]) -> list[str]:
    return sorted({c for p in s.get("planlar", []) for c in p.get("karakterler", [])})


def harita(kok: dict[str, Any]) -> dict[str, Any]:
    """Link map built from the structured root: what each scene and shot depends on, and the reverse index."""
    sahne: dict[str, Any] = {}
    plan: dict[str, Any] = {}
    ters: dict[str, list[str]] = {}
    for s in kok.get("sahneler", []):
        bag = {
            "karakter": _sahne_karakterleri(s),
            "nesne": sorted({n for p in s.get("planlar", []) for n in p.get("nesneler", [])}),
            "mekan": [s["mekan"]] if s.get("mekan") else [],
            "tempo": [s["tempo"]] if s.get("tempo") else [],
            "vurus": [s["vurus"]] if s.get("vurus") else [],
        }
        sahne[s["id"]] = bag
        for tur, degerler in bag.items():
            for v in degerler:
                ters.setdefault(f"{tur}:{v}", []).append(s["id"])
        for p in s.get("planlar", []):
            plan[p["id"]] = {"sahne": s["id"], "karakter": sorted(p.get("karakterler", [])),
                             "nesne": sorted(p.get("nesneler", []))}  # fmt: skip
    return {"sahne": sahne, "plan": plan, "ters": ters}


# ---------------------------------------------------------------- diff + kind


def turle(d: dict[str, Any], inceltici: Callable[[dict[str, Any]], str] | None = None) -> dict[str, Any]:
    """The hook for a hard case: a change flagged ``model: gerekir`` may be re-typed by a model. Without one (and in
    every test) the rule's answer stays; the flag stays too, so the person sees the type is a rule's guess."""
    if inceltici is not None and d.get("model") == "gerekir":
        tur = inceltici(d)
        if tur in TURLER:
            d["tur"] = tur
            d["model"] = "kullanildi"
    return d


def _plan_degisikligi(sid: str, p_eski: dict[str, Any], p_yeni: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for alan in sorted(set(p_eski) | set(p_yeni)):
        if alan == "id" or p_eski.get(alan) == p_yeni.get(alan):
            continue
        a, b = p_eski.get(alan), p_yeni.get(alan)
        d: dict[str, Any] = {"yer": "plan", "sahne": sid, "plan": p_yeni["id"], "alan": alan, "eski": a, "yeni": b,
                             "tur": PLAN_TUR.get(alan, "yerel"), "baglar": []}  # fmt: skip
        if alan not in PLAN_TUR:
            d["model"] = "gerekir"
        elif d["tur"] == "ton-ritim":
            d["baglar"] = [f"karakter:{c}" for c in sorted(p_yeni.get("karakterler", []))]
        elif d["tur"] == "karakter":
            d["baglar"] = [f"karakter:{c}" for c in sorted(set(a or []) ^ set(b or []))]
        elif alan == "metin" and difflib.SequenceMatcher(None, str(a or ""), str(b or "")).ratio() < METIN_ESIK:
            d["model"] = "gerekir"  # a rewrite this large may turn a character or the plot; rules cannot read it
        out.append(d)
    return out


def fark(
    eski: dict[str, Any], yeni: dict[str, Any], inceltici: Callable[[dict[str, Any]], str] | None = None
) -> list[dict[str, Any]]:
    """Every change between two roots, by code, each with its kind and the link keys it touches."""
    out: list[dict[str, Any]] = []
    es = {s["id"]: s for s in eski.get("sahneler", [])}
    ys = {s["id"]: s for s in yeni.get("sahneler", [])}
    ortak_eski = [i for i in es if i in ys]
    ortak_yeni = [i for i in ys if i in es]
    if ortak_eski != ortak_yeni:
        ilk = next(b for a, b in zip(ortak_eski, ortak_yeni, strict=True) if a != b)
        out.append({"yer": "sahne", "sahne": ilk, "plan": None, "alan": "sira", "eski": ortak_eski,
                    "yeni": ortak_yeni, "tur": "orgu", "baglar": []})  # fmt: skip
    for sid in [*(i for i in es if i not in ys), *(i for i in ys if i not in es)]:
        out.append({"yer": "sahne", "sahne": sid, "plan": None, "alan": "sahne", "eski": sid in es,
                    "yeni": sid in ys, "tur": "orgu", "baglar": []})  # fmt: skip
    for sid in ortak_yeni:
        s_eski, s_yeni = es[sid], ys[sid]
        for alan in sorted((set(s_eski) | set(s_yeni)) - {"id", "planlar"}):
            if s_eski.get(alan) != s_yeni.get(alan):
                tur = SAHNE_TUR.get(alan, "yerel")
                d = {"yer": "sahne", "sahne": sid, "plan": None, "alan": alan, "eski": s_eski.get(alan),
                     "yeni": s_yeni.get(alan), "tur": tur,
                     "baglar": [f"karakter:{c}" for c in _sahne_karakterleri(s_yeni)] if tur == "ton-ritim" else []}  # fmt: skip  # noqa: E501
                if alan not in SAHNE_TUR:
                    d["model"] = "gerekir"
                out.append(d)
        pe = {p["id"]: p for p in s_eski.get("planlar", [])}
        py = {p["id"]: p for p in s_yeni.get("planlar", [])}
        for plid, p in py.items():
            if plid in pe:
                out += _plan_degisikligi(sid, pe[plid], p)
            else:
                out.append({"yer": "plan", "sahne": sid, "plan": plid, "alan": "plan", "eski": None, "yeni": p,
                            "tur": "yerel", "baglar": []})  # fmt: skip
        for plid in pe:
            if plid not in py:
                out.append({"yer": "plan", "sahne": sid, "plan": plid, "alan": "plan", "eski": pe[plid], "yeni": None,
                            "tur": "yerel", "baglar": []})  # fmt: skip
    for grup, tur in (("karakterler", "karakter"), ("mekanlar", "yerel"), ("nesneler", "yerel")):
        ge, gy = eski.get(grup, {}), yeni.get(grup, {})
        bag = {"karakterler": "karakter", "mekanlar": "mekan", "nesneler": "nesne"}[grup]
        for k in sorted(set(ge) | set(gy)):
            if ge.get(k) != gy.get(k):
                out.append({"yer": "kok", "sahne": None, "plan": None, "alan": f"{grup}.{k}", "eski": ge.get(k),
                            "yeni": gy.get(k), "tur": tur, "baglar": [f"{bag}:{k}"]})  # fmt: skip
    de = {str(b.get("sahne")): b.get("his") for b in eski.get("duygu_cizgisi", [])}
    dy = {str(b.get("sahne")): b.get("his") for b in yeni.get("duygu_cizgisi", [])}
    for sid in sorted(set(de) | set(dy)):
        if de.get(sid) != dy.get(sid):
            chars = _sahne_karakterleri(ys[sid]) if sid in ys else []
            out.append({"yer": "kok", "sahne": sid, "plan": None, "alan": "duygu_cizgisi", "eski": de.get(sid),
                        "yeni": dy.get(sid), "tur": "ton-ritim", "baglar": [f"karakter:{c}" for c in chars]})  # fmt: skip  # noqa: E501
    return [turle(d, inceltici) for d in out]


# ---------------------------------------------------------------- propagation


def _tercih(defter: list[dict[str, Any]], alan: str, deger: Any) -> str:
    """'kabul' / 'red' / '' : the person's net leaning on this (field, value), from the notebook."""
    for t in defter:
        if t.get("alan") == alan and t.get("deger") == deger:
            n = int(t.get("kabul", 0)) - int(t.get("red", 0))
            return "kabul" if n > 0 else "red" if n < 0 else ""
    return ""


def _oneri_id(sahne: str, surum: int, degisiklikler: list[dict[str, Any]]) -> str:
    return "o" + hashlib.sha256(f"{sahne}:{surum}:{degisiklikler!r}".encode()).hexdigest()[:12]


def yay(
    kok: dict[str, Any], farklar: list[dict[str, Any]], kilitli: list[str], defter: list[dict[str, Any]], surum: int = 0
) -> list[dict[str, Any]]:
    """One pending suggestion per affected scene; locked shots are never in it, nothing is written here."""
    h = harita(kok)
    sira = [s["id"] for s in kok.get("sahneler", [])]
    sahneler = {s["id"]: s for s in kok.get("sahneler", [])}
    kilit = set(kilitli)
    hedef: dict[str, dict[str, Any]] = {}  # scene -> {"turler", "neden", "degisiklik": {(plan, alan): change}}
    for d in farklar:
        kaynak = sira.index(d["sahne"]) if d.get("sahne") in sira else -1
        if d["tur"] == "orgu":
            etkilenen = sira[kaynak + 1 :] if kaynak >= 0 else list(sira)
        else:
            bagli = {sid for b in d.get("baglar", []) for sid in h["ters"].get(b, [])}
            if d["tur"] == "ton-ritim":  # rhythm runs forward: the scenes after the change
                etkilenen = [sid for sid in sira[kaynak + 1 :] if sid in bagli]
            else:
                etkilenen = [sid for sid in sira if sid in bagli and sid != d.get("sahne")]
        for sid in etkilenen:
            t = hedef.setdefault(sid, {"turler": set(), "neden": [], "degisiklik": {}, "suzulen": 0})
            t["turler"].add(d["tur"])
            t["neden"].append(_neden(d))
            if d["tur"] == "ton-ritim":
                _ritim(d, sahneler[sid], kilit, defter, t)
    out = []
    for sid in sira:
        if sid not in hedef:
            continue
        t = hedef[sid]
        degisiklikler = list(t["degisiklik"].values())
        if not degisiklikler and t["suzulen"] and t["turler"] == {"ton-ritim"}:
            continue  # the notebook already said no to exactly this; asking again would be nagging
        o: dict[str, Any] = {
            "id": _oneri_id(sid, surum, degisiklikler),
            "sahne": sid,
            "surum": surum,
            "durum": "bekliyor",
            "turler": [x for x in TURLER if x in t["turler"]],
            "neden": t["neden"],
            "degisiklikler": degisiklikler,
            "tercih": sorted({(c["alan"], c["yeni"]) for c in degisiklikler if c["alan"] in TERCIH_ALAN}),
        }
        o["tercih"] = [{"alan": a, "deger": v} for a, v in o["tercih"]]
        if not degisiklikler:
            o["model"] = "gerekir"  # rewriting text to follow a character or plot turn is a model's job
        o["metin"] = _oneri_metni(sahneler[sid], o)
        out.append(o)
    return out


def _ritim(d: dict[str, Any], s: dict[str, Any], kilit: set[str], defter: list[dict[str, Any]], t: Any) -> None:
    """Concrete tempo/duration changes for one later scene: only its unlocked shots that share the changed
    characters; a value the notebook turned down is left out."""
    chars = {b.split(":", 1)[1] for b in d.get("baglar", []) if b.startswith("karakter:")}
    oran = None
    if d["alan"] == "sure" and isinstance(d["eski"], int | float) and isinstance(d["yeni"], int | float) and d["eski"]:
        oran = min(max(d["yeni"] / d["eski"], ORAN[0]), ORAN[1])
    if d["alan"] == "tempo" and d["yer"] == "sahne" and s.get("tempo") not in (None, d["yeni"]):
        if _tercih(defter, "tempo", d["yeni"]) == "red":
            t["suzulen"] += 1
        else:
            t["degisiklik"][(s["id"], "tempo")] = {"plan": None, "alan": "tempo", "eski": s.get("tempo"),
                                                   "yeni": d["yeni"]}  # fmt: skip
    for p in s.get("planlar", []):
        if p["id"] in kilit or not chars & set(p.get("karakterler", [])):
            continue
        if d["alan"] == "tempo" and p.get("tempo") != d["yeni"]:
            if _tercih(defter, "tempo", d["yeni"]) == "red":
                t["suzulen"] += 1
                continue
            t["degisiklik"][(p["id"], "tempo")] = {"plan": p["id"], "alan": "tempo", "eski": p.get("tempo"),
                                                   "yeni": d["yeni"]}  # fmt: skip
        if oran is not None and isinstance(p.get("sure"), int | float):
            yeni = round(p["sure"] * oran, 1)
            if yeni != p["sure"]:
                t["degisiklik"][(p["id"], "sure")] = {"plan": p["id"], "alan": "sure", "eski": p["sure"], "yeni": yeni}


def _neden(d: dict[str, Any]) -> str:
    yer = d.get("plan") or d.get("sahne") or d["alan"]
    return _t("reason", yer=yer, alan=d["alan"], eski=repr(d["eski"]), yeni=repr(d["yeni"]), tur=_tur_ad(d["tur"]))


def _oneri_metni(s: dict[str, Any], o: dict[str, Any]) -> str:
    ad = s.get("baslik") or s["id"]
    turler = ", ".join(_tur_ad(x) for x in o["turler"])
    if o["degisiklikler"]:
        return _t("suggest.apply", ad=ad, turler=turler, n=len(o["degisiklikler"]))
    return _t("suggest.review", ad=ad, turler=turler)


# ---------------------------------------------------------------- notebook defaults


def varsayilan_uygula(s: dict[str, Any], defter: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A new scene starts from what the person keeps choosing: an empty tempo / shot size is filled with the value
    the notebook leans to. A field the person filled is never changed. Returns what was filled."""
    dolan = []
    for alan in TERCIH_ALAN:
        sevilen = [t["deger"] for t in defter if t.get("alan") == alan and _tercih(defter, alan, t["deger"]) == "kabul"]
        if not sevilen:
            continue
        hedefler = [*([s] if alan == "tempo" else []), *s.get("planlar", [])]
        for x in hedefler:
            if not x.get(alan):
                x[alan] = sevilen[-1]
                dolan.append({"id": x["id"], "alan": alan, "deger": sevilen[-1]})
    return dolan


# ---------------------------------------------------------------- store


def _bos() -> dict[str, Any]:
    return {"surumler": [], "kilitli": [], "oneriler": [], "yonetmen_defteri": []}


def _oku(store: Any) -> tuple[dict[str, Any], int]:
    data, ver = store.oku(KOLEKSIYON)
    return (data if isinstance(data, dict) else {}), ver


def kaydet(store: Any, pid: str, kok: dict[str, Any], kim: dict[str, Any], neden: str = "") -> dict[str, Any]:
    """Save the root as a new version. A person's changed or new shots are locked; an agent may not change a locked
    shot. Suggestions for the affected scenes are created pending; the root itself is never rewritten by them.
    A lost race raises the store's VersionConflict (the caller reloads; nothing half-written)."""
    pid = _key(pid)
    _kontrol(kok)
    kok = copy.deepcopy(kok)
    data, ver = _oku(store)
    p = data.setdefault(pid, _bos())
    onceki = p["surumler"][-1]["kok"] if p["surumler"] else None
    varsayilan: list[dict[str, Any]] = []
    yeni_planlar: set[str] = set()  # shots of a scene new in this save: written now, by whoever saves
    if onceki is not None:
        eski_sahneler = {s["id"] for s in onceki.get("sahneler", [])}
        for s in kok["sahneler"]:
            if s["id"] not in eski_sahneler:
                varsayilan += varsayilan_uygula(s, p["yonetmen_defteri"])
                yeni_planlar |= {pl["id"] for pl in s.get("planlar", [])}
    farklar = fark(onceki, kok) if onceki is not None else []
    # a removed scene removes its shots too: fark() names only the scene, so its shots are counted here (audit Tur 13:
    # an agent deleting a whole scene silently dropped the locks of the person's hand-written shots)
    silinen = {pl["id"]: s["id"] for s in (onceki or {}).get("sahneler", []) if s["id"] not in var_olan_sahne(kok)
               for pl in s.get("planlar", [])}  # fmt: skip
    dokunulan = {d["plan"] for d in farklar if d.get("plan")} | yeni_planlar | set(silinen)
    insan = kim.get("kind") == "human"
    carpan = sorted(dokunulan & set(p["kilitli"]))
    if not insan and carpan:
        sahnesiz = [x for x in carpan if x in silinen]
        if sahnesiz:  # the person decides: a pending conflict carrying the agent's version; the lock stays
            catisma_kaydet(store, data, ver, p, pid, kok, kim, neden, sahnesiz, silinen)
        raise PermissionError(_t("error.locked"))
    var_olan = set(harita(kok)["plan"])
    kilitli = set(p["kilitli"]) | (dokunulan if insan else set())
    p["kilitli"] = sorted(kilitli & var_olan)
    n = len(p["surumler"]) + 1
    p["surumler"].append({"surum": n, "zaman": _simdi(), "kim": kayit.who(kim), "neden": neden, "kok": kok})
    yeni = yay(kok, farklar, p["kilitli"], p["yonetmen_defteri"], n)
    yenilenen = {o["sahne"] for o in yeni}
    for o in p["oneriler"]:
        if o["durum"] == "bekliyor" and o["sahne"] in yenilenen:
            o["durum"] = "eskidi"
    p["oneriler"] += yeni
    store.yaz(KOLEKSIYON, data, ver)
    kayit.write(store, kim, KOLEKSIYON, {"id": pid, "ad": kok.get("baslik", "")}, _t("ledger.version", n=n), neden)
    eskiyen = eskit(store, pid, onceki, kok, n, neden)
    return {"surum": n, "farklar": farklar, "oneriler": yeni, "kilitli": p["kilitli"], "varsayilan": varsayilan,
            "eskiyen": eskiyen}  # fmt: skip


# ---------------------------------------------------------------- stale cards (#453 end to end)
ILERLEMIS = ("calisiyor", "takildi", "review_pending", "kabul_bekliyor", "bitti")
KOK_SONRASI = ("kartlar", "uretim", "kontrol")  # pack stages built on the root record
OZEL = {"sahneler", "karakterler", "mekanlar", "nesneler", "duygu_cizgisi", "bolumler", "tur"}


def etkilenen(eski: dict[str, Any] | None, yeni: dict[str, Any]) -> tuple[set[str], bool]:
    """Units (scene or section ids) a root change touches, and whether a whole-record field changed (a period,
    a tax number, a reference line, a character no scene names yet): that one touches every unit."""
    if eski is None:
        return set(), False
    birim: set[str] = set()
    genel = False
    ters = dict(harita(eski)["ters"])
    for k, v in harita(yeni)["ters"].items():
        ters[k] = [*ters.get(k, []), *v]
    for d in fark(eski, yeni):
        if d.get("sahne"):
            birim.add(str(d["sahne"]))
        bagli = {x for b in d.get("baglar") or [] for x in ters.get(b, [])}
        birim |= bagli
        genel = genel or (d["yer"] == "kok" and not d.get("sahne") and not bagli)
    eb = {str(b.get("id")): b for b in eski.get("bolumler") or [] if isinstance(b, dict)}
    yb = {str(b.get("id")): b for b in yeni.get("bolumler") or [] if isinstance(b, dict)}
    birim |= {k for k in set(eb) | set(yb) if eb.get(k) != yb.get(k)}
    for alan in ("sahneler", "bolumler"):  # a moved unit: its place in the order changed, so does what it says
        birim |= _yeri_degisen(eski.get(alan) or [], yeni.get(alan) or [])
    genel = genel or any(eski.get(k) != yeni.get(k) for k in (set(eski) | set(yeni)) - OZEL)
    return birim, genel


def _yeri_degisen(eski: list[Any], yeni: list[Any]) -> set[str]:
    """Ids kept in both lists whose position among the kept ones changed."""
    a = [str(b.get("id")) for b in eski if isinstance(b, dict)]
    b_ = [str(b.get("id")) for b in yeni if isinstance(b, dict)]
    ortak_a = [i for i in a if i in b_]
    ortak_b = [i for i in b_ if i in a]
    return {x for x, y in zip(ortak_a, ortak_b, strict=True) if x != y}  # a permutation: both sides name the same


def birimleri_uygula(kok: dict[str, Any], birimler: Any) -> None:
    """The root panel's unit list (sections, or scenes for a screenplay root) in the person's order: an item with a
    known ``id`` keeps everything it had and takes the new name; an item without one is a new unit with a fresh id;
    a unit left out is removed (earlier versions keep it). Trust boundary: names are short text, ids are known."""
    if not isinstance(birimler, list) or len(birimler) > 200:
        raise ValueError(_t("error.bad"))
    alan = "bolumler" if "bolumler" in kok else "sahneler"
    ad_alani = "ad" if alan == "bolumler" else "baslik"
    eski = {str(b.get("id")): b for b in kok.get(alan) or [] if isinstance(b, dict)}
    dolu = set(harita(kok)["plan"]) | set(harita(kok)["sahne"]) | {str(b.get("id")) for b in kok.get("bolumler") or []
                                                                    if isinstance(b, dict)}  # fmt: skip
    yeni: list[dict[str, Any]] = []
    for b in birimler:
        ad = b.get("ad") if isinstance(b, dict) else None
        if not isinstance(ad, str) or not ad.strip() or len(ad) > 200:
            raise ValueError(_t("error.bad"))
        bid = str(b.get("id") or "")
        if bid and bid not in eski:
            raise ValueError(_t("error.bad"))
        if bid:
            u = copy.deepcopy(eski[bid])
        else:
            n = len(dolu) + 1
            while f"{alan[0]}{n}" in dolu:
                n += 1
            bid = f"{alan[0]}{n}"
            dolu.add(bid)
            u = {"id": bid, **({"planlar": []} if alan == "sahneler" else {})}
        u[ad_alani] = ad.strip()
        yeni.append(u)
    kok[alan] = yeni


def eskit(store: Any, pid: str, eski: dict[str, Any] | None, yeni: dict[str, Any], surum_no: int,
          neden: str = "") -> list[str]:  # fmt: skip
    """Mark the project's cards a root change makes out of date: a started card bound to a changed unit (kok_bag;
    every bound card when a whole-record field changed), and a started card of a stage built on the whole root
    (cards, production, check). The mark stays on the card (work_list ``stale``) until it is delivered again, run
    again, or the person says it still holds (POST /api/v2/kok/guncel)."""
    birim, genel = etkilenen(eski, yeni)
    if not birim and not genel:
        return []
    isaret: list[str] = []

    def fn(L: list[dict[str, Any]]) -> None:
        isaret.clear()
        for c in L:
            if not isinstance(c, dict) or c.get("proje") != pid or c.get("durum") not in ILERLEMIS:
                continue
            bag = c.get("kok_bag")
            if (str(bag) in birim or genel) if bag else (c.get("asama") in KOK_SONRASI):
                c["eskidi"] = {"surum": surum_no, "tarih": _simdi(), "neden": str(neden)[:200],
                               "birimler": [str(bag)] if bag else sorted(birim)[:20], "genel": genel}  # fmt: skip
                isaret.append(str(c["id"]))

    kart_degistir(store, "kartlar", [], fn)
    return isaret


def var_olan_sahne(kok: dict[str, Any]) -> set[str]:
    return {s["id"] for s in kok.get("sahneler", [])}


def catisma_kaydet(store: Any, data: dict[str, Any], ver: int, p: dict[str, Any], pid: str, kok: dict[str, Any],
                   kim: dict[str, Any], neden: str, planlar: list[str], silinen: dict[str, str]) -> None:  # fmt: skip
    """An agent's save that would delete scenes holding the person's locked shots: nothing is applied, a pending
    conflict goes to the person (accept = that version is saved by the person, the scenes go; refuse = they stay)."""
    sahneler = sorted({silinen[x] for x in planlar})
    oid = "c" + hashlib.sha256(f"{sahneler}:{len(p['surumler'])}:{planlar}".encode()).hexdigest()[:12]
    if any(o["id"] == oid and o["durum"] == "bekliyor" for o in p["oneriler"]):
        return  # the same conflict is already waiting
    p["oneriler"].append({
        "id": oid, "sahne": sahneler[0], "surum": len(p["surumler"]), "durum": "bekliyor", "turler": ["catisma"],
        "neden": [neden] if neden else [], "degisiklikler": [], "tercih": [], "kilitli": planlar, "kim": kayit.who(kim),
        "kok": copy.deepcopy(kok),
        "metin": _t("conflict.scene_removed", sahneler=", ".join(sahneler), planlar=", ".join(planlar)),
    })  # fmt: skip
    store.yaz(KOLEKSIYON, data, ver)


def karar(store: Any, pid: str, oneri_id: str, kabul: bool, kim: dict[str, Any], neden: str = "") -> dict[str, Any]:
    """Only a person decides. Accept: the changes go into a new version, except on a locked shot or a value that
    changed since the suggestion (both reported in ``atlanan``). Either way the notebook counts the choice."""
    if kim.get("kind") != "human":
        raise PermissionError(_t("error.human_only"))
    pid = _key(pid)
    data, ver = _oku(store)
    p = data.get(pid)
    o = next((x for x in (p or _bos())["oneriler"] if x["id"] == oneri_id and x["durum"] == "bekliyor"), None)
    if p is None or o is None:
        raise LookupError(_t("error.no_suggestion"))
    atlanan: list[dict[str, Any]] = []
    surum_no = len(p["surumler"])
    eski_kok = p["surumler"][-1]["kok"] if p["surumler"] else None
    if "catisma" in o.get("turler", []):  # a scene-removal conflict: the person keeps or lets go of the scenes
        if kabul and o["surum"] != surum_no:  # the root moved on since: applying the old version would undo it
            o["durum"] = "eskidi"
            store.yaz(KOLEKSIYON, data, ver)
            raise LookupError(_t("error.no_suggestion"))
        o["durum"], o["karar_zamani"] = ("kabul" if kabul else "red"), _simdi()
        store.yaz(KOLEKSIYON, data, ver)
        if kabul:  # the agent's version, saved by the person: the person's own save may drop those locks
            surum_no = kaydet(store, pid, o["kok"], kim, neden or _t("ledger.suggestion", id=o["id"]))["surum"]
        kayit.write(store, kim, KOLEKSIYON, {"id": pid, "ad": o["sahne"]}, _t("ledger." + o["durum"]), neden)
        return {"durum": o["durum"], "surum": surum_no, "atlanan": [], "yonetmen_defteri": p["yonetmen_defteri"]}
    if kabul and o["degisiklikler"]:
        kok = copy.deepcopy(p["surumler"][-1]["kok"])
        sahne = next((s for s in kok["sahneler"] if s["id"] == o["sahne"]), None)
        planlar = {pl["id"]: pl for pl in (sahne or {}).get("planlar", [])}
        for c in o["degisiklikler"]:
            x = sahne if c["plan"] is None else planlar.get(c["plan"])
            if x is None or c["plan"] in p["kilitli"] or x.get(c["alan"]) != c["eski"]:
                atlanan.append(c)
                continue
            x[c["alan"]] = c["yeni"]
        if len(atlanan) < len(o["degisiklikler"]):
            surum_no += 1
            p["surumler"].append({"surum": surum_no, "zaman": _simdi(), "kim": kayit.who(kim),
                                  "neden": _t("ledger.suggestion", id=o["id"]), "kok": kok})  # fmt: skip
    o["durum"] = "kabul" if kabul else "red"
    o["karar_zamani"] = _simdi()
    for t in o.get("tercih", []):
        satir = next((x for x in p["yonetmen_defteri"] if x["alan"] == t["alan"] and x["deger"] == t["deger"]), None)
        if satir is None:
            satir = {"alan": t["alan"], "deger": t["deger"], "kabul": 0, "red": 0}
            p["yonetmen_defteri"].append(satir)
        satir["kabul" if kabul else "red"] += 1
        satir["metin"] = _tercih_metni(p["yonetmen_defteri"], satir)
    store.yaz(KOLEKSIYON, data, ver)
    kayit.write(store, kim, KOLEKSIYON, {"id": pid, "ad": o["sahne"]}, _t("ledger." + o["durum"]), neden)
    if p["surumler"] and p["surumler"][-1]["kok"] is not eski_kok:  # an accepted suggestion made a new version
        eskit(store, pid, eski_kok, p["surumler"][-1]["kok"], surum_no, _t("ledger.suggestion", id=o["id"]))
    return {"durum": o["durum"], "surum": surum_no, "atlanan": atlanan, "yonetmen_defteri": p["yonetmen_defteri"]}


def _tercih_metni(defter: list[dict[str, Any]], satir: dict[str, Any]) -> str:
    yon = _tercih(defter, satir["alan"], satir["deger"])
    ad = _alan_ad(satir["alan"])
    if yon == "kabul":
        return _t("pref.likes", alan=ad, deger=satir["deger"])
    if yon == "red":
        return _t("pref.dislikes", alan=ad, deger=satir["deger"])
    return _t("pref.undecided", alan=ad, deger=satir["deger"])


def oku(store: Any, pid: str) -> dict[str, Any]:
    """Current root, its link map, locks, pending suggestions and the notebook (an unknown project is empty)."""
    p = _oku(store)[0].get(_key(pid)) or _bos()
    kok = p["surumler"][-1]["kok"] if p["surumler"] else None
    return {
        "surum": len(p["surumler"]),
        "kok": kok,
        "harita": harita(kok) if kok else None,
        "kilitli": p["kilitli"],
        "oneriler": [o for o in p["oneriler"] if o["durum"] == "bekliyor"],
        "yonetmen_defteri": p["yonetmen_defteri"],
    }


def surum(store: Any, pid: str, n: int) -> dict[str, Any]:
    p = _oku(store)[0].get(_key(pid)) or _bos()
    if not 1 <= int(n) <= len(p["surumler"]):
        raise LookupError(_t("error.no_version"))
    return copy.deepcopy(p["surumler"][int(n) - 1]["kok"])


# ---------------------------------------------------------------- prompt and take log (Tur 15 U4)
# One Store collection per project (audit wave 2 #10: not inside the root document, not one document for all
# projects). The live log keeps the newest GUNLUK_EN_COK rows; older ones move to a dated archive collection of the
# same project, never deleted. Only the person, or an agent holding a lease on a work item of that project, writes.
GUNLUK_EN_COK = 2000


def _gunluk_ad(pid: str) -> str:
    return "yonetmen_gunluk_" + hashlib.sha256(pid.encode("utf-8")).hexdigest()[:16]  # store names: [a-z0-9_]


def _yazabilir(store: Any, pid: str, kim: dict[str, Any]) -> None:
    if kim.get("kind") == "human":
        return
    me = str(kim.get("id") or "")
    kartlar = kart_oku(store, "kartlar", [])
    if not me or not any(
        isinstance(c, dict)
        and c.get("proje") == pid
        and (
            (kart_aktif_kira(c) or {}).get("ajan") == me
            # its delivery waits for the person: the agent can still finish the project's records (row 24)
            or (c.get("durum") == "kabul_bekliyor" and (c.get("teslim") or {}).get("ajan") == me)
        )
        for c in (kartlar if isinstance(kartlar, list) else [])
    ):
        raise PermissionError(_t("error.no_lease"))


def _gunluk_ekle(
    store: Any, pid: str, kim: dict[str, Any], yap: Callable[[dict[str, Any]], dict[str, Any]]
) -> dict[str, Any]:
    """Append one row built by ``yap(doc)``; rows over the cap go to today's archive first, so none is lost.
    shortcut: a lost race after the archive write leaves those rows in both places, never in neither; fine until the
    log needs exact archive counts."""
    _yazabilir(store, pid, kim)
    ad = _gunluk_ad(pid)
    doc, ver = store.oku(ad)
    if not isinstance(doc, dict):
        doc = {"proje": pid, "sayac": 0, "satirlar": []}
    doc["sayac"] += 1
    satir = yap(doc)
    doc["satirlar"].append(satir)
    fazla = doc["satirlar"][:-GUNLUK_EN_COK]
    if fazla:
        arsiv = f"{ad}_arsiv_{datetime.now():%Y%m%d}"
        eski, aver = store.oku(arsiv)
        store.yaz(arsiv, [*(eski if isinstance(eski, list) else []), *fazla], aver)
        doc["satirlar"] = doc["satirlar"][-GUNLUK_EN_COK:]
    store.yaz(ad, doc, ver)
    return satir


def istem_kaydet(store: Any, pid: str, plan: str, istem: str, kim: dict[str, Any], ev_kurallari: Any = (),
                 arac: str = "") -> dict[str, Any]:  # fmt: skip
    """Every prompt written for a shot is logged next to the root it was written from (bible + every prompt + every
    take in one record). The pack's house rules are checked by code: ``bozuk`` names the rules the prompt breaks
    (empty = it follows them). Rows are only added, never rewritten; a new attempt is a new row."""
    pid = _key(pid)
    if not isinstance(istem, str) or not istem.strip():
        raise ValueError(_t("error.bad"))
    p = _oku(store)[0].get(pid)
    if not p or not p["surumler"] or plan not in harita(p["surumler"][-1]["kok"])["plan"]:
        raise LookupError(_t("error.no_shot"))
    bozuk = paket_bicim.ev_kurali_denetle(ev_kurallari, istem)
    return _gunluk_ekle(store, pid, kim, lambda d: {
        "id": f"i{d['sayac']}", "tur": "istem", "plan": plan, "istem": istem, "arac": str(arac), "bozuk": bozuk,
        "surum": len(p["surumler"]), "zaman": _simdi(), "kim": kayit.who(kim)})  # fmt: skip


def cekim_kaydet(store: Any, pid: str, istem_id: str, dosya: str, kim: dict[str, Any]) -> dict[str, Any]:
    """One take (an output file) of a logged prompt; many takes per prompt, as in a long film's shot archive."""
    pid = _key(pid)
    if not _proje_ici(dosya):  # a take lives in the project folder (U13): a relative path that stays inside it
        raise ValueError(_t("error.bad"))

    def yap(d: dict[str, Any]) -> dict[str, Any]:
        kaynak = next((r for r in d["satirlar"] if r["id"] == istem_id and r["tur"] == "istem"), None)
        if kaynak is None:
            raise LookupError(_t("error.no_prompt"))
        return {"id": f"c{d['sayac']}", "tur": "cekim", "istem": istem_id, "plan": kaynak["plan"], "dosya": dosya,
                "zaman": _simdi(), "kim": kayit.who(kim)}  # fmt: skip

    return _gunluk_ekle(store, pid, kim, yap)


def gunluk(store: Any, pid: str, plan: str | None = None) -> list[dict[str, Any]]:
    """The live prompt and take log of a project, oldest first; ``plan`` narrows it to one shot."""
    doc = store.oku(_gunluk_ad(_key(pid)))[0]
    rows = doc.get("satirlar", []) if isinstance(doc, dict) else []
    return [copy.deepcopy(r) for r in rows if plan is None or r["plan"] == plan]


def _proje_ici(dosya: Any) -> bool:
    if not isinstance(dosya, str) or not dosya.strip() or len(dosya) > 300:
        return False
    yol = PureWindowsPath(dosya)
    return not (yol.is_absolute() or yol.drive or yol.root or ".." in yol.parts)


def bible_tohumla(store: Any, pid: str, bible: dict[str, Any], kim: dict[str, Any], baslik: str = "") -> bool:
    """A project opened with a pack that has a director card bible starts its root record from that bible, once.
    A project that already has a root keeps it as it is (the person's edits win); True when the bible was copied."""
    pid = _key(pid)
    if _oku(store)[0].get(pid, {}).get("surumler"):
        return False
    kok = {"baslik": baslik, "karakterler": copy.deepcopy(bible.get("karakterler") or {}),
           "mekanlar": copy.deepcopy(bible.get("mekanlar") or {}), "nesneler": {},
           "kurallar": list(bible.get("kurallar") or []), "sahneler": []}  # fmt: skip
    kaydet(store, pid, kok, kim, _t("ledger.bible"))
    return True


# ---------------------------------------------------------------- desk routes (agent tools director_prompt_log,
# director_take_log, director_log; desk-only: rota_api.cloud.DESK_ONLY)


def _ev_kurallari(store: Any, proje: str) -> list[dict[str, Any]]:
    """The house rules of the pack the project's plan was opened with (none: no rule is checked)."""
    from pano_core import plan  # noqa: PLC0415 - plan is heavy and imports the card core

    adlar = [p.get("paket") for p in kart_oku(store, "planlar", []) if isinstance(p, dict) and p.get("proje") == proje]
    paketler = plan.paket_kaynagi()
    for ad in reversed([a for a in adlar if a]):
        y = (paketler.get(str(ad)) or {}).get("yonetmen")
        if isinstance(y, dict):
            return list(y.get("ev_kurallari") or [])
    return []


def _cagir(fn: Callable[[], Any]) -> Any:
    try:
        return fn()
    except PermissionError as e:
        raise Hata("SCOPE_DENIED", str(e), status=403) from None
    except LookupError as e:
        raise Hata("NOT_FOUND", str(e)) from None
    except ValueError as e:
        raise Hata("INVALID_INPUT", str(e)) from None


def istem_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    proje, plan_id = metin(req, "proje", 1, 80), metin(req, "plan", 1, 80)
    istem, arac = metin(req, "istem", 1, 8000), metin(req, "arac", 0, 80, required=False)
    kurallar = _ev_kurallari(store, proje)
    return zarf({"istem": _cagir(lambda: istem_kaydet(store, proje, plan_id, istem, actor, kurallar, arac))})


def cekim_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    proje, istem_id, dosya = metin(req, "proje", 1, 80), metin(req, "istem_id", 1, 20), metin(req, "dosya", 1, 300)
    return zarf({"cekim": _cagir(lambda: cekim_kaydet(store, proje, istem_id, dosya, actor))})


def gunluk_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    proje, plan_id = metin(req, "proje", 1, 80), metin(req, "plan", 0, 80, required=False)
    return zarf({"gunluk": _cagir(lambda: gunluk(store, proje, plan_id or None))})


def kok_oku_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The project's root record, its pending suggestions and the cards a change made out of date."""
    proje = metin(req, "proje", 1, 80)
    _cagir(lambda: _yazabilir(store, _key(proje), actor))  # an agent reads it only while holding a card of it
    from pano_core import kod_adim  # noqa: PLC0415 - kod_adim imports this module

    d = oku(store, proje)
    d["alan_adlari"] = kod_adim.veri()["alan_adlari"]  # the pack fields' names, tr and en, for the root panel
    d["eskiyen"] = [{"id": c["id"], "baslik": c.get("baslik"), "eskidi": c["eskidi"]}
                    for c in kart_oku(store, "kartlar", []) if c.get("proje") == proje and c.get("eskidi")]  # fmt: skip
    return zarf(d)


def kok_kaydet_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Save the root: ``kok`` (the whole record), or ``alanlar`` ({field: text}, merged into the current one) and/or
    ``birimler`` ([{id?, ad}], the sections or scenes in order: added, removed, renamed, moved; birimleri_uygula):
    how the desk's root panel edits a pack's root. Locks and suggestions as in kaydet; the cards it outdates are
    listed."""
    proje, neden = metin(req, "proje", 1, 80), metin(req, "neden", 0, 300, required=False)

    def yap() -> dict[str, Any]:
        _yazabilir(store, _key(proje), actor)
        kok = req.get("kok")
        if not isinstance(kok, dict):
            simdi = oku(store, proje).get("kok")
            alanlar, birimler = req.get("alanlar") or {}, req.get("birimler")
            if simdi is None or not isinstance(alanlar, dict) or not (alanlar or birimler is not None):
                raise ValueError(_t("error.bad"))
            kok = copy.deepcopy(simdi)
            for k, v in list(alanlar.items())[:40]:
                if k in OZEL or not isinstance(v, str) or len(v) > 4000:
                    raise ValueError(_t("error.bad"))
                kok[str(k)[:60]] = v
            if birimler is not None:
                birimleri_uygula(kok, birimler)
        return kaydet(store, proje, kok, actor, neden)

    return zarf(_cagir(yap))


def kok_karar_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    proje, oid = metin(req, "proje", 1, 80), metin(req, "oneri_id", 1, 40)
    neden = metin(req, "neden", 0, 300, required=False)
    return zarf(_cagir(lambda: karar(store, proje, oid, req.get("kabul") is True, actor, neden)))


def kok_guncel_rota(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The person looked at an out-of-date card and says it still holds: the mark goes, the decision is logged."""
    insan_sart(actor, "clear a stale mark")
    wid = metin(req, "work_id", 3, 40)
    from pano_core.kart import kart_bul, olay  # noqa: PLC0415

    eski = kart_degistir(store, "kartlar", [], lambda L: kart_bul(L, wid).pop("eskidi", None))
    if eski:
        olay(store, actor, "kok_guncel", wid, f"still holds after root version {eski.get('surum')}")
    return zarf({"work_id": wid, "temizlendi": bool(eski)})


ROUTES = {
    ("GET", "/api/v2/kok"): kok_oku_rota,
    ("POST", "/api/v2/kok/kaydet"): kok_kaydet_rota,
    ("POST", "/api/v2/kok/karar"): kok_karar_rota,
    ("POST", "/api/v2/kok/guncel"): kok_guncel_rota,
    ("POST", "/api/v2/yonetmen/istem"): istem_rota,
    ("POST", "/api/v2/yonetmen/cekim"): cekim_rota,
    ("GET", "/api/v2/yonetmen/gunluk"): gunluk_rota,
}


def _simdi() -> str:
    return datetime.now().isoformat(timespec="seconds")
