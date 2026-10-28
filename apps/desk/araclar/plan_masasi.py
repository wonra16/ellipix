# ruff: noqa: E501  (the schema is one data row per line)
"""Plan desk, product copy: the card schema, the model-free card check and the owner's "to do" rows.

Source: the owner's plan desk tool (20 Oct), rewritten for the product: no subprocess, no model call, no personal
paths or names. In the product the plan is filled by the user's own agent through MCP (`plan_create` with the
`make_plan` prompt); this module checks what the agent sends and turns it into rows for the person.
Words that the person sees come from the screen's translation files; this file stays English ASCII.
"""

from __future__ import annotations

import json
import re
from typing import Any

# The card an agent fills (make_plan prompt). "owner" items are made by the person (with a help box),
# "agent" items by the person's own agent or a local pipeline.
SCHEMA: dict[str, Any] = {
    "title": "short name in the person's language",
    "dream": {"clean": "2-4 sentences", "feeling": "what the viewer feels", "why_watch": "", "why_share": "", "why_follow": "", "hook_line": ""},
    "master_prompt": "English brief: logline, world rule, tone, format, constraints",
    "style": {"visual_language": "", "references": ["real-world reference"], "palette": ["name #hex"], "light": "", "camera": "", "avoid": [""], "style_block": "English STYLE block appended to every prompt"},
    "characters": [{"name": "", "look": "", "fixed_marker": "", "prompt": "English reference-sheet prompt"}],
    "edit": {"seconds": 0, "ratio": "9:16", "hook_2s": "", "scenes": [{"no": 1, "sec": "0-2", "role": "hook|setup|close-up|reaction|detail|impact|ending", "what": "", "camera": "", "sound": "", "cut": "", "items": ["K01"]}], "sound_music": "", "ending": ""},
    "items": [{"id": "K01", "what": "", "who": "owner|agent", "tool": "", "model": "", "prompt": "English, copy-ready", "negative": "", "settings": {"ratio": "", "seconds": "", "seed": "", "reference": ""}, "expected": "", "file_name": "K01.png", "cost": "free (daily limit) | paid: ...", "tries": "2-3", "help_box": {"steps": ["2-5 steps"], "output": "", "where": "", "pitfall": "", "time": "5 min"}}],
    "risks": ["where it breaks + precaution"],
    "sources": ["link"],
}  # fmt: skip

PAID_RE = re.compile(r"\b(paid|credit|subscription|\$|tl)\b|" + chr(0x20BA), re.I)
FREE_RE = re.compile(r"\b(free|0 tl|daily free)\b", re.I)


def json_extract(text: str) -> dict[str, Any]:
    """First complete JSON object in a model's answer (code fences and a preface are allowed)."""
    t = str(text or "").strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", t, re.S)
    if m:
        t = m.group(1)
    i = t.find("{")
    if i < 0:
        raise ValueError("no JSON object")
    depth, in_str, esc = 0, False, False
    for j in range(i, len(t)):
        c = t[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                out = json.loads(t[i : j + 1])
                if not isinstance(out, dict):
                    raise ValueError("not an object")
                return out
    raise ValueError("JSON is cut off")


def help_box_ok(box: Any) -> str:
    if not isinstance(box, dict):
        return "help box missing"
    steps = [s for s in box.get("steps") or [] if str(s).strip()]
    if not 2 <= len(steps) <= 5:
        return "help box needs 2-5 steps"
    if not str(box.get("output", "")).strip():
        return "help box needs the expected output"
    return ""


def check(card: dict[str, Any]) -> list[str]:
    """Model-free check of an agent's card. Fixes what can be fixed (ids, who, paid flag); returns the rest."""
    issues: list[str] = []
    for f in ("dream", "master_prompt", "style", "edit", "items"):
        if not card.get(f):
            issues.append(f"{f} missing")
    d = card.get("dream") or {}
    for f in ("clean", "feeling", "why_watch", "why_share", "why_follow"):
        if not str(d.get(f, "")).strip():
            issues.append(f"dream.{f} missing")
    ed = card.get("edit") or {}
    scenes = ed.get("scenes") or []
    if not scenes:
        issues.append("edit.scenes empty")
    if not str(ed.get("hook_2s", "")).strip():
        issues.append("edit.hook_2s missing")
    seen: set[str] = set()
    ids = []
    for n, it in enumerate(card.get("items") or []):
        it.setdefault("id", f"K{n + 1:02d}")
        if it["id"] in seen:
            it["id"] = f"{it['id']}-{n + 1}"
        seen.add(it["id"])
        ids.append(it["id"])
        it["who"] = "agent" if str(it.get("who", "")).lower().startswith("ag") else "owner"
        if it["who"] == "owner" and not str(it.get("prompt", "")).strip():
            issues.append(f"{it['id']}: no prompt")
        if not str(it.get("tool", "")).strip():
            issues.append(f"{it['id']}: no tool")
        if it["who"] == "owner":
            why = help_box_ok(it.get("help_box"))
            if why:
                issues.append(f"{it['id']}: {why}")
        cost = str(it.get("cost", ""))
        it["paid"] = bool(PAID_RE.search(cost)) and not FREE_RE.search(cost)
    for s in scenes:  # every scene's items are on the list
        for ref in s.get("items") or []:
            if ref not in ids:
                issues.append(f"scene {s.get('no')}: item {ref} is not on the list")
    for it in card.get("items") or []:
        p = str(it.get("prompt", ""))
        if re.search(r"\b(epic|stunning|masterpiece|8k)\b", p, re.I):
            issues.append(f"{it['id']}: empty adjectives in the prompt (use lens, light source, concrete detail)")
    return issues


def owner_rows(plans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rows for the person's list: plans waiting for answers, and approved plans with owner items left."""
    rows: list[dict[str, Any]] = []
    for p in plans:
        if p.get("durum") == "soru":
            rows.append({"plan": p["id"], "kind": "questions", "count": len(p.get("sorular") or [])})
        elif p.get("durum") == "acildi":
            done = p.get("malzeme_durum") or {}
            card = ((p.get("surumler") or [{}])[-1]).get("kart") or {}
            left = [
                it
                for it in card.get("items") or []
                if it.get("who") == "owner" and (done.get(it["id"]) or {}).get("durum") not in ("yapildi", "atla")
            ]
            if left:  # one row per plan: the next item and how many are left
                rows.append(
                    {
                        "plan": p["id"],
                        "kind": "make",
                        "item": left[0]["id"],
                        "left": len(left),
                        "help_box": left[0].get("help_box"),
                    }
                )
    return rows
