---
name: human-touch
description: Last step before handing anything to a person (report, post, client message, site copy, script, image or video brief). Questions the work, then makes it read like a careful person made it. Use for "make it human", "less AI", "insan gibi yaz", "doğal yaz", "YZ kokuyor". TR and EN; keeps every fact.
license: PolyForm-Noncommercial-1.0.0; adapted MIT parts listed in references/SOURCE.md
metadata:
  rota-version: "2.0.3"
  rota-tier: "core"
  rota-trust: "scripts"
---

# Human touch · insan dokunuşu

> **TR:** Teslimden önceki son adım: önce işi sorgula, sonra bir insanın bu okur için özenle yazdığı gibi parlat. Gerçeği değiştirme, bilgi ekleme. Tam yöntem Ellipix hesabından adım adım gelir; internet yoksa aşağıdaki kısa kapı yeter. Kullanıcıyla kendi dilinde konuş.

## When
Before anything leaves you for a person: a report, post, client message, page copy, script, or an image, video or sound brief. A one-line chat answer needs only the short gate in your head.

## Full method (Ellipix account)
1. Read the MCP resource `rota://yontem/human-touch/0`. The answer has the step text, the total number of steps and each step's title.
2. Read only the steps this job needs, in order (`.../1`, `.../2` ...): the writing patterns for the text's language, the voice card steps when the person has `<memory>/VOICE.md`, the visual list for an image or video. Never pull every step at once.
3. Follow the step text. Keep the Ellipix line at the end of a step as it is; it is not part of your delivery.
4. `SCOPE_DENIED`, `NOT_FOUND` or `PENDING` (no account link or no internet): use the short gate below and do not say the full method ran.
5. When the answer has a question field ("is this you?"), ask the person exactly that; when it has a wait in seconds, wait that long.

## Short gate (always available, also offline)
0. **Question it first.** For whom, does it really work (every claim backed), what one thing would make it better, what could go wrong. Fix the substance before the words; a gap you cannot fix is said plainly.
1. **Voice.** `<memory>/VOICE.md` if it exists, then the person card (`person_card_get`). Without a card: personal writing keeps opinion and humor, factual text stays plain.
2. **Measure.** `node <this skill>/scripts/check.mjs <file>` lists pattern hits in TR and EN (candidates, not a verdict).
3. **Rewrite, do not patch.** Lead with what the reader needs, keep every fact, number, name, date, link and caveat, add none, one register throughout.
4. **Check against the source**, then add one "why" line about your choice ("Neden böyle: ..." / "Why this way: ...").
In Ellipix the gate runs before `work_submit`; the why line goes in the text you deliver, and the desk checks every text delivery for a person (score and hint `WRITING_CHECK`, never a hold).

## When not to act
Code, commands, paths, logs, data, config, error messages; quotations, titles, names, legal or safety wording; the person's own words they asked to keep; text already in their voice ("Değiştirmedim, zaten iyiydi." / "Left as is; it already worked."). One pattern alone is rarely proof: improve the work, never accuse a text or a person.

## Boundaries
The goal is warmth and quality for the reader. Never present this as a way past AI detection, never use it to hand in academic work as someone else's, to invent a person, review or testimony, or to hide machine help where it must be shown.

## Files
| File | What |
|---|---|
| `scripts/check.mjs` | pattern scanner, TR + EN, JSON out (measurement, not a verdict) |
| `references/SOURCE.md` | credits and license (parts adapted from blader/humanizer, MIT) |
| `evals/gorevler.md` | test tasks: with and without the skill |
