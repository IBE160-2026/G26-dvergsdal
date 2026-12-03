---
title: 'Story 5.2 follow-up: a repeated or outdated payment confirmation'
type: 'bugfix'
created: '2026-12-03'
status: 'in-progress'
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

## Verification

## Review Triage Log
