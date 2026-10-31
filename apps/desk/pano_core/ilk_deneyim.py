"""First run for a new, empty workspace (WS-4, V-3.20 / S11).

Flow on screen (web/ilk-deneyim.js): goals (8 chips, at most 3) -> "write your dream" -> rule profile ->
Radar starting sources -> who runs the plan (own agent / local model / later) -> the first plan and the first week.

This module is storage-agnostic: the server passes ``read(name, empty)`` and ``write(name, data)`` for the
``veri/<name>.json`` collections. It only ever runs in a workspace with no live project and no finished first run,
so the owner's workspace and the sample workspace never see it.

The starter pack (rule profiles, Radar sources, default rules, first week) is WS-8's ``packages/deneyim/starter``.
The first project's plan is the dream's own plan from WS-2's engine (``pano_core.plan.iskelet``: 6 stages, TL and
time per item, at most 3 questions); without the engine the screen sends a template plan and says so. The first week
stays a separate list. Product words live in data files and in the front-end dictionary (code stays ASCII).
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
STARTER = ROOT / "packages" / "deneyim" / "starter"
SAMPLE_CARDS = Path(__file__).resolve().parents[1] / "veri_tohum" / "ornek_alan" / "ilk_kartlar.json"
# order on the screen: the focus first (#508)
GOALS = ("video", "design", "content", "research", "business", "learning", "software", "other")
RUNNERS = ("agent", "local", "later")
AGENTS = ("claude", "codex", "cursor")  # `ellipix connect --client` names (#273)
MAX_GOALS = 3
ROUTE = "/api/v2/ilk-deneyim"

Read = Callable[[str, Any], Any]
Write = Callable[[str, Any], None]


def starter_json(name: str) -> Any:
    try:
        return json.loads((STARTER / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def first_week(md: str) -> list[dict[str, Any]]:
    """Rows of the first-week table: '| 1 | English step - Turkish step | skill |' -> {day, en, tr, skill}."""
    rows = []
    for line in md.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.fullmatch(r"\d+(-\d+)?", cells[0]):
            continue
        en, _, tr = cells[1].partition(" " + chr(183) + " ")  # middle dot between the two languages
        rows.append({"day": cells[0], "en": en.strip(), "tr": (tr or en).strip(), "skill": cells[2].strip("` ")})
    return rows


def starter_pack() -> dict[str, Any]:
    """Everything the first run offers. Missing files give empty lists (the screen then skips that step)."""
    profiles = (starter_json("rule-profiles.json") or {}).get("profiles", [])
    sources = (starter_json("radar-starter-sources.json") or {}).get("sources", [])
    rules = (starter_json("default-rules.json") or {}).get("rules", [])
    try:
        week = first_week((STARTER / "first-week.md").read_text(encoding="utf-8"))
    except OSError:
        week = []
    claims = (starter_json("evidence.json") or {}).get("claims", [])
    return {
        "profiles": [{"id": p["id"], "name": p["name"], "for": p.get("for", {})} for p in profiles],
        # our own use, each claim checked against our files (scripts/evidence_check.py); sources stay out of the face
        "evidence": [{k: c.get(k) for k in ("id", "agents", "step", "en", "tr")} for c in claims if c.get("checks")],
        "sources": [{k: s.get(k) for k in ("id", "name", "kind", "url", "topics", "lang")} for s in sources],
        "rules": len(rules),
        "first_week": week,
        "kartlar": _sample_cards(),
    }


def _sample_cards() -> dict[str, Any]:
    """5 sample Radar cards and 3 ideas per goal, labelled 'sample' on screen until Radar's first night scan."""
    try:
        data = json.loads(SAMPLE_CARDS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {g: v for g, v in (data.get("hedefler") or {}).items() if g in GOALS}


def is_new(read: Read) -> bool:
    settings = read("ayarlar_v2", {}) or {}
    if (settings.get("ilk_deneyim") or {}).get("bitti"):
        return False
    return not [p for p in read("projeler", []) or [] if p.get("durum") != "arsiv"]


def _engine() -> Any:
    try:
        from pano_core import plan  # WS-2; optional until merged

        return plan
    except ImportError:
        return None


def _stamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


PERSON = ("sen", "sahip")  # the plan engine calls the person "sahip"; project steps call them "sen"
MAX_TEMPLATE = 12


def _template(raw: Any) -> list[dict[str, str]]:
    """Template plan sent by the screen (its own words, in the screen language): [{asama, ne}], at most 12."""
    if not isinstance(raw, list) or len(raw) > MAX_TEMPLATE:
        raise ValueError("sablon")
    out = []
    for x in raw:
        if not isinstance(x, dict) or not str(x.get("ne", "")).strip():
            raise ValueError("sablon")
        out.append({"asama": str(x.get("asama", ""))[:60], "ne": str(x["ne"]).strip()[:160]})
    return out


def _builtin_template(tid: str, lang: str, read: Read) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A built-in project-type template in the screen language and its cards; ({}, []) when none was chosen."""
    if not tid:
        return {}, []
    from pano_core import ayarlar  # noqa: PLC0415 - ayarlar does not import this module

    b = next((x for x in ayarlar.templates(read)["hazir"] if x.get("id") == tid), None) or {}
    t = b.get(lang) or b.get("tr") or {}
    cards = [k for k in t.get("kartlar") or [] if isinstance(k, dict) and k.get("m")]
    return (t, cards) if cards and t.get("sutunlar") else ({}, [])


def plan_steps(dream: str, template: list[dict[str, str]]) -> tuple[list[dict[str, Any]], str, dict[str, Any]]:
    """The dream's own plan as project steps, plus a card for the screen.

    With WS-2's engine: its 6 stages, items with a TL estimate and time, at most 3 questions (source 'engine').
    Without it: the screen's template plan, no prices, and the screen says the engine is not connected ('template').
    """
    base = int(time.time() * 1000)
    steps: list[dict[str, Any]] = []
    engine = _engine()
    if engine is not None:
        sk = engine.iskelet(dream)
        card = sk["kart"]
        stages = []
        for stage in card["asamalar"]:
            items = []
            for item in stage["kalemler"]:
                person = item["kim"] in PERSON and bool(item.get("rehber"))  # no person step without a help box
                step = {"metin": item["ne"], "kim": "sen" if person else "claude", "olcut": item.get("olcut", "")}
                if person:
                    step["rehber"] = item["rehber"]
                steps.append(step)
                est = item.get("tahmin") or {}
                items.append(
                    {
                        "ne": item["ne"],
                        "kim": step["kim"],
                        "tl": est.get("tl"),
                        "arac": item.get("arac", ""),
                        "sure": (item.get("rehber") or {}).get("sure", ""),
                        "olcut": step["olcut"],
                    }
                )
            stages.append({"ad": stage["ad"], "kalemler": items})
        view = {
            "asamalar": stages,
            "toplam": card.get("toplam"),
            "sorular": sk.get("sorular", [])[:3],
            "fiyat": card.get("fiyat_tablosu"),
        }
        source = "engine"
    else:
        groups: dict[str, list[dict[str, Any]]] = {}
        for x in template:
            steps.append({"metin": x["ne"], "kim": "claude"})
            groups.setdefault(x["asama"], []).append({"ne": x["ne"], "kim": "claude", "tl": None, "sure": ""})
        if not steps:  # nothing to show: the dream itself is the agent's first job
            steps.append({"metin": dream[:300], "kim": "claude"})
        view = {"asamalar": [{"ad": k, "kalemler": v} for k, v in groups.items()], "toplam": None, "sorular": []}
        source = "template"
    for i, st in enumerate(steps):
        st.update(id=f"a{base + i}", yapildi=False, olusturma=_stamp())
    return steps, source, view


def _ids(values: Any, allowed: set[str], cap: int) -> list[str]:
    if not isinstance(values, list):
        raise ValueError("liste")
    out = list(dict.fromkeys(str(v) for v in values))
    if len(out) > cap or not set(out) <= allowed:
        raise ValueError("secim")
    return out


NEEDS = ("yerel", "karma", "bulut")


def _device(raw: Any) -> dict[str, Any]:
    """A4: the computer as detected in the browser and corrected by the person (cores, memory, GPU, where to run)."""
    if not isinstance(raw, dict):
        return {}
    need = str(raw.get("ihtiyac", ""))
    try:
        cores = max(1, min(256, int(raw.get("cekirdek") or 0)))
        mem = max(1, min(1024, int(raw.get("bellek_gb") or 0)))
    except (TypeError, ValueError) as e:
        raise ValueError("cihaz") from e
    return {
        "cekirdek": cores,
        "bellek_gb": mem,
        "gpu": str(raw.get("gpu", ""))[:80],
        "ihtiyac": need if need in NEEDS else "",
    }


def finish(req: dict[str, Any], read: Read, write: Write) -> dict[str, Any]:
    """POST: save the first-run answers; with a dream, create the first project and its skeleton plan."""
    if not is_new(read):
        raise PermissionError("ilk_deneyim_bitti")
    pack = starter_pack()
    settings = read("ayarlar_v2", {}) or {}
    record: dict[str, Any] = {"bitti": True, "tarih": _stamp()}
    view: dict[str, Any] | None = None
    if req.get("atla"):
        record["atlandi"] = True
    else:
        dream = str(req.get("hayal", "")).strip()
        if not 8 <= len(dream) <= 4000:
            raise ValueError("hayal")
        runner = str(req.get("yurutucu", "later"))
        if runner not in RUNNERS:
            raise ValueError("yurutucu")
        profile = str(req.get("profil", ""))
        if profile and profile not in {p["id"] for p in pack["profiles"]}:
            raise ValueError("profil")
        agent = str(req.get("ajan") or "") if runner == "agent" else ""
        if agent and agent not in AGENTS:
            raise ValueError("ajan")
        record.update(
            ajan=agent,
            hedefler=_ids(req.get("hedefler", []), set(GOALS), MAX_GOALS),
            profil=profile,
            kaynaklar=_ids(req.get("kaynaklar", []), {s["id"] for s in pack["sources"]}, len(pack["sources"])),
            yurutucu=runner,
            cihaz=_device(req.get("cihaz")),
        )
        tpl, cards = _builtin_template(str(req.get("sablon_id") or ""), str(req.get("dil") or "tr"), read)
        if cards:  # hata avi #9: a chosen project type keeps its own columns and cards on the canvas
            base = int(time.time() * 1000)
            steps = [
                {
                    "id": f"a{base + i}",
                    "metin": str(k["m"])[:500],
                    "kim": "sen",
                    "yapildi": False,
                    "olusturma": _stamp(),
                }
                for i, k in enumerate(cards)
            ]
            groups: dict[str, list[dict[str, Any]]] = {}
            for k in cards:
                col = tpl["sutunlar"][max(0, min(len(tpl["sutunlar"]) - 1, int(k.get("s") or 0)))]
                groups.setdefault(col, []).append({"ne": k["m"], "kim": "sen", "tl": None, "sure": ""})
            source = "sablon:" + str(req.get("sablon_id"))
            view = {"asamalar": [{"ad": a, "kalemler": v} for a, v in groups.items()], "toplam": None, "sorular": []}
        else:
            steps, source, view = plan_steps(dream, _template(req.get("sablon", [])))
        project = {
            "id": f"p-{time.strftime('%Y%m%d%H%M%S')}",
            "ad": dream.split("\n")[0][:90],
            "amac": dream,
            "his": "",
            "durum": "fikir",
            "asama": 1,
            "baslangic": _stamp()[:10],
            "olcut": "",
            "raporlar": [],
            "depo": [],
            "notlar": [],
            "adimlar": steps,
            "ilk_plan": view,
            "kaynak": "ilk-deneyim",
            "sonuc": "",
            "sonuc_notu": "",
            "sonuc_tarih": "",
        }
        projects = read("projeler", []) or []
        projects.append(project)
        write("projeler", projects)
        if cards:
            from pano_core import ayarlar  # noqa: PLC0415 - the same canvas a template gives anywhere else

            canvases = read("tuval", {}) or {}
            canvases[project["id"]] = {"surum": 1, "durum": ayarlar.canvas_layer(tpl, cards, steps)}
            write("tuval", canvases)
        record.update(proje=project["id"], plan=source)
    settings["ilk_deneyim"] = record
    write("ayarlar_v2", settings)
    return {"ok": True, "ilk_deneyim": record, "kart": view}


def handle(method: str, path: str, req: dict[str, Any], read: Read, write: Write) -> tuple[int, Any] | None:
    """Route for server.py: returns (status, body) for /api/v2/ilk-deneyim, None for any other path."""
    if path != ROUTE:
        return None
    if method == "GET":
        return 200, {"ok": True, "yeni": is_new(read), "hedefler": list(GOALS), "paket": starter_pack()}
    if method == "POST":
        try:
            return 200, finish(req, read, write)
        except PermissionError as e:
            return 409, {"ok": False, "hata": str(e)}
        except ValueError as e:
            return 400, {"ok": False, "hata": str(e)}
    return 405, {"ok": False}
