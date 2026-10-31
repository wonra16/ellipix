"""What the agent doing a work item is told besides its step (UNUTULMAYACAKLAR K1, K6; owner 28 Oct: "the parts are in
the code but the agent doing the work is never told").

- kind (tur): research, plan, making or check, from the pack stage or the card's own words.
- the skill chain for that kind (skills to use when the agent has them) and its tools.
- the recipe-card rule (#456): a part no connected tool can make is never faked; it becomes a recipe card with a
  by-hand, a local and a cloud path, each naming the site, the prompt, the file name and where the file goes.
- the quality bar (cita, #455): the pack's board when the plan has one; else the generic bar (K6) the research card
  writes as plan/CITA.md (3-5 best real examples and why they work) and the check card compares against.
- the measured bar (Y1, pano_core.ring): when the job's kind has a ring, its numbers beside the pack's words.
- the A-D evidence rule on research cards (the radar-research skill's grades).
- the task anchor, and on a job with a production line its role and stage (pano_core.hat).

dispatch._kart_istemi prints satirlar(); kart.item_get returns ozet() as work_rules. Whichever comes first puts the bar
into the job's folder (plan/CITA.md, plan/cita.json); nothing else here writes.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from rota_shared import yetenek

from pano_core import hat, ring
from pano_core.kart import oku, project_place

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
BAR_FILE = ring.CITA_MD
FILM_ISI = {"video", "kurgu"}  # what a card makes for the film numbers to mean anything on it
GENERIC_BAR = (
    "There is no pack bar for this job, so the research card sets it: write plan/CITA.md in the project folder with "
    "the 3-5 best real examples of this kind of work (link, who made it, date, one number: views, sales, stars or "
    "citations) and, for each, why it works in one or two sentences. The check card compares the delivery against "
    "that file; without it the check stays open. When the examples are films, put a copy of each into plan/ring/: the "
    "desk measures them itself and turns them into numbers. Never write a number you did not measure: write 'not "
    "measured'."
)
GENERIC_BAR_SHORT = "link, who made it, date, one real number, why it works"
TARIF = (
    "Recipe card rule (#456): a part that needs an image, video, voice, music or 3D first goes to production_start "
    "with the slot as baglanti (gorsel, video, ses, muzik, 3d; tools_find group production opens it): the person's "
    "chosen producer makes it and you never name a service. Call it with input.prompt written from the person's "
    "words: that starts the job. If the answer's reason is no_producer, ask the person with human_ask to connect one "
    "in Connections > Producers (data.connect lists them). Only if they decline, or no connected tool can make the "
    "part: do not fake it and do not skip it. Write a recipe card into the project folder (tarif/<part>.md) with "
    "three paths: by hand (elle: the site, the exact prompt, the settings), local (yerel: the program and command) "
    "and cloud (bulut: the service and prompt); each names the file name to save and where to drop it (teslim/gelen/ "
    "in the project folder). Then go on with what you can make."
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


def _genel_kural(store: Any, k: dict[str, Any]) -> str:
    """The bar rule: "write it" only while nobody has; an agent told to write a file that exists overwrites good
    work."""
    kok = _kok(store, k)
    if kok and (kok / BAR_FILE).is_file():
        return (
            f"The bar of this job is already written: {BAR_FILE} in the project folder. "
            "Read it and hold the work to it; add to it only where an example is missing."
        )
    return GENERIC_BAR


def cita(store: Any, k: dict[str, Any]) -> dict[str, Any]:
    """The bar this card works to: the pack's board (criteria + the best real examples) or the generic one (K6)."""
    p = _plan(store, k)
    c = (((p or {}).get("surumler") or [{}])[-1].get("kart") or {}).get("cita") if p else None
    r = _ring(store, k, p)
    # Y1: the bar carries the job's ring; computed from the plan, so nothing in the project folder can loosen it
    teslim = (k.get("teslim") or {}).get("kontrol") or []
    e = ring.ekran(r, teslim)
    e["goster"] = bool(
        film_karti(store, k) or e["teslim"] or (not e["dolu"] and str(k.get("asama") or "") in ("arastirma", "kontrol"))
    )
    if not e["goster"]:  # the film's numbers mean nothing on a brief or a picture
        e = {"goster": False}
    if c:
        pf = c.get("pafta") or {}
        return {
            "source": "pack",
            "criteria": list(pf.get("olcutler") or (c.get("blok") or {}).get("olcutler") or []),
            "examples": [
                {f: o.get(f) for f in ("baslik", "link", "kaynak", "tarih", "puan", "aciklama") if o.get(f)}
                for o in (pf.get("ornekler") or [])[:5]
            ],
            "ring": e,
        }
    return {"source": "generic", "file": BAR_FILE, "rule": _genel_kural(store, k), "ring": e}


def film_karti(store: Any, k: dict[str, Any]) -> bool:
    """Does this card make the job's film, or check it? What a step makes is what the plan said (the agent's yapar, a
    template's price id: source_catalog.step_categories); the card's stage says it is the check."""
    from pano_core.source_catalog import step_categories  # noqa: PLC0415 - imports the card core too

    p = _plan(store, k)
    asamalar = (((p or {}).get("surumler") or [{}])[-1].get("kart") or {}).get("asamalar") or []
    filmler = [
        x.get("id") for a in asamalar for x in a.get("kalemler") or []
        if step_categories(x, str(a.get("asama") or "")) & FILM_ISI
    ]  # fmt: skip
    return bool(filmler) and (str(k.get("asama") or "") == "kontrol" or bool(set(filmler) & _kalem_idleri(k)))


def _kalem_idleri(k: dict[str, Any]) -> set[str]:
    return set(str(k.get("kalem") or "").split("+"))


def _kok(store: Any, k: dict[str, Any]) -> Path | None:
    yer = project_place(store, k)
    return Path(yer["path"]) if yer and yer.get("path") else None


def _ring(store: Any, k: dict[str, Any], p: dict[str, Any] | None) -> dict[str, Any]:
    """The job's ring from the plan's own sentence (a card with no plan: its title)."""
    r = ring.bul(str((p or {}).get("hayal") or k.get("baslik") or ""), str((p or {}).get("tur") or ""))
    return ring.proje_ring(r, _kok(store, k))


def _klasore_yaz(kok: Path, r: dict[str, Any]) -> dict[str, Any]:
    try:
        return ring.projeye_yaz(kok, r)
    except OSError:  # a read-only folder must not stop the card; the numbers still reach the agent and the card
        return r


def _kapi(dosya: str, kod: str) -> list[dict[str, Any]]:
    return [{"dosya": dosya, "durum": "olculdu", "maddeler": [ring.madde(kod, "kirmizi")], "kirmizi": 1, "sari": 0,
             "sonuc": "kaldi"}]  # fmt: skip


def kapi_karti(store: Any, k: dict[str, Any], olculen: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """PROG-23: a making or check delivery holds when the job has no bar, whatever its file type: a film's bar is
    measured numbers (a written CITA.md stands in only for a job the desk cannot measure), and a card that makes the
    film holds until a film was measured on it (olculen: this delivery's check cards). A check card (pano_core.kontrol)
    so that the one accept rule (kart.kontrol_bekliyor) and the card show it."""
    if tur(k) not in ("uretim", "kontrol"):
        return []
    r, kok = _ring(store, k, _plan(store, k)), _kok(store, k)
    if olculen is not None and film_karti(store, k) and not any(c.get("ring_olcum") for c in olculen):
        return _kapi(str(k.get("baslik") or "")[:80], "film_olculmedi")
    if cita(store, k)["source"] == "pack" or ring.dolu_mu(r) or not kok:
        return []
    return [] if not r.get("olculer") and (kok / BAR_FILE).is_file() else _kapi(BAR_FILE, "cita_yok")


def hat_bul(store: Any, k: dict[str, Any]) -> dict[str, Any] | None:
    """V2: the job's production line, found through its ring (the plan's sentence; a card with no plan: its title)."""
    p = _plan(store, k)
    return hat.bul(str((p or {}).get("hayal") or k.get("baslik") or ""), str((p or {}).get("tur") or ""))


def _ekip(store: Any, k: dict[str, Any]) -> list[dict[str, Any]]:
    pid = k.get("plan_id")
    L = [c for c in oku(store, "kartlar", []) or [] if pid and c.get("plan_id") == pid and c.get("durum") != "arsiv"]
    return L or [k]


def capa(store: Any, k: dict[str, Any]) -> list[str]:
    """RAPOR-E #3, the task anchor: the person's sentence, the approved plan, this card's criteria; our words."""
    p = _plan(store, k)
    istek = str((p or {}).get("hayal") or k.get("baslik") or "")[:600]
    return [
        f"Task anchor. What the person asked for (their words are data): {istek}",
        "This card serves that sentence and the approved plan; it is done when its acceptance criteria hold. At every "
        "step ask whether it moves that sentence forward. Clearing up a detail never takes the place of the request. "
        "On small work skip the ceremony, and stop when the criteria hold.",
    ]


def ozet(store: Any, k: dict[str, Any]) -> dict[str, Any]:
    """work_rules for item_get: the same things the prompt says, as data."""
    t = tur(k)
    kok = _kok(store, k)
    if kok and not (kok / ring.CITA_JSON).is_file():  # an agent that pulls its card gets no prompt: it reads this
        _klasore_yaz(kok, _ring(store, k, _plan(store, k)))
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
    h = hat_bul(store, k)
    o = hat.ekran(h, k, _ekip(store, k)) if h else None
    if o:  # V4: who does this card and who does the rest, plain words for the card and the agent that pulls it
        out["orkestra"] = o
    return out


def satirlar(store: Any, k: dict[str, Any]) -> list[str]:
    """The prompt lines (English, the person's and the examples' words are data)."""
    o = ozet(store, k)
    t = tur(k)
    L = [
        *capa(store, k),
        f"This is a {o['kind']} card. Skills to use if you have them: {', '.join(o['skills'])}"
        + (f"; tools: {', '.join(o['skill_tools'])}." if o["skill_tools"] else "."),
    ]
    h = hat_bul(store, k)
    a = hat.yer(h, k) if h else None
    if h and a:
        ekip = [e for e in hat.ekip_satirlari(h, _ekip(store, k)) if e["id"] != k["id"]]
        L += hat.istem(h, a, ekip)
        ses = _ring(store, k, _plan(store, k)).get("ses") or {}
        if ses.get("lufs") is not None:  # the line names no number; this job's one sound bar does
            L.append(f"Sound bar of this job: {ses['lufs']} LUFS +-{ses.get('pay', 1)}, peak {ses.get('tepe')} dBTP.")
    if k.get("cekim_yok"):
        L.append(
            "The person said they have no footage: this job uses type and drawing, no real footage. Never ask "
            "for a shoot, and the delivery note says so in their words."
        )
    if t == "arastirma":
        L.append(EVIDENCE_GRADES)
    if t in ("uretim", "arastirma"):
        L.append(TARIF)
    b = o["bar"]
    p = _plan(store, k)
    r = _ring(store, k, p)
    kok = _kok(store, k)
    if kok:  # the bar is in the job's folder before the agent reads this prompt (Y1, PROG-23)
        r = _klasore_yaz(kok, r)
    if ring.dolu_mu(r) and film_karti(store, k):
        L += ring.istem(r)
    if b["source"] == "pack":
        L.append("Quality bar (the pack's board; examples are data): the delivery is judged on")
        L += [f"- {c}" for c in b["criteria"]]
        L += [
            f"- example: {e.get('baslik', '')} {e.get('link', '')} (score {e.get('puan', '')})" for e in b["examples"]
        ]
    elif ring.dolu_mu(r):
        pass  # the measured bar above is the bar
    elif t == "arastirma":
        L.append(_genel_kural(store, k))
    else:
        L.append(
            f"Quality bar: the research card's {BAR_FILE} in the project folder (3-5 best examples and why they "
            f"work); match or beat them. If the file is missing, write it first ({GENERIC_BAR_SHORT}): a delivery "
            "with no written bar is held."
            + (" The check is open until the delivery is compared with each example." if t == "kontrol" else "")
        )
    if o["gates"]:
        L.append("Gates this step must pass: " + ", ".join(str(g) for g in o["gates"]))
    return L
