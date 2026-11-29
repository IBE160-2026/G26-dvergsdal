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

`uv run pytest tests/test_admin_guests_page.py tests/test_admin_payments.py` -- 26 passed. `uv run ruff check .`, `uv run ruff format --check tests/test_admin_guests_page.py tests/test_admin_payments.py`, `uv run djlint --check dashboard/templates/dashboard/guests.html dashboard/templates/dashboard/payments.html`, and `git diff --check` -- passed. Manual viewport check MT-123 remains to be performed; responsive switching is covered by the CSS breakpoint and server-rendered markup tests.
</frozen-after-approval>
