---
title: 'Story 4.5 and 8.4 follow-up: an old settings preview never restores older values'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md'
  - '{project-root}/.docs/implementation-artifacts/spec-8-4-warning-when-prices-change-after-answers.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the P1 deferred-work run (felles instruks, 2026-12-03), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** A settings confirmation signs every value, but only a preview that changed prices checks what is stored at confirm time. A contact- or deadline-only preview opened before another tab saved new prices (or a new phone) can therefore restore the older values without anyone seeing it (4.5 acceptance review P1, 8.4 code review P1). The price-impact check is also too wide: it signs the revision of every household, so an unrelated change (a consent withdrawal, a renamed guest, a household with no answer) refuses an otherwise correct preview (8.4 P2). After a successful save the page shows the «Se over endringene» button with no fields (4.5 acceptance review P2).

**Approach:** Every preview signs the settings as they were stored when it was made (the baseline). At confirm, with the row locked, a confirmation whose baseline no longer matches the stored row is refused and the couple gets the form back: fields changed elsewhere show the stored value and are named in the notice, the couple's other edits are kept. The price-impact snapshot becomes the old and new total of each answered household, so only a change that alters what the preview counted makes it stale. The saved page gets its form.

**Decisions (Claude, on the delegation):**
- Fields changed elsewhere win in the returned form, and are listed by label: the stored change is never lost silently, and an own edit to the same field is visible because its label is named. A full three-way merge with per-field conflict UI is more than two tabs of the same couple need.
- Staleness of answers is judged by what the preview showed (each answered household's total before and after), not by the household revision. A change that does not move any total leaves the preview true.
- A token from before this change (no baseline) is treated as stale, not as a 403, so a page left open across the deploy gets the friendly notice.
- Notice texts: «Innstillingene ble endret et annet sted etter at dere så over endringene: {felter}. Feltene viser nå det som er lagret. Se over endringene på nytt før dere lagrer.» and, when only answers moved, «Svarene har endret seg siden dere så over endringene, så summene kan være andre nå. Se over endringene på nytt før dere lagrer.»

## Boundaries & Constraints

**Always:** `update_settings` stays the only write path; the preview POST writes nothing; helpers stay read-only (403); a replay of a saved confirmation stays idempotent and is not reported as stale; the page works without JavaScript.

**Never:** No migration, no change to the deadline rule, prices, validation (price 0, phone, max date and price bounds belong to the next follow-up), and no household names or answers in the preview.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Contact preview, prices saved elsewhere | Tab A previews a phone change; tab B saves new prices; A confirms | Nothing saved; form shows B's prices and A's phone; notice names the price fields | Stale notice |
| Preview with nothing changed elsewhere | Confirm after an untouched preview | Saved once, success page with editable form | N/A |
| Unrelated household change | Price preview; a consent is withdrawn or an unanswered household edited | Confirm saves | N/A |
| Answer changes a total | Price preview; a household sends a new answer that changes its total | Nothing saved; form keeps the couple's values | Answers-moved notice |
| Replay | Same confirmation posted twice | Second returns the saved page, no write, no stale notice | N/A |
| Old token | Confirmation without baseline | Nothing saved; stale notice | N/A |

</frozen-after-approval>

## Implementation Notes

- **Route:** the light (oneshot) route, since nothing needs a migration or deletes data (felles instruks). Split from the same P1 row: price 0 (DW-14, DW-43), a phone without digits (DW-22), the maximum deadline (DW-35) and the price upper bound go in a separate follow-up and PR, because they are validation and guest wording, independent of the preview.
- **Built:** `dashboard/views.py::settings_page` signs `baseline` (the stored row) in every preview; at confirm (the settings row is `select_for_update` inside the view's `atomic`, checked by reading the code; SQLite ignores the lock) `_stale_settings_fields` names the fields whose stored value differs from both the baseline and what the couple reviewed. Those fields take the stored value in the returned form. `_answered_households_price_impact` now returns `[household id, total now, total new]` per answered household, using the new pure `wedding/rules/price_changes.py::total_changes`; `_price_snapshot` and the revision list are gone. `settings_saved` and the GET page share `_settings_page_response`, so the saved page has its form; the unused `?lagret=ja` branch went with it (no link used it).
- **Third notice text (not in the frozen decisions):** «Forhåndsvisningen er for gammel. Se over endringene på nytt før dere lagrer.» for a token without a baseline and, after review, for a token older than an hour (it was a 403). In both cases the form shows the stored values, because nothing says which fields were the couple's own.
- **Notice wording:** labels follow the colon in lower case without «(kr)» and are joined with commas: «… endringene: prisen for middag fredag, svarfrist.» `wedding.rsvp.text.join_words` would give «og», but the import contract forbids `dashboard` → `wedding.rsvp` (`tests/test_architecture_imports.py` failed on the first try).
- **What counts as stale answers:** a change to the set of answered households (a new answer, also with total 0, or a removed household) refuses the confirmation, since the count was taken over that set. An answer change that moves no total does not.
- **Token contents:** the signed (not encrypted) token now carries household ids and totals instead of revisions. Only the couple sees this page, and the same totals are on Betalinger, so no new information is exposed.
- **Tests:** ten new or rewritten tests in `tests/test_admin_settings.py` and one in `tests/test_price_changes.py`. The six first ones failed against the old code (checked with `git stash`).
- **Docs:** Story 4.5 acceptance review P1/P2 and Story 8.4 P1/P2 marked done with links; MT-122 steps and result updated; the triage row in deferred-work.md marked done.

## Verification

**Commands:**
- `uv run pytest` -- expected: full suite passes.
- `uv run ruff check .` and `uv run ruff format --check .` -- expected: clean.
- `uv run djlint --check .` -- expected: clean.
- `uv run manage.py makemigrations --check --dry-run` -- expected: no changes.

## Review Triage Log

Three reviewers ran as separate subagents (Blind Hunter on the diff only, Edge Case Hunter and Verification Gap with the repository). 29 findings.

**Blind Hunter (13)**
- `?lagret=ja` notice lost: false. No link or redirect uses it (grep); removed on purpose.
- Settings row not locked for the baseline check: false. `settings_page` selects the row `for update` when the action is confirm, inside `@transaction.atomic`.
- No replay test: false. `test_preview_is_read_only_and_confirm_saves_once_even_when_replayed` posts the token twice after the row changed; a replay after another tab saved was added anyway (see VG 7).
- Unrelated-change test is trivial: low, rejected. It fails on the old code; the Edge Case Hunter traced consent and rename paths, which only bump the revision.
- Missing edge tests (new answered household, deadline saved elsewhere, both changed): medium, patched with the same-field/two-field test and the no-total-change test; the new-household rule is written in Implementation Notes.
- Third notice text not in spec: medium, patched (Implementation Notes).
- Spec unfinished: patched (this section and the notes).
- Parent specs and backlog not updated: patched.
- Baseline JSON round-trip fragility: low, rejected. All values are str, int or ISO date strings by construction (`_settings_form_data`), confirmed by the Edge Case Hunter.
- Notice wording and no field marking: low; wording patched (lower case, no «(kr)»). The notice is `live`, and the fields are named; marking each field is rejected as more than a simple fix.
- `field_value` helper fragile: low, rejected; values in the fixtures need no escaping.
- Imports inside tests: low, rejected; the file already did this for `PersonAnswer`.
- Every price confirm locks every household: false as a defect; it is the 8.4 design, kept so no first answer slips in.

**Edge Case Hunter (6)**
- A token without baseline put old values for untouched fields back into the form: high, patched. The form now shows the stored values; the test checks it.
- The same value saved in another tab was reported as a conflict: low, patched (one condition); `test_the_same_value_saved_in_another_tab_is_no_conflict`.
- A guest send that read the old prices and then waits on the household lock commits after the new prices (PostgreSQL): maybe-false, would be medium. Older than this change (8.4's lock). Deferred to deferred-work.md with how to settle it.
- A household created after the lock and answered before the commit: maybe-false, would be low; same deferred entry.
- Two simultaneous confirms on SQLite give «database is locked»: low, rejected. Local only, older than this change; production is PostgreSQL where the row lock serialises them.
- A token older than an hour gives 403: low, patched (simple): the stored form with the «for gammel» notice; `test_an_expired_confirmation_returns_the_stored_form_not_a_403`.

**Verification Gap (10, plus documentation)**
1. Real consent/household events not used: low, rejected (see Blind Hunter above).
2. A change that moves no total untested; a new answer with total 0 refuses: patched, `test_an_answer_change_that_moves_no_total_keeps_a_price_preview_valid`; the new-answer rule is decided and written down.
3. Own edit and elsewhere change to the same field: patched, `test_an_own_edit_to_a_field_saved_elsewhere_shows_the_stored_value_and_names_it`.
4. Notice with several fields: patched in the same test (exact text).
5. «Loses neither change» not end to end: patched; the two-tab test now previews and saves again and checks both values.
6. Old token with the 8.4 price keys: patched in the no-baseline test.
7. Replay after another tab saved: patched, `test_a_replay_after_another_tab_saved_changes_nothing`.
8. Totals readable in the token: low, accepted and written down (Implementation Notes).
9. Lock only by inspection: written down (Implementation Notes).
10. Third text: patched.
- 8.4 spec lines 52, 61, 67 and 89 describe the revision design: they are inside its frozen block; the dated note under its code review says what replaced them. MT-122 steps and MT-105: MT-122 updated; MT-105's browser run of the stale notice is not repeated (HTTP tests cover the behaviour). deferred-work.md triage row: patched.
