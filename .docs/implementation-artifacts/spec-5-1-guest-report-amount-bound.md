---
title: 'Story 5.1 follow-up: an upper bound for the amount a guest reports paid'
type: 'bugfix'
created: '2026-12-03'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-5-1-the-guest-reports-i-have-paid.md'
  - '{project-root}/.docs/implementation-artifacts/spec-4-5-price-zero-phone-and-latest-deadline.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the P1 deferred-work run (felles instruks, 2026-12-03), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** «Jeg har betalt» accepts any number of digits up to 30 characters, and the service only checks that the amount is a positive integer. A report above the database's integer range (2 147 483 647) passes both and then fails in `PaymentReport.save()`, which gives the guest a 500 on PostgreSQL and could leave a correction half-done (5.1 acceptance review P2, triage row «Before the local usability test, after privacy and access work»).

**Approach:** One named bound, `MAX_REPORTED_AMOUNT`, in `wedding/rules/money.py`, checked by both the guest form and `report_payment`. Above it the form shows a field error, keeps the typed value and leaves any earlier report unchanged; the service raises `InvalidPaymentReport` for direct callers.

**Decisions (Claude, on the delegation):**
- Bound: 10 000 000 kr. It follows from the settings bound added on 2026-12-03 (Story 4.5 follow-up, PR #90): every price is at most `MAX_PRICE` = 100 000 kr and a household has at most `MAX_HOUSEHOLD_SIZE` = 8 people, each with one cabin and three meals, so no household total can exceed 8 × 4 × 100 000 = 3 200 000 kr. A round 10 000 000 kr leaves room for an overpayment the couple must refund, never blocks a reachable total, and stays far below both the database limit and the couple's `MAX_REGISTERED_AMOUNT`, so every accepted report can also be matched by registered money (FR-61). A test pins this chain, so raising `MAX_PRICE` or the household size later fails loudly instead of silently blocking reports.
- Wording, in the style of «Prisen kan være høyst 100 000 kr.»: «Beløpet kan være høyst 10 000 000 kr.», formatted with the shared `kroner` function. The same text from the form and the service.
- The couple's registration bound (Story 5.2, `MAX_REGISTERED_AMOUNT`) is not changed here; it is a separate story with its own open triage item.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Highest accepted | `10 000 000` or `10000000 kr` | Saved, redirect to status | N/A |
| First rejected | `10 000 001` | Field error «Beløpet kan være høyst 10 000 000 kr.», typed value kept | Earlier report unchanged, no 500 |
| Beyond storage | 30 digits | Same field error | No 500 |
| Direct service call | `amount=10_000_001` | `InvalidPaymentReport` | No row written or changed |

</frozen-after-approval>

## Implementation Notes

- **Route:** the light (oneshot) route; no migration (the bound is application-level, like `MAX_PRICE`; the column is unchanged).
