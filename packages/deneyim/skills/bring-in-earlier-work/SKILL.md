---
name: bring-in-earlier-work
description: Bring the user's earlier, scattered work into Ellipix. Use when the user picks an old folder or says "I have old projects", "organize", "import my work", "eski işlerim var". Read-only scan, plan, yes, then link or copy. Never move, rename or delete the originals.
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "1.0.2"
  rota-tier: "core"
  rota-trust: "markdown_only"
---

# Bring in earlier work

> **TR:** Kullanıcının eski, dağınık işlerini Ellipix düzenine getir. Önce yalnız oku, düzen öner, onay al, sonra BAĞLA ya da KOPYALA. Taşıma, yeniden adlandırma, silme yok; asıl dosyalar yerinde kalır.
> Idea adapted from Composio's file-organizer (MIT), with its delete step removed.

## 1. Scan (read-only)
- Only the folder the user picked; nothing is ever written into it. If the app offers folder indexing (Settings › Work folder), use it; otherwise list it with your own read-only file tools.
- Big folder? Say the size first ("8,200 files, 210 GB; the scan takes a few minutes, go on?").
- **Sensitive files** (names with password, secret, token, wallet, `.env`, `.key`, `.pem`, `.kdbx` ...): count them, show only "N sensitive files skipped" and their names, **never copy or open them**, even if asked. Suggest a password manager.
- **Personal or client data** (client lists, contracts, invoices, photos of people): mark "personal data"; don't open or describe it; never send it anywhere.

## 2. Show a plan (one screen)
```
Found: 9 project candidates · 1,240 videos · 3,100 images · 3 sensitive files skipped
Plan:
  "2023_Wedding_A"   → project "Wedding A 2023"   · link (4.2 GB)
  "tiktok edits"     → project "TikTok edits"     · copy (180 MB)
  "New folder (3)"   → not sorted (I can't tell)
Method: a) LINK (no space, Ellipix knows the path)  b) COPY (into your work folder)  c) list only
```
- Ask names and grouping in `interrogate` format. Unsure → **"not sorted"**, never into a project by guess.
- Recommend LINK above ~500 MB.

## 3. Apply (only after a yes)
- LINK: create the project (`work_create` or in the app) and a note with the original path. Nothing is copied.
- COPY: into the work folder only, never over an existing file; check free disk first (size + 15%, at least 2 GB); if it doesn't fit, offer LINK.
- **Try one first,** show it, get a yes, then the rest. Running it again must be safe.

## 4. Proof and close
Report: projects created, files copied, files skipped (already there / sensitive), and **0 changed files in the original folder**. Then ask which unfinished project to continue (with a recommendation).

## Never
- Move, rename or delete anything in the original folder; look or write outside the picked folder and the work folder.
- Copy sensitive files, open personal data, send file contents anywhere, or act without a yes.
