"""Tur 3 layout lint (TUR3-DUZEN-SISTEMI §3.2, PR 1): hand-written px values and @media blocks in the desk's CSS.

Every new size should come from the tokens in sade.css (--kap-*, --b-*, --y-*, --yuvarlak*, --kenar), so the counts
below may only go down. The ceiling is the count at PR 1; lower it when a PR removes values (the run prints the new
numbers). Raising it needs a reason in the PR text.

    python apps/desk/tests/duzen_lint.py      # prints counts, exit 1 when a ceiling is passed
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
# file -> (px values, @media blocks) at Tur 3 PR 1
TAVAN = {
    "ortak.css": (770, 23),
    "sade.css": (558, 7),
    "tuval.css": (1277, 4),  # Tur 16: exact px moved to the --b-* tokens; 600 / 900 / 1200 + reduced motion
    "bolumler/proje.css": (206, 1),
}
PX = re.compile(r"(?<![\w-])\d*\.?\d+px\b")
MEDIA = re.compile(r"@media\b")
YORUM = re.compile(r"/\*.*?\*/", re.S)


def say(ad: str) -> tuple[int, int]:
    css = YORUM.sub("", (WEB / ad).read_text(encoding="utf-8"))
    return len(PX.findall(css)), len(MEDIA.findall(css))


def denetle() -> list[str]:
    hata = []
    for ad, (px_tavan, media_tavan) in TAVAN.items():
        px, media = say(ad)
        if px > px_tavan:
            hata.append(
                f"{ad}: {px} elle yazılmış px > tavan {px_tavan} (token kullan: sade.css --b-*, --y-*, --kap-*)"
            )
        if media > media_tavan:
            hata.append(f"{ad}: {media} @media > tavan {media_tavan} (kırılma noktaları yalnız 600 / 900 / 1200)")
    return hata


if __name__ == "__main__":
    for ad in TAVAN:
        print(ad, *say(ad))
    h = denetle()
    print("\n".join(h) or "tamam")
    sys.exit(1 if h else 0)
