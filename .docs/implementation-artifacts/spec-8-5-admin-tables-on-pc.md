---
title: 'The admin pages on a PC screen'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'c0ef93a'
context:
  - .docs/implementation-artifacts/epic-8-context.md
---

<frozen-after-approval reason="Rikke delegated continuation through planned Epic 8 stories">

## Intent

**Problem:** The household and payment lists use compact stacked rows designed for phones, leaving wide PC screens underused.

**Approach:** Preserve the existing phone list and add semantic, labeled desktop tables at a wide-screen breakpoint. Reuse the same server-rendered view models and row facts.

**Boundaries & Constraints**

**Always:** Desktop rows are real tables with header rows; phone list stays unchanged; preserve links, status text/icons, warnings, payment amounts and helper permissions; table remains readable without JavaScript.

**Never:** Change row ordering, expose guest link codes, hide information from assistive technology, or add horizontal overflow to phone layout.

## Acceptance

- On PC width, Gjester and Betalinger expose data in accessible tables with captions and column headers.
- At phone width, existing stacked lists remain visible and tables are hidden.
- Empty states and all existing row details remain intact.

## Verification

`uv run pytest tests/test_admin_guests_page.py tests/test_admin_payments.py` -- 26 passed. `uv run ruff check .`, `uv run ruff format --check tests/test_admin_guests_page.py tests/test_admin_payments.py`, `uv run djlint --check dashboard/templates/dashboard/guests.html dashboard/templates/dashboard/payments.html`, and `git diff --check` -- passed.

The Edge check found that both desktop tables were still confined to a 480 px column. At 60em and above, the two list views now use a 72rem maximum and keep household links at least 44 px tall. MT-123 passed at 360, 960 and 1440 px, including keyboard focus, amounts, statuses and empty states. The table area measured 904 px at 960 px and 1096 px at 1440 px. The focused regression run passed all 207 tests.
</frozen-after-approval>

## Code review — 2026-11-29

Reviewed implementation at `abebc12`. AC numbers follow the order above.

| Acceptance criterion | Evidence and verdict |
| --- | --- |
| 1. Semantic PC tables | Both templates render captions, scoped row/column headers and existing data. The HTTP tests assert table markup and representative headings; MT-123 records Edge at 960 and 1440 px. |
| 2. Phone list | The CSS shows the phone list below 60em and the table at/above it. MT-123 records the 360 px layout and keyboard checks. |
| 3. Details, actions and empty states | Same view models supply both variants. Existing tests cover amounts, statuses, links and empty states, and MT-123 checked their presentation. The desktop fragment issue below leaves part of the existing navigation broken. |

- [x] **P2, desktop navigation.** Return links and the after-save redirect still target `#husstand-<id>`; that ID exists only on the hidden phone list at PC width. The table uses `husstand-tabell-<id>`. Restore an anchor that works in both layouts and verify the target lands on the right visible household after navigating from counts and after saving. The existing response tests assert URL/ID literals only. `dashboard/templates/dashboard/guests.html`, `tests/test_admin_rsvp.py`. Done 2026-12-04 in [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md) (DW-81): `admin-row-target.js` scrolls to, marks and focuses `husstand-tabell-<id>` when the list row is hidden; measured in Edge at 1280.
