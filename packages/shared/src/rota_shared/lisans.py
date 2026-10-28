"""One signed lease for Ellipix (#415 G-06, #343): the license pass and the paid step lease are the same token.

Format: ``rl1.<payload>.<signature>``, both parts base64url without padding. The signature is Ed25519 over the bytes
``rl1.<payload>``. The algorithm is fixed here, in code: nothing in the token chooses it (the Keygen warning: never
trust an ``alg`` field). ``kid`` only picks one of OUR public keys from ``ACIK_ANAHTARLAR``; an unknown kid is refused.

Payload (JSON): ``v`` (1), ``kid``, ``tur`` ("lisans" | "adim" | "iskelet"), ``hesap`` (the account the lease is
bound to), ``iat`` and ``exp`` (unix seconds). A license also carries ``plan``, ``haklar`` (what it opens) and
``cevrimdisi`` (until when it still opens read-only work with no internet, #343: 24 h pass + 7 days offline). A step
lease carries ``ustalik``, ``adim`` and ``sha`` (sha256 of the step text it came with). A pack skeleton (G-06)
carries ``surum``, ``paketler`` (door data only) and ``kartlar`` (the capability map), with the licence's times.

Only the server signs (``imzala`` needs the private key, which lives in the server's secret store, never in the
package). Everyone else only verifies with the public keys below.

Seam for the Rust core (#320): ``dogrula`` is the whole contract. A Rust port verifies the same bytes with the same
fixed algorithm and must pass the vectors in ``packages/shared/tests/test_lisans.py`` (VEKTOR); the Python call
sites keep calling ``dogrula`` and only its body moves.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import time
from typing import Any

FORMAT = "rl1"
ALG = "Ed25519"  # fixed; there is no other branch
LISANS_SANIYE = 24 * 3600  # #343: the pass is renewed daily
CEVRIMDISI_SANIYE = 7 * 24 * 3600  # #343: then 7 more days offline, read-only
ADIM_SANIYE = 10 * 60  # a paid step lease: long enough to do the step, short enough to be worthless when copied
SAAT_PAYI = 120  # clock skew we accept on iat

# kid -> raw 32-byte Ed25519 public key. Production keys are added here by scripts/lisans_anahtar.py (the private half
# goes to the server's secret store). Empty = nothing verifies = nothing paid opens (fail closed). Tests patch this.
ACIK_ANAHTARLAR: dict[str, bytes] = {}


class LisansHata(Exception):
    """The token does not verify. ``kod``: bicim | anahtar | imza | tur | sure | hesap | kitaplik."""

    def __init__(self, kod: str, mesaj: str) -> None:
        super().__init__(mesaj)
        self.kod = kod


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _kanonik(yuk: dict[str, Any]) -> bytes:
    return json.dumps(yuk, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def imzala(yuk: dict[str, Any], ozel: bytes, kid: str) -> str:
    """Server only: sign ``yuk`` (``kid`` and ``v`` are set here) with the raw 32-byte Ed25519 private key."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: PLC0415

    govde = _b64(_kanonik({**yuk, "v": 1, "kid": kid}))
    imza = Ed25519PrivateKey.from_private_bytes(ozel).sign(f"{FORMAT}.{govde}".encode("ascii"))
    return f"{FORMAT}.{govde}.{_b64(imza)}"


def lisans_yuku(hesap: str, plan: str, haklar: list[str], simdi: float | None = None) -> dict[str, Any]:
    t = int(time.time() if simdi is None else simdi)
    return {
        "tur": "lisans",
        "hesap": hesap,
        "plan": plan,
        "haklar": sorted(set(haklar)),
        "iat": t,
        "exp": t + LISANS_SANIYE,
        "cevrimdisi": t + LISANS_SANIYE + CEVRIMDISI_SANIYE,
    }


def adim_yuku(hesap: str, ustalik: str, adim: int, sha: str, simdi: float | None = None) -> dict[str, Any]:
    t = int(time.time() if simdi is None else simdi)
    return {
        "tur": "adim",
        "hesap": hesap,
        "ustalik": ustalik,
        "adim": adim,
        "sha": sha,
        "iat": t,
        "exp": t + ADIM_SANIYE,
    }


def iskelet_yuku(
    hesap: str, paketler: dict[str, Any], kartlar: list[Any], simdi: float | None = None
) -> dict[str, Any]:
    """G-06: the door data of the packs an account holds and the capability map, signed like the licence (same day,
    same 7 offline days). ``surum`` names the content, so a desk can tell a new bundle from a re-sent one."""
    t = int(time.time() if simdi is None else simdi)
    surum = hashlib.sha256(_kanonik({"paketler": paketler, "kartlar": kartlar})).hexdigest()[:16]
    return {
        "tur": "iskelet",
        "hesap": hesap,
        "surum": surum,
        "paketler": paketler,
        "kartlar": kartlar,
        "iat": t,
        "exp": t + LISANS_SANIYE,
        "cevrimdisi": t + LISANS_SANIYE + CEVRIMDISI_SANIYE,
    }


def dogrula(
    token: str,
    tur: str,
    simdi: float | None = None,
    hesap: str | None = None,
    cevrimdisi: bool = False,
) -> dict[str, Any]:
    """The payload of a token we signed, of kind ``tur``, still valid now (and bound to ``hesap`` when given).
    ``cevrimdisi=True`` (a license or pack skeleton read with no internet) also accepts the 7 offline days.
    Raises LisansHata."""
    parcalar = str(token or "").split(".")
    if len(parcalar) != 3 or parcalar[0] != FORMAT:
        raise LisansHata("bicim", "not an Ellipix lease")
    try:
        govde, imza = _unb64(parcalar[1]), _unb64(parcalar[2])
        yuk = json.loads(govde)
    except (binascii.Error, ValueError) as e:
        raise LisansHata("bicim", "unreadable lease") from e
    if not isinstance(yuk, dict) or yuk.get("v") != 1:
        raise LisansHata("bicim", "unknown lease version")
    acik = ACIK_ANAHTARLAR.get(str(yuk.get("kid")))
    if acik is None:
        raise LisansHata("anahtar", "not signed by an Ellipix key")
    try:
        from cryptography.exceptions import InvalidSignature  # noqa: PLC0415
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey  # noqa: PLC0415
    except ImportError as e:  # a build without the library verifies nothing: fail closed
        raise LisansHata("kitaplik", "this build cannot verify leases") from e
    try:
        Ed25519PublicKey.from_public_bytes(acik).verify(imza, f"{FORMAT}.{parcalar[1]}".encode("ascii"))
    except (InvalidSignature, ValueError) as e:
        raise LisansHata("imza", "signature does not match") from e
    if _kanonik(yuk) != govde:  # one canonical form only: re-encoded payloads are not ours
        raise LisansHata("bicim", "non-canonical lease")
    if yuk.get("tur") != tur:
        raise LisansHata("tur", f"this is a {yuk.get('tur')} lease, not {tur}")
    t = time.time() if simdi is None else simdi
    son = yuk.get("cevrimdisi") if cevrimdisi and tur in ("lisans", "iskelet") else yuk.get("exp")
    if not isinstance(yuk.get("iat"), int) or yuk["iat"] > t + SAAT_PAYI or not isinstance(son, int) or son <= t:
        raise LisansHata("sure", "the lease has expired")
    if hesap is not None and str(yuk.get("hesap")) != str(hesap):
        raise LisansHata("hesap", "the lease belongs to another account")
    return yuk
