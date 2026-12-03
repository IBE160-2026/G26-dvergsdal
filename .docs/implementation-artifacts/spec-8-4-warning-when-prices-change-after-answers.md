---
title: 'Warning when prices change after households have answered'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '268ad39'
context:
  - .docs/implementation-artifacts/epic-8-context.md
  - .docs/implementation-artifacts/spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md
---

<frozen-after-approval reason="Rikke delegated continuation through planned Epic 8 stories">

## Intent

**Problem:** The couple can change prices, but the preview does not say how many answered households will have a different total under those prices.

**Approach:** Extend the existing settings preview with a count computed from stored answers using the shared `household_total` rule. Compare each answered household under current prices and the reviewed prices. Sign the count and its price/answer snapshot; reject a stale confirmation so the couple reviews again.

**Boundaries & Constraints**

**Always:** Count each answered household once only when its total changes; use existing selectors and pure money rules; preview performs no writes; helpers stay read-only; existing confirmation, CSRF and idempotency behavior remains intact.

**Never:** Reimplement prices in a view/template, count unanswered households as price impacts, or save settings on preview.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Prices change totals | One or more answered households have a different total at proposed prices | Preview states the exact household count | No writes before confirmation |
| Prices change no totals | No answered totals differ | Preview says no answered household total changes | No writes before confirmation |
| Only non-price settings change | Prices match current values | No price-impact message | Existing settings preview remains |
| No households answered | New prices produce no comparable totals | Count is zero | No writes before confirmation |
| Answers/prices stale | A household answer or current prices change after preview | Refuse stale confirmation and return to settings for a fresh review | Explain that settings or answers changed |
| Helper / replay | Helper attempts write or the couple repeats a successful confirmation | Helper is denied; replay remains idempotent | No unauthorized or duplicate write |

## Code Map

- `dashboard/views.py::settings_page` -- validated preview and signed final confirmation.
- `dashboard/templates/dashboard/settings_confirm.html` -- read-only preview panel and no-JavaScript confirmation.
- `wedding/selectors.py::sent_answer` -- stored answer facts for each answered household.
- `wedding/rules/money.py::household_total`, `wedding/selectors.py::form_prices` -- shared total and current-price mapping.
- `tests/test_admin_settings.py`, `tests/test_settings_service.py` -- preview, no-write, save, helper and replay behavior.
- `.docs/planning-artifacts/epics.md` Story 8.4 and PRD FR-65 define the requirement.

## Tasks & Acceptance

**Execution:**
- [x] Add a pure price-impact rule that counts changed totals once per answer.
- [x] Calculate impact for answered households during preview and sign count, current prices and answer revisions.
- [x] Display positive and zero impact states in the existing confirmation page; keep non-price edits unchanged.
- [x] Reject a stale impact snapshot and test no-write preview, changed prices, unchanged totals, empty answers, helper and replay.
- [x] Run full tests, format/lint, template and migration checks; record a manual test.

**Acceptance Criteria:**
- Given answered households, when the couple previews new prices, then the preview says how many households' totals change, using the shared rules and with no write.
- Given no answered total changes, when prices change, then the preview clearly says zero households change.
- Given no price changes, when other settings change, then no price-impact warning appears.
- Given prices or answers change after preview, when the confirmation is submitted, then no setting is saved until a fresh preview is reviewed.
- Given a helper or replay, when the settings flow is submitted, then existing access and one-time-save protections still hold.

## Implementation Notes

- The count summarizes answered households, not individual guests; multiple guests' choices combine into their household's one total.
- Staleness is tied to the existing household revision and old price values. The preview reports a count only; it does not expose household names or answers.

## Verification

**Commands:**
- `uv run pytest tests/test_price_changes.py tests/test_admin_settings.py tests/test_settings_service.py` -- 40 passed.
- `uv run pytest` -- 1,944 passed.
- `uv run ruff check .`, `uv run ruff format --check dashboard/views.py wedding/rules/price_changes.py tests/test_price_changes.py tests/test_admin_settings.py`, `uv run djlint --check .`, `uv run python manage.py makemigrations --check --dry-run`, and `git diff --check` -- passed.

**Manual checks:** MT-122 passed in Edge at 360 × 560 with JavaScript off and isolated fixture data. The price change affected four households. Also verified the zero result, contact-only preview, unchanged stored price and rejection after a household revision changed.

</frozen-after-approval>

## Code review — 2026-11-29

Reviewed implementation at `abebc12`. AC numbers follow the order above.

| Acceptance criterion | Evidence and verdict |
| --- | --- |
| 1. Shared calculation and write-free preview | `changed_total_count` compares two calls to `household_total` per stored answer. Unit tests count each household once; the settings HTTP test and MT-122 show preview performs no write. |
| 2. Zero impact | HTTP tests cover unused prices and no answered households, including the zero message. |
| 3. Contact-only preview | The view suppresses the warning and the focused HTTP test asserts its absence. Post-preview changes expose the issue below. |
| 4. Rerun if prices or answers change | Price previews sign price values and household revisions and compare them while confirming. Tests assert changed price/revision yields a fresh preview. A contact-only preview skips these guards even though its token carries all prices. |
| 5. Helper and replay | Existing role and completed-submission checks are retained; the settings tests exercise both. |

- [x] **P1, payment/settings integrity.** A contact/deadline preview opened before another price save can restore the old prices without a price-impact preview. Reuse the stale-settings follow-up in Story 4.5. Cover the two-tab case and verify no silent loss of concurrent settings or price changes. See `dashboard/views.py::settings_page` and `wedding/services/settings.py::update_settings`.
- [x] **P2, false stale results.** The price-preview token includes revisions for all households; an unrelated revision can reject an otherwise unchanged preview. Test which changes must invalidate the price calculation and keep the lock and snapshot consistent. MT-122 covers the documented width and JS-off behavior.

Both done 2026-12-03 in the [Story 4.5 stale-preview follow-up](spec-4-5-stale-settings-preview.md). P1: every preview, also a contact- or deadline-only one, signs the stored settings as a baseline. P2: the price-impact snapshot is now `[household id, total now, total with the new prices]` for each answered household instead of every household's revision, so only a change that moves a counted total refuses the confirmation (`test_unrelated_household_change_keeps_a_price_preview_valid`, `test_an_answer_that_moves_a_total_requires_a_fresh_price_preview`). The Story 8.4 acceptance line «Given prices or answers change after preview» now reads: an answer change that moves no answered household's total leaves the preview valid, because the count it showed is still true.
