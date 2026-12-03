---
title: 'Story 7.2 follow-up: the seeded-consent note in the README and the manual test plan'
type: 'chore'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-7-2-withdraw-consent.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The triage row «Before hand-in or when next editing the area» still lists Story 7.2 «for the README's outdated seeded-consent note» (DW-59). Before Story 7.2 the README said the seed stores Synne's nut allergy and the tests add her withdrawal themselves. An examiner who runs `seed_testdata` and compares Oversikt with `expected.toml` must find the README, the test plan and the numbers in agreement (sensorveiledningen, criteria 3 and 6).

**Approach:** Check the README against what `seed_testdata`, `seed.toml` and `expected.toml` do now, and correct what is wrong. Close DW-59 and the triage row with evidence. The manual test rows for Oversikt (MT-71, MT-75, MT-81, MT-85) still expect Synne's offset «til story 7.2»: add a dated note above the table, the same way the plan already notes the 2.6d change, instead of rewriting dated rows.

**Decisions (Claude, on the delegation):**
- If the README is already correct, it is not rewritten for the sake of it; the finding and its evidence go in this spec and in deferred-work.md.
- The manual test plan keeps its history (its own rule: a new line per run, old rows stay). A dated note says what a re-run of the four rows shows now. `epics.md` implementation notes are dated history and stay as they are.
- Out of scope: Story 3.5's shared test fixtures (the other part of the same triage row) and any test or code change.

</frozen-after-approval>

## Implementation Notes

