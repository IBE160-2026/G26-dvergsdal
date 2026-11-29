---
title: 'Story 6.2: Needs attention at the top'
type: 'feature'
created: '2026-11-28'
status: 'in-review'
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
