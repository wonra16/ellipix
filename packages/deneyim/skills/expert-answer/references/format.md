# Expertise reference format

One JSON file per expertise in `expertise/`. Adding a field of work = adding a file; the checker reads every file.

| Field | What it holds |
|---|---|
| `id`, `tr`, `en` | short id and the field's name in both languages |
| `triggers` | a regular expression (lower case, Turkish letters folded: ç→c, ğ→g, ı→i, ö→o, ş→s, ü→u) that says a request belongs here |
| "first_source" | `false` for production work (an invitation, an edit, a speed-up): no first-source hunt. The trail search opens only for trend, news, claim and tool-release questions, whatever the field (#388) |
| `sources[]` | the trusted **source class** of the field: `{class, why}`. Where people who do this work look, not what ranks first on a search page |
| "default_answer" | what the popular, first-idea answer does (one sentence) |
| "expert_answer" | what someone who does this work would do (one or two sentences) |
| `traps[]` | **novice traps**: `{id, tr, en, when?, unless, why}`. The trap fires when `when` is in the answer (or there is no `when`, meaning a missing step) and none of the `unless` signs is |
| "expert_moves" | a regular expression of the signs of the expert path; the answer needs 2 or more and no trap to count as the expert answer |
| "blind_test" | `{judge, question}`: who compares the default and the expert answer without knowing which is which, on which question. A pack is not "ready" until the expert answer wins this test |

Rules for a new file:
- Every trap has a `why` a person can check, with a number when there is one (3 mm, 300 ppi, -14 LUFS).
- `sources` names classes, never one company's blog as the only truth.
- Write it from the work itself (manuals, specs, practitioners); no text copied from a source with a license that does not allow it.
