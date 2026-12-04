---
title: 'Story 5.2 follow-up: a repeated or outdated payment confirmation'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-5-2-the-couple-registers-money-received-and-refunded.md'
  - '{project-root}/.docs/implementation-artifacts/spec-5-3-payment-status-and-the-payments-list.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the P1 deferred-work run (felles instruks, 2026-12-03), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** Three open findings in the 5.2 confirmation flow (5.2 acceptance review, triage row «Before the local usability test, after privacy and access work»):
1. **P1 replay.** `register_payment` returns the earlier payment when the same one-time confirmation is posted again, and `household_payment` always stores that id in the session as «just registered». After the success notice has been shown, posting the same confirmation again (Back, then «Registrer betalingen») gives an older row the immediate «Angre» that only a new registration should have.
2. **P2 stale consequence.** The signed preview carries kind and amount but not what the couple saw. If a payment, an answer or a price changes between «Se over» and «Registrer betalingen», the payment is saved under a projected status and sum that are no longer true.
3. **P2 seed reset ordering** (the finding DW-60 left in 5.2). `reset_test_data` voids active fixture payments newest first. A test household with an older active refund covered by a newer receipt (after the original receipt was undone) fails on the receipt, and the reset stops.

**Approach:** The view tells a replay from a new write by checking for the one-time id before the save; a replay redirects without the immediate undo and with an info notice. The preview signs the consequence it showed (sum received, total, status); on confirm a different current consequence gives the confirmation page again with fresh numbers, a new one-time id and a warning. The reset voids refunds before receipts.

**Decisions (Claude, on the delegation):**
- Replay notice (info): «Denne betalingen var allerede registrert, så den ble ikke registrert en gang til.» The replay is checked before staleness, since after a successful save the ledger has changed and the old confirmation would otherwise look stale and offer a second registration.
- Stale notice (warning, focused at load like other page-load notices): «Betalingene eller svarene er endret siden dere så over, så tallene under er oppdatert. Se over på nytt før dere registrerer.» If the amount is no longer valid (a refund larger than what is now received), the form comes back with its usual field error instead, so the stricter refund refusal is kept.
- Compared values: the projected `net`, `total` and `status`, the three things the confirmation page shows. A change that leaves all three equal is not stale.
- DW-74 and epic-3 retro item 15 (payment status with refunded above received): two rows in the pure-rule test pin the existing `not_paid` fallback; the ledger service already makes this state unreachable. Both close here.
- The tier-2 dialog finding (5.2 acceptance review P2, JavaScript dialog for registration and older undo) is design and device work, not part of the replay; it is routed to the pretest polish story as a new deferred-work entry.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| New registration | valid confirmation, unchanged ledger | Saved; page shows «Registrert: …» and immediate «Angre» | N/A |
| Replay after notice shown | same confirmation posted again | No new row; info notice; the row's «Angre» goes through the older-row confirmation | N/A |
| Stale preview | a receipt registered in another tab after «Se over» | Nothing saved; confirmation page again with new numbers and warning | N/A |
| Stale and now invalid | refund preview, then the receipt it relied on is undone | Nothing saved; form with the refund field error and the typed amount | N/A |
| Seed reset after a correction | fixture: receipt A undone, refund F active, newer receipt B active | Reset succeeds; all fixture payments replaced | N/A |

</frozen-after-approval>

## Implementation Notes

- **Route:** the light (oneshot) route; no migration. The only new service API is `register_payment_once` in `wedding/services/payments.py`, which returns `(payment, created)`; `register_payment` keeps its signature for the seed and the tests and returns only the payment.
- **Replay (P1):** `household_payment` stores the id as «just registered» only when `created` is True. A replay redirects with a household-scoped session notice. After the review, the service also looks for the one-time id again after taking the household lock, so the second post of a double-click gets the first post's row back instead of a refund refusal, and `created` stays correct under a race.
- **Stale consequence (P2):** the preview signs `shown` = projected net, total and status (`_shown` in `dashboard/views.py`). On confirm the view reads the position first and then checks for the one-time id, so a double-click's second post that already sees the first payment also sees its id and is a replay. A stale page keeps the original one-time id (changed after review; the first build gave it a new one), so confirming it after a late first post is a replay, not a second payment. An old token without `shown` (made before the deploy) is treated as stale.
- **Deviation from the matrix:** «Stale and now invalid» is tested with an extra refund that lowers what can be refunded (`test_refund_is_revalidated_if_the_ledger_changes_after_preview`), not with an undone receipt; both go through the same form check. The error now comes from the form (field error and `STALE_PAYMENT_INVALID_TEXT`, «Betalingene eller svarene er endret siden dere så over. Se over beløpet på nytt.»), not from the service, so the field value is the typed string `"2100"`.
- **Replay after undo (added in review):** «Denne betalingen ble registrert og så angret. Registrer den på nytt hvis den skal med.» instead of the plain replay text, since the payment no longer counts.
- **Reset ordering (P2):** `reset_test_data` voids active refunds first and then receipts; `sorted` is stable, so each group stays newest first. Voiding a refund is always allowed, so no step can break the refund invariant.
- **DW-74:** two pure-rule rows in `tests/test_payment_rules.py`. Retro item 15's other half (the Betaling panel in the expected-results tests) was done in Story 5.3 (`tests/test_expected_results.py`).
- **Failing against old code:** checked with `git stash`: the replay test failed on `page.context["payment"] is None`, the stale tests on the missing warning, and the reseed test on the refused void.

## Verification

**Commands:**
- `uv run pytest` -- 2107 passed, 4 skipped before review; 2112 passed, 4 skipped after the review fixes.
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean.

## Review Triage Log

Three reviewers ran as separate subagents on the first build (commit `2bfda32`): Blind Hunter on the diff only, Edge Case Hunter and Verification Gap with the repository.

**Patched**
- Double-click race: the second post can pass the replay check, then see the first payment as a stale change and get a page with a new one-time id, which could save the payment twice (Blind Hunter, Edge Case Hunter). Verdict: medium. The position is read before the id check, and the stale page keeps the original id.
- Under a race the second post could still get `registered_payment` for the first post's row, or a refund refusal for a refund that was saved (Verification Gap 12, Edge Case Hunter). Verdict: medium. `register_payment_once` reports `created`, and looks for the id again under the household lock.
- A replay after «Angre» said the payment was registered (all three). Verdict: medium; the couple could leave the ledger short. Own text, tested.
- The replay check ignored `kind` (Blind Hunter). Verdict: low. Now `kind=Submission.PAYMENT`.
- Stale-and-invalid showed only the field error, with no reason (Blind Hunter). Verdict: low. `STALE_PAYMENT_INVALID_TEXT` as the page's error notice.
- Missing tests (Blind Hunter, Verification Gap 7–11, 13, 14): a price change (total), warning variant and focus, kept kind/amount/id in the fresh token, the replayed row's undo going through confirmation, replay after undo, the stale page confirmed twice, the notice scoped to its household, and the reseed test's precondition. All added.
- Docs (Verification Gap 1–6): deferred-work (triage row, DW-60, DW-74, new entries), 5.2 and 5.3 acceptance reviews, epics, MT-107 and retro item 15 updated; the 5.3 P3 sort case is marked still open. The matrix deviation is recorded above.

**Deferred**
- The consequence check runs before the household lock, so a change committed in that window is saved under old numbers (Edge Case Hunter). Verdict: maybe-false, would be low to medium; same shape as the settings confirmation. New deferred-work entry.

**Rejected**
- A replay notice and another tab's «Registrert» on the same page (Edge Case Hunter). Verdict: low. Needs two tabs and an already-used confirmation for the same household within seconds; nothing is saved wrongly.
- The replay notice has no focus (Blind Hunter). Verdict: low. It matches «Betalingen er angret.», which is also an unfocused page-load notice; nothing is lost if it is read in order.
- Imports inside test functions (Blind Hunter). Verdict: low. `signing` moved to the top; the seed test keeps the file's existing local-import style.
- The registration `ServiceError` path is now mostly unreachable (Blind Hunter). Verdict: low. It still guards the race above; a comment says so.

*Note (2026-12-04, [DW-112](spec-5-2-back-and-resend-is-a-replay.md)):* the one-time id is now made when the payment form is shown and signed into the confirmation at the preview, not made by the preview. A stale page still keeps its id, unless another preview from the same form load was registered under it; then it is shown again with a new id.
