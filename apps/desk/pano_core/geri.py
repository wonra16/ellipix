"""One-step undo of exactly what one request wrote (Tur 11 I5).

The record is captured at the write site (kart.degistir), per item and per field: the old and new content of that one
write, not a version diff around the whole request. So a person's edit that lands in between (paid production and the
Google routes let go of the desk lock) is never part of the agent's record, and undoing the agent never removes it.
Undo refuses, naming the item, when a later change touched the same field; it never overwrites silently.
"""

from __future__ import annotations

import contextvars
import copy
from typing import Any

# the work log and the idempotency keys are an audit trail: never rolled back (I6)
DEFTER = frozenset({"calisma_gunlugu", "tekrar_anahtarlari"})

KAYIT: contextvars.ContextVar[list[dict[str, Any]] | None] = contextvars.ContextVar("rota_geri_kayit", default=None)


class ZatenGeriAlindi(Exception):
    """This change was undone already; undoing it again changes nothing."""


class Degisti(Exception):
    """A later change touched what the undo would put back."""

    def __init__(self, ad: str, oge: str) -> None:
        super().__init__(f"{ad}: {oge}")
        self.ad, self.oge = ad, oge


def _id_list(v: Any) -> bool:
    if not isinstance(v, list) or not all(isinstance(x, dict) and "id" in x for x in v):
        return False
    return len({str(x["id"]) for x in v}) == len(v)


def fark(once: Any, sonra: Any, yol: list[Any] | None = None) -> list[dict[str, Any]]:
    """Leaves that changed: {yol, once?, sonra?, sira?}; a missing once/sonra key means "was not there"."""
    yol = yol or []
    if once == sonra:
        return []
    if isinstance(once, dict) and isinstance(sonra, dict):
        out: list[dict[str, Any]] = []
        for k in [*once, *(k for k in sonra if k not in once)]:
            if k not in sonra:
                out.append({"yol": [*yol, k], "once": once[k]})
            elif k not in once:
                out.append({"yol": [*yol, k], "sonra": sonra[k]})
            else:
                out += fark(once[k], sonra[k], [*yol, k])
        return out
    if _id_list(once) and _id_list(sonra) and (once or sonra):
        eski = {str(x["id"]): (i, x) for i, x in enumerate(once)}
        yeni = {str(x["id"]): x for x in sonra}
        out = []
        for i, x in eski.values():
            key = {"id": x["id"]}
            if str(x["id"]) not in yeni:
                out.append({"yol": [*yol, key], "once": x, "sira": i})
            else:
                out += fark(x, yeni[str(x["id"])], [*yol, key])
        out += [{"yol": [*yol, {"id": x["id"]}], "sonra": x} for k, x in yeni.items() if k not in eski]
        return out
    return [{"yol": yol, "once": once, "sonra": sonra}]


def yakala(ad: str, once: Any, sonra: Any, surum: Any) -> None:
    """Called by the write site after a successful write, while a request records its undo."""
    rec = KAYIT.get()
    if rec is None or ad in DEFTER:
        return
    if leaves := fark(once, sonra):
        rec.append({"ad": ad, "surum": surum, "degisim": leaves})


def _ad(yol: list[Any], kok: Any) -> str:
    """The person-readable name of the item a path points at (title, else id, else the field)."""
    cur, name = kok, ""
    for p in yol:
        if isinstance(p, dict):
            cur = (
                next((x for x in cur if isinstance(x, dict) and x.get("id") == p["id"]), {})
                if isinstance(cur, list)
                else {}
            )
            name = str(cur.get("baslik") or cur.get("ad") or p["id"])
        else:
            cur = cur.get(p) if isinstance(cur, dict) else None
            name = name or str(p)
    return name or "?"


def _yer(kok: Any, yol: list[Any]) -> tuple[Any, Any]:
    """(parent, key) of a path; key is an index for a list item (None when the item is not there)."""
    cur = kok
    for p in yol[:-1]:
        if isinstance(p, dict):
            cur = (
                next((x for x in cur if isinstance(x, dict) and x.get("id") == p["id"]), None)
                if isinstance(cur, list)
                else None
            )
        else:
            cur = cur.get(p) if isinstance(cur, dict) else None
        if cur is None:
            return None, None
    last = yol[-1]
    if isinstance(last, dict):
        if not isinstance(cur, list):
            return None, None
        return cur, next((i for i, x in enumerate(cur) if isinstance(x, dict) and x.get("id") == last["id"]), None)
    return (cur, last) if isinstance(cur, dict) else (None, None)


_YOK = object()


def geri_koy(ad: str, data: Any, degisim: list[dict[str, Any]]) -> Any:
    """Put one write's leaves back onto the current content; raises Degisti when a leaf moved on since."""
    data = copy.deepcopy(data)
    for leaf in reversed(degisim):
        yol = leaf["yol"]
        if not yol:  # the whole collection was one value
            if data != leaf.get("sonra"):
                raise Degisti(ad, ad)
            data = copy.deepcopy(leaf.get("once"))
            continue
        parent, key = _yer(data, yol)
        if parent is None:
            raise Degisti(ad, _ad(yol, data))
        if isinstance(parent, list):
            now = _YOK if key is None else parent[key]
        else:
            now = parent.get(key, _YOK)
        if now != leaf.get("sonra", _YOK):
            raise Degisti(ad, _ad(yol, data))
        if "once" not in leaf:  # the write added it: take it out
            del parent[key]
        elif isinstance(parent, list):
            if key is None:
                parent.insert(min(int(leaf.get("sira", len(parent))), len(parent)), copy.deepcopy(leaf["once"]))
            else:
                parent[key] = copy.deepcopy(leaf["once"])
        else:
            parent[key] = copy.deepcopy(leaf["once"])
    return data


if __name__ == "__main__":  # self-check: an agent's card, a person's edit in between, undo keeps the person's edit
    a = [{"id": "k1", "baslik": "eski", "durum": "a"}]
    b = [*copy.deepcopy(a), {"id": "k2", "baslik": "ajan"}]
    b[0]["durum"] = "b"
    leaves = fark(a, b)
    person = copy.deepcopy(b)
    person[0]["baslik"] = "kisinin"
    got = geri_koy("kartlar", person, leaves)
    assert got == [{"id": "k1", "baslik": "kisinin", "durum": "a"}], got
    person[0]["durum"] = "c"
    try:
        geri_koy("kartlar", person, leaves)
        raise AssertionError("must refuse")
    except Degisti as e:
        assert e.oge == "kisinin"
