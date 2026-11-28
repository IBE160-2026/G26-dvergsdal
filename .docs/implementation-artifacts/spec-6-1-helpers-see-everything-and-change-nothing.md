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
