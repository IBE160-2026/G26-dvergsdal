---
title: 'Story 3.5 follow-up: one place loads seed.toml and finds a seed guest in the tests'
type: 'refactor'
created: '2026-12-04'
status: 'done'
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

Commits on `test/test-3-5-felles-testdata`: spec `d253b09`, helpers and the 13 modules `40dc48f`, review fixes, then the documents.

- **DW-85 checked first, not coded:** `seeded_with_synne_withdrawal`, `SYNNE_UNTIL_7_2` and the seed-alone pin test have no match in `tests/` or `wedding/`; `seed_testdata.py:229` calls `withdraw_consent`, and `test_seed_testdata.py:553-559` checks Synne's GIVEN and WITHDRAWN rows. Removed by Story 7.2 in `f0b93f8`. So DW-84 was the only open part.
- **Files:** `tests/helpers.py` (`SEED_FILE`, `EXPECTED_FILE`, `load_seed()`, `guest_id()`). The intent's count was one short: 12 modules read `seed.toml` themselves (admin_allergy_page, answer_rules, error_pages, expected_results, form_steps, front_page, guest_privacy, log_masking, private_invitation, rsvp_who_is_coming, seed_files, seed_testdata), and `test_admin_count_page.py` read `expected.toml` with its own path. All 13 now use the helpers; `test_answer_rules.py` and `test_seed_files.py` lost their unused `FIXTURES`. `guest_id` was removed from `test_expected_results.py` and `test_overview.py`.
- **Left local on purpose** (the 3.5 follow-up says consolidate only where behaviour and signature match): `household_id` in `test_expected_results.py` (goes through the seed dict), `_household_id` with `name__iexact` in `test_admin_payments.py` (on SQLite `iexact` folds only ASCII, unlike `str.lower()`), the per-module flattened guest lists (each has its own shape), and the three `_get` helpers (DW-25).
- **Verification:** `origin/main` (`0baefbf`, clean detached worktree) and this branch both give `uv run pytest` 2124 passed, 4 skipped. Ruff, Ruff format, djLint and `makemigrations --check` clean. The Edge Case Hunter compared `tomllib.load` (binary) with `tomllib.loads` (text) on both files: equal dicts.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 8), Edge Case Hunter (E, no bugs, 2 nits), Verification Gap (V, 11).

| # | Finding | Verdict | Route |
|---|---|---|---|
| B2 | `guest_id` raises a bare `StopIteration` on a typo and never checks uniqueness | low | patch: it asserts exactly one match and names the key. `name__iexact` rejected: SQLite folds only ASCII |
| B5 | `load_expected()` builds its path inline while `SEED_FILE` is a constant; `load_seed()` docstring too narrow | low | patch: `EXPECTED_FILE`, docstring says «every test that needs it» |
| B1 | `household_id`, `_household_id` and an inline `name__iexact` lookup remain | low | reject: different behaviour (see above); the 3.5 follow-up limits consolidation to matching behaviour |
| B3 | `test_programme_page.py` hard-codes the seed's meal prices | false | the page test compares with hand-written numbers on purpose, like expected.toml (FR-69): a number read from seed.toml would follow a wrong seed |
| B4 | The flattened guest list is rebuilt in seven modules | low | reject: names, dicts by key, dicts by code; one helper would need options |
| B6 | Nothing stops the duplication from returning | low | reject: a guard test changes the test count this change must keep, and Ruff/review cover it |
| B7, V6–V9, E2 | Spec status, DW-84, triage row and the 3.5 checkbox not updated | low | patch: all updated in this change |
| B8, V4, E1 | The intent says «nine more», it is ten more plus `test_admin_count_page.py` | low | patch: corrected here (the intent is frozen) |
| V1–V3 | Test counts, lint and parse equivalence unrecorded | low | patch: recorded under Verification |
| V5 | The app's `SEED_PATH` and `helpers.SEED_FILE` can drift | false | deliberate: the tests read the file independently of the code under test; a wrong `SEED_PATH` fails `test_seed_testdata.py` (7 households, 14 guests) |
| V10 | 3.5 spec and epics.md describe the Synne fixture in the present tense | low | patch for the 3.5 spec (dated note); epics.md rejected: its 3.5 note is plan history, and the 7.2 story owns the removal |
| V11 | No session log yet | low | patch: logged with `sesjonslogg` |
