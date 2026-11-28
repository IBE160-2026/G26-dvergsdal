---
title: 'Payment status and the payments list'
type: 'feature'
created: '2026-11-28'
status: 'in-review'
route: 'dispatch'
baseline_commit: '631e1bfa26183fdb2566cd82966ae7b1aedef386'
---

<frozen-after-approval reason="Story 5.3 in epics.md">

## Intent

Give the couple and helpers a current reconciliation view of RSVP totals, active registrations and guest reports. Reuse the payment status rule for the list, the dashboard counts, and the predicted status in the registration confirmation.

## Boundaries & Constraints

Use current prices and the real household answer marker. Derive the position on read. All amounts are whole kroner. Existing service authorization, signed confirmation and undo continue to apply. Story 5.4 owns guest balances and Story 6.2 owns marking follow-up items.

| State | Expected |
|---|---|
| Answered, total exceeds active net receipts | Not paid or part paid, with the missing amount for part paid |
| Answered, active net equals total or exceeds it | Paid, nothing to pay if both zero, or refund owed with the amount |
| No sent answer | «Ikke svart» regardless of registrations |
| Guest report exceeds active net | Error icon and «Stemmer ikke» in admin views |
| A household cancels after paying | Its active receipts keep it on Betalinger |
| A registration is voided | Excluded from balances, statuses and row inclusion |

</frozen-after-approval>

## Code Map

- `wedding/rules/money.py` owns the status rules. `wedding/rules/payments.py` derives the net, mismatch and amount differences.
- `dashboard/selectors.py` loads active ledger sums and the current report without per-row queries.
- `dashboard/counts.py` and `dashboard/overview.py` provide coming-household counts. The payment list covers every household with a positive total or active ledger entries.
- `dashboard/views.py` applies the same position to GET, preview, and the response after confirmed registration.

## Tasks & Acceptance

- [x] Wire the list, details, preview, drill-downs and mismatch tags to active payment facts.
- [x] Add admin links and a read-only list for helpers.
- [x] Assert the list, household statuses, mismatches and counts against the unchanged hand-worked fixture.

## Implementation Notes

- `Mottatt` is receipts less refunds. The list sums outstanding and refundable amounts per household independently.
- An impossible refund stays on the input form with the amount retained. The service checks the actual ledger again at confirmation.

## Review Triage Log

- Medium, fixed. Gjester now shows the effective status for every answered household, including households without a mismatch (FR-57).
- Medium, fixed. An impossible refund no longer opens a confirmation. A stale but initially valid preview is still refused if other registrations reduce the available amount before confirmation.
- Medium, fixed. Bound amounts to the positive integer range supported by the field at both form and service boundaries.
- Low, fixed. Household links on payment surfaces have a 44px hit area.

## Verification

- `uv run pytest tests/test_admin_payments.py tests/test_registered_payments.py`
- `uv run ruff check` and `uv run djlint --check .`
