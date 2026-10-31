"""Where new skills come from, and scoring against the person's own past (S6, S7, S8, D-15, T14, H47, K14).

from_card     a finished card becomes a skill draft: its steps, its bar, its delivery as the good example (D-15)
from_archive  a master's folder of text becomes a draft: lines seen in 2+ sources are steps, the same subject with
              different numbers is a conflict for a person to read. shortcut: no model and plain word overlap, so it
              finds repeated wording, not repeated meaning; upgrade when a free model call is reliable here
own_score     post-scorer's method: a draft against this person's own earlier work. Too little history says so;
              nothing unknown is ever scored as zero
channel       /yt-viral's method: each video against the channel's own median, not against the world
candidates    outside lists that went through the security scan (scripts/skill_list_scan.py): candidates only,
              nothing is installed; a card's worth is learned when it is used in work
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from statistics import median
from typing import Any

from pano_core import skill_library as lib
from pano_core.kart import Hata, insan_sart, kart_bul, metin, oku, yeni_id, zaman, zarf

CANDIDATES = Path(__file__).resolve().parents[1] / "veri_tohum" / "skill_candidates.json"
ARCHIVE_SUFFIXES = (".md", ".txt", ".srt", ".vtt")
MAX_FILES = 200
MIN_HISTORY = 5  # post-scorer: fewer earlier works than this and the bands are said to be thin
RULE_LINE = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+(.{12,240})$")
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
WORD = re.compile(r"\w{3,}", re.U)


# ---------------------------------------------------------------- a finished card -> a draft
def from_card(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/skills/from-card {work_id}: "make this a skill": the person edits it after, in the library."""
    insan_sart(actor, "make a skill from a card")
    k = kart_bul(oku(store, "kartlar", []), metin(req, "work_id", 3, 60))
    good = lib._delivery_text(store, k, k.get("kanitlar") or [])
    b = {
        "id": yeni_id("sk", 8),
        "name": str(k.get("baslik") or "")[:60] or "skill",
        "what": "",
        "steps": [str(a.get("talimat") or "")[:400] for a in k.get("adimlar") or [] if a.get("talimat")][
            : lib.MAX_LINES
        ],
        "tools": [str(x.get("ad") or "")[:120] for x in k.get("araclar") or [] if x.get("ad")][:10],
        "bar": [str(c.get("metin") or "")[:400] for c in k.get("olcutler") or [] if c.get("metin")],
        "when": [],
        "examples": {"good": good[:8000], "bad": ""},
        "measure": {},
        "source": "card",
        "from_card": k["id"],
        "at": zaman(),
    }
    b["security"] = lib._scan(b)
    lib._judge(store, b)
    b["status"] = "draft"  # until the person read it: a card's words are not yet a method
    return zarf({"skill": lib._put(store, actor, b)})


# ---------------------------------------------------------------- a master's archive -> a draft + a conflict report
def _rule_lines(text: str) -> list[str]:
    return [m_.group(1).strip() for ln in text.splitlines() if (m_ := RULE_LINE.match(ln))]


def _key(line: str) -> frozenset[str]:
    return frozenset(w for w in WORD.findall(lib._fold(NUMBER.sub(" ", line))))


def draft_from_texts(sources: dict[str, str]) -> dict[str, Any]:
    """{steps, conflicts, sources, lines}: pure, so the method is testable without a folder."""
    groups: dict[frozenset[str], list[tuple[str, str]]] = {}
    for name, text in sources.items():
        for line in _rule_lines(text):
            k = _key(line)
            if len(k) < 2:
                continue
            same = next((g for g in groups if len(g & k) / max(1, len(g | k)) >= 0.6), None)
            groups.setdefault(same or k, []).append((name, line))
    steps, conflicts = [], []
    for rows in groups.values():
        names = {n for n, _ in rows}
        if len(names) < 2:
            continue
        numbers = {tuple(NUMBER.findall(line)) for _, line in rows}
        if len(numbers) > 1:
            conflicts.append([{"source": n, "line": line} for n, line in rows][:6])
        else:
            steps.append(rows[0][1])
    return {"steps": steps[:lib.MAX_LINES], "conflicts": conflicts[:20], "sources": len(sources),
            "lines": sum(len(r) for r in groups.values())}  # fmt: skip


def from_archive(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/skills/from-archive {path, name}: a folder on this computer -> a draft that waits for an expert's
    reading (T14, H47). Text only; it never leaves the draft state by itself."""
    insan_sart(actor, "read an archive")
    folder = Path(metin(req, "path", 3, 400))
    if not folder.is_dir():
        raise Hata("INVALID_INPUT", "That folder does not exist on this computer.", field="path")
    files = [
        f
        for f in sorted(folder.rglob("*"))
        if f.suffix.lower() in ARCHIVE_SUFFIXES and f.is_file() and not f.is_symlink()
    ]
    sources = {f.relative_to(folder).as_posix(): lib._read_file(f) for f in files[:MAX_FILES]}
    d = draft_from_texts(sources)
    b = {
        "id": yeni_id("sk", 8),
        "name": metin(req, "name", 2, 60),
        "what": "",
        "steps": d["steps"],
        "tools": [],
        "bar": [],
        "when": [],
        "examples": {"good": "", "bad": ""},
        "measure": {},
        "source": "archive",
        "archive": {"sources": d["sources"], "lines": d["lines"], "conflicts": d["conflicts"]},
        "at": zaman(),
    }
    b["security"] = lib._scan(b)
    lib._judge(store, b)
    b["status"] = "draft"
    return zarf({"skill": lib._put(store, actor, b)})


# ---------------------------------------------------------------- against the person's own past
def _features(text: str) -> dict[str, float]:
    first = next((ln for ln in text.splitlines() if ln.strip()), "")
    w = text.split()
    return {
        "words": len(w),
        "first_line_words": len(first.split()),
        "sentence_words": round(len(w) / max(1, len(re.findall(r"[.!?\u2026]+", text)) or 1), 1),
        "numbers": len(NUMBER.findall(text)),
        "questions": text.count("?"),
    }


def _band(values: list[float]) -> tuple[float, float, float]:
    s = sorted(values)
    q = max(0, len(s) // 4)
    return s[q], median(s), s[-1 - q]


def own_score(text: str, past: list[str]) -> dict[str, Any]:
    """Each measure against the middle half of the person's own earlier work. score None: too little history."""
    past = [p for p in past if p.strip()]
    if not past:
        return {"sample": 0, "enough": False, "score": None, "rows": []}
    now, old = _features(text), [_features(p) for p in past]
    rows = []
    for f, v in now.items():
        lo, mid, hi = _band([o[f] for o in old])
        rows.append({"measure": f, "value": v, "median": mid, "low": lo, "high": hi, "inside": lo <= v <= hi})
    enough = len(past) >= MIN_HISTORY
    inside = sum(1 for r in rows if r["inside"])
    return {
        "sample": len(past),
        "enough": enough,
        "score": round(100 * inside / len(rows)) if enough else None,
        "rows": rows,
    }


def _accepted_texts(store: Any) -> list[str]:
    out = []
    for k in oku(store, "kartlar", []):
        if k.get("durum") != "bitti":
            continue
        t = lib._delivery_text(store, k, k.get("kanitlar") or [])
        if t:
            out.append(t)
    return out


def own_score_route(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/skills/own-score {text, past?}: past defaults to this person's accepted deliveries."""
    past = req.get("past") if isinstance(req.get("past"), list) else _accepted_texts(store)
    return zarf(own_score(metin(req, "text", 1, lib.MAX_TEXT), [str(p)[: lib.MAX_TEXT] for p in past][:200]))


def channel_report(videos: list[dict[str, Any]]) -> dict[str, Any]:
    """Each video's views over the channel's own median, best first. A view count that is missing is left out, and
    counted, never read as zero."""
    known = [v for v in videos if isinstance(v.get("views"), int) and not isinstance(v.get("views"), bool)]
    if not known:
        return {"videos": 0, "unknown": len(videos), "median": None, "rows": []}
    mid = median(v["views"] for v in known)
    rows = [{"title": str(v.get("title") or "")[:160], "views": v["views"], "ratio": round(v["views"] / mid, 2) if mid
        else None}
            for v in known]  # fmt: skip
    rows.sort(key=lambda r: r["views"], reverse=True)
    return {"videos": len(known), "unknown": len(videos) - len(known), "median": mid, "rows": rows}


def channel_route(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/skills/channel-report {videos: [{title, views}]}."""
    v = req.get("videos")
    if not isinstance(v, list):
        raise Hata("MISSING_FIELD", "videos must be a list.", field="videos")
    return zarf(channel_report([x for x in v if isinstance(x, dict)][:2000]))


# ---------------------------------------------------------------- outside lists
def candidates(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/skills/candidates?q=: what the scanned outside lists offer (20 at a time); opening one is the
    person's
    click."""
    try:
        d = json.loads(CANDIDATES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    rows = d.get("candidates") or []
    q = lib._fold(str(req.get("q") or ""))
    found = [r for r in rows if q in lib._fold(f"{r.get('name')} {r.get('what')} {r.get('section')}")] if q else rows
    return zarf(
        {"candidates": found[:20], "found": len(found), "total": len(rows), "refused": d.get("refused_count") or 0}
    )


ROUTES = {
    ("POST", "/api/v2/skills/from-card"): from_card,
    ("POST", "/api/v2/skills/from-archive"): from_archive,
    ("POST", "/api/v2/skills/own-score"): own_score_route,
    ("POST", "/api/v2/skills/channel-report"): channel_route,
    ("GET", "/api/v2/skills/candidates"): candidates,
}
