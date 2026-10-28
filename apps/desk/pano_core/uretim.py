"""One Production Job contract for voice, image and video services (#386 sec. 2.4, #384 shared door).

start -> wait / poll (progress 0-100) -> result file under <workspace>/ciktilar/uretim/ -> card evidence item and a
trace line. Every service is an adapter with the same three calls (tahmin, baslat, durum); the first two are
ElevenLabs (text to speech, answers at once) and ComfyUI (queue a workflow, poll its history). Tomorrow's service is
one more adapter; the card and the canvas do not change.

Rules on our own door, never the agent's word:
- the connection's permission profile must allow it: a paid service needs "harca", a free one "yaz";
- a card with a draft step (taslak_kapisi, U3) runs no paid job until the person approves the draft;
- an agent must hold the card, and the card's approved plan (or recipe) must name this connection with an access that
  covers the job (a paid job needs "send"; "read" never spends);
- a paid connection with no money cap: every paid job needs the person's own yes on Today (one yes = one job);
- the token cap stops new work (harcama.kontrol); the connection's money cap stops a job that would pass it, and a
  job whose price is unknown when a cap is set (the person enters the unit price, so we never guess money).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any

from pano_core import guvenlik, mcp_agi
from pano_core.kart import (
    Hata,
    _aktif_kira,
    baglanti_adi,
    degistir,
    insan,
    kart_bul,
    kilitsiz,
    m,
    metin,
    oku,
    olay,
    sha256_json,
    yeni_id,
    zaman,
    zarf,
)

KAYIT = "uretim_isleri"
DURUMLAR = ("calisiyor", "bitti", "hata")
EN_BUYUK = 200 * 1024 * 1024  # a result file larger than this is refused (a video job stays under it)

# (method, url, headers, body) -> (status, headers, bytes). Tests swap this for an offline fake; no real paid call.
Tasima = Callable[[str, str, dict[str, str], bytes | None], tuple[int, dict[str, str], bytes]]


def _http(method: str, url: str, headers: dict[str, str], body: bytes | None) -> tuple[int, dict[str, str], bytes]:
    req = urllib.request.Request(url, data=body, headers=headers, method=method)  # noqa: S310 - http(s) checked at add
    try:
        with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(EN_BUYUK + 1)
    except urllib.error.HTTPError as e:
        return e.code, {}, e.read(4000)
    except OSError as e:
        return 0, {}, str(e).encode()[:300]


TASIMA: Tasima = _http


def _anahtar(bid: str) -> str:
    from pano_core import ajanlar  # noqa: PLC0415

    try:
        return ajanlar.anahtarlik().get_password(ajanlar.SERVICE, bid) or ""
    except ajanlar.AnahtarlikYok:
        return ""


# ---------------------------------------------------------------- adapters
class ElevenLabs:
    """POST /v1/text-to-speech/{voice_id}: the audio comes back in the answer, so the job finishes at start."""

    taban = "https://api.elevenlabs.io"

    @staticmethod
    def girdi(g: dict[str, Any]) -> dict[str, Any]:
        text = str(g.get("text") or "").strip()
        voice = str(g.get("voice_id") or "")
        if not 1 <= len(text) <= 5000:
            raise Hata("INVALID_INPUT", "input.text must be 1..5000 characters.", field="input")
        if not re.fullmatch(r"[A-Za-z0-9]{8,40}", voice):
            raise Hata("INVALID_INPUT", "input.voice_id must be an ElevenLabs voice id.", field="input")
        return {"text": text, "voice_id": voice, "model_id": str(g.get("model_id") or "eleven_multilingual_v2")[:60]}

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return len(g["text"]) / 1000  # the price unit: 1000 characters

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        key = _anahtar(x["id"])
        if not key:
            raise Hata("INVALID_INPUT", "This connection has no key; add it in Connections.", field="baglanti")
        url = f"{cls.taban}/v1/text-to-speech/{urllib.parse.quote(g['voice_id'])}?output_format=mp3_44100_128"
        body = json.dumps({"text": g["text"], "model_id": g["model_id"]}).encode()
        st, _, data = TASIMA("POST", url, {"xi-api-key": key, "Content-Type": "application/json"}, body)
        if st != 200 or not data:
            return {"durum": "hata", "hata": f"ElevenLabs answered {st}"}
        return {"durum": "bitti", "ilerleme": 100, "dosya": data, "uzanti": "mp3"}

    @staticmethod
    def durum(x: dict[str, Any], ref: str) -> dict[str, Any]:
        return {"durum": "hata", "hata": "nothing to poll"}  # never reached: the job ends at start


class ComfyUI:
    """POST /prompt (an API-format workflow) -> prompt_id; GET /history/{id} until outputs; GET /view for the file."""

    @staticmethod
    def girdi(g: dict[str, Any]) -> dict[str, Any]:
        wf = g.get("workflow")
        if not isinstance(wf, dict) or not wf or len(json.dumps(wf)) > 200_000:
            raise Hata(
                "INVALID_INPUT", "input.workflow must be a ComfyUI API-format workflow (an object).", field="input"
            )
        return {"workflow": wf}

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return 1.0  # one job

    @staticmethod
    def _uc(x: dict[str, Any]) -> str:
        return str(x.get("uc") or "http://127.0.0.1:8188").rstrip("/")

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps({"prompt": g["workflow"], "client_id": "ellipix"}).encode()
        st, _, data = TASIMA("POST", cls._uc(x) + "/prompt", {"Content-Type": "application/json"}, body)
        try:
            pid = str(json.loads(data or b"{}").get("prompt_id") or "")
        except ValueError:
            pid = ""
        if st != 200 or not pid:
            return {"durum": "hata", "hata": f"ComfyUI answered {st}"}
        return {"durum": "calisiyor", "ilerleme": 0, "ref": pid}

    @classmethod
    def durum(cls, x: dict[str, Any], ref: str) -> dict[str, Any]:
        uc = cls._uc(x)
        st, _, data = TASIMA("GET", f"{uc}/history/{urllib.parse.quote(ref)}", {}, None)
        try:
            h = (json.loads(data or b"{}") or {}).get(ref) if st == 200 else None
        except ValueError:
            h = None
        if not h:  # still queued or running: say where it stands
            st, _, data = TASIMA("GET", f"{uc}/queue", {}, None)
            try:
                q = json.loads(data or b"{}")
            except ValueError:
                q = {}
            calisan = any(ref in json.dumps(i) for i in q.get("queue_running") or [])
            return {"durum": "calisiyor", "ilerleme": 50 if calisan else 5}
        if (h.get("status") or {}).get("status_str") == "error":
            return {"durum": "hata", "hata": "ComfyUI reported an error"}
        for out in (h.get("outputs") or {}).values():
            for kind in ("images", "gifs", "videos"):
                for f in out.get(kind) or []:
                    q = urllib.parse.urlencode(
                        {
                            "filename": f.get("filename", ""),
                            "subfolder": f.get("subfolder", ""),
                            "type": f.get("type", "output"),
                        }
                    )
                    st, _, blob = TASIMA("GET", f"{uc}/view?{q}", {}, None)
                    if st == 200 and blob:
                        ext = os.path.splitext(str(f.get("filename", "")))[1].lstrip(".").lower() or "png"
                        return {"durum": "bitti", "ilerleme": 100, "dosya": blob, "uzanti": ext[:8]}
        return {"durum": "hata", "hata": "ComfyUI finished without an output file"}


ADAPTORLER: dict[str, Any] = {"elevenlabs": ElevenLabs, "comfyui": ComfyUI}


# ---------------------------------------------------------------- the job
def _klasor(store: Any, job: Any = None) -> str:
    root = getattr(store, "root", None)
    if not root:
        raise Hata("INTERNAL", "This workspace has no folder for result files.")
    here = store.yer_kok(job) if job is not None and hasattr(store, "yer_kok") else None
    if here is not None:  # #441: a "keep on this computer only" project's result stays on this computer
        return os.path.join(str(here), "ciktilar", "uretim")
    return os.path.join(os.path.dirname(root), "ciktilar", "uretim")


def _onayli_plan(store: Any, k: dict[str, Any]) -> list[dict[str, Any]]:
    """The rows of the card's approved plan or recipe; [] when nothing is approved. A row the person dropped when
    approving is not here (baglantilar.plan_cikar)."""
    po = k.get("plan_onay") or {}
    if po.get("tarif"):
        t = next((x for x in oku(store, "tarifler", []) if x.get("id") == po.get("id") and not x.get("arsiv")), None)
        return list((t or {}).get("baglantilar") or [])
    o = next((x for x in oku(store, "onaylar_v2", []) if x.get("id") == po.get("id")), {})
    return list((o.get("yuk") or {}).get("baglantilar") or []) if guvenlik.onay_gecerli(store, o) else []


def _kontrol(store: Any, actor: dict[str, Any], k: dict[str, Any], x: dict[str, Any]) -> None:
    kat = mcp_agi.KATALOG[x["katalog"]]
    gerek = "harca" if kat["ucretli"] else "yaz"
    profil = x.get("profil", "oku")
    if mcp_agi.PROFILLER.index(profil) < mcp_agi.PROFILLER.index(gerek):
        raise Hata(
            "SCOPE_DENIED",
            f"{x.get('ad')} may only '{profil}'; this job needs '{gerek}'. Only the person can change it.",
            field="baglanti",
            fix_hint="Ask the person with human_ask to change the permission in Ellipix > Connections.",
        )
    if insan(actor):
        return
    kira = _aktif_kira(k) or {}
    if kira.get("ajan") != actor.get("id"):
        raise Hata("LEASE_LOST", "Claim this work item first (work_claim).", field="work_id")
    ad = str(x.get("ad", "")).casefold()
    erisim = [r.get("access") for r in _onayli_plan(store, k) if str(r.get("name", "")).casefold() == ad]
    if not erisim:
        raise Hata(
            "SCOPE_DENIED",
            f"{x.get('ad')} is not in this job's approved plan.",
            field="baglanti",
            fix_hint="Claim again with this connection in your plan; the person approves it on Today.",
        )
    # audit #1: the name is not enough; the access the person approved must cover the job ("read" never spends)
    if not any(
        mcp_agi.PROFILLER.index(mcp_agi.ERISIM_PROFIL.get(str(e), "oku")) >= mcp_agi.PROFILLER.index(gerek)
        for e in erisim
    ):
        need = "send" if gerek == "harca" else "write"
        raise Hata(
            "SCOPE_DENIED",
            f"The approved plan lets {x.get('ad')} only '{', '.join(map(str, erisim))}'; this job needs '{need}'.",
            field="baglanti",
            fix_hint=f'Claim again with {{"name": "{x.get("ad")}", "access": "{need}"}} in your plan; '
            "the person approves it on Today.",
        )
    from pano_core import harcama  # noqa: PLC0415

    harcama.kontrol(store)


def _tek_onay(store: Any, actor: dict[str, Any], k: dict[str, Any], x: dict[str, Any], g: dict[str, Any]) -> str:
    """No money cap on a paid connection: every paid job needs the person's own yes, once (audit #2). The yes is bound
    to this card, this connection and this exact input; one yes = one job. No amount on the card (#395)."""
    me = str(actor.get("id") or "")
    anahtar = sha256_json([k["id"], x["id"], g])
    out: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        mine = [
            o
            for o in L
            if o.get("eylem") == "uretim" and o.get("kimden") == me and (o.get("yuk") or {}).get("anahtar") == anahtar
        ]
        yes = next((o for o in mine if guvenlik.onay_gecerli(store, o) and not o.get("kullanildi")), None)
        if yes is not None:
            yes["kullanildi"] = zaman()
            out["onay"] = yes["id"]
            return
        wait = next((o for o in mine if o.get("durum") == "bekliyor"), None)
        if wait is None and mine and mine[-1].get("durum") == "reddedildi":
            out["red"] = mine[-1]
            return
        if wait is None:
            ne = m("uretim_ne_ses", n=len(g["text"])) if "text" in g else m("uretim_ne_is")
            servis = str(x.get("ad") or x["katalog"])
            wait = {
                "id": yeni_id("apr", 10),
                "baslik": m(
                    "uretim_onay_baslik", ad=baglanti_adi(me) or me, servis=servis, is_=str(k.get("baslik", ""))[:60]
                ),
                "eylem": "uretim",
                "yuk": {"work_id": k["id"], "baglanti": x["id"], "anahtar": anahtar, "ajan": me},
                "neden": m("uretim_onay_neden", servis=servis, ne=ne),
                "durum": "bekliyor",
                "kim": "sahibi",
                "kimden": me,
                "proje": k.get("proje") or None,
                "tarih": zaman(),
            }
            L.append(wait)
            out["yeni"] = True
        out["bekle"] = wait["id"]

    degistir(store, "onaylar_v2", [], fn)
    if "onay" in out:
        return str(out["onay"])
    if "red" in out:
        raise Hata(
            "SCOPE_DENIED",
            "The person turned this paid job down; do not run it.",
            data={
                "approval_id": out["red"]["id"],
                "person_note": {"untrusted_text": str(out["red"].get("karar_notu", ""))[:300]},
            },
            fix_hint="Ask with human_ask, or ask the person to set a monthly cap in Connections.",
        )
    if out.get("yeni"):
        olay(store, actor, "uretim_sor", out["bekle"], f"{x['katalog']}: one paid job waiting for the person")
    raise Hata(
        "PENDING",
        f"{x.get('ad')} has no monthly cap, so each paid job needs the person's yes on Today.",
        data={"approval_id": out["bekle"]},
        fix_hint="Tell the person a card waits on Today; start the same job again after they approve.",
    )


def _tahmin(x: dict[str, Any], adaptor: Any, g: dict[str, Any]) -> int | None:
    kat = mcp_agi.KATALOG[x["katalog"]]
    if not kat["ucretli"]:
        return 0
    birim = x.get("birim_kurus")
    return None if birim is None else round(adaptor.birim(g) * int(birim))


def _sonuc(store: Any, actor: dict[str, Any], j: dict[str, Any], r: dict[str, Any]) -> None:
    """Apply one adapter answer to the job: progress, or the file + evidence + trace when it ends."""
    if r["durum"] == "bitti":
        blob = r["dosya"]
        if len(blob) > EN_BUYUK:
            r = {"durum": "hata", "hata": "the result file is too large"}
        else:
            klasor = _klasor(store, j)
            os.makedirs(klasor, exist_ok=True)
            ad = f"{j['id']}.{re.sub(r'[^a-z0-9]', '', str(r.get('uzanti') or 'bin'))[:8] or 'bin'}"
            with open(os.path.join(klasor, ad), "wb") as f:
                f.write(blob)
            sha = hashlib.sha256(blob).hexdigest()
            yol = f"ciktilar/uretim/{ad}"
            j.update(dosya=yol, sha256=sha, boyut=len(blob), evidence={"type": "file", "value": yol, "sha256": sha})
    j["durum"] = r["durum"]
    j["ilerleme"] = int(r.get("ilerleme", j.get("ilerleme", 0)))
    if r["durum"] == "hata":
        j["hata"] = str(r.get("hata") or "")[:200]
        j["harcanan_kurus"] = 0  # a failed call is not counted as spent
    if r["durum"] != "calisiyor":
        j["bitis"] = zaman()
        mcp_agi.iz_yaz(
            store,
            actor,
            j["work_id"],
            j["ad"],
            j["servis"] + ".result",
            "ok" if r["durum"] == "bitti" else "hata",
            j.get("harcanan_kurus"),
            ozet=j.get("dosya") or j.get("hata", ""),
        )
        olay(store, actor, "uretim_" + r["durum"], j["work_id"], f"{j['servis']} job {j['id']}: {r['durum']}")


def _gorunum(j: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in j.items() if k != "girdi"}


def baslat(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/uretim/baslat {work_id, baglanti, input}: start one production job on a connected service."""
    wid = metin(req, "work_id", 3, 60)
    k = kart_bul(oku(store, "kartlar", []), wid)
    x = mcp_agi.bul(store, metin(req, "baglanti", 2, 40))
    if x is None or x.get("durum", "bagli") != "bagli":
        raise Hata("NOT_FOUND", "No such connected service.", field="baglanti", fix_hint="See /api/v2/dis-baglanti.")
    adaptor = ADAPTORLER.get(str(x.get("katalog")))
    if adaptor is None:
        raise Hata("INVALID_INPUT", f"{x.get('ad')} has no production job yet.", field="baglanti")
    g = adaptor.girdi(req.get("input") if isinstance(req.get("input"), dict) else {})
    plan = metin(req, "plan", 0, 80, required=False) or None  # U2: the shot this job makes (yapim.json plan id)
    acik = {str(r["plan"]) for r in k.get("duzeltmeler") or [] if r.get("durum") == "acik" and r.get("plan")}
    if acik and plan not in acik:  # a pointed fix is open: only that shot may be made again; the rest stays locked
        raise Hata(
            "SCOPE_LOCKED",
            f"A fix is open on shot {', '.join(sorted(acik))}; the other shots are locked until it is applied.",
            field="plan",
            data={"holder": "person", "reason": "duzeltme", "open_shots": sorted(acik)},
            fix_hint=f'Start the job with "plan": "{sorted(acik)[0]}", then fix_apply with its job_id.',
        )
    if mcp_agi.KATALOG[x["katalog"]]["ucretli"] and (k.get("taslak_kapisi") or {}).get("durum") == "bekliyor":
        # U3: cheap draft first; the paid finish route runs only after the person approves the draft (people too)
        raise Hata(
            "SCOPE_LOCKED",
            f"{x.get('ad')} is a paid finish route; this card's draft is not approved yet.",
            field="work_id",
            data={"holder": "person", "reason": "taslak_onayi"},
            fix_hint="Make the draft on a free or local route, then the person approves it: "
            "POST /api/v2/plan/onizleme-onay {work_id}.",
        )
    _kontrol(store, actor, k, x)
    tahmin = _tahmin(x, adaptor, g)
    tavan = x.get("tavan_kurus")
    if tavan is not None:
        bu_ay = mcp_agi.ay_harcama(store, x["id"])
        if tahmin is None or bu_ay + tahmin > int(tavan):
            raise Hata(
                "BUDGET_CAP",
                f"{x.get('ad')}: this month {mcp_agi.tl(bu_ay)} of {mcp_agi.tl(int(tavan))}; "
                + ("the price of this job is unknown." if tahmin is None else f"this job ~{mcp_agi.tl(tahmin)}."),
                data={"month_kurus": bu_ay, "cap_kurus": tavan, "estimate_kurus": tahmin},
                fix_hint="Ask the person with human_ask: raise the cap or set the unit price in Connections.",
            )
    onay = None
    ucretli = mcp_agi.KATALOG[x["katalog"]]["ucretli"]
    # no cap, or (#406) a session that read outside text, or a secret in the input: this one job needs a yes
    if (
        ucretli
        and not insan(actor)
        and (tavan is None or guvenlik.bayrakli(store, str(actor.get("id") or "")) or guvenlik.sirlar(store, g))
    ):
        onay = _tek_onay(store, actor, k, x, g)
    po = k.get("plan_onay") or {}
    j = {
        "id": yeni_id("prd", 10),
        "work_id": k["id"],
        "baglanti": x["id"],
        "ad": x.get("ad"),
        "servis": x["katalog"],
        "durum": "calisiyor",
        "ilerleme": 0,
        "tahmini_kurus": tahmin,
        "harcanan_kurus": tahmin,  # what we count is our estimate from the person's unit price, marked as such
        "tahmini": True,
        "plan": plan,
        "tarif": po.get("id") if po.get("tarif") and not insan(actor) else None,  # a recipe's spend is its own
        "onay": onay,
        "kim": actor.get("id"),
        "tarih": zaman(),
    }
    mcp_agi.iz_yaz(store, actor, k["id"], j["ad"], j["servis"] + ".start", "bekliyor", tahmin)
    # the job is on record (and counts against the cap) before the outside call; the call itself runs without the
    # desk's global write lock (audit #11), then its answer is saved with its own versioned write
    # #406 spend reservation: the cap is checked again inside the same versioned write that books the job, so two
    # parallel starts can never both pass a cap only one of them fits
    asim: dict[str, int] = {}

    def ayir(L: list[dict[str, Any]]) -> None:
        asim.clear()
        if tavan is not None:
            ay = zaman()[:7]
            bu_ay = sum(
                int(y.get("harcanan_kurus") or 0)
                for y in L
                if y.get("baglanti") == x["id"] and str(y.get("tarih", ""))[:7] == ay
            )
            if tahmin is None or bu_ay + tahmin > int(tavan):
                asim["bu_ay"] = bu_ay
                return
        L.append(dict(j))

    degistir(store, KAYIT, [], ayir)
    if asim:  # shortcut: a yes used just before (no-cap path) is spent; a cap and a per-job yes rarely meet
        raise Hata(
            "BUDGET_CAP",
            f"{x.get('ad')}: another job took the rest of this month's cap {mcp_agi.tl(int(tavan or 0))}.",
            data={"month_kurus": asim["bu_ay"], "cap_kurus": tavan, "estimate_kurus": tahmin},
            fix_hint="Ask the person with human_ask: raise the cap in Connections.",
        )
    with kilitsiz():
        r = adaptor.baslat(x, g)
    j["ref"] = r.get("ref", "")
    _sonuc(store, actor, j, r)
    _kaydet(store, j)
    return zarf(_gorunum(j))


def _kaydet(store: Any, j: dict[str, Any]) -> None:
    def fn(L: list[dict[str, Any]]) -> None:
        for i, y in enumerate(L):
            if y.get("id") == j["id"]:
                L[i] = j

    degistir(store, KAYIT, [], fn)


def durum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/uretim/durum?id=: poll a running job once; a finished one answers what it ended with."""
    jid = metin(req, "id", 3, 40)
    j = next((x for x in oku(store, KAYIT, []) if x.get("id") == jid), None)
    if j is None:
        raise Hata("NOT_FOUND", f"No production job {jid}.", field="id")
    if not insan(actor) and j.get("kim") != actor.get("id"):
        raise Hata("SCOPE_DENIED", "Only the agent that started this job can poll it.", field="id")
    if j["durum"] != "calisiyor":
        return zarf(_gorunum(j))
    x = mcp_agi.bul(store, j["baglanti"]) or {}
    r = ADAPTORLER[j["servis"]].durum(x, j.get("ref", ""))
    _sonuc(store, actor, j, r)
    _kaydet(store, j)
    return zarf(_gorunum(j))


def kart_isleri(store: Any, wid: str) -> list[dict[str, Any]]:
    return [_gorunum(j) for j in oku(store, KAYIT, []) if j.get("work_id") == wid][-20:]


ROUTES = {
    ("POST", "/api/v2/uretim/baslat"): baslat,
    ("GET", "/api/v2/uretim/durum"): durum,
}
