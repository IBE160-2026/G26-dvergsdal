---
title: 'Story 6.1: Helpers see everything and change nothing'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** A helper can see the overview, but opening the answer page denies access to the contents of the answer. The service refusals are spread across tests and there is no check that the working admin pages all follow the read-only design.

**Approach:** Render stored household answers as text for a helper, using the same answer summary as the receipt and the shared admin frame. Cover the read-only pages, the absence of personal links and the refusal of current admin write services through an actual helper actor (FR-46, NFR-4, AD-6, AD-10, UX-DR35).

</frozen-after-approval>

## Implementation Notes

- A helper opening the first RSVP route, a known step, or the check page sees one summary of the stored answers in the admin frame. An unanswered household has an explicit empty state. The view reads the receipt's answer parts and total and has no editable fields. The settings and payment pages use their existing read-only variants.
- The answer editor and summary share the household route. A helper POST still receives 403 before the form binds data, while the protected services independently refuse a helper actor.
- Coverage includes the overview, count details, guest and allergy lists, current settings, payment list and payment history. No guest codes or copy-link controls appear in those responses. New admin write services extend `tests/test_admin_helpers.py`.

## Review Triage Log

- Older assertion that every helper answer request returns 403 applied to the form before a read-only view existed. The replacement checks visible saved values, hidden controls, and an unanswered household. The existing POST refusal checks remain.
- The first run exposed two incorrect test assumptions. The coming-household count uses `kommer-husstander` and the payment-message write requires a submission UUID. The tests now exercise those actual contracts.

## Verification

- `uv run pytest tests/test_admin_rsvp.py tests/test_admin_helpers.py tests/test_only_services_write.py tests/test_architecture_imports.py` passed with 35 tests.
- Ruff and djLint passed for the changed Python and template files.

## Acceptance Review (2026-11-29)

- **AC1, shared read-only pages — partially met.** `dashboard/navigation.py` and `dashboard/templates/dashboard/admin_base.html` put the read-only message under Admin navigation. `tests/test_admin_helpers.py` verifies the overview, counts, guests, allergies, settings, payments and payment history, and `tests/test_admin_rsvp.py` covers the answer routes and unanswered state. The older helper answer view has a consent-filtering gap below.
- **AC2, no invitation codes or copy controls — met.** The same HTTP tests assert neither appears in the helper responses. `config/admin_household.py` defers `code` and never builds the `links` list for helpers. `test_helper_can_read_household_and_never_receives_codes` also checks the household detail page.
- **AC3, every write denied at the service — implementation met, test coverage incomplete.** `require_couple` protects the original six writes named by `test_every_couple_service_refuses_a_helper_actor`. Later services have the same guard. Direct service tests also cover both attention actions and guest moves. The tests for `update_household`, `remove_invitation`, `rotate_guest_link` and `register_consent` stop at the route guard on helper requests, so they do not establish the service-level denial. The RSVP HTTP tests cover both editing endpoints.

### Review Findings

- [x] **P1 · Filter the helper RSVP summary by current allergy consent.** *(Done 2026-11-30 in [spec-6-1-helper-summary-follows-consent.md](spec-6-1-helper-summary-follows-consent.md).)* `config/admin_rsvp.py:33` passes `sent_answer()` to `receipt_parts()` with only `normalise_answer()`. This normalization drops entries for guests who are not coming but retains a stale allergy row for a coming guest even without current consent. The household detail independently filters such rows, and `test_household_suppresses_a_stale_allergy_row_when_consent_withdrawn` verifies that protection only there. Reuse the consent-filtered stored-answer read across the admin summaries and cover the helper route with a stale-data regression test before using real records.
- [ ] **P2 · Complete the helper service denial tests.** Cover `update_household`, `remove_invitation`, `rotate_guest_link` and `register_consent` in the service test matrix and assert they leave records untouched.

The review reran the HTTP and service tests. The existing DOM tests verify the read-only labels and absence of controls. A new screen-reader pass was outside this review.

## Follow-up from deferred work · 2026-11-29

- [x] **When next editing admin framing · P3.** *(Closed 2026-12-04 without code, see DW-76 and [the DW-33 follow-up](spec-6-4-same-name-in-one-household.md).)* Keep helper read-only wording and error-page access behavior consistent if touching admin framing. The note contrast is in the pretest polish story. [DW-76](deferred-work.md#dw-76)
