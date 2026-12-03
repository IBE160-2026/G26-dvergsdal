---
title: 'Story 5.1: The guest reports "I have paid"'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '28c4425b0076ff136c44c6c9a7faf0851d02bd48'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Guests have no way to tell the couple that they have paid, so the couple cannot compare a guest's report with the amounts registered later. The site already has payment instructions and derives each household's amount from its answer and current prices.

**Approach:** Add one current payment report per household, with a guest-facing form to report or correct the amount and method. Show the report and date in the guest's status, and use the reported amount when calculating what remains to pay.

## Boundaries & Constraints

**Always:** A guest can only report for their own household through their personal link. Store facts only: amount, method, optional payer name and report time; do not store balances or status. The report may be corrected by replacing the current row. Use a service for all writes. Accept whole positive kroner in the supported Norwegian formats, reject zero, negatives and øre, and continue accepting reports after the RSVP deadline.

**Never:** Do not change RSVP answers, payment transactions or payment-status calculations for registered money. Do not make GET write data, show a report form when the household owes nothing and has no prior report, or block reporting after the RSVP deadline. Do not add report history or a withdrawal flow.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| New report | Answered household owes money; valid positive amount and method | Save one report; redirect to status showing amount and date | Keep form values if invalid |
| Amount formats | `900`, `900 kr`, `1 450` | Parse to integer kroner | Reject zero, negative, decimals, letters or empty input |
| Correction | Household already has a report | Prefill current values; replace the same row and refresh report time | Invalid correction leaves old report unchanged |
| Deadline passed | Answered household owes money | Report and correction remain available | None |
| No reportable balance | Unanswered or nothing owed, no prior report | No «Jeg har betalt» action; existing route redirects as before | Refuse a forged POST without writing |

</frozen-after-approval>

## Code Map

- `wedding/models.py` -- add `PaymentReport`, one-to-one with `Household`; mirror the one-current-fact rule in AD-4.
- `wedding/rules/money.py` -- owns `guest_balance`; add a strict whole-kroner parser for the accepted input formats, rejecting negative and decimal notation.
- `wedding/services/` -- add the only write path; require `GuestActor` and use one transaction to create or replace that household's report.
- `wedding/selectors.py` -- existing selectors load the household answer and site prices; add a focused current-report selector if needed.
- `guests/status_views.py` -- `_sent_money` and `_receipt` feed the front status, receipt and payment page; `rsvp_pay` currently only reads and redirects when nothing is owed.
- `guests/urls.py`, `wedding/rsvp/forms.py` or a guest form module, and `wedding/rsvp/templates/rsvp/{pay,sent}.html` -- reuse the existing payment-details page and server-rendered form patterns.
- `guests/templates/guests/front_page.html` -- answered status shows the report and keeps a path to correct it.
- `tests/test_payment_rules.py`, `tests/test_rsvp_receipt.py`, `tests/test_front_page_status.py` -- extend parser, service and page coverage; `docs/manual-test-plan.md` records the end-to-end guest flow.

## Tasks & Acceptance

**Execution:**

- [x] Add the model and migration, with a uniqueness constraint for one report per household and a positive whole-kroner amount.
- [x] Add a pure amount parser and test accepted and rejected formats.
- [x] Add a guest-authorized service to save or replace a report; test other-household refusal, missing-household refusal, validation and single-row correction.
- [x] Add a labelled guest form to the payment page; require POST and preserve form values on errors.
- [x] Load reports into status, receipt and payment views; calculate the remaining balance from the report and keep the correction path available when the reported amount covers the total.
- [x] Add guest-flow tests, update the manual test plan, and record decisions and test results in the story and session log.

**Acceptance Criteria:**

- Given a household has an answer and owes money, when its guest opens «Jeg har betalt», then the current balance is prefilled and the guest can choose Vipps or bank and optionally enter who paid.
- Given valid amount input, when the guest submits, then the amount, method, optional payer and current time are saved for that household and the status shows «Meldt betalt: <amount>, <date>.».
- Given a saved report, when the guest corrects it, then the same household still has exactly one current report with the new values and time.
- Given the RSVP deadline has passed, when the guest submits or corrects a report, then the write is accepted.
- Given no answer or no amount owed and no report, when the guest views the status, then «Jeg har betalt» is absent and a forged write is refused.

## Implementation Notes

- `PaymentReport` is a one-to-one household fact. Corrections update the same row and replace its report time; totals and balances stay derived in `wedding.rules.money`.
- The payment page remains the correction route even when a report covers the current total. Guest wording calls this «betalingsopplysningene», leaving «betalingsmelding» unambiguous for Story 5.5's household-specific payment reference.
- The service repeats its validation for direct callers, including strict integer amounts, supported methods and payer-name length. It allows a current report to be corrected after the answer deadline.

## Spec Change Log

## Review Triage Log

- Manual review found that «betalingsmelding» was being reused for the guest's payment report, although that term belongs to the separate household payment reference in Story 5.5. The report UI and model metadata now use «betalingsopplysningene» or «betalingsrapport», keeping the two facts distinct.
- Manual review found that only the form validated report facts. The service now independently rejects non-integer or non-positive amounts, unsupported methods and overlong payer names, with direct-call tests.
- Manual review retained HEAD support after making the existing payment page accept the report POST, and added a regression test.

## Verification

**Commands:**
- `uv run pytest tests/test_payment_rules.py tests/test_payment_reports.py tests/test_rsvp_receipt.py tests/test_front_page_status.py` -- all focused payment-report tests pass.
- `uv run pytest` -- full suite passes.
- `uv run ruff check .` -- no lint errors.
- `uv run djlint --check .` -- no template changes required.
- `uv run manage.py makemigrations --check --dry-run` -- no missing migrations.
- `node --check static/js/*.js` -- JavaScript syntax remains valid.

**Manual checks:**
- Run the payment-report manual test from `docs/manual-test-plan.md`, including correction, invalid input and after-deadline reporting.

## Acceptance review (2026-11-29)

1. [Migration 0012](../../wedding/migrations/0012_paymentreport.py) creates one report per household and a positive amount check. The [payment view](../../guests/status_views.py) and [form](../../wedding/rsvp/payment_forms.py) prefill the unpaid amount and offer Vipps, bank and optional payer name. MT-106 exercises the first-report UI and [test_payment_rules.py](../../tests/test_payment_rules.py) covers the listed amount formats and invalid input.
2. The [service](../../wedding/services/payment_reports.py) saves the amount, method, payer and current time for the link's household. [test_payment_reports.py](../../tests/test_payment_reports.py) verifies the saved fields, fresh timestamp and invitation status. The shared status template formats the report date, also exercised by MT-106.
3. The correction test checks that the same row remains and the old facts are replaced. A bound invalid correction leaves the stored facts intact.
4. The HTTP test covers a report POST after the deadline. MT-106 covers after-deadline correction.
5. The view only offers a first report when the household has an answer and owes money. The no-balance tests exercise unanswered and no-cost households without writes. The direct service test also checks its household boundary.

**P2 · Guest report amounts can exceed storage.** The form's 30-character limit and the service's positive-integer check both permit numbers beyond the `PositiveIntegerField` storage range. A report that passes validation can fail in the database. Apply a shared bound at the form and service, with a field error and unchanged prior report on failure. Cover the highest accepted amount and the first rejected amount.

MT-106 records the mobile no-JavaScript browser pass. The amount-bound case was done 2026-12-03 in [its follow-up](spec-5-1-guest-report-amount-bound.md): a shared bound of 10 000 000 kr in the form and the service.

**Results:**
- Focused payment-report, receipt, status and settings tests: 101 passed.
- Full suite: 1766 passed.
- `uv run ruff check .`: passed.
- `uv run djlint --check .`: passed, no formatting changes pending.
- `uv run manage.py makemigrations --check --dry-run`: passed, no changes detected.
- `git diff --check` and `node --check static/js/settings-confirm.js`: passed.
