---
title: 'Story 6.4: Add and edit households'
type: 'feature'
created: '2026-11-29'
status: 'done'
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

## Acceptance Review (2026-11-29)

- **AC1, add a household and up to eight people — met.** `dashboard/household_edit.py` bounds the formset, provides the no-JavaScript add path, and calls `create_household` for the atomic save. `wedding/services/households.py` creates a unique link per person. `test_create_with_contact_details_and_repeat_is_one_household` and `test_server_fallback_adds_a_focused_person_and_caps_tampered_count` cover save, repeat, focus markup and the server cap. The Edge record covers browser focus and normal navigation.
- **AC2, a new person is unanswered and opens follow-up — met for additions.** `update_household` adds a guest without a `PersonAnswer`, and the `HOUSEHOLD_EXPANDED` event feeds attention. The household detail shows «Ikke svart». `test_edit_previews_actual_changes_then_adds_one_unanswered_person` and `test_adding_an_unanswered_guest_adds_an_attention_item` cover the data and attention entry. The separate move recurrence belongs to Story 6.2 and Story 8.1.
- **AC3, tier-2 preview, duplicates and revision — met.** The view compares the contact values and effective payment message and the service checks uniqueness and the roster again before applying the edit. `test_payment_message_duplicates_are_rejected_at_preview_and_confirm` exercises both gates. HTTP checks cover additions, stale edits and role restrictions. The service raises the revision for membership additions only.
- **AC4, invalid entry keeps typed values — met.** The template renders a linked summary and field errors with the bound inputs. `test_invalid_fields_are_named_and_entered_contacts_are_kept` checks missing name, invalid email and retained values. The earlier Edge run exercised focus, cancel and Escape. The error-summary focus enhancement uses JavaScript while validation and error text work on the server.

No additional implementation defect was identified for these acceptance criteria. Story 6.1 records the gap in direct helper-denial tests for `update_household`. The review reran the household editor and follow-up tests and used the recorded browser run for interaction evidence.

## Follow-up from deferred work · 2026-11-29

- [x] **Before local user testing · P2.** *(Done 2026-12-04 in [the same-name follow-up](spec-6-4-same-name-in-one-household.md); moving a guest is DW-111, done 2026-12-04 in [its own follow-up](spec-8-1-move-refuses-same-name.md).)* Verify duplicate display names in a single household across the add/edit form and RSVP legends, errors and summaries. Support distinct field labels or an explanatory admin warning; avoid making real same-name guests impossible to invite. [DW-33](deferred-work.md#dw-33)
