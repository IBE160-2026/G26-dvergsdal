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

## Acceptance review (2026-11-29)

1. [Migration 0013](../../wedding/migrations/0013_alter_submission_kind_payment.py) creates the ledger. The [current model](../../wedding/models.py) keeps positive integer amounts, received or refunded kind, registrar, timestamps and durable voids. [Service tests](../../tests/test_registered_payments.py) verify amount limits, role restrictions and the stored registrar.
2. [The payment view](../../dashboard/views.py) signs the registration and [the preview](../../dashboard/templates/dashboard/payment_confirm.html) shows the projected amount and status. A second POST saves, then the redirect renders the registration and undo. MT-107 covers the full browser path without JavaScript. The tier-2 interaction and stale consequence gaps below remain.
3. Voiding writes `voided_at`. Route tests cover direct undo immediately after registration and a separate confirmation for older rows. The idempotent confirmation replay below can re-enable immediate undo on an older row.
4. Refund validation runs when previewing and again under the transaction at save. Tests exercise refusal and preserving the amount, including when the ledger changes after preview.
5. [The seed command](../../wedding/management/commands/seed_testdata.py) uses the payment and report services. [Test-data reset](../../wedding/services/testdata.py) voids seed entries before removing fixtures. [The seed regression](../../tests/test_seed_testdata.py) checks repeatable results and preservation of real data.

**P1 · An older registration can regain immediate undo.** *(Done 2026-12-03 in [a follow-up](spec-5-2-payment-confirmation-replay.md).)* The registration service returns the existing payment on replay and the view always stores its ID in the session as just registered. A repeated valid confirmation can therefore give an older active row the same direct undo as a new registration. Distinguish a new write from a replay before setting the session notice and add an HTTP regression for replay after the original success notice was consumed.

**P2 · Confirm against the current payment consequence.** *(Done 2026-12-03 in [the same follow-up](spec-5-2-payment-confirmation-replay.md).)* The signed preview carries operation and amount but no payment baseline. An intervening ledger, price or answer change can invalidate the displayed new status even though the operation remains valid. Revalidate the preview's consequence before saving and request a fresh confirmation when it differs. Story 5.3 supplies the shared derived position. Keep the existing stricter refund rejection.

**P2 · Complete the tier-2 interaction.** *(Still open; routed to the [pretest polish story](spec-pretest-polish.md) as a deferred-work entry on 2026-12-03.)* Registration and older undo use server confirmation pages. The templates provide no alert dialog with JavaScript, and the older undo preview has no visible cancel action or projected status. Preserve the confirmation pages while adding the planned safe-focus dialog, Escape and trigger focus restoration. Give the registration result the status and focus behavior defined in EXPERIENCE and extend MT-107 to cover the JavaScript path.

**DW-112 · Back and «send again» after a registration.** *(Done 2026-12-04 in [a follow-up](spec-5-2-back-and-resend-is-a-replay.md).)* The form now carries its one-time id from when it is shown, so a re-posted form is answered as a replay.

**P2 · Reset seed ledgers after valid corrections.** *(Done 2026-12-03 in [the same follow-up](spec-5-2-payment-confirmation-replay.md).)* The reset voids active rows newest first. A test household can have an older active refund backed by a newer receipt after the original receipt was voided. The reset can then fail on the newer receipt and leave the fixture unchanged. Void active refunds before active receipts during fixture reset and cover an edited seed ledger. Keep the normal undo invariant in place.

The sprint record lists this story as `review`. The pre-existing spec frontmatter has `done` from the build.
