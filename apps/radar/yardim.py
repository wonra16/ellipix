"""Search helpers around the free-text box (ARASTIRMA-402 section D, defter #402/4 and /6). Nothing here gates the
search: the box stays free text, "Search as I wrote it" stays one press away, every helper can be ignored.

    examples(field, lang)               -> up to 4 sample questions for an empty box (a click only writes the text)
    follow_ups(words, niyet, yer, lang) -> up to 3 follow-ups under a result; the first is always the trail finder
    preview(words, prof, ...)           -> "how I understood it, how I will search", one line, before the scan
    brief(words, prof, ...)             -> the same as a short brief the person's agent or assistant can use
"""

from __future__ import annotations

import os
from typing import Any

import paths
import quick
import scale

SAMPLES = 4
FOLLOW = 3
IZ = "iz"  # the trail finder's mode name (quick.add / quick.run)


def _data() -> dict[str, Any]:
    return paths.read_json(os.path.join(paths.CODE, "yardim.json"), {})


def _lang(lang: str) -> str:
    return "en" if lang == "en" else "tr"


def examples(field: str, lang: str = "tr") -> list[str]:
    """The field's samples (a field we have none for gets the general ones; never a fixed list for everyone)."""
    d = _data().get("ornek") or {}
    return list((d.get(field) or d.get("_genel") or {}).get(_lang(lang)) or [])[:SAMPLES]


def follow_ups(words: str, niyet: str = "", yer: str = "", lang: str = "tr") -> list[dict[str, str]]:
    """[{metin, mod}]: mod "iz" = run the trail finder on the topic, else the text is written into the box."""
    d, lg = _data().get("takip") or {}, _lang(lang)
    konu = words.strip().splitlines()[0][:120] if words.strip() else ""
    if not konu:
        return []
    out = [{"metin": paths.msg("y_iz", lang, konu=konu), "mod": IZ}]
    for key in (niyet, "_yer" if yer else "", "_genel"):
        t = (d.get(key) or {}).get(lg) if key else None
        if t and len(out) < FOLLOW:
            out.append({"metin": t.format(konu=konu, yer=yer), "mod": ""})
    return out


def _names(kind: str, lang: str) -> dict[str, str]:
    return ((_data().get("ad") or {}).get(kind) or {}).get(_lang(lang)) or {}


def preview(
    words: str, prof: dict[str, Any], niyet: str = "", hedef: dict[str, Any] | None = None, lang: str = "tr"
) -> dict[str, Any]:
    """quick.plan in words: {metin, niyet, tazelik, kaynaklar, yer, meslek_siteleri, aynen}. Offline, no network."""
    p = quick.plan(words, prof, niyet, hedef)
    kinds, taz, ny = _names("kaynak", lang), _names("tazelik", lang), _names("niyet", lang)
    src = ", ".join(kinds.get(k, k) for k in p["kaynaklar"])
    key = "y_onizle_aynen" if p["aynen"] else "y_onizle" if p["niyet"] else "y_onizle_notr"
    text = paths.msg(
        key, lang, niyet=ny.get(p["niyet"], p["niyet"]), tazelik=taz.get(p["tazelik"], p["tazelik"]), kaynak=src
    )
    if p["yer"]:
        text += " " + paths.msg("y_onizle_yer", lang, yer=p["yer"])
    return {"metin": text, **{k: p[k] for k in ("niyet", "tazelik", "kaynaklar", "yer", "meslek_siteleri", "aynen")}}


def brief(
    words: str, prof: dict[str, Any], niyet: str = "", hedef: dict[str, Any] | None = None, lang: str = "tr"
) -> str:
    """A short brief (markdown) for the person's own agent or assistant: what was asked, as written, what we
    understood, how the Radar would search, and the rules that come with it (#402)."""
    hedef = hedef or {}
    pv = preview(words, prof, niyet, hedef, lang)
    if not pv["niyet"] and not pv["aynen"]:
        u = scale.understand(words, context=scale.context_intents(prof, hedef))
        ny = _names("niyet", lang)
        pv["sor"] = ", ".join(ny.get(n, n) for n in u["secenekler"])
    rows = [
        paths.msg("y_brif_baslik", lang),
        paths.msg("y_brif_soru", lang, soru=words.strip()[:600]),
        paths.msg("y_brif_plan", lang, plan=pv["metin"]),
    ]
    if pv.get("sor"):
        rows.append(paths.msg("y_brif_sor", lang, secenek=pv["sor"]))
    if pv["meslek_siteleri"]:
        rows.append(paths.msg("y_brif_site", lang, site=", ".join(pv["meslek_siteleri"][:8])))
    for k in ("amac", "zaman_bicim", "bildigin"):
        if hedef.get(k):
            rows.append(paths.msg("y_brif_" + k, lang, v=str(hedef[k])[:200]))
    rows.append(paths.msg("y_brif_kural", lang))
    return "\n".join(rows)


def helpers(
    words: str, prof: dict[str, Any], niyet: str = "", hedef: dict[str, Any] | None = None, lang: str = "tr"
) -> dict[str, Any]:
    """What the screen shows around the box: samples while it is empty, the preview and the brief once it is not."""
    if not words.strip():
        return {"ornek": examples(scale.profession(prof, hedef), lang)}
    return {"onizleme": preview(words, prof, niyet, hedef, lang), "brif": brief(words, prof, niyet, hedef, lang)}
