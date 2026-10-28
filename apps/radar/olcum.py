"""Offline measurement of the Radar's intent guess and source choice (SIRA-25EKI 6). No network, no data folder.

    python apps/radar/olcum.py          # the table
    python apps/radar/olcum.py --json   # the numbers only

Intent: per request, the guess (scale.understand) against olcum/sorular.json. "dogru" = shown and right;
"yanlis_gosterildi" = shown and wrong (the costly case: the person is not asked); "sordu" = asked, the right intent
among the choices; "kacti" = asked, right intent not offered. Sources: quick.plan for the 5-profession gate.
sorular.json is the tuning set (the cues were written looking at it); sorular_ayri.json was frozen in its own
commit before the Tur 9 cue change (same author: frozen first, not independent).

Profession effect (7c-3): every question once per profession in the dictionary. "secenek" = the field's intents
only join the choices; "hepsi" = an unsure guess that is a field intent is shown; "secili" = only the intents in
rules.json meslek_tahmin are. An intent is kept when, on the tuning set, it turns asked-into-right at least twice as
often as it turns asked-into-WRONG (a wrong shown guess costs more than a saved click); the held-out set checks it.
"""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import collect  # noqa: E402
import paths  # noqa: E402
import quick  # noqa: E402
import scale  # noqa: E402

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "olcum")


def _kind(u: dict[str, Any], niyet: str, want: str) -> str:
    if niyet:
        return "dogru" if niyet == want else "yanlis_gosterildi"
    return "sordu" if not want or want in u["secenekler"] else "kacti"


def intents(name: str = "sorular.json") -> dict[str, Any]:
    rows = paths.read_json(os.path.join(HERE, name), {}).get("sorular", [])
    out: dict[str, Any] = {"dogru": 0, "yanlis_gosterildi": 0, "sordu": 0, "kacti": 0, "tuzak_dogru": 0, "tuzak": 0}
    misses = []
    for r in rows:
        u = scale.understand(r["metin"])
        want = r["beklenen"]
        kind = _kind(u, u["niyet"] if u["goster"] else "", want)
        out[kind] += 1
        if r.get("tuzak"):
            out["tuzak"] += 1
            out["tuzak_dogru"] += kind in ("dogru", "sordu")
        if kind in ("yanlis_gosterildi", "kacti"):
            misses.append({"metin": r["metin"], "beklenen": want, "tahmin": u["niyet"], "goster": u["goster"]})
    out["toplam"] = len(rows)
    out["isabet"] = round((out["dogru"] + out["sordu"]) / max(1, len(rows)), 3)
    out["kacan"] = misses
    return out


def profession_effect(name: str = "sorular.json") -> dict[str, Any]:
    """Each question asked once by each profession in the dictionary, three ways (see the module note)."""
    r = paths.rules()
    rows = paths.read_json(os.path.join(HERE, name), {}).get("sorular", [])
    every = {**r, "meslek_tahmin": [str(n) for n in r.get("niyet") or {}]}
    zero = {"dogru": 0, "yanlis_gosterildi": 0, "sordu": 0, "kacti": 0}
    out: dict[str, Any] = {"secenek": dict(zero), "hepsi": dict(zero), "secili": dict(zero), "niyet": {}}
    for m, spec in (r.get("meslek_kaynak") or {}).items():
        ctx, field = scale.context_intents({"meslek": m}, {}, r), spec.get("niyet") or []
        for q in rows:
            u = scale.understand(q["metin"], r, ctx)
            base = _kind(u, u["niyet"] if u["goster"] else "", q["beklenen"])
            raw = _kind(u, scale.shown(u, field, every), q["beklenen"])
            out["secenek"][base] += 1
            out["hepsi"][raw] += 1
            out["secili"][_kind(u, scale.shown(u, field, r), q["beklenen"])] += 1
            if raw != base:
                g = out["niyet"].setdefault(u["niyet"], [0, 0])
                g[raw != "dogru"] += 1  # [asked -> right, asked -> wrong]
    out["kosu"] = len(rows) * len(r.get("meslek_kaynak") or {})
    return out


def _planned_sites(p: dict[str, Any]) -> list[str]:
    """Every site the plan will search by name: the profession's, plus the official register when "resmi" runs."""
    out = list(p["meslek_siteleri"])
    if "resmi" in p["kaynaklar"]:
        q = collect.official("x", p["yer"])[0]["q"]
        out += re.findall(r"site:(\S+?)[)\s]", q + " ")
    return out


def sources(name: str = "meslekler.json") -> dict[str, Any]:
    """The profession gate on the real path: no intent is given (the guess decides, as in the app). The seed set
    (meslekler.json) was written next to the dictionary; meslekler_ayri.json was not, it is the honest number."""
    rows = paths.read_json(os.path.join(HERE, name), {}).get("kisiler", [])
    res = []
    for r in rows:
        p = quick.plan(r["metin"], r["profil"])
        sites = _planned_sites(p)
        site = any(s in sites for s in r["beklenen_site"])
        kinds = all(k in p["kaynaklar"] for k in r.get("beklenen_kaynak") or [])
        res.append(
            {"ad": r["ad"], "site": site, "kaynak": kinds, "niyet": p["niyet"], "planlanan": p["kaynaklar"],
             "kor": r.get("kor", True)}
        )  # fmt: skip
    ok = sum(x["site"] and x["kaynak"] for x in res)
    blind = [x for x in res if x["kor"]]
    return {
        "gecen": ok,
        "toplam": len(res),
        "kor_gecen": sum(x["site"] and x["kaynak"] for x in blind),
        "kor_toplam": len(blind),
        "olcen": "plan",  # which sites the scan would ask, not whether the results held them
        "kisiler": res,
    }


def main() -> int:
    i, ia, s, h = intents(), intents("sorular_ayri.json"), sources(), sources("meslekler_ayri.json")
    pe, pa = profession_effect(), profession_effect("sorular_ayri.json")
    if "--json" in sys.argv:
        out = {"niyet": i, "niyet_ayri": ia, "meslek_etkisi": pe, "meslek_etkisi_ayri": pa, "kaynak": s}
        print(json.dumps({**out, "kaynak_ayri": h}, ensure_ascii=False, indent=1))
        return 0
    for title, x in (("tuning set (cues written looking at it)", i), ("held-out set (frozen before the cues)", ia)):
        print(f"Intent guess, {title}: {x['toplam']} requests")
        print(f"  shown and right {x['dogru']}, shown and WRONG {x['yanlis_gosterildi']}, asked (right one offered)"
              f" {x['sordu']}, asked (not offered) {x['kacti']}; score {x['isabet']:.0%}")  # fmt: skip
        if x["tuzak"]:
            print(f"  traps handled {x['tuzak_dogru']}/{x['tuzak']}")
        for m in x["kacan"]:
            print(f"  - {m['metin']!r}: want {m['beklenen'] or 'ask'}, got {m['tahmin'] or '-'} shown={m['goster']}")
    for title, x in (("tuning set", pe), ("held-out set", pa)):
        print(f"Profession on an unsure guess, {title} ({x['kosu']} runs: every question x every profession):")
        for k in ("secenek", "hepsi", "secili"):
            c = x[k]
            print(f"  {k:8} right {c['dogru']}, WRONG shown {c['yanlis_gosterildi']}, asked {c['sordu']},"
                  f" not offered {c['kacti']}")  # fmt: skip
        print("  per intent [asked->right, asked->WRONG]:", json.dumps(x["niyet"], sort_keys=True))
    print("Source choice measures PLANNING (which sites the scan would ask), not results.")
    for title, x in (("seed set, written with the dictionary", s), ("held-out set", h)):
        print(f"Source choice, {title}: {x['gecen']}/{x['toplam']} (intent guessed, not given)")
        if x["kor_toplam"] < x["toplam"]:
            print(f"  truly blind (answer not added in the same change): {x['kor_gecen']}/{x['kor_toplam']}")
        for k in x["kisiler"]:
            ok = "ok " if k["site"] and k["kaynak"] else "NO "
            seen = "" if k["kor"] else " (not blind)"
            print(f"  {ok}{k['ad']}{seen}: intent {k['niyet'] or '-'}; {', '.join(k['planlanan'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
