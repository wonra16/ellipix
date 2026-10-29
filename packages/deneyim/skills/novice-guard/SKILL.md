---
name: novice-guard
description: Light warnings for people new to agents, before a costly, risky or irreversible step (video without a frame, a real person's voice, a key in chat, curl into shell, delete all, a broad research ask). 27 cases, one warning at a time, never a wall.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.3"
  rota-tier: "core"
  rota-trust: "scripts"
---

# Novice guard · acemi koruması

> **TR:** Yeni başlayan biri pahalı, riskli ya da geri dönülmez bir adıma giderken kısa ve suçlamayan bir uyarı göster: ne oluyor, neden önemli (bir sayıyla), doğru yol düğmesi. Aynı anda tek uyarı. "Dur" seviyesi kapatılamaz; ötekiler öğrenir ve susar. Uyarı engel değildir: kişi "yine de devam" diyebilir (Dur hariç). Kullanıcıyla kendi dilinde konuş.

## When
Before you act on a request or a plan step, and before you hand a plan to the person. Run the checker on the request text and the numbers you know:

`node <this skill>/scripts/check.mjs -` with stdin `{"text": "...", "context": {...}, "shown": [...]}`

It returns `hits` (every case that matches), `show` (the one warning to show now), `summary` (quieted ones for the daily summary) and "ask_to_close".

Context numbers you can pass (all optional): "open_projects", "new_today", `steps`, `minutes`, `model`, `job`, `history` (earlier prompts in this tool), "session_tokens", "fact_age_days", "days_since_post", `measured`, "frame_approved", `license`, `estimate`, "own_session_rate", `source` ("official" for a skill or MCP from its maker), `now`.

## Three levels
| Level | Shows as | Can be quieted |
|---|---|---|
| info | one line + "Why?" | yes: once understood, quiet; at most 3 a session, the rest go to the daily summary |
| attention | two lines + right-way button + "Continue anyway" | yes, but money over the threshold brings it back |
| stop | what, why, what you lose + the one right way | **no**, never switched off |

Frequency: one warning on a screen at a time (the strongest first), the same warning once in 24 hours, stop outside these counts. Learning: the person picks the right way 3 times → that attention warning becomes info ("you know this already"). They pick "continue anyway" 3 times → ask once: "Does this warning feel unneeded? Shall I switch it off?" (not for stop).

## How to say it
- At most 2 sentences and 30 words, one number in it. No blame ("you did it wrong", "careless" never appear). The right way first, the risk second. No exclamation marks.
- The right-way button starts with a verb ("Make the frame first").
- Use the case text from `references/cases.json` in the person's language; you may fill a real number in.

## The 27 cases
All in `references/cases.json` with their level, text (TR/EN) and right way. `where` says who catches each:
- `check`: the script finds it from the words and numbers (21 cases).
- `desk`: the app already enforces it in code (agent loop, spending cap, done without evidence, the correct-way audit). Do not repeat those warnings yourself.
- `agent`: you judge it (copy content, a tool the person has no account for).

## Boundaries
A warning protects; it does not decide for the person. Only our red lines stop: a real person's face or voice without consent, personal data to the cloud, a key in chat, platform-breaking automation, an irreversible action without the person's own yes, video money spent before a frame is approved. Everything else is a nudge they can pass.
