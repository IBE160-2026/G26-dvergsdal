---
title: 'Story 6.2: Needs attention at the top'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
context:
  - '{project-root}/.docs/planning-artifacts/epics.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The couple has to search the admin pages to find unanswered households, missing allergy information, payment mismatches, refunds and changes that require follow-up.

**Approach:** Assemble the current items from those facts and show the first two at the top of Oversikt, with payment mismatches first. Let the couple mark an item as handled or seen with immediate in-place undo. Remember a handled mark until the underlying item has a later event, and allow unmarking from the handled view.

## Boundaries & Constraints

**Always:** Reuse the RSVP, allergy and payment rules. Include a refund suggested by a guest's report before the couple records the payment. Persist handled marks only. Keep the actions available without JavaScript and reserve them for the couple.

</frozen-after-approval>

## Code Map

- `wedding/rules/summary.py` supplies unanswered households and guests with nothing stored for allergies.
- `wedding/rules/payments.py` and `wedding/rules/money.py` supply the couple's payment position and the guest balance from the current total.
- `wedding/rules/attention.py` derives ordered items and compares event time with handled time.
- `wedding/models.py` and `wedding/services/attention.py` store and remove per-subject marks.
- `dashboard/` loads event times, renders the panel and accepts authenticated mark/unmark actions.

## Tasks & Acceptance

- [x] Given current RSVP, allergies, reports and registered payments, show the five relevant reasons with mismatches first and only two initial items.
- [x] Given a valid item and a couple account, mark it. Replace its row with an undo control and focus that control.
- [x] Given a handled mark, a later event for the item puts it back on the active list. Show handled items and offer unmarking.
- [x] Given an empty list or helper account, show the correct empty or read-only state.
- [x] Verify ordering and recurrence with automated tests. Measure that the answer-progress line stays on the first screen at 360 × 560.

## Implementation Notes

- A household can have multiple reasons at once. The item identity is its reason and guest or household ID.
- A refund from a guest's report is provisional until registered money settles it. Deduct refunds registered since the report and combine the remainder with the refund from the ledger so the household has one refund item.
- Event times use existing answer, consent, report and ledger facts. An unanswered household has no answer event and remains handled until its condition changes.
- The settings service records `prices_changed_at` only when a price changes, so saving contacts or the RSVP deadline leaves refund marks intact. The migration leaves the prior change time unknown because earlier submissions did not identify changed fields.
- Overview, handled items, guest, payment, count and allergy lists read related facts and names in one short transaction. Rendering runs afterward. A separate writer can remove a household without leaving old IDs paired with a newer roster in the response.
- The JavaScript replaces only the acted-on row so other undo controls stay on the same screen. A normal form POST redirects back and shows the last undo once. An undo token names the exact mark timestamp.

## Verification

- 67 tests passed across the dashboard, payment fixture and attention rule and service modules.
- Edge at 360 × 560 with fonts loaded showed two items and the answer progress line ended at y=506. Mark, focus, undo, leave-page, handled list and helper flows passed. The form was also tested with JavaScript disabled.

## Acceptance Review (2026-11-29)

- **AC1, first panel and two items — met.** `dashboard/attention.py` derives the panel and `wedding/rules/attention.py` orders the five reasons with mismatches first. `test_overview_shows_two_items_then_offers_the_full_list` checks the default and expanded views. The recorded Edge run places progress at y=506 on a 360 × 560 screen.
- **AC2, provisional refunds — met.** `test_current_reasons_keep_payment_mismatches_first_and_only_flag_coming_guests` verifies an over-total report before any receipt is recorded. `test_refunds_since_report_reduce_provisional_amount_and_a_settled_refund_leaves_the_list` covers registered refunds.
- **AC3, mark and untimed undo with focus — met.** `static/js/admin-attention.js` replaces the row and focuses its new button. `test_mark_can_be_undone_on_the_same_page_or_from_handled_items` and the fragment test cover the server paths. `test_fragment_supports_in_place_undo_and_helper_cannot_post` checks the helper boundary. The browser record covers focus and leaving the page.
- **AC4, migration and computed items — met.** Migration `0015_attention_mark.py` adds per-subject marks. `tests/test_attention_service.py` covers the database subject and uniqueness constraints, guarded mark/unmark and exact-mark undo. The rules compute items from facts.
- **AC5, a new event reopens a handled item — partially met.** Rule and service tests cover later events, and `test_only_a_real_price_change_reopens_a_handled_refund` checks the price and contact distinction. The later Story 8.1 move leaves a recurrence gap described below. `tests/test_admin_attention.py` covers opening the handled list and undoing a mark there.
- **AC6, empty state — met.** The panel renders the empty message, icon and handled link. `test_empty_attention_panel_still_links_to_handled_items` checks the message and link.

### Review Findings

- [x] **P1 · Reopen a previously handled unanswered item when a person moves in.** Done 2026-12-03 in [the 8.1/6.2 follow-up](spec-8-1-6-2-move-replay-and-follow-up.md) (`dashboard/attention.py::_events`, `tests/test_admin_attention.py`). The destination acquires a newly unanswered person when `wedding/services/moves.py:107` moves a guest and clears the per-person answer. `dashboard/attention.py:75` reads expansion submissions only, and `wedding/rules/attention.py:96` uses only `expanded_at` for that reason. If the destination was handled before, the new unanswered state can remain hidden. Use the destination timestamp from `GUEST_MOVED` with the roster expansion events and add a regression from a handled destination through a new move to active follow-up. Coordinate with Story 8.1.

The review reran the rule, service and HTTP tests. The viewport measurement, keyboard focus and no-JavaScript checks above are from the recorded Edge run.
