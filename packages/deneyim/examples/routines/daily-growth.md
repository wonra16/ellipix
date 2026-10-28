# Example routine · Daily growth (every day, early afternoon; up to 45 minutes)
> TR: Örnek rutin "günlük gelişim": dünün düzeltmelerini derse çevir, bir kartı derinleştir, bir engeli çöz.

Prompt for the agent:
1. Read `~/.ellipix/memory/corrections.jsonl` entries since yesterday; run the `learn-from-work` skill on each (lesson or "no lesson").
2. Pick one waiting item with the highest value × lowest cost; do one real step with evidence (`proof-gate`).
3. One blocker from the stuck list: try 3 different ways, write each in one line; if only the person can unblock it, ask with one concrete action.
4. Weekly (the person's chosen day): also run `ellipix-weekly-review`.
5. Note: what was done, evidence, what you propose for tomorrow.
