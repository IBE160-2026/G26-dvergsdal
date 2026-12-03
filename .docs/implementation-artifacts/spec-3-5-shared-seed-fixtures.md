---
title: 'Story 3.5 follow-up: one place loads seed.toml and finds a seed guest in the tests'
type: 'refactor'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-3-5-tests-prove-the-numbers-match-the-expected-results-list.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The last open part of the triage row «Before hand-in or when next editing the area» is Story 3.5's shared test fixtures. DW-85 (the interim `seeded_with_synne_withdrawal` fixture) is already closed by Story 7.2, so what is left is DW-84: `guest_id` is written twice (`tests/test_expected_results.py`, `tests/test_overview.py`), and `seed.toml` is read with its own path and `tomllib` call in many test modules (`test_admin_allergy_page.py`, `test_expected_results.py` and nine more), while `expected.toml` already has one loader, `load_expected()` in `tests/helpers.py`. The examiner reads duplication as a sign of unreviewed KI code (criterion 5, «Typiske varseltegn»).

**Approach:** Add `SEED_FILE`, `load_seed()` and `guest_id()` to `tests/helpers.py`, next to `load_expected()`, and use them in every test module that reads `seed.toml` or `expected.toml` itself or defines `guest_id`. No test is added, removed or loosened: the same number of tests pass before and after, and every assertion is unchanged.

**Decisions (Claude, on the delegation):**
- `load_seed()` returns a freshly parsed dict per call, like `load_expected()`, and each module keeps its own `SEED = load_seed()`. A single shared module-level dict would let one module's mutation leak into another; none mutates it today, but the function costs nothing.
- `tests/test_seed_files.py` (which tests the two files themselves) also switches to the helpers; its private `load()` goes.
- `tests/test_seed_testdata.py` keeps reading `SEED_FILE`'s raw text for its broken-file tests; it imports `SEED_FILE` from helpers.
- The three local `_get` helpers stay, as DW-25 decided.

</frozen-after-approval>

## Implementation Notes
