<div align="center">

# Ellipix

### Your AI agents and you, carrying a job from idea to delivery.

A work desk that runs on your own computer. You write what you want; Ellipix turns it into a plan, the agents you
already use do the steps, you decide where a decision is needed, and the result arrives with its proof.

[![licence](https://img.shields.io/badge/licence-PolyForm%20Noncommercial%201.0.0-1f2328?style=flat-square)](LICENSE)
[![platform](https://img.shields.io/badge/platform-Windows-0a66c2?style=flat-square)](https://beta.getrotahq.com/indir)
[![status](https://img.shields.io/badge/status-beta-d97706?style=flat-square)](#status)
[![agents](https://img.shields.io/badge/works%20with-Claude%20Code%20·%20Codex%20·%20Cursor%20·%20OpenCode-2f9e44?style=flat-square)](#works-with-the-agents-you-already-use)

**[Download](https://beta.getrotahq.com/indir)** · **[Report a bug](../../issues/new?template=bug_report.yml)** ·
**[Ask for a feature](../../issues/new?template=feature_request.yml)**

![A project in Ellipix: stages from intent to result, cards on the canvas, the agent and you on each card](assets/workspace.png)

</div>

---

## Why Ellipix

There are hundreds of AI tools and MCP servers, but very little that turns them into a finished job. Ellipix is that
missing layer:

- **One clear path for any job.** Intent, questions, plan, cards, production, check, delivery, "did it work?".
  Every job moves through the same eight steps, so you always know where it stands.
- **Bring your own agent.** Claude Code, Codex, Cursor, OpenCode (with free models such as DeepSeek) or a local model
  through Ollama / LM Studio. Ellipix gives them one local MCP server and clear rules; they do the work.
- **You stay in charge.** Agents never approve, publish, pay or send anything on their own. Decisions line up on
  **Today**, the most urgent first. Nothing is deleted: old versions are archived.
- **Done means proven.** A step is finished only with evidence for each acceptance criterion. If a delivered file
  changes later, you see it and choose: accept the correction or go back.
- **When an agent can't do a step, it says so.** Images, video, voice or a paid tool: you get a recipe card (which
  site, the exact prompt, where to drop the file) instead of a fake result.
- **Your data stays with you.** The desk runs on your computer; your files stay in your user folder and your projects
  in `Documents\Ellipix`.

## A look inside

| Today | Radar |
|---|---|
| ![Today: decisions waiting for you, the most urgent first](assets/today.png) | ![Radar: new tools and ideas scored for your work](assets/radar.png) |
| **Today** · what waits for you, one decision per line, approve right there. | **Radar** · new tools and ideas, scored for your work, with the evidence behind each score. |

![Projects: one list of what waits for you, what is in the queue and what got stuck](assets/projects.png)

> The screenshots use the built-in sample workspace (made-up data). The interface speaks English and Turkish.

## Install

1. Download the latest build: **<https://beta.getrotahq.com/indir>**
2. Unzip the package and double-click `Ellipix.cmd`. Nothing is installed system-wide and no admin rights are
   needed.
3. Open **Connections** and connect your agent. Ellipix shows exactly what it will write and asks first.
4. Press **New job**, write what you want in one sentence, and follow the plan.

Windows 10/11 is supported today. macOS and Linux run from source (below).

## Works with the agents you already use

| Agent | How it connects |
|---|---|
| Claude Code, Claude Desktop | local MCP server + optional skills and helper agents, one click in Connections |
| Codex, Cursor | local MCP server, one click in Connections |
| OpenCode | local MCP server; one OpenCode key gives many models, free ones marked |
| Ollama, LM Studio | models on your own computer; private work runs only here |
| DeepSeek, OpenRouter, OpenAI, Anthropic, Google | your own key, kept in this computer's password store |

## Build from source

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```sh
uv sync                                   # shared code + the local MCP server
uv run python apps/desk/server.py --data apps/desk/sample --port 7798
# then open http://127.0.0.1:7798/v2
```

- Windows portable package: `python packaging/windows/portable.py --zip` (pinned, SHA256-checked Python and Node)
- Desktop app (Tauri): see `packaging/desktop/README.md`
- Tests: `uv run pytest`

## What is here and what is not

**Here:** the desk (`apps/desk`), Radar (`apps/radar`), the local MCP server (`apps/mcp`, `packages/shared`), the
agent connector (`packages/connect`), the starter skills and helper agents (`packages/deneyim`) and the packaging.

**Not here:** the cloud and account service, paid expert packs and the server-side method. The desk runs fully
without them; features that need the cloud say so.

## Status

Beta. Things will break and we want to hear about it:

- **Bug?** [Open a bug report](../../issues/new?template=bug_report.yml), a screenshot is enough.
- **Missing something?** [Ask for a feature](../../issues/new?template=feature_request.yml): tell us the job you
  wanted to finish and where you got stuck.

Please never paste keys, passwords or private files into an issue.

## Licence

PolyForm Noncommercial License 1.0.0, see [LICENSE](LICENSE). In short:

- Free for personal use, study, research, hobby projects, and for charities, schools and public bodies.
- Any commercial use (in or for a business, paid client work, selling or hosting it as a service) needs a
  commercial licence: see [COMMERCIAL.md](COMMERCIAL.md).
- Third-party components keep their own licences: see [NOTICE](NOTICE) and THIRD-PARTY-NOTICES.

This summary is not the licence; the LICENSE file is.

---

## Türkçe

Ellipix, kendi yapay zekâ ajanlarınla bir işi fikirden teslime taşıdığın bir iş masasıdır. Ne istediğini yazarsın;
Ellipix bunu plana çevirir, kullandığın ajanlar adımları yapar, karar gereken yerde sen karar verirsin, sonuç
kanıtıyla gelir. Masa senin bilgisayarında çalışır; projelerin `Belgeler\Ellipix` içinde durur.

- İndir: <https://beta.getrotahq.com/indir>
- Hata bildir: [hata formu](../../issues/new?template=bug_report.yml) · Öneri: [öneri formu](../../issues/new?template=feature_request.yml)
- Ticari olmayan kullanım ücretsizdir (PolyForm Noncommercial 1.0.0); ticari kullanım için [COMMERCIAL.md](COMMERCIAL.md).
