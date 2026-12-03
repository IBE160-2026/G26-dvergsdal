---
title: 'Story 8.1 and 6.2 follow-up: a repeated move confirmation, follow-up after a move, and focus in the confirmation'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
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

- **Route:** the light (oneshot) route; no migration and no data deletion. `GUEST_MOVED` already stores `source_household_id` and `target_household_id` (migrations 0021–0022), which is all the replay check and the attention event need.
- **Replay (P1):** `move_guest` now returns `True` when it moved and `False` on a replay. `_check_replay` accepts a used id only for the same guest, source and target, and only while the guest is still in the target; anything else is `NotAllowed` (403). The id is looked up again after `select_for_update`, so the second post of a double-click on PostgreSQL is a replay instead of «Husstanden har endret seg».
- **View:** `dashboard/moves.py::_confirmed` checks the signature first (403 for anything forged or for another source/guest). Only then may the view look the guest up outside the source, so a missing confirmation still gives 404 and nothing reveals guest ids. The session notice carries a `variant`; `config/admin_household.py` falls back to `success` for a notice stored before the deploy.
- **Bug found on the way (not in the Intent):** a refused confirmation (stale profile, payment-message collision) crashed with `AttributeError`, because the view called `add_error` on the choice form, which is unbound in the confirmation step. The 8.1 review had noted that the rejection messages had no browser evidence; they had never rendered. The refusal now has its own slot, rendered with the notice component (`variant="error"`, focused, «Feil:» prefix, no live region at load). When the guest has already left the source, the page shows the refusal without «Bekreft flytting» or the consequence text, and «Avbryt» goes to the household without the `#flytt-` fragment.
- **Follow-up (P1):** `dashboard/attention.py::_events` takes the latest of `HOUSEHOLD_EXPANDED` (keyed by object id) and `GUEST_MOVED` (keyed by target household) as `expanded_at`. The source gets no event, since it gains no unanswered person; the moved guest's allergy item reopens through the destination's next answer, as before.
- **Focus (P2):** «Avbryt» has `autofocus` when there is no error; the error notice has it otherwise (exactly one `autofocus` per page, tested). «Avbryt» links to `#flytt-<guest id>`, the id now on the move link; Edge focuses that link on arrival (MT-127). The JavaScript dialog form is deferred (see Decisions).
- **Failing against old code:** checked with `git stash` on the code: the replay, moved-on, service-return, stale/focus and attention tests failed (404, `None`, `AttributeError`, item still handled).
- **Browser check (MT-127):** Playwright 1.56.1 against Edge at 360 × 560 with and without JavaScript: focus on «Avbryt» at open, on `#flytt-<id>` after «Avbryt», on the success notice after confirming and on the info notice after posting the same confirmation again; document width 360.

## Verification

**Commands:**
- `uv run pytest` -- 2117 passed, 4 skipped before review; see the session log for the count after the review fixes.
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean.

## Review Triage Log

Three reviewers ran as separate subagents on the first build (commit `94fd1e7`): Blind Hunter on the diff only, Edge Case Hunter and Verification Gap with the repository.

**Patched**
- The view accepted any non-empty `confirmation` before looking the guest up outside the source, so a forged string told 403 (guest exists) from 404 (Blind Hunter, Edge Case Hunter). Verdict: low; only the couple gets that far. Fixed by verifying the signature first; tested.
- An unused, valid confirmation for a guest who had left the source showed the old consequence, «Bekreft flytting» that always fails, and a cancel fragment to a link that is gone (Blind Hunter, Edge Case Hunter). Verdict: low. The page now shows only the refusal and a plain «Avbryt»; tested.
- The refusal was a bare `<p role="alert">`, not the notice component: no «Feil:», no icon, a live region at load (Edge Case Hunter). Verdict: low; inconsistent with UX-DR17. Uses the component now.
- No test for the replay after the locks (all three). Verdict: medium; it is the double-click case the Intent names. `test_a_second_post_that_waited_on_the_locks_is_a_replay` runs the first post inside the patched lock call.
- The replay guard was tested for one field only (Blind Hunter, Verification Gap). Verdict: low. Parametrised over source, target, guest and kind.
- Not tested: replay notice focus and live role, the view's 404/403 paths, exactly one `autofocus` on the error page, a move before the mark keeping it handled, the source household after a move (Verification Gap 3, 4, 6, 7, 8; Blind Hunter). All added.
- `_confirm_move` docstring said it returned the confirmation (Blind Hunter, Verification Gap). Verdict: low. Fixed.
- Docs: spec notes and status, the 8.1 and 6.2 checkboxes, the triage row, MT-127 and a deferred entry for the dialog (Verification Gap 5, 9–12). Done. EXPERIENCE.md and the epic-8 context keep the dialog as the target; the full-page form is recorded as the current state in the 8.1 spec and the deferred entry instead, so the design stays one truth.

**Deferred**
- The JavaScript tier-2 dialog for the move (Verification Gap 12, 8.1 P2). New deferred-work entry for the pretest polish story.

**Rejected**
- A replay after the source household was deleted gives 404 (Edge Case Hunter). Verdict: low; needs a move, a delete of the source and then Back and confirm. Nothing is changed wrongly.
- On SQLite a real double-click can give «database is locked» or an `IntegrityError` instead of a replay (Edge Case Hunter). Verdict: low; local development only, one user. Production runs PostgreSQL, where the post-lock check works.
- `#flytt-<id>` only moves the sequential focus start in some browsers (Edge Case Hunter). Verdict: false for Edge: MT-127 shows `document.activeElement.id` is `flytt-<id>`. Same pattern as `#fjern-husstanden`.
- A move reopens «Ikke svart» even if the destination has not been invited (Blind Hunter). Verdict: false: the item exists only while the household has an unanswered person, and the moved person is always unanswered after a move; adding a person on the edit page behaves the same.
- The commit bundles three changes / names no story (Blind Hunter). Verdict: low. The three fixes share one view, service and spec, and the spec commit before it names the stories; the review fixes and docs come as separate commits.
- The view comment said more than the code guarantees (Blind Hunter). Verdict: low; rewritten with the signature check.
