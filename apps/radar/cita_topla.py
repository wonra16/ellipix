"""Quality bar board collector (#455 U8, #450): a pack's cita sources -> real examples with their numbers, no model.

    python cita_topla.py <paket.json> <out folder> [--plan <plan id>]

For each source of the pack's ``cita`` block:
- youtube_ara: yt-dlp "ytsearchN:<query>" metadata (views, likes, comments, upload date); no download;
- url: yt-dlp metadata of one public page (YouTube, TikTok, Vimeo, X video ...);
- x_ara: Agent Reach search in the person's own X session (xtopla.run_agent_reach, read only); none: a note.
Every answer is written to <out>/ham/ as it came; <out>/cita.json holds {"ornekler", "notlar", "tarih"} in the
rota_shared.cita example shape. Only whitelisted fields are kept (no uploader names, erisim._video_text rule); a
measure the source did not give is left out, never guessed. Method and reaction notes are left for a model
(rota_shared.cita.YAZIM); this file never calls one. Scoring and checks live in rota_shared.cita.

--plan fills a plan's board on the desk (audit Tur 13: a pack plan with a cita block could not be approved because
nothing could add examples): the examples go to POST /api/v2/plan/cita at ROTA_URL with the agent key ROTA_TOKEN,
the same agent path any connected agent uses. Adding evidence is collection, never approval: the person approves.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import erisim
import paths
import xtopla
from rota_shared import ortam, ozen

YT_TIMEOUT = 240
Tool = Callable[[list[str], float], tuple[int, str, str]]
Runner = Callable[[list[str]], dict[str, Any]]


def _tarih(s: Any) -> str:
    s = str(s or "")
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if len(s) == 8 and s.isdigit() else ""


def temiz(s: str, n: int) -> str:
    """Masked text without links: a creator's profile links are personal, the words about the work are not."""
    return re.sub(r"(https?://|www\.)\S+", "[link]", erisim.mask(s))[:n]


def _olculer(d: dict[str, Any], alanlar: dict[str, str]) -> dict[str, int]:
    return {ad: int(d[k]) for ad, k in alanlar.items() if isinstance(d.get(k), (int, float)) and d[k] >= 0}


def yt_ornek(d: dict[str, Any]) -> dict[str, Any]:
    link = str(d.get("webpage_url") or d.get("original_url") or "")
    return {
        "link": link,
        "kaynak": str(d.get("extractor_key") or d.get("extractor") or "web"),
        "tarih": _tarih(d.get("upload_date")),
        "baslik": temiz(str(d.get("title") or ""), 200),
        "olculer": _olculer(d, {"izlenme": "view_count", "begeni": "like_count", "yorum": "comment_count"}),
        "sure_sn": d.get("duration"),
        "aciklama": temiz(str(d.get("description") or ""), 600),
        "ekleyen": "kod",
    }


def x_ornek(it: dict[str, Any]) -> dict[str, Any]:
    r = xtopla.ar_record(it)
    return {
        "link": f"https://x.com/i/status/{r['id']}",  # the post, not the person's handle
        "kaynak": "X",
        "tarih": str(r.get("posted_at") or "")[:10],
        "baslik": temiz(r["text"], 200),
        "olculer": {k: v for k, v in (("izlenme", r["views"]), ("begeni", r.get("likes"))) if isinstance(v, int)},
        "aciklama": temiz(r["text"], 600),
        "ekleyen": "kod",
    }


def calistir(cmd: list[str], timeout: float) -> tuple[int, str, str]:
    """(exit code, stdout, stderr): yt-dlp exits 1 when one search hit is gone, yet prints every other hit."""
    env = ortam.temiz()  # d9: an allowlist (rota_shared.ortam): no key or token of this process reaches a tool
    r = subprocess.run(cmd, capture_output=True, timeout=timeout, check=False, env=env)  # noqa: S603 - fixed argv
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def _yt(hedef: str, tool: Tool, notlar: list[dict[str, str]]) -> list[dict[str, Any]]:
    cmd = [erisim.tool_python("yt_dlp"), "-I", "-m", "yt_dlp", "--skip-download", "--dump-json", "--no-warnings"]
    kod, out, err = tool([*cmd, "--ignore-config", "--no-playlist", "--ignore-errors", hedef], YT_TIMEOUT)
    ds = [json.loads(x) for x in out.splitlines() if x.strip().startswith("{")]
    hatalar = [x.strip()[:160] for x in err.splitlines() if x.startswith("ERROR")]
    if kod != 0 and not ds:  # nothing came back: the source itself failed
        raise erisim.Fail("BOZUK", (hatalar or err.strip().splitlines() or ["exit"])[-1][:160])
    notlar += [{"kaynak": hedef, "not": "atlanan_sonuc", "kod": h} for h in hatalar]  # a hit that is gone
    return ds


def ornek_seviyesi(paket: dict[str, Any]) -> str:
    """The board's care level: the pack's own ``ozen`` (the job's choice) > the account default (Settings > Care)."""
    return ozen.coz(paket.get("ozen"), "", paths.hesap_ozeni())[0]


def topla(
    paket: dict[str, Any], out: Path, tool: Tool = calistir, run: Runner = xtopla.run_agent_reach
) -> dict[str, Any]:
    cita = paket.get("cita") or {}
    ham = out / "ham"
    ham.mkdir(parents=True, exist_ok=True)
    ornekler: list[dict[str, Any]] = []
    notlar: list[dict[str, str]] = []
    adet = int(ozen.deger("cita_ornek", ornek_seviyesi(paket)))
    for i, k in enumerate(cita.get("kaynaklar") or []):
        tur, q, n = k["tur"], str(k["sorgu"]), int(k.get("adet") or adet)
        try:
            if tur == "x_ara":
                r = run(["agent-reach", "twitter", "search", q, "--limit", str(n)])
                (ham / f"{i}-x.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
                if not r.get("ok"):
                    notlar.append({"kaynak": q, "not": "x_oturum_yok", "kod": str((r.get("error") or {}).get("code"))})
                    continue
                ornekler += [x_ornek(it) for it in r.get("items") or []]
            else:
                if tur == "url":
                    paths.check_url(q)  # a tool fetches by itself: never a private or local address
                    if not erisim._public_result(q):  # the router's own LinkedIn / never list
                        raise ValueError("never")
                ds = _yt(q if tur == "url" else f"ytsearch{n}:{q}", tool, notlar)
                (ham / f"{i}-yt.json").write_text(json.dumps(ds, ensure_ascii=False), encoding="utf-8")
                ornekler += [yt_ornek(d) for d in ds]
        except (erisim.Fail, paths.PrivateAddress, ValueError, OSError) as e:
            notlar.append({"kaynak": q, "not": "okunamadi", "kod": type(e).__name__ + ": " + str(e)[:160]})
    data = {"tarih": datetime.now(UTC).isoformat(timespec="seconds"), "ornekler": ornekler, "notlar": notlar}
    (out / "cita.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def masaya_gonder(
    ornekler: list[dict[str, Any]], plan_id: str, url: str = "", token: str = "", opener: Any = None
) -> dict[str, Any]:
    """Send collected examples to a plan's board on the desk (POST /api/v2/plan/cita); the desk's answer as is."""
    url = (url or os.environ.get("ROTA_URL", "")).strip().rstrip("/")
    token = token or os.environ.get("ROTA_TOKEN", "").strip()
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise ValueError("ROTA_URL must be the desk's http(s) address")
    if not ornekler:
        return {"ok": False, "error": {"code": "BOS", "message": "no example was collected"}}
    govde = json.dumps({"plan_id": plan_id, "ornekler": ornekler[:200]}, ensure_ascii=False).encode("utf-8")
    basliklar = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        basliklar["Authorization"] = f"Bearer {token}"  # sent only to ROTA_URL, never printed
    istek = urllib.request.Request(url + "/api/v2/plan/cita", data=govde, headers=basliklar, method="POST")  # noqa: S310
    try:
        with (opener or urllib.request.urlopen)(istek, timeout=30) as r:
            return dict(json.loads(r.read() or b"{}"))
    except urllib.error.HTTPError as e:
        return dict(json.loads(e.read() or b"{}") or {"ok": False, "error": {"code": str(e.code)}})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    pk = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    d = topla(pk, Path(sys.argv[2]))
    print(json.dumps({"ornek": len(d["ornekler"]), "notlar": d["notlar"]}, ensure_ascii=False))
    if "--plan" in sys.argv:
        cevap = masaya_gonder(d["ornekler"], sys.argv[sys.argv.index("--plan") + 1])
        print(json.dumps(cevap.get("data") or cevap.get("error"), ensure_ascii=False))
