"""Did it work? (the 8th step): the measure cards an approved plan opens (48 h, 7 days ...) collect a real result and
close the loop into the project record. The single measure is what the person ended up with.

- ``kaynak: beyan``: the card asks one line ("what happened?") and the person says whether it worked.
- ``kaynak: api``: the person gives the card the address to read (a post link) and, if they like, a target number;
  code reads the number from a source we have an adapter for (ADAPTORLER) on the due date, by the "Look now" button or
  by the desk's hourly watchdog. With a target the verdict is the number against it; without one the person says.
  A source with no adapter is refused with a hint to answer the card in one line instead.
- On close: the card is done (sealed with its result), the project keeps {when, target, result, worked, source} in
  ``olcumler``, and once every measure card of the plan is closed the project's result is the longest window's verdict
  (durum tuttu / tutmadi, sonuc_notu one line per measure). No model call anywhere.
"""

from __future__ import annotations

import contextlib
import json
import re
import urllib.request
from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

from pano_core.kart import (
    Hata,
    degistir,
    insan_sart,
    kart_bul,
    kartlar,
    m,
    metin,
    olay,
    sha256_json,
    yeni_id,
    yeni_kart,
    zaman,
    zarf,
)

UA = {"User-Agent": "ellipix-desk/0.1 (read only)"}
BEKCI = {"kind": "system", "id": "desk-watchdog"}
FX_DURUM = "https://api.fxtwitter.com/status/{id}"  # the same free read-only relay the Radar X collector uses


def _json_al(url: str) -> dict[str, Any]:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:  # noqa: S310 - fixed host
        return dict(json.loads(r.read().decode("utf-8")))


def x_izlenme(adres: str, al: Callable[[str], dict[str, Any]] = _json_al) -> float:
    """Views of one X post (FxTwitter's public status answer)."""
    hit = re.search(r"/status/(\d{1,25})", adres)
    if not hit:
        raise ValueError("not a post link")
    v = (al(FX_DURUM.format(id=hit.group(1))).get("tweet") or {}).get("views")
    if not isinstance(v, (int, float)):
        raise ValueError("no view count in the answer")
    return float(v)


# source name -> (address pattern, reader). One line per adapter; a reader raises on any failure.
ADAPTORLER: dict[str, tuple[re.Pattern[str], Callable[[str], float]]] = {
    "x": (re.compile(r"^https://(www\.|mobile\.)?(x|twitter)\.com/[A-Za-z0-9_]{1,15}/status/\d{1,25}"), x_izlenme),
}


def adaptor_bul(adres: str) -> str | None:
    return next((ad for ad, (desen, _) in ADAPTORLER.items() if desen.match(adres)), None)


def _saat(z: str) -> int:
    return int(z[:-2]) if z.endswith("sa") else int(z[:-1] or 0) * 24 if z.endswith("g") else 0


def yayin_kartlari(
    proje: str, ne: str, adres: str, olcutler: dict[str, str], kaynak: str = "", bugun: date | None = None
) -> list[dict[str, Any]]:
    """'Did it work' cards for work that is already out (an X post the person shared, Tur 14 X desk): one per window
    in ``olcutler`` (window -> criterion line), each window started today, as plan.olcum_baslat does at delivery.
    A source code can read (ADAPTORLER) is an api measure the watchdog and "Look now" read; else the person answers."""
    gun = bugun or date.today()
    out = []
    for z, olcut in olcutler.items():
        ad = m("zaman_sa", n=z[:-2]) if z.endswith("sa") else m("zaman_g", n=z[:-1])
        c = yeni_kart(
            m("olcum_baslik", zaman=ad, ne=ne),
            "sahip",
            [olcut],
            proje=proje,
            son_tarih=(gun + timedelta(days=-(-_saat(z) // 24))).isoformat(),
            rehber={"nasil": [m("olcum_1"), m("olcum_2")], "cikti": m("olcum_cikti"), "yer": m("rehber_yer")},
            kalem="olcum-" + z,
        )
        c["olcum"] = {
            "ne": ne,
            "ne_zaman": z,
            "zaman_ad": ad,
            "kaynak": "api" if adaptor_bul(adres) else "beyan",
            "adres": adres,
            "baslangic": gun.isoformat(),
            "neden": "yayin",
        }
        if kaynak:
            c["kaynak"] = kaynak
        out.append(c)
    return out


def _sayi(v: float) -> str:
    return f"{v:,.0f}".replace(",", ".") if float(v).is_integer() else f"{v:g}"


def _olcum_karti(L: list[dict[str, Any]], wid: str) -> dict[str, Any]:
    k = kart_bul(L, wid)
    if not isinstance(k.get("olcum"), dict):
        raise Hata("INVALID_INPUT", "This card is not a 'did it work' measure card.", field="work_id")
    if k.get("durum") == "bitti":
        raise Hata("INVALID_INPUT", "This measure is already answered.", field="work_id")
    return k


def _kapat(k: dict[str, Any], gercek: str, tuttu: bool, kaynak: str, actor: dict[str, Any]) -> dict[str, Any]:
    o = k["olcum"]
    o["sonuc"] = {"gercek": gercek[:200], "tuttu": tuttu, "kaynak": kaynak, "tarih": zaman(), "kim": actor.get("id")}
    k["durum"] = "bitti"
    k["muhur"] = {"sha256": sha256_json({"id": k["id"], "olcum": o}), "kim": actor.get("id"), "tarih": zaman()}
    k["surum"] = k.get("surum", 1) + 1
    return {
        "work_id": k["id"],
        "plan_id": k.get("plan_id"),
        "ne_zaman": o.get("ne_zaman"),
        "hedef": o.get("ne"),
        "hedef_sayi": o.get("hedef_sayi"),
        "gercek": o["sonuc"]["gercek"],
        "tuttu": tuttu,
        "kaynak": kaynak,
        "tarih": o["sonuc"]["tarih"],
    }


def _projeye_yaz(store: Any, kayit: dict[str, Any], proje: str, kalan: int, yeni_satir: bool = True) -> None:
    """The result lands in the project; the last open measure of the plan sets the project's own result. A card
    closed elsewhere (the plan screen, the watchdog) also leaves its row in the one list Studio shows."""

    def fn(P: Any) -> None:
        rows = P.get("projeler", []) if isinstance(P, dict) else P
        p = next((x for x in rows if isinstance(x, dict) and x.get("id") == proje), None)
        if p is None:
            return
        p.setdefault("olcumler", []).append(kayit)
        if yeni_satir:
            p.setdefault("teslim_sonuclari", []).append({
                "id": yeni_id("sn", 8), "tarih": kayit["tarih"], "dosya": "", "yer": kayit["ne_zaman_ad"], "link": "",
                "izlenme": None, "yazan": "kisi" if kayit["kaynak"] == "beyan" else "kod", "kart": kayit["work_id"],
                "gercek": kayit["gercek"],
            })  # fmt: skip
        if kalan:
            return
        mine = [x for x in p["olcumler"] if x.get("plan_id") == kayit["plan_id"]]
        son = max(mine, key=lambda x: _saat(str(x.get("ne_zaman") or "")))  # the longest window decides
        p["durum"] = "tuttu" if son.get("tuttu") else "tutmadi"
        p["sonuc_notu"] = "\n".join(
            m(
                "olcum_sonuc_satir",
                zaman=x.get("ne_zaman_ad") or x.get("ne_zaman"),
                hedef=x.get("hedef"),
                gercek=x.get("gercek"),
                karar=m("olcum_tuttu" if x.get("tuttu") else "olcum_tutmadi"),
            )
            for x in mine
        )[:1200]
        p["sonuc_tarih"] = zaman()

    degistir(store, "projeler", [], fn)


def ozet(k: dict[str, Any], bugun: date | None = None) -> dict[str, Any]:
    """The one answer to "can this measure card be answered now?", for the card and the Studio form alike: a locked
    card has no date yet (it starts at delivery), and it opens on its due date."""
    tarih = str(k.get("son_tarih") or "") or None
    gun = (bugun or date.today()).isoformat()
    vakti = k.get("durum") != "kilitli" and tarih is not None and tarih <= gun
    return {"work_id": k["id"], "ne": k["olcum"].get("ne"), "tarih": tarih, "vakti": vakti}


def sonraki(store: Any, proje: str, wid: str = "") -> dict[str, Any] | None:
    """The project's open measure card: the one named, else the one due soonest."""
    acik = [k for k in kartlar(store) if k.get("proje") == proje and isinstance(k.get("olcum"), dict)
            and k.get("durum") not in ("bitti", "arsiv", "iptal")]  # fmt: skip
    acik.sort(key=lambda k: str(k.get("son_tarih") or "9"))
    return next((k for k in acik if k["id"] == wid), acik[0] if acik else None)


def kapat_kayitli(store: Any, actor: dict[str, Any], wid: str, gercek: str, tuttu: bool) -> dict[str, Any]:
    """The result form wrote its row already (teslim_masa.sonuc): the card closes on the same words."""
    return _sonuclandir(store, actor, wid, gercek, tuttu, "beyan", yeni_satir=False)


def _sonuclandir(
    store: Any, actor: dict[str, Any], wid: str, gercek: str, tuttu: bool, kaynak: str, yeni_satir: bool = True
) -> dict[str, Any]:
    out: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        k = _olcum_karti(L, wid)
        out.update(_kapat(k, gercek, tuttu, kaynak, actor), proje=k.get("proje"), zaman_ad=k["olcum"].get("zaman_ad"))
        out["kalan"] = sum(
            1 for c in L if c.get("plan_id") == k.get("plan_id") and c.get("olcum") and c.get("durum") != "bitti"
        )

    degistir(store, "kartlar", [], fn)
    kayit = {f: out[f] for f in ("work_id", "plan_id", "ne_zaman", "hedef", "gercek", "tuttu", "kaynak", "tarih")}
    kayit["ne_zaman_ad"] = out.get("zaman_ad") or out["ne_zaman"]
    if out.get("proje"):
        _projeye_yaz(store, kayit, str(out["proje"]), int(out["kalan"]), yeni_satir)
    olay(store, actor, "olcum", wid, f"{out['ne_zaman']} {'worked' if tuttu else 'did not work'} ({kaynak})")
    return {**kayit, "measures_left": out["kalan"], "project_id": out.get("proje")}


def _kaynak(store: Any, wid: str) -> tuple[str, str]:
    o = _olcum_karti(kartlar(store), wid)["olcum"]
    ad = adaptor_bul(str(o.get("adres") or ""))
    if o.get("kaynak") != "api" or not ad:
        raise Hata("INVALID_INPUT", "This measure has no source code can read.", field="work_id")
    return ad, str(o["adres"])


def _cek(ad: str, adres: str) -> float:
    try:
        return ADAPTORLER[ad][1](adres)
    except Exception as e:  # noqa: BLE001 - any failure of an outside source is one plain answer; the card stays open
        raise Hata(
            "STEP_FAILED",
            "The source could not be read just now.",
            field="adres",
            fix_hint="Try again later, or answer the card in one line yourself.",
        ) from e


def _okuma_yaz(
    store: Any, actor: dict[str, Any], wid: str, ad: str, deger: float, bugun: date | None = None
) -> dict[str, Any]:
    """Before the due date a number is a reading; from the due date it closes the card when there is a target and
    waits for the person's verdict when there is none."""
    out: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        c = _olcum_karti(L, wid)
        c["olcum"].setdefault("okumalar", []).append({"tarih": zaman(), "deger": deger, "kaynak": ad})
        c["olcum"]["okumalar"] = c["olcum"]["okumalar"][-20:]
        out.update(vade=str(c.get("son_tarih") or "9") <= (bugun or date.today()).isoformat())
        out.update(hedef=c["olcum"].get("hedef_sayi"))

    degistir(store, "kartlar", [], fn)
    if out["vade"] and isinstance(out["hedef"], (int, float)):
        return _sonuclandir(store, actor, wid, _sayi(deger), deger >= float(out["hedef"]), "api")
    return {"work_id": wid, "reading": deger, "due": out["vade"], "needs_verdict": out["vade"]}


def olcum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/plan/olcum. The person only: {work_id, adres, hedef_sayi?} sets the source (api);
    {work_id, oku: true} reads it now; {work_id, gercek, tuttu} answers the card (beyan, or the verdict on a number)."""
    insan_sart(actor, "answer a 'did it work' measure")
    wid = metin(req, "work_id", 3, 40)
    if req.get("adres") is not None:
        adres = metin(req, "adres", 10, 500)
        if not adaptor_bul(adres):
            raise Hata(
                "INVALID_INPUT",
                "There is no reader for this source yet.",
                field="adres",
                fix_hint="Answer the card in one line yourself; an X post link can be read by code.",
            )
        hedef = req.get("hedef_sayi")
        if hedef is not None and (isinstance(hedef, bool) or not isinstance(hedef, (int, float)) or hedef < 0):
            raise Hata("INVALID_INPUT", "hedef_sayi must be a number.", field="hedef_sayi")

        def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
            o = _olcum_karti(L, wid)["olcum"]
            o.update(kaynak="api", adres=adres)
            if hedef is not None:
                o["hedef_sayi"] = float(hedef)
            return {"work_id": wid, "source": adaptor_bul(adres), "target": o.get("hedef_sayi")}

        out = degistir(store, "kartlar", [], fn)
        olay(store, actor, "olcum_kaynak", wid, str(out["source"]))
        return zarf(out)
    if req.get("oku"):
        ad, adres = _kaynak(store, wid)
        return zarf(_okuma_yaz(store, actor, wid, ad, _cek(ad, adres)))
    gercek = metin(req, "gercek", 1, 200)
    if not isinstance(req.get("tuttu"), bool):
        raise Hata("MISSING_FIELD", "tuttu (did it work: true or false) is required.", field="tuttu")
    k = _olcum_karti(kartlar(store), wid)
    kaynak = "api" if (k["olcum"].get("okumalar") and k["olcum"].get("kaynak") == "api") else "beyan"
    return zarf(_sonuclandir(store, actor, wid, gercek, bool(req["tuttu"]), kaynak))


def bekci(store: Any, kilit: Any = None, bugun: date | None = None) -> int:
    """The hourly watchdog's part: read every due api measure that has a source and a target; the network read runs
    outside ``kilit`` (the desk's write lock). Returns how many closed. A source that fails stays open for the next
    hour or the person's own answer."""
    kilit = kilit or contextlib.nullcontext()
    gun = (bugun or date.today()).isoformat()
    with kilit:
        sira = [
            (k["id"], adaptor_bul(str(k["olcum"].get("adres") or "")), str(k["olcum"].get("adres") or ""))
            for k in kartlar(store)
            if isinstance(k.get("olcum"), dict)
            and k.get("durum") != "bitti"
            and k["olcum"].get("kaynak") == "api"
            and isinstance(k["olcum"].get("hedef_sayi"), (int, float))
            and str(k.get("son_tarih") or "9") <= gun
        ]
    n = 0
    for wid, ad, adres in sira:
        if not ad:
            continue
        try:
            deger = _cek(ad, adres)
            with kilit:
                n += "tuttu" in _okuma_yaz(store, BEKCI, wid, ad, deger, bugun)
        except Hata:
            continue
    return n


ROUTES = {("POST", "/api/v2/plan/olcum"): olcum}
