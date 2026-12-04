---
title: 'Story 8.1 follow-up: a move cannot give a household two people with the same name (DW-111)'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-8-1-move-a-guest-to-another-household.md'
  - '{project-root}/.docs/implementation-artifacts/spec-6-4-same-name-in-one-household.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** DW-111: the household form refuses two people whose names read the same (DW-33, `same_name_as_earlier`), but moving a guest (Story 8.1) does not check names. «Ola» can be moved into a household that already has «ola», and that household's RSVP form then names two people the same, and the household form cannot be saved until one is renamed.

**Approach:** The move refuses it with the same rule. The check sits in `move_guest` (so no path around it) and also in the choice step of the move page, so the couple is told before the confirmation dialog instead of after «Flytt». The message names the person already in the target household and says how to fix it.

**Decisions (Claude, on the delegation):**
- Text: «Mål-husstanden har allerede en person som heter «{existing name}». Gi en av dem et navn som skiller dem, for eksempel med etternavnet, før du flytter personen.» It follows the DW-33 wording («Skriv noe som skiller dem, for eksempel etternavnet») and the move's other refusals («Mål-husstanden har endret seg», «… før du flytter personen.»). The rule and its text live in `wedding/rules/households.py` (`move_name_problem`), next to `household_size_problem`, so the service and the page cannot drift apart.
- Only the moved person's name against the target's people. Two equal names already in the target (from before DW-33) do not block a different person's move; the household form already shows that problem when the household is next edited.
- The service raises `InvalidHousehold`, which the confirm step already shows in its error slot; the choice step puts the same text on the «Flytt til» field.

</frozen-after-approval>

## Implementation Notes

Branch `fix/fix-siste-rester`: spec, code and tests, review fixes, documents.

- **Files:** `wedding/rules/households.py` (`move_name_problem`; `_INVISIBLE` widened in review), `wedding/services/moves.py` (`move_target_problem`, used by `move_guest`), `dashboard/moves.py` (`MoveChoiceForm.refuse`, the choice step), `dashboard/templates/dashboard/household_move.html` (the field error), `tests/test_guest_moves.py`, `tests/test_households.py`.
- **Where the checks sit:** `move_target_problem(target, guest)` gives the service's target refusals in its order: a full target first, then a same-reading name. The service raises it as `InvalidHousehold` after its replay, version and last-member checks; the choice step shows it on «Flytt til» before any confirmation is signed.
- **The service check is the guard; the page check is what the couple sees.** On the page, a name clash cannot appear between the choice and «Flytt» without changing a household's profile, which the version check refuses first («Mål-husstanden har endret seg»). Only a confirmation signed before this deploy (it lives an hour) reaches the service's refusal in the confirm slot. The service test covers the refusal itself.
- **Changed in review (within the intent):** the choice step now also refuses a full target (the service's text, same order), so the couple is never told to rename someone for a move that could not go through anyway. The field error is a `<p id="id_target_id-error">` tied to the list with `aria-invalid` and `aria-describedby`, and the list gets `autofocus`, like the household form's errors; before, it sat in a `role="alert"` div that was already in the page at load. The shared DW-33 rule now also ignores the soft hyphen, word joiner and direction marks, which NFKC keeps.
- **Fails against old code:** with `wedding/services/moves.py` and `dashboard/moves.py` reverted, the three service cases and the page test fail; with only `dashboard/moves.py` reverted, both page tests fail.
- **Browser:** MT-132 in Edge at 360 × 560, with and without JavaScript.

## Verification

**Commands:**
- `uv run pytest` -- 2222 passed, 4 skipped before review; all pass after the review fixes (see the PR checks).
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 10), Edge Case Hunter (E, 4), Verification Gap (V, 13).

- B1 a raw U+200B in the test source — low, patched (written as `​`).
- B2 / V6 spec unfinished — low, patched (this section).
- B3 / V7 / V8 / V9 deferred-work, spec-6-4, spec-6-4 follow-up and Story 8.1 spec not updated — low, patched in the documents commit.
- B4 / V4a no unit test of `move_name_problem` — low, patched (table test: empty target, no clash, repeats already in the target, a blank name, the target's spelling is quoted).
- B5 / V3 the page test picked an arbitrary target, could overfill it, and asserted always-true things — low, patched (Sigmund's household by name, the error on `target_id`, the list's attributes).
- B6 / V1 the confirm-slot refusal is unreachable on the page — false as a bug: the version check refuses first; written above as the guard.
- B7 / E1 / V4c the choice step names a clash but not a full target, so the couple could be asked to rename for an impossible move — medium, patched (`move_target_problem`, `test_move_page_names_a_full_target_before_a_same_name`).
- B8 no link to edit either household — low, rejected: the page's «Avbryt» goes back to the source household, and the target is one click from Gjester; links would add a new navigation pattern to the move page.
- B9 `target_members` computed before the `None` check — low, patched.
- B10 / V13 no session log — low, patched (log 902; the open DW-111 line in `issues.md` closed).
- E2 the choice error was not tied to the list or focused — medium, patched (see above; MT-132).
- E3 soft hyphen, word joiner and direction marks pass the shared rule — low, patched (`_INVISIBLE`, two new rows in `test_same_name_as_earlier_ignores_case_and_spaces`). A name of only invisible characters stays skipped (the household form's required check sees it as text; the same as before).
- E4 the household services do not check names — low, rejected: older than this change; the form is the only path that creates households besides the seed, which has a test (spec-6-4-same-name-in-one-household.md).
- V2 the service test did not check that both households are unchanged — low, patched (revisions and the guest's answer).
- V4b decomposed and fullwidth names only tested in the rule — low, rejected: the move calls the same rule, whose table covers them.
- V5 no test that renaming lets the move through — low, patched (end of the service test).
- V10 / V11 PRD FR-50 and EXPERIENCE.md A6a silent — low, patched (dated notes).
- V12 no browser check of the refusal — low, patched (MT-132, run in Edge).
