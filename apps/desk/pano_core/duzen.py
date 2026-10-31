"""The person's own edits on old-desk records: a source card in Knowledge, a step in Projects > Flow. Pure list work;
the
server loads, logs and saves. Nothing is deleted: archive and merge keep the record, a moved step keeps its id."""

from __future__ import annotations

from typing import Any

SOURCE_ROUTE = "/api/v2/duzen/kart"
STEP_ROUTE = "/api/v2/duzen/adim"
CARD_FIELDS = {"ad": 200, "link": 500, "ne_icin": 2000, "bolum": 60, "durum": 30}


def edit_source(rows: list[dict[str, Any]], card: dict[str, Any], req: dict[str, Any], stamp: str) -> None:
    """islem: duzenle (the form's fields), arsiv (why), birlestir (into the card named by hedef: id or exact name)."""
    step = req.get("islem")
    if step == "duzenle":
        fields = req.get("alanlar") or {}
        if "ad" in fields and not str(fields["ad"]).strip():
            raise ValueError("ad")
        for k, cap in CARD_FIELDS.items():
            if k in fields:
                card[k] = str(fields[k]).strip()[:cap]
        if "etiketler" in fields:
            card["etiketler"] = [x.strip() for x in str(fields["etiketler"]).split(",") if x.strip()][:20]
    elif step == "arsiv":
        card.update(durum="arsiv", arsiv_tarih=stamp, arsiv_neden=str(req.get("neden") or "")[:500])
    elif step == "birlestir":
        name = str(req.get("hedef") or "").strip().casefold()
        into = next(
            (
                x
                for x in rows
                if x is not card
                and x.get("durum") != "arsiv"
                and name in (str(x.get("id")).casefold(), str(x.get("ad")).strip().casefold())
            ),
            None,
        )
        if into is None:
            raise KeyError(name)
        into.setdefault("notlar", []).extend(card.get("notlar") or [])
        card.update(durum="arsiv", arsiv_tarih=stamp, birlesti=into["id"])
    else:
        raise ValueError("islem")


def edit_step(project: dict[str, Any], target: dict[str, Any] | None, req: dict[str, Any], stamp: str) -> None:
    """islem: duzenle, yukari, asagi, usta (send to the agent), beklet, devam, arsiv, tasi (to the target project)."""
    steps = project.setdefault("adimlar", [])
    a = next(x for x in steps if x.get("id") == req.get("adim"))
    i, step = steps.index(a), req.get("islem")
    if step == "duzenle":
        text = str(req.get("metin", a.get("metin", ""))).strip()[:500]
        if not text:
            raise ValueError("metin")
        a.update(metin=text, kim="sen" if req.get("kim") == "sen" else "claude")
    elif step in ("yukari", "asagi"):
        j = i - 1 if step == "yukari" else i + 1
        if 0 <= j < len(steps):
            steps[i], steps[j] = steps[j], steps[i]
    elif step == "usta":
        a["usta"] = {"durum": "sirada", "tarih": stamp, "neden": "sahibinin karari"}
        if a.get("durum") == "bekletildi":
            a.pop("durum")
    elif step == "beklet":
        a.update(durum="bekletildi", bekletme_tarih=stamp)
        a.pop("usta", None)
    elif step == "devam":
        if a.get("durum") == "bekletildi":
            a.pop("durum")
        a.pop("bekletme_tarih", None)
    elif step == "arsiv":
        a.update(arsiv_tarih=stamp, arsiv_neden=str(req.get("neden") or "")[:500])
        project.setdefault("adimlar_arsiv", []).append(steps.pop(i))
    elif step == "tasi":
        if target is None:
            raise KeyError(req.get("hedef"))
        target.setdefault("adimlar", []).append(steps.pop(i))
    else:
        raise ValueError("islem")
