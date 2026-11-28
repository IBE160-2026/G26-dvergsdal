---
title: 'Story 5.2: The couple registers money received and refunded'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
baseline_commit: 'ed912e5'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The couple cannot record payments received or money refunded, so the site cannot establish which households have actually paid.

**Approach:** Store durable positive whole-kroner payment rows with the couple as registrar. Provide the payment registration flow with confirmation and undo by voiding, and seed the fixture payments through the same services.

## Boundaries & Constraints

**Always:** Allow only a couple account or system seed actor to write. Store received/refunded facts and `voided_at`; derive balances and statuses. Refuse a refund above received less prior refunds. Use one-time submission IDs for confirmed write and undo operations.

**Never:** Delete a payment to undo it, allow helpers to write, or implement Story 5.3's payment list and derived status UI.

</frozen-after-approval>

## Code Map

- `wedding/models.py`, `wedding/services/`, `wedding/rules/money.py` -- new payment fact and the only write path.
- `wedding/services/testdata.py`, `wedding/management/commands/seed_testdata.py`, `wedding/fixtures/seed.toml` -- load fixture reports/payments through services and void seeded rows before reset.
- `dashboard/` -- current admin frame, role check and form/confirmation patterns; household detail is not yet present, so this story must add only the smallest route needed by its AC.
- `tests/test_seed_testdata.py`, `tests/test_payment_rules.py` -- seed, validation and payment-state coverage.

## Tasks & Acceptance

- [x] Add `Payment`, its migration and service validation/authorization/voiding.
- [x] Add the couple registration and confirmation/undo flow with route tests.
- [x] Extend seed/reset through the services and assert repeatable fixture data.
- [x] Add automated tests, manual-test row and verification results.

## Implementation Notes

- Follow-up review (2026-11-28): a service refusal could crash when the view attached an error to an unbound form. The view now uses the shared error notice, retaining the submitted refund amount. Success messages use the session once, so a URL cannot enable immediate undo for an older payment or show an obsolete success message on a failed submission.
- The confirmation currently identifies the transaction type. Displaying the projected household status is tracked under Story 5.3, where the household payment state is assembled from the ledger and RSVP total.

## Review Triage Log

- `medium` / patch — the first review found that an older active registration could not be selected and confirmed before undo. The household-local history now exposes active rows only; the just-created row can be immediately undone, while any older row opens a confirmation. This is not Story 5.3's cross-household payment list.
- `low` / patch — the registration confirmation named only a kind and amount. It now says whether the amount will be registered as received or refunded, without calculating Story 5.3's derived household status.
- `medium` / patch — reset depended on unspecified queryset order when a fixture refund followed a receipt. It now voids newest fixture rows first and the seed test asserts all configured payment facts are replaced while real ones remain.
- `medium` / patch — a competing request with the same one-time submission ID could fail after the first lookup. Nested savepoints now discard the losing write and return the previously recorded payment for both registration and undo.
- `medium` / patch — route authorization, refund-funded receipt undo, older-undo confirmation and observable fixture payment data were untested. Focused tests now cover all four paths.
- `false` — the review's earlier full-suite concern no longer applies: after its fixes, `uv run pytest` completed with 1,771 passing tests.

## Verification

- `uv run ruff check wedding dashboard tests/test_registered_payments.py tests/test_seed_testdata.py` -- passes.
- `uv run python manage.py makemigrations --check` -- no changes detected.
- `uv run pytest tests/test_registered_payments.py tests/test_seed_testdata.py tests/test_only_services_write.py` -- 38 passed before review fixes; after the fixes, `uv run pytest tests/test_registered_payments.py tests/test_seed_testdata.py` -- 38 passed.
- `uv run pytest tests/test_answers_service.py tests/test_front_page_status.py tests/test_payment_reports.py tests/test_rsvp_receipt.py` -- 121 passed after their fixture expectations were updated for seeded payment facts.
- `uv run pytest` -- 1,771 passed after review fixes.
- Follow-up: 75 focused tests passed, including the two refusal regressions. MT-107 passed in Edge at 393 × 852 with JavaScript disabled and an isolated database.
