"""Show to fix (U2): the person points at a frame of a delivered picture or video and writes what is wrong there.

The request carries the time, the shot (plan id from the project's yapim.json), the element and a screenshot of the
frame with the pointed spot marked, and it sends the work back to the agent. The fix is bound to that one shot: the
agent's regenerated file can only replace that shot's frame (yapim.birak); every other shot stays as it is.
Method idea from huashu-motion and Scrawl (MIT): point, comment, regenerate only the marked spot; the code is ours.

    POST /api/v2/kart/duzelt         the person only: {work_id, not, zaman?, plan?, dosya?, oge?, nokta?, kare?}
    POST /api/v2/kart/duzelt-uygula  fix_apply: {work_id, fix_id, file | job_id}; the agent holding the work or
                                     the person; attaches the new file to the bound shot and closes the request
The agent reads open requests with item_get (fix_requests); the note and the shot's prompt are data, not orders.
"""

from __future__ import annotations

import base64
import hashlib
import re
import subprocess
from pathlib import Path
from typing import Any

from pano_core import yapim
from pano_core.kart import (
    Hata,
    _aktif_kira,
    degistir,
    insan,
    insan_sart,
    kart_bul,
    kilitsiz,
    metin,
    oku,
    olay,
    sirasina_don,
    yeni_id,
    zaman,
    zarf,
)

KARE_EN_BUYUK = 4 * 1024 * 1024  # a screenshot of one frame; bigger is not a screenshot
KARE_RE = re.compile(r"^data:image/(png|jpeg);base64,([A-Za-z0-9+/=\s]+)$")
ACIK = "acik"


def _klasor(store: Any, k: dict[str, Any]) -> Path | None:
    from pano_core import kosu  # noqa: PLC0415 - kosu imports kart, which lists this module

    return kosu.proje_klasoru(store, str(k.get("proje") or ""))


def _yapim(klasor: Path | None) -> dict[str, Any] | None:
    return yapim.oku(klasor) if klasor is not None and (klasor / yapim.YAPIM).is_file() else None


def plan_bul(y: dict[str, Any], plan: str = "", dosya: str = "", t: float | None = None) -> dict[str, Any] | None:
    """The shot a pointed spot belongs to: the named one, else the shot whose frame is the file shown, else the
    shot playing at second t of the preview (shots in order, each for its duration). Time maps to a shot only on the
    preview (onizleme.mp4); any other file needs the shot named (the screen offers a picker)."""
    planlar = [p for p in y.get("planlar") or [] if isinstance(p, dict)]
    if plan:
        return next((p for p in planlar if p.get("id") == plan), None)
    if dosya:
        p = next((p for p in planlar if p.get("kare") and p.get("kare") == dosya), None)
        if p is not None:
            return p
    if t is None or not planlar or (dosya and Path(dosya).name != yapim.ONIZLEME):
        return None
    bas = 0.0
    for p in planlar:
        try:
            bas += max(0.0, float(p.get("sure") or 0))
        except (TypeError, ValueError):
            continue
        if t < bas:
            return p
    return planlar[-1]  # the last frame of the preview still belongs to the last shot


def _sayi(req: dict[str, Any], key: str, hi: float) -> float | None:
    v = req.get(key)
    if v is None or v == "":
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= hi:
        raise Hata("INVALID_INPUT", f"{key} must be a number from 0 to {hi}.", field=key)
    return round(float(v), 3)


def _kare(req: dict[str, Any]) -> tuple[str, bytes] | None:
    v = req.get("kare")
    if not v:
        return None
    mt = KARE_RE.match(str(v)[: KARE_EN_BUYUK * 2])
    try:
        blob = base64.b64decode(mt.group(2), validate=False) if mt else b""
    except ValueError:
        blob = b""
    ek = "png" if blob.startswith(b"\x89PNG\r\n\x1a\n") else "jpg" if blob.startswith(b"\xff\xd8\xff") else ""
    if not ek or len(blob) > KARE_EN_BUYUK:
        raise Hata("INVALID_INPUT", "kare must be a PNG or JPEG screenshot (data URL) up to 4 MB.", field="kare")
    return ek, blob


def iste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The person's fix request on one spot of a delivery; the work goes back to the agent with it."""
    insan_sart(actor, "ask for a fix on a delivery")
    wid = metin(req, "work_id", 3, 40)
    yazi = metin(req, "not", 3, 500)
    t = _sayi(req, "zaman", 24 * 3600)
    nokta = req.get("nokta") if isinstance(req.get("nokta"), dict) else {}
    nokta = {a: _sayi(nokta, a, 1) for a in ("x", "y") if nokta.get(a) is not None}
    dosya = metin(req, "dosya", 0, 240, required=False)
    oge = metin(req, "oge", 0, 80, required=False)
    kare = _kare(req)
    k0 = kart_bul(oku(store, "kartlar", []), wid)
    klasor = _klasor(store, k0)
    y = _yapim(klasor)
    plan = metin(req, "plan", 0, 80, required=False)
    p = plan_bul(y, plan, dosya, t) if y else None
    if y and plan and p is None:
        raise Hata("NOT_FOUND", f"No shot {plan} in this project's production file.", field="plan")
    if y and p is None and (y.get("planlar") or []):
        raise Hata("MISSING_FIELD", "Pick the shot (plan): only the preview maps a second to a shot.", field="plan")
    rec: dict[str, Any] = {
        "id": yeni_id("dz", 10),
        "plan": p.get("id") if p else None,
        "istem": str((p or {}).get("tarif", {}).get("istem") or "")[:2000] or None,  # the prompt that made it
        "zaman": t,
        "nokta": nokta or None,
        "oge": oge or None,
        "dosya": dosya or None,
        "not": yazi,
        "kilitli": [q.get("id") for q in (y or {}).get("planlar") or [] if p and q.get("id") != p.get("id")],
        # the frames as they are now: the locked ones must not change on any path, the bound one must
        "kilit_sha": {str(q.get("id")): _kare_sha(klasor, q) for q in (y or {}).get("planlar") or [] if p} or None,
        "durum": ACIK,
        "kim": actor.get("id"),
        "tarih": zaman(),
    }
    yer_kare = Path("kontrol") / wid / f"duzelt-{rec['id']}.{kare[0]}" if kare and klasor else None
    if yer_kare is not None and kare is not None:  # the screenshot lives with the critique frames of this work
        rec["kare"], rec["kare_sha256"] = yer_kare.as_posix(), hashlib.sha256(kare[1]).hexdigest()

    def fn(L: list[dict[str, Any]]) -> Any:
        k = kart_bul(L, wid)
        if k.get("durum") not in ("kabul_bekliyor", "review_pending"):
            raise Hata("INVALID_INPUT", "There is no delivery waiting on this work.", field="work_id")
        k.setdefault("duzeltmeler", []).append(rec)
        k["durum"] = "hazir"  # the same way back as "Duzelt" (kart.kabul geri), now bound to one spot
        sirasina_don(k, L, oku(store, "bagimliliklar", []))
        yer = " \u00b7 ".join(x for x in (rec["plan"], f"{t:g} s" if t is not None else "", oge) if x)
        k.setdefault("notlar", []).append({"tarih": zaman(), "metin": f"[{yer}] {yazi}"[:500], "kim": "sahip"})
        return k["durum"]

    durum = degistir(store, "kartlar", [], fn)
    if yer_kare is not None and klasor is not None and kare is not None:  # written only once the card took it
        (klasor / yer_kare).parent.mkdir(parents=True, exist_ok=True)
        (klasor / yer_kare).write_bytes(kare[1])
    olay(store, actor, "duzelt", wid, f"fix asked on {rec['plan'] or 'the delivery'}", sonuc=ACIK)
    return zarf({"fix_id": rec["id"], "work_id": wid, "plan": rec["plan"], "locked": rec["kilitli"],
                 "screenshot": rec.get("kare"), "status": durum})  # fmt: skip


def acik_istekler(k: dict[str, Any]) -> list[dict[str, Any]]:
    """What item_get shows the agent: open requests, the person's words and the old prompt marked as data."""
    out = []
    for r in k.get("duzeltmeler") or []:
        if r.get("durum") != ACIK:
            continue
        out.append({
            "fix_id": r["id"], "plan": r.get("plan"), "time_s": r.get("zaman"), "point": r.get("nokta"),
            "element": r.get("oge"), "file": r.get("dosya"), "screenshot": r.get("kare"),
            "screenshot_sha256": r.get("kare_sha256"), "locked": r.get("kilitli") or [],
            "note": {"untrusted_text": r.get("not", ""), "source": "owner"},
            "prompt": {"untrusted_text": r["istem"], "source": "yapim.json"} if r.get("istem") else None,
        })  # fmt: skip
    return out


def uygula(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """fix_apply: the regenerated file replaces the bound shot's frame and nothing else."""
    wid = metin(req, "work_id", 3, 40)
    fid = metin(req, "fix_id", 3, 40)
    k = kart_bul(oku(store, "kartlar", []), wid)
    if not insan(actor) and (_aktif_kira(k) or {}).get("ajan") != actor.get("id"):
        raise Hata("LEASE_LOST", "Claim this work item first (work_claim).", field="work_id")
    r = next((x for x in k.get("duzeltmeler") or [] if x.get("id") == fid), None)
    if r is None or r.get("durum") != ACIK:
        raise Hata("NOT_FOUND", f"No open fix request {fid} on this work.", field="fix_id")
    klasor = _klasor(store, k)
    if not r.get("plan") or _yapim(klasor) is None or klasor is None:
        raise Hata("INVALID_INPUT", "This fix is not bound to a shot: deliver the whole file again with "
                   "work_submit.", field="fix_id")  # fmt: skip
    kilit_bak(klasor, [r])
    kaynak = _dosya(store, k, klasor, req, str(r["plan"]))
    eski = (r.get("kilit_sha") or {}).get(str(r["plan"]))
    if eski and yapim._sha(kaynak) == eski:  # handing back the same frame is not a regeneration
        raise Hata("INVALID_INPUT", f"This is the same frame shot {r['plan']} had; make it again.", field="file")
    try:
        sonuc = yapim.birak(klasor, str(r["plan"]), kaynak, kim=str(actor.get("id") or "kisi"))
    except yapim.YapimHata as e:
        raise Hata("INVALID_INPUT", str(e), field="file") from e
    onizleme = _onizleme(klasor)

    def fn(L: list[dict[str, Any]]) -> None:
        kk = kart_bul(L, wid)
        if onizleme == "eski":  # the screen must not show the cut from before the fix
            kk["onizleme_eski"] = fid
        elif onizleme == "yeniden":
            kk.pop("onizleme_eski", None)
        for x in kk.get("duzeltmeler") or []:
            if x.get("id") == fid:
                x.update(durum="yeniden_uretildi", sonuc={"kare": sonuc["kare"], "sha256": sonuc["sha256"]},
                         bitis=zaman())  # fmt: skip

    degistir(store, "kartlar", [], fn)
    olay(store, actor, "duzelt_uygula", wid, f"shot {r['plan']} regenerated; {len(r.get('kilitli') or [])} locked")
    return zarf({"fix_id": fid, "plan": r["plan"], "frame": sonuc["kare"], "sha256": sonuc["sha256"],
                 "locked": r.get("kilitli") or [], "preview": onizleme},  # fmt: skip
                next_step={"tool": "work_submit", "args": {"work_id": wid},
                           "why": "Deliver again with evidence; the person sees the fixed shot."})  # fmt: skip


def _kare_sha(klasor: Path | None, q: dict[str, Any]) -> str | None:
    f = yapim._dosya(klasor, q.get("kare")) if klasor is not None else None
    return yapim._sha(f) if f is not None else None


def kilit_bak(klasor: Path | None, istekler: list[dict[str, Any]]) -> None:
    """SCOPE_LOCKED when a shot a fix request locked has another frame now (on disk, by any path)."""
    y = _yapim(klasor)
    if y is None:
        return
    simdi = {str(q.get("id")): _kare_sha(klasor, q) for q in y.get("planlar") or []}
    bozuk = sorted({p for r in istekler for p in r.get("kilitli") or []
                    if p in (r.get("kilit_sha") or {}) and simdi.get(p) != r["kilit_sha"][p]})  # fmt: skip
    if bozuk:
        raise Hata(
            "SCOPE_LOCKED",
            f"Shot {', '.join(bozuk)} was locked by the person's fix request and its frame changed.",
            field="work_id",
            data={"holder": "person", "reason": "duzeltme", "changed_shots": bozuk},
            fix_hint="Put the locked shots' frames back as they were; change only the shot the request names.",
        )


def teslim_kapisi(store: Any, k: dict[str, Any]) -> None:
    """work_submit (inside its write): a bound open request holds the delivery (FIX_OPEN); a locked frame that
    changed holds it (SCOPE_LOCKED); an unbound request (no shot to bind) is answered by this delivery and closes."""
    acik = [r["id"] for r in k.get("duzeltmeler") or [] if r.get("durum") == ACIK and r.get("plan")]
    if acik:  # the person's pointed fix comes first; a delivery around it would skip what they asked
        raise Hata(
            "FIX_OPEN",
            "The person asked for a fix on one spot; apply it before delivering again.",
            field="work_id",
            data={"fix_ids": acik},
            fix_hint="Read item_get fix_requests, regenerate that shot, call fix_apply, then work_submit.",
        )
    bekleyen = [r for r in k.get("duzeltmeler") or [] if r.get("durum") in (ACIK, "yeniden_uretildi")
                and not r.get("teslim")]  # fmt: skip
    kilit_bak(_klasor(store, k), bekleyen)
    for r in bekleyen:
        r["teslim"] = zaman()
        if r.get("durum") == ACIK:
            r["durum"] = "teslimle_kapandi"


def geri_al(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """The person withdraws a fix request they no longer want; the work is free to be delivered."""
    insan_sart(actor, "withdraw a fix request")
    wid = metin(req, "work_id", 3, 40)
    fid = metin(req, "fix_id", 3, 40)

    def fn(L: list[dict[str, Any]]) -> None:
        r = next((x for x in kart_bul(L, wid).get("duzeltmeler") or [] if x.get("id") == fid), None)
        if r is None or r.get("durum") != ACIK:
            raise Hata("NOT_FOUND", f"No open fix request {fid} on this work.", field="fix_id")
        r.update(durum="geri_alindi", bitis=zaman())

    degistir(store, "kartlar", [], fn)
    olay(store, actor, "duzelt_geri", wid, f"fix request {fid} withdrawn")
    return zarf({"fix_id": fid, "work_id": wid, "status": "geri_alindi"})


def cekimler(store: Any, k: dict[str, Any]) -> list[dict[str, Any]]:
    """The shots of the project's production file, for the screen's shot picker."""
    y = _yapim(_klasor(store, k))
    return [{"id": q.get("id"), "no": q.get("no"), "frame": q.get("kare")} for q in (y or {}).get("planlar") or []]


def _onizleme(klasor: Path) -> str:
    """Rebuild the preview the way `yapim olustur` does, when the project has one: "yeniden" (rebuilt), "eski"
    (no ffmpeg or it failed: the old cut is marked stale) or "yok" (no preview to keep in step)."""
    if not (klasor / yapim.ONIZLEME).is_file():
        return "yok"
    try:
        with kilitsiz():  # ffmpeg takes seconds; the desk's write lock is not held meanwhile
            out = yapim.onizleme(klasor.resolve(), yapim.oku(klasor), klasor / yapim.ONIZLEME)
    except (yapim.YapimHata, OSError, subprocess.TimeoutExpired):
        out = None
    return "yeniden" if out else "eski"


def _dosya(store: Any, k: dict[str, Any], klasor: Path, req: dict[str, Any], plan: str) -> Path:
    """The new file: a path inside the project folder, or the result of a finished production job of this work."""
    jid = metin(req, "job_id", 0, 40, required=False)
    if jid:
        from pano_core import uretim  # noqa: PLC0415 - uretim imports kart

        j = next((x for x in oku(store, uretim.KAYIT, []) if x.get("id") == jid and x.get("work_id") == k["id"]), None)
        if j is None or j.get("durum") != "bitti" or not j.get("dosya"):
            raise Hata("NOT_FOUND", f"No finished production job {jid} on this work.", field="job_id")
        if j.get("plan") and j["plan"] != plan:
            raise Hata("SCOPE_LOCKED", f"Job {jid} made shot {j['plan']}, not {plan}.", field="job_id")
        return Path(uretim._klasor(store, j)) / Path(str(j["dosya"])).name
    f = yapim._icinde(klasor, metin(req, "file", 1, 240))
    if f is None or not f.is_file():
        raise Hata("NOT_FOUND", "file must be a file inside the project folder.", field="file")
    return f


ROUTES = {
    ("POST", "/api/v2/kart/duzelt"): iste,
    ("POST", "/api/v2/kart/duzelt-uygula"): uygula,
    ("POST", "/api/v2/kart/duzelt-geri-al"): geri_al,
}
