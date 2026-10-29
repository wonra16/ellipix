"""The in-app agent driver (d1, d7, d10; REPO-INCELEME a1): the person's own Claude Code, Codex or OpenCode runs
inside Ellipix, in their work folder, with our MCP tools on the same session, and the desk shows its chat, tool calls
and approval cards live. The executor gate (pano_core.dispatch) starts every session, CLI or API; a CLI is only
offered on a local install (it starts programs on this computer). The rule reading behind the choices is
_ara/yapim-27eki/d1-KURAL-OKUMA.md.

- Discovery (``bul``): the CLI on PATH, a Windows npm shim resolved to its own program (a .cmd never runs: no shell),
  ``--version`` parsed, and our "verified version" (a real acceptance run, not a minimum; d10) beside it.
- Environment (``ortam``): built from an allowlist. An API key or a sign-in token in the desk's own environment never
  reaches the CLI; the key the person chose is added by name (``kimlik``), the CLI's own sign-in it reads itself.
- Claude Code: ``claude -p`` with stream-json in and out and the Agent SDK's control messages on the same pipe
  (``initialize``, ``can_use_tool``, ``interrupt``); every tool that needs permission asks ``karar`` (the desk's
  connection gate, baglantilar.kapi), which may wait for the person's yes on an approval card.
- Codex (``codex exec --json``) and OpenCode (``opencode run --format json``) cannot ask mid-run: their sandbox or
  permission profile is set from the connection's levels before the start, and the screen says so.
- Every session keeps a numbered event list the screen polls (``olaylar(sonra=n)``); ``durdur`` interrupts, then
  ends the process tree.

Method adapted from ohmygame (Apache-2.0, https://github.com/WhiteTowerAI/ohmygame, src/daemon/agent-runtimes/
claude-code.ts and environment.ts): the control-request flow, the quota windows of ``rate_limit_event`` and the
environment allowlist. Written again here in Python; no file copied.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from rota_shared import ortam as ortam_kurali  # d9 rule; ortam() below is the CLI's own list

# d10: the version a real acceptance run passed on (not a minimum; an older or newer CLI still runs, the screen says
# "not verified"). Add a row only after a live run: `uv run python apps/desk/pano_core/ajan_surucu.py --canli <cli>`.
DOGRULANMIS = {"claude_code": "2.1.292"}
CLILER: dict[str, dict[str, Any]] = {
    "claude_code": {
        "ikili": "claude",
        "ad": "Claude Code",
        "npm": "@anthropic-ai/claude-code",
        "ortam": ("CLAUDE_CONFIG_DIR",),
    },
    "codex": {"ikili": "codex", "ad": "Codex", "npm": "@openai/codex", "ortam": ("CODEX_HOME",)},
    "opencode": {
        "ikili": "opencode",
        "ad": "OpenCode",
        "npm": "opencode-ai",
        # OPENCODE_DISABLE_CLAUDE_CODE: opencode otherwise reads ~/.claude/CLAUDE.md and skills (clean-run test)
        "ortam": ("OPENCODE_CONFIG_DIR", "OPENCODE_CONFIG", "OPENCODE_DISABLE_CLAUDE_CODE"),
    },
}
# What a CLI may inherit (ohmygame environment.ts SHARED): paths, locale, temp, proxies, certificates, Windows'
# profile variables. No *_API_KEY, no *_TOKEN: a key the person did not pick for this session never moves it to
# metered billing, and a sign-in token is never read or passed by us (d1-KURAL-OKUMA section 2.4).
ORTAK = frozenset(
    "PATH PATHEXT HOME USER LOGNAME SHELL TERM TMPDIR TEMP TMP LANG LANGUAGE LC_ALL LC_CTYPE TZ XDG_CONFIG_HOME "
    "XDG_DATA_HOME XDG_STATE_HOME XDG_CACHE_HOME XDG_RUNTIME_DIR HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY "
    "NODE_EXTRA_CA_CERTS SSL_CERT_FILE SSL_CERT_DIR SYSTEMROOT SYSTEMDRIVE WINDIR COMSPEC USERPROFILE APPDATA "
    "LOCALAPPDATA PROGRAMDATA PROGRAMFILES PROGRAMFILES(X86) PROGRAMW6432 COMMONPROGRAMFILES HOMEDRIVE HOMEPATH "
    "USERNAME USERDOMAIN COMPUTERNAME NUMBER_OF_PROCESSORS PROCESSOR_ARCHITECTURE OS".split()
)
# the keys a session may get, and only from the person's choice (kimlik): never from the desk's own environment
KIMLIK_ADLARI = frozenset({"ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "CODEX_API_KEY"})
SURUM = re.compile(r"(\d+)\.(\d+)\.(\d+)")
# Claude Code's own tools that read and change nothing (they still pass the gate as "read")
OKUR = frozenset({"Read", "Glob", "Grep", "LS", "NotebookRead", "TodoWrite", "WebSearch", "Task", "Agent", "Skill"})
BIZIM_MCP = "mcp__rota__"  # our tools: the desk's MCP server gates each call itself (baglantilar.kapi)
OLAY_TAVAN = 4000  # events kept per session (the screen pages by number)
NO_WINDOW = 0x0800_0000 if sys.platform == "win32" else 0  # no console window (as the data folder module does)
WIN = sys.platform == "win32"

Karar = Callable[[str, dict[str, Any], Callable[[], bool]], tuple[bool, str]]  # (tool, input, stopped) -> (ok, why)


# ---------------------------------------------------------------- discovery (d10)
def surum_cozumle(metin: str) -> tuple[int, int, int] | None:
    m = SURUM.search(metin or "")
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def _shim_coz(yol: str, tanim: dict[str, Any]) -> list[str] | None:
    """A Windows npm shim (.cmd/.bat/.ps1) is never run (it would need a shell): its package's own program is.
    Claude Code's npm package is a node script (cli.js); OpenCode and Codex ship a native .exe in the package."""
    if not re.search(r"\.(cmd|bat|ps1)$", yol, re.I):
        return [yol]
    paket = Path(yol).parent / "node_modules" / tanim["npm"]
    js = paket / "cli.js"
    if js.is_file():
        node = shutil.which("node")
        return [node, str(js)] if node else None
    exe = next(iter(sorted(paket.rglob(tanim["ikili"] + ".exe"))), None) if paket.is_dir() else None
    return [str(exe)] if exe else None


def _which(name: str) -> str | None:
    """PATH lookup; ROTA_CLI_PATH replaces the search path (tests point it at an empty folder: a desk under test never
    runs the machine's real agent apps: a cold `opencode --version` took seconds and timed requests out under load)."""
    return shutil.which(name, path=os.environ.get("ROTA_CLI_PATH") or None)


def bul(cli: str, which: Callable[[str], str | None] = _which, run: Any = subprocess.run) -> dict[str, Any]:
    """{cli, ad, bulundu, komut, surum, dogrulanmis, dogrulanmis_surum, neden}; never raises."""
    tanim = CLILER[cli]
    out: dict[str, Any] = {
        "cli": cli,
        "ad": tanim["ad"],
        "bulundu": False,
        "komut": [],
        "surum": "",
        "dogrulanmis": False,
        "dogrulanmis_surum": DOGRULANMIS.get(cli, ""),
        "neden": "yok",
    }
    yol = which(tanim["ikili"])
    if not yol:
        return out
    komut = _shim_coz(yol, tanim)
    if not komut:
        return {**out, "neden": "shim"}
    try:
        r = run(
            [*komut, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            creationflags=NO_WINDOW,
            check=False,
            env=ortam(cli, {}),
        )
        sv = surum_cozumle((r.stdout or "") + (r.stderr or ""))
    except (OSError, subprocess.SubprocessError):
        sv = None
    if sv is None:
        return {**out, "komut": komut, "neden": "surum"}
    s = ".".join(map(str, sv))
    return {**out, "bulundu": True, "komut": komut, "surum": s, "dogrulanmis": s == DOGRULANMIS.get(cli), "neden": ""}


def ortam(cli: str, kimlik: dict[str, str], kaynak: dict[str, str] | None = None) -> dict[str, str]:
    """The CLI's environment from the allowlist, plus only the credential names the person's choice gave."""
    src = os.environ if kaynak is None else kaynak
    izin = ORTAK | set(CLILER[cli]["ortam"])
    env = {k: v for k, v in src.items() if k.upper() in izin}
    if cli == "claude_code":
        # a background task would report after the turn's result, with no turn to receive it (ohmygame)
        env.update(CLAUDE_CODE_DISABLE_BACKGROUND_TASKS="1", CLAUDE_CODE_DISABLE_CRON="1")
    for k, v in kimlik.items():
        if k not in KIMLIK_ADLARI:
            raise ValueError(f"kimlik: {k} is not a credential name a session may get")
        env[k] = v
    return env


# ---------------------------------------------------------------- quota windows (d7)
PENCERE_DK = {"five_hour": 300, "seven_day": 7 * 24 * 60}


def claude_kota(info: Any) -> list[dict[str, Any]]:
    """Claude Code's subscription windows from a ``rate_limit_event`` (ohmygame claudeLimits): every tracked window
    when it reports them, else the one now limiting. Utilization is a fraction and may pass 1."""
    info = info if isinstance(info, dict) else {}

    def one(ad: str, u: Any, reset: Any) -> list[dict[str, Any]]:
        if not isinstance(u, (int, float)) or ad not in PENCERE_DK:
            return []
        return [
            {
                "id": ad,
                "yuzde": round(max(0.0, min(100.0, float(u) * 100)), 1),
                "dk": PENCERE_DK[ad],
                **({"sifirlanir": reset} if isinstance(reset, (int, float)) else {}),
            }
        ]

    w = info.get("unifiedWindows") if isinstance(info.get("unifiedWindows"), dict) else {}
    tracked = [
        x for ad in PENCERE_DK for x in one(ad, (w.get(ad) or {}).get("utilization"), (w.get(ad) or {}).get("resetsAt"))
    ]
    return tracked or one(str(info.get("rateLimitType")), info.get("utilization"), info.get("resetsAt"))


# ---------------------------------------------------------------- one session
class Oturum:
    """One CLI process (or one API call, see ``kendi``): numbered events, a state, stop."""

    def __init__(self, cli: str, kart: str = "", taki: str = "") -> None:
        self.id = "ots_" + secrets.token_hex(5)
        self.cli, self.kart, self.taki = cli, kart, taki
        self.durum = "basliyor"  # basliyor | calisiyor | onay_bekliyor | hazir | bitti | durdu | hata
        self.olaylar: list[dict[str, Any]] = []
        self.ilk = 0  # number of the first kept event (older ones dropped past OLAY_TAVAN)
        self.kota: list[dict[str, Any]] = []
        self.sonuc: dict[str, Any] | None = None
        self.bitince: list[Callable[[Oturum], None]] = []  # when the process ends
        self.bitince_tur: list[Callable[[Oturum], None]] = []  # when a Claude Code turn ends (card delivery)
        self._kilit = threading.Lock()
        self._proc: subprocess.Popen[str] | None = None
        self._durdu = threading.Event()
        self._bitti = threading.Event()
        self._istek = 0
        self._delta = False  # text came as partial deltas for the current message
        self.karar: Karar = lambda arac, girdi, dur: (False, "no gate")

    # -- events
    def ekle(self, tur: str, **k: Any) -> None:
        with self._kilit:
            if tur == "metin" and self.olaylar and self.olaylar[-1]["tur"] == "metin" and self.olaylar[-1].get("acik"):
                self.olaylar[-1]["metin"] += k.get("metin", "")
                return
            self.olaylar.append({"n": self.ilk + len(self.olaylar), "tur": tur, "t": time.time(), **k})
            if len(self.olaylar) > OLAY_TAVAN:
                del self.olaylar[:500]
                self.ilk += 500

    def metni_kapat(self) -> None:
        with self._kilit:
            if self.olaylar and self.olaylar[-1]["tur"] == "metin":
                self.olaylar[-1].pop("acik", None)

    def gorunum(self, sonra: int = 0) -> dict[str, Any]:
        with self._kilit:
            ev = [dict(e) for e in self.olaylar if e["n"] >= sonra or e.get("acik")]
            return {
                "oturum": self.id,
                "cli": self.cli,
                "kart": self.kart,
                "taki": self.taki,
                "durum": self.durum,
                "olaylar": ev,
                "sonraki": self.ilk + len(self.olaylar),
                "kota": list(self.kota),
                "sonuc": self.sonuc,
            }

    def bekle(self, sure: float) -> bool:
        return self._bitti.wait(sure)

    def _bitir(self, durum: str, sonuc: dict[str, Any] | None = None) -> None:
        if self._bitti.is_set():
            return
        self.metni_kapat()
        self.durum = "durdu" if self._durdu.is_set() else durum  # the person stopped it: an error after is the stop
        if sonuc is not None:
            self.sonuc = sonuc
        self._bitti.set()
        for f in self.bitince:
            try:
                f(self)
            except Exception as e:  # noqa: BLE001 - a finishing step never hides the session's own end
                self.ekle("hata", metin=f"{type(e).__name__}: {e}"[:300])

    # -- process
    def baslat(
        self,
        argv: list[str],
        cwd: str,
        env: dict[str, str],
        girdi: list[dict[str, Any]] | None = None,
        okuyucu: Callable[[dict[str, Any]], None] | None = None,
    ) -> None:
        self._proc = subprocess.Popen(  # noqa: S603 - a resolved program path, fixed argv, no shell
            argv,
            cwd=cwd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            creationflags=NO_WINDOW,
            **({} if WIN else {"start_new_session": True}),
        )
        self.durum = "calisiyor"
        isle = okuyucu or self._claude
        self._hata_satir: list[str] = []
        threading.Thread(target=self._oku, args=(isle,), daemon=True).start()
        threading.Thread(target=self._stderr, daemon=True).start()
        for m in girdi or []:
            self.yaz(m)
        if okuyucu is not None and self._proc.stdin:  # codex / opencode take the prompt in argv: no more input
            self._proc.stdin.close()

    def yaz(self, m: dict[str, Any]) -> None:
        p = self._proc
        if p and p.stdin and not p.stdin.closed and p.poll() is None:
            try:
                p.stdin.write(json.dumps(m, ensure_ascii=False) + "\n")
                p.stdin.flush()
            except (OSError, ValueError):
                pass

    def _stderr(self) -> None:
        p = self._proc
        for line in p.stderr if p and p.stderr else []:
            self._hata_satir = (self._hata_satir + [line.rstrip()])[-20:]

    def _oku(self, isle: Callable[[dict[str, Any]], None]) -> None:
        p = self._proc
        assert p and p.stdout
        for line in p.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if isinstance(msg, dict):
                try:
                    isle(msg)
                except Exception as e:  # noqa: BLE001 - one odd line never stops the stream
                    self.ekle("hata", metin=f"{type(e).__name__}: {e}"[:300])
        p.wait()
        if not self._bitti.is_set():
            ok = p.returncode == 0 and self.sonuc is not None and not self.sonuc.get("hata")
            if not ok and self.sonuc is None and not self._durdu.is_set():
                self.ekle("hata", metin=("\n".join(self._hata_satir[-5:]) or f"exit {p.returncode}")[:600])
            self._bitir("bitti" if ok or (self.sonuc is not None and not self.sonuc.get("hata")) else "hata")

    def gonder(self, metin: str) -> None:
        """A follow-up message in the same Claude Code session (its context stays)."""
        # shortcut: Codex and OpenCode take one prompt per run (no follow-up here), when `codex app-server` is wired
        if self.cli != "claude_code" or self.durum != "hazir":
            raise RuntimeError("not_ready")
        self.durum = "calisiyor"
        self.sonuc = None
        self.ekle("kisi", metin=metin)
        self.yaz(
            {
                "type": "user",
                "message": {"role": "user", "content": metin},
                "parent_tool_use_id": None,
                "session_id": "default",
            }
        )

    def durdur(self) -> None:
        """Interrupt the turn (Claude Code's own interrupt), then end the process tree if it does not stop."""
        self._durdu.set()
        p = self._proc
        if p is None or p.poll() is not None:
            self._bitir("durdu")
            return
        if self.cli == "claude_code":
            self._kontrol({"subtype": "interrupt"})
        threading.Thread(target=self._oldur, daemon=True).start()

    def _oldur(self) -> None:
        p = self._proc
        if p is None:
            return
        if self.cli == "claude_code":
            try:
                p.wait(3)  # the interrupt ends the turn; then the closed input ends the process
            except subprocess.TimeoutExpired:
                pass
            if p.stdin and not p.stdin.closed:
                try:
                    p.stdin.close()
                except OSError:
                    pass
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            if WIN:  # the whole tree: a running shell command of the agent stops too
                subprocess.run(  # noqa: S603, S607 - fixed argv, system tool
                    ["taskkill", "/PID", str(p.pid), "/T", "/F"],  # noqa: S607
                    capture_output=True,
                    check=False,
                    creationflags=NO_WINDOW,
                    env=ortam_kurali.temiz(),  # d9: the child gets no key of the desk
                )
            else:
                try:
                    os.killpg(p.pid, 15)
                except OSError:
                    p.kill()
        self._bitir("durdu")

    # -- Claude Code stream-json + control protocol
    def _kontrol(self, istek: dict[str, Any]) -> None:
        self._istek += 1
        self.yaz({"type": "control_request", "request_id": f"rota_{self._istek}", "request": istek})

    def claude_ilk(self, istem: str) -> list[dict[str, Any]]:
        return [
            {"type": "control_request", "request_id": "rota_0", "request": {"subtype": "initialize", "hooks": None}},
            {
                "type": "user",
                "message": {"role": "user", "content": istem},
                "parent_tool_use_id": None,
                "session_id": "default",
            },
        ]

    def _claude(self, msg: dict[str, Any]) -> None:
        t = msg.get("type")
        if t == "control_request":
            threading.Thread(target=self._izin, args=(msg,), daemon=True).start()
            return
        if t == "system" and msg.get("subtype") == "init":
            mcp = [{"ad": s.get("name"), "durum": s.get("status")} for s in msg.get("mcp_servers") or []]
            self.ekle(
                "basla", model=str(msg.get("model") or ""), mcp=mcp, surum=str(msg.get("claude_code_version") or "")
            )
            return
        if t == "stream_event":
            ev = msg.get("event") or {}
            if ev.get("type") == "message_start":
                self._delta = False
            d = ev.get("delta") or {}
            if (
                ev.get("type") == "content_block_delta"
                and d.get("type") == "text_delta"
                and not msg.get("parent_tool_use_id")
            ):
                self._delta = True
                self.ekle("metin", metin=str(d.get("text") or ""), acik=True)
            return
        if t == "assistant":
            for b in (msg.get("message") or {}).get("content") or []:
                if b.get("type") == "text" and not self._delta and not msg.get("parent_tool_use_id"):
                    self.ekle("metin", metin=str(b.get("text") or ""), acik=True)
                elif b.get("type") == "tool_use":
                    self.metni_kapat()
                    self.ekle("arac", id=b.get("id"), ad=str(b.get("name") or ""), ozet=girdi_ozeti(b.get("input")))
            if not msg.get("parent_tool_use_id"):
                self._delta = False  # the deltas came before this whole message; the next message starts clean
            return
        if t == "user":
            for b in (msg.get("message") or {}).get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    self.ekle(
                        "arac_sonuc",
                        id=b.get("tool_use_id"),
                        hata=bool(b.get("is_error")),
                        ozet=sonuc_ozeti(b.get("content")),
                    )
            return
        if t == "rate_limit_event":
            yeni = claude_kota(msg.get("rate_limit_info"))
            ids = {k["id"] for k in yeni}
            self.kota = sorted([k for k in self.kota if k["id"] not in ids] + yeni, key=lambda k: k["dk"])
            self.ekle("kota", kota=self.kota)
            return
        if t == "result":
            self.metni_kapat()
            hata = bool(msg.get("is_error")) or msg.get("subtype") not in (None, "success")
            self.sonuc = {
                "metin": str(msg.get("result") or ""),
                "hata": hata,
                "usd": msg.get("total_cost_usd"),
                "sure_ms": msg.get("duration_ms"),
                "oturum_id": msg.get("session_id"),
            }
            self.ekle("sonuc", **self.sonuc)
            self.durum = "hazir"
            for f in self.bitince_tur:
                f(self)

    def _izin(self, msg: dict[str, Any]) -> None:
        rid, req = msg.get("request_id"), msg.get("request") or {}
        if req.get("subtype") != "can_use_tool":
            self.yaz(
                {"type": "control_response", "response": {"subtype": "success", "request_id": rid, "response": {}}}
            )
            return
        arac, girdi = str(req.get("tool_name") or ""), req.get("input") if isinstance(req.get("input"), dict) else {}
        onceki = self.durum
        self.durum = "onay_bekliyor"
        try:
            ok, neden = (False, "stopped") if self._durdu.is_set() else self.karar(arac, girdi, self._durdu.is_set)
        except Exception as e:  # noqa: BLE001 - a gate error is a no, never a silent yes
            ok, neden = False, f"gate error: {type(e).__name__}"
        if self.durum == "onay_bekliyor":
            self.durum = onceki if onceki != "onay_bekliyor" else "calisiyor"
        cevap = {"behavior": "allow", "updatedInput": girdi} if ok else {"behavior": "deny", "message": neden[:300]}
        self.yaz({"type": "control_response", "response": {"subtype": "success", "request_id": rid, "response": cevap}})


def girdi_ozeti(g: Any) -> str:
    """The one readable line of a tool call: its command, path or query (never the whole file text)."""
    if not isinstance(g, dict):
        return ""
    for k in ("command", "file_path", "path", "pattern", "url", "query", "description", "prompt"):
        if isinstance(g.get(k), str) and g[k].strip():
            return g[k].strip()[:300]
    return json.dumps(g, ensure_ascii=False)[:300]


def sonuc_ozeti(c: Any) -> str:
    if isinstance(c, list):
        c = " ".join(str(x.get("text") or "") for x in c if isinstance(x, dict))
    return str(c or "").strip()[:400]


# ---------------------------------------------------------------- Codex / OpenCode JSON lines
def codex_okuyucu(o: Oturum) -> Callable[[dict[str, Any]], None]:
    # shortcut: `codex exec --json` reports no plan usage share, so Codex has no quota bar; when app-server is wired
    def isle(m: dict[str, Any]) -> None:
        t, item = str(m.get("type") or ""), m.get("item") or {}
        it = item.get("type") or item.get("item_type")
        if t == "thread.started":
            o.ekle("basla", model="", mcp=[], surum="")
        elif t == "item.completed" and it in ("agent_message", "assistant_message"):
            o.ekle("metin", metin=str(item.get("text") or ""))
        elif t == "item.started" and it in ("command_execution", "mcp_tool_call", "file_change", "web_search"):
            o.ekle(
                "arac",
                id=item.get("id"),
                ad=str(item.get("tool") or it),
                ozet=girdi_ozeti(item) or str(item.get("command") or ""),
            )
        elif t == "item.completed" and it in ("command_execution", "mcp_tool_call", "file_change", "web_search"):
            o.ekle(
                "arac_sonuc",
                id=item.get("id"),
                hata=item.get("status") == "failed",
                ozet=sonuc_ozeti(item.get("aggregated_output") or item.get("changes") or item.get("result")),
            )
        elif t == "turn.completed":
            son = next((e["metin"] for e in reversed(o.olaylar) if e["tur"] == "metin"), "")
            o.sonuc = {"metin": son, "hata": False, "kullanim": m.get("usage")}
            o.ekle("sonuc", **o.sonuc)
        elif t in ("turn.failed", "error"):
            o.sonuc = {"metin": str((m.get("error") or {}).get("message") or m.get("message") or t)[:600], "hata": True}
            o.ekle("hata", metin=o.sonuc["metin"])

    return isle


def opencode_okuyucu(o: Oturum) -> Callable[[dict[str, Any]], None]:
    # shortcut: event shapes from the OpenCode docs, not yet checked against a live run; at the first live run
    def isle(m: dict[str, Any]) -> None:
        t, part = str(m.get("type") or ""), m.get("part") or {}
        if t == "text":
            o.ekle("metin", metin=str(part.get("text") or m.get("text") or ""))
        elif t == "tool_use":
            st = part.get("state") or {}
            o.ekle(
                "arac",
                id=part.get("callID") or part.get("id"),
                ad=str(part.get("tool") or ""),
                ozet=girdi_ozeti(st.get("input")),
            )
            if st.get("status") in ("completed", "error"):
                o.ekle(
                    "arac_sonuc",
                    id=part.get("callID") or part.get("id"),
                    hata=st.get("status") == "error",
                    ozet=sonuc_ozeti(st.get("output") or st.get("error")),
                )
        elif t == "step_finish" or t == "session.idle":
            son = next((e["metin"] for e in reversed(o.olaylar) if e["tur"] == "metin"), "")
            o.sonuc = {"metin": son, "hata": False}
        elif t == "error":
            o.sonuc = {
                "metin": str((m.get("error") or {}).get("data", {}).get("message") or m.get("error") or t)[:600],
                "hata": True,
            }
            o.ekle("hata", metin=o.sonuc["metin"])

    return isle


# ---------------------------------------------------------------- argv per CLI
def mcp_girdisi(ph: Path, bag: str, script: Path, node: str) -> dict[str, Any]:
    """Our MCP server for this session: the launcher of the person's own connection (packages/connect), the same
    entry `Bagla` writes (no key, no port in it): its permission levels and approval cards apply to every call."""
    bn = ph / "bin"
    nd = bn / ("node.exe" if WIN else "node")
    sc = bn / "ellipix.mjs"
    return {
        "command": str(nd if nd.is_file() else node),
        "args": [str(sc if sc.is_file() else script), "mcp", "--local", "--baglanti", bag, "--home", str(ph)],
    }


def argv(
    cli: str, komut: list[str], istem: str, mcp: dict[str, Any] | None, izin: dict[str, str], model: str = ""
) -> list[str]:
    if cli == "claude_code":
        a = [
            *komut,
            "-p",
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--verbose",
            "--include-partial-messages",
            "--permission-prompt-tool",
            "stdio",
            "--permission-mode",
            "default",
        ]
        if mcp:
            a += ["--mcp-config", json.dumps({"mcpServers": {"rota": {"type": "stdio", **mcp}}})]
        return a + (["--model", model] if model else [])
    if cli == "codex":
        # exec cannot ask mid-run: "do work: allow" -> it may write in the folder; anything else -> read only
        sandbox = "workspace-write" if izin.get("yaz") == "izin" else "read-only"
        a = [*komut, "exec", "--json", "--skip-git-repo-check", "--sandbox", sandbox]
        if mcp:
            a += [
                "-c",
                f"mcp_servers.rota.command={json.dumps(mcp['command'])}",
                "-c",
                f"mcp_servers.rota.args={json.dumps(mcp['args'])}",
            ]
        return a + (["--model", model] if model else []) + ["--", istem]
    a = [*komut, "run", "--format", "json"]
    return a + (["--model", model] if model else []) + ["--", istem]


def opencode_yapilandirma(mcp: dict[str, Any] | None, izin: dict[str, str]) -> str:
    """OPENCODE_CONFIG_CONTENT (runtime override): `run` cannot ask, so edit/bash are allowed only on "allow"."""
    yaz = "allow" if izin.get("yaz") == "izin" else "deny"
    cfg: dict[str, Any] = {
        "permission": {
            "edit": yaz,
            "bash": "allow" if izin.get("dis") == "izin" else "deny",
            "webfetch": "allow" if izin.get("dis") == "izin" else "deny",
        }
    }
    if mcp:
        cfg["mcp"] = {"rota": {"type": "local", "command": [mcp["command"], *mcp["args"]], "enabled": True}}
    return json.dumps(cfg)


# ---------------------------------------------------------------- registry (the screen polls by id)
OTURUMLAR: dict[str, Oturum] = {}
_KAYIT_KILIT = threading.Lock()


def kaydet(o: Oturum) -> Oturum:
    with _KAYIT_KILIT:
        canli = [x for x in OTURUMLAR.values() if not x._bitti.is_set()]
        if len(OTURUMLAR) > 50:  # keep the live ones and the last finished ones
            for k in [k for k, x in OTURUMLAR.items() if x._bitti.is_set()][: len(OTURUMLAR) - 50]:
                OTURUMLAR.pop(k, None)
        del canli
        OTURUMLAR[o.id] = o
    return o


def hepsini_durdur() -> None:
    for o in list(OTURUMLAR.values()):
        if not o._bitti.is_set():
            o.durdur()


def baslat_cli(
    o: Oturum,
    komut: list[str],
    istem: str,
    cwd: str,
    kimlik: dict[str, str],
    izin: dict[str, str],
    mcp: dict[str, Any] | None,
    model: str = "",
) -> Oturum:
    env = ortam(o.cli, kimlik)
    if o.cli == "opencode":
        env["OPENCODE_CONFIG_CONTENT"] = opencode_yapilandirma(mcp, izin)
    a = argv(o.cli, komut, istem, mcp, izin, model)
    o.ekle("kisi", metin=istem)
    if o.cli == "claude_code":
        o.baslat(a, cwd, env, o.claude_ilk(istem))
    else:
        o.baslat(a, cwd, env, None, (codex_okuyucu if o.cli == "codex" else opencode_okuyucu)(o))
    return kaydet(o)


if __name__ == "__main__":  # d10 live acceptance: a few seconds of the person's own CLI, "merhaba de"
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--canli", choices=sorted(CLILER), required=True)
    ap.add_argument("--istem", default="Say only 'merhaba', nothing else, and use no tools.")
    ap.add_argument("--kayit", help="write the raw stdout lines here (a test fixture)")
    a = ap.parse_args()
    b = bul(a.canli)
    print(json.dumps(b, ensure_ascii=False))
    if not b["bulundu"]:
        raise SystemExit(1)
    o = Oturum(a.canli)
    o.karar = lambda arac, g, dur: (False, "live acceptance run: no tools")
    if a.kayit:
        ham = open(a.kayit, "w", encoding="utf-8")  # noqa: SIM115
        isle0 = o._claude

        def kaydedici(m: dict[str, Any]) -> None:
            ham.write(json.dumps(m, ensure_ascii=False) + "\n")
            isle0(m)

        o._claude = kaydedici  # type: ignore[method-assign]
    baslat_cli(o, b["komut"], a.istem, os.getcwd(), {}, {"oku": "izin", "yaz": "sor", "dis": "sor"}, None)
    t0 = time.time()
    while time.time() - t0 < 90 and o.sonuc is None and not o._bitti.is_set():
        time.sleep(0.2)
    o.durdur()
    o.bekle(15)
    print(json.dumps(o.gorunum(), ensure_ascii=False, indent=1)[:4000])
    raise SystemExit(0 if o.sonuc and not o.sonuc.get("hata") else 1)
