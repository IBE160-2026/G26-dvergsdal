---
title: 'Story 6.3: Find a guest and copy their link'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
baseline_commit: '1f4ef5e9148dc49cf6a0e13cea8862f7349081f2'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The couple scans full households to find a guest and has no admin page for the guest's contact details, stored answers and personal invitation link.

**Approach:** Add a named guest search on Gjester and link search results, the household list and count details to a single household page. The page shows answers, contact details and current payment status. The couple can copy a personal invitation link and helpers can read the shared information. Follow FR-48, FR-51, FR-57, AD-6, UX-DR42 and UX-DR43.

## Boundaries & Constraints

Use a labelled search submitted with GET, an explicit result count or empty message, and Unicode case folding for Norwegian name fragments. Keep editable household data and removal in their planned stories. Reuse the stored answer summary and the active payment position. Render invitation link codes only for the couple. A copy fallback shows the complete selectable URL and «Trykk og hold for å kopiere».

</frozen-after-approval>

## Code Map

- `dashboard/guest_search.py` reads the already loaded names and answer facts for search.
- `config/admin_household.py` uses the shared RSVP summary and composes the household page from selectors without adding a dashboard-to-RSVP import (AD-1).
- `dashboard/templates/dashboard/guest_search.html` provides the search and the result rows, including a shortcut to the matched person's link for the couple.
- `dashboard/templates/dashboard/household.html` uses the existing admin frame, and `static/js/rsvp-copy.js` provides the copy behaviour.
- `dashboard/views.py`, `dashboard/urls.py`, `dashboard/templates/dashboard/guests.html` and `dashboard/templates/dashboard/count.html` integrate the route and entry points.

## Tasks & Acceptance

- [x] Find each guest once by case-insensitive partial name, report the count or no results and link a result to its household.
- [x] Show the current stored answer and contacts, calculated payment status, the invitation links for the couple and household information.
- [x] Check role boundaries and routing over HTTP, then exercise mobile search, answer status, copy and both clipboard fallbacks.

## Implementation Notes

- Search reads the names and answer facts already used by Gjester. It treats a decline as an answer and shows each matching guest once with the household and current answer status. The couple has a shortcut to the exact guest's link row for copying on a phone.
- A6 puts the sent line in view and groups the full answer under a native disclosure. The existing receipt supplies the answer text and the payment status comes from active registered payments and current prices. Stored allergy details require current consent.
- The copy control reuses the payment page's script. With clipboard support the row prioritises the copy button. On failure it reveals and selects the URL. Without support or JavaScript it shows the complete link and the fallback hint. Helpers receive neither the link code nor the copy controls.

## Review Triage Log

- Review found that two quick copies could leave two success announcements in the clipboard script. Scheduling a new announcement now cancels the previous pending one.
- Independent review checked helper link isolation, the consent filter and the shared copy fallback. No additional issues were found in those paths.

## Verification

- `uv run pytest tests/test_admin_household_details.py tests/test_admin_guests_page.py tests/test_admin_count_page.py tests/test_admin_helpers.py tests/test_rsvp_receipt.py tests/test_architecture_imports.py` passed with 104 tests, including 9 for Story 6.3.
- Ruff, djLint and the JavaScript syntax check passed for the changed files.
- On 2026-11-29, Playwright with Edge at 360 × 560 verified the search input (y=248–292), the single Synne result and «Svart» (y=394–421), and the 46 px «Kopier lenke» button (y=479–525) after the link shortcut scrolled to the target. The clipboard held the exact personal URL and «Kopiert» appeared. With no clipboard API, the selectable URL and fallback hint were visible. A rejected copy revealed and selected the URL and showed the same hint. The helper's response omitted the personal code and the copy control.
