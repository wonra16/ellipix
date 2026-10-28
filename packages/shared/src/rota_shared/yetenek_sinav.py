"""Router exam (pillar 2): does the picker put a right card in its first 3 for real pack steps?

    python -m rota_shared.yetenek_sinav [--kartlar packages/yetenek/kartlar.json] [--sinav packages/yetenek/sinav.json]
                                        [--paketler packages/ustalik]

The exam (packages/yetenek/sinav.json) names a pack step; its text, tags, sectors and stage come from the pack, so the
exam follows the packs. A question may replace the text or tags for one part of a step. Exit 1 under the target.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from rota_shared import paket, yetenek

ROOT = Path(__file__).resolve().parents[4]
ILK = 3


def sorular(sinav: dict[str, Any], paketler: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Each question as the picker's input plus the expected ids. A missing pack or step is an error, not a skip."""
    out = []
    for no, s in enumerate(sinav["sorular"], 1):
        pk = paketler[s["paket"]]
        a = next(x for x in pk["adimlar"] if x["id"] == s["adim"])
        out.append(
            {
                "no": no,
                "ref": f"{s['paket']}/{s['adim']}",
                "metin": s.get("metin") or a["ad"],
                "etiketler": list(s["etiketler"] if "etiketler" in s else a.get("yetenek") or []),
                "sektorler": list(pk["sektorler"]),
                "asama": a["asama"],
                "beklenen": list(s["beklenen"]),
            }
        )
    return out


def puanla(kartlar: list[dict[str, Any]], sinav: dict[str, Any], paketler: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """{oran, isabet, toplam, hedef, kacan: [{no, ref, metin, beklenen, ilk3}]}."""
    ids = {k["id"] for k in kartlar}
    kacan, isabet = [], 0
    qs = sorular(sinav, paketler)
    for q in qs:
        bilinmeyen = [b for b in q["beklenen"] if b not in ids]
        if bilinmeyen:
            raise ValueError(f"exam {q['no']}: unknown card {bilinmeyen}")
        got = [k["id"] for k in yetenek.sec(kartlar, q["metin"], q["etiketler"], q["sektorler"], q["asama"])[:ILK]]
        if set(got) & set(q["beklenen"]):
            isabet += 1
        else:
            kacan.append({k: q[k] for k in ("no", "ref", "metin", "beklenen")} | {"ilk3": got})
    return {
        "oran": isabet / len(qs),
        "isabet": isabet,
        "toplam": len(qs),
        "hedef": float(sinav["hedef"]),
        "kacan": kacan,
    }


def calistir(kartlar_yol: Path, sinav_yol: Path, paket_kok: Path) -> dict[str, Any]:
    paketler, _ = paket.yukle(paket_kok)
    return puanla(yetenek.yukle(kartlar_yol), json.loads(sinav_yol.read_text(encoding="utf-8")), paketler)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kartlar", default=str(ROOT / "packages" / "yetenek" / "kartlar.json"))
    ap.add_argument("--sinav", default=str(ROOT / "packages" / "yetenek" / "sinav.json"))
    ap.add_argument("--paketler", default=str(ROOT / "packages" / "ustalik"))
    a = ap.parse_args(argv)
    r = calistir(Path(a.kartlar), Path(a.sinav), Path(a.paketler))
    for k in r["kacan"]:
        print(f"miss {k['no']:>2} {k['ref']:<24} {k['metin'][:40]!r} first 3: {k['ilk3']}")
    print(f"{r['isabet']}/{r['toplam']} = {r['oran']:.0%} (target {r['hedef']:.0%})")
    return 0 if r["oran"] >= r["hedef"] else 1


if __name__ == "__main__":
    sys.exit(main())
