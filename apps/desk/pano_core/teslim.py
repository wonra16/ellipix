"""Delivery pack and page, desk side (d6): pick the outputs, see what goes, seal a version, preview it here.

Routes (the person only; agents never reach them, ADR 0003 gate):
- ``GET  /api/v2/teslim/aday?proje=``  approval screen: every file of the project folder with "goes" / "stays and
  why" (working area, chats and keys, unsupported kind, a key inside a text), masked personal data marked; the
  project's packs and their versions.
- ``POST /api/v2/teslim/olustur``  {proje, dosyalar, aciklama, baslik?, rapor?, paket?} seals the next version
  (v1, v2 ...) of the project's pack; every rule runs again here, the screen's list is never trusted.
- ``GET  /api/v2/teslim/paket?id=&v=``  a version for the local preview (newest when v is left out).
- ``GET  /api/v2/teslim/dosya?id=&v=&ad=``  one file of a version (a web file only inside a sandbox).
- ``GET  /api/v2/teslim/cerceve/<id>/<v>/<imza>/<ad>``  a file of a version for the sandboxed preview frame: the
  frame has no origin, so no cookie; the address carries this desk's signature for that version instead
  (``cerceve_imza``), and a web page's relative styles, scripts and pictures resolve beside it.
- ``GET  /api/v2/teslim/zip?id=&v=``  the version as the zip the cloud's publish button takes (rota_api.routes_teslim).
- ``POST /api/v2/teslim/ayar``  {id, erisim, galeri, link?}: who may open it (invited / everyone), gallery (off by
  default), and the link the cloud gave.
- ``POST /api/v2/teslim/geri-bildirim-al``  {id}: own install only, pulls the recipients' "did it work" answers from
  the cloud with this computer's account link and writes them into the project's 8th step.

Nothing here sends anything anywhere: publishing is the person's own press of the button (rota_api.routes_teslim).
A private (hassas / gizli) project makes no pack: a delivery page leaves the computer by definition (#441).
"""

from __future__ import annotations

import hashlib
import hmac
import os
from collections.abc import Callable
from typing import Any
from urllib.parse import unquote

from rota_shared import teslim as kural

from pano_core import guvenlik
from pano_core.kart import degistir, m, oku, olay

SAYFA = "/v2/teslim.html"
ONEK = "/api/v2/teslim/"
CEK = ONEK + "geri-bildirim-al"
CERCEVE = ONEK + "cerceve/"
WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")
# the archived deliveries of code steps (kod_adim.ARSIV) are not candidates for a new delivery
ATLA = {"node_modules", ".git", "__pycache__", ".venv", "venv", "onbellek", ".cache", "_eski-teslim"}
CIKTI_KLASOR = ("cikti", "teslim", "final", "paylasim", "export", "render", "renders")
MAX_ADAY = 300
SANDBOX = {
    "Content-Security-Policy": "sandbox allow-scripts"
}  # a web delivery runs with no origin: no cookie, no desk API
# a file the sandboxed frame loads: its origin is opaque, so the desk's same-origin resource rule is lifted here and
# fonts or module scripts (fetched with CORS) are allowed from it; still no cookie and nothing but this version's files
CERCEVE_BASLIK = {"Cross-Origin-Resource-Policy": "cross-origin", "Access-Control-Allow-Origin": "*"}


def cerceve_imza(sir: bytes, pid: str, n: int) -> str:
    return hmac.new(sir, f"{pid}:{n}".encode(), hashlib.sha256).hexdigest()[:32]


def cerceve(depo: kural.Depo, path: str, sir: bytes) -> tuple[Any, ...] | None:
    """GET CERCEVE<id>/<v>/<imza>/<ad>: one file of a sealed version for the preview frame, without the cookie."""
    if not path.startswith(CERCEVE):
        return None
    parca = path[len(CERCEVE) :].split("/", 3)
    if len(parca) < 4 or not parca[1].isdigit() or not sir:
        return 404, {"ok": False, "kod": "YOK", "hata": "No such file."}
    pid, n, imza, ad = parca[0], int(parca[1]), parca[2], unquote(parca[3])
    if not hmac.compare_digest(imza, cerceve_imza(sir, pid, n)):
        return 404, {"ok": False, "kod": "YOK", "hata": "No such file."}  # a wrong signature confirms nothing
    try:
        yol = depo.dosya(pid, n, ad)
    except kural.TeslimHata as e:
        return _hata(e)
    return 200, ("yol", yol), kural.mime(ad), {**CERCEVE_BASLIK, **(SANDBOX if kural.tur(ad) in kural.KUM else {})}


def sayfa() -> bytes:
    with open(os.path.join(WEB, "teslim.html"), "rb") as f:
        return f.read()


def _hata(e: kural.TeslimHata) -> tuple[int, dict[str, Any]]:
    return e.status, {"ok": False, "kod": e.kod, "hata": e.mesaj}


def _proje(store: Any, pid: str) -> dict[str, Any]:
    P = oku(store, "projeler", [])
    rows = P.get("projeler", []) if isinstance(P, dict) else P
    p = next((x for x in rows if isinstance(x, dict) and x.get("id") == pid), None)
    if p is None:
        raise kural.TeslimHata(404, "YOK", "No such project.")
    if p.get("hassas") or p.get("gizli"):
        raise kural.TeslimHata(403, "GIZLI_IS", "This is private work: a delivery page leaves the computer.")
    return p


def _sir_var(store: Any, metin: str) -> bool:
    return bool(guvenlik.sirlar(store, metin))


def _dosyalar(kok: str) -> tuple[list[dict[str, Any]], int]:
    out: list[dict[str, Any]] = []
    diger = 0
    for d, alt, adlar in os.walk(kok):
        alt[:] = sorted(a for a in alt if a not in ATLA)
        for ad in sorted(adlar):
            rel = os.path.relpath(os.path.join(d, ad), kok).replace(os.sep, "/")
            neden = kural.ad_neden(rel)
            if neden == "tur":
                diger += 1
                continue
            if len(out) < MAX_ADAY:
                out.append(
                    {"ad": rel, "tur": kural.tur(rel), "boyut": os.path.getsize(os.path.join(d, ad)), "neden": neden}
                )
    return out, diger


def _icerik(store: Any, kok: str, x: dict[str, Any]) -> tuple[str, bytes, list[str]]:
    with open(os.path.join(kok, *x["ad"].split("/")), "rb") as f:
        veri = f.read()
    durum, temiz, notlar = kural.icerik_denetle(x["ad"], veri)
    if durum != "sir" and x["tur"] in kural.METIN_TUR and _sir_var(store, temiz.decode("utf-8", "replace")):
        return "sir", b"", ["anahtar"]
    return durum, temiz, notlar


def aday(store: Any, depo: kural.Depo, klasor: Callable[[str], str], pid: str) -> dict[str, Any]:
    p = _proje(store, pid)
    kok = klasor(pid)
    L, diger = _dosyalar(kok) if os.path.isdir(kok) else ([], 0)
    for x in L:
        if x["neden"]:
            x["durum"] = "disarida"
            continue
        durum, _, notlar = _icerik(store, kok, x)
        x["durum"], x["notlar"] = ("disarida", notlar) if durum == "sir" else (durum, notlar)
        if durum == "sir":
            x["neden"] = "anahtar"
        x["secili"] = (
            durum != "sir"
            and x["tur"] in ("video", "gorsel", "pdf", "web", "belge")
            and any(p_ in CIKTI_KLASOR for p_ in x["ad"].lower().split("/")[:-1])
        )
    paketler = []
    for k in depo.hepsi():
        if k.get("proje") == pid:
            paketler.append({key: k.get(key) for key in ("id", "baslik", "surumler", "erisim", "galeri", "yayin")})
    rapor = p.get("teslim_raporu") if isinstance(p.get("teslim_raporu"), dict) else None  # t16-teslim-dene fills it
    return {
        "ok": True,
        "proje": {"id": pid, "ad": p.get("ad") or "", "amac": p.get("amac") or ""},
        "dosyalar": L,
        "diger": diger,
        "paketler": paketler,
        "rapor": rapor,
    }


def olustur(
    store: Any, depo: kural.Depo, klasor: Callable[[str], str], actor: dict[str, Any], req: dict[str, Any]
) -> dict[str, Any]:
    pid = str(req.get("proje") or "")
    p = _proje(store, pid)
    secim = req.get("dosyalar")
    if not isinstance(secim, list) or not all(isinstance(x, str) for x in secim):
        raise kural.TeslimHata(422, "BOS", "Pick at least one file.")
    aciklama = kural.metin_temizle(str(req.get("aciklama") or ""))
    baslik = kural.metin_temizle(str(req.get("baslik") or p.get("ad") or ""), 160)
    if _sir_var(store, aciklama + "\n" + baslik):
        raise kural.TeslimHata(422, "SIR", "The text holds something that looks like a key; remove it first.")
    kok = klasor(pid)
    giden: list[tuple[str, bytes]] = []
    for ad in dict.fromkeys(secim):
        ad = kural.guvenli_yol(ad)
        if neden := kural.ad_neden(ad):
            raise kural.TeslimHata(422, "GIZLI", f"{ad}: this file never goes out ({neden}).")
        tam = os.path.realpath(os.path.join(kok, *ad.split("/")))
        if not tam.startswith(os.path.realpath(kok) + os.sep) or not os.path.isfile(tam):
            raise kural.TeslimHata(404, "YOK", f"{ad}: not in the project folder.")
        durum, temiz, _ = _icerik(store, kok, {"ad": ad, "tur": kural.tur(ad)})
        if durum == "sir":
            raise kural.TeslimHata(422, "SIR", f"{ad}: holds something that looks like a key.")
        giden.append((ad, temiz))
    rapor = req.get("rapor") if isinstance(req.get("rapor"), dict) else p.get("teslim_raporu")
    rapor = (
        {"durum": str(rapor.get("durum") or "")[:40], "ozet": kural.metin_temizle(str(rapor.get("ozet") or ""))}
        if isinstance(rapor, dict)
        else None
    )
    paket = str(req.get("paket") or "")
    if paket:
        k = depo.kayit(paket)
        if k.get("proje") != pid:
            raise kural.TeslimHata(404, "YOK", "No such delivery.")
    else:
        paket = next((x["id"] for x in depo.hepsi() if x.get("proje") == pid), "") or kural.yeni_id()
        k = depo.kayit(paket) if depo.var_mi(paket) else {
            "id": paket, "proje": pid, "erisim": "davetli", "galeri": False, "surumler": [], "olusturma": kural.simdi(),
        }  # fmt: skip
    n = max((int(s["n"]) for s in k.get("surumler") or []), default=0) + 1
    man = depo.surum_yaz(paket, n, giden, aciklama, rapor, str(actor.get("id") or "kisi"))
    k["baslik"] = baslik
    k["surumler"] = [*(k.get("surumler") or []), kural.surum_ozeti(man)]
    depo.kaydet(paket, k)
    olay(store, actor, "teslim", pid, f"delivery {paket} v{n} sealed ({len(giden)} files)")
    return {"ok": True, "id": paket, "surum": n, "muhur": man["muhur"], "onizleme": f"{SAYFA}?id={paket}"}


def paket(depo: kural.Depo, pid: str, v: str, sir: bytes = b"") -> dict[str, Any]:
    k = depo.kayit(pid)
    man = depo.surum(pid, int(v) if v.isdigit() else None)
    return {
        "cerceve": f"{CERCEVE}{pid}/{man['n']}/{cerceve_imza(sir, pid, man['n'])}/" if sir else None,
        "ok": True,
        "kip": "onizleme",
        "id": pid,
        "baslik": k.get("baslik") or "",
        "surum": man,
        "surumler": k.get("surumler") or [],
        "erisim": k.get("erisim"),
        "galeri": bool(k.get("galeri")),
        "yayin": k.get("yayin"),
    }


def ayar(store: Any, depo: kural.Depo, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    pid = str(req.get("id") or "")
    k = depo.kayit(pid)
    erisim = req.get("erisim", k.get("erisim"))
    if erisim not in kural.ERISIM:
        raise kural.TeslimHata(422, "ERISIM", "erisim must be davetli or herkes.")
    galeri = bool(req.get("galeri", k.get("galeri"))) and erisim == "herkes"  # an invited-only page is never listed
    k.update(erisim=erisim, galeri=galeri)
    link = req.get("link")
    if isinstance(link, str) and link.startswith(("https://", "http://127.0.0.1:", "http://localhost:")):
        k["yayin"] = {"link": link[:400], "tarih": kural.simdi(), "surum": req.get("surum")}
    depo.kaydet(pid, k)
    olay(
        store,
        actor,
        "teslim_ayar",
        str(k.get("proje")),
        f"delivery {pid}: {erisim}, gallery {'on' if galeri else 'off'}",
    )
    return {"ok": True, "id": pid, "erisim": erisim, "galeri": galeri, "yayin": k.get("yayin")}


def kaydet_geri_bildirim(store: Any, proje: str, satirlar: list[dict[str, Any]]) -> int:
    """Rows from the cloud into the project's 8th step (pano_core.olcum's table); a row seen before is skipped."""
    yeni = [0]

    def fn(P: Any) -> Any:
        yeni[0] = 0  # degistir may run this again after a lost race
        for r in satirlar:
            once = len(_olcumler(P, proje))
            kural.projeye_ekle(P, proje, r)
            yeni[0] += len(_olcumler(P, proje)) - once
        return P

    degistir(store, "projeler", [], fn)
    return yeni[0]


def _olcumler(P: Any, proje: str) -> list[Any]:
    rows = P.get("projeler", []) if isinstance(P, dict) else P
    p = next((x for x in rows or [] if isinstance(x, dict) and x.get("id") == proje), None)
    return list((p or {}).get("olcumler") or [])


def geri_bildirim_al(
    store: Any, depo: kural.Depo, actor: dict[str, Any], pid: str, cek: Callable[[str], Any]
) -> dict[str, Any]:
    k = depo.kayit(pid)
    satirlar = [
        {**r, "hedef": m("teslim_hedef"), "ne_zaman_ad": m("teslim_zaman", n=r.get("surum"))}
        for r in cek(pid)
        if isinstance(r, dict) and str(r.get("id", "")).startswith("gb-") and r.get("sonuc") in kural.SONUC
    ]
    n = kaydet_geri_bildirim(store, str(k.get("proje")), satirlar)
    if n:
        olay(store, actor, "teslim_geri", str(k.get("proje")), f"delivery {pid}: {n} new answers")
    return {"ok": True, "yeni": n, "toplam": len(satirlar)}


def cek_bulut(pid: str) -> list[Any]:
    """The recipients' answers for this pack, read from the cloud with this computer's account link (read scope)."""
    from hesap import cloud_link  # noqa: PLC0415 - own install only

    try:
        code, j = cloud_link.get(f"/api/v2/yayin/kaynak/{pid}/geri-bildirim")
    except cloud_link.LinkError as e:
        raise kural.TeslimHata(502, "BULUT", "The cloud could not be reached; try again later.") from e
    if code == 401 or code == 409:
        raise kural.TeslimHata(409, "BAGLI_DEGIL", "Link this computer to your Ellipix account first.")
    if code != 200:
        raise kural.TeslimHata(502, "BULUT", "The cloud did not answer; try again later.")
    return list(((j or {}).get("data") or {}).get("geri_bildirim") or [])


def handle(
    method: str,
    path: str,
    req: dict[str, Any],
    store: Any,
    depo: kural.Depo,
    klasor: Callable[[str], str],
    actor: dict[str, Any],
    cek: Callable[[str], Any] | None = None,
    sir: bytes = b"",
) -> tuple[Any, ...] | None:
    """One call from server.py: (status, body) for JSON, (status, bytes, kind, headers) for a file, None elsewhere."""
    if not path.startswith(ONEK):
        return None
    ad = path[len(ONEK) :]
    try:
        if method == "GET" and ad == "aday":
            return 200, aday(store, depo, klasor, str(req.get("proje") or ""))
        if method == "GET" and ad == "paket":
            return 200, paket(depo, str(req.get("id") or ""), str(req.get("v") or ""), sir)
        if method == "GET" and ad in ("dosya", "zip"):
            pid, v = str(req.get("id") or ""), str(req.get("v") or "")
            n = int(v) if v.isdigit() else depo.surum(pid)["n"]
            if ad == "zip":
                k = depo.kayit(pid)
                ek = {"baslik": k.get("baslik") or "", "proje": k.get("proje"), "erisim": k.get("erisim"),
                      "galeri": bool(k.get("galeri"))}  # fmt: skip
                bas = {"Content-Disposition": f'attachment; filename="{pid}-v{n}.zip"'}
                return 200, kural.zip_yap(depo, pid, n, ek), "application/zip", bas
            dosya = str(req.get("ad") or "")
            yol = depo.dosya(pid, n, dosya)
            return 200, ("yol", yol), kural.mime(dosya), SANDBOX if kural.tur(dosya) in kural.KUM else {}
        if method == "POST" and ad == "olustur":
            return 200, olustur(store, depo, klasor, actor, req)
        if method == "POST" and ad == "ayar":
            return 200, ayar(store, depo, actor, req)
        if method == "POST" and path == CEK and cek is not None:
            return 200, geri_bildirim_al(store, depo, actor, str(req.get("id") or ""), cek)
        return 404, {"ok": False, "kod": "YOK", "hata": "No such route."}
    except kural.TeslimHata as e:
        return _hata(e)
