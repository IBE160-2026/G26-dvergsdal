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

## Acceptance Review (2026-11-29)

- **AC1, partial-name search and polite results — met.** `dashboard/guest_search.py` does NFC normalization and Unicode case folding. `guest_search.html` labels the form and uses `role="status"` for the count or empty message. `tests/test_admin_household_details.py` covers Norwegian name fragments, the exact result, no matches and clearing the input. Search logging was fixed on 2026-12-03 (see the P1 finding below).
- **AC2, the four household panels — met for a stable snapshot.** `config/admin_household.py` and `household.html` use the stored answer, current consent, tappable contacts and active payment position. The same test module checks those values, unauthenticated routing, helper redaction, stale allergy rows and links from the counts. The page reads related facts in separate queries, which leaves the concurrent change gap below.
- **AC3, both clipboard fallbacks — verified in the recorded browser run.** `static/js/rsvp-copy.js` and the template keep the selectable URL and fallback hint. Edge verified clipboard success, absent API and failed write, including text selection.
- **AC4, all three tasks at 360 px — verified for the documented fixture.** The recorded Edge run supplies bounds for the input, the result/status and the copy button reached through the link shortcut. Real phone and assistive technology checks remain useful for the clipboard and announcements.

### Review Findings

- [x] **P1 · Keep named searches out of application access logs before real data.** `dashboard/templates/dashboard/guest_search.html` sends `q` in the URL, while `config/settings.py:222` sends access records through a filter designed for link codes. `config/logging_filters.py` preserves `/admin/` and does not suppress the name query. Redact the name from request logs and test that behavior. Also verify the chosen host's proxy/access-log configuration at deployment. **Done 2026-12-03** for the application logs in [the follow-up spec](spec-6-3-keep-guest-searches-out-of-logs.md). The host's access log is still part of the [hosting story](spec-hosting-and-launch-verification.md).
- [ ] **P2 · Read household detail from one consistent state.** `config/admin_household.py:31` reads roster, stored answer and payment position in separate queries. A concurrent guest move, removal or answer save can pair an older roster with newer answers or totals. Extend the short read snapshot used on the admin lists to this page and cover it alongside `tests/test_admin_read_snapshots.py`.

The review reran the household detail and routing-related tests and inspected the DOM, clipboard script and earlier browser measurements.
