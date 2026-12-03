---
title: 'Story 4.5 and 8.4 follow-up: an old settings preview never restores older values'
type: 'bugfix'
created: '2026-12-03'
status: 'in-progress'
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

## Verification

**Commands:**
- `uv run pytest` -- expected: full suite passes.
- `uv run ruff check .` and `uv run ruff format --check .` -- expected: clean.
- `uv run djlint --check .` -- expected: clean.
- `uv run manage.py makemigrations --check --dry-run` -- expected: no changes.
