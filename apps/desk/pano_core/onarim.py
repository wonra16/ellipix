"""Repair Book v0 (repair_match, V-4.19): error text + environment -> one repair card, without a model.

- The error text is masked again on the server (user folders, keys, e-mail) before anything is matched or stored.
- Matching is regex + platform + client, with negative signatures; two equal candidates -> a telling diagnosis step.
- The agent gets ONE step at a time. Diagnosis steps only read. A high-risk step is never given to the agent: it goes
  to the person as a "How do I do this?" box; records that need a person get no agent step at all.
- Forbidden fixes (turning TLS off, skipping permissions, curl | sh, admin for everything) are never returned.
- Two failed steps -> handoff (stricter than the work card's three: a wrong repair changes the system).
- Unknown errors are stored masked so the book can grow (ONARIM sec. 3.6).
"""

from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from typing import Any

from pano_core.kart import Hata, adim, degistir, m, metin, oku, olay, yeni_id, zaman, zarf

TOHUM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "veri_tohum", "onarim.json")
MAX_REPAIR_ATTEMPTS = 2
FORBIDDEN_RE = re.compile(
    r"(verify\s*=\s*False|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*0|--trusted-host|dangerously-skip-permissions|"
    r"curl[^|\n]*\|\s*(ba)?sh|Unrestricted\s+-Scope\s+LocalMachine|spctl\s+--master-disable|disable (the )?firewall|"
    r"disable TLS|run everything as administrator)",
    re.I,
)
MASKS = (
    (re.compile(r"([A-Za-z]:\\+Users\\+)[^\\/\s'\"]+"), r"\1<user>"),
    (re.compile(r"(/(?:Users|home)/)[^/\s'\"]+"), r"\1<user>"),
    (
        re.compile(
            r"\b(sk-[A-Za-z0-9_-]{8,}|AIza[0-9A-Za-z_-]{20,}|rota_[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9-]{10,})"
        ),
        "<key>",
    ),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "<email>"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/-]{8,}"), r"\1<token>"),
)


@lru_cache(maxsize=1)
def kitap() -> dict[str, Any]:
    with open(TOHUM, encoding="utf-8") as f:
        return json.load(f)


def maskele(text: str) -> str:
    for rx, sub in MASKS:
        text = rx.sub(sub, text)
    return text


def _istemci(c: str) -> str:
    c = c.lower().replace("-", "_").replace(" ", "_")
    return {"claude": "claude_code", "claudecode": "claude_code"}.get(c, c)


def eslestir(error_text: str, os_: str, client: str) -> list[tuple[int, dict[str, Any]]]:
    t = maskele(error_text)
    cl = _istemci(client)
    out = []
    for r in kitap()["kayitlar"]:
        if "hepsi" not in r["platform"] and os_ not in r["platform"]:
            continue
        if "hepsi" not in r["istemci"] and cl not in r["istemci"]:
            continue
        if any(re.search(n, t, re.I) for n in r["imza"].get("negatif", [])):
            continue
        hits = sum(1 for rx in r["imza"]["hata_metni_regex"] if re.search(rx, t, re.I))
        if hits:
            score = hits * 10 + (2 if "hepsi" not in r["platform"] else 0) + (1 if "hepsi" not in r["istemci"] else 0)
            out.append((score, r))
    return sorted(out, key=lambda x: -x[0])


def _adimlar(r: dict[str, Any], os_: str) -> list[dict[str, Any]]:
    st = []
    for t in r["teshis"]:
        cmd = t["cmd"].get(os_) or t["cmd"].get("hepsi") or next(iter(t["cmd"].values()))
        st.append(
            {
                "id": t["id"],
                "kind": "diagnose",
                "instruction": f"Read-only check: {cmd}. Send the raw output.",
                "risk": "dusuk",
            }
        )
    for c in r["cozum"]:
        if FORBIDDEN_RE.search(c["talimat_en"]):
            continue  # a forbidden fix never becomes a step, even if the data were edited
        st.append(
            {
                "id": c["id"],
                "kind": "fix",
                "instruction": c["talimat_en"],
                "title_tr": c["talimat_tr"],
                "risk": c["risk"],
                "undo": c.get("geri_al"),
            }
        )
    st.append(
        {
            "id": "v1",
            "kind": "verify",
            "instruction": f"Verify: {r['dogrulama']['cmd']}. Send the raw output.",
            "risk": "dusuk",
        }
    )
    return st


def _kutu(s: dict[str, Any]) -> dict[str, Any]:
    return {
        "nasil": [s.get("title_tr") or s["instruction"], m("onarim_bitince")],
        "cikti": m("onarim_cikti"),
        "yer": "-",
        "zorluk": m("onarim_zorluk"),
        "sure": "5 dk",
    }


def _ver(card: dict[str, Any]) -> dict[str, Any]:
    """The next step for the agent; high-risk or person-only steps become the person's box instead."""
    while card["i"] < len(card["steps"]):
        s = card["steps"][card["i"]]
        if card["person_only"] and s["kind"] == "fix" or s["risk"] == "yuksek":
            card.setdefault("person_boxes", []).append({"step": s["id"], "box": _kutu(s)})
            card["i"] += 1
            continue
        out = {k: v for k, v in s.items() if k in ("id", "kind", "instruction", "risk", "undo")}
        out.update(step_id=f"s{card['i'] + 1}", attempt_token=card["id"])  # MCP step_submit shape
        return out
    return {"id": None, "kind": "done"}


def repair_match(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    raw = metin(req, "error_text", 1, 2000)
    env = req.get("env") or {}
    os_ = env.get("os")
    if os_ not in ("windows", "macos", "linux"):
        raise Hata("INVALID_INPUT", "env.os must be windows, macos or linux.", field="env.os")
    client = str(env.get("client", ""))[:40]
    masked = maskele(raw)
    m = eslestir(raw, os_, client)
    if not m:
        rec = {
            "id": yeni_id("unk", 8),
            "tarih": zaman(),
            "text": masked[:600],
            "os": os_,
            "client": client,
            "context": req.get("context"),
        }
        if not req.get("_gizli"):
            degistir(store, "onarim_bilinmeyen", [], lambda L: L.append(rec))
        olay(store, actor, "repair_unknown", rec["id"], masked[:100])
        return zarf(
            {"match": "unknown"},
            next_step=adim(
                "work_handoff",
                "Not in the repair book: hand over with the exact error.",
                work_id=str(req.get("work_id", "")),
            ),
        )
    if len(m) > 1 and m[0][0] == m[1][0]:
        a, b = m[0][1], m[1][1]
        return zarf(
            {
                "match": "ambiguous",
                "candidates": [{"id": r["id"], "title": r["title_en"]} for r in (a, b)],
                "telling_step": _adimlar(a, os_)[0],
            },
            next_step=adim(
                "repair_match",
                "Run the read-only check, then send its output with the error.",
                error_text=masked[:200],
                env=env,
            ),
        )
    r = m[0][1]
    card = {
        "id": yeni_id("rep", 10),
        "record": r["id"],
        "steps": _adimlar(r, os_),
        "i": 0,
        "failures": 0,
        "person_only": r["seviye"]["insan_gerekir"],
        "durum": "acik",
        "tarih": zaman(),
        "ajan": actor.get("id"),
        "error_regex": r["imza"]["hata_metni_regex"],
    }
    first = _ver(card)
    degistir(store, "onarim_kartlari", [], lambda L: L.append(card))
    olay(store, actor, "repair_match", card["id"], f"{r['id']} {r['title_en'][:60]}")
    st = r["istatistik"]
    return zarf(
        {
            "record": {
                "id": r["id"],
                "title": r["title_en"],
                "title_tr": r["baslik_tr"],
                "level": r["seviye"]["kendi_kendine"],
                "success_rate": (st["basari_toplam"] / st["eslesme"]) if st["eslesme"] else None,
            },
            "card_id": card["id"],
            "step": first,
            "person_boxes": card.get("person_boxes", []),
            "person_only": card["person_only"],
            "max_attempts": MAX_REPAIR_ATTEMPTS,
        },
        next_step=_sonraki(card["id"], first) if first["id"] else None,
    )


def onarim_adim(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The agent reports one step's raw output. Verify passes only if the original error is gone."""
    cid = metin(req, "card_id", 3, 40)
    out_text = maskele(metin(req, "output", 1, 4000))
    res: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        card = next((c for c in L if c["id"] == cid), None)
        if not card:
            raise Hata("NOT_FOUND", f"No repair card {cid}.", field="card_id")
        if card["durum"] != "acik":
            raise Hata("INVALID_INPUT", f"This repair card is {card['durum']}.", field="card_id")
        s = card["steps"][card["i"]]
        if s["kind"] == "verify":
            still = any(re.search(rx, out_text, re.I) for rx in card["error_regex"])
            if still:
                card["failures"] += 1
                if card["failures"] >= MAX_REPAIR_ATTEMPTS:
                    card["durum"] = "devir"
                    res.update(verdict="escalated", failures=card["failures"])
                    return
                card["i"] = next((n for n, x in enumerate(card["steps"]) if x["kind"] == "fix"), card["i"])
                res.update(verdict="fail", failures=card["failures"], step=_ver(card))
                return
            card["durum"] = "cozuldu"
            res.update(verdict="solved", evidence=out_text[:300])
            return
        card.setdefault("log", []).append({"step": s["id"], "output": out_text[:500], "tarih": zaman()})
        card["i"] += 1
        res.update(verdict="next", step=_ver(card), person_boxes=card.get("person_boxes", []))

    degistir(store, "onarim_kartlari", [], fn)
    olay(store, actor, "repair_step", cid, res["verdict"], sonuc=res["verdict"])
    if res["verdict"] == "escalated":
        return zarf(
            res,
            warnings=[{"code": "ATTEMPTS_EXHAUSTED", "message": "Two failed repair attempts."}],
            next_step=adim(
                "work_handoff",
                "Two failures: hand over with the outputs (stronger role, then the person).",
                work_id=str(req.get("work_id", "")),
            ),
        )
    return zarf(res, next_step=_sonraki(cid, res["step"]) if (res.get("step") or {}).get("id") else None)


def _sonraki(cid: str, step: dict[str, Any]) -> dict[str, Any]:
    why = "Run this one step and send its raw output with step_submit."
    return adim(
        "step_submit", why, card_id=cid, step_id=step["step_id"], attempt_token=cid, output={"output": "<raw output>"}
    )


ROUTES = {
    ("POST", "/api/v2/onarim"): repair_match,
    ("POST", "/api/v2/onarim/adim"): onarim_adim,
}

__all__ = ["ROUTES", "eslestir", "maskele", "oku"]
