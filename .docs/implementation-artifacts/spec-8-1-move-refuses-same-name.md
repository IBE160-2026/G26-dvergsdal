---
title: 'Story 8.1 follow-up: a move cannot give a household two people with the same name (DW-111)'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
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

