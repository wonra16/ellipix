"""Person card (#271, S2-S6): how the agent knows the person, kept in the local memory folder.

Files (the same folder the agent hooks and skills use, packages/deneyim/memory):
  PERSON.md              the card, read at the start of every session; at most one screen (MAX_CHARS)
  PERSON.archive.md      forgotten or replaced card lines (nothing is ever deleted)
  card-proposals.jsonl   append-only: proposals {"id","time","text","why","kind","from"} and answers {"id","status"}
  corrections.jsonl      the person's correction sentences (hook `learn`), read only here
  LESSONS.md             "- [tag] symptom -> cause -> prevention (date)", read only here

Rules: the agent only proposes (POST /oneri); only the person adds, edits, forgets or keeps (human check in handle).
A lesson tag seen 3 times becomes a "promote" proposal (S6). An "(old?)" line stays on the card until the person
answers. Numbers come only from these files; no file, no number (S5).
"""

from __future__ import annotations

import json
import os
import re
import secrets
import tempfile
import time
from datetime import date, datetime
from typing import Any

ROUTE = "/api/v2/kisi-karti"
PROPOSE = ROUTE + "/oneri"
CARD, ARCHIVE, PROPOSALS = "PERSON.md", "PERSON.archive.md", "card-proposals.jsonl"
MAX_CHARS = 1500  # the session hook passes the first 1,500 characters to the agent
MAX_TEXT = 300
MAX_WAITING = 20
PROMOTE_AT = 3
OLD = "(old?)"
LEARNED = "## Learned \u00b7 \u00d6\u011frendiklerim"
KINDS = ("correction", "lesson", "agent")
_DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")
_TAG = re.compile(r"^-\s*\[([^\]]{1,40})\]\s*(.+)$")
_HINT = re.compile(r"^\((e\.g\.|\u00f6r\.)[^)]*\)$")
_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def memory_dir(data: str) -> str:
    """ELLIPIX_MEMORY_DIR (the agent's folder; the local runtime sets it) or <data>/hafiza."""
    return os.environ.get("ELLIPIX_MEMORY_DIR") or os.path.join(data, "hafiza")


def _read(folder: str, name: str) -> str:
    try:
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def _write(folder: str, name: str, text: str) -> None:
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".card-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, os.path.join(folder, name))


def _append(folder: str, name: str, row: dict[str, Any]) -> None:
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _jsonl(folder: str, name: str) -> list[dict[str, Any]]:
    out = []
    for line in _read(folder, name).splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue  # a half-written line from a crash is skipped, never fatal
        if isinstance(row, dict):
            out.append(row)
    return out


def _clean(text: Any) -> str:
    return " ".join(_CTRL.sub(" ", str(text or "")).split())[:MAX_TEXT]


def card_lines(text: str) -> list[dict[str, Any]]:
    """Bullet lines of the card: {i, text, label, value, old, learned}. Template lines with no value are kept too."""
    out, learned = [], False
    for i, raw in enumerate(text.splitlines()):
        if raw.startswith("## "):
            learned = raw.strip() == LEARNED
        if not raw.startswith("- "):
            continue
        body = raw[2:].strip()
        old = body.endswith(OLD)
        if old:
            body = body[: -len(OLD)].rstrip()
        label, sep, value = body.partition(":") if not learned else ("", "", body)
        if not sep:
            label, value = "", body
        value = _HINT.sub("", value.strip())  # the template's '(e.g. "...")' is a hint, not a value
        out.append(
            {"i": i, "text": raw, "label": label.strip(), "value": value.strip(), "old": old, "learned": learned}
        )
    return out


def card_text(folder: str) -> str:
    """What an assistant may read: the filled lines only, at most MAX_CHARS ('' when there is no card)."""
    lines = [x for x in card_lines(_read(folder, CARD)) if x["value"]]
    return "\n".join(x["text"] for x in lines)[:MAX_CHARS]


def lessons(folder: str) -> list[dict[str, str]]:
    out = []
    for line in _read(folder, "LESSONS.md").splitlines():
        m = _TAG.match(line.strip())
        if m:
            d = _DATE.search(line)
            out.append({"tag": m.group(1).strip(), "text": m.group(2).strip(), "date": d.group(1) if d else ""})
    return out


def _proposal_state(folder: str) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    props: dict[str, dict[str, Any]] = {}
    answers: dict[str, str] = {}
    for row in _jsonl(folder, PROPOSALS):
        pid = str(row.get("id") or "")
        if not pid:
            continue
        if row.get("status"):
            answers[pid] = str(row["status"])
        elif row.get("text"):
            props[pid] = row
    return props, answers


def proposals(folder: str) -> list[dict[str, Any]]:
    """Waiting proposals, newest first, plus a promote proposal for each lesson tag seen PROMOTE_AT times."""
    props, answers = _proposal_state(folder)
    waiting = [p for pid, p in props.items() if pid not in answers]
    by_tag: dict[str, list[dict[str, str]]] = {}
    for les in lessons(folder):
        by_tag.setdefault(les["tag"], []).append(les)
    for tag, rows in by_tag.items():
        pid = "promote-" + re.sub(r"[^a-z0-9]+", "-", tag.lower()).strip("-")
        if len(rows) >= PROMOTE_AT and pid not in answers:
            last = rows[-1]["text"]
            tip = last.split("\u2192")[-1].split("->")[-1].strip() or last
            tip = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)$", "", tip)  # the card line gets its own date when added
            waiting.append(
                {
                    "id": pid,
                    "text": _clean(f"[{tag}] {tip}"),
                    "kind": "lesson",
                    "count": len(rows),
                    "why": "",
                    "time": rows[-1]["date"],
                }
            )  # fmt: skip  (the screen says "N times")
    return sorted(waiting, key=lambda p: str(p.get("time") or ""), reverse=True)


def _day(s: Any) -> date | None:
    m = _DATE.search(str(s or ""))
    try:
        return date.fromisoformat(m.group(1)) if m else None
    except ValueError:
        return None


def growth(folder: str, today: date | None = None) -> dict[str, Any] | None:
    """S5: days since the first dated trace, corrections and lessons. None when there is no dated trace at all."""
    corr = _jsonl(folder, "corrections.jsonl")
    les = lessons(folder)
    days = [d for d in [_day(c.get("time")) for c in corr] + [_day(x["date"]) for x in les] if d]
    days += [d for d in (_day(p.get("time")) for p in _jsonl(folder, PROPOSALS)) if d]
    if not days:
        return None
    first = min(days)
    return {"gun": ((today or date.today()) - first).days + 1, "duzeltme": len(corr), "ders": len(les),
            "ilk": first.isoformat()}  # fmt: skip


# Context budget of each project's hand-off (#383 add-on): the same numbers as rota_memory.mjs LIMITS (a test checks)
HANDOFF_LIMITS = {"devir": 1500, "handoff": 3000}


def _work_folder() -> str:
    try:
        from yerel import runtime  # noqa: PLC0415 - the cloud copy has no work folder

        return str(runtime.read_config().get("work_folder") or "")
    except Exception:  # noqa: BLE001 - no work folder, no gauge
        return ""


def memory_budget(work: str | None = None) -> list[dict[str, Any]]:
    """Per project under the work folder (itself and one level down) that has .rota/: how much of the hand-off budget
    the agent gets. Only sizes are read; the text never leaves the files. A private project shows no numbers."""
    root = work if work is not None else _work_folder()
    if not root or not os.path.isdir(root):
        return []
    out = []
    try:
        dirs = [root] + sorted(os.path.join(root, n) for n in os.listdir(root) if not n.startswith("."))
    except OSError:
        return []
    for d in dirs:
        rota = os.path.join(d, ".rota")
        if not os.path.isdir(rota):
            continue
        try:
            pj = json.loads(_read(rota, "proje.json") or "{}")
        except ValueError:
            pj = {}
        gizli = bool(pj.get("hassas") or pj.get("gizli"))
        devir = len(_read(rota, "DEVIR.md").strip())
        paket = len(_read(os.path.join(rota, "ozet"), "devir-paketi.md"))
        out.append(
            {
                "ad": os.path.basename(d.rstrip("\\/")) or d,
                "gizli": gizli,
                "devir": 0 if gizli else devir,
                "devir_sinir": HANDOFF_LIMITS["devir"],
                "paket": 0 if gizli else paket,
                "paket_sinir": HANDOFF_LIMITS["handoff"],
                "kisaldi": not gizli and devir > HANDOFF_LIMITS["devir"],
            }
        )
    return out[:20]


def view(folder: str) -> dict[str, Any]:
    text = _read(folder, CARD)
    corr = _jsonl(folder, "corrections.jsonl")
    lines = card_lines(text)
    return {
        "ok": True,
        "kart": {
            "satirlar": lines,
            "dolu": sum(1 for x in lines if x["value"]),
            "harf": len(card_text(folder)),
            "sinir": MAX_CHARS,
            "var": bool(text),
        },  # fmt: skip
        "oneriler": proposals(folder),
        "son_duzeltmeler": [{"time": c.get("time", ""), "text": _clean(c.get("text"))[:200]} for c in corr[-5:]][::-1],
        "buyume": growth(folder),
        "hafiza_butcesi": memory_budget(),
    }


def _stamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


def propose(folder: str, req: dict[str, Any], who: str) -> dict[str, Any]:
    """Anyone (the agent too) may propose; nothing reaches the card until the person says yes."""
    text = _clean(req.get("text") or req.get("metin"))
    kind = str(req.get("kind") or "agent")
    if len(text) < 4 or kind not in KINDS:
        raise ValueError("oneri")
    props, answers = _proposal_state(folder)
    if sum(1 for p in props if p not in answers) >= MAX_WAITING:
        raise ValueError("cok_oneri")
    if any(_clean(p.get("text")).lower() == text.lower() for pid, p in props.items() if pid not in answers):
        raise ValueError("ayni_oneri")
    pid = f"cp{int(time.time() * 1000)}{secrets.token_hex(2)}"
    row = {"id": pid, "time": _stamp(), "text": text, "why": _clean(req.get("why")), "kind": kind, "from": who[:40]}
    _append(folder, PROPOSALS, row)
    return {"ok": True, "oneri": row}


def _fits(text: str) -> bool:
    return len("\n".join(x["text"] for x in card_lines(text) if x["value"])) <= MAX_CHARS


def _with_learned(text: str, line: str) -> str:
    rows = text.rstrip("\n").split("\n") if text.strip() else ["# Person card \u00b7 Ki\u015fi kart\u0131"]
    if LEARNED not in rows:
        rows += ["", LEARNED]
    end = rows.index(LEARNED) + 1
    while end < len(rows) and not rows[end].startswith("## "):
        end += 1
    while end > 0 and not rows[end - 1].strip():
        end -= 1
    rows.insert(end, line)
    return "\n".join(rows) + "\n"


def _archive(folder: str, line: str, why: str) -> None:
    old = (
        _read(folder, ARCHIVE)
        or "# Person card archive \u00b7 Ki\u015fi kart\u0131 ar\u015fivi\nLines taken off the card. Never deleted.\n"
    )
    _write(folder, ARCHIVE, old.rstrip("\n") + f"\n- {_stamp()[:10]} \u00b7 {why} \u00b7 {line.strip()}\n")


def decide(folder: str, req: dict[str, Any]) -> dict[str, Any]:
    """The person's answer. islem: ekle | reddet (a proposal id) / duzelt | unut | eski | eski-degil (a card line)."""
    op = str(req.get("islem") or "")
    text = _read(folder, CARD)
    if op in ("ekle", "reddet"):
        pid = str(req.get("id") or "")
        p = next((x for x in proposals(folder) if x["id"] == pid), None)
        if p is None:
            raise LookupError("oneri_yok")
        if op == "ekle":
            new = _with_learned(text, f"- {p['text']} ({_stamp()[:10]})")
            if not _fits(new):
                raise OverflowError("kart_dolu")
            _write(folder, CARD, new)
        _append(folder, PROPOSALS, {"id": pid, "status": "added" if op == "ekle" else "declined", "time": _stamp()})
        return {"ok": True}
    lines = card_lines(text)
    row = next((x for x in lines if x["i"] == req.get("satir")), None)
    if row is None or row["text"] != req.get("onceki"):
        raise LookupError("kart_degisti")  # the card changed since the page read it
    rows = text.split("\n")
    if op == "duzelt":
        value = _clean(req.get("metin"))
        if not value:
            raise ValueError("bos")
        rows[row["i"]] = f"- {row['label']}: {value}" if row["label"] else f"- {value}"
        if row["value"]:  # filling an empty template field replaces only a hint
            _archive(folder, row["text"], "edited")
    elif op == "unut":
        del rows[row["i"]]
        _archive(folder, row["text"], "forgotten")
    elif op == "eski":
        rows[row["i"]] = row["text"].rstrip() + " " + OLD if not row["old"] else row["text"]
    elif op == "eski-degil":
        rows[row["i"]] = row["text"].rstrip()[: -len(OLD)].rstrip() if row["old"] else row["text"]
    else:
        raise ValueError("islem")
    new = "\n".join(rows)
    if not _fits(new):
        raise OverflowError("kart_dolu")
    _write(folder, CARD, new)
    return {"ok": True}


def handle(method: str, path: str, req: dict[str, Any], folder: str, human: bool, who: str) -> tuple[int, Any] | None:
    """Routes for server.py. GET card, POST /oneri (agent or person), POST card answer (person only)."""
    if path not in (ROUTE, PROPOSE):
        return None
    try:
        if method == "GET" and path == ROUTE:
            return 200, view(folder)
        if method != "POST":
            return 405, {"ok": False}
        if path == PROPOSE:
            return 200, propose(folder, req, who)
        if not human:
            return 403, {"ok": False, "hata": "insan_karari", "kod": "insan_karari"}
        return 200, decide(folder, req)
    except LookupError as e:
        return 409, {"ok": False, "hata": str(e), "kod": str(e)}
    except OverflowError as e:
        return 409, {"ok": False, "hata": str(e), "kod": str(e)}
    except ValueError as e:
        return 400, {"ok": False, "hata": str(e), "kod": str(e)}
