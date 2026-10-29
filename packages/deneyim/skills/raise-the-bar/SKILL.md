---
name: raise-the-bar
description: Make a job, prompt or plan better than its first size. Use when the user says "raise the bar", "be more ambitious", "what would a master do", "premium version", "çıtayı yükselt", before an important sub-agent brief and before a kickoff plan. Light mode for small quick jobs.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Raise the bar

> **TR:** İşi yazıldığı boyutta bırakma: hedef merdiveni, alanın en iyisinin yöntemi, dış hakem. Daha iyi, daha büyük değil. Küçük işte tek satır öneri. Kullanıcıyla kendi dilinde konuş.
> Ideas adapted from Felix Rieseberg (Anthropic), "How to be more ambitious" (2026) and robonuggets/be-ambitious (MIT). Text is ours.

## Pick the mode first
- **Light** (small, quick, one file; "quickly" was said): no table. Do the job; add at most one line: "The premium version would be: ...; want it?" Scope does not grow.
- **Full** (client work, something shared, product, system decision): everything below.

## Golden rules
1. **Better, not bigger.** New deliverables or side features are not raising the bar.
2. **Take the master's method, not their vocabulary.** "Cinematic" is a word; measured colour, shot length and J/L cuts are the method.
3. **An outside judge decides.** Never grade your own work: measurement, test, blind comparison, the `fresh-eyes` agent, the user's choice, real numbers after 48 h. No judge, no step.
4. **Hard targets are fine; results are reported honestly.** A missed hard target with the real number is a good result; a polished story is not.
5. **No access, no invention.** Name the missing data or tool and what it would unlock.

## Three directions (most jobs need 1-2)
| Direction | Fits | Skip |
|---|---|---|
| **Height** | the job serves an outcome (views, sales, system growth) | pure art piece |
| **Depth** | the job must be really good (client, shared, product) | throwaway trial |
| **Breadth** | the result should touch people, or the field ran out of ideas | one-right-answer fix |

**Height, a 3-step ladder** ("after this, what should happen?"): (1) don't just fill, understand: what changed, why, what to do; (2) get to decisions: the 3 most urgent choices with pros/cons; (3) change the ritual: a lasting routine (skill, scheduled job, rule) that serves the job's reason better, with evidence from past work. No judge for a step → go one down. New kind of job → step 3 is proposed as a trial with a judge and a time box.

**Depth, like the field's best:** Who does this best (name + example; unknown → "to be researched", never invent)? What raw material do they use? Which method and tool? What proves it is right?

**Breadth:** which other field's master should look at this? Apply one method from 1-2 fields.

## Output (short, shown to the user)
```
Raise the bar · <job>
Direction(s): ...
Ladder: 1) ... 2) ... 3) ...  → I suggest step N (judge: ...)
Master's method: <who> · raw material · tool · judge
Other field: <field> → <method>
Missing access: ... (what it unlocks)
Rewritten prompt/plan: ...
```
Then **one question** in `interrogate` format to pick the step. No answer → default **step 2**. The user has the last word.

## Never
- Inflate scope, claim "better" without a judge, or invent sources, tools or results.
