#!/usr/bin/env node
// Example status line for Claude Code (adapt it): shows the agent pack state and this week's lessons from local memory.
// settings.json: "statusLine": {"type": "command", "command": "node ~/.ellipix/tools/statusline.mjs"}
import { existsSync, readFileSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
// ELLIPIX_* settings; the ROTAHQ_* names from before the rename still count when the new one is not set
for (const [k, v] of Object.entries(process.env)) if (k.startsWith("ROTAHQ_") && process.env[`ELLIPIX_${k.slice(7)}`] === undefined) process.env[`ELLIPIX_${k.slice(7)}`] = v;

// ~/.ellipix/<rel>, or the same file still in ~/.rotahq on an install from before the rename
const dot = (...rel) => { if (process.env.ELLIPIX_DIR) return join(process.env.ELLIPIX_DIR, ...rel); const now = join(homedir(), ".ellipix", ...rel), old = join(homedir(), ".rotahq", ...rel); return existsSync(now) || !existsSync(old) ? now : old; };
const lessons = dot("memory", "LESSONS.md");
const week = Date.now() - 7 * 86400000;
let count = 0;
if (existsSync(lessons)) {
  for (const m of readFileSync(lessons, "utf8").matchAll(/\((\d{4}-\d{2}-\d{2})\)\s*$/gm)) if (Date.parse(m[1]) >= week) count++;
}
const pack = existsSync(dot("receipt-claude-code.json")) ? "pack on" : "pack off";
const fresh = existsSync(lessons) && Date.now() - statSync(lessons).mtimeMs < 86400000 ? " · learned today" : "";
process.stdout.write(`Ellipix · ${pack} · ${count} lessons this week${fresh}`);
