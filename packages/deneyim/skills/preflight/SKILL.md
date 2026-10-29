---
name: preflight
description: Start gate before trying something new. Use BEFORE installing or testing a new tool, model, skill, MCP server or repo, and before production on an approved job ("try", "install", "start", "dene", "kur", "başla"). First write the promise, right use, who did it well, pre-mortem, quality bar.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Preflight · think before you try

> **TR:** Yeni bir araç ya da işe girişmeden önce kısa bir ön-uçuş notu: vaat ve doğru kullanım, kim nasıl yapmış, en iyi sonucun tarifi, ön-ölüm, çıta. Not yazılmadan indirme, kurulum, deneme yok. Kullanıcıyla kendi dilinde konuş.
> Why: a tool judged "not impressive" was often used against its own instructions (wrong language, no reference image, wrong settings). Writing the right way down first prevents a wrong verdict.

## Rule
Write `PREFLIGHT.md` in the job folder (or as a note on the work item with `note_add`) with all 6 sections before any download, install, trial or production step. Unknown parts may be written as "[could not check]". If the goal or the quality bar is unclear, run a short `interrogate` round first: the quality bar is the user's decision. Installing anything still needs the user's explicit yes.

## PREFLIGHT.md (short but complete)
```
# Preflight · <job> · <date>
## 1. Promise and right use (from the maker's own source)
- Source: model card / README / official docs link (read it?)
- What it promises (with numbers)
- Right input (text, reference image, template, language?) · official prompt template
- Settings (temperature, token limit, resolution ...) · required libraries
- Official example input + expected output → reproduced exactly in step 1
## 2. Who used it well (finished work + numbers)
| who | link | what | numbers | method |   (best 3; none found → say where you looked; never claim "first")
## 3. Recipe for the best result (ordered)
## 4. Pre-mortem: what breaks? (at least 5) → prevention
(hardware/VRAM, language, licence, operating system, made-up output, time, copyright, privacy ...)
## 5. Quality bar (written in advance)
- Compared with the best example (link), ours must be at least ...
- Measurable checks · the user's feeling sentence
- If it turns out bad, first ask: "did we use it wrong?"
## 6. Honest angle (only if it will be shared)
```

## Then, in order
1. **Reproduce the official example exactly.** If it doesn't match, our setup is wrong: fix it before going on.
2. **Do the real job the right way** (section 3).
3. **Judge by the written bar** (section 5); visual work goes to the `fresh-eyes` agent blind. Show the user: output + checklist + why you did it this way.
4. **Learn:** surprises go to `<memory>/LESSONS.md` (`learn-from-work`).

## Close
When the trial ends: verdict (passed / failed + one-line reason + evidence path) as a note on the work item; suggest what can be archived (never delete); if a temporary workaround was used, write the permanent fix as a work item.
