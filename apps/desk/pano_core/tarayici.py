"""An isolated Chromium window the desk drives itself (deliverable_check, d3): open, click, type, screenshot.

Standard library only (the desk ships no third-party package): the browser yapim.tarayici() finds (ROTA_BROWSER,
Chrome, Edge, Chromium) is started with a throwaway profile and spoken to over the DevTools protocol on loopback.
Method from ohmygame's game_use (Apache-2.0, docs/runtime.md "game_use"): a private window per check, real input
events rather than DOM shortcuts, console and failed requests collected, screenshots scaled to CSS pixels, a hard
timeout per call, at most a few sessions, and a watch mode in which the person sees the very window that receives
the input (here: the window is simply not headless). The code is ours; see THIRD-PARTY-NOTICES.
"""

from __future__ import annotations

import base64
import json
import os
import secrets
import shutil
import socket
import struct
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any

from rota_shared import ortam

CAGRI_SURESI = 30.0  # one protocol call (ohmygame: 30 s per call)
ACILIS_SURESI = 20.0
EN_COK_OTURUM = 4  # hidden windows alive at once; a missed close cannot pile them up
_ACIK: list[Tarayici] = []


class TarayiciHatasi(Exception):
    pass


class _Ws:
    """The smallest WebSocket client the DevTools protocol needs: text frames, client masking, ping/pong, close."""

    def __init__(self, url: str, zaman: float) -> None:
        assert url.startswith("ws://127.0.0.1:") or url.startswith("ws://localhost:"), url  # loopback only
        hostport, _, yol = url[5:].partition("/")
        host, _, port = hostport.partition(":")
        self.s = socket.create_connection((host, int(port)), timeout=zaman)
        anahtar = base64.b64encode(secrets.token_bytes(16)).decode()
        self.s.sendall(
            (f"GET /{yol} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
             f"Sec-WebSocket-Key: {anahtar}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode()
        )  # fmt: skip
        bas = b""
        while b"\r\n\r\n" not in bas:
            parca = self.s.recv(4096)
            if not parca:
                raise TarayiciHatasi("websocket handshake closed")
            bas += parca
        if b" 101 " not in bas.split(b"\r\n", 1)[0]:
            raise TarayiciHatasi("websocket handshake refused")
        self.artik = bas.split(b"\r\n\r\n", 1)[1]

    def _oku(self, n: int) -> bytes:
        while len(self.artik) < n:
            parca = self.s.recv(max(65536, n - len(self.artik)))
            if not parca:
                raise TarayiciHatasi("browser closed the connection")
            self.artik += parca
        out, self.artik = self.artik[:n], self.artik[n:]
        return out

    def _gonder(self, opcode: int, veri: bytes) -> None:
        n = len(veri)
        bas = bytes([0x80 | opcode])
        if n < 126:
            bas += bytes([0x80 | n])
        elif n < 65536:
            bas += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            bas += bytes([0x80 | 127]) + struct.pack(">Q", n)
        maske = secrets.token_bytes(4)
        self.s.sendall(bas + maske + bytes(b ^ maske[i % 4] for i, b in enumerate(veri)))

    def gonder(self, metin: str) -> None:
        self._gonder(0x1, metin.encode("utf-8"))

    def al(self, zaman: float) -> str:
        self.s.settimeout(zaman)
        parcalar = b""
        while True:
            b1, b2 = self._oku(2)
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._oku(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._oku(8))[0]
            veri = self._oku(n)
            op = b1 & 0x0F
            if op == 0x9:
                self._gonder(0xA, veri)
                continue
            if op == 0x8:
                raise TarayiciHatasi("browser closed the connection")
            if op in (0x0, 0x1, 0x2):
                parcalar += veri
                if b1 & 0x80:
                    return parcalar.decode("utf-8", "replace")

    def kapat(self) -> None:
        try:
            self._gonder(0x8, b"")
        except OSError:
            pass
        self.s.close()


class Tarayici:
    """One check's browser. Use as a context manager; izle=True shows the window to the person (watch mode)."""

    def __init__(self, exe: str, izle: bool = False, genislik: int = 1440, yukseklik: int = 900) -> None:
        self.exe, self.izle, self.boyut = exe, izle, (genislik, yukseklik)
        self.olaylar: list[dict[str, Any]] = []
        self.no = 0
        self.proc: subprocess.Popen[bytes] | None = None
        self.profil = ""
        self.ws: _Ws | None = None

    def __enter__(self) -> Tarayici:
        while len(_ACIK) >= EN_COK_OTURUM:
            _ACIK.pop(0).kapat()
        self.profil = tempfile.mkdtemp(prefix="rota-dene-")  # a throwaway profile: never the person's own data
        w, h = self.boyut
        argv = [self.exe, f"--user-data-dir={self.profil}", "--remote-debugging-port=0", "--no-first-run",
                "--no-default-browser-check", "--disable-extensions", "--disable-sync", "--mute-audio",
                "--disable-background-networking", "--disable-component-update",
                f"--window-size={w},{h}", "about:blank"]  # fmt: skip
        if not self.izle:
            argv[1:1] = ["--headless=new", "--disable-gpu", "--hide-scrollbars"]
        self.proc = subprocess.Popen(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ortam.temiz())  # noqa: S603
        _ACIK.append(self)
        try:
            self._baglan()
        except Exception:
            self.kapat()
            raise
        return self

    def __exit__(self, *_: object) -> None:
        self.kapat()

    def _baglan(self) -> None:
        dosya = Path(self.profil) / "DevToolsActivePort"
        son = time.monotonic() + ACILIS_SURESI
        icerik = ""
        while not icerik:
            try:
                icerik = dosya.read_text(encoding="utf-8", errors="replace").strip()
            except OSError:  # missing yet, or Windows: the browser still holds it open while writing
                icerik = ""
            if not icerik and (time.monotonic() > son or (self.proc and self.proc.poll() is not None)):
                raise TarayiciHatasi("the browser did not start")
            if not icerik:
                time.sleep(0.05)
        port = int(icerik.split()[0])
        url = ""
        while not url:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as r:  # noqa: S310
                    url = next((t["webSocketDebuggerUrl"] for t in json.load(r) if t.get("type") == "page"), "")
            except OSError:
                pass
            if not url and time.monotonic() > son:
                raise TarayiciHatasi("no page in the browser")
            time.sleep(0.05)
        self.ws = _Ws(url, ACILIS_SURESI)
        for alan in ("Page", "Runtime", "Log", "Network"):
            self.cagir(alan + ".enable")
        try:  # downloads are blocked (ohmygame: popups and downloads blocked); an old browser lacks the call
            self.cagir("Browser.setDownloadBehavior", {"behavior": "deny"})
        except TarayiciHatasi:
            pass

    def kapat(self) -> None:
        if self in _ACIK:
            _ACIK.remove(self)
        if self.ws is not None:
            self.ws.kapat()
            self.ws = None
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        if self.profil:
            shutil.rmtree(self.profil, ignore_errors=True)  # our own temp profile, not a person's file
            self.profil = ""

    # ------------------------------------------------------------------ protocol
    def cagir(self, method: str, params: dict[str, Any] | None = None, zaman: float = CAGRI_SURESI) -> dict[str, Any]:
        if self.ws is None:
            raise TarayiciHatasi("closed")
        self.no += 1
        no = self.no
        self.ws.gonder(json.dumps({"id": no, "method": method, "params": params or {}}))
        son = time.monotonic() + zaman
        while True:
            kalan = son - time.monotonic()
            if kalan <= 0:
                raise TarayiciHatasi(f"{method}: timed out")
            try:
                m = json.loads(self.ws.al(kalan))
            except TimeoutError:
                raise TarayiciHatasi(f"{method}: timed out") from None
            if m.get("id") == no:
                if "error" in m:
                    raise TarayiciHatasi(f"{method}: {m['error'].get('message')}")
                return dict(m.get("result") or {})
            if "method" in m:
                self.olaylar.append(m)

    def bekle_olay(self, ad: str, zaman: float, sonra: int = 0) -> dict[str, Any] | None:
        """The first event named ad at index >= sonra; reads more until the time is up."""
        son = time.monotonic() + zaman
        while True:
            for e in self.olaylar[sonra:]:
                if e.get("method") == ad:
                    return e
            kalan = son - time.monotonic()
            if kalan <= 0 or self.ws is None:
                return None
            try:
                m = json.loads(self.ws.al(kalan))
            except (TimeoutError, TarayiciHatasi):
                return None
            if "method" in m:
                self.olaylar.append(m)

    def bosalt(self, sure: float) -> None:
        """Read events for a short while (late console errors, lazy requests)."""
        self.bekle_olay("__none__", sure)

    # ------------------------------------------------------------------ actions
    def boyut_ver(self, w: int, h: int, mobil: bool = False) -> None:
        self.cagir("Emulation.setDeviceMetricsOverride",
                   {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobil})  # fmt: skip
        self.cagir("Emulation.setTouchEmulationEnabled", {"enabled": mobil})

    def git(self, url: str, zaman: float = 20.0) -> bool:
        i = len(self.olaylar)
        r = self.cagir("Page.navigate", {"url": url})
        if r.get("errorText"):
            raise TarayiciHatasi(str(r["errorText"]))
        ok = self.bekle_olay("Page.loadEventFired", zaman, i) is not None
        self.bosalt(0.4)
        return ok

    def calistir(self, ifade: str, konsol: bool = False) -> Any:
        r = self.cagir("Runtime.evaluate", {"expression": ifade, "returnByValue": True, "awaitPromise": True,
                                            "includeCommandLineAPI": konsol})  # fmt: skip
        if r.get("exceptionDetails"):
            d = r["exceptionDetails"]
            raise TarayiciHatasi(str((d.get("exception") or {}).get("description") or d.get("text") or "error"))
        return (r.get("result") or {}).get("value")

    def ekran(self, yol: Path) -> Path:
        r = self.cagir("Page.captureScreenshot", {"format": "png"})
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(base64.b64decode(r["data"]))
        return yol

    def tikla(self, x: float, y: float) -> None:
        for tur in ("mouseMoved", "mousePressed", "mouseReleased"):
            self.cagir("Input.dispatchMouseEvent", {"type": tur, "x": x, "y": y, "button": "left", "clickCount": 1})

    def yaz(self, metin: str) -> None:
        self.cagir("Input.insertText", {"text": metin})

    def tus(self, ad: str) -> None:
        kod = {"Enter": 13, "Tab": 9, "Escape": 27, "Backspace": 8, "ArrowLeft": 37, "ArrowUp": 38,
               "ArrowRight": 39, "ArrowDown": 40, " ": 32}.get(ad, 0)  # fmt: skip
        metin = {"Enter": "\r", " ": " "}.get(ad, "")
        for tur in ("keyDown", "keyUp"):
            p: dict[str, Any] = {"type": tur, "key": ad, "windowsVirtualKeyCode": kod}
            if tur == "keyDown" and metin:
                p["text"] = metin
            self.cagir("Input.dispatchKeyEvent", p)

    # ------------------------------------------------------------------ what happened
    def hatalar(self) -> list[dict[str, str]]:
        """Console errors, uncaught exceptions and failed requests seen so far (bounded)."""
        out: list[dict[str, str]] = []
        istek: dict[str, str] = {}
        for e in self.olaylar:
            m, p = e.get("method"), e.get("params") or {}
            if m == "Network.requestWillBeSent":
                istek[p.get("requestId", "")] = str((p.get("request") or {}).get("url", ""))
            elif m == "Runtime.exceptionThrown":
                d = p.get("exceptionDetails") or {}
                out.append({"tur": "istisna", "metin": str((d.get("exception") or {}).get("description")
                                                          or d.get("text") or "")[:300]})  # fmt: skip
            elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
                metin = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args") or [])
                out.append({"tur": "konsol", "metin": metin[:300]})
            elif m == "Log.entryAdded" and (p.get("entry") or {}).get("level") == "error":
                out.append({"tur": "konsol", "metin": str(p["entry"].get("text", ""))[:300]})
            elif m == "Network.loadingFailed" and not p.get("canceled"):
                url = istek.get(p.get("requestId", ""), "")
                out.append({"tur": "istek", "metin": f"{p.get('errorText', '')} {url}"[:300]})
        tekil = list({(h["tur"], h["metin"]): h for h in out}.values())
        return tekil[:40]


def bul() -> str | None:
    from pano_core import yapim  # noqa: PLC0415 - one browser finder for the PDF and the check

    exe = yapim.tarayici()
    return exe if exe and os.path.isfile(exe) else None
