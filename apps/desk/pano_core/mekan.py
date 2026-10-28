"""Floor plan renderer (mekan plani): a production file's top view from data, drawn the way a set reads one.

Conventions of floor-plan tools such as Shot Designer: every camera is a body with a field-of-view cone whose angle
comes from its lens (horizontal angle on a 36 mm wide frame: 2 * atan(18 / mm)), numbered with its shot and lens;
actors are circles at their position per beat (V1, V2 ...) joined by arrows for the way they walk; camera moves are
dashed arrows from the camera; the 180 degree line is a dashed red line with its name; shots that cannot be drawn on
this plan (a tower view, an intertitle, an insert) are off-plan markers in the legend. Labels never overlap and never
leave the plan: each one tries fixed spots around its point (rings, eight directions) and takes the first free one,
with a thin leader line when it had to move away; no randomness, so the same data always gives the same drawing. A
label with no free spot stops the drawing: a plan with a hidden label is never written.

y["mekan"] (metres; x right, y down):
    {"baslik", "alt", "alanlar": [{"ad", "x", "y", "g", "d", "tur": "ic" | "dis" | "yan"}],
     "esyalar": [{"ad", "x", "y", "g", "d", "tur": "esya" | "pencere" | "kapi" | "ayna" | "bitki"}],
     "oyuncular": [{"ad", "renk", "yol": [{"vurus", "planlar": [...], "x", "y"}]}],
     "kameralar": [{"plan", "x", "y", "yon" (degrees, 0 = right, 90 = down), "lens_mm", "menzil" (m),
                    "hareket": [{"x", "y"}]}],
     "cizgi_180": {"x1", "y1", "x2", "y2", "ad"}, "plan_disi": [{"plan", "not"}], "notlar": ["..."]}
"""

from __future__ import annotations

import html
import math
import textwrap
from typing import Any

FILM_GENISLIK_MM = 36.0
PLAN_W, LEJANT_W, KENAR, UST = 760, 300, 24, 70
H_EN_AZ, H_EN_COK = 420, 900  # the page is as tall as the plan or the legend, within these
YAZI = 12  # label font size, px
NOKTA = "\u00b7"
CIZGI = "<line x1='-9' y1='0' x2='9' y2='0'"
_RENK = {"ic": "#f6f1e7", "dis": "#e8efdc", "yan": "#efe8da"}
_ESYA = {"esya": "#d8c3a0", "pencere": "#bcd6e6", "kapi": "#fffdf8", "ayna": "#c9c9c9", "bitki": "#c6d6a8"}
_YONLER = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1))

Kutu = tuple[float, float, float, float]  # x0, y0, x1, y1


def gorus_acisi(lens_mm: float) -> float:
    """Horizontal angle of view in degrees for a lens on a full-frame (36 mm wide) sensor."""
    return math.degrees(2 * math.atan(FILM_GENISLIK_MM / (2 * float(lens_mm))))


def _e(x: Any) -> str:
    return html.escape("" if x is None else str(x))


def kesisir(a: Kutu, b: Kutu) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _genislik(metin: str, boy: int = YAZI) -> float:
    return len(metin) * boy * 0.62 + 6  # a safe upper bound for system-ui at this size


def _no(pid: str) -> str:
    return pid[1:] if pid[:1] == "p" and pid[1:].isdigit() else pid


def _sar(t: str, n: int) -> list[str]:
    return textwrap.wrap(t, n) or [""]


class Cizim:
    """SVG parts plus the boxes a label must not cover (markers and labels already placed)."""

    def __init__(self, sinir: Kutu) -> None:
        self.parca: list[str] = []
        self.engel: list[Kutu] = []
        self.etiketler: list[tuple[str, Kutu]] = []
        self.sinir = sinir

    def etiket(
        self,
        x: float,
        y: float,
        metin: str,
        renk: str = "#1d1915",
        agir: bool = False,
        boy: int = YAZI,
        diger: list[tuple[float, float]] | None = None,
    ) -> Kutu:
        """Place a label near (x, y), or near one of ``diger`` (other points of the same thing), on the first free
        spot; raise when there is none."""
        w, h = _genislik(metin, boy), boy + 4
        s = self.sinir
        for r in (8, 16, 26, 38, 52, 68, 86, 108):
            for (ax, ay), (dx, dy) in ((a, d) for a in [(x, y), *(diger or [])] for d in _YONLER):
                x0 = ax + dx * r - (w if dx < 0 else 0 if dx > 0 else w / 2)
                y0 = ay + dy * r - (h if dy < 0 else 0 if dy > 0 else h / 2)
                k = (x0, y0, x0 + w, y0 + h)
                if k[0] < s[0] or k[1] < s[1] or k[2] > s[2] or k[3] > s[3] or any(kesisir(k, e) for e in self.engel):
                    continue
                self.engel.append(k)
                self.etiketler.append((metin, k))
                if r > 16:  # moved away from its point: a thin leader line says whose label it is
                    lx, ly = min(max(ax, k[0]), k[2]), min(max(ay, k[1]), k[3])
                    self.parca.append(
                        f"<line x1='{ax:.1f}' y1='{ay:.1f}' x2='{lx:.1f}' y2='{ly:.1f}' stroke='{renk}' "
                        "stroke-width='0.8' stroke-opacity='0.7'/>"
                    )
                fw = " font-weight='700'" if agir else ""
                self.parca.append(
                    f"<text x='{x0 + 3:.1f}' y='{y0 + h - 4:.1f}' font-size='{boy}' fill='{renk}'{fw}>"
                    f"{_e(metin)}</text>"
                )
                return k
        raise ValueError(f"no free place for label {metin!r}")


def ciz(m: dict[str, Any], metin: dict[str, str]) -> tuple[str, list[tuple[str, Kutu]]]:
    """(svg, placed labels) of the plan; ``metin`` holds the legend words (yapim_metin.json mekan_*). The labels come
    back so a test can check that none overlap or leave the page and that every shot is there once."""
    alanlar = m.get("alanlar") or []
    xs = [a["x"] for a in alanlar] + [a["x"] + a["g"] for a in alanlar]
    ys = [a["y"] for a in alanlar] + [a["y"] + a["d"] for a in alanlar]
    x0, y0 = min(xs), min(ys)
    olcek = min((PLAN_W - 2 * KENAR) / (max(xs) - x0), (H_EN_COK - UST - 44) / (max(ys) - y0))
    lejant, lejant_son, disi = _lejant(m, metin)
    h = max(UST + (max(ys) - y0) * olcek + 44, lejant_son + 20, H_EN_AZ)

    def P(x: float, y: float) -> tuple[float, float]:
        return KENAR + (x - x0) * olcek, UST + (y - y0) * olcek

    c = Cizim((4, UST - 6, PLAN_W - 4, h - 4))
    c.parca += [
        f"<rect width='{PLAN_W + LEJANT_W}' height='{h:.0f}' fill='#fffdf8'/>",
        f"<rect x='{PLAN_W}' y='0' width='{LEJANT_W}' height='{h:.0f}' fill='#f6f1e7'/>",
        f"<text x='{KENAR}' y='32' font-size='18' font-weight='700' fill='#1d1915'>{_e(m.get('baslik'))}</text>",
        f"<text x='{KENAR}' y='52' font-size='12' fill='#6b6155'>{_e(m.get('alt'))}</text>",
        "<defs><marker id='ok' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto'>"
        "<path d='M0 0 L10 5 L0 10 Z' fill='context-stroke'/></marker></defs>",
    ]
    for a in alanlar:
        px, py = P(a["x"], a["y"])
        cerceve = "4" if a.get("tur", "ic") == "ic" else "2"
        c.parca.append(
            f"<rect x='{px:.1f}' y='{py:.1f}' width='{a['g'] * olcek:.1f}' height='{a['d'] * olcek:.1f}' "
            f"fill='{_RENK.get(a.get('tur', 'ic'), '#f6f1e7')}' stroke='#1d1915' stroke-width='{cerceve}'/>"
        )
    for e in m.get("esyalar") or []:
        px, py = P(e["x"], e["y"])
        c.parca.append(
            f"<rect x='{px:.1f}' y='{py:.1f}' width='{e['g'] * olcek:.1f}' height='{e['d'] * olcek:.1f}' rx='2' "
            f"fill='{_ESYA.get(e.get('tur', 'esya'), '#d8c3a0')}' stroke='#1d1915'/>"
        )
        c.engel.append((px, py, px + e["g"] * olcek, py + e["d"] * olcek))
    l180 = m.get("cizgi_180")
    if l180:
        a_, b_ = P(l180["x1"], l180["y1"]), P(l180["x2"], l180["y2"])
        c.parca.append(
            f"<line x1='{a_[0]:.1f}' y1='{a_[1]:.1f}' x2='{b_[0]:.1f}' y2='{b_[1]:.1f}' stroke='#9b2c1f' "
            "stroke-width='2' stroke-dasharray='8 6'/>"
        )
    kameralar = sorted(m.get("kameralar") or [], key=lambda k: (len(_no(k["plan"])), _no(k["plan"])))
    for k in kameralar:  # cones under everything else
        cx, cy = P(k["x"], k["y"])
        yari, boy = gorus_acisi(k["lens_mm"]) / 2, float(k.get("menzil") or 3) * olcek
        aci = [math.radians(k["yon"] + s * yari) for s in (-1, 1)]
        u = [(cx + boy * math.cos(a), cy + boy * math.sin(a)) for a in aci]
        c.parca.append(
            f"<path d='M{cx:.1f} {cy:.1f} L{u[0][0]:.1f} {u[0][1]:.1f} L{u[1][0]:.1f} {u[1][1]:.1f} Z' "
            "fill='#8a5a1f' fill-opacity='0.12' stroke='#8a5a1f' stroke-opacity='0.5' stroke-width='1'/>"
        )
    for o in m.get("oyuncular") or []:
        nokta = [P(p["x"], p["y"]) for p in o.get("yol") or []]
        for (ax, ay), (bx, by) in zip(nokta, nokta[1:], strict=False):
            d = math.hypot(bx - ax, by - ay) or 1.0
            ex, ey = bx - (bx - ax) * 11 / d, by - (by - ay) * 11 / d  # the arrow stops at the next circle
            c.parca.append(
                f"<line x1='{ax:.1f}' y1='{ay:.1f}' x2='{ex:.1f}' y2='{ey:.1f}' stroke='{o['renk']}' "
                "stroke-width='2' marker-end='url(#ok)'/>"
            )
        for px, py in nokta:
            c.parca.append(f"<circle cx='{px:.1f}' cy='{py:.1f}' r='9' fill='{o['renk']}'/>")
            c.engel.append((px - 9, py - 9, px + 9, py + 9))
    for k in kameralar:
        cx, cy = P(k["x"], k["y"])
        for h_ in k.get("hareket") or []:
            hx, hy = P(h_["x"], h_["y"])
            c.parca.append(
                f"<line x1='{cx:.1f}' y1='{cy:.1f}' x2='{hx:.1f}' y2='{hy:.1f}' stroke='#1d1915' stroke-width='2' "
                "stroke-dasharray='5 3' marker-end='url(#ok)'/>"
            )
        c.parca.append(
            f"<g transform='translate({cx:.1f},{cy:.1f}) rotate({k['yon']})'><rect x='-9' y='-6' width='12' "
            "height='12' fill='#1d1915'/><path d='M3 -6 L10 -9 L10 9 L3 6 Z' fill='#1d1915'/></g>"
        )
        c.engel.append((cx - 11, cy - 11, cx + 11, cy + 11))
    # labels once every marker is known, the most important first
    for k in kameralar:
        c.etiket(*P(k["x"], k["y"]), f"{_no(k['plan'])} {NOKTA} {k['lens_mm']}mm", agir=True)
    for o in m.get("oyuncular") or []:
        for p in o.get("yol") or []:
            c.etiket(*P(p["x"], p["y"]), f"{o['ad']} {p['vurus']}", renk=o["renk"], boy=11)
    for a in alanlar:
        px, py = P(a["x"], a["y"])
        c.etiket(px + 2, py + 14, a["ad"], agir=True)
    for e in m.get("esyalar") or []:
        if e.get("ad"):
            c.etiket(*P(e["x"] + e["g"] / 2, e["y"] + e["d"] / 2), e["ad"], renk="#6b6155", boy=11)
    if l180:
        a_, b_ = P(l180["x1"], l180["y1"]), P(l180["x2"], l180["y2"])
        boylu = [(a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t) for t in (0.2, 0.8, 0.05, 0.95)]
        orta = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
        c.etiket(*orta, f"180\u00b0 {NOKTA} {l180.get('ad', '')}", renk="#9b2c1f", boy=11, diger=boylu)
    c.parca += lejant
    c.parca.append(f"<title>{_e(m.get('baslik'))}</title>")
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {PLAN_W + LEJANT_W} {h:.0f}' "
        f"font-family='system-ui, sans-serif'>{''.join(c.parca)}</svg>\n"
    )
    return svg, c.etiketler + disi


def _lejant(m: dict[str, Any], metin: dict[str, str]) -> tuple[list[str], float, list[tuple[str, Kutu]]]:
    """(parts, last baseline, off-plan shot labels with their boxes in the legend column)."""
    x, y = PLAN_W + 10, 40
    out = [f"<text x='{x}' y='{y}' font-size='14' font-weight='700' fill='#1d1915'>{_e(metin['mekan_lejant'])}</text>"]
    satir = [
        ("<rect x='-6' y='-6' width='12' height='12' fill='#1d1915'/>", metin["mekan_kamera"]),
        ("<path d='M-8 6 L8 -6 L8 6 Z' fill='#8a5a1f' fill-opacity='0.25' stroke='#8a5a1f'/>", metin["mekan_koni"]),
        ("<circle r='7' fill='#2f4f6b'/>", metin["mekan_oyuncu"]),
        (f"{CIZGI} stroke='#2f4f6b' stroke-width='2' marker-end='url(#ok)'/>", metin["mekan_yol"]),
        (f"{CIZGI} stroke='#1d1915' stroke-width='2' stroke-dasharray='5 3' marker-end='url(#ok)'/>",
         metin["mekan_hareket"]),
        (f"{CIZGI} stroke='#9b2c1f' stroke-width='2' stroke-dasharray='6 4'/>", metin["mekan_180"]),
    ]  # fmt: skip
    for sekil, yazi in satir:
        y += 26
        out.append(f"<g transform='translate({x + 10},{y - 4})'>{sekil}</g>")
        out.append(f"<text x='{x + 28}' y='{y}' font-size='12' fill='#1d1915'>{_e(yazi)}</text>")
    disi: list[tuple[str, Kutu]] = []
    if m.get("plan_disi"):
        y += 34
        out.append(
            f"<text x='{x}' y='{y}' font-size='13' font-weight='700' fill='#1d1915'>{_e(metin['mekan_disi'])}</text>"
        )
        for d in m["plan_disi"]:
            y += 24
            ust, no = y - 13, _no(d["plan"])
            out.append(
                f"<rect x='{x + 1}' y='{y - 13}' width='18' height='18' fill='none' stroke='#1d1915' "
                "stroke-dasharray='3 2'/>"
                f"<text x='{x + 10}' y='{y}' text-anchor='middle' font-size='11' font-weight='700' fill='#1d1915'>"
                f"{_e(no)}</text>"
            )
            for i, parca in enumerate(_sar(str(d["not"]), 36)):
                y += 15 if i else 0
                out.append(f"<text x='{x + 28}' y='{y}' font-size='11' fill='#1d1915'>{_e(parca)}</text>")
            disi.append(
                (f"{no} {NOKTA} {d['not']}", (float(x), float(ust), float(PLAN_W + LEJANT_W - 4), float(y + 4)))
            )
    y += 10
    for n in m.get("notlar") or []:
        for parca in _sar(str(n), 42):
            y += 16
            out.append(f"<text x='{x}' y='{y}' font-size='11' fill='#6b6155'>{_e(parca)}</text>")
    return out, y, disi
