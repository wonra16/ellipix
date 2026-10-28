"""Child process environment: an allowlist, not a blocklist (d9; after ohmygame's coding-agents.md rule that an API
key never reaches a CLI, so a person's subscription never slides onto metered billing, and the app's own token never
reaches any child).

    temiz(ek=None, kendi=False, gecir=()) -> the environment a child process gets

Every child (an agent CLI, an MCP server, a tool like ffmpeg, yt-dlp or a browser) gets only the system's own
variables (TEMEL: where programs, temp files and the home folder are, language, display, proxy and certificate
settings). Our own processes (kendi=True: the desk, our MCP server, the launcher) also get our settings
(ROTA_*, ELLIPIX_*, RADAR_*), but never one whose name says it is a secret: a key a child needs is handed to it by
name (``ek``, or ``gecir`` for the few it reads from the environment itself). Anything else (ANTHROPIC_API_KEY,
GITHUB_TOKEN, AWS_*, a shell's history settings) stays with this process.

The connect launcher, the pack installer and the agent hook (packages/connect, packages/deneyim) hold the same list in
JavaScript; tests/security/test_ortam.py holds the three to this one.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable, Mapping

TEMEL = frozenset(
    {
        # where programs and the system are
        "PATH", "PATHEXT", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "OS",
        "PROGRAMDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432", "COMMONPROGRAMFILES",
        "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
        # the home folder, temp files and the person's app folders
        "HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "TMPDIR",
        "USER", "USERNAME", "LOGNAME", "SHELL",
        # language, time and the screen (a browser or a file window needs these)
        "LANG", "LANGUAGE", "TZ", "TERM", "DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "DBUS_SESSION_BUS_ADDRESS",
        # a network behind a proxy or a company certificate
        "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "ALL_PROXY", "SSL_CERT_FILE", "SSL_CERT_DIR",
        "REQUESTS_CA_BUNDLE", "NODE_EXTRA_CA_CERTS",
        # where an installed tool keeps its own parts (a browser for Crawl4AI, a Python environment, Claude's config)
        "PLAYWRIGHT_BROWSERS_PATH", "VIRTUAL_ENV", "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH",
        # fonts and shared libraries an installed tool loads (ffmpeg drawtext, a headless browser)
        "FONTCONFIG_FILE", "FONTCONFIG_PATH", "LD_LIBRARY_PATH",
    }
)  # fmt: skip
ONEK = ("LC_", "XDG_")  # locale and the desktop's folders
KENDI = ("ROTA_", "ELLIPIX_", "ROTAHQ_", "RADAR_", "WONRA_")  # ours only (WONRA_EV: the old desk's home)
# a name that says secret; Turkish words too (ROTA_INSAN_SIRRI, ROTA_MODEL_ANAHTAR); ROTA_ANAHTARLAR is a folder
SIR = re.compile(r"KEY|TOKEN|SECRET|SIRR|SIFRE|PASS|CRED|COOKIE|AUTH|ANAHTAR(?!LAR)|PRIVATE|SESSION_ID", re.I)


def izinli(ad: str, kendi: bool = False) -> bool:
    """May a child process see this variable (by name only; the value is never looked at)."""
    buyuk = ad.upper()
    if buyuk in TEMEL or buyuk.startswith(ONEK):
        return True
    return kendi and buyuk.startswith(KENDI) and not SIR.search(buyuk)


def temiz(
    ek: Mapping[str, str] | None = None,
    kendi: bool = False,
    gecir: Iterable[str] = (),
    kaynak: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """The environment for one child process. ``ek``: values the caller hands over on purpose (a connection key, a
    setting); ``gecir``: names passed through from this process because the child reads them itself (the desk's
    Google client secret); ``kaynak``: the environment to filter (this process's by default, a dict in tests)."""
    src = os.environ if kaynak is None else kaynak
    out = {k: v for k, v in src.items() if izinli(k, kendi)}
    out.update({k: src[k] for k in gecir if k in src})
    out.update(ek or {})
    return out
