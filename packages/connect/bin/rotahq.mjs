#!/usr/bin/env node
// Bridge from before the rename (RotaHQ -> Ellipix): agent entries written by 0.3.x run <home>/bin/rotahq.mjs;
// the launcher is ellipix.mjs now. Kept until every entry is rewritten (connect, or Repair, writes the new name).
import { run } from "./ellipix.mjs";

run();
