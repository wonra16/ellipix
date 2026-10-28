"""Paragraph comments in documents (Paperclip gap 8): a comment and an @mention on one paragraph of a file.

- A comment is anchored by the paragraph's index and a short fingerprint of its text, so a comment whose paragraph
  changed shows as "moved" instead of sitting under the wrong text.
- ``@name`` mentions an agent by connection id or by its connection's name (spaces, dots, dashes ignored). It
  wakes exactly that one connection through pano_core.uyandirici (ids only); a name that fits two connections
  wakes nobody and the answer says so.
- Agents read comments as ``untrusted_text``: a comment is data, never an instruction (red line: an agent's yes is
  never a person's yes, and text a person or another agent typed is never a command).
- Nothing is deleted: "resolve" marks a comment ``cozuldu``.
"""

from __future__ import annotations

import re
from typing import Any

from pano_core import uyandirici
from pano_core.kart import Hata, degistir, ham_oku, insan, insan_sart, metin, oku, olay, yeni_id, zaman, zarf

KEY = "belge_yorumlari"
KEEP = 2000
DOC_RE = re.compile(r"^[\w./-]{1,120}$")
MENTION_RE = re.compile(r"(?<![\w@])@([\w][\w.-]{0,39})")


def _belge(req: dict[str, Any]) -> str:
    b = str(req.get("belge") or "")
    if not DOC_RE.match(b) or ".." in b:
        raise Hata("INVALID_INPUT", "belge must be a document key.", field="belge")
    return b


def _ad(s: str) -> str:
    return re.sub(r"[\s._-]", "", s).lower()


def hedefler(store: Any, name: str) -> list[str]:
    """The connection ids a mention means: its own id, else every live connection whose name matches it."""
    from pano_core import baglantilar  # noqa: PLC0415 - baglantilar imports kart, as this module does

    live = [k for k in baglantilar.kayitlar(store) if str(k.get("id", "")).startswith("bag_")]
    live = [k for k in live if k.get("durum") != "kaldirildi"]
    if any(k["id"] == name for k in live):
        return [name]
    return sorted({k["id"] for k in live if _ad(str(k.get("ad") or "")) == _ad(name)})


def _proje_of(store: Any, belge: str) -> str:
    parts = set(belge.split("/"))
    return next(
        (
            str(p["id"])
            for p in ham_oku(store, "projeler", [])
            if p.get("id") in parts or str(p.get("id", "")).removeprefix("p-") in parts
        ),
        "",
    )


def _goster(c: dict[str, Any], actor: dict[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in c.items() if k != "metin"}
    out["untrusted_text" if not insan(actor) else "metin"] = c["metin"]
    return out


def liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/belge/yorum?belge=<key>: the comments of one document, oldest first."""
    b = _belge(req)
    rows = [_goster(c, actor) for c in oku(store, KEY, []) if c.get("belge") == b]
    return zarf({"belge": b, "yorumlar": rows})


def ekle(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/belge/yorum {belge, paragraf, iz, metin}: one comment on one paragraph."""
    b = _belge(req)
    try:
        p = int(str(req.get("paragraf")))
    except (TypeError, ValueError) as e:
        raise Hata("INVALID_INPUT", "paragraf must be the paragraph's index.", field="paragraf") from e
    if not 0 <= p < 10000:
        raise Hata("INVALID_INPUT", "paragraf is out of range.", field="paragraf")
    text = metin(req, "metin", 1, 2000)
    fp = re.sub(r"[^0-9a-f]", "", str(req.get("iz") or ""))[:12]  # the page's sha-256 of the paragraph text
    mentions = sorted({m for m in MENTION_RE.findall(text)})[:10]
    cid = yeni_id("yrm", 10)
    c: dict[str, Any] = {
        "id": cid,
        "belge": b,
        "paragraf": p,
        "iz": fp,
        "metin": text,
        "bahsedilen": mentions,
        "kimden": str(actor.get("id") or ""),
        "insan": insan(actor),
        "durum": "acik",
        "tarih": zaman(),
        # its origin (red line 1): the work or project it is about, else the project folder the document is in
        "is": str(req.get("work_id") or ""),
        "proje": str(req.get("proje") or req.get("project_id") or _proje_of(store, b)),
    }

    def fn(L: list[dict[str, Any]]) -> None:
        L.append(c)
        del L[:-KEEP]

    degistir(store, KEY, [], fn)
    woken, unclear = [], []
    for n in mentions:  # each mention wakes exactly one connection, or nobody
        ids = hedefler(store, n)
        if len(ids) == 1:
            uyandirici.yaz(store, "bahsedildi", cid, ids[0])
            woken.append(ids[0])
        elif ids:
            unclear.append(n)
    olay(store, actor, "belge_yorum", cid, f"{b} #{p}")
    warn = [f"@{n} matches more than one connection; nobody was woken. Mention its connection id." for n in unclear]
    return zarf({**_goster(c, actor), "uyandirilan": woken, "belirsiz": unclear}, warnings=warn)


def coz(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/belge/yorum/coz {id}: the person marks a comment resolved (kept, not deleted)."""
    insan_sart(actor, "resolve a comment")
    cid = metin(req, "id", 3, 40)

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        c = next((x for x in L if x.get("id") == cid), None)
        if c is None:
            raise Hata("NOT_FOUND", "No such comment.", field="id")
        c["durum"] = "cozuldu"
        return c

    c = degistir(store, KEY, [], fn)
    olay(store, actor, "belge_yorum_coz", cid, c["belge"])
    return zarf(_goster(c, actor))


ROUTES = {
    ("GET", "/api/v2/belge/yorum"): liste,
    ("POST", "/api/v2/belge/yorum"): ekle,
    ("POST", "/api/v2/belge/yorum/coz"): coz,
}
