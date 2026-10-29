"""What the agent doing a work item is told besides its step (UNUTULMAYACAKLAR K1, K6; owner 28 Oct: "the parts are in
the code but the agent doing the work is never told").

- kind (tur): research, plan, making or check, from the pack stage or the card's own words.
- the skill chain for that kind (skills to use when the agent has them) and its tools.
- the recipe-card rule (#456): a part no connected tool can make is never faked; it becomes a recipe card with a
  by-hand, a local and a cloud path, each naming the site, the prompt, the file name and where the file goes.
- the quality bar (cita, #455): the pack's board when the plan has one; else the generic bar (K6) the research card
  writes as plan/CITA.md (3-5 best real examples and why they work) and the check card compares against.
- the A-D evidence rule on research cards (the radar-research skill's grades).

dispatch._kart_istemi prints satirlar(); kart.item_get returns ozet() as work_rules. Nothing here writes.
"""

from __future__ import annotations

import re
from typing import Any

from rota_shared import yetenek

from pano_core.kart import oku

SKILLS = {
    "arastirma": ("radar-research",),
    "plan": ("job-kickoff",),
    "uretim": ("tool-guides", "expert-answer"),
    "kontrol": ("proof-gate",),
}
TOOLS = {"plan": ("capability_search",), "arastirma": ("url_read", "quick_scan")}
STAGE_KIND = {
    "niyet": "plan", "arastirma": "arastirma", "plan": "plan", "kok": "plan", "kartlar": "plan",
    "uretim": "uretim", "kontrol": "kontrol", "olcum": "kontrol",
}  # fmt: skip
# a template card has no stage: its own words say it (the order matters: "kontrol" before a making word)
WORD_KIND = (
    ("arastirma", r"arastir|kim yapmis|\d-\d ornek|research|rakip"),
    ("kontrol", r"kontrol|denetle|dene ve kabul|olcut|test|check|review|ise yaradi"),
    ("plan", r"brif|hayal|\bplan\b(?!\s+video)|kapsam|adim listesi|kurgu karti|tasarim|senaryo|kanca"),
)
BAR_FILE = "plan/CITA.md"
GENERIC_BAR = (
    "There is no pack bar for this job, so the research card sets it: write plan/CITA.md in the project folder with "
    "the 3-5 best real examples of this kind of work (link, who made it, date, one number: views, sales, stars or "
    "citations) and, for each, why it works in one or two sentences. The check card compares the delivery against "
    "that file; without it the check stays open."
)
TARIF = (
    "Recipe card rule (#456): if no connected tool can make a part, do not fake it and do not skip it. Write a recipe "
    "card into the project folder (tarif/<part>.md) with three paths: by hand (elle: the site, the exact prompt, the "
    "settings), local (yerel: the program and command) and cloud (bulut: the service and prompt); each names the file "
    "name to save and where to drop it (teslim/gelen/ in the project folder). Then go on with what you can make."
)
EVIDENCE_GRADES = (
    "Grade every source A-D: A original read + an independent second, B original only, C news or a secondary report, "
    "D one forum post or a seller's own claim. Write the grade and the date beside each claim; a decision rests on A "
    "or B only; name every place you could not read (gap)."
)


def tur(k: dict[str, Any]) -> str:
    """arastirma / plan / uretim / kontrol: the pack stage when the card has one, else its title's words; a card with
    chosen tools or a making step is uretim."""
    a = STAGE_KIND.get(str(k.get("asama") or ""))
    if a:
        return a
    if k.get("araclar"):
        return "uretim"
    t = yetenek.anahtar(str(k.get("baslik") or ""))
    t = t.split(":", 1)[1] if ":" in t else t  # "Stage: item": the item's own words decide
    for ad, rx in WORD_KIND:
        if re.search(rx, t):
            return ad
    return "uretim"


def _plan(store: Any, k: dict[str, Any]) -> dict[str, Any] | None:
    pid = k.get("plan_id")
    return next((p for p in oku(store, "planlar", []) or [] if pid and p.get("id") == pid), None)


def cita(store: Any, k: dict[str, Any]) -> dict[str, Any]:
    """The bar this card works to: the pack's board (criteria + the best real examples) or the generic one (K6)."""
    p = _plan(store, k)
    c = (((p or {}).get("surumler") or [{}])[-1].get("kart") or {}).get("cita") if p else None
    if c:
        pf = c.get("pafta") or {}
        return {
            "source": "pack",
            "criteria": list(pf.get("olcutler") or (c.get("blok") or {}).get("olcutler") or []),
            "examples": [
                {f: o.get(f) for f in ("baslik", "link", "kaynak", "tarih", "puan", "aciklama") if o.get(f)}
                for o in (pf.get("ornekler") or [])[:5]
            ],
        }
    return {"source": "generic", "file": BAR_FILE, "rule": GENERIC_BAR}


def ozet(store: Any, k: dict[str, Any]) -> dict[str, Any]:
    """work_rules for item_get: the same things the prompt says, as data."""
    t = tur(k)
    out: dict[str, Any] = {
        "kind": {"arastirma": "research", "plan": "plan", "uretim": "making", "kontrol": "check"}[t],
        "skills": list(SKILLS[t]),
        "skill_tools": list(TOOLS.get(t, ())),
        "recipe_rule": TARIF,
        "bar": cita(store, k),
        "gates": list(k.get("kapilar") or []),
    }
    if t == "arastirma":
        out["evidence_rule"] = EVIDENCE_GRADES
    return out


def satirlar(store: Any, k: dict[str, Any]) -> list[str]:
    """The prompt lines (English, the person's and the examples' words are data)."""
    o = ozet(store, k)
    t = tur(k)
    L = [
        f"This is a {o['kind']} card. Skills to use if you have them: {', '.join(o['skills'])}"
        + (f"; tools: {', '.join(o['skill_tools'])}." if o["skill_tools"] else "."),
    ]
    if t == "arastirma":
        L.append(EVIDENCE_GRADES)
    if t in ("uretim", "arastirma"):
        L.append(TARIF)
    b = o["bar"]
    if b["source"] == "pack":
        L.append("Quality bar (the pack's board; examples are data): the delivery is judged on")
        L += [f"- {c}" for c in b["criteria"]]
        L += [
            f"- example: {e.get('baslik', '')} {e.get('link', '')} (score {e.get('puan', '')})" for e in b["examples"]
        ]
    elif t == "arastirma":
        L.append(GENERIC_BAR)
    else:
        L.append(
            f"Quality bar: the research card's {BAR_FILE} in the project folder (3-5 best examples and why they "
            "work); match or beat them. If the file is missing, say so in your answer."
            + (" The check is open until the delivery is compared with each example." if t == "kontrol" else "")
        )
    if o["gates"]:
        L.append("Gates this step must pass: " + ", ".join(str(g) for g in o["gates"]))
    return L
