---
title: 'Story 6.5 follow-up: one-time ids after a removal'
type: 'bugfix'
created: '2026-12-03'
status: 'in-progress'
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
- [ ] `wedding/services/removals.py` -- add `forget_data_submissions(*, answer_ids, consent_ids)`, which deletes `ANSWER` ids in `answer_ids` and `CONSENT_WITHDRAWN`/`CONSENT_REGISTERED` ids in `consent_ids`. Call it for the whole household (its `HouseholdAnswer` and all its guests' `Consent` pks) and for one person (that guest's `Consent` pks) before the delete. Docstring names FR-49, AD-4 and AD-20.
- [ ] `wedding/services/testdata.py` -- use the helper for test households, and sweep dangling `ANSWER` and `CONSENT_*` ids. Update the module docstring.
- [ ] `tests/test_household_removals.py` -- cover the matrix. Add a test that `Submission`'s concrete fields are exactly the six above, so a later text field fails it. Add a test that, after a removal, every kept id's `object_id` is either a live row or a kept guard kind.
- [ ] `tests/test_seed_testdata.py` -- a real household's removal ids survive a reseed, and no dangling answer or consent id is left after two seeds.
- [ ] `ARCHITECTURE-SPINE.md` (AD-20), `spec-6-5-remove-a-household-or-a-person.md` (tick the follow-up), `deferred-work.md` (DW-58 status) -- record the rule and link this spec.

**Acceptance Criteria:**
- Given any removal, when it commits, then no `ANSWER` or `CONSENT_*` id points at a deleted row, and the guard ids are still there.
- Given the full test suite, Ruff and djLint, when run, then all pass.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest -q tests/test_household_removals.py tests/test_seed_testdata.py` -- expected: all pass
- `uv run pytest -q` -- expected: all pass (PostgreSQL tests skipped locally)
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check templates dashboard guests` -- expected: clean
