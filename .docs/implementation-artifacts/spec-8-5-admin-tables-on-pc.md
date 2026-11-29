---
title: 'The admin pages on a PC screen'
type: 'feature'
created: '2026-11-29'
status: 'review'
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
