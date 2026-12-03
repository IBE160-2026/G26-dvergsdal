---
title: 'Story 5.1 follow-up: an upper bound for the amount a guest reports paid'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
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

- **Route:** the light (oneshot) route; no migration (the bound is application-level, like `MAX_PRICE`; the column is unchanged). The only write paths are the guest form and `report_payment` (also used by `seed_testdata`); there is no Django admin for `PaymentReport`.
- **Built:** `MAX_REPORTED_AMOUNT` in `wedding/rules/money.py`; `AMOUNT_TOO_LARGE` and the check in `wedding/services/payment_reports.py`; `PaymentReportForm.clean_amount` in `wedding/rsvp/payment_forms.py` uses both, the same way `dashboard/forms.py` takes `MAX_PRICE` from the settings service.
- **Why not reuse `MAX_REGISTERED_AMOUNT`:** it is the bare database limit, and the message would read «høyst 2 147 483 647 kr». A bound derived from `MAX_PRICE` and the household size says something a person can check, like the price bound.
- **Tests:** the chain test builds the largest household with everything chosen and every price at `MAX_PRICE`, and runs it through the real `household_total` and `form_prices`, so a new priced item or a change in how the total is counted also fails it. It also ties `MAX_REGISTERED_AMOUNT` to Django's PostgreSQL range for `PositiveIntegerField`. The form, HTTP and service tests cover every row in the matrix. The HTTP and service tests failed against the code before this change (checked with `git stash`).
- **Not reproduced on PostgreSQL:** the test database is SQLite, which stores large integers without error, so the original 500 was reasoned from the column type, not observed. The new check runs before any write, so it holds on both databases.
- **Docs:** PRD FR-35, epics Story 5.1, MT-106 note in `docs/manual-test-plan.md`, the acceptance review in [spec 5.1](spec-5-1-the-guest-reports-i-have-paid.md), and the triage row in `deferred-work.md`.

## Spec Change Log

- 2026-12-03, after review (Blind Hunter): the Problem says a too-large correction «could leave a correction half-done». `report_payment` is `@transaction.atomic`, so a failed save rolls back; the real harm was the 500. The frozen text is left as written, and this entry corrects it.

## Verification

**Commands:**
- `uv run pytest` -- 2094 passed, 4 skipped (before the review fixes; re-run after them, see the session log).
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean.

## Review Triage Log

Three reviewers ran as separate subagents: Blind Hunter on the diff only, and Edge Case Hunter and Verification Gap with the repository. There were 26 findings in total, some of them overlapping.

**Patched**
- The chain test rebuilt the total by hand (Blind Hunter, Verification Gap 1). Verdict: medium. It now uses `household_total` and `form_prices` with every price field at `MAX_PRICE`.
- The matrix was only partly tested (Blind Hunter, Verification Gap 4 and 5). Verdict: medium. Now covered: all three spellings at the bound, a first report rejected with no earlier report, and 10**30 straight to the service.
- «Field error» was proven only by the text on the page (Verification Gap 2 and 3). Verdict: low. There is now a form-level test on both sides of the bound, the HTTP test checks `form.errors["amount"]` and `aria-invalid`, and the tests compare against `AMOUNT_TOO_LARGE` instead of literals.
- The comment's computed «3 200 000 kr» could go stale (Blind Hunter). Verdict: low. The comment now states the derivation and points to the test.
- `TOO_LARGE` was a vague name (Blind Hunter). Verdict: low. It is now `AMOUNT_TOO_LARGE`.
- `2_147_483_647` was a magic number in the test (Blind Hunter, Verification Gap 14). Verdict: low. It now comes from `BaseDatabaseOperations.integer_field_ranges`.
- The spec was unfinished, and the PRD, epics, MT-106, spec 5.1 and the deferred-work row were not updated (Blind Hunter, Verification Gap 8 to 13). All are patched, as listed under Docs.
- The Problem overstated the harm (half-done correction) and claimed the bug was reproduced (Blind Hunter, Verification Gap 6). Verdict: low. Corrected in the Spec Change Log and Implementation Notes.

**Rejected**
- The form imports from the service, and the service imports `kroner` from template tags (Blind Hunter). Verdict: low. This is the same pattern as `MAX_PRICE` in `dashboard/forms.py` and `wedding/services/settings.py`. Edge Case Hunter checked that there is no import cycle.
- There is no model validator or database check constraint (Blind Hunter). Verdict: low. All writes go through `report_payment`, and a constraint would need a migration for a bound that is a product rule, not a storage rule.
- Overpayment headroom is untested (Blind Hunter). Verdict: false. A report above the total already shows the refund message, which is tested in `test_guest_payment_position_follows_the_current_total`. `kroner` and `guest_balance` work at any size.
- A report stored before this change above 10 000 000 kr would block a correction until the amount is lowered (Edge Case Hunter). Verdict: low. The message is clear and nothing gives a 500. The seed reports are 4 000–4 720 kr (`wedding/fixtures/seed.toml`); a stored report above 10 000 000 kr would need a guest to have typed it.
- Prices saved before PR #90 could be above `MAX_PRICE` (Edge Case Hunter, Verification Gap 7). Verdict: low. To break the bound, one person's four prices would need to total more than 1 250 000 kr. The seed cabin price is 1 500 kr (`wedding/fixtures/seed.toml`), and the couple sees every price in the settings preview.
- `rsvp_pay` catches `NotAllowed` but not `InvalidPaymentReport` (Edge Case Hunter). Verdict: low. The branch cannot be reached, because the form checks the same constant first. The gap is older than this change and also applies to the other branches.
