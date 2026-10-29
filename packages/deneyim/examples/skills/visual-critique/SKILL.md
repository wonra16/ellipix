---
name: visual-critique
description: Example skill (adapt it to your field). Use when a video, edit, motion graphics or coded animation must feel crafted, not generic. Feeling brief, two-pass style plan, beat table, then blind critique rounds on frame grids until a fresh reviewer finds no must-fix problem.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.3"
  rota-tier: "example"
  rota-trust: "markdown_only"
---

# Visual critique loop (example)

> **TR:** Örnek beceri: video/görsel işte "tek cümle, serbest bırak" yerine ustaların yöntemi: his brifi, iki geçişli stil planı, vuruş tablosu ve kare ızgarası üzerinde kör eleştiri turları. Kendi alanına uyarla.
> Why: one-line "go all out" prompts test the engine, not the idea; they all look alike. Crafted results come from a long brief, real assets and many critique rounds.

## Flow (every step leaves a file in the job folder)
1. **BRIEF.md:** the target feeling in one sentence ("in the first 3 seconds ___, at the end ___"), who watches where, length, aspect. Real assets only (footage, logo, colours, fonts, sounds): no invented interface, fake data or fake logo. 1-3 reference videos, taken apart (cut rhythm, average shot length, sound).
2. **STYLE.md, two passes:** pass 1: 4-6 colours (hex), at most 2 fonts, at most 3 transition types for the whole piece, a sound world, ONE bold moment (everything around it calm). Pass 2, the test: "Would I give this plan to every similar request?" If yes, change that part and write why.
3. **BEATS.md before building:** | second | what we see | what we feel | sound | transition |. One idea per scene. A deliberate 300-600 ms pause or silence before the big reveal. Cuts on the beat, or deliberately off it. The opening is the strongest image + sound; no logo-only opening.
4. **Build:** deterministic (time → same frame), no unseeded randomness.
5. **Blind critique (the real difference):** render → make a frame grid with time stamps (for example `ffmpeg -i in.mp4 -vf "fps=1,scale=320:-1,tile=6x4" grid.png`) → look without text first: what do you see, what does it make you feel, compared with the brief? → give ONLY the grid, BRIEF.md and the rubric to the `ellipix-fresh-eyes` agent → findings as P0 must / P1 big win / P2 polish with time stamps; nothing is rewritten during critique → fix P0 and P1, render, grid again. At least 3 rounds for short work; stop when fresh eyes find no P0 and two rounds in a row have no P1. One line per round in ROUNDS.md (never retry the same thing). Before finishing, remove one decoration: better?
6. **Sample first:** a ~10-second sample with a short plan note (feeling, method, rhythm, why cut like this) before the full piece; for important work 3 short style versions, the person picks.
7. **Delivery gate:** `ellipix-verifier` (loudness about -14 LUFS, peak ≤ -1 dBTP, black/freeze detection, text readable at phone size, length, resolution) → the person gets the video + grid + 3 lines "what I tried to make you feel".
