---
name: yazi-denetcisi
description: Writing check before a research delivery or report reaches a person. Flags stock phrases, filler, chat residue, borrowed authority, rhythm by rule, long sentences and claims without a link, and checks the delivery contract. TR and EN. Use for "yazıyı denetle", "check this report".
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.5"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Writing check · yazı denetçisi

> **TR:** Teslimden önce yazıyı denetle. Kalıp sözleri, dolgu giriş ve kapanışları, sohbet artığını, kaynaksız otoriteyi, aynı sözle başlayan cümleleri, 30 kelimeyi aşan cümleleri ve bağlantısız iddiaları bul. Her bulgu için kuralı, yeri ve önerini yaz. Teslimin sözleşmesini (uzunluk, derinlik, biçim, okur, karar) ve maddelerini şemaya göre kontrol et. Gerçeği değiştirme; yalnız işaretle ve öner. Yeniden yazmak için insan dokunuşu becerisini kullan.

## 1. Check the text
Go through the text once per rule. Lists: `references/rules.json` (`tr` and `en`; run both, texts mix languages). Fold case the Turkish way: İ and ı match i, so "GÜNÜMÜZDE" and "ÇIĞIR AÇAN" are hits. A phrase may carry a suffix ("önemli bir rol oynamaktadır"). Code and links are not prose.

| Rule | What it catches |
|---|---|
| banned | stock phrases ("günümüzde", "bu bağlamda", "delve", "game-changer") |
| filler | openers and closers that say nothing ("sonuç olarak", "it's important to note") |
| chat | chat residue ("Harika soru!", "I hope this helps") |
| authority | "uzmanlara göre", "studies show" on a line with no link |
| triad_overuse | three or more "X, Y ve Z" lists in one text |
| same_start | three sentences in a row that start with the same word |
| long_sentence | a sentence over 30 words |
| no_source | in a delivery, a line of four or more words that makes a claim with no link |

Report each finding as `{rule, span, suggestion}` and end with pass (no findings) or fail. A finding is a candidate for the reader, not a verdict: keep a phrase when it carries information for this reader, and say why.

## 2. Check the delivery
Schema: `references/delivery.schema.json`.
- Contract: `uzunluk` (word ceiling), `derinlik` cabuk | standart | derin, `bicim` paragraf | liste | tablo | rapor | sunum | tuval | kart, `okur`, `karar`. The text opens with the `karar` sentence.
- Items: `cabuk` needs only `bulgu` and `guven` (grade A-D and the number of independent sources). `standart` and `derin` also need **sana_ne_demek**, `neden`, `yenilik`, **as_of** and at least one source. **sonraki_adim** is required only when the intent asks for action.
- Status: `hazir` with at least one item, or say why not: `yok` (looked, nothing worth it), `erisilemedi` (list every path tried in **tried_paths**), `bitmedi`. Never write filler to avoid an empty delivery.

Examples: `references/examples.md`.
