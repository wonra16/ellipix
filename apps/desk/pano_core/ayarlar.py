"""The person's own rules (rule layers 1 and 4, KURAL-KATMANLARI section 3-4) for Rules & lessons > My rules.

Only 8 core protections are fixed (layer 0, enforced in code by WS-1/WS-2; listed on screen, never switchable).
Everything else belongs to the person: a starting profile (WS-8 ``rule-profiles.json``), the 24 product defaults
that can be switched off with a "what changes" line (WS-8 ``default-rules.json``), and rules written as a plain
sentence ("Ajan bana sormadan 20 TL'ye kadar harcayabilir"). A sentence is read back as a structured rule, model-free;
the screen shows the read-back, conflicts and the effect on the workspace before anything is saved.

Saved in ``ayarlar_v2.kurallar``. Enforcing them (spend caps, quiet hours, agent instructions) is the rule engine's
job (request to WS-1 / WS-2); this module only keeps them and explains them. Only a person may change rules: an
agent actor gets 403. Code stays ASCII; Turkish letters in patterns are written as escapes, words live in the UI.
"""

from __future__ import annotations

import json
import re
import secrets
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from pano_core import ilk_deneyim

ROUTE = "/api/v2/kurallarim"
CORE = ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8")  # the fixed protections; words in the UI dictionary
MAX_RULES = 100
DAILY_FACTOR = 5  # a per-spend limit always gets a daily total (core C7: no unlimited spending); suggested 5x

_TL = r"(\d{1,6})\s*(?:tl|try|lira|\u20ba)|\u20ba\s*(\d{1,6})"
_NO_ASK = r"sormadan|onaysiz|onay\s*(?:olmadan|istemeden)|without\s+asking|no\s+approval"
_Q = r"['\"\u2018\u2019\u201c\u201d]"  # straight or curly quotes
_WORD = _Q + r"([^'\"\u2018\u2019\u201c\u201d]{2,30})" + _Q + r"\s*(?:deme|kullanma|yazma)"
_QUIET = (
    r"(\d{1,2})(?:[:.](\d{2}))?\s*'?\s*(?:den|dan|ten|tan|after)?\s*sonra.*bildirim"
    r"|bildirim.*(\d{1,2})(?:[:.](\d{2}))?\s*'?\s*(?:den|dan|ten|tan)\s*sonra"
)
_DELETE = r"\bsil(?:sin|ebilsin|me|inebilir)?\b|kalici\s*sil|\bdelete\b"
_UNLIMITED = r"sinirsiz|limitsiz|unlimited|tavansiz"
_KEYS = r"\u015fifre|parola|api\s*anahtar|password|token"
_CHEAP = r"ucuz\s*model|\u00fccretsiz\s*model|cheap\s*model"
_BEST = r"en\s*iyi\s*model|en\s*g\u00fc\u00e7l\u00fc\s*model|best\s*model|strongest\s*model"


def _low(text: str) -> str:
    """Lower-case with every I/i (dotted or dotless) folded to 'i', so Turkish and English sentences match alike."""
    return text.replace("I", "i").replace("\u0130", "i").replace("\u0131", "i").lower()


def parse(text: str) -> dict[str, Any]:
    """Plain sentence -> structured rule (layer 4). Unknown sentences become an instruction for the agent."""
    t = _low(text)
    if re.search(_DELETE, t) and not re.search(r"ar\u015fiv|archive", t):
        return {"tur": "cekirdek", "cekirdek": "C1", "eylem": "silme"}
    if re.search(_KEYS, t):
        return {"tur": "cekirdek", "cekirdek": "C5", "eylem": "gizli"}
    if re.search(_UNLIMITED, t) and re.search(r"harca|spend|para|b\u00fct\u00e7e", t):
        return {"tur": "cekirdek", "cekirdek": "C7", "eylem": "harcama"}
    m = re.search(_TL, t)
    if m and (re.search(_NO_ASK, t) or re.search(r"harca|spend", t)):
        n = int(m.group(1) or m.group(2))
        return {
            "tur": "izin",
            "eylem": "harcama",
            "uygulama": "kod",
            "kosul": {"tek_sefer_en_cok": n, "gunluk_toplam_en_cok": n * DAILY_FACTOR, "para": "TRY"},
            "oneri": ["gunluk_toplam_en_cok"],
        }
    m = re.search(_WORD, text)
    if m:
        return {
            "tur": "tercih",
            "eylem": "kelime",
            "uygulama": "metin",
            "kosul": {"yasak_kelime": [m.group(1).strip()]},
        }
    m = re.search(_QUIET, t)
    if m:
        hour = int(m.group(1) or m.group(3))
        if 0 <= hour <= 23:
            return {
                "tur": "tercih",
                "eylem": "bildirim",
                "uygulama": "kod",
                "kosul": {
                    "sessiz_baslangic": f"{hour:02d}:{m.group(2) or m.group(4) or '00'}",
                    "sessiz_bitis": "08:00",
                    "acil_haric": True,
                },
            }
    if re.search(_CHEAP, t):
        return {"tur": "tercih", "eylem": "model", "uygulama": "kod", "kosul": {"maliyet_sinifi": "ucuz"}}
    if re.search(_BEST, t):  # the other way round: "always use the best model" (OZEN finding 3)
        return {"tur": "tercih", "eylem": "model", "uygulama": "kod", "kosul": {"maliyet_sinifi": "iyi"}}
    return {"tur": "tercih", "eylem": "serbest", "uygulama": "metin", "kosul": {}}


def _profile(settings: dict[str, Any]) -> dict[str, Any]:
    pid = (settings.get("kurallar") or {}).get("profil") or (settings.get("ilk_deneyim") or {}).get("profil") or ""
    full = (ilk_deneyim.starter_json("rule-profiles.json") or {}).get("profiles", [])
    return next((p for p in full if p.get("id") == pid), {})


def conflicts(rule: dict[str, Any], settings: dict[str, Any]) -> list[dict[str, Any]]:
    """What the screen must say before saving: core protections, the profile's daily cap, rules already there."""
    out: list[dict[str, Any]] = []
    if rule["tur"] == "cekirdek":
        out.append({"kod": "cekirdek", "cekirdek": rule["cekirdek"]})
        return out
    mine = [r for r in (settings.get("kurallar") or {}).get("liste", []) if r.get("durum") != "arsiv"]
    if rule["eylem"] == "harcama":
        cap = _profile(settings).get("daily_spend_cap_try")
        daily = rule["kosul"]["gunluk_toplam_en_cok"]
        if isinstance(cap, (int, float)) and cap < daily:
            out.append({"kod": "profil_tavan", "profil_tavan": cap, "etkin": cap})
        same = [r for r in mine if r.get("eylem") == "harcama"]
        if same:
            lim = min([rule["kosul"]["tek_sefer_en_cok"], *[r["kosul"]["tek_sefer_en_cok"] for r in same]])
            out.append({"kod": "ayni_tur", "id": same[0]["id"], "etkin": lim})  # limits: the strictest wins
    elif rule["eylem"] in ("bildirim", "model") and any(r.get("eylem") == rule["eylem"] for r in mine):
        old = next(r for r in mine if r.get("eylem") == rule["eylem"])
        out.append({"kod": "yerini_alir", "id": old["id"]})  # preferences: the newest replaces the old one
    if rule["uygulama"] == "metin":
        out.append({"kod": "ajan_dikkati"})  # honest: this rule depends on the agent's attention
    return out


def effect(rule: dict[str, Any], read: Any) -> dict[str, Any]:
    """Preview on this workspace (model-free): how many live projects and waiting approvals it touches."""
    projects = [p for p in read("projeler", []) or [] if p.get("durum") not in ("arsiv", "tuttu", "tutmadi")]
    cards = [c for c in read("onaylar_v2", []) or [] if c.get("durum") in (None, "", "bekliyor")]
    out: dict[str, Any] = {"projeler": len(projects), "onay_bekleyen": len(cards)}
    if rule.get("eylem") == "harcama":
        n = rule["kosul"]["tek_sefer_en_cok"]
        priced = [c for c in cards if isinstance(c.get("tutar"), (int, float))]
        out["kendiliginden_gecerdi"] = len([c for c in priced if c["tutar"] <= n])
        out["tutarli_kart"] = len(priced)
    out["son10"] = replay(rule, read)
    return out


def replay(rule: dict[str, Any], read: Any) -> list[dict[str, Any]]:
    """KK-4.3 'had this rule existed in the last 10 jobs': replays it on the workspace's own records, model-free."""
    rows: list[dict[str, Any]] = []
    kind, cond = rule.get("eylem"), rule.get("kosul") or {}
    if kind == "harcama":
        cards = [c for c in read("onaylar_v2", []) or [] if isinstance(c.get("tutar"), (int, float))][-10:]
        for c in cards:
            free = c["tutar"] <= cond.get("tek_sefer_en_cok", 0)
            rows.append(
                {"is": str(c.get("baslik", ""))[:90], "tutar": c["tutar"], "fark": "onaysiz" if free else "yine_onay"}
            )
    elif kind == "kelime":
        words = [w.lower() for w in cond.get("yasak_kelime", [])]
        steps = [a for p in read("projeler", []) or [] for a in p.get("adimlar") or []][-10:]
        for a in steps:
            hit = any(w in str(a.get("metin", "")).lower() for w in words)
            rows.append({"is": str(a.get("metin", ""))[:90], "fark": "duzeltilirdi" if hit else "etkilenmez"})
    else:
        steps = [a for p in read("projeler", []) or [] for a in p.get("adimlar") or [] if a.get("kim") != "sen"][-10:]
        rows = [{"is": str(a.get("metin", ""))[:90], "fark": "ajan_talimati"} for a in steps]
    return rows


MAX_HISTORY = 30


def _snapshot(k: dict[str, Any]) -> dict[str, Any]:
    return {x: k[x] for x in ("profil", "kapali", "liste") if x in k}


def view(read: Any) -> dict[str, Any]:
    settings = read("ayarlar_v2", {}) or {}
    k = settings.get("kurallar") or {}
    full = (ilk_deneyim.starter_json("rule-profiles.json") or {}).get("profiles", [])
    defaults = (ilk_deneyim.starter_json("default-rules.json") or {}).get("rules", [])
    return {
        "ok": True,
        "cekirdek": list(CORE),
        "profiller": full,
        "profil": _profile(settings).get("id", ""),
        "varsayilanlar": defaults,
        "kapali": k.get("kapali", []),
        "liste": [r for r in k.get("liste", []) if r.get("durum") != "arsiv"],
        "surum": int(k.get("surum", 1)),
        "gecmis": len(k.get("gecmis", [])),
        "arsiv": len([r for r in k.get("liste", []) if r.get("durum") == "arsiv"]),
    }


def _stamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


def change(req: dict[str, Any], read: Any, write: Any) -> dict[str, Any]:
    act = str(req.get("islem", ""))
    settings = read("ayarlar_v2", {}) or {}
    k = dict(settings.get("kurallar") or {})
    if act == "geri":  # KK-3.8: back to the previous version; going back is itself a new version, history is kept
        hist = list(k.get("gecmis", []))
        if not hist:
            raise ValueError("gecmis_yok")
        prev = hist.pop()
        k.update({x: prev.get(x, [] if x != "profil" else "") for x in ("profil", "kapali", "liste")})
        k["gecmis"] = hist
        k["surum"] = int(k.get("surum", 1)) + 1
        k["guncelleme"] = _stamp()
        settings["kurallar"] = k
        write("ayarlar_v2", settings)
        return {"ok": True, "surum": k["surum"]}
    if act != "onizle":
        k["gecmis"] = [*k.get("gecmis", []), {**_snapshot(k), "tarih": _stamp()}][-MAX_HISTORY:]
        k["surum"] = int(k.get("surum", 1)) + 1
    if act == "onizle" or act == "ekle":
        text = str(req.get("metin", "")).strip()
        if not 4 <= len(text) <= 300:
            raise ValueError("metin")
        rule = parse(text)
        found = conflicts(rule, settings)
        preview = {"ok": True, "kural": rule, "cakisma": found, "etki": effect(rule, read), "kaynak_metin": text}
        if act == "onizle" or rule["tur"] == "cekirdek":
            return {**preview, "kaydedildi": False}  # a core protection is explained, never saved as a rule
        liste = list(k.get("liste", []))
        if len([r for r in liste if r.get("durum") != "arsiv"]) >= MAX_RULES:
            raise ValueError("cok_kural")
        for c in found:
            if c["kod"] == "yerini_alir":  # the old preference is kept as replaced, never deleted
                for r in liste:
                    if r["id"] == c["id"]:
                        r.update(durum="arsiv", yerini_aldi=_stamp())
        new = {
            **rule,
            "id": f"k-{int(time.time() * 1000)}-{secrets.token_hex(2)}",
            "katman": 4,
            "kaynak_metin": text,
            "durum": "gozlem" if req.get("gozlem") else "acik",
            "surum": 1,
            "tarih": _stamp(),
            "olusturan": {"kim": "insan"},
        }
        if new["durum"] == "gozlem":
            new["gozlem_bitis"] = datetime.fromtimestamp(time.time() + 7 * 86400).isoformat(timespec="seconds")
        instead = str(req.get("yerine", ""))
        if instead:
            if instead not in {
                r.get("id") for r in (ilk_deneyim.starter_json("default-rules.json") or {}).get("rules", [])
            }:
                raise ValueError("varsayilan")
            new["yerine"] = instead
            k["kapali"] = [*[x for x in k.get("kapali", []) if x != instead], instead]
        liste.append(new)
        k["liste"] = liste
        out = {**preview, "kaydedildi": True, "kural": new}
    elif act == "arsivle":
        rid = str(req.get("id", ""))
        liste = list(k.get("liste", []))
        hit = next((r for r in liste if r.get("id") == rid and r.get("durum") != "arsiv"), None)
        if hit is None:
            raise KeyError(rid)
        hit.update(durum="arsiv", arsiv_tarih=_stamp())
        k["liste"] = liste
        out = {"ok": True}
    elif act == "profil":
        pid = str(req.get("id", ""))
        if pid not in {p.get("id") for p in (ilk_deneyim.starter_json("rule-profiles.json") or {}).get("profiles", [])}:
            raise ValueError("profil")
        k["profil"] = pid
        out = {"ok": True}
    elif act == "varsayilan":
        rid = str(req.get("id", ""))
        if rid not in {r.get("id") for r in (ilk_deneyim.starter_json("default-rules.json") or {}).get("rules", [])}:
            raise ValueError("varsayilan")
        off = [x for x in k.get("kapali", []) if x != rid]
        if not req.get("acik"):
            off.append(rid)
        k["kapali"] = off
        out = {"ok": True}
    else:
        raise ValueError("islem")
    k["guncelleme"] = _stamp()
    settings["kurallar"] = k
    write("ayarlar_v2", settings)
    return out


TEMPLATE_ROUTE = "/api/v2/sablonlar"
BUILTIN_TEMPLATES = Path(__file__).resolve().parents[1] / "veri_tohum" / "ornek_alan" / "sablonlar.json"
MAX_TEMPLATES = 50


LISANS_HAKLARI: Any = None  # tests set a callable; None = the desk's verified licence (hesap.yontem.haklar)


def opened_masteries(read: Any) -> set[str]:
    """#415 G-06: the packs the server's signed licence names (never an env var or a settings line). Settings
    "ustaliklar", when the person filled it, only narrows that list (which of my packs I want to see)."""
    fn = LISANS_HAKLARI
    if fn is None:
        try:
            from hesap import yontem  # noqa: PLC0415 - the desk's account side

            fn = yontem.haklar
        except ImportError:
            return set()
    held = {str(n) for n in fn()}
    own = {str(n).strip() for n in (read("ayarlar_v2", {}) or {}).get("ustaliklar") or [] if str(n).strip()}
    return held & own if own else held


def templates(read: Any) -> dict[str, Any]:
    """Z-16: the built-in templates plus the person's own ("make template" from any project). A mastery template is
    listed only when that mastery is opened; a closed one is simply not there (never shown as locked)."""
    try:
        built = json.loads(BUILTIN_TEMPLATES.read_text(encoding="utf-8")).get("sablonlar", [])
    except (OSError, ValueError):
        built = []
    opened = opened_masteries(read)
    built = [t for t in built if not t.get("ustalik") or t["ustalik"] in opened]
    own = ((read("ayarlar_v2", {}) or {}).get("sablonlar") or [])[-MAX_TEMPLATES:]
    return {"ok": True, "hazir": built, "benim": own}


def canvas_layer(t: dict[str, Any], cards: list[dict[str, Any]], steps: list[dict[str, Any]]) -> dict[str, Any]:
    """The new project's canvas (#301): the template's columns, each card in its column, one tip note."""
    cols = [str(c)[:40] for c in t["sutunlar"]][:12]
    per: dict[int, int] = {}
    nodes = []
    for k, a in zip(cards, steps, strict=True):
        col = max(0, min(len(cols) - 1, int(k.get("s") or 0)))
        row = per[col] = per.get(col, -1) + 1
        kind = k.get("t") if k.get("t") in ("is", "karar", "kanit") else "is"
        nodes.append(
            {
                "id": a["id"],
                "adim": a["id"],
                "asama": col,
                "asama_kaynak": "kisi",
                "tur": kind,
                "ox": 24,
                "oy": 120 + row * 150,
                **({"not": str(k["o"])[:300]} if k.get("o") else {}),  # the done-when example, on the card's back
            }
        )
    if t.get("not"):
        nodes.append(
            {
                "id": "n-ipucu",
                "tur": "not",
                "baslik": str(t["not"])[:300],
                "asama": 0,
                "ox": 24,
                "oy": 120 + (per.get(0, -1) + 1) * 150,
                "maliyet": 0,
                "gun": 0,
                "durum": "sirada",
            }
        )
    # one card wide per column (lw): the canvas is free placement, so a column does not widen for a second card below
    layer = {
        "sutunlar": cols,
        "sablon": t.get("ad", ""),
        "dugumler": nodes,
        "sayac": len(nodes) + 1,
        "lw": [300] * len(cols),
        # the assistant box's example requests and the add-menu kinds this kind of project uses first
        "ipuclari": [str(x)[:120] for x in t.get("ipuclari") or []][:6],
        "menu": [str(x)[:20] for x in t.get("menu") or []][:6],
    }
    return layer


def template_change(req: dict[str, Any], read: Any, write: Any) -> dict[str, Any]:
    act = str(req.get("islem", ""))
    projects = read("projeler", []) or []
    if act == "yap":  # make a template from a project: its open and done steps, words only (no answers, no notes)
        p = next((x for x in projects if x.get("id") == req.get("proje")), None)
        if p is None:
            raise KeyError("proje")
        steps = [str(a.get("metin", ""))[:200] for a in p.get("adimlar") or [] if a.get("metin")][:40]
        settings = read("ayarlar_v2", {}) or {}
        own = list(settings.get("sablonlar") or [])
        t = {
            "id": f"s-{int(time.time() * 1000)}-{secrets.token_hex(2)}",
            "ad": str(p.get("ad", ""))[:90],
            "amac": str(p.get("amac", ""))[:300],
            "adimlar": steps,
            "kaynak_proje": p["id"],
            "tarih": _stamp(),
        }
        settings["sablonlar"] = [*own, t][-MAX_TEMPLATES:]
        write("ayarlar_v2", settings)
        return {"ok": True, "sablon": t}
    if act == "ac":  # open a new project from a template
        lang = "en" if req.get("dil") == "en" else "tr"
        tid = str(req.get("id", ""))
        allt = templates(read)
        t = next((x for x in allt["benim"] if x.get("id") == tid), None)
        if t is None:
            b = next((x for x in allt["hazir"] if x.get("id") == tid), None)
            t = b and b.get(lang)
        if not t:
            raise KeyError("sablon")
        base = int(time.time() * 1000)
        cards = [k for k in t.get("kartlar") or [] if isinstance(k, dict) and k.get("m")]
        # a project-type template's cards belong to the person (owner = a human, #301 owner feedback); old ones stay
        texts = [str(k["m"])[:500] for k in cards] or list(t.get("adimlar") or [])
        steps = [
            {
                "id": f"a{base + i}",
                "metin": m,
                "kim": "sen" if cards else "claude",
                "yapildi": False,
                "olusturma": _stamp(),
            }
            for i, m in enumerate(texts)
        ]
        project = {
            "id": f"p-{time.strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2)}",
            "ad": str(req.get("ad") or t.get("ad", ""))[:90],
            "amac": t.get("amac", ""),
            "his": "",
            "durum": "fikir",
            "asama": 1,
            "baslangic": _stamp()[:10],
            "olcut": "",
            "raporlar": [],
            "depo": [],
            "notlar": [],
            "adimlar": steps,
            "kaynak": "sablon:" + tid,
            "sonuc": "",
            "sonuc_notu": "",
            "sonuc_tarih": "",
        }
        write("projeler", [*projects, project])
        if cards and t.get("sutunlar"):
            canvases = read("tuval", {}) or {}
            canvases[project["id"]] = {"surum": 1, "durum": canvas_layer(t, cards, steps)}
            write("tuval", canvases)
            # starter cards come linked in their order: the flow reads left to right, no card starts "no input"
            deps = list(read("bagimliliklar", []) or [])
            for i in range(1, len(steps)):
                a, b = steps[i - 1]["id"], steps[i]["id"]
                deps.append(
                    {"id": f"dep_{base}_{i}", "kaynak": a, "hedef": b, "proje": project["id"], "tarih": _stamp()}
                )
            write("bagimliliklar", deps)
        return {"ok": True, "proje": project["id"]}
    raise ValueError("islem")


RADAR_ROUTE = "/api/v2/radar-tepki"
REACTIONS = ("izle", "begen", "atla", "itiraz", "geri")  # watch, useful, skip (reason required), dispute, undo


def radar_react(req: dict[str, Any], read: Any, write: Any) -> dict[str, Any]:
    """The person's answer to a Radar card; it tunes their Radar profile (RADAR-3 4.2, 5.2). Nothing is deleted."""
    kind, rid = str(req.get("tur", "")), str(req.get("id", ""))[:80]
    if kind not in REACTIONS or not rid:
        raise ValueError("tepki")
    why = str(req.get("neden", "")).strip()[:300]
    if kind in ("atla", "itiraz") and len(why) < 3:
        raise ValueError("neden")  # a skip or a dispute without a reason teaches the profile nothing
    settings = read("ayarlar_v2", {}) or {}
    prof = dict(settings.get("radar_profil") or {})
    cards = dict(prof.get("tepkiler") or {})
    if kind == "geri":
        old = cards.pop(rid, None)
        if old:
            prof.setdefault("gecmis", []).append({**old, "id": rid, "geri_alindi": _stamp()})
    else:
        cards[rid] = {"tur": kind, "neden": why, "baslik": str(req.get("baslik", ""))[:200], "tarih": _stamp()}
    prof["tepkiler"] = cards
    settings["radar_profil"] = prof
    write("ayarlar_v2", settings)
    return {"ok": True, "tepkiler": cards}


def handle(
    method: str, path: str, req: dict[str, Any], read: Any, write: Any, actor: dict[str, Any] | None = None
) -> tuple[int, Any] | None:
    """Routes for server.py: /api/v2/kurallarim and /api/v2/radar-tepki; None for any other path."""
    if path == TEMPLATE_ROUTE:
        if method == "GET":
            return 200, templates(read)
        if (actor or {}).get("kind") == "agent":
            return 403, {"ok": False, "hata": "insan"}
        try:
            return 200, template_change(req, read, write)
        except KeyError:
            return 404, {"ok": False, "hata": "yok"}
        except ValueError as e:
            return 400, {"ok": False, "hata": str(e)}
    if path == RADAR_ROUTE:
        if method == "GET":
            return 200, {
                "ok": True,
                "tepkiler": ((read("ayarlar_v2", {}) or {}).get("radar_profil") or {}).get("tepkiler", {}),
            }
        if (actor or {}).get("kind") == "agent":
            return 403, {"ok": False, "hata": "insan"}
        try:
            return 200, radar_react(req, read, write)
        except ValueError as e:
            return 400, {"ok": False, "hata": str(e)}
    if path != ROUTE:
        return None
    if method == "GET":
        return 200, view(read)
    if method != "POST":
        return 405, {"ok": False}
    if (actor or {}).get("kind") == "agent" and req.get("islem") != "onizle":
        return 403, {"ok": False, "hata": "insan"}  # an agent may preview, only a person changes rules
    try:
        return 200, change(req, read, write)
    except KeyError:
        return 404, {"ok": False, "hata": "yok"}
    except ValueError as e:
        return 400, {"ok": False, "hata": str(e)}
