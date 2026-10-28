"""Evidence re-check and the dispute flow (review_recheck, V-8.21; ONARIM sec. 2).

When the person says a result is wrong, the agent calls review_recheck instead of defending the result.
The check is model-free first (evidence present, valid, seal intact); only an unclear case needs a second model
from another provider or the person. A second dispute on the same target always goes to the person.
An apology/acceptance text cannot be written on a disputed target without a recheck id (RECHECK_REQUIRED), and
the text itself cannot deny, claim "done" without evidence or blame the user (the three bans, ONARIM sec. 2.7).
"""

from __future__ import annotations

import re
from typing import Any

from pano_core.kart import (
    Hata,
    _kanit_dogrula,
    _kanit_gecerli,
    _proje_kok,
    adim,
    bitti_kaniti,
    degistir,
    kanit_kalibi,
    m,
    metin,
    oku,
    olay,
    sha256_json,
    yeni_id,
    zaman,
    zarf,
)

BLAME_RE = re.compile(
    "(" + m("suclama_kaliplari") + ")",
    re.I,
)


def _is_kontrol(k: dict[str, Any], kok: Any = None) -> tuple[str, list[dict[str, Any]], list[str]]:
    parts, evidence = [], []
    ids = {o["id"]: o["metin"] for o in k.get("olcutler", [])}
    ev = {e["criterion_id"]: e for e in k.get("kanitlar", [])}
    bad = 0
    for cid, text in ids.items():
        e = ev.get(cid)
        # the file is hashed again now: a file changed or gone since the delivery is "ours wrong" (T16 item 4)
        why = (
            (_kanit_gecerli(e) or _kanit_dogrula(e, text, kok, kanit_kalibi(k, cid), bitti_kaniti(k)))
            if e
            else "no evidence"
        )
        parts.append({"criterion": text, "ok": not why, "why": why or None})
        if why:
            bad += 1
        else:
            evidence.append(e)
    seal = k.get("muhur")
    if seal and seal.get("sha256") != sha256_json(
        {"id": k["id"], "kanitlar": k.get("kanitlar"), "olcutler": k.get("olcutler")}
    ):
        parts.append({"criterion": "seal", "ok": False, "why": "the evidence changed after acceptance"})
        bad += 1
    if bad:
        return "ours_wrong", parts, evidence
    return ("claim_holds" if evidence else "unclear"), parts, evidence


def review_recheck(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    target = metin(req, "target_id", 3, 40)
    claim = metin(req, "claim", 5, 300)
    words = str(req.get("user_words", ""))[:300]
    onceki = [d for d in oku(store, "itirazlar", []) if d.get("target") == target]
    result, parts, evidence = "unclear", [], []
    if target.startswith(("wrk_", "crd_")):
        k = next((x for x in oku(store, "kartlar", []) if target in (x.get("id"), x.get("card_id"))), None)
        if not k:
            raise Hata("NOT_FOUND", f"No work item {target}.", field="target_id")
        result, parts, evidence = _is_kontrol(k, _proje_kok(store, k["id"]))
    to_person = bool(onceki) or result == "unclear"
    rid = yeni_id("rck", 10)
    rec = {
        "id": rid,
        "target": target,
        "claim": claim,
        "user_words": {"untrusted_text": words, "source": "user"},
        "result": result,
        "parts": parts,
        "tarih": zaman(),
        "kimden": actor.get("id"),
        "sira": len(onceki) + 1,
        "durum": "insanda" if to_person else "acik",
    }
    degistir(store, "itirazlar", [], lambda D: D.append(rec))
    if result == "ours_wrong":
        degistir(
            store,
            "kartlar",
            [],
            lambda L: [
                x.update(durum="review_pending", itiraz=rid) for x in L if target in (x.get("id"), x.get("card_id"))
            ],
        )
    olay(store, actor, "review_recheck", target, f"{result}" + (" -> person" if to_person else ""), sonuc=result)
    sablon = None
    if result == "ours_wrong":
        sablon = {
            "what_happened": m("kabul_ne_oldu", liste="; ".join(p["criterion"] for p in parts if not p["ok"])[:300]),
            "from_whom": "the agent's delivery and our check",
            "what_we_did": "The item is back to review and the evidence is asked again.",
            "your_part": "Nothing; you will see the corrected delivery.",
        }
    nxt = {
        "ours_wrong": "Say plainly what was wrong (use the template), then fix the evidence.",
        "claim_holds": "Show the evidence calmly; do not argue. The person decides.",
        "unclear": "A person (or a second model from another provider) checks it; tell the user that.",
    }[result]
    return zarf(
        {
            "recheck_id": rid,
            "parts": parts,
            "result": result,
            "evidence": evidence,
            "next": nxt,
            "acceptance_template": sablon,
            "to_person": to_person,
        },
        next_step=adim("next_action", "The dispute is recorded with its recheck id.", context="idle"),
    )


def kabul_metni(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """Write the accept/reject text of a disputed result. Needs the recheck id; blame and denial are refused."""
    target = metin(req, "target_id", 3, 40)
    text = metin(req, "text", 10, 1200)
    disputes = [d for d in oku(store, "itirazlar", []) if d.get("target") == target]
    rid = req.get("recheck_id")
    if disputes and not any(d["id"] == rid for d in disputes):
        raise Hata(
            "RECHECK_REQUIRED",
            "This result is disputed: call review_recheck first and pass its recheck_id.",
            field="recheck_id",
            next_step=adim("review_recheck", "Re-check before answering.", target_id=target),
        )
    if BLAME_RE.search(text):
        raise Hata(
            "INVALID_INPUT",
            "The text denies the problem or blames the user; say what happened and what we do.",
            field="text",
        )
    rec = {
        "id": yeni_id("acc", 8),
        "target": target,
        "recheck_id": rid,
        "text": text,
        "tarih": zaman(),
        "kim": actor.get("id"),
    }
    degistir(store, "kabul_metinleri", [], lambda D: D.append(rec))
    olay(store, actor, "kabul_metni", target, text[:120])
    return zarf({"id": rec["id"]})


ROUTES = {
    ("POST", "/api/v2/kanit/itiraz"): review_recheck,
    ("POST", "/api/v2/kanit/kabul-metni"): kabul_metni,
}
