---
name: expert-answer
description: Answer the way a practitioner of the field would, not the popular default. Use for field work such as speeding up code or a rewrite in Rust, print design (invitations, posters), video editing. Names the novice trap and the trusted sources, keeps what worked as a note.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.3"
  rota-tier: "core"
  rota-trust: "scripts"
---

# Expert answer · uzmanın cevabı

> **TR:** Her istekte iki cevabı ayır: varsayılan cevap (en popüler, ilk akla gelen, arama sayfasında öne çıkan) ve uzmanın cevabı (o işi gerçekten yapanların seçtiği yol). Kişiye uzmanın cevabını önde ver; varsayılanın neden zayıf kaldığını tek cümleyle söyle. Davetiye ya da kurgu gibi üretim işinde ilk kaynak arama; yalnız trend, haber, iddia ve yeni araç sorularında iz sür. İşe yarayan öneriyi kaynağıyla not et, yaramayanı da "neden" ile. Kullanıcıyla kendi dilinde konuş.

## Why
Asked to "rewrite it in Rust to make it faster", most assistants start tuning the Python. Asked for an invitation, they pick a template in RGB. The person came for the answer a practitioner would give. The popular answer is what ranks; the expert answer is what holds up.

## Steps
1. **Which field?** `node <this skill>/scripts/check.mjs -` with stdin `{"request": "<the request>"}` gives `expertise` (best match first) and "first_source". No match: answer normally, still asking "what would someone who does this daily do?".
2. **Read the compass** of that field: `references/expertise/<id>.json`: trusted source classes, the default answer, the expert answer, the novice traps.
3. **First source only when it fits.** `first_source: true` (trend, news, claim, a new tool) → trail search with radar-research. Otherwise do not hunt for who said it first; go to the field's own sources (manuals, specs, release notes, practitioners).
4. **Draft, then check the draft:** `{"request": "...", "answer": "<your draft>"}` to the same script. `verdict: "default"` with `traps` → fix each trap in the substance (measure first, add bleed, set loudness), not with nicer words. A trap that does not apply here: say why in one line.
5. **Present:** the expert answer first. Then one line: "The usual answer would be X; it falls short because Y." Then the sources you used, by class.
6. **Keep what held.** When the person applied a suggestion and it worked, write one line with the learn-from-work skill: `- [expert:<id>] <suggestion> → held · source: <link> (date)`. When it did not: `→ did not hold, because …`. Next time, read these lines first and never suggest a failed one again.

## Pioneer loop (who was first and right)
For trend and news work: when you meet a topic, record who brought it up first: `node ~/.ellipix/tools/pioneer.mjs seen --topic "<topic>" --source "<site or person>" --url <link> --at <date>`. When it later proves true or false: `pioneer.mjs verdict --topic "<topic>" --right yes|no`. A source first and right on 3 or more topics is offered to the person once at the start of a session ("follow it?"); record the answer with `pioneer.mjs follow`. Score = first and right, never follower count.

## Measure (when a field is "ready")
Each field file has a "blind_test": the same question answered the default way and the expert way, shown to a real practitioner without labels. Until the expert answer wins, the field stays a draft.

## Files
| File | What |
|---|---|
| `references/format.md` | the expertise reference format (add a field = add a file) |
| `references/expertise/software-performance.json` | speed-up and rewrite work (the "rewrite in Rust" case) |
| `references/expertise/print-design.json` | invitations, cards, posters, brochures |
| `references/expertise/video-editing.json` | short video, ads, montage |
| `scripts/check.mjs` | which field, and default or expert answer (reads words, not meaning) |
