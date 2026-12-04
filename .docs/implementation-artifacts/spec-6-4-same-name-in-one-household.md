---
title: 'Story 6.4 follow-up: two people in one household cannot have the same name (DW-33), and DW-76 closed'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-4-add-and-edit-households.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** DW-33: the RSVP form names each person by their name in legends, error lines and the error summary («Kommer Ola?»), so two people in one household with the same name read the same, and the guest cannot tell whose answer is whose. The couple can type two equal names today when they add or edit a household. Spec-6-4 says: give distinct labels or warn, but do not make real same-name guests impossible to invite.

**Approach:** The household form (add and edit) refuses a name that is equal to an earlier person's in the same household, compared without case and extra spaces. The error sits on the later person's name field, in the existing error summary, and says how to fix it: «Navnet er likt navnet til person N. Skriv noe som skiller dem, for eksempel etternavnet.» Same-name guests can still be invited, written so they can be told apart («Ola Hansen», «Ola d.y.»). The comparison is a pure rule in `wedding/rules/households.py`, next to the other household rules.

**Decisions (Claude, on the delegation):**
- An error, not a warning that can be ignored: a household with two equal names breaks the guest's own form, and the fix costs the couple one word.
- Only the household form checks it. Moving a guest into a household (Story 8.1) is being reworked in a parallel session; the same rule there is recorded as a follow-up, not done here.
- DW-76 is closed without code: `frame()`'s override in `dashboard/errors.py` is one line with a docstring that says why (the helper's read-only line belongs to working pages only), and a parameter would add API for one caller; the muted italic note it mentions is now a normal link («Se hva alle har svart» in `overview/_progress.html`), checked by the polish sessions.

</frozen-after-approval>

## Implementation Notes

Branch `fix/fix-restpunkter-3`: spec, code and tests, review fixes, documents.

- **Files:** `wedding/rules/households.py` (`same_name_as_earlier`), `dashboard/household_edit.py` (`PersonFormSet.clean`, `SAME_NAME`), `tests/test_households.py`, `tests/test_admin_household_edit.py`, `dashboard/templates/dashboard/overview/_progress.html` (a stale comment only).
- **Where the check sits:** in the formset's `clean`, after each person's own validation, so the error goes on the later person's name field and into the existing error summary («Person 3 · Navnet er likt navnet til person 1. …»). `aria-describedby` is set by hand because `PersonForm.full_clean`, which sets it for the other errors, has already run.
- **Changed in review (within the intent):** the first key was `" ".join(name.split()).casefold()`. The Edge Case Hunter showed that a decomposed «Å», a zero-width space or a fullwidth letter made two names that read the same pass, and that `casefold` refused «Strauß» next to «Strauss», which look different. The key is now NFKC, without zero-width characters, spaces collapsed, `lower()`.
- **Only the form checks.** The confirm step saves the signed preview, and a preview cannot be built with equal names. The services do not check: the seed is guarded by a test instead, and moving a guest (Story 8.1, reworked in a parallel session) is DW-111 (done 2026-12-04 in [a follow-up](spec-8-1-move-refuses-same-name.md): `move_guest` checks with the same rule).
- **An existing household with equal names** (none in the seed; it could only come from before this rule or from a move) can no longer be saved until one name is changed. That is intended: the household's own RSVP form is already unclear, and the error says what to do.
- **Fails against old code:** with `dashboard/household_edit.py` reverted, the two form tests fail (the old code saved and redirected, or built a preview).

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean (as CI)

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 9), Edge Case Hunter (E, 11), Verification Gap (V, 12).

- B1 / E1 only the form checks, not the services — low, rejected for the form's own paths: the confirm step saves only a signed preview that passed the rule. The seed got a test (`test_no_seed_household_has_two_people_with_the_same_name`).
- E2 a confirmation signed before this deploy can still save equal names — low, rejected: the token lives one hour and needs a preview made before the deploy with equal names.
- E3 / V1 moving a guest can create equal names — medium, deferred (DW-111); the move is being reworked in a parallel session. Done 2026-12-04 in [spec-8-1-move-refuses-same-name.md](spec-8-1-move-refuses-same-name.md).
- B2 / E4 / V12b a household that already has equal names is locked out of saving — low, patched in the spec as intended (Implementation Notes).
- B3 / E5 / V12a no Unicode normalisation (NFD, zero-width, fullwidth) — low, patched (NFKC, `_INVISIBLE`, five parametrised cases).
- E6 `casefold` refuses «Strauß» and «Strauss» — low, patched (`lower()`).
- E7 «Ola» and «OLA» are refused although they look different — false as a bug: intended (a screen reader reads them the same), now in the rule's docstring and EXPERIENCE.md.
- E8 an earlier invalid name hides the repeat until the next submit — low, rejected: the required or length error comes first, and the repeat shows on the next try.
- B4 `aria-describedby` is overwritten, not appended — false: no name field has help text or another describer; it is the same pattern as `PersonForm.full_clean`, which the Edge Case Hunter confirmed is needed.
- E9 relies on Django rendering the error id — low, rejected: the test pins `aria-describedby` and the `-error` id together.
- B5 the earlier person's field gets no marker — low, rejected: the message names «person N», the number in that person's legend; the test now pins «Person 1».
- B6 / V the 302 test checks only the status — low, patched (both names saved).
- B7 no test of a corrected form going through — low, rejected: `test_people_with_the_same_first_name_can_be_told_apart` is that save.
- B8 `repeats` not annotated — low, patched.
- B9 / V2 / V3 / V6 / V7 / V8 DW-33, DW-76, spec-6-4, spec-6-1 and this spec not updated — low, patched in the documents commit.
- V4 the DW-76 rationale said «a normal link» although it is muted — low, patched (the DW-76 status names `ink-muted`, 5.50:1, measured in DW-81).
- V5 `_progress.html`'s comment says the note is plain text — low, patched.
- V9 EXPERIENCE.md A6a lacks the new copy — low, patched (dated note).
- V10 PRD FR-49 has no trace — low, patched (dated note).
- V11 no manual test row for focus in the error summary — low, rejected: the summary, its focus and its links are the existing ones MT-114 covers; only the text is new.
- E10 add-person and back do not show the error — false as a bug: errors show only on save or preview, as for every other field.
- E11 the RSVP form really labels people by name — confirmed (`who_fields.html` legend, `forms.py` error texts).
