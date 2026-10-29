---
name: card-handoff
description: Take an Ellipix card as a work package, or hand it on. Use when you claim a work item, get one from the canvas, when the package names a skill, or when you are stuck and must pass the work ("devret", "hand off", "kartı al"). Goal, feeling, acceptance, context, permissions, lease. Not for chat.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.4"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Card handoff · a card is a work package

> **TR:** Tuvaldeki bir kart sana iş paketi olarak gelir: hedef, his, kabul ölçütü, kısa bağlam, hangi beceri, izinler, kira. Önce paketi oku, eksikse sor, sonra yap. Takılırsan kartı kanıtıyla devret; kimseyle döngüye girme. Kullanıcıyla kendi dilinde konuş.

## 1. Read the package first
A claimed card comes as one package (`references/work-package.schema.json`):

| Field | What you do with it |
|---|---|
| hedef (goal) | one sentence; your work answers it, nothing more |
| his (feeling) | what the viewer or reader should feel; check the result against it |
| kabul (acceptance) | one piece of evidence per line in `work_submit` |
| kanit_turu | the kind of evidence asked for (file, image, test, link) |
| baglam (context) | a summary of at most 1,500 tokens, files, the canvas frame. Read it; fetch more with `item_get` only when needed |
| skill_hint | skills Ellipix suggests, as name@version. Load each one you have before you start; say if one is missing |
| izin (permissions) | read / do work / send outside, each allowed, ask first or off. "Ask first" means `human_ask` before that action |
| kira (lease) | your hold on the card and when it ends. Renew with `work_claim` before it runs out |
| cikti_yeri | where the result goes |

A field is missing or unclear: ask once with `human_ask` (kind decision, 2-4 options, your pick first). Do not guess the goal.

## 2. Claim, work, deliver
1. `work_claim` with `action: "claim"` and the `paths` you will touch. A conflict means another agent holds it: **do not retry**. Pick another item or tell the person.
2. Renew long work with `action: "renew"`; release with `action: "release"` when you stop without finishing.
3. Finish with `work_submit`: the `lease_id`, and `evidence` with one item per acceptance line.

## 3. Hand it on (when you are stuck or it needs another hand)
After three failed tries on the same step, or when the job needs a stronger agent or a human: `work_handoff` with
`summary` (where it stands), `tried` (what you did and what happened), `open_questions`, `suggested_next`.
- Never hand off to yourself, and never to someone who is waiting on you (that is a loop).
- Several unread handoffs to the same receiver become one.
- Approval, decisions and publishing are always the person's. You cannot approve your own plan.
