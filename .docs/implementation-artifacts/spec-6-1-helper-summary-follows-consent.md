---
title: 'Story 6.1 follow-up: the helper summary follows current consent'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-1-helpers-see-everything-and-change-nothing.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The helper's read-only answer page (`config/admin_rsvp.py::_read_answer`) shows the stored answer after only `normalise_answer()`. So an allergy row for a coming guest whose latest consent is not «given» would still show. The household page filters such rows, but only there (P1 in `spec-6-1-helpers-see-everything-and-change-nothing.md`).

**Approach:** Move the consent filter into one selector, `wedding.selectors.consented_sent_answer`, which both admin views read. Add a regression test for the helper route with a stale row.

</frozen-after-approval>

## Implementation Notes

- `wedding/selectors.py`: new `consented_sent_answer(household)`. It returns the normalised stored answer, and keeps an allergy entry only when `answer.consent[guest_id] is True`.
- `config/admin_household.py`: uses the selector. The inline filter and the now unused imports are removed.
- `config/admin_rsvp.py`: `_read_answer` uses the selector.
- `tests/test_admin_rsvp.py`: `test_a_helper_never_sees_a_stale_allergy_row_after_consent_is_withdrawn`. Mutation check: with the old read in `_read_answer` the test failed, and with the selector it passes.
- Other `sent_answer` callers were checked. The other admin call sites (`dashboard/selectors.py:152`, `dashboard/views.py:107`) use the answer only for totals, not allergies. Guest-facing callers show the household its own answer, and the service deletes the row on withdrawal.

## Review Triage Log

Blind Hunter (2026-11-30), oneshot review.

| # | Finding | Verdict | Evidence / route |
|---|---|---|---|
| 1 | The docstring says every admin view reads through the selector | low | `dashboard/selectors.py:152` and `dashboard/views.py:107` use `sent_answer` for totals. patch: the docstring now says "shows" and names the exception |
| 2 | The original P1 item does not point to the fix | low | patch: ticked and linked in `spec-6-1-helpers-see-everything-and-change-nothing.md` |
| 3 | The test can pass for the wrong reason (no check before withdrawal) | medium | patch: the test asserts «bestemor: gluten» on the same helper page before the withdrawal |
| 4 | Only the withdrawn state is tested (refused, none) | low | The rule is `is True`, so refused (False) and none (missing) are excluded by the same expression; the household page's test covers withdrawn too. Rejected |
| 5 | Nothing proves given consent still shows the allergy | medium | Same fix as #3 |
| 6 | The test builds timestamps differently from its sibling | low | patch: `timezone.now()` |
| 7 | The spec lacks verification | low | patch: Verification below |
| 8 | The guest-facing callers rest on an unproven deletion | false | `withdraw_consent` deletes the row, proven by `test_withdrawal_is_available_from_privacy_and_the_receipt` (`assert not Allergy.objects.filter(guest=bestemor).exists()`) |
| 9 | `household_answer` and the selector read twice | low | Two cheap queries, same as before the change. Rejected |

## Verification

- `uv run pytest tests/test_admin_rsvp.py tests/test_admin_household_details.py tests/test_admin_helpers.py`: 39 passed. The full suite runs in CI.
- `uv run ruff check` / `ruff format --check`: clean.
- Mutation check: with the old read in `_read_answer`, the new test failed.
