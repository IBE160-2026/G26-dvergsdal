---
title: 'Story 7.2 follow-up: the seeded-consent note in the README and the manual test plan'
type: 'chore'
created: '2026-12-04'
status: 'done'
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

Commits on `docs/docs-7-2-samtykkemerknad`: spec `8cdc42e`, test plan and deferred work `90ae21b`, then the review fixes and the session log.

- **The README was already right; nothing in it changed.** README.md line 86 lists «Synnes tilbaketrekking» in `seed.toml`, and line 187 says the seed contains Synne's withdrawal, her nut allergy is deleted, and `seed_testdata` matches the expected list directly. That sentence replaced the old offset note in `069cce9` (2026-11-30, merged in PR #63, `2ab4e84`). Checked against `wedding/management/commands/seed_testdata.py` (`withdraw_consent` for `consent_withdrawn`), `wedding/fixtures/seed.toml` (Synne: `consent_withdrawn = true`), `wedding/services/consent.py` (deletes `Allergy` rows) and `wedding/fixtures/expected.toml` (`nuts = 0`, `has_allergies = 2`, `nothing_stored = 4`).
- **The tests already prove it on the plain seed.** `tests/test_expected_results.py` and `tests/test_admin_allergy_page.py` use `seeded_with_answers` (`tests/conftest.py`), which only runs `seed_testdata`. `tests/test_seed_testdata.py` checks Synne's given/withdrawn events, the deleted allergy and one withdrawal submission after three seeds. The interim fixture, pin test and `SYNNE_UNTIL_7_2` were removed in `f0b93f8`.
- **What was stale:** the triage row, DW-59 (no closing status, although `spec-7-2-withdraw-consent.md` ticked it on 2026-11-30), and the manual test rows that expected Synne's offset. The test plan got a dated note above the table, like the 2.6d note; dated rows stay as history.
- **Deviation from the frozen Approach (review, E4/B1/V2):** the note covers seven rows, not four: MT-71, MT-75, MT-81, MT-82, MT-85, MT-86 and MT-87. MT-82, MT-86 and MT-87 also recorded Synne's allergy, and MT-81, MT-82 and MT-87 test Gjester and the allergy list, not only Oversikt.
- **Files:** `docs/manual-test-plan.md` (the note), `deferred-work.md` (DW-59 status, triage row), `spec-7-2-withdraw-consent.md` (link to this follow-up on the DW-59 line), this spec.
- **Verification:** `uv run pytest`, `ruff check`, `ruff format --check`, `djlint --check .` and `makemigrations --check` in the worktree (results in the session log). No code or test changed; Story 3.5's fixtures are untouched.

## Review Triage Log

Three layers, run as subagents in parallel: Blind Hunter (B, diff only), Edge Case Hunter (E) and Verification Gap (V).

| # | Layer | Finding | Verdict | Route |
|---|---|---|---|---|
| E1, B2 | E, B | MT-86 (`allergi-notter` 1 `li`) and MT-82 («3 allergirader») also hold Synne's offset, and MT-81's step says «bortsett fra Synne» | medium | patch: both rows and the MT-81 exception are named in the note |
| E3 | E | MT-75's result (30 links, 6 zeros) changes, and the note does not say so | low | patch: the note says Nøtter is now a 0 and not a link (one link fewer because of Synne). Exact totals not given: later stories (payments, epic 5) may have changed other numbers, and nothing was re-run |
| B3, V3 | B, V | The note reads as a re-run that never happened; the plan's rule is a new line per run | medium | patch: the note says the rows were not re-run and names the automated tests that check the same numbers on the seed |
| B4, V1, E5 | B, V, E | The spec was `in-progress` with empty notes while DW-59 already linked it as proof | medium | patch: notes, triage log and `status: 'done'` |
| B1, E4, V2 | B, E, V | Spec (four rows, «Oversikt») and note (five rows) disagree | low | patch: deviation recorded above (the frozen block is not edited) |
| B5, V4 | B, V | DW-59's closing line does not answer the reopen request (fixture, pin test, `SYNNE_UNTIL_7_2`) | low | patch: names `f0b93f8` and DW-85 |
| V5 | V | `spec-7-2-withdraw-consent.md` already ticked DW-59; not cross-referenced | low | patch: the story spec's DW-59 line links this follow-up, and the DW-59 status says only the entry and triage row were stale |
| B6 | B | «2026-12-04, story 7.2: Fra og med story 7.2» reads as if the seed changed on 12-04 | low | patch: «2026-12-04, om story 7.2: Siden story 7.2 (2026-11-30, PR #63)» |
| B7 | B | The triage row mixes finished items with the open 3.5 item | low | patch: «**Still open:**» before 3.5 |
| B8, V6 | B, V | Edits uncommitted and no session log yet | false | the review ran on the working tree before the planned commits; the commits and the log under `.logs/rikke/` follow in this change |
| B9 | B | «(sensorveiledningen, criteria 3 and 6)» mixes languages | false | `sensorveiledningen` is the document's name, used the same way in the 1.1 follow-up spec |
| E6 | E | «until 7.2» wording left in DW-59's summary/evidence, epics.md, the epic 3 retro and specs 2.6d, 2.7, 3.2–3.5 | false | dated history, kept by the frozen decision; deferred-work entries are append-only, and the new status line supersedes them |
