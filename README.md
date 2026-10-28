# Ellipix

Ellipix is a work desk where your own AI agents and people carry a job from intent to delivery. You write what you
want; the desk turns it into a plan, the agents you already use (Claude Code, Codex, Cursor and others) take steps
through a local MCP server, a person decides where a decision is needed, and the result is delivered with its
evidence. The desk runs on your own computer and your data stays in your user folder.

This repository is the **source-available** code of the downloadable desk. It is free for non-commercial use under
the PolyForm Noncommercial License 1.0.0. Commercial use needs a paid licence: see [COMMERCIAL.md](COMMERCIAL.md).

## Install

Download the latest build from the beta page: <https://beta.getrotahq.com/indir>

On Windows the package is portable: unzip it and double-click `Ellipix.cmd`. Nothing is installed system-wide and
no admin rights are needed. `Ellipix-Baglan.cmd` connects your agent (it shows what it will write and asks first).

## Build from source

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```sh
uv sync                                   # the workspace: shared code + the local MCP server
uv run python apps/desk/server.py --data apps/desk/sample --port 7798
# then open http://127.0.0.1:7798/v2
```

Packages:

- Windows portable package: `python packaging/windows/portable.py --zip` (downloads pinned, SHA256-checked Python
  and Node builds)
- Desktop app (Tauri): see `packaging/desktop/README.md`
- `uv tool install` wheel: see `packaging/uv/README.md`

Tests: `uv run pytest`

## What is here and what is not

Here: the desk (`apps/desk`), Radar (`apps/radar`), the local MCP server (`apps/mcp`, `packages/shared`), the agent
connector (`packages/connect`), the starter experience pack (`packages/deneyim`) and the packaging scripts.

Not here: the cloud and account service, paid mastery packs and the server-side method. The desk runs fully without
them; features that need the cloud say so honestly.

## Licence

PolyForm Noncommercial License 1.0.0, see [LICENSE](LICENSE). In short:

- Free for personal use, study, research, hobby projects, and for charities, schools and public bodies.
- Any commercial use (in or for a business, paid client work, selling or hosting it as a service) needs a
  commercial licence: see [COMMERCIAL.md](COMMERCIAL.md).
- Third-party components keep their own licences: see [NOTICE](NOTICE) and THIRD-PARTY-NOTICES.

This summary is not the licence; the LICENSE file is.

---

## Türkçe

Ellipix, kendi yapay zekâ ajanlarınla ve insanlarla bir işi niyetten teslime taşıdığın bir iş masasıdır. Masa senin
bilgisayarında çalışır, verin kendi kullanıcı klasöründe kalır.

Bu depo, indirilebilir masanın **kaynağı açık** (source-available) kodudur. Ticari olmayan kullanım PolyForm
Noncommercial License 1.0.0 ile ücretsizdir. Ticari kullanım için ücretli lisans gerekir: [COMMERCIAL.md](COMMERCIAL.md).

- İndir: <https://beta.getrotahq.com/indir>
- Kaynaktan derle: yukarıdaki "Build from source" bölümü.
- Bulut ve hesap hizmeti, ücretli ustalık paketleri ve sunucudaki yöntem bu depoda yoktur; masa onlarsız çalışır.
