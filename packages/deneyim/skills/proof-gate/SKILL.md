---
name: proof-gate
description: No "done" without proof, plus systematic debugging. Use right before saying "done", "ready", "fixed", "works" about a deliverable, and when something breaks (error, crash, a fix that did not hold). Not for casual chat. Evidence first, then the claim; root cause first, then the fix.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Proof gate (+ systematic debugging)

> **TR:** "Kanıtsız bitti yok." Teslimden önce taze kanıt, sonra iddia. Arızada önce kök neden, sonra düzeltme; üç düzeltme tutmazsa yaklaşımı sorgula. Kullanıcıyla kendi dilinde konuş.
> Ideas adapted from obra/superpowers "verification-before-completion" and "systematic-debugging" (MIT). Text is ours.

## Proportion
- **Small job** (one file, one setting): one piece of evidence (command output or screenshot), said in one line.
- **Deliverable** (video, page, install, client work): all of section A.
- **Target values** come from: the work item's acceptance criteria → the brief → the platform's official rules. None? Write the measurement, say the target is "unknown", never invent one.
- **Measurement proves technical quality, not feeling.** For feeling: the `fresh-eyes` agent plus the user's own first impression.

## A. Before saying done
1. **Write the claim:** exactly what is done? ("video 1080p60, 9 s, audio -14 LUFS")
2. **Pick the evidence:** which command, measurement or screenshot shows it?
3. **Run it now** (not an old output, not memory). A sub-agent's plain report is a claim; an evidence file is evidence only once you open and read it.
4. **Read the output** and compare it with the claim.
5. **Human touch last:** anything a person will read, hear or see goes through the `human-touch` gate (silent rewrite in their voice, one "why I chose this" line, the visual checklist for images and video). Evidence first, then the gate, then the delivery.
6. Only then say it, with the evidence next to it. In Ellipix: `work_submit` with one evidence per acceptance criterion (link, file hash, test, screenshot, text). No evidence → the item waits for review; that is correct.

| Claim | Enough | Not enough |
|---|---|---|
| Video ready | ffprobe length/size + 3 extracted frames + loudness | "render finished" |
| Code works | test/command output, no errors | "I wrote it, it should work" |
| Page fixed | browser screenshot + clean console | "I saved the file" |
| Bug gone | the failing step repeated, now passes | "I applied the fix" |
| Install done | doctor / version command output | "the installer finished" |
| Research right | source link opened, date/number read | "the agent said so" |

Warning words (stop if you write them without evidence): "probably", "should", "most likely works", "all good".
No evidence possible? Write "done, **not verified**, because ...".

## B. When something breaks
1. **Stop guessing.** Reproduce the error first (same input, step by step). Can't reproduce → collect facts, don't fix.
2. **Read the error exactly.** Search `<memory>/LESSONS.md` and call `repair_match` with the message: has this happened before?
3. **Compare with a working state:** when did it work, what changed?
4. **One hypothesis** ("X because Y"), tested with the smallest change. Never change several things at once.
5. **Fix + evidence (section A).**
6. **Rule of 3:** three hypothesis-based changes failed → no fourth. Question the approach; show the user one screen: tried, learned, 2-3 options (`interrogate` format).

## C. Learn
A new root cause → one line in `<memory>/LESSONS.md` (symptom → cause → prevention). Use the `learn-from-work` skill.

## Never
- "Done", "fixed", "ready" without evidence.
- Fix before reproducing; several changes at once; hide a failed fix.
