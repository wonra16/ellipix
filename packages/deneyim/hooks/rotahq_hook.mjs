#!/usr/bin/env node
// Bridge from before the rename (RotaHQ -> Ellipix): agent hooks written by 0.3.x run <home>/bin/rotahq_hook.mjs;
// the hook is ellipix_hook.mjs now. Kept until every hook entry is rewritten (connect writes the new name).
import { main } from "./ellipix_hook.mjs";

const chunks = [];
for await (const c of process.stdin) chunks.push(c);
const out = await main(process.argv[2], Buffer.concat(chunks).toString("utf8"));
if (out) process.stdout.write(out);
