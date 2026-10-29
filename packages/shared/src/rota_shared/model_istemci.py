"""One OpenAI-compatible model client (#446, #402): the person's own key (OpenRouter, OpenAI, any compatible address)
or a model on their computer (Ollama, LM Studio). The desk and the server speak to every model through this one
interface; changing the model is changing the address or the model name. Standard library only.

- ``Istemci(uc, anahtar, model).sohbet(mesajlar)``: one chat answer {metin, girdi, cikti, yarim} (usage as given;
  yarim = the answer ceiling cut it).
- ``.saglik()``: the health check: the model list (GET /models, spends nothing), how long it took, and which kind of
  server answered (``tur``: ollama | lmstudio | openrouter | uyumlu). An error never carries the key.
- ``sunucudan()``: the server's own client from its settings (ROTA_MODEL_UC / ROTA_MODEL_ADI / ROTA_MODEL_ANAHTAR).
"""

from __future__ import annotations

import ipaddress
import json
import os
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

ADRESLER = {
    "openrouter": "https://openrouter.ai/api/v1",
    "openai": "https://api.openai.com/v1",
    "anthropic": "https://api.anthropic.com/v1",  # its OpenAI-compatible door (Claude models, pictures too)
    "deepseek": "https://api.deepseek.com/v1",
    "opencode_zen": "https://opencode.ai/inference/openai/v1",  # OpenCode's gateway: one key, many models
    "google": "https://generativelanguage.googleapis.com/v1beta/openai",
    "ollama": "http://127.0.0.1:11434/v1",
    "lmstudio": "http://127.0.0.1:1234/v1",
}
LOOPBACK = ("127.0.0.1", "localhost", "::1", "[::1]")
EN_COK_BAYT = 4 * 1024 * 1024
# cloud metadata services (AWS IPv6, Alibaba, GCP by name); 169.254.169.254 is caught as link-local
METADATA = {"fd00:ec2::254", "100.100.100.200", "metadata.google.internal", "metadata"}


def adres_kapisi(url: str) -> None:
    """Raise ValueError for an address no fetch of ours may reach (Tur 14 audit K1): link-local (169.254.0.0/16,
    fe80::/10, where the cloud metadata answers), the metadata services, multicast, unspecified. Every address the name
    resolves to counts. Loopback and private networks stay open: the person's own model often lives there.
    shortcut: the name is resolved here and again by urllib (a rebinding DNS could answer differently the second time),
    upgrade by connecting to the checked address when a fetch of ours runs on a shared server."""
    host = (urlparse(url).hostname or "").lower()
    if host in METADATA:
        raise ValueError("this address is a cloud metadata service")
    try:
        infos = socket.getaddrinfo(host, None)
    except (OSError, UnicodeError):
        return  # unresolvable: the request itself fails
    for info in infos:
        ip = ipaddress.ip_address(str(info[4][0]).split("%")[0])
        if ip.is_link_local or ip.is_multicast or ip.is_unspecified or str(ip) in METADATA:
            raise ValueError("this address is link-local or a metadata service")


class ModelHatasi(Exception):
    """The model address did not answer, or answered with an error (the text never carries the key)."""

    def __init__(self, kod: int, metin: str) -> None:
        super().__init__(metin)
        self.kod = kod


def kok(uc: str) -> str:
    """The server root of an OpenAI-compatible address (http://127.0.0.1:11434/v1 -> http://127.0.0.1:11434)."""
    u = uc.rstrip("/")
    return u[: -len("/v1")] if u.endswith("/v1") else u


@dataclass
class Istemci:
    uc: str
    anahtar: str = ""
    model: str = ""
    zaman_asimi: float = 60.0

    def __post_init__(self) -> None:
        u = urlparse(self.uc)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise ValueError("model address must be http(s)")
        # a keyless model on the person's own network (Ollama on another PC) is fine; a key never travels in clear
        if u.scheme == "http" and u.hostname not in LOOPBACK and self.anahtar:
            raise ValueError("plain http only to this computer: a key would travel unencrypted")
        self.uc = self.uc.rstrip("/")

    @property
    def yerel(self) -> bool:
        return (urlparse(self.uc).hostname or "") in LOOPBACK

    def _istek(self, url: str, govde: dict[str, Any] | None = None, zaman: float | None = None) -> dict[str, Any]:
        hdr = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.anahtar:
            hdr["Authorization"] = f"Bearer {self.anahtar}"
        veri = json.dumps(govde).encode() if govde is not None else None
        req = urllib.request.Request(url, data=veri, headers=hdr, method="POST" if veri else "GET")  # noqa: S310
        try:
            adres_kapisi(url)
            with urllib.request.urlopen(req, timeout=zaman or self.zaman_asimi) as r:  # noqa: S310 - http(s) checked
                out = json.loads(r.read(EN_COK_BAYT) or b"{}")
        except urllib.error.HTTPError as e:
            try:
                body = json.loads(e.read(65536) or b"{}")
            except ValueError:
                body = {}
            err = body.get("error") if isinstance(body, dict) else None
            text = str(err.get("message") if isinstance(err, dict) else err or e.code)[:200]
            raise ModelHatasi(e.code, self._sakla(text)) from None
        except (OSError, ValueError) as e:  # closed app, no network, not JSON
            raise ModelHatasi(0, self._sakla(type(e).__name__)) from None
        return out if isinstance(out, dict) else {}

    def _sakla(self, text: str) -> str:
        return text.replace(self.anahtar, "<anahtar>") if self.anahtar else text

    def modeller(self, zaman: float | None = None) -> list[str]:
        data = self._istek(self.uc + "/models", zaman=zaman).get("data") or []
        return [str(x.get("id"))[:80] for x in data if isinstance(x, dict) and x.get("id")][:200]

    def sohbet(self, mesajlar: list[dict[str, Any]], en_cok: int | None = None) -> dict[str, Any]:
        """en_cok: the answer ceiling; none given = the care table's default level (was a silent 512, finding 4)."""
        from rota_shared import ozen  # noqa: PLC0415

        tavan = en_cok or int(ozen.deger("cevap_tavani", ozen.VARSAYILAN))
        body = {"model": self.model, "max_tokens": tavan, "messages": mesajlar, "stream": False}
        out = self._istek(self.uc + "/chat/completions", body)
        u = out.get("usage") or {}
        ch = (out.get("choices") or [{}])[0] or {}
        msg = ch.get("message") or {}
        return {
            "metin": str(msg.get("content") or ""),
            "girdi": u.get("prompt_tokens", 0),
            "cikti": u.get("completion_tokens", 0),
            # the ceiling cut the answer: the caller says "unfinished", never passes a cut answer as whole (finding 4)
            "yarim": ch.get("finish_reason") in ("length", "max_tokens"),
        }

    def tur(self) -> str:
        """Which server answers: Ollama has /api/version, LM Studio /api/v0/models; else by host or 'uyumlu'."""
        host = urlparse(self.uc).hostname or ""
        if host.endswith("openrouter.ai"):
            return "openrouter"
        if not self.yerel:
            return "uyumlu"  # no probing of a cloud address beyond the model list
        bos = Istemci(kok(self.uc), zaman_asimi=2)
        # each app's own answer shape, so a server that says 200 to everything is not mistaken for one
        for yol, alan, ad in (("/api/version", "version", "ollama"), ("/api/v0/models", "data", "lmstudio")):
            try:
                if alan in bos._istek(bos.uc + yol):
                    return ad
            except ModelHatasi:
                continue
        return "uyumlu"

    def saglik(self, zaman: float = 4.0) -> dict[str, Any]:
        t0 = time.monotonic()
        try:
            modeller, kod, hata = self.modeller(zaman), 200, ""
        except ModelHatasi as e:
            modeller, kod, hata = [], e.kod, str(e)
        ms = int((time.monotonic() - t0) * 1000)
        ok = kod == 200
        return {
            "ok": ok,
            "kod": kod,
            "hata": hata or None,
            "ms": ms,
            "yerel": self.yerel,
            "tur": self.tur() if ok else None,
            "modeller": modeller[:40],
            "model_var": (not self.model) or self.model in modeller,
        }


def sunucudan(env: dict[str, str] | None = None) -> Istemci | None:
    """The server's model client from its settings (#446: the model name comes from settings, a key from the
    environment, never a file). None when no address is set: the caller then runs without a model."""
    e = os.environ if env is None else env
    uc = e.get("ROTA_MODEL_UC") or ADRESLER.get(e.get("ROTA_MODEL_SAGLAYICI", ""), "")
    if not uc:
        return None
    return Istemci(uc, e.get("ROTA_MODEL_ANAHTAR", ""), e.get("ROTA_MODEL_ADI", ""))
