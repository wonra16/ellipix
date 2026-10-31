"""Bring your own (#444, pillar 3): an MCP server, an HTTP API, a model address or a cloud/IDE agent the person brings
becomes one capability card after one security gate. Plus awesome-list intake (candidates only, nothing runs).

One adapter contract for every kind (``okuyucu``): ``tanim -> (araclar, hedefler, bilgi)``. A tool is
{name, description, inputSchema?, annotations?}, the shape MCP's tools/list gives; an OpenAPI operation, a model and
a cloud agent's five verbs (baslat, durum, sonuc, mesaj, iptal; 3-BAGLANTI-KATMANI sec. 4) are turned into the same
shape. The card it becomes has the schema of packages/yetenek/kartlar.json (rota_shared.yetenek) with
``kaynak: ["kisi"]``, so the step picker (yetenek.sec) can offer it.

The gate (``denetle``, "Kapi 5 adim" of 3-BAGLANTI-KATMANI sec. 2, before first use):
- the tool list is read (manifest); unreadable = yellow, the person may still add it;
- each tool gets a class: read, write, human work (publish, pay, message) or personal data of others;
- write tools start OFF; one that the person turns on asks for an approval card on every call (one yes = one call,
  bound to the exact arguments; the same signed approvals as baglantilar.kapi, guvenlik #406);
- network destinations are listed; plain http to another computer is yellow;
- a secret sits only in the OS keychain (ajanlar.anahtarlik); one written into an address or a command is red;
- tool descriptions pass the Radar's prompt-injection rules (apps/radar/gate.py): a strong sign closes that tool
  (red), a weak one is yellow;
- before any of that, a static scan of every text it brings (pano_core.on_tarama, E1): unpinned packages, hidden
  Unicode, injection in its files, leak addresses, reads of SSH keys or the home folder; red there = not added;
- licence note from rota_shared.yetenek.lisans_bayraklari; the description print is pinned ("rug pull"): when it
  changes, every tool closes until the person looks again.
Red only for security, personal data and human work; everything else is yellow with one plain sentence, and the person
decides (``ekle`` needs every yellow row acknowledged).
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any
from urllib.parse import quote, urlencode, urljoin, urlparse

from rota_shared import cikis, model_istemci, ortam, yetenek

from pano_core import ajanlar, on_tarama
from pano_core.kart import Hata, degistir, insan_sart, m, metin, oku, olay, sha256_json, yeni_id, zaman, zarf

KAYIT = "getirilenler"
ADAY = "getir_adaylar"
TURLER = ("mcp", "api", "model", "ajan")
RADAR = Path(__file__).resolve().parents[2] / "radar"
EN_COK_ARAC = 200
YARIM_NOTU = "\n\n[unfinished: the answer limit of the care setting cut it]"  # OZEN finding 4: never silent
EN_COK_BAYT = 2 * 1024 * 1024
LOOPBACK = ajanlar.LOOPBACK

# a cloud or IDE agent: the five verbs every one of them fits (3-BAGLANTI-KATMANI sec. 4, read from their docs)
FIILLER = (("baslat", "yaz"), ("durum", "oku"), ("sonuc", "oku"), ("mesaj", "yaz"), ("iptal", "yaz"))
AJANLAR: dict[str, dict[str, str]] = {
    "cursor": {"ad": "Cursor Cloud Agents", "uc": "https://api.cursor.com/v1", "baglanti": "API (anahtar)"},
    "jules": {"ad": "Jules", "uc": "https://jules.googleapis.com/v1alpha", "baglanti": "API (anahtar)"},
    "copilot": {"ad": "GitHub Copilot cloud agent", "uc": "https://api.github.com", "baglanti": "API (anahtar)"},
    "devin": {"ad": "Devin", "uc": "https://api.devin.ai/v3", "baglanti": "API (anahtar)"},
    "claude_code": {"ad": "Claude Code", "uc": "", "baglanti": "MCP (ellipix connect)"},
    "codex": {"ad": "Codex", "uc": "", "baglanti": "MCP (ellipix connect)"},
    "opencode": {"ad": "OpenCode", "uc": "", "baglanti": "MCP (ellipix connect)"},
}

# tool names, snake_cased: what a tool does decides its class (MCP annotations first)
OKU = re.compile(
    r"^(get|list|read|search|find|fetch|query|describe|show|view|status|health|lookup|count|check|inspect|browse"
    r"|preview|ping|sohbet|durum|sonuc|resolve)(_|$)"
)
INSAN_ISI = re.compile(
    r"(^|_)(publish|tweet|retweet|repost|post_(tweet|status|message|comment|to_\w+)|send_(email|mail|message|sms|dm"
    r"|money|payment|tweet|invite)|reply_(email|mail|message|tweet)|pay|payment|charge|purchase|buy|checkout|refund"
    r"|transfer|transfer_(money|funds)|place_order|create_(order|payment|invoice|charge|post|tweet)|delete)(_|$)"
    # a verb that acts as the person when it leads the name (get_post, list_likes stay reads)
    r"|^(like|unlike|follow|unfollow|post|reply|dm|quote)(_|$)"
)
BASKASININ_VERISI = re.compile(r"(^|_)(contacts?|address_book|phone_numbers?|location|gps|track_\w+|linkedin)(_|$)")
KENDI_POSTASI = re.compile(r"(^|_)(inbox|emails?|mail|messages?|sms|dms?)(_|$)")
LINKEDIN = re.compile(r"(^|\.)linkedin\.com$", re.I)
URL = re.compile(r"https?://[^\s\"'<>)\]]+", re.I)
SIR_PARAM = re.compile(
    r"([?&](api[_-]?key|key|token|access_token|secret|password|auth)=[^&\s]{8,})"
    r"|(--?(api[_-]?key|token|secret|password)[= ]\S{8,})",
    re.I,
)
GH = re.compile(r"^https?://(www\.)?github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+?)(\.git)?/?$", re.I)
LISTE_SATIRI = re.compile(
    r"^\s*[-*+]\s+(?:\*\*)?\[([^\]]{1,120})\]\((https?://[^)\s]+)\)(?:\*\*)?\s*[-:\u2013\u2014]?\s*(.*)$"
)
BASLIK = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
EN_COK_ADAY = 300
EN_COK_DEPO_SORGU = 30  # anonymous GitHub API: 60 requests an hour (radar collect.list_diff uses the same route)

Getir = Callable[[str], bytes]


# ---------------------------------------------------------------- the Radar's own modules (shared by file)
def _radar(ad: str) -> ModuleType | None:
    """apps/radar/<ad>.py under its own name (the desk ships beside the Radar; a build without it has none)."""
    tam = f"rota_radar_{ad}"
    if tam in sys.modules:
        return sys.modules[tam]
    yol = RADAR / f"{ad}.py"
    spec = importlib.util.spec_from_file_location(tam, yol) if yol.exists() else None
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[tam] = mod
    spec.loader.exec_module(mod)
    return mod


def _acik_getir(url: str) -> bytes:
    """A public page through the Radar's one polite fetch (SSRF guard, size cap, a refusal raises Blocked)."""
    paths = _radar("paths")
    if paths is None:
        raise OSError("radar fetch is not in this build")
    return bytes(paths.fetch(url, 20))


GETIR: Getir = _acik_getir  # tests put a recorded answer here; nothing in a test reaches the web


def _tara(text: str) -> dict[str, Any]:
    gate = _radar("gate")
    if gate is None:
        return {"karar": "supheli", "denetlenemedi": True, "kural": []}
    return dict(gate.check(text))


# ---------------------------------------------------------------- readers (the adapter contract)
def _yerel_istek(
    url: str,
    govde: Any = None,
    hdr: dict[str, str] | None = None,
    yontem: str = "",
    sure: int = 15,
    sinir: int = EN_COK_BAYT,
) -> tuple[int, dict[str, str], bytes]:
    """One request to the address the person typed (their own server, often on this computer)."""
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("http(s) only")
    model_istemci.adres_kapisi(url)
    h = {"Accept": "application/json, text/event-stream", **(hdr or {})}
    data = None
    if govde is not None:
        data, h["Content-Type"] = json.dumps(govde).encode(), "application/json"
    req = urllib.request.Request(url, data=data, headers=h, method=yontem or ("POST" if data else "GET"))  # noqa: S310
    try:
        with urllib.request.urlopen(req, timeout=sure) as r:  # noqa: S310 - http(s) checked above
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(sinir)
    except urllib.error.HTTPError as e:
        return e.code, {}, b""


def _jsonrpc_cevap(govde: bytes, tur: str, rid: int) -> dict[str, Any]:
    """A JSON-RPC answer, plain JSON or one event of an event stream (MCP streamable HTTP)."""
    adaylar = [govde]
    if "event-stream" in tur:
        adaylar = [
            ln[5:].strip().encode() for ln in govde.decode("utf-8", "replace").splitlines() if ln.startswith("data:")
        ]
    for a in adaylar:
        try:
            msg = json.loads(a)
        except ValueError:
            continue
        if isinstance(msg, dict) and msg.get("id") == rid:
            return msg
    return {}


INIT = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "ellipix-kapi", "version": "1"},
    },
}


def _mcp_oturum(uc: str, anahtar: str) -> dict[str, str]:
    """initialize + initialized; the headers every later request of this session carries."""
    hdr = {"MCP-Protocol-Version": "2025-06-18"}
    if anahtar:
        hdr["Authorization"] = f"Bearer {anahtar}"
    kod, h, b = _yerel_istek(uc, INIT, hdr)
    if kod != 200 or "result" not in _jsonrpc_cevap(b, h.get("content-type", ""), 1):
        raise ValueError(f"initialize {kod}")
    if h.get("mcp-session-id"):
        hdr["Mcp-Session-Id"] = h["mcp-session-id"]
    _yerel_istek(uc, {"jsonrpc": "2.0", "method": "notifications/initialized"}, hdr)
    return hdr


def _rpc(uc: str, hdr: dict[str, str], yontem: str, params: dict[str, Any], rid: int, **kw: Any) -> dict[str, Any]:
    kod, h, b = _yerel_istek(uc, {"jsonrpc": "2.0", "id": rid, "method": yontem, "params": params}, hdr, **kw)
    msg = _jsonrpc_cevap(b, h.get("content-type", ""), rid)
    if kod != 200 or not isinstance(msg.get("result"), dict):
        raise ValueError(f"{yontem} {kod}")
    return dict(msg["result"])


def mcp_http(uc: str, anahtar: str = "") -> list[dict[str, Any]]:
    hdr = _mcp_oturum(uc, anahtar)
    araclar: list[dict[str, Any]] = []
    imlec = None
    for i in range(10):  # paginated tools/list (nextCursor)
        res = _rpc(uc, hdr, "tools/list", {"cursor": imlec} if imlec else {}, 2 + i)
        araclar += [t for t in res.get("tools") or [] if isinstance(t, dict)]
        imlec = res.get("nextCursor")
        if not imlec or len(araclar) >= EN_COK_ARAC:
            break
    return araclar[:EN_COK_ARAC]


def _stdio(komut: list[str], son: dict[str, Any], env_ek: dict[str, str], sure: int = 30) -> dict[str, Any]:
    """Runs the command once in an empty temp folder with no inherited secrets (only the keys the person gave it,
    from the keychain) and returns the result of ``son`` (id 2)."""
    msgs = [INIT, {"jsonrpc": "2.0", "method": "notifications/initialized"}, {"jsonrpc": "2.0", "id": 2, **son}]
    with tempfile.TemporaryDirectory(prefix="rota-kapi-") as tmp:
        # d9: the shared allowlist, with the home and temp folders moved into the empty one
        env = ortam.temiz({"HOME": tmp, "USERPROFILE": tmp, "TEMP": tmp, "TMP": tmp, "TMPDIR": tmp, **env_ek})
        p = subprocess.run(  # noqa: S603 - the person's own command, run on their press or approved call, no shell
            komut,
            input="".join(json.dumps(x) + "\n" for x in msgs),
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=tmp,
            env=env,
            timeout=sure,
            check=False,
        )
    for ln in p.stdout.splitlines():
        try:
            msg = json.loads(ln)
        except ValueError:
            continue
        if isinstance(msg, dict) and msg.get("id") == 2 and isinstance(msg.get("result"), dict):
            return dict(msg["result"])
    raise ValueError("no answer")


def mcp_stdio(komut: list[str], env_ek: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """The tool list of a stdio server. Only after the person pressed "look" for this command (``calistir``)."""
    res = _stdio(komut, {"method": "tools/list", "params": {}}, env_ek or {})
    return [t for t in res.get("tools") or [] if isinstance(t, dict)][:EN_COK_ARAC]


def openapi_araclar(spec: dict[str, Any]) -> tuple[list[dict[str, Any]], list[str]]:
    """OpenAPI operations as tools (GET/HEAD read, any other method writes) and the servers they reach."""
    araclar = []
    for yol, ops in (spec.get("paths") or {}).items():
        if not isinstance(ops, dict):
            continue
        for yontem, op in ops.items():
            if yontem.lower() not in ("get", "head", "post", "put", "patch", "delete") or not isinstance(op, dict):
                continue
            ad = str(op.get("operationId") or f"{yontem}_{yol}")
            araclar.append(
                {
                    "name": re.sub(r"[^A-Za-z0-9_]+", "_", ad).strip("_")[:60],
                    "description": str(op.get("summary") or op.get("description") or "")[:1000],
                    "annotations": {"readOnlyHint": yontem.lower() in ("get", "head")},
                    "rota_sinif": "oku" if yontem.lower() in ("get", "head") else "yaz",  # HTTP's own rule
                    "istek": {"yontem": yontem.upper(), "yol": str(yol)},
                }
            )
    servers = [str(s.get("url")) for s in spec.get("servers") or [] if isinstance(s, dict) and s.get("url")]
    return araclar[:EN_COK_ARAC], servers


# ---------------------------------------------------------------- the gate
def _snake(ad: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", ad).lower()).strip("_")


def sinif(arac: dict[str, Any]) -> str:
    """oku | yaz | insan (publish, pay, message: the person's own work) | kisisel (other people's data).
    Tur 14 audit: the tool author's annotations are untrusted (MCP spec). A tool reads only when our own rule says so:
    its name, or our adapter's ``rota_sinif`` (HTTP GET/HEAD, our agent verbs); the author's hints only make it
    stricter (readOnlyHint false or destructiveHint true turn a read name into a write)."""
    ad = _snake(str(arac.get("name") or ""))
    if INSAN_ISI.search(ad):
        return "insan"
    if BASKASININ_VERISI.search(ad):
        return "kisisel"
    ann: dict[str, Any] = arac["annotations"] if isinstance(arac.get("annotations"), dict) else {}
    bizim = arac.get("rota_sinif")
    okur = bizim == "oku" if bizim in ("oku", "yaz") else bool(OKU.search(ad))
    if okur and ann.get("readOnlyHint") is not False and ann.get("destructiveHint") is not True:
        return "oku"
    return "yaz"


def _disaridan(araclar: list[Any]) -> list[dict[str, Any]]:
    """A tool list from outside (a server's answer, a pasted manifest): ``rota_sinif`` is ours alone to set."""
    return [{k: v for k, v in a.items() if k != "rota_sinif"} for a in araclar if isinstance(a, dict)][:EN_COK_ARAC]


def _alanlar(a: dict[str, Any]) -> dict[str, Any]:
    """The argument names of a tool (the slot chain fills the prompt into the right one)."""
    sema = a.get("inputSchema") if isinstance(a.get("inputSchema"), dict) else {}
    alan = sema.get("properties")
    return alan if isinstance(alan, dict) else {}


def _satir(kod: str, renk: str, **kw: Any) -> dict[str, Any]:
    return {"kod": kod, "renk": renk, **kw, "neden": m("gk_" + kod, **kw)}


def hedefler(tanim: dict[str, Any], araclar: list[dict[str, Any]], ek: list[str]) -> list[str]:
    """Every host the connection names: its address, the API servers, addresses in the command and descriptions."""
    adresler = [str(tanim.get("uc") or ""), *ek, *[x for a in tanim.get("komut") or [] for x in URL.findall(str(a))]]
    adresler += [u for a in araclar for u in URL.findall(str(a.get("description") or ""))]
    out: list[str] = []
    for a in adresler:
        u = urlparse(a)
        if u.scheme in ("http", "https") and u.hostname and f"{u.scheme}://{u.netloc}" not in out:
            out.append(f"{u.scheme}://{u.netloc}")
    return out[:30]


def denetle(
    tanim: dict[str, Any],
    araclar: list[dict[str, Any]] | None,
    ag: list[str],
    dosyalar: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """The gate's report: rows (kod, renk sari | kirmizi, neden), the tools with class and on/off, the print."""
    rows: list[dict[str, Any]] = []
    adlar = {f["ad"] for f in dosyalar or []}
    for kod, renk, kw in on_tarama.tara(tanim, araclar, dosyalar, _tara):
        rows.append({**_satir(kod, renk, **kw), **({"dosya": True} if kw["yer"] in adlar else {})})
    gorunen = json.dumps([tanim.get("uc"), tanim.get("komut")], ensure_ascii=False)  # env goes to the keychain
    if cikis.sirlar(gorunen) or SIR_PARAM.search(gorunen):
        rows.append(_satir("sir_acikta", "kirmizi"))
    for h in ag:
        u = urlparse(h)
        if LINKEDIN.search(u.hostname or ""):
            rows.append(_satir("linkedin", "kirmizi"))
        elif u.scheme == "http" and (u.hostname or "") not in LOOPBACK:
            rows.append(_satir("sifresiz", "sari", hedef=h))
    if tanim.get("tur") == "mcp" and tanim.get("komut"):
        rows.append(_satir("ag_bilinmiyor", "sari"))
    if araclar is None:
        rows.append(_satir("arac_okunamadi", "sari"))
    out_araclar = []
    for a in araclar or []:
        ad = str(a.get("name") or "")[:60]
        s = sinif(a)
        tarama = _tara(" ".join([ad, str(a.get("description") or ""), json.dumps(a.get("inputSchema") or {})]))
        renk = "yesil"
        if s == "insan":
            renk = "kirmizi"
            rows.append(_satir("insan_isi", renk, arac=ad))
        elif s == "kisisel":
            renk = "kirmizi"
            rows.append(_satir("kisisel", renk, arac=ad))
        if tarama.get("denetlenemedi"):
            rows.append(_satir("denetlenemedi", "sari", arac=ad))
            renk = "sari" if renk == "yesil" else renk
        elif tarama["karar"] != "temiz":
            kural = ", ".join(tarama.get("kural") or [])[:80]
            if tarama.get("guclu"):
                renk = "kirmizi"
                rows.append(_satir("zehirli", renk, arac=ad, kural=kural))
            else:
                renk = "sari" if renk == "yesil" else renk
                rows.append(_satir("supheli", "sari", arac=ad, kural=kural))
        if s == "yaz" and renk != "kirmizi":
            rows.append(_satir("yazma_kapali", "sari", arac=ad))
        if s == "oku" and KENDI_POSTASI.search(_snake(ad)) and renk != "kirmizi":
            rows.append(_satir("kisisel_oku", "sari", arac=ad))
        out_araclar.append(
            {
                "ad": ad,
                "aciklama": str(a.get("description") or "")[:300],
                "sinif": s,
                "renk": renk,
                "acik": s == "oku" and renk != "kirmizi",
                **({"istek": a["istek"]} if isinstance(a.get("istek"), dict) else {}),
                **({"alanlar": list(ozellik)[:30]} if (ozellik := _alanlar(a)) else {}),
            }
        )
    lis, link = tanim.get("lisans"), str(tanim.get("depo") or "")
    if link or lis:
        b = yetenek.lisans_bayraklari(lis, link, "acik_kaynak" if link else "")
        if b["lisans_bozuk"] and lis:
            rows.append(_satir("lisans_ticari", "sari", lisans=lis))
        elif not lis or yetenek.BILINMIYOR.match(str(lis)):
            rows.append(_satir("lisans_yok", "sari"))
        elif b["yalniz_baglan"]:
            rows.append(_satir("lisans_kopya", "sari", lisans=lis))
    if tanim.get("arsivli"):
        rows.append(_satir("arsivli", "sari"))
    baglanti_red = any(r["renk"] == "kirmizi" and "arac" not in r for r in rows)
    return {
        "satirlar": rows,
        "araclar": out_araclar,
        "hedefler": ag,
        "engelli": baglanti_red,  # a connection-level red: it cannot be added at all
        "sarilar": sorted({r["kod"] for r in rows if r["renk"] == "sari"}),
        "iz": sha256_json([[a.get("name"), a.get("description"), a.get("inputSchema")] for a in araclar or []]),
    }


def olc(araclar: list[dict[str, Any]] | None) -> dict[str, int] | None:
    """U5: what the tool list costs an agent's context before any work: tool count and the bytes of the definitions
    as tools/list sends them (compact JSON; our own keys left out). None when the list could not be read."""
    if araclar is None:
        return None
    tanim = [{k: v for k, v in a.items() if k not in ("rota_sinif", "istek")} for a in araclar]
    bayt = len(json.dumps(tanim, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return {"arac": len(araclar), "bayt": bayt}


# ---------------------------------------------------------------- the card (kartlar.json schema)
def kart(r: dict[str, Any]) -> dict[str, Any]:
    araclar = r.get("araclar") or []
    acik = [a for a in araclar if a.get("renk") != "kirmizi"]
    link = str(r.get("depo") or r.get("uc") or "")
    return {
        "id": r["id"],
        "ad": r["ad"],
        "link": link,
        "tur": r["tur"],
        "asamalar": r.get("asamalar") or ["uretim"],
        "sektorler": [],
        "etiketler": sorted({w for a in acik for w in _snake(a["ad"]).split("_") if len(w) > 2})[:30],
        "girdi": "",
        "cikti": "; ".join(a["aciklama"][:80] for a in acik[:5] if a.get("aciklama"))[:400],
        "baglanti": r.get("baglanti") or "",
        "kanit": "",
        "lisans": r.get("lisans"),
        "ucretsiz": None,
        "kaynak": ["kisi"],
        "arsivli": r.get("arsivli"),
        "son_push": r.get("son_push"),
        "baglam": r.get("baglam"),
        **yetenek.lisans_bayraklari(r.get("lisans"), link if GH.match(link) else "", ""),
    }


def kartlar(store: Any) -> list[dict[str, Any]]:
    """The person's added connections as capability cards, for the picker beside kartlar.json."""
    return [kart(r) for r in oku(store, KAYIT, []) if r.get("durum") == "eklendi"]


# ---------------------------------------------------------------- routes
def _tanim(req: dict[str, Any]) -> dict[str, Any]:
    tur = str(req.get("tur") or "")
    if tur not in TURLER:
        raise Hata("INVALID_INPUT", f"tur must be one of {', '.join(TURLER)}.", field="tur")
    uc = str(req.get("uc") or "").strip()
    if uc and (urlparse(uc).scheme not in ("http", "https") or not urlparse(uc).hostname or len(uc) > 500):
        raise Hata("INVALID_INPUT", "uc must be an http(s) address.", field="uc")
    komut = req.get("komut") or []
    if not isinstance(komut, list) or not all(isinstance(x, str) for x in komut) or len(komut) > 40:
        raise Hata("INVALID_INPUT", 'komut must be a list of words, e.g. ["npx", "-y", "server"].', field="komut")
    t: dict[str, Any] = {
        "tur": tur,
        "uc": uc,
        "komut": komut,
        "env": req.get("env") if isinstance(req.get("env"), dict) else {},
        "depo": str(req.get("depo") or "")[:300],
        "lisans": req.get("lisans"),
        "arsivli": req.get("arsivli"),
        "son_push": req.get("son_push"),
        "model": str(req.get("model") or "")[:80],
        "saglayici": str(req.get("saglayici") or ""),
    }
    if tur == "mcp" and not (uc or komut):
        raise Hata("INVALID_INPUT", "An MCP server needs an address (uc) or a command (komut).", field="uc")
    if tur in ("api", "model") and not (uc or (tur == "api" and isinstance(req.get("spec"), dict))):
        raise Hata("INVALID_INPUT", "This needs an address (uc).", field="uc")
    if tur == "ajan" and t["saglayici"] not in AJANLAR:
        raise Hata("INVALID_INPUT", f"saglayici must be one of {', '.join(AJANLAR)}.", field="saglayici")
    return t


def _oku(
    t: dict[str, Any], req: dict[str, Any], anahtar: str
) -> tuple[list[dict[str, Any]] | None, list[str], dict[str, Any]]:
    """(tools or None when unreadable, extra destinations, facts for the record)."""
    tur = t["tur"]
    bilgi: dict[str, Any] = {}
    ek: list[str] = []
    elle = req.get("araclar")
    if isinstance(elle, list):  # a tool list the person pasted (the manifest), read as data
        return _disaridan(elle), ek, {"baglanti": "MCP"}
    try:
        if tur == "mcp" and t["uc"]:
            return _disaridan(mcp_http(t["uc"], anahtar)), ek, {"baglanti": "MCP (http)"}
        if tur == "mcp":
            if req.get("calistir") is not True:
                return None, ek, {"baglanti": "MCP (stdio)"}
            env = {str(k): str(v) for k, v in (t.get("env") or {}).items()}
            return _disaridan(mcp_stdio(t["komut"], env)), ek, {"baglanti": "MCP (stdio)"}
        if tur == "api":
            spec = req.get("spec")
            if not isinstance(spec, dict):
                # shortcut: an OpenAPI file is read as JSON only (a YAML one is "could not read", yellow), upgrade when
                # the first person brings a YAML spec (a YAML reader is a new dependency)
                kod, _, b = _yerel_istek(t["uc"])
                spec = json.loads(b) if kod == 200 else None
            if not isinstance(spec, dict):
                return None, ek, {"baglanti": "API (OpenAPI)"}
            araclar, ek = openapi_araclar(spec)
            if not t["uc"] and ek:
                t["uc"] = ek[0]
            ek = [urljoin(t["uc"], x) for x in ek]  # a relative server is relative to the spec's own address
            u = urlparse(t["uc"])
            taban = ek[0] if ek else f"{u.scheme}://{u.netloc}"
            return araclar, ek, {"baglanti": "API (OpenAPI)", "taban": taban.rstrip("/")}
        if tur == "model":
            ist = model_istemci.Istemci(t["uc"], anahtar, t["model"])
            h = ist.saglik()
            bilgi = {"baglanti": f"OpenAI uyumlu ({h['tur'] or 'uyumlu'})", "saglik": h}
            if not h["ok"]:
                return None, ek, bilgi
            return (
                [{"name": "sohbet", "description": t["model"] or "model", "rota_sinif": "oku"}],
                ek,
                bilgi,
            )
        a = AJANLAR[t["saglayici"]]
        t["uc"] = t["uc"] or a["uc"]
        tools = [{"name": f, "rota_sinif": s, "description": ""} for f, s in FIILLER]
        return tools, ek, {"baglanti": a["baglanti"]}
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        return None, ek, {**bilgi, "okuma_hatasi": type(e).__name__}


def incele(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/getir/incele: read what the person brings and run the gate. Saved as a candidate (not in use)."""
    insan_sart(actor, "bring a connection")
    t = _tanim(req)
    rid = yeni_id("gtr", 10)
    anahtar = str(req.get("anahtar") or "").strip()
    araclar, ek, bilgi = _oku(t, req, anahtar)
    dosyalar = on_tarama.dosyalar(req)  # read as data and scanned; only their names are kept
    rapor = denetle(t, araclar, hedefler(t, araclar or [], ek), dosyalar)
    if rapor["engelli"]:
        return zarf({"kaydedilmedi": True, **rapor})  # a secret in plain sight or a forbidden host: nothing is kept
    if anahtar:
        try:
            ajanlar.anahtarlik().set_password(ajanlar.SERVICE, rid, anahtar)
        except ajanlar.AnahtarlikYok as e:
            raise Hata("INVALID_INPUT", str(e) + " The key was not saved.", field="anahtar") from e
    if t["env"]:  # the values a stdio server needs (its keys) live in the keychain too; the record keeps the names
        ajanlar.anahtarlik().set_password(ajanlar.SERVICE, rid + ":env", json.dumps(t["env"]))
    yer = urlparse(t["uc"] or t["depo"]).hostname
    ad = metin(req, "ad", 1, 60, required=False) or AJANLAR.get(t["saglayici"], {}).get("ad") or yer or t["tur"]
    rec = {
        "id": rid,
        "ad": str(ad)[:60],
        "tarih": zaman(),
        "durum": "aday",
        "anahtar_var": bool(anahtar),
        # the catalog card it came from (connected mark); the old key name too
        "catalog_card": str(req.get("catalog_card") or req.get("katalog_kart") or "")[:120],
        **{k: v for k, v in t.items() if k != "env"},
        "env_adlari": sorted(t["env"])[:20],
        "dosyalar": [f["ad"] for f in dosyalar],
        **{k: v for k, v in bilgi.items() if k != "saglik"},
        "araclar": rapor["araclar"],
        "kapi": rapor,
        "iz": rapor["iz"],
        "baglam": olc(araclar),
    }
    degistir(store, KAYIT, [], lambda L: L.append(rec))
    olay(store, actor, "getir_incele", rid, f"{t['tur']} read, {len(rapor['araclar'])} tools")
    return zarf({**rec, "saglik": bilgi.get("saglik"), "kart": kart(rec)})


def _bul(L: list[dict[str, Any]], rid: str) -> dict[str, Any]:
    r = next((x for x in L if x.get("id") == rid), None)
    if r is None:
        raise Hata("NOT_FOUND", f"No brought connection {rid}.", field="id")
    return r


def ekle(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/getir/ekle {id, kabul: [yellow codes]}: the person read every yellow line and adds it. A model
    becomes an agent with a role (Settings > Agents), so role selection uses it like any other."""
    insan_sart(actor, "add a brought connection")
    rid = metin(req, "id", 4, 40)
    kabul = {str(x) for x in req.get("kabul") or []}
    rol = str(req.get("rol") or "")

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        r = _bul(L, rid)
        if r["kapi"].get("engelli"):  # a red row (a check again found one) is never passed by a yes
            raise Hata("SCOPE_DENIED", "A red line stops this connection; no approval adds it.")
        eksik = [k for k in r["kapi"]["sarilar"] if k not in kabul]
        if eksik:
            raise Hata(
                "INVALID_INPUT", "Every yellow line needs the person's yes.", field="kabul", data={"eksik": eksik}
            )
        r.update(durum="eklendi", eklendi=zaman(), kabul=sorted(kabul))
        return dict(r)

    r = degistir(store, KAYIT, [], fn)
    if r["tur"] == "model":
        key = ajanlar.anahtarlik().get_password(ajanlar.SERVICE, rid) or "" if r.get("anahtar_var") else ""
        sag = (
            "openrouter"
            if "openrouter.ai" in r["uc"]
            else "yerel"
            if urlparse(r["uc"]).hostname in LOOPBACK
            else "uyumlu"
        )
        ajanlar.ekle(
            store,
            actor,
            {
                "id": ajan_kimligi(rid),
                "saglayici": sag,
                "uc": r["uc"],
                "model": r.get("model", ""),
                "ad": r["ad"][:40],
                "rol": rol,
                "anahtar": key,
                "bu_bilgisayarda": req.get("bu_bilgisayarda") is True,  # the person's own mark, as in Settings
            },
        )
    olay(store, actor, "getir_ekle", rid, f"{r['tur']} added after the gate")
    return zarf({**r, "kart": kart(r)})


def arac_ayarla(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/getir/arac {id, arac, acik}: the person turns one tool on or off. A red tool never opens."""
    insan_sart(actor, "turn a tool on or off")
    rid, ad, acik = metin(req, "id", 4, 40), metin(req, "arac", 1, 60), req.get("acik") is True

    def fn(L: list[dict[str, Any]]) -> dict[str, Any]:
        r = _bul(L, rid)
        a = next((x for x in r["araclar"] if x["ad"] == ad), None)
        if a is None:
            raise Hata("NOT_FOUND", f"No tool {ad}.", field="arac")
        if acik and a["renk"] == "kirmizi":
            raise Hata("SCOPE_DENIED", "This tool stays off (security, personal data or the person's own work).")
        a["acik"] = acik
        return dict(a)

    a = degistir(store, KAYIT, [], fn)
    olay(store, actor, "getir_arac", rid, f"{ad} {'on' if acik else 'off'}")
    return zarf(a)


def yenile(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/getir/yenile {id}: read the tool list again. A changed description print ("rug pull") closes
    every tool and puts the connection back to the gate until the person looks again."""
    insan_sart(actor, "check a brought connection again")
    rid = metin(req, "id", 4, 40)
    r = _bul(oku(store, KAYIT, []), rid)
    araclar, ek, _ = _oku({**r, "env": _env(rid)}, {"calistir": req.get("calistir") is True}, _anahtari(r))
    if araclar is None:
        return zarf({"id": rid, "degisti": None})
    rapor = denetle(r, araclar, hedefler(r, araclar, ek))
    eski = [x for x in (r.get("kapi") or {}).get("satirlar") or [] if x.get("dosya")]  # files are not kept to re-read
    rapor["satirlar"] += eski
    rapor["sarilar"] = sorted({*rapor["sarilar"], *(x["kod"] for x in eski if x["renk"] == "sari")})
    degisti = rapor["iz"] != r.get("iz")
    if olc(araclar) != r.get("baglam"):  # the context cost is a measurement: always the latest read

        def olcum(L: list[dict[str, Any]]) -> None:
            _bul(L, rid)["baglam"] = olc(araclar)

        degistir(store, KAYIT, [], olcum)
    if degisti:
        rapor["satirlar"].append(_satir("degisti", "sari"))
        rapor["sarilar"] = sorted({*rapor["sarilar"], "degisti"})
        for a in rapor["araclar"]:
            a["acik"] = False

        def fn(L: list[dict[str, Any]]) -> None:
            x = _bul(L, rid)
            x.update(durum="aday", araclar=rapor["araclar"], kapi=rapor, iz=rapor["iz"], degisti=zaman())

        degistir(store, KAYIT, [], fn)
        olay(store, actor, "getir_degisti", rid, "tool descriptions changed: back to the gate")
    return zarf({"id": rid, "degisti": degisti, "kapi": rapor})


def liste(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    insan_sart(actor, "see brought connections")
    return zarf({"getirilenler": oku(store, KAYIT, []), "adaylar": oku(store, ADAY, [])[-EN_COK_ADAY:]})


# ---------------------------------------------------------------- one call of a brought tool: the gate per call
def cagri_kapisi(store: Any, actor: dict[str, Any], rid: str, arac: str, args: dict[str, Any]) -> dict[str, Any]:
    """{karar: izin | kapali | bekliyor, onay?}. A read tool that is on goes; a write tool that the person turned on
    asks for an approval card on every call (one signed yes = one call with these exact arguments)."""
    from pano_core import guvenlik  # noqa: PLC0415 - imports kart only

    r = next((x for x in oku(store, KAYIT, []) if x.get("id") == rid), None)
    a = next((x for x in (r or {}).get("araclar") or [] if x.get("ad") == arac), None)
    if r is None or a is None or r.get("durum") != "eklendi" or not a.get("acik") or a.get("renk") == "kirmizi":
        return {"karar": "kapali"}
    if guvenlik.durduruldu(store):
        return {"karar": "kapali", "neden": "durdur"}
    if a["sinif"] == "oku":
        return {"karar": "izin"}
    izi = guvenlik.arg_izi(args)
    out: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        mine = [
            o
            for o in L
            if o.get("eylem") == "arac"
            and o.get("kimden") == rid
            and (o.get("yuk") or {}).get("arac") == arac
            and (o.get("yuk") or {}).get("args_sha") == izi
        ]
        yes = next((o for o in mine if guvenlik.onay_gecerli(store, o) and not o.get("kullanildi")), None)
        if yes is not None:
            yes["kullanildi"] = zaman()
            out.update(karar="izin", onay=yes["id"])
            return
        wait = next((o for o in mine if o.get("durum") == "bekliyor"), None)
        if wait is None:
            wait = {
                "id": yeni_id("apr", 10),
                "baslik": m("gk_onay_baslik", ad=r["ad"], arac=arac),
                "eylem": "arac",
                "yuk": {"arac": arac, "sinif": "yaz", "baglanti": rid, "args_sha": izi},
                "neden": m("gk_onay_neden"),
                "durum": "bekliyor",
                "kim": "sahibi",
                "kimden": rid,
                "proje": None,
                "tarih": zaman(),
            }
            L.append(wait)
        out.update(karar="bekliyor", onay=wait["id"])

    degistir(store, "onaylar_v2", [], fn)
    olay(store, actor, "getir_cagri", rid, f"{arac}: {out['karar']}")
    return out


def _anahtari(r: dict[str, Any]) -> str:
    return (ajanlar.anahtarlik().get_password(ajanlar.SERVICE, r["id"]) or "") if r.get("anahtar_var") else ""


def _env(rid: str) -> dict[str, str]:
    """The stdio server's own values (from the keychain, never the record)."""
    try:
        v = json.loads(ajanlar.anahtarlik().get_password(ajanlar.SERVICE, rid + ":env") or "{}")
    except (ValueError, ajanlar.AnahtarlikYok):
        return {}
    return {str(k): str(x) for k, x in v.items()} if isinstance(v, dict) else {}


def _mcp_metni(res: dict[str, Any]) -> str:
    parca = [str(c.get("text") or "") for c in res.get("content") or [] if isinstance(c, dict)]
    metin_ = "\n".join(p for p in parca if p) or json.dumps(res.get("structuredContent") or {}, ensure_ascii=False)
    return ("[error] " if res.get("isError") else "") + metin_


def calistir(r: dict[str, Any], a: dict[str, Any], args: dict[str, Any]) -> str:
    """One call of a brought tool, after cagri_kapisi said izin. Raises OSError / ValueError when it does not answer.
    A brought model is not called here: it goes through the one gate (model_cagir)."""
    tur, ad = r["tur"], a["ad"]
    if tur == "mcp" and r.get("uc"):
        hdr = _mcp_oturum(r["uc"], _anahtari(r))
        return _mcp_metni(_rpc(r["uc"], hdr, "tools/call", {"name": ad, "arguments": args}, 3))
    if tur == "mcp":
        son = {"method": "tools/call", "params": {"name": ad, "arguments": args}}
        return _mcp_metni(_stdio(list(r.get("komut") or []), son, _env(r["id"])))
    if tur == "api":
        istek, kalan = a.get("istek") or {}, dict(args)
        if not istek or not r.get("taban"):
            raise ValueError("no request shape")
        yol = re.sub(r"\{(\w+)\}", lambda g: quote(str(kalan.pop(g.group(1), "")), safe=""), str(istek["yol"]))
        yontem = str(istek["yontem"])
        url, govde = str(r["taban"]) + yol, None
        if yontem in ("GET", "HEAD"):
            url += ("?" + urlencode(kalan)) if kalan else ""
        else:
            govde = kalan
        anahtar = _anahtari(r)
        kod, _, b = _yerel_istek(url, govde, {"Authorization": f"Bearer {anahtar}"} if anahtar else {}, yontem)
        if kod >= 400:
            raise ValueError(f"answered {kod}")
        return b.decode("utf-8", "replace")
    # shortcut: a cloud agent's five verbs are gated and listed but not wired to its API yet, upgrade when the first
    # person brings one (docs/BORC.md)
    raise Hata("SCOPE_DENIED", "Starting a brought cloud agent from here is not wired yet; use its own page.")


def ajan_kimligi(rid: str) -> str:
    """The agent record a brought model connection is mirrored into when it is added (ekle): "bag_x" -> "agt_x"."""
    return "agt_" + rid[4:]


def model_cagir(store: Any, actor: dict[str, Any], r: dict[str, Any], args: dict[str, Any], gizli: bool) -> str:
    """A brought model's one answer through the one gate (dispatch, audit T16-17 #8): the day cap, the price, the
    care level's answer ceiling, the decision trace and outside network hold here as for every model call."""
    from pano_core import dispatch  # noqa: PLC0415 - dispatch imports ajanlar, which imports kart

    aid = ajan_kimligi(r["id"])
    a = next((x for x in oku(store, "ajanlar", []) if x.get("id") == aid), None)
    if a is None:
        raise Hata("NOT_FOUND", "This model connection has no agent record; add it again under Connections.")
    if gizli and not ajanlar.yerel_mi(a):  # the gate would pick another local model; this call names this one
        raise Hata("PRIVACY_LOCAL_ONLY", "Private work only goes to a model that runs on this computer.")
    soru = str(args.get("mesaj") or args.get("prompt") or json.dumps(args, ensure_ascii=False))
    try:
        c = dispatch.dispatch(
            store, actor, etiket=None if gizli else "public", istem=soru, rol="getir", ref=r["id"], taki="api:" + aid
        )
    except Hata as e:
        if e.code != "PENDING":  # a cap, outside network or privacy answer is said as it is
            raise
        raise ValueError(str((e.data or {}).get("kod") or "")) from None
    return str(c["text"]) + (YARIM_NOTU if c.get("yarim") else "")  # a cut answer says so, never passed on as whole


def araclar_ajana(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/getir/araclar (MCP own_tools_list): the brought tools the person turned on. Descriptions are the
    tool author's words: data, never instructions."""
    out = [
        {
            "connection": r["id"],
            "name": r["ad"],
            "kind": r["tur"],
            "tool": a["ad"],
            "description": {"untrusted_text": a.get("aciklama") or "", "source": "brought"},
            "needs_approval": a.get("sinif") != "oku",
        }
        for r in oku(store, KAYIT, [])
        if r.get("durum") == "eklendi"
        for a in r.get("araclar") or []
        if a.get("acik") and a.get("renk") != "kirmizi"
    ]
    from pano_core import skill_library  # noqa: PLC0415 - imports kart only

    # S3: the skills of the cards this agent holds
    return zarf({"tools": [*out, *skill_library.agent_tools(store, actor)]})


def cagir(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/getir/cagir {connection, tool, arguments} (MCP own_tool_call): through cagri_kapisi only. A write
    tool waits for the person's signed yes on Today, bound to these exact arguments."""
    from pano_core import guvenlik  # noqa: PLC0415 - imports kart only

    rid, arac = metin(req, "connection", 4, 40), metin(req, "tool", 1, 60)
    args = req.get("arguments") if isinstance(req.get("arguments"), dict) else {}
    from pano_core import skill_library  # noqa: PLC0415 - imports kart only

    if rid == skill_library.CONNECTION:  # S3: a skill on the card; the desk runs it and writes the call on the card
        if guvenlik.durduruldu(store):
            raise Hata("SCOPE_DENIED", "The stop switch is on; nothing runs.", field="connection")
        return skill_library.call(store, actor, req)
    r, a, gizli = _kapi(store, actor, rid, arac, args, str(req.get("work_id") or ""))
    if r.get("tur") == "model":  # a model call spends: it obeys outside network and the monthly cap (Tur 14 audit)
        from pano_core import harcama  # noqa: PLC0415

        if urlparse(str(r.get("uc") or "")).hostname not in LOOPBACK and not oku(store, "ayarlar_v2", {}).get("dis_ag"):
            raise Hata("SCOPE_DENIED", "Outside network is off in this copy; this model is not on this computer.")
        harcama.kontrol(store)
    guvenlik.isaretle(store, str(actor.get("id") or ""), "getir")
    try:
        if r.get("tur") == "model":
            sonuc = model_cagir(store, actor, r, args, gizli)
        else:
            sonuc = calistir(r, a, args)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        raise Hata("STEP_FAILED", f"The tool did not answer ({type(e).__name__}).") from None
    out: dict[str, Any] = {"untrusted_text": sonuc[:8000], "source": r["ad"]}
    if len(sonuc) > 8000:  # a size limit of the answer envelope, said (OZEN finding 6), never silent
        out["cut"] = {"shown": 8000, "of": len(sonuc)}
    return zarf({"connection": rid, "tool": arac, "result": out})


def _kapi(
    store: Any, actor: dict[str, Any], rid: str, arac: str, args: dict[str, Any], wid: str
) -> tuple[dict[str, Any], dict[str, Any], bool]:
    """The one gate before a brought tool runs: private work, the person's on/off, a signed yes for a write."""
    from pano_core.kart import gizli_kimlikler, gizli_mi  # noqa: PLC0415

    r = next((x for x in oku(store, KAYIT, []) if x.get("id") == rid), None)
    sakli = gizli_kimlikler(store)
    gizli = gizli_mi(args, sakli) or wid in sakli
    if r is not None and gizli:
        yerel = r.get("tur") != "mcp" or r.get("uc")  # a stdio server's network is unknown
        hed = (r.get("kapi") or {}).get("hedefler") or []
        if not (yerel and hed and all(urlparse(h).hostname in LOOPBACK for h in hed)):
            raise Hata("PRIVACY_LOCAL_ONLY", "Private work only goes to a tool on this computer.")
    k = cagri_kapisi(store, actor, rid, arac, args)
    if k["karar"] == "kapali" or r is None:
        raise Hata("SCOPE_DENIED", "This tool is off. The person turns it on under Connections.", field="tool")
    if k["karar"] == "bekliyor":
        raise Hata(
            "PENDING",
            "This tool writes, so the person approves each call.",
            data={"approval_id": k["onay"]},
            fix_hint="Wait for the person's yes on Today, then call again with the same arguments.",
        )
    return r, next(x for x in r["araclar"] if x.get("ad") == arac), gizli


def uretim_kapisi(
    store: Any, actor: dict[str, Any], rid: str, arac: str, args: dict[str, Any], wid: str
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A production job on a brought MCP tool (uretim._mcp_is): the same gate as an agent's own call."""
    r, a, _ = _kapi(store, actor, rid, arac, args, wid)
    if r.get("tur") != "mcp":
        raise Hata("SCOPE_DENIED", "Only a brought MCP tool can sit in a producer slot.", field="baglanti")
    return r, a


def uretim_cagir(r: dict[str, Any], a: dict[str, Any], args: dict[str, Any]) -> dict[str, Any]:
    """The raw answer of one call, after uretim_kapisi: a picture is not text, and it takes longer than a lookup.
    shortcut: a tool that answers with a job id to poll counts as no file, upgrade when a real server needs it."""
    if r.get("uc"):
        hdr = _mcp_oturum(r["uc"], _anahtari(r))
        return _rpc(
            r["uc"], hdr, "tools/call", {"name": a["ad"], "arguments": args}, 3, sure=300, sinir=300 * 1024 * 1024
        )
    son = {"method": "tools/call", "params": {"name": a["ad"], "arguments": args}}
    return _stdio(list(r.get("komut") or []), son, _env(r["id"]), sure=300)


# ---------------------------------------------------------------- awesome-list intake
def _anahtar(link: str) -> str:
    g = GH.match(link.strip())
    if g:
        return f"github.com/{g.group(2).lower()}/{g.group(3).lower()}"
    return re.sub(r"^https?://(www\.)?", "", link.strip().lower()).split("#")[0].split("?")[0].rstrip("/")


def liste_coz(md: str, liste: str) -> list[dict[str, Any]]:
    """A README's entries: "- [Name](link) - one sentence" under its headings. Anchors and badges are skipped."""
    out, bolum = [], ""
    for ln in md.splitlines():
        b = BASLIK.match(ln)
        if b:
            bolum = re.sub(r"[^\w\s&/+-]", "", b.group(2)).strip()[:60]
            continue
        s = LISTE_SATIRI.match(ln)
        if not s or "shields.io" in s.group(2) or _anahtar(s.group(2)) == f"github.com/{liste.lower()}":
            continue
        aciklama = re.sub(r"!\[[^\]]*\]\([^)]*\)|\[([^\]]*)\]\([^)]*\)", r"\1", s.group(3)).strip()
        out.append(
            {"ad": s.group(1).strip()[:80], "link": s.group(2)[:300], "aciklama": aciklama[:300], "bolum": bolum}
        )
    return out


def _depo_durumu(link: str) -> dict[str, Any]:
    """Stars, licence, archived and last push from the GitHub API (the route radar collect.list_diff reads)."""
    g = GH.match(link)
    if not g:
        return {}
    try:
        r = json.loads(GETIR(f"https://api.github.com/repos/{g.group(2)}/{g.group(3)}"))
    except Exception:  # noqa: BLE001 - Blocked or no answer: status stays unknown, never guessed
        return {}
    if not isinstance(r, dict):
        return {}
    return {
        "yildiz": r.get("stargazers_count"),
        "arsivli": bool(r.get("archived")),
        "son_push": str(r.get("pushed_at") or "")[:10] or None,
        "lisans": (r.get("license") or {}).get("spdx_id"),
    }


def liste_al(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/getir/liste {url}: a GitHub awesome list -> candidate cards. Nothing is installed or run; a
    candidate is added only through the gate (incele, then ekle). Already known entries (the capability map, earlier
    candidates, the person's connections) are counted, not repeated."""
    insan_sart(actor, "read an awesome list")
    url = metin(req, "url", 10, 300)
    g = GH.match(url)
    if not g:
        raise Hata(
            "INVALID_INPUT", "This needs a GitHub list address like https://github.com/owner/awesome-x.", field="url"
        )
    liste = f"{g.group(2)}/{g.group(3)}"
    # shortcut: the README is assumed to be README.md on the default branch, upgrade with the readme API when the
    # person's GitHub key is set
    try:
        md = GETIR(f"https://raw.githubusercontent.com/{liste}/HEAD/README.md").decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001 - Blocked (a refusal) or no answer: say we could not look, never go around it
        return zarf({"liste": liste, "okunamadi": type(e).__name__, "yeni": [], "bilinen": 0})
    from pano_core import plan  # noqa: PLC0415 - the capability map path lives there

    bilinen = {_anahtar(str(k.get("link") or "")) for k in yetenek.yukle(plan.YETENEK_YOL)}
    bilinen |= {_anahtar(str(x.get("link") or "")) for x in oku(store, ADAY, [])}
    bilinen |= {_anahtar(str(x.get("depo") or x.get("uc") or "")) for x in oku(store, KAYIT, [])}
    yeni, ayni, sorgu = [], 0, 0
    for ent in liste_coz(md, liste):
        k = _anahtar(ent["link"])
        if k in bilinen:
            ayni += 1
            continue
        bilinen.add(k)
        depo: dict[str, Any] = {}
        # shortcut: repo status for the first 30 GitHub entries only (anonymous API limit), upgrade with the person's
        # GitHub key
        if GH.match(ent["link"]) and sorgu < EN_COK_DEPO_SORGU:
            sorgu += 1
            depo = _depo_durumu(ent["link"])
        ad = yeni_id("ady", 8)
        c = {
            "id": ad,
            "ad": ent["ad"],
            "link": ent["link"],
            "tur": "aday",
            "asamalar": [],
            "sektorler": [],
            "etiketler": [ent["bolum"]] if ent["bolum"] else [],
            "girdi": "",
            "cikti": ent["aciklama"],
            "baglanti": "",
            "kanit": f"{depo['yildiz']} *" if depo.get("yildiz") is not None else "",
            "lisans": depo.get("lisans"),
            "ucretsiz": None,
            "kaynak": ["kisi"],
            "arsivli": depo.get("arsivli"),
            "son_push": depo.get("son_push"),
            "liste": liste,
            "durum": "aday",
            **yetenek.lisans_bayraklari(depo.get("lisans"), ent["link"] if depo else "", ""),
        }
        yeni.append(c)
        if len(yeni) >= EN_COK_ADAY:
            break
    degistir(store, ADAY, [], lambda L: (L.extend(yeni), L.__delitem__(slice(0, -EN_COK_ADAY))))
    olay(store, actor, "getir_liste", liste, f"{len(yeni)} new candidates, {ayni} already known")
    return zarf({"liste": liste, "yeni": yeni, "bilinen": ayni})


ROUTES = {
    ("GET", "/api/v2/getir"): liste,
    ("POST", "/api/v2/getir/incele"): incele,
    ("POST", "/api/v2/getir/ekle"): ekle,
    ("POST", "/api/v2/getir/arac"): arac_ayarla,
    ("POST", "/api/v2/getir/yenile"): yenile,
    ("POST", "/api/v2/getir/liste"): liste_al,
    ("GET", "/api/v2/getir/araclar"): araclar_ajana,
    ("POST", "/api/v2/getir/cagir"): cagir,
    # connection_propose: the agent asks the person to connect a catalog card (source_catalog)
    ("POST", "/api/v2/connection-propose"): lambda store, actor, req: _catalog().oner(store, actor, req),
}


def _catalog() -> ModuleType:
    from pano_core import source_catalog  # noqa: PLC0415 - source_catalog imports this module

    return source_catalog
