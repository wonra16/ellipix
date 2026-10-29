---
name: free-tools-production
description: Example skill (adapt it). Use for a short film, character video or ad made by hand with free tools. Story first, then design kit, character card, shot list from the voice track and prompts per tool; the person generates, we cut, sound and finish.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "example"
  rota-trust: "markdown_only"
---

# Production with free tools (example)

> **TR:** Örnek beceri: ücretli platforma bağlı kalmadan, sırayı biz yöneterek yapım: hikâye → tasarım kiti → karakter kartı → sesten plan listesi → her araca uygun istem → kişi ücretsiz araçta üretir → kurgu ve ses bizde.

## 0. Order (never skipped)
Story (use `story-and-feeling`) → each character's WHY (what they want, why they act so; nobody is bad without a reason) → draft text + fresh-ear test → visual and sound plan → prompts → production. The timeline comes from the voice track, so the voice comes first.

## 1. Design kit (prevents the "AI look")
`kit/DESIGN-KIT.md`: visual language in one sentence + 2 real-world references (no empty words like "epic, cinematic") · 5-7 colours with names and the time of light · an explicit avoid list (purple-blue gradients, centred symmetric compositions, plastic 3D, glossy skin, random bokeh, text or watermarks, extra fingers, uncanny faces) · each character: clothes + 1 fixed marker · camera language: one movement idea per shot.

## 2. Character and place card
Stylised work: one card is enough. Realistic, many-angle work: a reference sheet per character ("no text, no labels"). Never a real person's face or voice.

## 3. Shot list (from the voice track)
`kit/SHOTS.md`: shot no · seconds · narration line · [Frame] prompt · [Motion] prompt · transition (start + end frame if needed) · tool · sound/FX and what you see with it. Don't move to video before the frame is liked; risky hands/faces → silhouette, from behind, tight crop.

## 4. Tool choice (free first; limits change, the person checks their own accounts)
Frames: an image model with reference upload. Frame-to-video: tools with a free daily credit, "start image" + a short motion prompt, sound off. A morph between two states: a tool that supports start and end frames. Local and free: ComfyUI with a small video model (slow, for short loops). Paid tools only for a critical shot and only with the person's yes.
Prompt shape everywhere: [Frame] = scene + character (from the card) + light with its source + composition + STYLE block; [Motion] = one action + one camera move + feeling + "keep the style, no text".

## 5. Gate before any prompt goes to the person
- [ ] story passed the fresh-ear test; hook (first 2 s) and ending (≤3 s) written
- [ ] character card approved
- [ ] every shot has a tool, frame + motion prompt, sound/FX
- [ ] the voice text was listened to word by word
- [ ] differs from the last piece on 2 axes

## 6. The person's production, then ours
Files `production/F01.png…`, `P01.mp4…` by shot number, 2-3 tries each. We cut (who speaks is on screen; the gesture lands with the voice break), add titles in the edit (never drawn by the image model), music and sound, loudness about -14 LUFS. Sharing text: the film carries no lesson sentence; the caption holds one short call and ONE question for the viewer's own memory; say plainly which parts are AI.
