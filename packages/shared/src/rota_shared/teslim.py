"""Delivery page (d6, ohmygame "one link, updated in place"): the rules the desk and the cloud share.

A delivery pack (``paket``) is a project's chosen output files + a short description + the delivery check report
(the slot the delivery-check work fills, ``rapor``). Versions are immutable: v1, v2 ... each in its own folder with a
manifest sealed by its digest; the link shows the newest, every older one stays readable.

What never goes out (checked again on every side, never trusted from the caller):
- the working area: any path part starting with "." or "_" (``_ara``, ``.git``), dependency and cache folders;
- chats, keys, settings, data stores: names that look like them (``YASAK_AD``);
- a text file holding a secret key shape (``cikis.BICIMLER``): refused whole;
- personal data in text (TR id, IBAN, card, e-mail, phone): masked, the approval screen says so; plain-language cues
  (health, family ...) cannot be masked and are shown as a warning, the person decides;
- a private (hassas / gizli) project: no pack at all (the caller checks with its own gizli rule).

Store layout (``Depo``): <root>/<id>/kayit.json and <root>/<id>/v<N>/{manifest.json, dosyalar/<path>}.
The desk keeps it in its data folder, the cloud under ROTA_SUNUCU_VERI/teslim. Same code, two roots.
"""

from __future__ import annotations

import hashlib
import hmac
import io
import json
import os
import re
import secrets
import time
import zipfile
from collections.abc import Callable
from typing import Any

from rota_shared import cikis, json_io, privacy

TURLER = {
    ".mp4": "video",
    ".webm": "video",
    ".m4v": "video",
    ".mov": "video",
    ".jpg": "gorsel",
    ".jpeg": "gorsel",
    ".png": "gorsel",
    ".webp": "gorsel",
    ".gif": "gorsel",
    ".pdf": "pdf",
    ".docx": "belge",
    ".xlsx": "belge",
    ".pptx": "belge",
    ".html": "web",
    ".htm": "web",
    ".mp3": "ses",
    ".wav": "ses",
    ".m4a": "ses",
    ".ogg": "ses",
    ".md": "metin",
    ".txt": "metin",
    # the parts of a multi-file web page, loaded by it from beside it (shown inside the page, not as cards)
    ".css": "parca",
    ".js": "parca",
    ".mjs": "parca",
    ".svg": "parca",
    ".woff2": "font",
    ".woff": "font",
}
MIME = {
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".m4v": "video/mp4",
    ".mov": "video/quicktime",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
    ".md": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
}
METIN_TUR = ("metin", "web", "parca")  # read and masked; the rest is media, never parsed
# served only inside a sandbox (no origin: no cookie, no API of ours): pages, and scripts or SVG opened on their own
KUM = ("web", "parca")
YASAK_AD = re.compile(
    r"(^|/)(node_modules|__pycache__|venv|env|dist-info|site-packages)(/|$)"
    r"|(^|/)[^/]*(sohbet|konusma|chat|transcript|oturum|session|secret|sifre|password|credential|token|"
    r"anahtar|apikey|api_key|private|ozel_anahtar|kasa|vault|cookie)[^/]*$"
    r"|\.(env|key|pem|p12|pfx|crt|kdbx|sqlite|db|jsonl|log|ini|cfg|toml|yaml|yml|json)$"
    r"|(^|/)(PERSON\.md|KOPYA\.json|id_rsa[^/]*|id_ed25519[^/]*)$",
    re.I,
)
SURUM_ADI = re.compile(r"^v([1-9]\d{0,3})$")
ID_RE = re.compile(r"^[a-z0-9-]{6,40}$")
MAX_DOSYA = 30  # files in one version
MAX_TOPLAM = 200 * 1024 * 1024  # bytes in one version (ohmygame allows 100 MiB zips, its cloud 200 MiB per file)
MAX_ACIKLAMA = 2000
MAX_NOT = 500
MAX_GERI = 500  # feedback rows kept per pack (oldest dropped from the pack, never from the project record)
ERISIM = ("davetli", "herkes")
SONUC = ("yaradi", "duzeltme")

# personal data formats masked in text (privacy.detect finds them; this replaces them). Card and TR id are checked
# by their checksums so a long order number is not eaten.
_MASKELI = (
    (privacy._EMAIL, None),
    (privacy._IBAN_TR, privacy.iban_valid),
    (privacy._CARD16, privacy.luhn_valid),
    (privacy._DIGITS11, privacy.tc_kimlik_valid),
    (privacy._PHONE_TR, None),
)
MASKE = "[gizli]"


class TeslimHata(Exception):
    def __init__(self, status: int, kod: str, mesaj: str) -> None:
        super().__init__(mesaj)
        self.status, self.kod, self.mesaj = status, kod, mesaj


def tur(ad: str) -> str | None:
    return TURLER.get(os.path.splitext(ad)[1].lower())


def mime(ad: str) -> str:
    return MIME.get(os.path.splitext(ad)[1].lower(), "application/octet-stream")


def guvenli_yol(ad: str) -> str:
    """A relative path inside the pack: forward slashes, no drive, no '..', no hidden or working-area part."""
    ad = str(ad or "").replace("\\", "/").strip("/")
    parts = ad.split("/")
    if not ad or len(ad) > 200 or ":" in ad or any(p in ("", ".", "..") for p in parts):
        raise TeslimHata(422, "YOL", "Not a path inside the project.")
    return ad


def ad_neden(ad: str) -> str:
    """Why this file never goes out ('' when it may): calisma_alani | gizli_dosya | tur."""
    parts = ad.split("/")
    if any(p.startswith((".", "_")) for p in parts):
        return "calisma_alani"
    if YASAK_AD.search(ad):
        return "gizli_dosya"
    if tur(ad) is None:
        return "tur"
    return ""


def maskele(metin: str) -> str:
    for rx, dogru in _MASKELI:

        def degis(m: re.Match[str], d: Callable[[str], bool] | None = dogru) -> str:
            return MASKE if d is None or d(m.group(m.lastindex or 0)) else m.group(0)

        metin = rx.sub(degis, metin)
    for _ad, rx in cikis.BICIMLER:
        metin = rx.sub(MASKE, metin)
    return metin


def icerik_denetle(ad: str, veri: bytes) -> tuple[str, bytes, list[str]]:
    """(state, bytes to ship, notes). state: uygun | maskeli | sir (refused: a key shape in a text file).
    notes: the masked formats and the plain-language cue groups privacy.detect found (warnings for the person)."""
    if tur(ad) not in METIN_TUR:
        return "uygun", veri, []
    metin = veri.decode("utf-8", errors="replace")
    if cikis.sirlar(metin):
        return "sir", b"", ["anahtar"]
    hits = list(privacy.detect(metin))
    temiz = maskele(metin)
    if temiz != metin:
        return "maskeli", temiz.encode("utf-8"), hits
    return "uygun", veri, hits


def metin_temizle(metin: str, hi: int = MAX_ACIKLAMA) -> str:
    """A description or note on the page: masked, secrets out, plain text (the page never renders HTML from it)."""
    metin = str(metin or "").strip()[:hi]
    if cikis.sirlar(metin):
        raise TeslimHata(422, "SIR", "The text holds something that looks like a key; remove it first.")
    return maskele(metin)


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def muhur(manifest: dict[str, Any]) -> str:
    govde = {k: v for k, v in manifest.items() if k != "muhur"}
    return _sha(json.dumps(govde, sort_keys=True, ensure_ascii=False).encode("utf-8"))


def simdi() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def yeni_id() -> str:
    return "tsl-" + secrets.token_hex(8)


def _yaz_json(yol: str, veri: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    json_io.replace(tmp, yol)


class Depo:
    """Packs on disk. Writers hold the caller's lock (the desk's LOCK, the cloud's per-pack lock)."""

    def __init__(self, kok: str) -> None:
        self.kok = os.path.realpath(kok)

    def _dir(self, pid: str) -> str:
        if not ID_RE.fullmatch(pid or ""):
            raise TeslimHata(404, "YOK", "No such delivery.")
        return os.path.join(self.kok, pid)

    def kayit(self, pid: str) -> dict[str, Any]:
        yol = os.path.join(self._dir(pid), "kayit.json")
        try:
            return dict(json.loads(json_io.read_bytes(yol)))
        except (OSError, ValueError) as e:
            raise TeslimHata(404, "YOK", "No such delivery.") from e

    def var_mi(self, pid: str) -> bool:
        return os.path.isfile(os.path.join(self._dir(pid), "kayit.json"))

    def kaydet(self, pid: str, k: dict[str, Any]) -> None:
        _yaz_json(os.path.join(self._dir(pid), "kayit.json"), k)

    def hepsi(self) -> list[dict[str, Any]]:
        out = []
        for ad in sorted(os.listdir(self.kok)) if os.path.isdir(self.kok) else []:
            if ID_RE.fullmatch(ad):
                try:
                    out.append(self.kayit(ad))
                except TeslimHata:
                    continue
        return out

    def surum_yaz(
        self, pid: str, n: int, dosyalar: list[tuple[str, bytes]], aciklama: str, rapor: Any, kim: str
    ) -> dict[str, Any]:
        """Write version n once (immutable: an existing folder is never touched) and return its sealed manifest."""
        if not dosyalar:
            raise TeslimHata(422, "BOS", "Pick at least one file.")
        if len(dosyalar) > MAX_DOSYA or sum(len(b) for _, b in dosyalar) > MAX_TOPLAM:
            raise TeslimHata(413, "BUYUK", "Too many files or too large for one delivery.")
        kok = os.path.join(self._dir(pid), f"v{n}")
        try:
            os.makedirs(kok)  # exist_ok=False: a version is written exactly once
        except FileExistsError as e:
            raise TeslimHata(409, "SURUM_VAR", "This version already exists; a version never changes.") from e
        liste = []
        for ad, veri in dosyalar:
            ad = guvenli_yol(ad)
            hedef = os.path.realpath(os.path.join(kok, "dosyalar", *ad.split("/")))
            if not hedef.startswith(os.path.join(kok, "dosyalar") + os.sep):
                raise TeslimHata(422, "YOL", "Not a path inside the project.")
            os.makedirs(os.path.dirname(hedef), exist_ok=True)
            with open(hedef, "xb") as f:
                f.write(veri)
            liste.append({"ad": ad, "tur": tur(ad), "boyut": len(veri), "sha256": _sha(veri)})
        m = {"n": n, "tarih": simdi(), "kim": kim, "aciklama": aciklama, "rapor": rapor, "dosyalar": liste}
        m["muhur"] = muhur(m)
        _yaz_json(os.path.join(kok, "manifest.json"), m)
        return m

    def surum(self, pid: str, n: int | None = None) -> dict[str, Any]:
        k = self.kayit(pid)
        L = [int(s["n"]) for s in k.get("surumler") or []]
        if not L:
            raise TeslimHata(404, "YOK", "No version yet.")
        n = max(L) if n is None else n
        if n not in L:
            raise TeslimHata(404, "YOK", "No such version.")
        try:
            m = dict(json.loads(json_io.read_bytes(os.path.join(self._dir(pid), f"v{n}", "manifest.json"))))
        except (OSError, ValueError) as e:
            raise TeslimHata(404, "YOK", "No such version.") from e
        if m.get("muhur") != muhur(m):
            raise TeslimHata(409, "MUHUR", "This version changed after it was sealed.")
        return m

    def dosya(self, pid: str, n: int, ad: str) -> str:
        m = self.surum(pid, n)
        if ad not in {d["ad"] for d in m["dosyalar"]}:
            raise TeslimHata(404, "YOK", "No such file in this version.")
        return os.path.join(self._dir(pid), f"v{n}", "dosyalar", *ad.split("/"))


def surum_ozeti(m: dict[str, Any]) -> dict[str, Any]:
    return {"n": m["n"], "tarih": m["tarih"], "muhur": m["muhur"], "dosya": len(m["dosyalar"])}


def zip_yap(depo: Depo, pid: str, n: int, ek: dict[str, Any]) -> bytes:
    """One version as a zip the cloud accepts: paket.json (manifest + ``ek``: source id, title, project) + files."""
    m = depo.surum(pid, n)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        z.writestr("paket.json", json.dumps({**ek, "kaynak": pid, "manifest": m}, ensure_ascii=False))
        for d in m["dosyalar"]:
            z.write(depo.dosya(pid, n, d["ad"]), "dosyalar/" + d["ad"])
    return buf.getvalue()


def zip_ac(veri: bytes) -> tuple[dict[str, Any], list[tuple[str, bytes]]]:
    """Read a pack zip from outside: every rule again (names, kinds, secrets, masks, sizes, digests)."""
    try:
        z = zipfile.ZipFile(io.BytesIO(veri))
        bilgi = json.loads(z.read("paket.json"))
    except (zipfile.BadZipFile, KeyError, ValueError) as e:
        raise TeslimHata(422, "ZIP", "Not a delivery pack.") from e
    m = bilgi.get("manifest") if isinstance(bilgi, dict) else None
    if not isinstance(m, dict) or m.get("muhur") != muhur(m) or not isinstance(m.get("dosyalar"), list):
        raise TeslimHata(422, "MUHUR", "The pack's seal does not match.")
    if not ID_RE.fullmatch(str(bilgi.get("kaynak") or "")) or not isinstance(m.get("n"), int) or m["n"] < 1:
        raise TeslimHata(422, "ZIP", "Not a delivery pack.")
    adlar = {i.filename for i in z.infolist()}
    if len(m["dosyalar"]) > MAX_DOSYA or sum(i.file_size for i in z.infolist()) > MAX_TOPLAM + 1024 * 1024:
        raise TeslimHata(413, "BUYUK", "Too many files or too large for one delivery.")
    out = []
    for d in m["dosyalar"]:
        ad = guvenli_yol(str(d.get("ad") or ""))
        if ad_neden(ad):
            raise TeslimHata(422, "GIZLI", f"{ad}: this kind of file never goes out.")
        if "dosyalar/" + ad not in adlar:
            raise TeslimHata(422, "ZIP", f"{ad}: missing from the pack.")
        b = z.read("dosyalar/" + ad)
        if _sha(b) != d.get("sha256"):
            raise TeslimHata(422, "MUHUR", f"{ad}: changed after it was sealed.")
        durum, temiz, _ = icerik_denetle(ad, b)
        if durum == "sir":
            raise TeslimHata(422, "SIR", f"{ad}: holds something that looks like a key.")
        if temiz != b:
            raise TeslimHata(422, "MASKE", f"{ad}: personal data was not masked.")
        out.append((ad, b))
    bilgi["aciklama"] = metin_temizle(m.get("aciklama") or "")
    bilgi["baslik"] = metin_temizle(bilgi.get("baslik") or "", 160)
    return bilgi, out


def davet_uret() -> str:
    return secrets.token_urlsafe(18)


def erisim_var(kayit: dict[str, Any], anahtar: str) -> bool:
    if kayit.get("erisim") == "herkes":
        return True
    gizli = str(kayit.get("davet") or "")
    return bool(gizli) and hmac.compare_digest(gizli.encode(), str(anahtar or "").encode())


def geri_bildirim(sonuc: str, not_: str, surum: int, paket: str, hedef: str, zaman_ad: str) -> dict[str, Any]:
    """One 'did it work' row from the person who got the delivery; it lands in the project's 8th step."""
    if sonuc not in SONUC:
        raise TeslimHata(422, "SONUC", "sonuc must be yaradi or duzeltme.")
    temiz = metin_temizle(not_, MAX_NOT)
    return {
        "id": "gb-" + secrets.token_hex(6),
        "paket": paket,
        "surum": surum,
        "ne_zaman": "teslim",
        "ne_zaman_ad": zaman_ad,
        "hedef": hedef,
        "gercek": temiz,
        "tuttu": sonuc == "yaradi",
        "sonuc": sonuc,
        "kaynak": "teslim",
        "tarih": simdi(),
    }


def projeye_ekle(P: Any, proje: str, kayit: dict[str, Any]) -> Any:
    """The desk's projects file with the row added to that project's measures (olcumler); unknown project: as is.
    The same row twice (by id) is added once."""
    rows = P.get("projeler", []) if isinstance(P, dict) else P
    p = next((x for x in rows or [] if isinstance(x, dict) and x.get("id") == proje), None)
    if p is not None and not any(r.get("id") == kayit["id"] for r in p.get("olcumler") or [] if isinstance(r, dict)):
        p.setdefault("olcumler", []).append(kayit)
    return P


def galeri_karti(k: dict[str, Any], m: dict[str, Any]) -> dict[str, Any]:
    kapak = next((d["ad"] for d in m["dosyalar"] if d["tur"] == "gorsel"), None)
    video = next((d["ad"] for d in m["dosyalar"] if d["tur"] == "video"), None)
    return {
        "id": k["id"],
        "baslik": k.get("baslik") or "",
        "aciklama": (m.get("aciklama") or "")[:200],
        "surum": m["n"],
        "tarih": m["tarih"],
        "kapak": kapak,
        "video": video if not kapak else None,
        "turler": sorted({d["tur"] for d in m["dosyalar"]}),
    }
