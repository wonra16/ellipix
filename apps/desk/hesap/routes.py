"""HTTP edge (local desk) for: account link to the cloud, folder import, backup/restore, radar profile, admin health.

``handle(req)`` answers a request that belongs here and returns ``None`` for any other path, so the desk server
keeps everything else. ``req`` = {method, path, query, headers, body, data, human, origin, origins}.

Who may call: everything except ``GET /api/v2/hesap/ben`` needs the person at the browser (``human``: the
HttpOnly page-load cookie, plan B2 / audit K1) and, for writes, our own Origin. A tokenless script or an agent
token gets 403 AGENT_CANNOT_ADMIN. Every write is a line in the desk's change log (who / what / why).
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from typing import Any

from . import backup, cloud_link, health, importer, silme, temiz
from .msg import Fail, t

PROFILE_FIELDS = {
    "dil": ("en", "tr"),
    "siklik": ("gunluk", "2gunde1", "haftalik", "elle", "kapali"),
    "kota_modu": ("koru", "normal", "bol"),
    "beyin_modu": ("otomatik", "bulut", "yerel"),
}
# suggestions only (denetim 4): a person's own free-text interest is kept and scored as its own word
INTERESTS = (
    "video_modeli",
    "gorsel_duzenleme",
    "ses_muzik",
    "3d_vfx",
    "kurgu_otomasyon",
    "ajan_claude_mcp",
    "stil_teknik",
    "site_arac",
)
RESTORE = "/api/v2/hesap/yedek/yukle"


class Refused(Fail):
    def __init__(self, status: int, code: str, key: str = "not_found", **kw: Any) -> None:
        super().__init__(key, **kw)
        self.status, self.code = status, code


def lang(data: str) -> str:
    try:
        with open(os.path.join(data, "veri", "ayarlar_v2.json"), encoding="utf-8") as f:
            return "en" if json.load(f).get("dil") == "en" else "tr"
    except (OSError, ValueError, AttributeError):
        return "tr"


class Reply:
    def __init__(self, status: int, body: Any, headers: dict[str, str] | None = None, kind: str = "") -> None:
        self.status, self.body, self.headers = status, body, headers or {}
        self.kind = kind or "application/json; charset=utf-8"


def too_big(data: str) -> Reply:
    """A backup over backup.MAX_BACKUP: the person reads why (the server read the body, so the browser gets this)."""
    mb = backup.MAX_BACKUP // (1024 * 1024)
    return Reply(413, {"ok": False, "kod": "backup_too_big", "hata": t("backup_too_big", lang(data), mb=mb)})


def founder(data: str) -> bool:
    """The founder's desk (Tur 1): the owner's own copy, or linked to the cloud account whose role is founder (set on
    the server, never through this API). Only there do the founder view and the admin routes answer."""
    mark = _read(os.path.join(data, "KOPYA.json"))
    # a fresh install ("bos") or an import/restore (klasor/yedek) is marked owner too; only a real owner copy counts
    if mark.get("kind") == "owner" and (mark.get("live") or mark.get("kaynak") not in ("bos", "klasor", "yedek")):
        return True
    return (cloud_link.status().get("hesap") or {}).get("rol") == "founder"


def rewrites_folder(path: str, method: str) -> bool:
    """Account deletion and a clean start rewrite the data folder: the server holds its write lock around them."""
    return path == "/api/v2/hesap/sil" or (path.startswith("/api/v2/hesap/baslangic") and method == "POST")


def mine(path: str) -> bool:
    return path.startswith(("/api/v2/hesap/", "/api/v2/yonetici/"))


def log(data: str, what: str, name: str = "", why: str = "") -> None:
    """One line in the desk's own change log (the "What changed" list); ``what`` is a message key."""
    row = {
        "zaman": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "kim": t("log_who", lang(data)),
        "liste": "hesap",
        "id": "",
        "ad": name[:120],
        "ne": t(what, lang(data)),
        "eski": "",
        "yeni": "",
        "neden": why[:300],
    }
    path = os.path.join(data, "veri", "degisiklikler.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "ab") as f:  # bytes: the same "\n" line ends on every system
        f.write((json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8"))


def radar_profile(data: str) -> dict[str, Any]:
    def load(name: str) -> Any:
        try:
            with open(os.path.join(data, "radar", name), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    prof, src = load("profil.json"), load("kaynaklar.json")
    counts = {k: len(v) for k, v in (src or {}).items() if isinstance(v, (list, dict)) and not k.startswith("_")}
    return {
        "var": prof is not None,
        "profil": prof or {},
        "kaynaklar": counts,
        "secenek": PROFILE_FIELDS,
        "ilgi_secenek": INTERESTS + tuple(i for i in (prof or {}).get("ilgi") or [] if i not in INTERESTS),
    }


def radar_profile_save(data: str, req: dict[str, Any]) -> dict[str, Any]:
    path = os.path.join(data, "radar", "profil.json")
    try:
        with open(path, encoding="utf-8") as f:
            prof = json.load(f)
    except FileNotFoundError:
        prof = {}
    for k, allowed in PROFILE_FIELDS.items():
        if k in req:
            if req[k] not in allowed:
                raise Refused(422, "INVALID_INPUT", "bad_field", field=k)
            prof[k] = req[k]
    if "ilgi" in req:
        if not isinstance(req["ilgi"], list):
            raise Refused(422, "INVALID_INPUT", "bad_field", field="ilgi")
        ilgi = list(dict.fromkeys(" ".join(str(x).split())[:60] for x in req["ilgi"] if str(x).strip()))
        if not ilgi:
            raise Refused(422, "INVALID_INPUT", "need_interest")
        prof["ilgi"] = ilgi[:40]
    if "niyetler" in req:  # the intents the nightly Radar scores with (first one wins for now)
        niyetler = req["niyetler"]
        if not isinstance(niyetler, list) or not all(re.fullmatch(r"N\d{1,2}", str(x)) for x in niyetler):
            raise Refused(422, "INVALID_INPUT", "bad_field", field="niyetler")
        prof["niyetler"] = list(dict.fromkeys(str(x) for x in niyetler))[:5]
    if "saat" in req:
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(req["saat"])):
            raise Refused(422, "INVALID_INPUT", "bad_time")
        prof["saat"] = req["saat"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(prof, f, ensure_ascii=False, indent=1)
    os.replace(path + ".tmp", path)
    return radar_profile(data)


def _json_body(raw: bytes) -> dict[str, Any]:
    try:
        v = json.loads(raw or b"{}")
    except ValueError as e:
        raise Refused(400, "INVALID_INPUT", "bad_request") from e
    if not isinstance(v, dict):
        raise Refused(400, "INVALID_INPUT", "bad_request")
    return v


def _read(path: str) -> dict[str, Any]:
    try:
        with open(path, encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def _short(path: str) -> str:
    """Shown on screen with the home folder as ~ (the account name stays off screens and screenshots)."""
    home = os.path.expanduser("~")
    return "~" + path[len(home) :] if os.path.normcase(path).startswith(os.path.normcase(home)) else path


def _changes(data: str, limit: int = 300) -> list[dict[str, Any]]:
    path = os.path.join(data, "veri", "degisiklikler.jsonl")
    rows: list[dict[str, Any]] = []
    if os.path.isfile(path):
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict):
                    rows.append(r)
    return rows[-limit:][::-1]


def handle(r: dict[str, Any]) -> Reply | None:
    if not mine(r["path"]):
        return None
    try:
        return _route(r, r["path"], r["method"])
    except Refused as e:
        return Reply(e.status, {"ok": False, "kod": e.code, "hata": e.text(lang(r["data"]))})
    except Fail as e:  # backup, import and cloud-link errors
        return Reply(422, {"ok": False, "kod": e.key, "hata": e.text(lang(r["data"]))})


def _delete_account(r: dict[str, Any], data: str, req: dict[str, Any]) -> Reply:
    """KVKK m.7: step 1 (no word) answers what would go; step 2 (the word typed) does it. Never on the sample or a
    live view. The person, our Origin and the page cookie were checked before this point."""
    mark = _read(os.path.join(data, "KOPYA.json"))
    if mark.get("kind") == "sample" or mark.get("live"):  # made-up data, or a read-only view of another folder
        return Reply(200, {"ok": False, "kapali": True, "hata": t("delete_closed", lang(data))})
    roots: dict[str, str] = {}  # a served copy keeps every root inside its own data folder
    if not silme.confirmed(req.get("onay")):
        return Reply(
            400,
            {
                "ok": False,
                "kod": "ONAY_GEREKLI",
                "hata": t("delete_confirm", lang(data)),
                "ne_olur": silme.preview(data, roots),
            },
        )
    language = lang(data)
    cloud_link.unlink()
    res = silme.delete_personal(data, roots)
    log(data, "log_deleted", t("files", language, n=res["silindi"]["dosya"]))
    return Reply(200, {**res, "mesaj": t("delete_done", language)})


def _moved_in(data: str) -> bool:
    """The per-user config says this install's work was copied from an earlier one (move_home sets it), and this desk
    serves that install's data folder: a desk started on another folder (a test, a sample) is never asked."""
    try:
        from yerel import runtime  # noqa: PLC0415 - local install only

        return bool(runtime.read_config().get("baslangic_sor")) and os.path.realpath(data) == os.path.realpath(
            runtime.data_dir()
        )
    except ImportError:
        return False


def _clean_start(data: str, path: str, req: dict[str, Any]) -> Reply:
    """Tur 22 fix 8: the person's yes. "Start clean" moves the work into a dated backup in the data folder; "let me
    pick" then brings back only the ticked projects; later any project comes back one by one. Never on the sample or
    a live view (made-up data / read only)."""
    mark = _read(os.path.join(data, "KOPYA.json"))
    if mark.get("kind") == "sample" or mark.get("live"):
        return Reply(200, {"ok": False, "kapali": True, "hata": t("clean_closed", lang(data))})
    ids = [str(x) for x in req.get("projeler") or [] if isinstance(x, str)][:500]
    try:
        if path.endswith("/geri"):
            res = temiz.geri_getir(data, str(req.get("yedek", "")), ids, hepsi=req.get("hepsi") is True)
            log(data, "log_brought_back", ", ".join(res["projeler"])[:200], res["yedek"])
        else:
            res = temiz.sec(data, str(req.get("secim", "")), ids)
            if res["secim"] != "hepsi":
                log(data, "log_clean", res.get("yedek", ""))
    except ValueError as e:
        return Reply(422, {"ok": False, "kod": "INVALID_INPUT", "alan": str(e)})
    return Reply(200, {"ok": True, **res})


def _route(r: dict[str, Any], path: str, method: str) -> Reply:
    data = r["data"]
    if path == "/api/v2/hesap/ben" and method == "GET":
        kurucu = bool(r["human"]) and founder(data)
        return Reply(200, {"kip": "yerel", "insan": r["human"], "kurucu": kurucu, "bulut": cloud_link.status()})
    if not r["human"]:
        raise Refused(403, "AGENT_CANNOT_ADMIN", "person_only")
    if path.startswith("/api/v2/yonetici/") and not founder(data):
        raise Refused(403, "FOUNDER_ONLY", "founder_only")
    if method == "POST" and r["origin"] not in r["origins"]:
        raise Refused(403, "ORIGIN", "bad_origin")
    if method == "GET":
        if path == "/api/v2/hesap/yedek":
            return Reply(
                200,
                {
                    "liste": backup.listing(data),
                    "sifreleme": backup.crypto_available(),
                    "klasor": _short(backup.backup_dir(data)),
                },
            )
        if path == "/api/v2/hesap/klasor":
            last = _read(os.path.join(data, "aktarma.json"))
            # #427: nothing on the computer is looked through or offered; an old folder comes only when the person
            # picks it (the work starts in a new empty folder). The last folder they picked is in "son".
            return Reply(200, {"son": {k: v for k, v in last.items() if k != "dosyalar"} if last else None})
        if path == "/api/v2/hesap/kaynak":  # one file or folder listing, read when asked
            q = {k: v[0] if isinstance(v, list) else v for k, v in (r.get("query") or {}).items()}  # both servers
            return Reply(200, importer.read_source(data, q.get("proje", ""), q.get("yol", ""), q.get("dosya", "")))
        if path == "/api/v2/hesap/radar-profil":
            return Reply(200, radar_profile(data))
        if path == "/api/v2/hesap/baslangic":  # Tur 22 fix 8: read only (the bring-in-earlier-work scan)
            d = temiz.durum(data)
            mark = _read(os.path.join(data, "KOPYA.json"))
            # ask once only where the work came from an earlier install (yerel/runtime.move_home) and the person has
            # not chosen; never on the sample or a live view. Settings > Your data offers it any time.
            d["sor"] = bool(d["sor"] and _moved_in(data) and mark.get("kind") != "sample" and not mark.get("live"))
            return Reply(200, {"ok": True, **d})
        if path == "/api/v2/hesap/baslangic/liste":  # the checklist of one clean-start backup
            q = {k: v[0] if isinstance(v, list) else v for k, v in (r.get("query") or {}).items()}
            try:
                kok = temiz._yedek_yolu(data, str(q.get("yedek", "")))
            except ValueError:
                raise Refused(404, "NOT_FOUND") from None
            projeler = temiz.liste(os.path.join(kok, "veri"), kok)
            return Reply(200, {"ok": True, "yedek": q.get("yedek"), "projeler": projeler})
        if path == "/api/v2/yonetici/saglik":
            return Reply(200, health.report(data))
        if path == "/api/v2/yonetici/denetim":
            return Reply(200, {"liste": _changes(data)})
        raise Refused(404, "NOT_FOUND")
    raw = r["body"]
    if path == RESTORE:
        res = backup.restore(data, raw, r["headers"].get("X-Rota-Sifre", "") or "")
        log(data, "log_restored", t("files", lang(data), n=res["dosya"]), str(res.get("yedek_tarihi", "")))
        return Reply(200, res)
    req = _json_body(raw)
    if path == "/api/v2/hesap/yedek/al":
        blob = backup.build(backup.folder_files(data), str(req.get("sifre", "")))
        log(data, "log_backup_encrypted" if req.get("sifre") else "log_backup")
        name = "ellipix-yedek-" + time.strftime("%Y-%m-%d") + ".ellipix"
        return Reply(200, blob, {"Content-Disposition": f'attachment; filename="{name}"'}, "application/octet-stream")
    if path == "/api/v2/hesap/klasor":
        secim = req.get("secim") or []  # #427: the opt-in parts; the desk's own work always comes
        res = importer.import_folder(str(req.get("kok", "")), data, r.get("api", ""), lang(data), secim)
        log(data, "log_imported", t("files", lang(data), n=res["dosya"]), res["kok"])
        return Reply(200, {"ok": True, **res})
    if path == "/api/v2/hesap/kaynak":  # #427: an old folder as a project's read-only source (not copied, not indexed)
        res = importer.link_source(data, str(req.get("proje", "")), str(req.get("yol", "")))
        log(data, "log_source_linked", res["proje"], str(req.get("yol", "")))
        return Reply(200, {"ok": True, **res})
    if path == "/api/v2/hesap/kaynak/kaldir":  # the link goes to the project's archive, the folder is untouched
        res = importer.unlink_source(data, str(req.get("proje", "")), str(req.get("yol", "")))
        log(data, "log_source_unlinked", res["proje"], str(req.get("yol", "")))
        return Reply(200, {"ok": True, **res})
    if path == "/api/v2/hesap/radar-profil":
        res = radar_profile_save(data, req)
        log(
            data,
            "log_radar",
            ", ".join(sorted(k for k in req if k in PROFILE_FIELDS or k in ("ilgi", "saat"))),
        )
        return Reply(200, res)
    if path == "/api/v2/hesap/sil":
        return _delete_account(r, data, req)
    if path in ("/api/v2/hesap/baslangic", "/api/v2/hesap/baslangic/geri"):
        return _clean_start(data, path, req)
    if path == "/api/v2/hesap/bulut/baglan":
        return Reply(200, cloud_link.start(str(req.get("url", ""))))
    if path == "/api/v2/hesap/bulut/bekle":
        res = cloud_link.poll()
        if res["durum"] == "bagli":
            log(data, "log_linked", str((res.get("hesap") or {}).get("ad", "")))
            from . import yontem  # noqa: PLC0415 - G-06: the account's packs reach this desk right after linking

            threading.Thread(target=yontem.iskelet_yenile, daemon=True).start()
        return Reply(200, res)
    if path == "/api/v2/hesap/bulut/yenile":
        return Reply(200, cloud_link.refresh())
    if path == "/api/v2/hesap/bulut/kes":
        log(data, "log_unlinked")
        return Reply(200, cloud_link.unlink())
    raise Refused(404, "NOT_FOUND")
