"""A production line file (V2): one shape for "how this kind of job is made": stage / tool / parameter / gate / pit.

A line is not a second format beside the mastery pack: each step is a pack step (rota_shared.paket, $defs.adim, checked
with the pack's own schema) and each gate a pack gate; a line only adds what a pack step has no field for:

    no, en       the stage's place and its English name
    rol          who does it (the line's roller)
    anahtar      the card words that say a plan's card is this stage
    araclar      [{ad, durum: bizde | kismen | eksik}]: the source's own word on the tool, not "installed here"
    parametre    the numbers and rules of the stage
    cukur        known pits
    kisi         what only the person can do here
    olcu (gate)  the ring measures (veri_tohum/ring/olculer.json) the gate reads

A field the source does not give stays out. It sits in the pack's references/ so an install carries it
(packaging/windows/portable.py USTALIK_PARCA), and a job finds it through its ring: the ring's words are the one place
that says "this is a launch film" (pano_core.ring.bul).

Orchestra v0 is read from this: a plan's card binds to a stage and a role, by its own words or its stage (yer), the
agent's prompt says so (istem) and the card shows who does what (ekran). Any number of agents: with one, the roles run
in turn, card by card.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from rota_shared import delivery, paket, yetenek

KIND_FALLBACK = {"kok": "plan"}  # a pack stage the line has no step of: the stage it belongs with
EK_ALANLAR = ("no", "en", "rol", "anahtar", "araclar", "parametre", "cukur", "kisi", "cekimsiz")
DURUMLAR = ("bizde", "kismen", "eksik")


@lru_cache(maxsize=1)
def _sozluk() -> dict[str, dict[str, str]]:
    return json.loads((Path(__file__).resolve().parents[1] / "messages.json").read_text(encoding="utf-8"))


def soz(key: str, **kw: Any) -> dict[str, str]:
    """A message in both languages, for the page to show in the desk's own."""
    d = _sozluk()
    return {x: d[x][key].format(**kw) for x in ("tr", "en")}


def dogrula(h: Any) -> list[str]:
    """Every problem of one line as a sentence; empty means it loads."""
    if not isinstance(h, dict):
        return ["a line is an object"]
    out: list[str] = []
    say = lambda code, path, **kw: f"{path}: {code} {kw}"  # noqa: E731 - the walker's reporting seam
    roller = {str(r.get("kod")) for r in h.get("roller") or [] if isinstance(r, dict)}
    kapilar = {str(k.get("id")): k for k in h.get("kapilar") or [] if isinstance(k, dict)}
    for f in ("ad", "ring", "kaynak", "baslik"):
        if not h.get(f):
            out.append(f"{f} is missing")
    for k in kapilar.values():
        delivery.walk(k, paket.SCHEMA["$defs"]["kapi"], f"kapilar.{k.get('id')}", out, paket.SCHEMA, say)
    adimlar = [a for a in h.get("adimlar") or [] if isinstance(a, dict)]
    if not adimlar:
        out.append("a line has steps")
    ids = [str(a.get("id")) for a in adimlar]
    out += [f"step id {i} repeats" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for a in adimlar:
        yer = f"adimlar.{a.get('id')}"
        delivery.walk({f: v for f, v in a.items() if f not in EK_ALANLAR}, paket.SCHEMA["$defs"]["adim"], yer, out,
                      paket.SCHEMA, say)  # fmt: skip
        if a.get("rol") not in roller:
            out.append(f"{yer}: role {a.get('rol')} is not in roller")
        out += [f"{yer}: gate {g} does not exist" for g in a.get("kapilar") or [] if g not in kapilar]
        for x in a.get("araclar") or []:
            if not isinstance(x, dict) or not x.get("ad") or x.get("durum") not in DURUMLAR:
                out.append(f"{yer}: a tool has ad and durum ({', '.join(DURUMLAR)})")
        try:
            re.compile(str(a.get("anahtar") or ""))
        except re.error:
            out.append(f"{yer}: anahtar is not a pattern")
    return out


@lru_cache(maxsize=2)
def _hatlar(kok: str) -> tuple[dict[str, Any], ...]:
    out = []
    for f in sorted(Path(kok).glob("*/references/hat-*.json")):
        try:
            h = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not dogrula(h):  # a line with a problem is never used, like a pack
            out.append(h)
    return tuple(out)


def bul(metin: str, kind: str = "") -> dict[str, Any] | None:
    """The line of a job from its own words, through its ring.
    shortcut: no licence check, like the ring's numbers; if a line becomes a paid part, ask ayarlar.opened_masteries."""
    from pano_core import plan, ring  # noqa: PLC0415 - plan imports the card core

    tur = ring.bul(metin, kind).get("tur")
    return next((h for h in _hatlar(str(plan.ustalik_kok())) if h.get("ring") == tur), None)


def yer(h: dict[str, Any], k: dict[str, Any]) -> dict[str, Any] | None:
    """The stage a card belongs to: its own words ("Stage: item": the item's words decide, the whole title next), else
    the plan stage it sits in. A measure card comes after delivery: no stage."""
    if k.get("olcum"):
        return None
    adimlar = h["adimlar"]
    baslik = yetenek.anahtar(str(k.get("baslik") or "").split(" + ")[0])
    for t in (baslik.split(":", 1)[-1], baslik):
        a = next((a for a in adimlar if a.get("anahtar") and re.search(a["anahtar"], t)), None)
        if a:
            return _cekimsiz(a, k)
    asama = str(k.get("asama") or "")
    asama = KIND_FALLBACK.get(asama, asama)
    a = next((a for a in adimlar if a.get("asama") == asama), None)
    return _cekimsiz(a, k) if a else None


def _cekimsiz(a: dict[str, Any], k: dict[str, Any]) -> dict[str, Any]:
    """The person said they have no footage: the stage never asks a card for what they lack (31 Oct, row 6)."""
    return {**a, **a["cekimsiz"]} if k.get("cekim_yok") and a.get("cekimsiz") else a


def tarifler(h: dict[str, Any]) -> list[dict[str, str]]:
    """The motion recipes the line has tried, name and values, from the recipe stage's own parameters (one source)."""
    a = next((a for a in h["adimlar"] if a["id"] == "h5t"), {})
    bulunan = (re.match(r"denenmi\u015f, ([^:]+): ([\w/-]+), (.+)", x) for x in a.get("parametre") or [])
    return [{"ad": r.group(2), "ne": r.group(1), "deger": r.group(3)} for r in bulunan if r]


def rol(h: dict[str, Any], kod: str) -> dict[str, Any]:
    return next(r for r in h["roller"] if r["kod"] == kod)


def _kapi(h: dict[str, Any], a: dict[str, Any]) -> list[dict[str, Any]]:
    return [g for g in h["kapilar"] if g["id"] in (a.get("kapilar") or [])]


def istem(h: dict[str, Any], a: dict[str, Any], ekip: list[dict[str, Any]]) -> list[str]:
    """The prompt lines of a card on a line. The line's words are the method; plan to them."""
    r = rol(h, a["rol"])
    L = [
        f"Your role on this job: {r['ad']['en']}: {r['ne']['en']}",
        f"Stage {a['no']} of {h['adimlar'][-1]['no']} on the {h['baslik']['en']}: {a['en']}.",
    ]
    if a.get("araclar"):
        L.append("Tools for this stage (the source's word on each; check it runs here, else the recipe card rule):")
        L += [f"- {x['ad']} ({x['durum']})" for x in a["araclar"]]
    if a.get("parametre"):
        L += ["Parameters:", *[f"- {x}" for x in a["parametre"]]]
    L += [f"Gate: {g['ad']}: {g['aciklama']}" for g in _kapi(h, a)]
    if a.get("cukur"):
        L += ["Known pits (say in your result how you stayed out of each):", *[f"- {x}" for x in a["cukur"]]]
    if a.get("kisi"):
        L.append(f"Only the person: {a['kisi']}")
    if ekip:
        L += ["Who does what on this job (leave the others' parts to their cards):"]
        L += [f"- {e['rol']['en']}: {e['baslik']}" for e in ekip]
    return L


def _durum(k: dict[str, Any]) -> dict[str, str]:
    d = str(k.get("durum") or "")
    if d == "kabul_bekliyor":  # Y4: the line says where the check really stands, never "under way" by default
        from pano_core import hakem  # noqa: PLC0415 - hakem imports this module

        t = k.get("teslim") or {}
        if t.get("hakem"):
            return soz("ork_teslim_not")
        if not (t.get("reviewer_needed") or t.get("hakem_gerekli")):
            return soz("ork_teslim_karar")
        if t.get("review_request") and not hakem.suruyor(t):
            return soz("ork_teslim_kontrolsuz")
    key = {"kilitli": "ork_sirada", "hazir": "ork_hazir", "calisiyor": "ork_calisiyor", "review_pending": "ork_eksik",
           "kabul_bekliyor": "ork_teslim", "bitti": "ork_bitti", "takildi": "ork_takildi"}.get(d, "ork_hazir")  # fmt: skip  # noqa: E501
    return soz(key)


def ekip_satirlari(h: dict[str, Any], kartlar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every card of the job with its role and stage, in the line's order."""
    out = []
    for c in kartlar:
        a = yer(h, c)
        if a:
            out.append({"id": c["id"], "baslik": str(c.get("baslik") or ""), "no": a["no"], "rol": rol(h,
                a["rol"])["ad"],
                        "rol_kod": a["rol"], "kisi": c.get("kim") == "sahip", "durum": _durum(c),
                        "yapan": (c.get("teslim") or {}).get("ajan_ad") or ""})  # fmt: skip
    return sorted(out, key=lambda e: e["no"])


def ekran(h: dict[str, Any], k: dict[str, Any], kartlar: list[dict[str, Any]]) -> dict[str, Any] | None:
    """What the card shows, in plain words: this card's role and stage, and who does what on the whole job."""
    a = yer(h, k)
    if not a:
        return None
    r = rol(h, a["rol"])
    sahip = k.get("kim") == "sahip"
    return {
        "hat": h["baslik"],
        "rol_kod": a["rol"],
        "rol": soz("ork_sen") if sahip else r["ad"],
        "ne": soz("ork_sen_ne") if sahip else r["ne"],
        "asama": {"tr": a["ad"], "en": a["en"]},
        "no": a["no"],
        "son": h["adimlar"][-1]["no"],
        "satir": soz("ork_satir", no=a["no"], son=h["adimlar"][-1]["no"]),
        "ekip_baslik": soz("ork_ekip"),
        "sen": soz("ork_sen"),
        "ekip": ekip_satirlari(h, kartlar),
    }
