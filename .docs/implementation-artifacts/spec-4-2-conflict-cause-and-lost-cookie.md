---
title: 'Story 4.2 follow-up: what the conflict notice blames, and a form that loses its cookie'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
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

**Always:** One nullable field with a migration. No backfill: an answer sent before the migration has `revision` null and gets the generic sentence, because guessing could blame the wrong send. `send_answer` sets the field in its existing transaction to the revision after its own increment, read back after the update. The differences list keeps its current wording when the sender is named. *(Amended 2026-12-03 after review, decided by Claude; see Spec Change Log.)* With the generic sentence, a line names no sender: «<navn>: du svarte <mine>, svaret som er lagret, sier <lagret>», and for allergies «<navn>: allergier og matbehov er ikke de samme som i svaret som er lagret». A cookie draft still wins over a posted `revisjon`. `revisjon` stays the only hidden field and holds no answer (AD-8 note from 4.2).

**Never:** No change to how a conflict is detected (`send_answer`'s revision check). No change to `last_changed_text` («Sist endret av …»), which describes the last send and stays true. No new user-facing sentence beyond those two difference lines. No history of revisions (AD-4).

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
- [x] `wedding/models.py`, new migration -- the field.
- [x] `wedding/services/answers.py` -- set it on every send.
- [x] `wedding/rsvp/conflict.py` -- the revision rule; remove the move query.
- [x] `wedding/rsvp/views/steps.py`, `step.html` -- `revisjon` on every step with a draft, also after a CSRF failure.
- [x] `tests/test_rsvp_conflict.py`, `tests/test_rsvp_conflict_views.py`, `tests/test_rsvp_answers*.py` as fitting -- cover the matrix: each of the five non-send services through the real service, send-then-non-send, null revision, the stored revision after first send and re-send, and the cookie-lost flow end to end through the views. Assert `revisjon` is on steps 1–6 for a cookie draft.
- [x] `ARCHITECTURE-SPINE.md`, `spec-4-2-…md` (follow-up note), `deferred-work.md` (DW-56, DW-87 status) -- record and link this spec.

**Acceptance Criteria:**
- Given any refused send, when the notice names a sender, then the last revision change of the household was that sender's send.
- Given the full test suite, Ruff and djLint, when run, then all pass, and `makemigrations --check` finds nothing.

## Implementation Notes

- Implemented by a subagent from the spec (commit `32635d5`). The tests count six non-send cases, because a move is checked from both sides; a removal needs `void_payment` first, since a household with a payment cannot be removed.
- In the view flow, a move or removal can stop a send with another refusal before the revision check, because the guest list no longer matches the draft. The move and removal cases are therefore checked by calling `conflict_notice` directly, and the end-to-end view test uses a withdrawal.

## Spec Change Log

- 2026-12-03, review pass 1 (Edge Case Hunter): with the generic sentence, the difference lines still said «Arild sendte …». After a withdrawal, the allergy line blamed Arild for a change he did not make, which breaks the acceptance criterion. Amended the frozen Boundaries (decided by Claude under Rikke's standing permission to settle wording in P1 runs; Rikke can overrule): in the generic case the lines name the stored answer, not the sender. Known-bad state avoided: a notice whose lead sentence is neutral but whose list still blames a sender. KEEP: everything else in `32635d5`; this was fixed as a patch on top of it instead of re-deriving the code, because the change is a wording branch inside `_line`.

## Review Triage Log

| # | Layer | Finding | Verdict | Route |
|---|---|---|---|---|
| 1 | Edge Case | Generic case: difference lines still name the old sender | medium: `test_rsvp_conflict.py:287` asserts «Arild sendte …» under GENERIC | patch (spec amended, see change log) |
| 2 | Edge Case | `Household.objects…get()` raises if the household was removed after the answer was read | low: only a race window, but the fix is a direct correction (`.first()`) | patch |
| 3 | Edge Case | A send between reading the answer and reading the revision mixes names | low: a window of milliseconds, cosmetic text only | reject |
| 4 | Blind | `send_answer` checks the revision, then raises it without a condition; a concurrent change slips through | maybe-false, would be medium: the race predates this change, and the blame rule stays right (the stored revision is still the last change) | defer |
| 5 | Blind | No test that a send after a non-send change names the sender again | low: a direct test addition | patch |
| 6 | Blind | DW-56, DW-87 and the 4.2 spec say done before review | false: they are finalised in the same PR, after this review | reject |
| 7 | Blind | No test pins the list of services that raise the revision | low: a source-scanning guard adds complexity for a rare case | reject |
| 8 | Blind | First-answer race with a lost cookie is untested | low: the seeded path with a posted `revisjon` is covered by the 4.2 tests; this change only adds the field | reject |
| 9 | Blind | The cookie-lost test adds `revisjon` to the POST by hand, and the regex is fragile | low: the test checks the field is in the rendered form, which a browser submits | reject |
| 10 | Blind | The view tests import `_move` from another test module | low: the repo already does this | reject |
| 11 | Blind | No manual test row for the new behaviour | low: covered end to end by view tests; the usability test will see it | reject |
| 12 | Blind | No session log | false: the session log is written at the end of the session, in this PR | reject |
| 13 | Blind | Spec text: line numbers, test file name, five vs six cases | low: the fix edits this spec | reject (Implementation Notes explain five vs six) |
| 14 | Blind | `HouseholdAnswer.revision` could be edited in Django admin | false: `HouseholdAnswer` is not registered in any admin; the dashboard is custom and only reads it | reject |
| 15 | Verification Gap | No gaps found; every changed line is pinned by a test that fails when it is reverted | — | — |

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass.
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check wedding dashboard templates` -- expected: clean (use the commands in README if they differ).
- `uv run python manage.py makemigrations --check --dry-run` -- expected: no changes.
