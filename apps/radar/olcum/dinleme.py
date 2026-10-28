"""Self-check (Windows): during a real headless read, the browser our router starts must not bind a non-loopback
address, because Windows then shows the person an "allow network access?" firewall prompt.

    RADAR_KOK=<temp>/radar RADAR_PY_CRAWL4AI=<python with crawl4ai> python -I apps/radar/olcum/dinleme.py [url ...]

Prints JSON; exit code 1 when any headless browser process (Playwright's, or any process started with --headless)
held a TCP listener or a UDP socket on 0.0.0.0 / :: while the read ran. Never asks for admin, never adds a rule.
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import erisim  # noqa: E402
from rota_shared import ortam  # noqa: E402

PS = (
    "$p=Get-CimInstance Win32_Process | ?{ $_.ExecutablePath -like '*ms-playwright*' -or "
    "$_.CommandLine -like '*--headless*' } | %{ [int]$_.ProcessId };"
    "$t=Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | ?{ $p -contains $_.OwningProcess } |"
    " %{ 'TCP ' + $_.LocalAddress + ' ' + $_.LocalPort };"
    "$u=Get-NetUDPEndpoint -ErrorAction SilentlyContinue | ?{ $p -contains $_.OwningProcess } |"
    " %{ 'UDP ' + $_.LocalAddress + ' ' + $_.LocalPort };"
    "@($t)+@($u)+@($p | %{ 'PID ' + $_ }) | Sort-Object -Unique"
)
LOOPBACK = ("127.0.0.1", "::1")


def sample() -> set[str]:
    out = subprocess.run(  # noqa: S603 - fixed argv
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", PS],  # noqa: S607
        capture_output=True,
        text=True,
        check=False,
        env=ortam.temiz(),  # d9: an allowlist (rota_shared.ortam): no key or token of this process reaches a tool
    ).stdout
    return {x.strip() for x in out.splitlines() if x.strip()}


def exposed(lines: set[str]) -> list[str]:
    """Listeners/sockets not on loopback. TCP 'Listen' anywhere but loopback, or UDP bound to a wildcard."""
    bad = []
    for x in lines:
        kind, _, rest = x.partition(" ")
        addr = rest.rsplit(" ", 1)[0]
        if kind in ("TCP", "UDP") and addr not in LOOPBACK:
            bad.append(x)
    return sorted(bad)


def check(url: str) -> dict:
    seen: set[str] = set()
    done = threading.Event()

    def watch() -> None:
        while not done.is_set():
            seen.update(sample())

    th = threading.Thread(target=watch)
    th.start()
    t0 = time.time()
    try:
        res = f"read {len(erisim.Router().p_crawl4ai(url))} chars"
    except Exception as e:  # noqa: BLE001 - a failed read is reported, the socket check still counts
        res = f"failed {type(e).__name__}"
    done.set()
    th.join()
    return {
        "url": url,
        "okuma": res,
        "sn": round(time.time() - t0, 1),
        "tarayici_sureci": sum(x.startswith("PID ") for x in seen),
        "disari_acik": exposed(seen),
    }


def main() -> None:
    if sys.platform != "win32":
        raise SystemExit("Windows only")
    urls = sys.argv[1:] or ["https://huggingface.co/spaces", "https://vercel.com/templates"]
    rows = [check(u) for u in urls]
    print(json.dumps(rows, indent=1))
    raise SystemExit(1 if any(r["disari_acik"] for r in rows) else 0)


if __name__ == "__main__":
    main()
