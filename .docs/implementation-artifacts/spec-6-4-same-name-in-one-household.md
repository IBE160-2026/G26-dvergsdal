---
title: 'Story 6.4 follow-up: two people in one household cannot have the same name (DW-33), and DW-76 closed'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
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

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean (as CI)
