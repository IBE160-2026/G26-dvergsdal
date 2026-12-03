---
title: 'Story 8.1 and 6.2 follow-up: a repeated move confirmation, follow-up after a move, and focus in the confirmation'
type: 'bugfix'
created: '2026-12-03'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-8-1-move-a-guest-to-another-household.md'
  - '{project-root}/.docs/implementation-artifacts/spec-6-2-needs-attention-at-the-top.md'
  - '{project-root}/.docs/implementation-artifacts/epic-8-context.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the P1 deferred-work run (felles instruks, 2026-12-03), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The last part of the triage row «Before the local usability test, after privacy and access work» (8.1 with 6.2, moving guests and follow-up state) has three open review findings:
1. **8.1 P1 replay.** `move_guest` replays a used one-time confirmation without moving again, but `dashboard/moves.py::move_guest_view` looks the guest up among the source household's members first. After a successful move the guest is no longer there, so posting the same confirmation again (double-click, Back and confirm) gives 404 instead of the completed result.
2. **8.1 P1 / 6.2 P1 follow-up after a move.** A move clears the moved person's answer, so the destination now has an unanswered person. `dashboard/attention.py::_events` reads only `HOUSEHOLD_EXPANDED` submissions for the «Ikke svart» event time, so if the destination's «Ikke svart» item was marked handled earlier, it stays hidden among handled items.
3. **8.1 P2 confirmation focus.** Epic 8 context: tier-2 confirmations focus the safe action first, cancellation restores focus, the result is announced with focus. The result notice already has focus; the confirmation step has no initial focus and «Avbryt» returns to the top of the household page.

**Approach:**
1. The view finds the guest anywhere when a signed confirmation is posted and the guest has left the source, and lets the service decide (replay or refusal). The service reports whether it moved now, checks the replay against the recorded source and target, and checks the one-time id again after taking the household locks, so a double-click's second post is a replay rather than a «Husstanden har endret seg» refusal. A replay redirects to the destination with an info notice.
2. The latest of `HOUSEHOLD_EXPANDED` (object id) and `GUEST_MOVED` (target household) is the destination's «Ikke svart» event time, so a move after a handled mark puts the item back on the active list.
3. The confirmation step opens with focus on «Avbryt» (or on the error, when there is one); «Avbryt» links back to `#flytt-<guest id>` on the household page, the same fragment pattern as the removal flow (`#fjern-husstanden`).

**Decisions (Claude, on the delegation):**
- Replay notice (info, focused like the success notice): «{name} var allerede flyttet til denne husstanden, så ingenting ble endret.»
- Replay whose recorded source or target differs from the posted confirmation, or whose guest has since left the target: refused as before (403), since nothing in the old confirmation is true any more.
- The JavaScript `<dialog>` version of the tier-2 confirmation is not built here: the finding asks for the focus behaviour, and the full-page flow is the no-JavaScript baseline the 8.1 browser check verified. The dialog work for tier-2 pages is already routed to the pretest polish story (5.2 follow-up).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Replay after a move | same confirmation posted again | Redirect to destination; info notice; one submission; revisions unchanged | N/A |
| Replay with altered household | valid id, but guest has moved on since | No change | 403 |
| Handled destination, then a move in | «Ikke svart» marked handled before the move | Item active again on Oversikt | N/A |
| Confirmation opens | valid choice | «Avbryt» has `autofocus`; with an error, the alert has it | N/A |

</frozen-after-approval>

## Implementation Notes
