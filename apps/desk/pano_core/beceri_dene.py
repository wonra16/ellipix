"""Skill "Try" button (Paperclip gap 6): run a skill's own checker on sample text and show what it finds.

Only skills with a deterministic checker can be tried: ``human-touch`` (its ``scripts/check.mjs``, run with node
in an empty temp folder, text on stdin) and ``yazi-denetcisi`` (the phrase lists in its ``references/rules.json``).
A try never reads or writes the workspace store: no card, note, ledger line or setting changes. The person may
paste their own text instead of the sample; it is checked and dropped.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from rota_shared import ortam

from pano_core.kart import Hata, metin, zarf

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "packages" / "deneyim" / "skills"
SAMPLES = Path(__file__).resolve().parents[1] / "veri_tohum" / "ornek_alan" / "beceri_ornekleri.json"
PHRASE_RULES = ("banned", "filler", "chat", "authority")
MAX_TEXT = 8000
NODE_TIMEOUT = 15


def _ornekler() -> dict[str, Any]:
    try:
        return {k: v for k, v in json.loads(SAMPLES.read_text(encoding="utf-8")).items() if not k.startswith("_")}
    except (OSError, ValueError):
        return {}


def _node() -> str | None:
    bundled = ROOT / "node" / "node.exe"
    return str(bundled) if bundled.is_file() else shutil.which("node")


def _fold(s: str) -> str:
    """Turkish-aware fold: I/i dotted and dotless all match i."""
    return s.replace(chr(0x130), "i").replace("I", "i").lower().replace(chr(0x131), "i").replace(chr(0x307), "")


def _human_touch(text: str) -> dict[str, Any]:
    node, script = _node(), SKILLS / "human-touch" / "scripts" / "check.mjs"
    if not node or not script.is_file():
        raise Hata("STEP_FAILED", "This copy has no node to run the checker.", status=503)
    with tempfile.TemporaryDirectory() as tmp:  # an empty folder: the checker cannot touch any data file
        r = subprocess.run(  # noqa: S603 - fixed program and script, text only on stdin
            [node, str(script), "-"],
            input=text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=tmp,
            timeout=NODE_TIMEOUT,
            check=False,
            env=ortam.temiz(),  # d9: the checker gets no key of the desk
        )
    if r.returncode != 0:
        raise Hata("STEP_FAILED", "The checker did not run.", status=503)
    out = json.loads(r.stdout)
    return {
        "bulgular": [{"kural": h["id"], "satir": h["line"], "metin": h["match"]} for h in out.get("hits", [])],
        "olcu": {"kelime": out.get("words", 0), "yuz_kelimede": out.get("per_100_words", 0)},
    }


def _yazi_denetcisi(text: str) -> dict[str, Any]:
    rules = json.loads((SKILLS / "yazi-denetcisi" / "references" / "rules.json").read_text(encoding="utf-8"))
    folded = _fold(text)
    found = []
    for lang in ("tr", "en"):
        for rule in PHRASE_RULES:
            spec = rules.get(lang, {}).get(rule) or {}
            for p in spec.get("phrases", []):
                for m in re.finditer(r"(?<!\w)" + re.escape(_fold(p)) + r"\w*", folded):
                    found.append(
                        {"kural": rule, "metin": text[m.start() : m.end()], "oneri": spec.get("suggestion", "")}
                    )
    return {"bulgular": found, "olcu": {"kelime": len(re.findall(r"\w+", text))}}


RUNNERS = {"human-touch": _human_touch, "yazi-denetcisi": _yazi_denetcisi}

# ---- delivery gate (#362 item 3, #406): the desk runs both checkers itself on text meant for a person ----------------
# It never blocks a delivery: it records a score and the "why" line on the card and gives the agent one fix hint.
PROSE_MIN_WORDS = 25  # shortcut: a text evidence item this long is prose for a person; a card kind field would be exact
GATE_MAX_TEXT = 20000
WHY = re.compile(
    r"^\s*[*_]*(Neden b\u00f6yle|Neden bu \u015fekilde|Why this way)[*_]*\s*[:\uff1a]\s*(.+)$",
    re.I | re.M,
)
CLEAN_PER_100 = 2.0  # human-touch weighted tells per 100 words at or under this reads clean


def kapi_metni(evidence: list[Any], ozet: str = "") -> str:
    """The text of a delivery that a person will read: every long text item, plus the card's summary line."""
    parts = [
        str(e.get("value", ""))
        for e in evidence
        if isinstance(e, dict) and e.get("type") == "text" and len(str(e.get("value", "")).split()) >= PROSE_MIN_WORDS
    ]
    if parts and ozet:
        parts.append(ozet)
    return "\n\n".join(parts)[:GATE_MAX_TEXT]


def teslim_kapisi(text: str) -> dict[str, Any] | None:
    """{puan, yuz_kelimede, bulgu, neden, ipucu, olcum}; None when there is no prose for a person in the delivery."""
    if len(text.split()) < PROSE_MIN_WORDS:
        return None
    try:
        ht: dict[str, Any] | None = _human_touch(text)
    except (Hata, OSError, ValueError, subprocess.SubprocessError):
        ht = None  # no node in this copy: the phrase check still runs
    yd = _yazi_denetcisi(text)
    per100 = float(ht["olcu"]["yuz_kelimede"]) if ht else None
    kurallar = sorted({b["kural"] for b in (ht or {}).get("bulgular", [])} | {b["kural"] for b in yd["bulgular"]})
    n = len((ht or {}).get("bulgular", [])) + len(yd["bulgular"])
    # 100 = no tell found; each weighted tell per 100 words costs 10, each stock phrase 5 (a reading aid, not a grade)
    puan = max(0, round(100 - 10 * (per100 or 0) - 5 * len(yd["bulgular"])))
    why = WHY.search(text)
    ipucu = []
    if (per100 or 0) > CLEAN_PER_100 or yd["bulgular"]:
        ipucu.append(
            f"Writing check found {n} candidate tell(s) ({', '.join(kurallar[:6])}): run the human-touch skill "
            "and rewrite those lines, keeping every fact."
        )
    if not why:
        ipucu.append('Add one "Neden b\u00f6yle: ..." / "Why this way: ..." line about the choice you made.')
    return {
        "puan": puan,
        "yuz_kelimede": per100,
        "bulgu": n,
        "kurallar": kurallar,
        "ornek": [b["metin"] for b in ((ht or {}).get("bulgular", []) + yd["bulgular"])][:5],
        "neden": why.group(2).strip()[:200] if why else "",
        "ipucu": ipucu,
        # shortcut (25 Oct): without node only the phrase list runs; the desk install ships node, so this is a dev copy
        "olcum": "iki" if ht else "yalniz_kalip",
    }


def liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/beceri/dene: the skills that can be tried, each with its sample text."""
    s = _ornekler()
    return zarf({"beceriler": [{"id": k, **s[k]} for k in RUNNERS if k in s]})


def dene(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/beceri/dene {beceri, metin?}: the result on the sample (or the pasted text); nothing is saved."""
    sid = str(req.get("beceri") or "")
    if sid not in RUNNERS:
        raise Hata("INVALID_INPUT", f"beceri must be one of {', '.join(RUNNERS)}.", field="beceri")
    own = metin(req, "metin", 0, MAX_TEXT, required=False)
    text = own or (_ornekler().get(sid) or {}).get("ornek", "")
    if not text:
        raise Hata("INVALID_INPUT", "No sample text for this skill.", field="metin")
    return zarf({"beceri": sid, "ornek": not own, **RUNNERS[sid](text)})


ROUTES = {("GET", "/api/v2/beceri/dene"): liste, ("POST", "/api/v2/beceri/dene"): dene}
