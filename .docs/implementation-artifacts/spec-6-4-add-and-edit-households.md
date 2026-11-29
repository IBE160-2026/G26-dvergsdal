---
title: 'Story 6.4: Add and edit households'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
route: 'dispatch'
baseline_commit: '0dd8a38f936e0937310d7c91233203dbc0ccb056'
---

<frozen-after-approval reason="Story 6.4 in epics.md">

## Intent

Let the couple create and edit a household from Gjester and its household detail page. Each person has a required name and optional contact fields, up to eight per household. New people receive their own link and start without a person answer.

## Boundaries & Constraints

FR-49, FR-71, AD-3, AD-8, AD-9, AD-20, UX-DR44. The couple alone may write. A server form validates each person, retains typed input, and has a focused first error summary. More rows can be added with the new name field focused. Edits preview the actual contact and effective payment-message changes as protection tier 2. A duplicate derived or adjusted message names the other household before saving. Existing answers and codes remain with their people. A membership change raises the RSVP revision and opens follow-up for an unanswered new person. Removals belong to Story 6.5.

</frozen-after-approval>

## Code Map

- `dashboard/household_edit.py`, the add/edit and confirmation templates, and `static/js/admin-household-edit.js` implement the couple-only flow. The server can also add a fieldset when JavaScript is unavailable.
- `wedding/services/households.py` reuses the current validation, code generator and duplicate payment-message check. It writes records and submission ids in one transaction. The signed preview identifies the roster version and its proposed values. The service checks that version and the duplicate message again just before saving.
- `Submission.HOUSEHOLD_EXPANDED` distinguishes membership additions from contact edits. Its timestamp lets the attention list treat a later addition as a new event without changing the existing RSVP answer.

## Tasks & Acceptance

- [x] Add the bounded person formset, payment-message preview, protected save and repeat submission checks.
- [x] Preserve the current contacts on stale or invalid saves and raise the revision only when adding members.
- [x] Verify the normal admin links and the browser focus behavior.
- [x] Verify that adding an unanswered person opens an attention item.

## Verification

- `uv run pytest tests/test_admin_household_edit.py tests/test_households.py tests/test_payment_messages.py tests/test_admin_attention.py`: 62 passed.
- `uv run manage.py makemigrations --check`, targeted Ruff and djLint, and `node --check` passed.
- Edge with Playwright at 360 px, using a separate seeded database: add-row focus, error summary and preserved input, create and edit from normal admin links, modal focus on Avbryt, Escape preserving the edits, changed payment-message preview, and no horizontal overflow passed.
