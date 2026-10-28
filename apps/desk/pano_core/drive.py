"""Google Drive (Tur 4, karar #305/#351-b/#372-B8, BAGLANTI-MIMARISI "Yerel OAuth" and b.9 Files).

Flow: connect -> pick a file -> it becomes the project's knowledge source -> an input card on the canvas.

- Local OAuth for an installed app (RFC 8252): the browser goes to Google, Google comes back to a one-time listener on
  ``127.0.0.1:<random port>``; PKCE (S256) and a one-time ``state``; a wrong ``state`` is refused and no code is
  exchanged. Scope is only ``drive.file``: Ellipix sees nothing but the files the person picks.
- The refresh token, the client secret and the Picker API key live only in the operating system keychain (the same
  helper Settings > Agents uses). The client id and the Cloud project number are not secrets (the data folder or the
  ``ROTA_GOOGLE_*`` environment variables). Nothing is written in the code.
- Built-in client slot (karar #376): the install package may carry ``google_istemci.json`` next to the desk (written at
  build time; ``ROTA_GOOGLE_PAKET`` points elsewhere). When it is complete the card shows only "Connect"; the person
  can still choose "use my own Google id" (``kendi``), and then the paste form is used. Google says an installed app's
  client secret is not a secret; it still never goes to the screen or a log. Today the slot is empty.
- "Remove the connection" calls Google's revoke endpoint too, then forgets the token here.
- Picking: the Google Picker (the way ``drive.file`` grants a file) on a second one-time loopback page, which hands
  the picked ids back to the desk page with ``postMessage``. The desk asks Drive for each file again (the page's word
  is never trusted for names or links).
- A picked file: text out of it (Google Docs/Sheets/Slides by export; PDF, Word and the rest through the local
  document reader, markitdown, when installed; otherwise only the name and the link), one record in the knowledge
  store (``depo``) linked to the project, and one input card (``tur: uygulama``, ``uyg: Drive``) on its canvas.
- Team (#372-B8): the team picks the Drive; the default is the team owner's. Only the data field and its setting row
  here (``ekip_drive``); the screen for choosing comes later.
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import os
import re
import secrets
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urlencode, urlparse

from pano_core import ajanlar
from pano_core.kart import Hata, degistir, insan_sart, oku, zaman, zarf

KAYIT = "drive"
SCOPE = "https://www.googleapis.com/auth/drive.file"
GOOGLE = {  # tests point these at a fake Google on 127.0.0.1
    "auth": "https://accounts.google.com/o/oauth2/v2/auth",
    "token": "https://oauth2.googleapis.com/token",
    "revoke": "https://oauth2.googleapis.com/revoke",
    "api": "https://www.googleapis.com/drive/v3",
    "picker_js": "https://apis.google.com/js/api.js",
}
ENV = {
    "istemci_kimligi": "ROTA_GOOGLE_CLIENT_ID",
    "istemci_sirri": "ROTA_GOOGLE_CLIENT_SECRET",
    "api_anahtari": "ROTA_GOOGLE_API_KEY",
    "uygulama_no": "ROTA_GOOGLE_APP_ID",
}
GIZLI = ("istemci_sirri", "api_anahtari")  # keychain; the other two sit in the data folder
KASA = {
    "yenileme": "drive_yenileme",
    "takvim": "takvim_yenileme",
    "istemci_sirri": "drive_istemci_sirri",
    "api_anahtari": "drive_api_anahtari",
}
EKIP_DRIVE = "sahip"  # #372-B8: the team's Drive is the team owner's unless the team picks another
SURE = 300  # seconds a sign-in or picker page waits
MAX_BAYT = 20 * 1024 * 1024
MAX_METIN = 2 * 1024 * 1024
DISA = {  # Google's own formats -> what they export to as text
    "application/vnd.google-apps.document": "text/plain",
    "application/vnd.google-apps.presentation": "text/plain",
    "application/vnd.google-apps.spreadsheet": "text/csv",
}
UZANTI = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
}
SAYFA = {  # the two loopback pages (the desk's dictionaries do not reach them)
    "tr": {
        "tamam": "Google Drive ba\u011fland\u0131. Bu sekmeyi kapatabilirsin.",
        "red": "Ba\u011flant\u0131 olmad\u0131. Ellipix'e d\u00f6n\u00fcp yeniden dene.",
        "ac": "Google Drive a\u00e7\u0131l\u0131yor\u2026",
    },
    "en": {
        "tamam": "Google Drive is connected. You can close this tab.",
        "red": "That didn't connect. Go back to Ellipix and try again.",
        "ac": "Opening Google Drive\u2026",
    },
}

_KILIT = threading.Lock()
_AKIS: dict[str, Any] = {}  # the one sign-in in progress: state, verifier, server, error
_SECICI: dict[str, Any] = {}  # the one picker page in progress
_JETON: dict[str, Any] = {}  # short-lived access token in memory only


# ---------------------------------------------------------------- set-up
def _kasa_oku(ad: str) -> str:
    try:
        return ajanlar.anahtarlik().get_password(ajanlar.SERVICE, KASA[ad]) or ""
    except ajanlar.AnahtarlikYok:
        return ""


def _kasa_yaz(ad: str, deger: str) -> None:
    try:
        ajanlar.anahtarlik().set_password(ajanlar.SERVICE, KASA[ad], deger)
    except ajanlar.AnahtarlikYok as e:
        raise Hata("INVALID_INPUT", str(e), field=ad) from e


def _kasa_sil(ad: str) -> None:
    """The entry is really deleted; if the keychain refuses, an empty value (read as absent) and a log line."""
    k = ajanlar.anahtarlik()
    try:
        k.delete_password(ajanlar.SERVICE, KASA[ad])  # type: ignore[attr-defined]
    except Exception as e:  # noqa: BLE001 - any keychain error falls back, never silently
        print(f"drive: keychain delete failed ({type(e).__name__}: {e}); wrote an empty value", file=sys.stderr)
        k.set_password(ajanlar.SERVICE, KASA[ad], "")


def paket() -> dict[str, str]:
    """The built-in client slot of the install package; {} when empty, unreadable or incomplete."""
    yol = os.environ.get("ROTA_GOOGLE_PAKET") or str(Path(__file__).resolve().parents[1] / "google_istemci.json")
    try:
        d = json.loads(Path(yol).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {k: str(d.get(k) or "").strip() for k in ENV} if isinstance(d, dict) else {}
    return out if out and all(out.values()) else {}


def kurulum(store: Any) -> dict[str, str]:
    """The four set-up values: the built-in slot unless the person chose their own id; else environment first,
    then the data folder / keychain."""
    d = oku(store, KAYIT, {}) or {}
    yerlesik = paket()
    if yerlesik and not d.get("kendi"):
        return yerlesik
    kayit = d.get("kurulum") or {}
    out = {}
    for k, env in ENV.items():
        out[k] = os.environ.get(env, "").strip() or (_kasa_oku(k) if k in GIZLI else str(kayit.get(k) or ""))
    return out


def eksik(store: Any) -> list[str]:
    return [k for k, v in kurulum(store).items() if not v]


# ---------------------------------------------------------------- HTTP to Google
def _istek(url: str, form: dict[str, str] | None = None, jeton: str = "", ham: bool = False, govde: Any = None) -> Any:
    """GET, a form POST (OAuth) or a JSON POST (``govde``, the Calendar API)."""
    h = {"Authorization": "Bearer " + jeton} if jeton else {}
    body = urlencode(form).encode() if form is not None else None
    if body is not None:
        h["Content-Type"] = "application/x-www-form-urlencoded"
    elif govde is not None:
        body, h["Content-Type"] = json.dumps(govde).encode(), "application/json"
    r = urllib.request.Request(url, data=body, headers=h, method="POST" if body is not None else "GET")  # noqa: S310
    try:
        with urllib.request.urlopen(r, timeout=20) as cevap:  # noqa: S310 - Google's https endpoints (fake in tests)
            b = cevap.read(MAX_BAYT + 1)
    except urllib.error.HTTPError as e:
        raise Hata("PROVIDER_ERROR", f"Google answered {e.code}.", data={"status": e.code}, status=502) from e
    except (urllib.error.URLError, OSError) as e:
        raise Hata("PROVIDER_ERROR", "Could not reach Google.", data={"status": 0}, status=502) from e
    if len(b) > MAX_BAYT:
        raise Hata("INVALID_INPUT", "The file is too large to read (over 20 MB).")
    return b if ham else json.loads(b or b"{}")


def _erisim(store: Any) -> str:
    """A fresh access token from the refresh token in the keychain (kept in memory until it runs out)."""
    with _KILIT:
        if _JETON.get("deger") and _JETON.get("bitis", 0) > time.time() + 60:
            return str(_JETON["deger"])
    yenileme = _kasa_oku("yenileme")
    if not yenileme:
        raise Hata("NOT_CONNECTED", "Google Drive is not connected.", status=409)
    k = kurulum(store)
    j = _istek(
        GOOGLE["token"],
        {"grant_type": "refresh_token", "refresh_token": yenileme, "client_id": k["istemci_kimligi"],
         "client_secret": k["istemci_sirri"]},
    )  # fmt: skip
    with _KILIT:
        _JETON.update(deger=j.get("access_token", ""), bitis=time.time() + int(j.get("expires_in", 3600)))
    return str(_JETON["deger"])


# ---------------------------------------------------------------- the loopback listener (RFC 8252)
def _dinleyici(cevapla: Any) -> ThreadingHTTPServer:
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a: Any) -> None:
            pass

        def do_GET(self) -> None:  # noqa: N802 - stdlib name
            kod, govde = cevapla(self.path)
            b = govde.encode("utf-8")
            self.send_response(kod)
            for k, v in (
                ("Content-Type", "text/html; charset=utf-8"),
                ("Cache-Control", "no-store"),
                ("Referrer-Policy", "no-referrer"),
                ("Content-Length", str(len(b))),
            ):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b)

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    t = threading.Timer(SURE, _durdur, args=(srv,))  # an abandoned sign-in or picker page frees its port
    t.daemon = True
    t.start()
    return srv


def _sayfa(dil: str, anahtar: str) -> str:
    yazi = html.escape(SAYFA[dil][anahtar])
    return (
        f'<!doctype html><meta charset="utf-8"><title>Ellipix</title><p style="font:16px system-ui;margin:40px">{yazi}'
    )


def _durdur(srv: ThreadingHTTPServer) -> None:
    srv.shutdown()
    srv.server_close()  # free the port: a shut-down listener would still accept and never answer


def _kapat(d: dict[str, Any]) -> None:
    if d.get("srv") is not None:
        threading.Thread(target=_durdur, args=(d["srv"],), daemon=True).start()


def bagla(
    store: Any,
    actor: dict[str, Any],
    req: dict[str, Any],
    *,
    kapsam: str = SCOPE,
    kayit: str = KAYIT,
    kasa: str = "yenileme",
) -> dict[str, Any]:
    """POST /api/v2/drive/bagla -> {url}: the Google sign-in address; the listener waits for Google's answer.
    Google Calendar (takvim_google) signs in through the same client with its own scope, record and keychain entry."""
    insan_sart(actor, "connect Google Drive" if kayit == KAYIT else "connect Google Calendar")
    if eksik(store):
        raise Hata("SETUP_REQUIRED", "Google Drive needs its set-up first.", data={"eksik": eksik(store)})
    k = kurulum(store)
    dil = "en" if req.get("dil") == "en" else "tr"
    dogrulayici = secrets.token_urlsafe(64)
    meydan = base64.urlsafe_b64encode(hashlib.sha256(dogrulayici.encode()).digest()).rstrip(b"=").decode()
    durum = secrets.token_urlsafe(24)
    with _KILIT:
        _kapat(_AKIS)
        _AKIS.clear()
        _AKIS.update(state=durum, verifier=dogrulayici, hata="", dil=dil, bitis=time.time() + SURE, kayit=kayit)

    def geri(yol: str) -> tuple[int, str]:
        q = {a: b[0] for a, b in parse_qs(urlparse(yol).query).items()}
        with _KILIT:
            if not _AKIS.get("state"):
                return 400, _sayfa(dil, "red")  # one use only
            beklenen, ver, uri = _AKIS["state"], _AKIS["verifier"], _AKIS["uri"]
            if not secrets.compare_digest(str(q.get("state", "")), beklenen):
                _AKIS["hata"] = "state"  # a forged or stale answer: never exchanged
                return 400, _sayfa(dil, "red")
            _AKIS["state"] = ""
        try:
            if q.get("error") or not q.get("code"):
                raise Hata("PROVIDER_ERROR", "Google did not give access.", status=502)
            j = _istek(
                GOOGLE["token"],
                {"grant_type": "authorization_code", "code": q["code"], "code_verifier": ver, "redirect_uri": uri,
                 "client_id": k["istemci_kimligi"], "client_secret": k["istemci_sirri"]},
            )  # fmt: skip
            if not j.get("refresh_token"):
                raise Hata("PROVIDER_ERROR", "Google gave no lasting access.", status=502)
            _kasa_yaz(kasa, j["refresh_token"])
            hesap = ""
            if kayit != KAYIT:  # Calendar: its scopes cannot read the account name, and it keeps its own token
                degistir(store, kayit, {}, lambda d: d.update(bagli=True, hesap="", tarih=zaman()))
                return 200, _sayfa(dil, "tamam")
            with _KILIT:
                _JETON.update(deger=j.get("access_token", ""), bitis=time.time() + int(j.get("expires_in", 3600)))
            try:
                hesap = str((_istek(GOOGLE["api"] + "/about?fields=user", jeton=_JETON["deger"]).get("user") or {})
                            .get("emailAddress", ""))[:120]  # fmt: skip
            except Hata:
                pass
            degistir(store, KAYIT, {}, lambda d: d.update(bagli=True, hesap=hesap, tarih=zaman()))
        except Hata as e:
            with _KILIT:
                _AKIS["hata"] = "google" if e.code == "PROVIDER_ERROR" else "kasa"
            return 400, _sayfa(dil, "red")
        finally:
            with _KILIT:
                _kapat(_AKIS)
        return 200, _sayfa(dil, "tamam")

    srv = _dinleyici(geri)
    uri = f"http://127.0.0.1:{srv.server_address[1]}/"
    with _KILIT:
        _AKIS.update(srv=srv, uri=uri)
    url = GOOGLE["auth"] + "?" + urlencode(
        {"client_id": k["istemci_kimligi"], "redirect_uri": uri, "response_type": "code", "scope": kapsam,
         "code_challenge": meydan, "code_challenge_method": "S256", "state": durum, "access_type": "offline",
         "prompt": "consent"}
    )  # fmt: skip
    return zarf({"url": url})


def kaldir(
    store: Any, actor: dict[str, Any], req: dict[str, Any], *, kayit: str = KAYIT, kasa: str = "yenileme"
) -> dict[str, Any]:
    """POST /api/v2/drive/kaldir: Google's revoke endpoint, then the token is forgotten here (always)."""
    insan_sart(actor, "remove the Google connection")
    yenileme = _kasa_oku(kasa)
    iptal = "yok"
    if yenileme:
        try:
            _istek(GOOGLE["revoke"], {"token": yenileme})
            iptal = "tamam"
        except Hata:
            iptal = "yapilamadi"  # the screen asks the person to remove access in their Google account too
        _kasa_sil(kasa)
    if kayit == KAYIT:
        with _KILIT:
            _JETON.clear()
    degistir(store, kayit, {}, lambda d: d.update(bagli=False, hesap="", tarih=zaman()))
    return zarf({"iptal": iptal})


# ---------------------------------------------------------------- status, set-up, team row
def durum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/drive/durum: kurulum (set-up needed) | hazir | bekliyor | bagli; never a secret."""
    d = oku(store, KAYIT, {}) or {}
    bagli = bool(d.get("bagli")) and bool(_kasa_oku("yenileme"))
    with _KILIT:
        bekliyor = bool(_AKIS.get("state")) and _AKIS.get("bitis", 0) > time.time() and _AKIS.get("kayit") == KAYIT
        hata = str(_AKIS.get("hata") or "") if _AKIS.get("kayit", KAYIT) == KAYIT else ""
    e = eksik(store)
    hal = "kurulum" if e else "bagli" if bagli else "bekliyor" if bekliyor else "hazir"
    return zarf(
        {
            "durum": hal,
            "eksik": e,
            "hesap": d.get("hesap", "") if bagli else "",
            "hata": hata,
            "ekip_drive": d.get("ekip_drive") or EKIP_DRIVE,
            "dosyalar": (d.get("dosyalar") or [])[-5:],
            "yerlesik": bool(paket()),
            "kendi": bool(d.get("kendi")),
        }
    )


def ayar(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/drive/ayar: the person pastes the set-up values; the team row (``ekip_drive``)."""
    insan_sart(actor, "change the Google Drive set-up")
    kid = str(req.get("istemci_kimligi") or "").strip()
    if kid and not re.fullmatch(r"[0-9]+-[a-z0-9]+\.apps\.googleusercontent\.com", kid):
        raise Hata("INVALID_INPUT", "This does not look like a Google client id.", field="istemci_kimligi")
    no = str(req.get("uygulama_no") or "").strip()
    if no and not re.fullmatch(r"[0-9]{6,20}", no):
        raise Hata("INVALID_INPUT", "The project number is digits only.", field="uygulama_no")
    ekip = str(req.get("ekip_drive") or "").strip()
    if ekip and not re.fullmatch(r"sahip|[A-Za-z0-9_-]{1,40}", ekip):
        raise Hata("INVALID_INPUT", "ekip_drive is 'sahip' or a member id.", field="ekip_drive")
    for k in GIZLI:
        v = str(req.get(k) or "").strip()
        if v:
            _kasa_yaz(k, v)
    kendi = req.get("kendi")
    if isinstance(kendi, bool) and kendi != bool((oku(store, KAYIT, {}) or {}).get("kendi")) and _kasa_oku("yenileme"):
        kaldir(store, actor, {})  # a token belongs to the client that issued it: switching clients signs out first

    def fn(d: dict[str, Any]) -> None:
        if isinstance(kendi, bool):
            d["kendi"] = kendi
        kur = d.setdefault("kurulum", {})
        if kid:
            kur["istemci_kimligi"] = kid
        if no:
            kur["uygulama_no"] = no
        if ekip:
            d["ekip_drive"] = ekip

    degistir(store, KAYIT, {}, fn)
    return durum(store, actor, {})


# ---------------------------------------------------------------- picking
def secici(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/drive/secici {koken} -> {url, koken}: a one-time loopback page that opens the Google Picker and
    posts the picked ids to the desk page (``koken`` = the desk's own address, given by the server, not the page)."""
    insan_sart(actor, "pick files from Google Drive")
    jeton, k = _erisim(store), kurulum(store)
    koken = str(req.get("koken") or "")
    if not re.fullmatch(r"https?://[A-Za-z0-9.\-\[\]:]+", koken):
        raise Hata("INVALID_INPUT", "koken must be the desk's origin.", field="koken")
    dil = "en" if req.get("dil") == "en" else "tr"
    tek = secrets.token_urlsafe(24)
    ayarlar = json.dumps(
        {"jeton": jeton, "anahtar": k["api_anahtari"], "uygulama": k["uygulama_no"], "koken": koken, "dil": dil}
    ).replace("<", "\\u003c")
    sayfa = (
        f'<!doctype html><meta charset="utf-8"><title>Google Drive</title><p style="font:16px system-ui;margin:40px">'
        f"{html.escape(SAYFA[dil]['ac'])}</p><script>const C={ayarlar};function ac(){{gapi.load('picker',()=>{{"
        "const P=google.picker;new P.PickerBuilder().addView(new P.DocsView().setIncludeFolders(false))"
        ".enableFeature(P.Feature.MULTISELECT_ENABLED).setOAuthToken(C.jeton).setDeveloperKey(C.anahtar)"
        ".setAppId(C.uygulama).setLocale(C.dil).setCallback(d=>{if(d.action===P.Action.PICKED){"
        "if(window.opener)window.opener.postMessage({rotaDrive:d.docs.map(x=>x.id)},C.koken);window.close();}"
        "else if(d.action===P.Action.CANCEL)window.close();}).build().setVisible(true);}});}</script>"
        f'<script src="{GOOGLE["picker_js"]}" onload="ac()"></script>'
    )

    def ver(yol: str) -> tuple[int, str]:
        with _KILIT:
            tek_ = _SECICI.get("tek") or ""
            if not tek_ or urlparse(yol).path != "/" + tek_:
                return 404, ""
            _SECICI["tek"] = ""  # the page (it carries a short-lived access token) is served once
            _kapat(_SECICI)
        return 200, sayfa

    with _KILIT:
        _kapat(_SECICI)
        _SECICI.clear()
        _SECICI["tek"] = tek
    srv = _dinleyici(ver)
    with _KILIT:
        _SECICI["srv"] = srv
    adres = f"http://127.0.0.1:{srv.server_address[1]}"
    return zarf({"url": f"{adres}/{tek}", "koken": adres})


def _metin(jeton: str, f: dict[str, Any]) -> str:
    """The file's text: Google formats by export, documents by the local reader, plain text as is; else ''."""
    fid, mime = quote(str(f["id"])), str(f.get("mimeType") or "")
    if mime in DISA:
        b = _istek(f"{GOOGLE['api']}/files/{fid}/export?mimeType={quote(DISA[mime])}", jeton=jeton, ham=True)
        return str(b.decode("utf-8", "replace"))
    if int(f.get("size") or 0) > MAX_BAYT:
        return ""
    if mime.startswith("text/"):
        return str(_istek(f"{GOOGLE['api']}/files/{fid}?alt=media", jeton=jeton, ham=True).decode("utf-8", "replace"))
    son = UZANTI.get(mime) or Path(str(f.get("name") or "")).suffix.lower()
    try:
        from yerel import workspace  # noqa: PLC0415 - the local install's document reader (markitdown)
    except ImportError:
        return ""
    if son not in workspace.MARKITDOWN_SUFFIXES or not workspace.markitdown_available():
        return ""
    b = _istek(f"{GOOGLE['api']}/files/{fid}?alt=media", jeton=jeton, ham=True)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / ("dosya" + son)
        p.write_bytes(b)
        return workspace.to_text(p) or ""


def ekle(store: Any, actor: dict[str, Any], req: dict[str, Any], veri: str = "") -> dict[str, Any]:
    """POST /api/v2/drive/ekle {proje, dosyalar: [id]}: each picked file -> knowledge source + canvas input card."""
    insan_sart(actor, "add Drive files to a project")
    pid = str(req.get("proje") or "")
    ids = [str(x) for x in (req.get("dosyalar") or []) if re.fullmatch(r"[A-Za-z0-9_-]{5,200}", str(x))][:20]
    if not ids:
        raise Hata("MISSING_FIELD", "Pick at least one file.", field="dosyalar")
    if not any(p.get("id") == pid for p in oku(store, "projeler", [])):
        raise Hata("NOT_FOUND", "No such project.", field="proje")
    jeton = _erisim(store)
    eklenen = []
    for fid in ids:
        f = _istek(f"{GOOGLE['api']}/files/{quote(fid)}?fields=id,name,mimeType,webViewLink,size", jeton=jeton)
        ad = str(f.get("name") or fid)[:160]
        metin = _metin(jeton, f)[:MAX_METIN]
        yer = ""
        if metin and veri:
            here = store.yer_kok(pid) if hasattr(store, "yer_kok") else None  # #441: a kept project's text stays here
            klasor = Path(here or veri) / "bilgi" / "drive"
            klasor.mkdir(parents=True, exist_ok=True)
            (klasor / (re.sub(r"[^A-Za-z0-9_-]", "_", fid) + ".md")).write_text(metin, encoding="utf-8")
            yer = f"bilgi/drive/{re.sub(r'[^A-Za-z0-9_-]', '_', fid)}.md"
        eklenen.append(_kaydet(store, pid, f, ad, metin, yer))
    degistir(
        store,
        KAYIT,
        {},
        lambda d: d.update(
            dosyalar=((d.get("dosyalar") or []) + [{"ad": e["ad"], "proje": pid} for e in eklenen])[-50:]
        ),
    )
    return zarf({"eklenen": eklenen})


def _kaydet(store: Any, pid: str, f: dict[str, Any], ad: str, metin: str, yer: str) -> dict[str, Any]:
    did = "d-drv-" + hashlib.sha256(str(f["id"]).encode()).hexdigest()[:10]
    ozet = re.sub(r"\s+", " ", metin).strip()[:400]
    ad_ = {"ad": ad}

    def depo(L: list[dict[str, Any]]) -> None:
        rec = next((d for d in L if d.get("id") == did), None)
        if rec is None:
            if any(d.get("ad") == ad for d in L):
                ad_["ad"] = f"{ad} (Drive)"  # the knowledge name is the project's key; never shadow another item
            rec = {"id": did, "ad": ad_["ad"], "kategori": "Google Drive", "bolum": "drive", "durum": "kurulu",
                   "kaynak": "drive", "etiketler": [], "etki": "", "proje": ""}  # fmt: skip
            L.append(rec)
        ad_["ad"] = rec["ad"]
        owners = [x for x in str(rec.get("proje", "")).split(",") if x]
        rec.update(
            link=str(f.get("webViewLink") or ""),
            ne_icin=ozet,
            yer=yer,
            drive_id=str(f["id"]),
            tur=str(f.get("mimeType") or ""),
            tarih=zaman()[:10],
            proje=",".join(owners + ([pid] if pid not in owners else [])),
        )

    degistir(store, "depo", [], depo)

    def proje(L: list[dict[str, Any]]) -> None:
        p = next(x for x in L if x.get("id") == pid)
        if ad_["ad"] not in p.setdefault("depo", []):
            p["depo"].append(ad_["ad"])

    degistir(store, "projeler", [], proje)

    def tuval(T: dict[str, Any]) -> None:  # same shape the canvas' own writes keep (pano_core.tuval._layer_node)
        layer = T.setdefault(pid, {})
        nodes = layer.setdefault("durum", {}).setdefault("dugumler", [])
        nid = "drv_" + did[6:]
        if not any(n.get("id") == nid for n in nodes):
            nodes.append({"id": nid, "adim": None, "asama": 0, "tur": "uygulama", "uyg": "Drive", "yapan": None,
                          "baslik": f"Google Drive \u00b7 {ad_['ad']}"[:300], "durum": "bitti", "maliyet": 0, "gun": 0,
                          "bec": "", "kay": ["d:" + ad_["ad"]]})  # fmt: skip
        layer["surum"] = int(layer.get("surum", 0)) + 1

    degistir(store, "tuval", {}, tuval)
    return {"id": did, "ad": ad_["ad"], "metin": bool(metin)}
