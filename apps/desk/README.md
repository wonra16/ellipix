# Ellipix desk

The Ellipix product face: the Pano 2.0 work desk (design, sections, buttons) plus the work-flow canvas,
as a copy that runs on its own data folder. Standard library Python, no build step, no dependencies.

## Source

- `web/` was copied on 21 Oct 2026 from the owner's Pano 2.0 front end (`pano/v2/index.html`, `cekirdek.js`,
  `okuma.js`, `anlik.js`, `obje3d.js`, `ortak.css`, `bolumler/*.js`). Pano had no git history; this copy is
  the first commit. Changes in the copy: brand "Ellipix", internal names replaced with neutral words
  ("Asistan", "ana ajan", "yardımcı ajan", "Kapı bekçisi", skill levels "Başlangıç → Uzman"),
  `?tema=` / `?dil=` deep link, honest "disabled in this copy" notice (`kopya.js`), new `Tuval` section.
- `web/tuval.html` is the 21 Oct work-flow canvas mock-up (canvas, drawing with Excalidraw 0.17.6 from unpkg,
  detective board, Kanban, list, calendar, notes, assistant picker, agents settings) with one hook:
  when the server injects `window.ROTA.proje`, the project's steps become the canvas cards.
  `tests/fare-testi.js` is the mock-up's mouse test, parameterised by URL.
- `server.py` is a new, smaller server with the same JSON API as the Pano server (`/api/veri`, `/api/*`,
  `/api/v2/*`). The flow rules (`/api/v2/akis`, decision effects) are ported from the Pano tools.

## Run

```sh
python apps/desk/server.py --data apps/desk/sample --port 7798     # sample workspace (beta)
python apps/desk/server.py --data <owner copy> --port 7798         # owner copy (see below)
```

Open http://127.0.0.1:7798/v2. Options: `--data` (or `ROTA_DATA_DIR`), `--port` (`ROTA_PORT`),
`--host` (`ROTA_HOST`, default 127.0.0.1), `--origin` (`ROTA_ORIGINS`, extra allowed Origin for POSTs,
e.g. the public address behind a reverse proxy). Stop: close the process (Ctrl+C, or end the
`python ... server.py` process).

## Data folder

```
KOPYA.json        marker {"kind": "sample" | "owner"}; the server refuses a folder without it
veri/*.json       Pano lists and objects (projeler, depo, onaylar_v2, ayarlar_v2 ...), degisiklikler.jsonl
hesap.json        derived views captured with the copy (radar finds, routines, topics ...)
raporlar/*.md     reports  ·  bilgi/kararlar, bilgi/dersler  ·  belgeler/<key>.md
```

Owner copy (reads the source only, one GET on a running Pano for the derived views, never a POST):

```sh
python -I apps/desk/snapshot.py --pano <pano>/veri --reports <radar>/raporlar \
    --knowledge <studio>/bilgi-merkezi --api http://127.0.0.1:7777 --out <outside>/veri-kopya
```

## Owner live view (read-only)

A data folder whose `KOPYA.json` is `{"kind": "owner", "live": {...}}` shows the owner's original folders
directly, fresh on every request, and writes nothing (every write answers "read-only", the store refuses writes):

```json
{"kind": "owner", "live": {"veri": "<pano>/veri", "raporlar": "<radar>/raporlar", "bilgi": "<studio>/bilgi-merkezi",
  "projeler": "<studio>/projeler", "paylasim": "<studio>/paylasim", "ses": "<studio>/ses-kutuphanesi",
  "zanaat": "<studio>/zanaat", "kucuk": "<pano>/v2/onbellek/kucuk", "api": "http://127.0.0.1:7777"}}
```

`api` (loopback only) is read with one GET of `/api/veri` every 2 minutes for the derived views (radar finds,
routines, topics), the same request an open Pano tab makes. Project media and sounds are served from their
folders with path checks and Range support; thumbnails come from the Pano's own cache, never made here.

## Layout

`server.py` (HTTP only) · `pano_core/` (rules: `kimlik` who is asking, `kurallar` red lines, `defter` ledger,
`yetenek` capabilities; WS-2 `kart` is mounted when present) · `store/` (`Store` contract, `FileStore`) ·
`medya.py` (read-only media) · `web/` (face) · `sample/` (beta data) · contract: `docs/contracts/PANO-API.md`.

## Safety rules (tested in `tests/test_desk.py`)

- Writes go only inside the data folder through `store.FileStore` (version check, lock, atomic replace).
- Only a human decides (approve, accept a proposal, answer, close an owner step): agents get 403.
  The human is the browser that loaded `/v2` (HttpOnly SameSite=Strict cookie, Sec-Fetch headers).
- No subprocess, no outgoing network. Actions that would wake an agent, run a routine or a tool,
  call a model, open a folder or send Telegram answer `{"ok": false, "kapali": true}` and the screen
  says "Bu kopyada kapalı" with the reason.
- POSTs from a foreign Origin get 403. Media files are not copied; a placeholder image is served.
