"""Craft note (iscilik notu, U14, owner 26 Oct): a find's 1-5 mark for how it was made, by code, no model (#450).

A like or view count says how loud a post was, not how well the work was done. The view floor (esik.min_izlenme)
stays a discovery gate only; ordering puts this note before likes and views, and a post under the floor with a high
note is listed apart as a hidden gem (gizli cevher).

    notla(metin, url="", isabet=None) -> {"not": 1..5, "sinyal": [codes]}

Signals, each +1 on a base of 1 (at most 5):
    yontem       the method is shared: a prompt, template, workflow, recipe or a repository link
    adim         step-by-step: a numbered list, "step 1", a thread, "here's how", a breakdown
    acik_kaynak  an open-source link or licence (GitHub, GitLab, Hugging Face, "open source", MIT / Apache)
    isabet       the author's past hit rate: half or more of their earlier reads were hits (given by the caller)
"""

from __future__ import annotations

import re
from typing import Any

CEVHER = 3  # a post under the view floor with this note or more is a hidden gem
ISABET = 0.5

_REPO = r"github\.com/|gitlab\.com/|huggingface\.co/|codeberg\.org/"
# a repo link counts once, as open source: in "yontem" too it alone made every linked post a hidden gem (audit 26 Oct)
_SINYAL = (
    (
        "yontem",
        re.compile(
            r"\bprompts?\b|\bistem\b|\btemplates?\b|\u015fablon|\bworkflows?\b|i\u015f ak\u0131\u015f\u0131"
            r"|\brecipe\b|\btarif\b|\bskill (?:file|repo)\b|\bcomfyui\b|\bsettings? (?:below|here)\b|ayarlar\u0131m",
            re.I,
        ),
    ),
    (
        "adim",
        re.compile(
            r"step[- ]by[- ]step|\bsteps?\s*\d|ad\u0131m ad\u0131m|\bad\u0131m\s*\d|here'?s how"
            r"|how i (?:made|built|did)|nas\u0131l yapt\u0131m|\btutorial\b"
            r"|\bwalkthrough\b|\bbreakdown\b|\U0001f9f5|(?:^|\s)1/\d",
            re.I,
        ),
    ),
    (
        "acik_kaynak",
        re.compile(_REPO + r"|open[- ]sourced?\b|a\u00e7\u0131k kaynak|\bMIT licen[cs]e|\bapache[- ]?2", re.I),
    ),
)
_LIST = re.compile(r"^\s*(?:\d{1,2}[.)]|[-*\u2022\u2192])\s*\S", re.M)


def notla(metin: str, url: str = "", isabet: float | None = None) -> dict[str, Any]:
    text = f"{metin}\n{url}"
    sinyal = [ad for ad, rx in _SINYAL if rx.search(text)]
    if "adim" not in sinyal and len(_LIST.findall(metin)) >= 3:  # three numbered or bulleted lines are steps
        sinyal.append("adim")
    if isabet is not None and isabet >= ISABET:
        sinyal.append("isabet")
    return {"not": min(5, 1 + len(sinyal)), "sinyal": sinyal}


def post_notu(p: dict[str, Any], isabet: float | None = None) -> int:
    """The note of one collected X post (xtopla record)."""
    return int(notla(str(p.get("text") or ""), str(p.get("url") or ""), isabet)["not"])


def sira(p: dict[str, Any]) -> tuple[int, int]:
    """Sort key: craft note first, then views (or likes) - the loudest empty post never jumps a well-made one."""
    n = p.get("iscilik")
    n = n["not"] if isinstance(n, dict) else post_notu(p)
    return (-int(n), -int(p.get("views") or p.get("likes") or 0))
