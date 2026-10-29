---
name: job-kickoff
description: Kickoff for a NEW job or project. Use when the user brings a new job, order or idea ("make a video for X", "they want a logo", "campaign", "yeni iş", "şunu yapalım") or a new Ellipix project appears. Brief, skill check, pre-mortem, then a plan with acceptance criteria. Aim high.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Job kickoff

> **TR:** Yeni iş açılışı: önce brif, sonra yetkinlik kontrolü (azsa uzmanlaşma sprinti), ön-ölüm, kabul ölçütlü plan, karar kapısı. Hedef her zaman en iyisi; mantık her adımda sorgulanır. Kullanıcıyla kendi dilinde konuş.

## Steps
1. **Open the project** in Ellipix (the user does it in the app, or you write the dream with `plan_create` after `next_action` asks you to). Never approve a plan yourself: approval is the user's.
2. **Fill the brief** (goal · feeling · audience · format and length · platform · deadline · budget · what to ask the client · references · success measure · risks). Fill what you know; ask the rest with `interrogate` (rounds, options, recommendation). Questions only the user can decide go to the user as decision questions (`human_ask`), each with your recommendation. Messages to a client are sent by the user, never by you.
3. **Research (parallel, small):** audience and platform rules (official, current) · the best 5 examples and why they work · the technical route with the tools at hand · for big jobs, `devils-advocate`: "why will this turn out bad?". Use the `researcher` agent with one lens each. 1-2 agents are enough for small jobs.
4. **Skill check:** compare the level the job needs with the level shown in past work (`<memory>/LESSONS.md`, `CHECKLIST.md` files). Low → **skill sprint first:** take 3-5 references apart frame by frame, do a small exercise, let `fresh-eyes` review it, write what you learned as a checklist in memory.
5. **Pre-mortem (always; 5 minutes for small jobs):** "Three months later this failed and the feeling did not land. Why?" Write 5 reasons yourself, then search the lessons and checklists for the job's tags. For big jobs add at least 2 of: reverse thinking (how would we ruin it?), red team, part-by-part failure, chain failure. One prevention and one owner (you or the user) per reason; preventions go into the plan and the acceptance criteria.
6. **Plan:** stages as work items (who does it · how long · "done when ..."). An item without acceptance criteria is not assigned.
7. **Decision gate:** one screen to the user: brief, skill, plan, risks. "Go / go with conditions / no" is the user's call.

## Ask at every step
- Is this really the goal? Is there a better way?
- How would the best studio do this, and how do we beat it?
- After this job, what will the system have learned?

## Never
- Start production without a brief and a skill check.
- Skip taking references apart because "we know this".
- Send anything outside without the user's yes.
