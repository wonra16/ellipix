"""The desk's own secrets (#406, DENETIM-25EKI-TUR9 #3): seal keys an agent must never read.

``sir(ad)`` returns a 32-byte random secret (base64url), created on first use. It lives in the OS keychain (service
"ellipix", user ``kasa:<ad>``). A computer without a keychain gets a 0600 file in the vault folder instead, which is
outside the platform home and the data folder an agent works in, and which the Claude Code hook refuses to read, write
or list (packages/deneyim/hooks/ellipix_hook.mjs). ``ROTA_KASA=bellek`` (tests) keeps it in this process only.

Names: ``arac-muhur`` seals the approved tool list, ``onay-imza`` signs the person's approvals, ``kanarya`` is the
install's decoy secret.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sys
import threading
from pathlib import Path
from typing import Any

from pano_core import ajanlar

_LOCK = threading.Lock()
_CACHE: dict[str, str] = {}


def kasa_dir() -> Path:
    """The vault folder for computers without a keychain. ROTA_KASA_DIR moves it (tests)."""
    if os.environ.get("ROTA_KASA_DIR"):
        return Path(os.environ["ROTA_KASA_DIR"])
    if os.environ.get("ELLIPIX_HOME"):  # tests, a sandbox: as in yerel/runtime.py
        return Path(os.environ["ELLIPIX_HOME"]) / "Ellipix-kasa"
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        now, old = base / "Ellipix-kasa", base / "RotaHQ-kasa"
    else:
        now, old = Path.home() / ".ellipix-kasa", Path.home() / ".rotahq-kasa"
    # a vault made before the rename stays where it is (its secrets seal the person's approvals; never moved)
    return now if now.exists() or not old.exists() else old


def _dosya(ad: str) -> str:
    d = kasa_dir()
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    f = d / ad
    if f.is_file():
        return f.read_text("utf-8").strip()
    yeni = secrets.token_urlsafe(32)
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as h:
        h.write(yeni)
    return yeni


def sir(ad: str) -> str:
    with _LOCK:
        if ad in _CACHE and os.environ.get("ROTA_KASA") != "bellek":
            return _CACHE[ad]
        user = f"kasa:{ad}"
        try:
            k = ajanlar.anahtarlik()
            v = k.get_password(ajanlar.SERVICE, user) or ""
            if not v:
                v = secrets.token_urlsafe(32)
                k.set_password(ajanlar.SERVICE, user, v)
        except Exception:  # noqa: BLE001 - any keychain failure (locked, missing backend, broken stub): 0600 file
            v = _dosya(ad)
        _CACHE[ad] = v
        return v


def muhur(ad: str, veri: Any) -> str:
    """HMAC-SHA256 of the canonical JSON of ``veri`` under the secret ``ad``."""
    raw = json.dumps(veri, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(hmac.new(sir(ad).encode(), raw, hashlib.sha256).digest()).rstrip(b"=").decode()


def muhur_dogru(ad: str, veri: Any, imza: Any) -> bool:
    return isinstance(imza, str) and bool(imza) and hmac.compare_digest(imza, muhur(ad, veri))
