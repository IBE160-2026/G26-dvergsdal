---
title: 'Payment status and the payments list'
type: 'feature'
created: '2026-11-28'
status: 'done'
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

## Acceptance review (2026-11-29)

1. [The pure status rule](../../wedding/rules/money.py) separates unanswered from the five answered states. [test_payment_rules.py](../../tests/test_payment_rules.py) covers each state, and the admin list/detail tests check the amounts and «Ikke svart». Guest templates derive their own position under Story 5.4.
2. [PaymentPosition](../../wedding/rules/payments.py) compares the report to net receipts. [test_admin_payments.py](../../tests/test_admin_payments.py) checks the threshold after a refund, «Stemmer ikke» in the overview and list, and the accessible icon plus visible text.
3. [The list builder](../../dashboard/payments.py) aggregates per-household differences, filters by amount due or active ledger entries, and orders mismatches ahead of the five status groups. HTTP tests cover totals, seed order, a household that declined with an active receipt, its disappearance after void and the no-registrations message. MT-108 covers mobile list and preview.
4. [test_expected_results.py](../../tests/test_expected_results.py) maps the Betaling drill-downs to `counts.payment_status_coming` and checks their values on Oversikt. The same fixture drives each household status, the list totals, and each report match. The fixture includes an actual refund that affects net receipts.

**P2 · The confirmation consequence can become stale.** *(Done 2026-12-03 in [the 5.2 follow-up](spec-5-2-payment-confirmation-replay.md).)* The projected status uses the shared position correctly when the preview is rendered. The follow-up belongs to Story 5.2's confirmation write, where a current answer, price or ledger change needs to invalidate a changed consequence.

**P3 · Extend defensive and ordering coverage.** *(Pure-rule half done 2026-12-03 in [the 5.2 follow-up](spec-5-2-payment-confirmation-replay.md); the sort case was added 2026-12-04 in [pretest polish, part 3](spec-pretest-polish-tier-2-dialogs.md): `test_not_paid_sorts_before_a_fully_refunded_nothing_to_pay_row` in `tests/test_admin_payments.py`, which fails if the two ranks are swapped.)* A negative net cannot be created by the current ledger service. Pin the pure rule for legacy or inconsistent facts where refunded exceeds received, including its zero-total case. Add a sort case spanning «Ikke betalt» and a fully refunded «Ingenting å betale» row with active ledger entries. Existing seed-order assertions cover the other ranks.

## Follow-up from deferred work · 2026-11-29

- [x] **When next editing payment rules · P3.** Done 2026-12-03 in [the 5.2 follow-up](spec-5-2-payment-confirmation-replay.md): two rows in `tests/test_payment_rules.py` pin `not_paid` for refunded above received, also with total 0. The Betaling panel already has real receipt/refund and count assertions and the service prevents negative net. Add a pure-rule assertion of the existing fallback for inconsistent historical totals only if such totals are supported as input. [DW-74](deferred-work.md#dw-74)
