---
title: 'Story 5.4: The guest sees what remains or will be refunded'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'oneshot'
baseline_commit: '631e1bfa26183fdb2566cd82966ae7b1aedef386'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The guest's current payment report can differ from the total of the latest answers at current prices, but the guest cannot see an explicit remaining payment or refund.

**Approach:** Show the difference consistently on the invitation status block, the receipt (including the locked answer), and the payment details. A report below the total gets «Du har … igjen å betale». A report above the total gets «Rikke og Valdemar har fått beskjed og betaler tilbake …». An exact report gets neither line. The guest amounts come from `guest_balance` with the current guest report (FR-36, AD-12). Story 6.2 owns the matching item in «Trenger oppfølging».

</frozen-after-approval>

## Implementation Notes

- `guest_balance` returns the signed difference. The guest view exposes positive amounts for display, and a single template renders the report and its outcome on all three pages.
- When the report covers the total, the guest can still correct it on the payment page. The payment instructions and copy controls are available while there is an amount to pay.
- The locked receipt uses the same summary. The regression test sends an actual changed answer with no guests coming, then verifies that the entire reported amount appears as a refund after the deadline even though the registered receipt differs.

## Review Triage Log

- Focused review found that the old payment details test expected a copyable zero. It now sets a partial report and verifies that the amount copied is the remaining kroner. The new settled/overpaid checks verify that no payment controls are offered in those states.
- Review of `guest_balance` callers found that the write service uses it only before the first report, with `None`. Its eligibility check therefore has the same result with the signed rule.

## Verification

- `uv run pytest tests/test_payment_rules.py tests/test_payment_reports.py tests/test_rsvp_receipt.py tests/test_front_page_status.py` passed with 96 tests.
- Ruff and djLint passed for the changed Python and template files.
