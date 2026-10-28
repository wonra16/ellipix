"""Change and status history (#413 item 7, owner 13 Oct) and the meaningful-change rule (#129).

No second log: every row comes from the records the desk already keeps, the change ledger (veri/degisiklikler.jsonl:
the desk's own lines ``{zaman, kim, liste, id, ad, ne, eski, yeni, neden}`` and the work engine's lines
``{id, tarih, kim: {kind, id}, tur, ref, ozet}``) and the live work log (calisma_gunlugu, #108). This module only
sorts each row into what the person asked to see: what changed, what was moved earlier, what was paused or stopped,
what finished, what is half done, who did it (person or agent) and when. Words live on the screen (web/gecmis.js);
here are codes only.

"Matters" (#129: tell the person only about a meaningful change, and mark what changed): a change matters when it
moves the direction of the work or waits on the person, and someone else made it. Routine progress (a step added or
ticked, a note, a claim, a text edit) does not. No timer decides it.
"""

from __future__ import annotations

from typing import Any

STOPPED = ("durduruldu", "arsiv", "tutmadi", "takildi", "devredildi", "atlandi")
FINISHED = ("tuttu", "sonuc_bekleniyor", "bitti", "kabul_bekliyor", "review_pending")
OPEN_CARD = ("calisiyor", "takildi", "kabul_bekliyor", "review_pending", "devredildi")  # started, not finished
# work-engine event kinds (pano_core/kart.py, plan.py) by what they mean for the person
EV_STOP = ("loop", "devral", "takildi_karar", "work_release")
EV_DONE = ("work_submit",)
EV_DECIDE = ("kabul", "karar", "plan_onay", "kare_onay", "onay karti", "onay kart\u0131")
EV_ASK = ("human_ask",)
EV_ROUTINE = ("note_add", "inbox_ack", "privacy", "work_claim", "work_heartbeat", "work_update", "mesaj", "not")
STEP_ROUTINE = ("ad\u0131m", "adim")  # a step added, ticked or un-ticked: progress, not a change of direction
UP = ("yukari", "acil")


def _num(v: Any) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def insan_mi(kim: Any) -> bool:
    if isinstance(kim, dict):
        return kim.get("kind") == "human"
    return str(kim or "").startswith("sen")


def kim_adi(kim: Any) -> str:
    """The agent's id for an agent; "" for the person (the screen shows the profile name there)."""
    if insan_mi(kim):
        return ""
    if isinstance(kim, dict):
        return str(kim.get("id") or "")[:40]
    s = str(kim or "").split(" \u00b7 ")[0]
    return (s[5:] if s.startswith("ajan:") else s.replace("claude", "").strip() or s)[:40]


def tur(r: dict[str, Any]) -> str:
    """degisti | one_alindi | durdu | bitti | karar | soru for one ledger/work-log row."""
    ne = str(r.get("ne") or r.get("tur") or "")
    eski, yeni = str(r.get("eski") or ""), str(r.get("yeni") or r.get("sonuc") or "")
    neden = str(r.get("neden") or "")
    if ne in EV_ASK:
        return "soru"
    if ne in EV_STOP or (ne.startswith("work_") and any(w in ne for w in ("stop", "pause", "cancel", "fail"))):
        return "durdu"
    if ne in EV_DONE or ne == "ad\u0131m yap\u0131ld\u0131":
        return "bitti"
    if ne in EV_DECIDE:
        return "karar"
    if ne in ("durum", "alan") and yeni:
        if yeni in STOPPED:
            return "durdu"
        if yeni in FINISHED:
            return "bitti"
        if eski in STOPPED + ("sirada", "fikir") and yeni == "yapiliyor":
            return "one_alindi"  # started or resumed: the work moved up
        if neden in UP:
            return "one_alindi"
    if ne == "oncelik" and yeni == "acil":
        return "one_alindi"
    if ne == "sira":
        a, b = _num(eski), _num(yeni)
        if a is not None and b is not None:
            return "one_alindi" if b < a else "degisti"
    return "degisti"


def onemli(r: dict[str, Any]) -> bool:
    """#129: meaningful = direction changed or the person is needed, and someone else did it."""
    if insan_mi(r.get("kim")):
        return False
    ne = str(r.get("ne") or r.get("tur") or "")
    if ne in EV_ROUTINE or ne.startswith(STEP_ROUTINE):
        return False
    return tur(r) != "degisti"


def satir(r: dict[str, Any], kaynak: str) -> dict[str, Any]:
    """One row in the screen's shape (old fields kept: zaman, kim, ne, ayrinti, ref)."""
    kim = r.get("kim")
    out = {
        "zaman": r.get("zaman") or r.get("tarih"),
        "kim": kim.get("id") if isinstance(kim, dict) else kim,
        "insan": insan_mi(kim),
        "kim_ad": kim_adi(kim),
        "ne": r.get("ne") or r.get("tur"),
        "ayrinti": str(r.get("yeni") or r.get("ozet") or "")[:200],
        "eski": str(r.get("eski") or "")[:80],
        "yeni": str(r.get("yeni") or r.get("sonuc") or "")[:80],
        "neden": str(r.get("neden") or r.get("reason") or "")[:200],
        "tur": tur(r),
        "onemli": onemli(r),
        "kaynak": kaynak,
    }
    if r.get("ref"):
        out["ref"] = r["ref"]
    if r.get("id") and kaynak == "defter":
        out["proje"] = r["id"]
    return out


def yarim(p: dict[str, Any] | None, cards: list[dict[str, Any]], now: str) -> list[dict[str, Any]]:
    """Half done, from the state now (not a record): a paused project with open steps, a step taken but not ticked,
    a card started and not finished."""
    out: list[dict[str, Any]] = []
    if p:
        steps = [a for a in p.get("adimlar") or [] if isinstance(a, dict) and not a.get("arsiv")]
        acik = [a for a in steps if not a.get("yapildi")]
        if acik and p.get("durum") in ("durduruldu", "yapiliyor") and len(acik) < len(steps):
            when = (p.get("durdurma") or {}).get("tarih") or now
            out.append(_y(when, "sen", "proje", p.get("id"), f"{len(steps) - len(acik)}/{len(steps)}"))
        for a in acik:
            if (a.get("usta") or {}).get("durum") == "alindi":
                out.append(
                    _y(
                        a.get("usta", {}).get("tarih") or now,
                        a.get("kim", "claude"),
                        "adim",
                        a.get("id"),
                        str(a.get("metin", ""))[:120],
                    )
                )
    for k in cards:
        if k.get("durum") in OPEN_CARD:
            when = (k.get("kira") or {}).get("tarih") or k.get("guncelleme") or now
            out.append(
                _y(
                    when,
                    {"kind": "agent", "id": (k.get("kira") or {}).get("ajan") or k.get("kim") or ""},
                    "kart",
                    k.get("id"),
                    str(k.get("baslik", ""))[:120],
                    k.get("durum"),
                )
            )
    return out


def _y(when: Any, kim: Any, what: str, ref: Any, text: str, state: Any = "") -> dict[str, Any]:
    return {
        "zaman": when,
        "kim": kim.get("id") if isinstance(kim, dict) else ("sen" if kim == "sen" else kim),
        "insan": insan_mi(kim) or kim == "sen",
        "kim_ad": "" if kim == "sen" else kim_adi(kim),
        "ne": "yarim_" + what,
        "ayrinti": text,
        "eski": "",
        "yeni": str(state or ""),
        "neden": "",
        "tur": "yarim",
        "onemli": False,
        "kaynak": "durum",
        "ref": ref,
    }


if __name__ == "__main__":  # small self-check: python -I apps/desk/pano_core/gecmis.py
    assert tur({"ne": "durum", "eski": "yapiliyor", "yeni": "durduruldu"}) == "durdu"
    assert tur({"ne": "sira", "eski": "3", "yeni": "1"}) == "one_alindi"
    assert tur({"ne": "durum", "eski": "sirada", "yeni": "yapiliyor"}) == "one_alindi"
    assert tur({"tur": "work_submit"}) == "bitti"
    assert onemli({"tur": "work_submit", "kim": {"kind": "agent", "id": "a"}})
    assert not onemli({"tur": "work_submit", "kim": {"kind": "human", "id": "sen"}})
    assert not onemli({"tur": "note_add", "kim": {"kind": "agent", "id": "a"}})
    assert not onemli({"ne": "ad\u0131m eklendi", "kim": "ajan"})
    assert not onemli({"ne": "ad\u0131m yap\u0131ld\u0131", "kim": "ajan"})
    assert onemli({"ne": "durum", "eski": "yapiliyor", "yeni": "durduruldu", "kim": "ajan:x \u00b7 Ellipix"})
    assert yarim({"id": "p", "durum": "durduruldu", "adimlar": [{"yapildi": True}, {}]}, [], "t")[0]["tur"] == "yarim"
    print("ok")
