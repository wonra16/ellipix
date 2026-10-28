# Experience pack (`packages/deneyim`)

What a new user's agent gets on day one, so Ellipix works the way its first user works: the MCP connection,
an AGENTS.md section with the core rules and the five-step working loop, nine working-method skills, seven
helper sub-agents, seven hooks, a plain-Markdown memory folder, a source checker, and optional extras
(five example skills, an example agent, example routines, a filled checklist, a status line, and the semantic
memory add-on). Nothing is written before the user has seen the list and said yes; everything can be undone.
Node >= 18, standard library only, so it runs wherever the Ellipix connect command runs (no Python needed on the user's side).

| Path | What |
|---|---|
| `manifest.json` | the install list (one row per item, TR/EN text, clients, `optional` extras) |
| `install.mjs` | `plan` (dry run) · `apply --yes` · `uninstall --yes` · `status` (for `ellipix doctor`); `--only kinds`, `--with examples,semantic` |
| `instructions/` | AGENTS.md section (marked block) and the Cursor rule file |
| `skills/` | interrogate, proof-gate, preflight, raise-the-bar, job-kickoff, get-to-know, bring-in-earlier-work, learn-from-work, human-touch (delivery gate: natural writing TR/EN, voice card, AI-smell checklist for image/video) |
| `agents/` | ellipix-fresh-eyes, -verifier, -devils-advocate, -researcher, -research-lead, -librarian, -weekly-review (Claude Code) |
| `hooks/ellipix_hook.mjs` | session context, correction capture, memory recall, proof gate, write gate, install asks first, desktop notification, semantic re-index |
| `tools/` | `check_sources.mjs` (links open? numbers on the page?) · `semantic.mjs` (optional add-on, off by default) |
| `memory/` | INDEX, PERSON (person card), VOICE (voice card), DECISIONS (ledger), LESSONS, CHECKLIST template, README |
| `starter/` | rule profiles, 24 layer-1 default rules, Radar starter sources, first-week plan |
| `examples/` | example skills, agent, routines, filled checklist, status line (installed only with `--with examples`) |
| `server/` | research method served as MCP prompts; **never installed** (decision #51) |

Where things go (vendor docs checked 21 Oct 2026): Claude Code `~/.claude/skills`, `~/.claude/agents`,
`~/.claude/settings.json` hooks · Codex `~/.agents/skills` + AGENTS.md · Cursor `~/.agents/skills` +
`.cursor/rules/ellipix.mdc` + AGENTS.md (Cursor hooks and subagents exist but are not written yet; not tried on a real client).

Safety: never overwrites a file it did not write; updates its own files only when the user did not change them;
a personal skill with the same job (`equivalent`) wins; shared files (settings.json, AGENTS.md, CLAUDE.md) get only
a marked addition that `uninstall` takes out again, line endings kept; created files go to `~/.ellipix/archive/`
(never deleted); files the user changed are kept. The MCP entry is written by `ellipix connect` (packages/connect).
Owner profile: `--only mcp`. Desk side: `apps/desk/paket/obsidian_mirror.py`. Tests: `tests/test_deneyim.py`.
