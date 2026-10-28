# Ellipix answers that are not "ok" · what each means and what you do

Every refusal carries `code`, a plain `message` and often "fix_hint" (read it first, it is written for you) and
`field` (the argument to correct). Tell the person in one plain sentence in their language what happened and what
you will do; never paste the code alone. Never look for a way around a refusal that protects the person.

| Code | What it means | What you do |
|---|---|---|
| `INVALID_INPUT` | An argument is wrong (type, length, an id that is not of this kind). | Fix the argument named in `field` as "fix_hint" says and call once more. Same refusal twice: stop and say what you tried. |
| `MISSING_FIELD` | A required argument is missing. | Add the argument named in `field`. |
| `NOT_FOUND` | The id does not exist here, or nothing can run the work yet (no agent, key or local model). | Check the id with `item_get` / `work_list`. If the answer carries `tarif`, give the person its steps (add a key, a local model, or connect their agent app); do not invent one. |
| `SCOPE_DENIED` | Not allowed for you here: the person's own step, outside network switched off, a role that cannot do it, a delivery route that runs only on the person's computer. | Say what you wanted to do in one sentence. "Outside network is off": the person turns it on in Settings or uses a local model; never switch it yourself. |
| `SCOPE_LOCKED` | Someone else is working in that folder, a later change would be overwritten, or a shot the person locked with a fix request. | Wait and try later, or pick other work. Never undo over a later change. A locked shot changes only through `fix_apply`. |
| `AGENT_CANNOT_APPROVE` | Approvals and decisions are the person's. | Ask with `human_ask` (decision or approval) and continue after their answer. |
| `TRUST_TOO_LOW` / `CAPABILITY_TOO_LOW` | Reserved: this connection is not trusted or able enough for the tool. | Tell the person; they raise the connection's level in Connections. |
| `PLAN_LIMIT` | The workspace is read-only (trial ended, backup copy, plan limit). Nothing was written. | Tell the person their workspace is read-only now; do not retry. |
| `LEASE_LOST` | You do not hold this work item (no claim, or the lease ran out). | `work_claim` it again (or `renew` in time on long work); if someone else holds it, pick other work. |
| `VERSION_CONFLICT` | Someone changed the item after you read it. | Read it again with `item_get`, merge your change onto the new version, send again. Never force. |
| `BUDGET_CAP` | This call would cross today's spending limit the person set. Nothing was spent. | Tell the person the day's limit is reached; they raise it in Settings or the work waits until tomorrow. Never split the call to slip under the limit. |
| `RATE_LIMITED` | Too many requests in a short time (agents: 240 a minute; a public delivery page: 30 answers an hour). | Wait (a minute, or the hour on a delivery page) and call once more; use `wait_for_event` instead of polling. |
| `UNTRUSTED_ORIGIN` | The request did not come from Ellipix's own page. | Use the Ellipix tools, never raw requests from another page. |
| `PRIVACY_LOCAL_ONLY` | This work is private: only a model on this computer may read it. | Use the local model the person set up; never send private work to a cloud model. |
| `STEP_FAILED` | A checker or tool did not run (missing node, a crashed tool). | Send the exact text to `repair_match`; follow its one step. |
| `ATTEMPTS_EXHAUSTED` | The tries for this step or quiz are used up. | `work_handoff` with what you tried; tell the person. |
| `LOOP_DETECTED` | The same failing output came twice. | Stop repeating. `work_handoff` with what you tried and the open question. |
| `PENDING` | Waiting for the person: a plan to approve on Today, a tool call of their own tool to approve, a model that answered with an error. | Tell the person what waits for them; `wait_for_event`, then call again with the same arguments. |
| `INTERNAL` | Our fault. | Send the text to `repair_match`; if it is unknown, tell the person plainly and stop that step. |
| `TOOLSET_DISABLED` | That tool set is closed in this copy. | Use the core tools, or ask the person to open the set (Settings); `tools_find` lists what is open. |
| `RESPONSE_TRUNCATED` | The answer was shortened. | `item_get` with `detail: "full"` for the rest. |
| `RECHECK_REQUIRED` | The result is disputed by the person. | `review_recheck` first and pass its "recheck_id"; never defend first. |

## Not refusals, but you must say them
- **Cut answer** (`yarim`): the care level's answer ceiling cut the model's answer. A cut answer is never delivered as
  evidence; the card goes back to the queue. Tell the person; a longer answer needs a higher care level (their choice).
- **Unknown price** (`fiyat: "bilinmiyor"`): a spending limit is set but this model has no price, so the limit could
  not count the call. Tell the person they can enter the model's price in Connections.
- **Stand-in** (`yedek`): the connection the care level picks was not ready, so a ready one ran the work. Say which.
- **Out of date** (`eskidi`, `eskiyen`): the project's root record changed after this card; redo it against the new
  root (`root_read`) before you deliver.
