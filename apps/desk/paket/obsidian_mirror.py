"""Obsidian mirror (optional, off by default): a one-way copy of the Ellipix desk data into the user's vault.

Writes only <vault>/Ellipix/. Never deletes and never touches a note it did not write: a file is overwritten only
when it starts with the mirror marker. The desk stays the source; the mirror is rewritten on every run.

  python obsidian_mirror.py --data <desk data folder> --vault <Obsidian vault> [--memory ~/.ellipix/memory]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

MARK = "<!-- ellipix-mirror -->"
LEGACY_MARK = "<!-- rotahq-mirror -->"  # a mirror file written before the rename is still ours
HEADER = MARK + "\n> Auto mirror from Ellipix. Edit in Ellipix; this file is rewritten on the next mirror run.\n"
STAGES = ["Idea", "Research", "Choice", "Design", "One sample", "Production", "Review", "Publish", "Result", "Lesson"]
REPORT_NAME = re.compile(r"\d{4}-\d{2}-\d{2}.*\.md")


def safe(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|#^\[\]]+', " ", str(name)).strip()[:120] or "untitled"


def load(data: Path, name: str) -> list[dict[str, Any]]:
    path = data / "veri" / f"{name}.json"
    if not path.is_file():
        return []
    value = json.loads(path.read_text(encoding="utf-8"))
    return value if isinstance(value, list) else []


def write(path: Path, text: str) -> bool:
    """Write a new file or one of our own mirror files; a user's note is skipped (False)."""
    if path.exists() and not path.read_text(encoding="utf-8", errors="replace").startswith((MARK, LEGACY_MARK)):
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def mirror(data: Path, vault: Path, memory: Path | None = None) -> dict[str, Any]:
    if not vault.is_dir():
        raise SystemExit(f"Vault folder not found: {vault}")
    root = vault / "Ellipix"
    cards, projects = load(data, "depo"), load(data, "projeler")
    by_id = {p.get("id"): p for p in projects}
    written, skipped = 0, []

    def put(rel: str, text: str) -> None:
        nonlocal written
        if write(root / rel, text):
            written += 1
        else:
            skipped.append(rel)

    def card_name(c: dict[str, Any]) -> str:
        return safe(f"{c.get('ad', '')} ({c.get('id', '')})")

    for c in cards:
        lines = [
            MARK,
            "---",
            f"id: {c.get('id', '')}",
            f'category: "{c.get("kategori", "")}"',
            f"status: {c.get('durum', '')}",
            "---",
        ]
        lines += [
            HEADER,
            f"# {c.get('ad', '')}",
            "",
            f"**Status:** {c.get('durum', '')} - **Category:** {c.get('kategori', '')}",
        ]
        if c.get("link"):
            lines += ["", f"**Link:** {c['link']}"]
        lines += ["", "## What for", str(c.get("ne_icin", ""))]
        linked = [by_id[i] for i in str(c.get("proje", "")).split(",") if i in by_id]
        if linked:
            lines += ["", "## Projects"] + [f"- [[{safe(p.get('ad', ''))}]]" for p in linked]
        put(f"Knowledge/{card_name(c)}.md", "\n".join(lines) + "\n")

    for p in projects:
        stage = int(p.get("asama", 1) or 1)
        lines = [HEADER, f"# {safe(p.get('ad', ''))}", ""]
        lines += [f"**Status:** {p.get('durum', '')} - **Stage:** {stage} {STAGES[max(1, min(stage, 10)) - 1]}"]
        lines += ["", str(p.get("amac", "")), "", f"**Success measure:** {p.get('olcut', '')}", "", "## Steps"]
        for s in p.get("adimlar", []):
            who = "you" if s.get("kim") == "sen" else "agent"
            lines.append(f"- [{'x' if s.get('yapildi') else ' '}] {s.get('metin', '')} ({who})")
        notes = p.get("notlar", [])[-10:]
        if notes:
            lines += ["", "## Latest notes"]
            lines += [
                f"- {str(n.get('tarih', ''))[:16]} - {n.get('yazan', '')}: {str(n.get('metin', ''))[:300]}"
                for n in notes
            ]
        put(f"Projects/{safe(p.get('ad', ''))}.md", "\n".join(lines) + "\n")

    reports_dir = data / "raporlar"
    reports = sorted((f for f in reports_dir.glob("*.md") if REPORT_NAME.fullmatch(f.name)), reverse=True)[:30]
    for f in reports:
        put(f"Radar/{f.name}", HEADER + f.read_text(encoding="utf-8", errors="replace"))

    mem = []
    if memory and memory.is_dir():
        for f in sorted(memory.glob("*.md")):
            put(f"Memory/{f.name}", HEADER + f.read_text(encoding="utf-8", errors="replace"))
            mem.append(f.name)

    index = [HEADER, "# Ellipix", "", "## Projects"]
    index += [f"- [[{safe(p.get('ad', ''))}]] - {p.get('durum', '')}" for p in projects]
    index += ["", f"## Knowledge ({len(cards)})"] + [f"- [[{card_name(c)}]]" for c in cards]
    index += ["", "## Radar"] + [f"- [[{f.stem}]]" for f in reports]
    if mem:
        index += ["", "## Memory"] + [f"- [[{Path(m).stem}]]" for m in mem]
    put("Ellipix.md", "\n".join(index) + "\n")
    return {
        "folder": str(root),
        "written": written,
        "projects": len(projects),
        "knowledge": len(cards),
        "reports": len(reports),
        "memory": len(mem),
        "skipped_user_notes": skipped[:20],
        "is_obsidian_vault": (vault / ".obsidian").is_dir(),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="One-way Ellipix -> Obsidian mirror")
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--vault", type=Path, required=True)
    ap.add_argument("--memory", type=Path)
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(mirror(a.data, a.vault, a.memory), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
