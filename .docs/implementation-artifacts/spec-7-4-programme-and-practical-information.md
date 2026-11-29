---
title: 'Programme and practical information with honest missing-detail markers'
type: 'feature'
created: '2026-11-29'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
context:
  - .docs/implementation-artifacts/epic-7-context.md
---

## Intent

**Problem:** The programme uses unverified clock times, while the practical page still has unfinished copy and no map destination. Guests need the known information presented clearly, with missing facts called out instead of guessed.

**Approach:** Finish both pages from the approved content draft, retain configured prices and known venue/ceremony details, and use concise square-bracket placeholders wherever the couple has not supplied a value. Add a venue map-search link and disclose its external destination on the privacy page.

**Boundaries & Constraints**

**Always:** Keep content in templates; use bokmål, existing approved order and design; never invent facts; keep prices sourced from settings; clearly label unknown values; ensure map links do not contain placeholders or guest-specific data.

**Never:** Add editable content fields, claim draft details are confirmed, or change the RSVP rules and page layout.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Unknown programme time | An event time has not been confirmed | Show `[tid]` as text, without a fabricated machine-readable time | N/A |
| Missing venue directions | Address, route, distance, or transport is unknown | Show a descriptive placeholder; map search uses only the known venue name | N/A |
| Configured meal prices | Settings contain meal prices | Programme and RSVP continue showing the same formatted prices | Existing settings behavior |

## Code Map

- `guests/templates/guests/programme.html` -- existing day sections, icons, timeline, dynamic meal prices; replace unverified fixed times and complete “Godt å vite” from the draft.
- `guests/templates/guests/practical.html` -- seven approved sections and jump links; replace draft markers with readable placeholders and add the map action.
- `guests/templates/guests/privacy_page.html` -- add the outbound Google Maps disclosure.
- `tests/test_programme_page.py`, `tests/test_practical_and_story_pages.py` -- currently pin times and mockup copy; update for explicit placeholders and completed content.
- `docs/manual-test-plan.md` -- append responsive and external-link verification.
- `.docs/planning-artifacts/ux/innhold/programmet-og-praktisk.md` -- source of known facts and missing fields; preserve its status as a draft.
- `.docs/planning-artifacts/prds/prd-aill-handle-it-2026-11-07/prd.md` -- record why visible placeholders remain.

## Tasks & Acceptance

**Execution:**
- [ ] Update the programme template and its tests for `[tid]`, complete optional activity and meal guidance, and keep prices dynamic.
- [ ] Complete the practical template with concise placeholders, ceremony/venue facts, a Google Maps search URL without guest data, and privacy disclosure.
- [ ] Update relevant tests, manual test plan, PRD change log, story acceptance criteria, and sprint status to record the user-approved deviation.
- [ ] Run targeted tests, full checks, and browser checks at the story's specified viewport sizes; record outcomes accurately.

**Acceptance Criteria:**
- Given the programme page, when opened, then all three days and agreed events render in order, unknown times read `[tid]`, voluntary activities and costs are explained, and meal prices match settings.
- Given the practical page, when opened, then its seven sections appear in the approved order, known facts are preserved, unknown facts have descriptive placeholders, and the map button opens a venue-only Google Maps search with `rel="noreferrer"`.
- Given the privacy page, when opened, then it explains that the map button leaves the site for Google Maps.
- Given any of the three pages, when inspected, then no unresolved `?`-style editorial note is shown and all external destinations contain no guest code.
- Given the pages at 360×560, 320×568 and 180×320, when rendered, then they have no horizontal scrolling and the checks are recorded in the manual test plan.

## Implementation Notes

- User instruction on 2026-11-29 explicitly authorizes visible `[tid]`-style placeholders; this supersedes Story 7.4's original ban on all guest-facing placeholders. The exception is limited to facts that cannot be established from repository sources.
- Replaced the mockup's unverified clock times with `[tid]`; retained Hardingasete's known periods, «fredag ettermiddag» and «søndag formiddag», as text spans.
- Completed the practical copy from the approved draft and Hardingasete Q1; unknown transport, address, duration, dress and nearby destination remain descriptive tokens.
- Added a Google Maps search for the known venue name (not an unverified address or guest URL) and explained the external service on the privacy page.
- Updated page and privacy tests; full suite passed (1,912). Edge confirmed no horizontal overflow at 360×560 and 320×568. The browser viewport tool bottoms out at 240 CSS px, so the planned 180 px check remains open; see MT-119.
- `uv run ruff check .` and full `djlint --check .` were rerun after formatting. Full-repository Ruff formatting still reports unrelated existing formatting differences in a historical migration and `wedding/rsvp/payment_forms.py`; changed Python files pass targeted Ruff checks.

## Design Notes

Use plain text placeholders such as `[tid]`, `[adresse]`, `[rute]`, `[buss]`, `[parkering]`, `[antall minutter]` and `[turmål]`. For an unknown event time, render a styled text span rather than an invalid `<time datetime>` value. Use a Google Maps search for the known venue name, never the `[adresse]` token.

## Verification

**Commands:**
- `uv run pytest tests/test_programme_page.py tests/test_practical_and_story_pages.py tests/test_info_pages.py` -- targeted pages pass.
- `uv run pytest` -- full suite passes.
- `uv run ruff check .` and `uv run djlint --check .` -- repository checks pass.
- `uv run ruff format --check tests/conftest.py tests/test_info_pages.py tests/test_practical_and_story_pages.py tests/test_programme_page.py tests/test_privacy_page.py` -- changed Python files are formatted.

**Manual checks:** Edge confirms no horizontal scroll at 360×560 and 320×568, plus the map destination and privacy disclosure. The browser viewport tool enforces a 240px CSS minimum, so the 180px check remains open and is recorded in MT-119.

