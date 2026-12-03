---
title: 'Story 4.2 follow-up: what the conflict notice blames, and a form that loses its cookie'
type: 'bugfix'
created: '2026-12-03'
status: 'ready-for-dev'
baseline_commit: 'e60a63767003e94cc6c5027e9f252611a0101482'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-4-2-no-answer-is-overwritten-without-anyone-seeing-it.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Two holes remain in Story 4.2, both P1 before the local usability test. (1) [DW-56](deferred-work.md#dw-56): the refused-send notice says «<name> sendte et svar … etter at du begynte» whenever the revision moved. Today five things other than a send also raise `Household.revision`: a consent withdrawal, a consent the couple registers, a guest added to the household, a move, and a person removed. Only moves are recognised (through a `Submission` time query), so after the others the notice blames a send that happened before the guest started. (2) [DW-87](deferred-work.md#dw-87): a step rendered from a cookie draft has no hidden `revisjon`, except on step 5. If the cookie is lost before the next POST, the form is seeded at the newest revision, and another member's newer answer can be overwritten with no notice.

**Approach:** (1) The stored answer records the household revision its send produced (`HouseholdAnswer.revision`). The notice names the sender and time only when that is still the household's revision, which means the last change was that send. Otherwise it says «husstanden er endret etter at du begynte», the sentence moves already get. The move-specific query goes away. (2) Every step form that has a draft carries `revisjon` = `draft.rev`, so a cookie-less POST starts at the revision the guest opened, as `opened_at` already does for seeded forms.

## Boundaries & Constraints

**Always:** One nullable field with a migration. No backfill: an answer sent before the migration has `revision` null and gets the generic sentence, because guessing could blame the wrong send. `send_answer` sets the field in its existing transaction to the revision after its own increment, read back after the update. The differences list keeps its current wording. A cookie draft still wins over a posted `revisjon`. `revisjon` stays the only hidden field and holds no answer (AD-8 note from 4.2).

**Never:** No change to how a conflict is detected (`send_answer`'s revision check). No change to `last_changed_text` («Sist endret av …»), which describes the last send and stays true. No new user-facing sentence. No history of revisions (AD-4).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Send after open | Arild sends after Marie opened; nothing else | «… Arild sendte et svar for husstanden <dag> kl. <tid> etter at du begynte.» plus differences | N/A |
| Non-send after open | Answer sent, then a withdrawal, registered consent, added guest, move or removal | «Svaret ble ikke sendt, fordi husstanden er endret etter at du begynte.» plus differences | N/A |
| Send, then non-send | Both happened after open | Generic sentence (the last change was not the send) | N/A |
| Old answer | `HouseholdAnswer.revision` is null | Generic sentence | N/A |
| Cookie lost mid-form | Marie on step 3 from a cookie draft at rev 4; Arild sends (rev 5); Marie's cookie is gone; she posts step 3 then sends | The send is refused with the conflict notice; Arild's answer is unchanged | N/A |
| Cookie kept | Same, cookie present | Unchanged: the cookie draft's `rev` decides | N/A |

</frozen-after-approval>

## Code Map

- `wedding/models.py:169` `HouseholdAnswer` -- add `revision = PositiveIntegerField("revisjon", null=True, blank=True)`; extend the docstring. New migration `0025_householdanswer_revision.py` (`makemigrations`).
- `wedding/services/answers.py:279-284` -- move the `F("revision") + 1` update before `update_or_create`, read the new value back, and put it in `defaults`. Docstring mentions Story 4.2 follow-up.
- `wedding/rsvp/conflict.py` `conflict_notice` -- replace `moved_since_answer` (the `Submission`/`Q` query) with `stored.revision is not None and stored.revision == target.revision` (re-read the household's revision; `target` may be stale). Drop now-unused imports. Update the module docstring.
- `wedding/rsvp/views/steps.py:~620` -- after the seeding block, set `opened_revision` to `draft.rev` whenever `draft` is not None (seeded or cookie). Remove the now-redundant allergy-only `opened_revision` at `:381`. In `render_after_csrf_failure` (`:704`, `:768`), a cookie draft also sets `opened_revision` to `draft.rev` for every step.
- `wedding/rsvp/templates/rsvp/step.html:33-37` -- the comment says every form with a draft carries `revisjon`.
- Unchanged, relied on: `opened_at` and `posted_revision` (`wedding/rsvp/change.py`), `_posted_allergies` (already reads `revisjon`; it now always gets the draft's revision, which is what its docstring asks for).
- Tests: `tests/test_rsvp_conflict.py` (unit, `seeded_with_answers`), `tests/test_rsvp_conflict_views.py:103` (the move test fakes a `Submission`; rewrite it to raise the revision through a real non-send service). Patterns for cookie-less POSTs: the 4.2 tests that drop the cookie in `tests/test_rsvp_conflict_views.py`.
- `ARCHITECTURE-SPINE.md` AD-9 and the Stored list (line 91) -- dated notes.

## Tasks & Acceptance

**Execution:**
- [ ] `wedding/models.py`, new migration -- the field.
- [ ] `wedding/services/answers.py` -- set it on every send.
- [ ] `wedding/rsvp/conflict.py` -- the revision rule; remove the move query.
- [ ] `wedding/rsvp/views/steps.py`, `step.html` -- `revisjon` on every step with a draft, also after a CSRF failure.
- [ ] `tests/test_rsvp_conflict.py`, `tests/test_rsvp_conflict_views.py`, `tests/test_rsvp_answers*.py` as fitting -- cover the matrix: each of the five non-send services through the real service, send-then-non-send, null revision, the stored revision after first send and re-send, and the cookie-lost flow end to end through the views. Assert `revisjon` is on steps 1–6 for a cookie draft.
- [ ] `ARCHITECTURE-SPINE.md`, `spec-4-2-…md` (follow-up note), `deferred-work.md` (DW-56, DW-87 status) -- record and link this spec.

**Acceptance Criteria:**
- Given any refused send, when the notice names a sender, then the last revision change of the household was that sender's send.
- Given the full test suite, Ruff and djLint, when run, then all pass, and `makemigrations --check` finds nothing.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass.
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check wedding dashboard templates` -- expected: clean (use the commands in README if they differ).
- `uv run python manage.py makemigrations --check --dry-run` -- expected: no changes.
