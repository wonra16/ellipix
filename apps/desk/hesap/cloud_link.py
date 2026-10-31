"""Link this computer's desk to the person's getrotahq account (the cloud account system of WS-5).

The account, its passkey, its role (founder = admin, set on the server) and its membership (gift, trial ...)
live in the cloud. This module only asks: it starts the cloud's device-code flow (RFC 8628, the same one
``ellipix connect`` uses), the person approves in the cloud page with their passkey, and the desk keeps the key
in the per-user configuration folder (never in the data folder, never in a backup). Then it reads
``GET /api/v2/hesap`` to show who is signed in, with which role and plan. Read-only scope: ``session:read``.

Network: only to the configured cloud address (https, or loopback for tests), only when the person presses
the button or opens the account page.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any

from rota_shared import SERVER

from .msg import Fail, t

DEFAULT_URL = SERVER
CLIENT = t("client_name")
SCOPE = "session:read"


class LinkError(Fail):
    pass


def config_dir() -> str:
    """Per-user app folder (same as the local runtime's), outside every data folder."""
    if os.environ.get("ROTA_CONFIG_DIR"):
        return os.path.realpath(os.environ["ROTA_CONFIG_DIR"])
    new, old = _home("Ellipix"), _home("RotaHQ")
    # the old RotaHQ folder until the desk's one-time move to the new name (yerel/runtime.py move_home)
    return old if not os.path.exists(new) and os.path.isdir(old) else new


def _home(name: str) -> str:
    if os.environ.get("ELLIPIX_HOME"):  # tests, a sandbox: as in yerel/runtime.py
        return os.path.join(os.environ["ELLIPIX_HOME"], name)
    if sys.platform == "win32":
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), name)
    if sys.platform == "darwin":
        return os.path.expanduser(f"~/Library/Application Support/{name}")
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), name.lower())


def _file() -> str:
    return os.path.join(config_dir(), "bulut.json")


def _load() -> dict[str, Any]:
    try:
        with open(_file(), encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(v: dict[str, Any]) -> None:
    os.makedirs(config_dir(), exist_ok=True)
    tmp = _file() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=1)
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, _file())


def check_url(url: str) -> str:
    url = url.strip().rstrip("/")
    loop = url.startswith(("http://127.0.0.1:", "http://localhost:"))
    if not (url.startswith("https://") or loop):
        raise LinkError("link_https")
    return url


def cloud_url() -> str:
    return check_url(os.environ.get("ROTA_BULUT_URL") or _load().get("url") or DEFAULT_URL)


def _call(method: str, url: str, body: Any = None, token: str = "") -> tuple[int, Any]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)  # noqa: S310 - checked https/loopback address
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    # Cloudflare's browser check in front of the beta refuses the default Python-urllib agent (error 1010)
    req.add_header("User-Agent", "Ellipix-Desk (+https://getrotahq.com)")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:  # noqa: S310
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}
    except (OSError, ValueError) as e:
        raise LinkError("link_unreachable") from e


def status() -> dict[str, Any]:
    v = _load()
    pending = v.get("bekleyen") or {}
    if pending and pending.get("bitis", 0) < time.time():
        pending = {}
    return {
        "url": v.get("url") or os.environ.get("ROTA_BULUT_URL") or DEFAULT_URL,
        "bagli": bool(v.get("jeton")),
        "hesap": v.get("hesap"),
        "uyelik": v.get("uyelik"),
        "guncellendi": v.get("guncellendi", ""),
        "bekleyen": {k: pending[k] for k in ("user_code", "verification_uri_complete")} if pending else None,
    }


def start(url: str = "") -> dict[str, Any]:
    base = check_url(url) if url else cloud_url()
    code, j = _call("POST", base + "/api/v2/cihaz-kodu", {"client_name": CLIENT, "scope": SCOPE})
    if code != 200 or not j.get("device_code"):
        raise LinkError("link_start_failed", error=j.get("error") or code)
    v = _load()
    v.update(
        url=base,
        bekleyen={
            "device_code": j["device_code"],
            "user_code": j["user_code"],
            "verification_uri_complete": j.get("verification_uri_complete") or j.get("verification_uri"),
            "aralik": int(j.get("interval", 5)),
            "bitis": time.time() + int(j.get("expires_in", 600)),
        },
    )
    _save(v)
    return status()


def poll() -> dict[str, Any]:
    """One poll. {durum: bekliyor | bagli | reddedildi | suresi_doldu}."""
    v = _load()
    p = v.get("bekleyen")
    if not p:
        return {"durum": "bagli" if v.get("jeton") else "yok", **status()}
    code, j = _call(
        "POST",
        v["url"] + "/api/v2/cihaz-kodu/jeton",
        {"device_code": p["device_code"], "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
    )
    if code == 200 and j.get("access_token"):
        v.pop("bekleyen", None)
        v["jeton"] = j["access_token"]
        _save(v)
        return {"durum": "bagli", **refresh()}
    err = j.get("error", "")
    if err in ("access_denied", "expired_token", "invalid_grant"):
        v.pop("bekleyen", None)
        _save(v)
        return {"durum": "reddedildi" if err == "access_denied" else "suresi_doldu", **status()}
    return {"durum": "bekliyor", **status()}


def refresh() -> dict[str, Any]:
    v = _load()
    if not v.get("jeton"):
        return status()
    code, j = _call("GET", v["url"] + "/api/v2/hesap", token=v["jeton"])
    if code == 401:  # the key was revoked in the cloud
        v.pop("jeton", None)
        _save(v)
        raise LinkError("link_revoked")
    if code != 200:
        raise LinkError("link_no_account")
    data = j.get("data", j)
    acc = data.get("account") or {}
    v["hesap"] = {
        "id": acc.get("id"),
        "ad": acc.get("name"),
        "rol": "founder" if acc.get("role") == "founder" else "member",
    }
    v["uyelik"] = data.get("membership")
    v["guncellendi"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    _save(v)
    return status()


def get(path: str) -> tuple[int, Any]:
    """One read from the linked account (the key's own scope decides what it may see); 401 when not linked."""
    v = _load()
    if not v.get("jeton"):
        return 401, {}
    return _call("GET", check_url(v.get("url") or cloud_url()) + path, token=v["jeton"])


def unlink() -> dict[str, Any]:
    v = _load()
    for k in ("jeton", "bekleyen", "hesap", "uyelik"):
        v.pop(k, None)
    _save(v)
    return status()
