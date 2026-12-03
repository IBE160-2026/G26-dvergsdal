---
title: 'Story 4.5: The couple changes the deadline, prices and contact details'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ea053778741443d8b5ae6c1e54692294c3cf8293'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-4-context.md'
  - '{project-root}/.docs/implementation-artifacts/spec-4-4-the-couple-fills-in-or-changes-any-household-s-answer.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The couple cannot change the wedding settings from the admin area, so real prices, contact details, payment details and the RSVP deadline still require code changes.

**Approach:** Add the A12 settings page for the couple and a read-only view for helpers. Validate all values before showing a confirmation preview; save only on the second, one-time POST.

## Boundaries & Constraints

**Always:** Use `wedding.services.settings.update_settings` for writes and `require_couple` for authorization. Keep validation errors before confirmation. The confirmation repeats the date in words and, for a date in the past or within 14 days, reports the unanswered households that will be locked out. Settings remain one row and derived counts are not stored. The page works without JavaScript; with JavaScript the confirmation uses the project's `role="alertdialog"` pattern, focuses the safe action and supports Escape.

**Never:** Do not let helpers save, save on the preview POST, trust editable values from the confirmation page, or warn about changed household totals (Story 8.4). Do not change the guest deadline rule.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Valid edit | Couple submits valid settings | Confirmation shows changed values; second POST saves once and returns to settings with success notice | N/A |
| Invalid values | Negative/fractional price, missing deadline, required contact name empty or overlong text | Bound form shows field errors; settings remain unchanged and no preview appears | Errors identify the field in Norwegian |
| Near deadline | Preview deadline is today through 14 days from today, or earlier | Confirmation states the deadline in words and the count of unanswered households | N/A |
| Repeated confirmation | Same signed confirmation is posted twice | First saves; repeat writes nothing further and returns the current settings | Invalid or altered signature is refused without a write |
| Helper | Helper opens the page or posts either action | Current settings are visible as text; no save controls; write is refused | HTTP 403 |

</frozen-after-approval>

## Code Map

- `dashboard/urls.py`, `dashboard/views.py`, `dashboard/navigation.py` -- add the A12 route, view and active nav link; keep the shared admin frame.
- `dashboard/forms.py` -- existing admin forms; add typed validation for the Settings fields and field labels.
- `dashboard/templates/dashboard/admin_base.html` and `static/css/site.css` -- existing admin frame and design tokens for the page and confirmation.
- `wedding/services/settings.py` -- `SettingsValues` and `update_settings` already validate and write all values atomically; preserve this as the only write path.
- `wedding/models.py`, `wedding/services/answers.py`, `wedding/services/testdata.py` -- `Submission` currently makes answer sends one-time; generalize its kind for a one-time settings confirmation without changing test-data cleanup semantics.
- `wedding/models.py` / `wedding/selectors.py` -- `HouseholdAnswer` and `Settings`; count unanswered households for the deadline preview, not in stored settings.
- `tests/test_settings_service.py`, `tests/test_admin_login.py`, `tests/test_admin_guests_page.py` -- reuse service permission and admin login patterns; add settings route, validation, confirmation, replay and helper coverage.

## Tasks & Acceptance

**Execution:**

- [x] `wedding/models.py` and `wedding/migrations/` -- add the settings confirmation kind to the existing unique submission record so a second POST cannot repeat the write.
- [x] `wedding/services/settings.py` -- make couple confirmation writes idempotent in the same transaction as the settings save; keep system seeding compatible.
- [x] `dashboard/forms.py` -- validate required contact names, optional text lengths, a required date and non-negative whole-kroner prices.
- [x] `dashboard/views.py` and `dashboard/urls.py` -- add a couple-edit/helper-read-only settings route with preview and final-save actions; use signed preview values and count unanswered households only when the deadline is within 14 days or past.
- [x] `dashboard/templates/dashboard/settings.html` and `settings_confirm.html` -- render labeled fields, field errors, a read-only helper view, preview and success states in the admin frame.
- [x] `dashboard/navigation.py`, `static/css/site.css`, and `static/js/settings-confirm.js` -- activate the Settings nav and progressively enhance the preview to the approved dialog behavior without breaking the no-JavaScript page.
- [x] `tests/test_settings_service.py`, `tests/test_admin_settings.py`, and `docs/manual-test-plan.md` -- cover validation, no-write preview, save, replay, helper denial, deadline count and guest/couple behavior after a deadline change.

**Acceptance Criteria:**

- Given valid edits by the couple, when the first POST is submitted, then a confirmation preview shows the changes and no settings or submission row is written; when confirmed, the values are saved once and success is shown.
- Given an invalid price, empty deadline, invalid text length or empty required contact name, when the couple submits, then field errors appear before confirmation and no values change.
- Given a deadline in the past or within 14 days, when the preview renders, then it repeats the full date in Norwegian words and shows the number of unanswered households; other deadlines show no lockout count.
- Given a helper, when settings are opened, then values are plain text without save buttons; any attempted write returns 403 and leaves settings unchanged.
- Given the examiner moves the deadline to yesterday, when a guest opens a link, then the answer is locked; the couple can still edit that answer through Story 4.4.
- Given the confirmation page, when JavaScript is disabled, then the preview and confirm/cancel actions still work as a page; when enabled, the preview is an accessible alert dialog with safe-action focus and Escape cancellation.

## Implementation Notes

- The preview signs every validated value and a fresh UUID. The confirmation form posts only that signature; the settings service records its UUID alongside the settings write in the same transaction. Replays return the current row without another write.
- Helpers use the same route but see only plain text; their POST requests are refused before the signature is examined. The deadline preview counts `Household` rows without a `HouseholdAnswer` and stores no count.
- JavaScript adds `role="alertdialog"`, focuses «Gå tilbake» and routes Escape to that safe action. Without JavaScript, the confirmation is an ordinary page with working POST and link actions.
- The existing admin-routing test expected «Innstillinger» to remain plain text. It was updated to assert the active settings link introduced by this story.

## Spec Change Log

## Review Triage Log

- Quality check 2026-11-28: Re-ran the shared 4.4/4.5 focused regression suite (174 passed) in the clean `28c4425` checkout, with Ruff, djLint and migration checks passing. Added a route test that confirms the saved-settings display rejects POST (405). MT-105 remains the browser check to run manually.
- Manual review found that the first JavaScript enhancement only labelled a regular section as an alert dialog, rather than opening a modal dialog. Replaced it with a native `<dialog>` so focus is contained, Escape and the safe action return to the form, and the no-JavaScript page remains usable (UX-DR29).
- Manual review found that a couple service call without a one-time submission ID could bypass the confirmation invariant. `update_settings` now rejects such writes; duplicate-key races return the already-saved row after the losing transaction rolls back.
- Manual review found that the near-deadline warning used future wording for an already-expired deadline. It now states that unanswered households are already locked out, with a route assertion for both past and current/future dates.
- Three independent review attempts did not return findings because the reviewer agents were unavailable; the manual review above supplied the review pass.

## Verification

**Commands:**

- `uv run pytest tests/test_settings_service.py tests/test_admin_settings.py` -- expected: all settings service and route tests pass.
- `uv run pytest` -- expected: full suite passes.
- `uv run ruff check .` -- expected: no lint errors.
- `uv run djlint --check .` -- expected: no template formatting changes.
- `uv run manage.py makemigrations --check --dry-run` -- expected: no uncreated migrations.

**Results:**

- Focused settings/service/routing tests: 41 passed.
- Full suite: 1739 passed.
- `uv run ruff check .`: passed.
- `uv run djlint --check .`: passed, no formatting changes pending.
- `uv run manage.py makemigrations --check --dry-run`: passed, no changes detected.

**Manual checks:**

- MT-105 was added to `docs/manual-test-plan.md`; browser checks with JavaScript enabled and disabled remain to be run.

## Acceptance review (2026-11-29)

1. [`settings_page`](../../dashboard/views.py) signs the validated preview. [`update_settings`](../../wedding/services/settings.py) saves settings and the one-time submission atomically. HTTP tests prove first POST no-write and replay safety. The saved-view form and stale preview findings below affect the complete workflow.
2. [SettingsForm](../../dashboard/forms.py) and [test_admin_settings.py](../../tests/test_admin_settings.py) cover the specified negative and fractional prices, required deadline and contact name, and text lengths. Phone validation and the supported price range remain open.
3. [The preview template](../../dashboard/templates/dashboard/settings_confirm.html) formats the Norwegian date in words. HTTP tests cover offsets −1, 0, +14 and +15 days and the count boundary.
4. The helper sees values as text. View and service tests each verify write refusal.
5. The deadline test checks that the guest sees the locked receipt after saving yesterday's date. Story 4.4 route tests and MT-104 cover a real couple edit after the deadline.
6. [The enhancement](../../static/js/settings-confirm.js) opens a native alert dialog and focuses the safe action. The server preview is a standalone confirmation page. MT-105 now records the two browser modes and Escape. It does not record the focused element on return, and the handler delegates restoration to browser history.

**P1 · A stale contact or deadline preview can overwrite prices.** The payload contains all settings, and the current-price check only applies if a price impact was shown originally. If prices change after a contact-only preview, that older confirmation can restore them without showing the affected households. Protect the baseline for every confirmation and cover concurrent edits across settings fields. Cross-reference Story 8.4 for the impact preview.

  Done 2026-12-03 in the [stale-preview follow-up](spec-4-5-stale-settings-preview.md): every preview signs the stored row as its baseline, and a confirmation whose baseline no longer matches is refused with the changed fields named and kept. `test_contact_preview_never_restores_prices_saved_in_another_tab` covers the two-tab case.

**P2 · The saved page omits the edit fields.** The successful redirect uses `settings_saved`, which sets `can_edit` without passing the initialized form. [The template](../../dashboard/templates/dashboard/settings.html) then renders a submit button and no editable fields. Verify a followed redirect and a second edit in the HTTP test.

  Done 2026-12-03 in the [stale-preview follow-up](spec-4-5-stale-settings-preview.md): `settings_saved` passes the form with the saved values; `test_saved_page_has_the_fields_for_the_next_change` follows the redirect and saves a second edit.

**P2 · Contact and price validation.** Require digits in a non-empty phone so the footer can form a dialable number. Apply the supported whole-kroner storage bound to settings prices at the form and service, with normal field errors and no preview for out-of-range prices. Keep the approved zero-price case.

**P2 · Confirm the focus return.** Extend MT-105 to assert that cancel and Escape restore focus to «Se over endringene». Add explicit restoration if a supported browser loses the trigger.

## Follow-up from deferred work · 2026-11-29

- [x] **Before local user testing · P1.** Apply Rikke’s approved zero-price behavior to every programme meal row (free wording instead of self-payment). Verify mixed prices, zero and positive amounts. Coordinate the RSVP wording with Story 2.3 and content with Story 7.4. [DW-14](deferred-work.md#dw-14)
- [x] **Before local user testing · P1.** Reject a supplied contact phone without any digit through both settings form and service. Check form feedback and that the previous value remains intact. [DW-22](deferred-work.md#dw-22)
- [x] **Before local user testing · P1.** Handle the maximum supported deadline at the settings boundary or in the Oslo deadline rule. Prove that settings and guest/status routes remain usable at the upper boundary without changing the normal lock rule. [DW-35](deferred-work.md#dw-35)

All three, the price bound (P2 «Contact and price validation») and DW-43 done 2026-12-03 in the [price-zero, phone and deadline follow-up](spec-4-5-price-zero-phone-and-latest-deadline.md). The focus-return check (P2) stays open with MT-105.
