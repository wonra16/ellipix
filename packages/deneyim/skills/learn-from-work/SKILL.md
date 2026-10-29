---
name: learn-from-work
description: Turn corrections and surprises into lessons so a mistake does not repeat. Use when the user corrects you ("no", "wrong", "hayır", "yanlış"), a fix took more than one try, a job closes, and weekly. Writes lessons to the memory folder; only proposes rules and person-card lines.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Learn from work

> **TR:** Sürprizi ve düzeltmeyi kalıcı derse çevir: belirti → neden → önlem. Ders hafıza klasörüne yazılır, tekrar eden kalıp kural önerisi olur; kuralı kullanıcı onaylar. Tercih bildiren düzeltme kişi kartına öneri olur ("Seni şöyle tanıdım, kartına ekleyeyim mi?"); kart yalnız "evet"le yazılır. Aynı hata ikinci kez yaşanmasın. Kullanıcıyla kendi dilinde konuş.

## Memory folder (`<memory>`)
`<memory>` is the folder the Ellipix session start note names ("Memory folder: …"; inside the person's Ellipix data folder, `hafiza`). The person card in it changes only through `person_card_propose`.
| File | What goes in | Who reads it |
|---|---|---|
| `INDEX.md` | one line per memory file, newest first (max 40 lines) | you, at session start |
| `PERSON.md` | how the user works and talks (from `get-to-know`) | you, every session |
| `DECISIONS.md` | every decision: date · decision · who · why · status ("replaced by #N", never deleted) | you, before planning |
| `LESSONS.md` | symptom → cause → prevention, with a tag (field, tool) | you, before a job and when something breaks |
| `checklists/<field>.md` | short checklist per field, built from lessons (template: `CHECKLIST.md`) | you, at kickoff |
| `corrections.jsonl` | the user's correction sentences, captured by the optional hook | this skill |
| `card-proposals.jsonl` | proposed card lines and the person's answers (append-only) | Ellipix › How I know you |
| `PERSON.archive.md` | card lines the person forgot or edited (never deleted) | the person |

## When a correction or surprise happens
1. Fix the problem first (with `proof-gate`).
2. Write **one** lesson line in `LESSONS.md`: `- [tag] symptom → cause → prevention (date)`. Make it general ("check the platform's current size rule before rendering"), not a story.
3. Same tag already has a lesson? Then it happened twice: propose a **rule** to the user (one sentence: what it does, what happens if it is off). Rules live in the app (Rules and lessons); you only propose, the user approves.
4. A decision was made → one row in `DECISIONS.md`. A decision replaced an older one → mark the old row "replaced by #N"; never delete.

## Weekly (or when the `weekly-review` agent runs)
- Read `corrections.jsonl` since last week; turn each unhandled correction into a lesson or mark it "no lesson".
  A correction that states a preference also becomes a person-card proposal (see "Person card" below).
- Merge duplicate lessons, mark lessons older than 90 days without use as "old?"; build or update `checklists/<field>.md` from lessons that repeat.
- Keep `INDEX.md` short and current.

## Person card: from correction to card, only with a yes
A correction that says how the person likes to work ("always plain words", "ask me before you pick music", "no English
terms") is a **preference**: it belongs on the person card, not only in `LESSONS.md`. A one-off fix ("wrong file") is not.
1. **In chat, the person is here:** ask in their language, one sentence: "This is how I got to know you: <line>. Add it to
   your card?" ("Seni şöyle tanıdım: <satır>. Kartına ekleyeyim mi?"). Only on a clear yes add `- <line> (date)` under
   `## Learned` in `PERSON.md`. No answer or "no" = nothing is written.
2. **Weekly, or the person is away:** do not touch `PERSON.md`. Write a proposal instead: MCP `person_card_propose`
   (text, why, kind) when the Ellipix tool is there, otherwise append one line to `card-proposals.jsonl`:
   `{"id": "cp<ms>", "time": "<ISO>", "text": "<line>", "why": "<the corrections>", "kind": "correction", "from": "weekly-review"}`.
   The person answers in Ellipix › How I know you.

**Layers (the card stays one screen):**
- The card holds at most ~1,500 characters (what the session hook passes). Full? Propose which old line to forget; never trim on your own.
- A lesson tag seen **3 times** is a habit: propose it for the card (Ellipix also shows this proposal by itself).
- A card line that newer corrections contradict: mark it ` (old?)` at the end of the line and say so. Never delete it;
  the person keeps it ("still true"), edits it or forgets it (forgotten lines go to `PERSON.archive.md`).
- Read the card with `person_card_get` (or the file) before planning; it is how the person wants to be treated.

## Never
- Write keys, passwords or other people's personal data into memory.
- Change a rule, the user's settings or their files without a yes.
- Delete memory: mark it old or replaced instead.
