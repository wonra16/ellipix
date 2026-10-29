---
name: ai-voice
description: Example skill (adapt it). Use when making an AI voice-over with feeling (narrator, character, whisper, letter, ad voice) in any language. Model choice by blind test, the right direction format per model, text written for the ear, sentence-by-sentence takes. Uses the person's own keys.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "example"
  rota-trust: "markdown_only"
---

# AI voice-over (example)

> **TR:** Örnek beceri: duygulu YZ seslendirme. Model kör testle seçilir; yönerge metne yazılmaz; metin kulak için yazılır; cümle cümle, her cümleden 2-3 deneme. Anahtar kullanıcının kendisinde.

## Golden rules
1. **Direction never goes inside the spoken text.** Each model has its own field (for example a PERFORMANCE / TRANSCRIPT split, a bracket style note, or an instructions field). Read the model's official examples first (preflight skill).
2. **Write the direction in English**; many models ignore or mistranslate other languages there.
3. **A scene, not a word:** not "whisper" but "just above a whisper, breathy, very low volume, alone at night, close to the microphone". Words like "quiet, flat, monotone" kill feeling; "elderly, trembling" tends to sound fake.
4. **Write for the ear:** short sentences, comma = breath, "..." = pause (1-2 per sentence at most), one sentence = one feeling.
5. **Sentence by sentence, 2-3 takes each,** pick the best. Never one long take.
6. **Lock the voice first:** a voice you liked in a test is a one-off; before mass production fix it (voice design / saved voice / the same reference) and reuse the same take for repeated lines.
7. **Two characters in one scene:** if the model supports multiple speakers, make the whole scene in one request so timbre and rhythm stay together.
8. **Blind test:** same sentences, random file names (X/Y/Z), the answer key in a separate file, the person ranks. Change the direction or the text before changing the model.
9. Free tiers rate-limit: wait between requests and retry on 429; don't inflate the number of sentences.

## Joining (no clicks)
Convert every piece to 48 kHz mono, 10-20 ms fade in and out on each piece (`afade=t=in:d=0.015`, `areverse,afade=t=in:d=0.02,areverse`), build silences with `anullsrc`, then join. Narration about -16 LUFS, music at least 10 LU below. Keep whispers dry.
