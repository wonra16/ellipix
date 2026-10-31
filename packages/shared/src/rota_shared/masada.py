"""Routes of the person's own computer: one list for every server that is not that computer.

Folders, commands, agent CLIs, loopback addresses and account links of the local install. The cloud refuses them
for everyone (rota_api.cloud: 404 MASADA) and so does a sample desk served to other people, the live beta (audit
T16-17 #9, apps/desk/server.py hosted()). Both read this module, so a new desk-only route is closed in both at once.
"""

from __future__ import annotations

# Local-desk routes (WS-7: folder import, backup, account link) that must never run on a server's disk.
DESK_ONLY = (
    "/api/v2/hesap/",
    "/api/v2/yonetici/",
    "/api/v2/guncelleme",  # + the desk's self-update (A5)
    "/api/v2/ajanlar/yerel",  # a model on the person's computer: the server never probes addresses (#402)
    # Tur 14 audit K1: bring-your-own runs the person's command and fetches the addresses they typed; on the server it
    # would run a member's command and reach internal addresses. It runs on the person's own computer only (#402).
    "/api/v2/getir",
    "/api/v2/source-catalog/import",  # reads an old depo.json from a folder of this computer
    "/api/v2/sounds/library",  # links a folder of this computer as the sound library (0.3.6)
    "/api/v2/sources/found",  # looks for an old sources list near the work folder on this computer (0.3.6)
    "/api/v2/radar/url-read",  # K3: the Radar access router runs local readers on this computer
    "/api/v2/radar/quick",  # K3: a quick scan starts the Radar child process here
    # Tur 22: signing the person's agent app in starts it on this computer
    "/api/v2/asistan/kur",
    "/api/v2/ajanlar/test",  # calls the address the person typed
    "/api/v2/tuval/ajan-test",  # probes a loopback model: on the server that is the server itself
    # audit T16-17 #3: reading a sketch waits up to 600 s on a model, under the one cloud bridge lock every workspace
    # shares, and its local readers' loopback addresses would be the server; the drawing itself still saves in cloud
    "/api/v2/tuval/cizim-anla",
    "/api/v2/tuval/okuyucular",
    "/api/v2/yonetmen",  # Tur 15 U4: the prompt and take log points at files in the project folder on this computer
    "/api/v2/kok",  # T16: the root record and its stale marks live beside the project folder on this computer
    "/api/v2/kod-adim",  # T16: code steps run the packs' scripts and ffmpeg on the person's files
    "/api/v2/yapim",  # T16 (#451): the production file is written into the project folder
    "/api/v2/plan/cita-topla",  # T16: the example collector runs yt-dlp / Agent Reach on this computer
    "/api/v2/kart/teslim-dene",  # Tur 16 d3: a browser, ffmpeg and package tests on the project folder of a computer
    "/api/v2/uretim",  # paid jobs with the person's keys and local endpoints (ComfyUI)
    "/api/v2/drive",  # own install, the person's Google sign-in on their computer
    "/api/v2/takvim-google",
    "/api/v2/yurutucu",  # Tur 16 d1: drives the agent CLI on this computer
    "/api/v2/dosya-gecmisi",  # Tur 16 d2: snapshots and undo of the project folder on this computer
    "/api/v2/teslim/geri-bildirim-al",  # d6: the desk reads the cloud with its own link; the cloud writes directly
    "/api/v2/yayin",  # d6: the cloud's own publish routes (routes_teslim) answer first; the desk only names them
    "/api/v2/calisma-klasoru",  # folders of this computer
    "/api/v2/veri-klasoru",
    "/api/v2/klasor-ac",
    "/api/klasor-ac",
    "/api/v2/esitleme",
    "/api/v2/geri-yukle",
    "/api/v2/ajan-bagla",  # writes the person's agent config files
    "/api/ses",  # the sound catalog on this computer (ses, ses-akilli, ses-katalog, ses-yildiz)
    "/api/ses-akilli",
    "/api/ses-katalog",
    "/api/ses-yildiz",
    "/api/radar-tara",  # starts the radar process
    "/api/chat",  # Ollama's own paths (the radar's local brain), not desk routes
    "/api/tags",
    # Added on the desk since 0.3.7, closed until the cloud is decided (audit 31 Oct): agents, folders and files of this
    # computer; skills/bring would read a path on the server's disk
    "/api/v2/agent-panel",
    "/api/v2/asistan/first-answer",
    "/api/v2/asistan/process",
    "/api/v2/kazanc",
    "/api/v2/producers",
    "/api/v2/project-files",
    "/api/v2/radar-agent",
    "/api/v2/skills",
    "/api/v2/sounds/search",
    "/api/v2/style-gallery",
    "/api/v2/teslim-masa",
)


def listed(path: str, names: tuple[str, ...]) -> bool:
    """The path is one of ``names`` or below one ("/api/v2/hesap/" and "/api/v2/hesap" both cover /api/v2/hesap/x)."""
    return any(path == n.rstrip("/") or path.startswith(n.rstrip("/") + "/") for n in names)
