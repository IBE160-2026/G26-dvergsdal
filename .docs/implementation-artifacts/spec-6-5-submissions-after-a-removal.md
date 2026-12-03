---
title: 'Story 6.5 follow-up: one-time ids after a removal'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
baseline_commit: 'bdb1398ebe1206e81efffb76ebe02a0f712ffb5f'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-5-remove-a-household-or-a-person.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `Submission.object_id` is a plain integer. When the couple removes a household or a person, the answers and consent events they owned are deleted, but the `ANSWER`, `CONSENT_WITHDRAWN` and `CONSENT_REGISTERED` ids that pointed at them stay behind, pointing at nothing. Nothing says which ids should outlive a removal. The test-data reset already handles this differently: it deletes every dangling answer id, real ones included, and leaves dangling consent ids alone ([DW-58](deferred-work.md#dw-58), P1 before the local usability test).

**Approach:** One rule for both removal and reset. Ids that point into answer or consent data are deleted in the same transaction as that data. Ids that guard against a stale form are kept: creation, edit, removal, move, link, payment and payment-message ids, which hold only a numeric id and a time. Tests prove that what is kept holds nothing sensitive, and that an old id can never write again or reach new data.

## Boundaries & Constraints

**Always:** Delete only in the same transaction as the removal. Keep `HOUSEHOLD_CREATED` (the 6.5 review showed that deleting it lets a stale form recreate a removed household), `HOUSEHOLD_REMOVED` and `GUEST_REMOVED`, and the payment ids that belong with the voided payments that are kept. Primary keys are never reused (SQLite `AUTOINCREMENT`, PostgreSQL sequences), so a kept id cannot point at a later row. The reset deletes the same kinds for test households, through the same helper.

**Never:** No migration and no new model field. Real payment rows and their ids are not deleted. No change to what the guest or the couple sees.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Remove household | Household with a sent answer, one consent given and one withdrawn, a voided payment | Its `ANSWER` and `CONSENT_*` ids are gone; `HOUSEHOLD_CREATED`, `PAYMENT`, `PAYMENT_VOID` and `HOUSEHOLD_REMOVED` stay | N/A |
| Remove one person | Person with consent events in a household that has answered | That person's `CONSENT_*` ids are gone; the household's `ANSWER` id and other members' consent ids stay | N/A |
| Replay a consent id after removing a person | Old `CONSENT_WITHDRAWN` or `CONSENT_REGISTERED` key for the removed guest | No row is written | `NotAllowed` or `InvalidConsent`, as today |
| Seed twice | `seed_testdata` run twice | No `ANSWER` or `CONSENT_*` id points at a missing row; real households' ids are untouched | N/A |

</frozen-after-approval>

## Code Map

- `wedding/models.py:334` `Submission` -- `key`, `kind`, `object_id`, `source_household_id`, `target_household_id`, `created_at`. No text beyond `kind`. Do not change.
- `wedding/services/removals.py` `_remove_household`, `remove_invitation` -- delete the answer and consent ids before `household.delete()` / `selected.delete()`, inside the existing `@transaction.atomic`.
- `wedding/services/testdata.py` `reset_test_data` -- replace the separate `ANSWER` and `CONSENT_WITHDRAWN` deletes with the shared helper for test households. Keep the dangling-`ANSWER` sweep for rows left by seeds before 2.6d, and extend it to dangling `CONSENT_*`. Under the new rule nothing real can dangle.
- Replay checks to rely on, not change: `answers.py:187` (scoped by household), `consent.py:50` (scoped by guest), `consent_registration.py:38` (scoped by guest and user), `households.py:76` (`HOUSEHOLD_CREATED` refuses).
- `tests/test_household_removals.py` -- `_target()`, `seeded_with_answers` and `test_replaying_the_original_creation_cannot_restore_a_removed_household` are the patterns to follow.
- `ARCHITECTURE-SPINE.md` AD-20 -- add the retention rule as a dated note.

## Tasks & Acceptance

**Execution:**
- [x] `wedding/services/removals.py` -- add `forget_data_submissions(*, answer_ids, consent_ids)`, which deletes `ANSWER` ids in `answer_ids` and `CONSENT_WITHDRAWN`/`CONSENT_REGISTERED` ids in `consent_ids`. Call it for the whole household (its `HouseholdAnswer` and all its guests' `Consent` pks) and for one person (that guest's `Consent` pks) before the delete. Docstring names FR-49, AD-4 and AD-20.
- [x] `wedding/services/testdata.py` -- use the helper for test households, and sweep dangling `ANSWER` and `CONSENT_*` ids. Update the module docstring.
- [x] `tests/test_household_removals.py` -- cover the matrix. Add a test that `Submission`'s concrete fields are exactly the six above, so a later text field fails it. Add a test that, after a removal, every kept id's `object_id` is either a live row or a kept guard kind.
- [x] `tests/test_seed_testdata.py` -- a real household's removal ids survive a reseed, and no dangling answer or consent id is left after two seeds.
- [x] `ARCHITECTURE-SPINE.md` (AD-20), `spec-6-5-remove-a-household-or-a-person.md` (tick the follow-up), `deferred-work.md` (DW-58 status) -- record the rule and link this spec.

**Acceptance Criteria:**
- Given any removal, when it commits, then no `ANSWER` or `CONSENT_*` id points at a deleted row, and the guard ids are still there.
- Given the full test suite, Ruff and djLint, when run, then all pass.

## Implementation Notes

- **Implemented by Claude directly.** The implementation subagent stopped on a dropped connection before changing anything, so the main session implemented the spec.
- `forget_data_submissions` and `CONSENT_KINDS` live in `wedding/services/removals.py`, and `testdata.py` imports both. The reset keeps the sweep of dangling ids for rows left by earlier seeds and removals, now for consent ids as well.
- Tests: five in `tests/test_household_removals.py` (field set, whole household, one person, replay after removal, no primary key reuse) and one in `tests/test_seed_testdata.py` (two reseeds keep a real household's creation and removal ids and leave nothing dangling). The matrix rows map to these in order; the seed row is the last test.
- Mutation checks: with the helper emptied, 3 removal tests fail. With the reset's helper call and sweeps removed, 3 seed tests fail, including two from Story 2.6d.

## Spec Change Log

## Review Triage Log

Blind Hunter (12), Edge Case Hunter (7) and Verification Gap (1 gap, 1 other). Triage by Claude.

- **false.** BH: status «in-review» while DW-58 says done. The spec is set to done in this same run before the commit, so the documents agree when they land.
- **low, patched.** BH: no test that the kept ids are guards. The household test now compares the keys before and after and asserts that the forgotten kinds are exactly `ANSWER` and `CONSENT_*`; the person test asserts that exactly the two consent keys went.
- **low, patched.** BH: `HOUSEHOLD_CREATED` not checked. Covered by the same before-and-after check, and still by `test_replaying_the_original_creation_cannot_restore_a_removed_household`.
- **medium, patched.** BH, ECH and VG (other): the answer half of the primary-key test compared against an unrelated answer and could not fail. The test is now about consents only: Synne's newly registered consent is the highest pk, and the consent registered after the removal must be higher.
- **low, patched.** ECH: `max()` of an empty set and `None` from `first()`. Gone with the rewrite above.
- **low, patched.** BH and ECH: the replay test passes because the person is gone, not because of the forgetting. Its docstring now says so and names the trade-off: a forgotten key is no longer recognised as a repeat, and the guest lookup refuses instead.
- **medium, patched.** VG gap and BH: the new sweep of dangling consent ids had no test, and no test showed a real live consent id surviving a reseed. Added `test_a_seed_removes_orphan_consent_submissions_but_keeps_real_ones`; removing the sweep fails it.
- **low, patched.** BH: the bare `== 1` in the seed test. Now commented (Synne's withdrawal, sent again by each seed).
- **low, patched.** BH: the consent kinds were spelled out again in the tests. Both test files import `CONSENT_KINDS`.
- **low, patched.** BH and ECH: the reset docstring said «real ones stay» and AD-20 said the reset follows «the same rule». Both now say that the dangling sweep reaches real households and why that is safe, and that the reset deletes test payment ids because it deletes those payments.
- **low, rejected.** BH: move the helper into its own module. The rule belongs to removal and the reset reuses it; a new module adds a file and no protection. The «call before the delete» order is in the docstring and both callers follow it.
- **false.** BH: the move path. `move_guest` deletes only the moved person's `PersonAnswer`, which no `Submission` points at; their consent events move with them.
- **low, rejected.** BH: line numbers in the Code Map. The fix would edit this spec's planning section only.
- **maybe-false, deferred (medium if true).** ECH: a re-send of the answer that commits while a removal runs could leave an `ANSWER` id behind. This race between sending and removing predates this change and also concerns the answer row itself.


## Verification

- After the review patches: `tests/test_household_removals.py` and `tests/test_seed_testdata.py`, 52 passed. Mutation: without the consent sweep, the new orphan test fails.

**Commands:**
- `uv run pytest -q tests/test_household_removals.py tests/test_seed_testdata.py` -- expected: all pass
- `uv run pytest -q` -- expected: all pass (PostgreSQL tests skipped locally)
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check .` -- expected: clean
