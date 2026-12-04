---
title: 'Story 7.4 and 4.4 follow-up: a placeholder guard over every guest page, and the couple’s first member as respondent (DW-37, DW-32)'
type: 'chore'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-7-4-programme-and-practical-information.md'
  - '{project-root}/.docs/implementation-artifacts/spec-4-4-the-couple-fills-in-or-changes-any-household-s-answer.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** Two test gaps the examiner can see as untested KI code (criterion 3). DW-37: only Program, Praktisk and Vår historie are checked for editorial placeholders, each its own way, so a «[forslag]» or «[stilling]» left on any other guest page (front page, RSVP steps, receipt, privacy, error pages) would ship unnoticed; Rikke decided on 2026-11-23 that «[stilling]» stays on Vår historie until after hand-in, and approved the Program/Praktisk placeholders on 2026-11-29 (spec-7-4). DW-32: no test asserts that the couple's mount starts a new draft with the household's first member as respondent and the household's revision (`_owner`, `_merged` in `wedding/rsvp/views/common.py`).

**Approach:** Both are test-only; no product code changes. One new module opens every guest address for every seed guest, before and after the deadline, collects every bracketed token with a letter from the HTML outside `script` and `style` (so `alt`, `aria-label` and meta `content` count), and requires the approved set exactly on the three content pages and nothing elsewhere. One new test in `tests/test_admin_rsvp.py` reads the draft cookie after the couple's first step and compares with a guest's own link.

**Decisions (Claude, on the delegation):**
- Exact match on the approved sets, so filling in a fact (or Rikke's job title) fails the test until its exception goes: DW-37 asks to «remove the exception once the title is decided».
- The admin pages' `[forslag]` texts are not guest pages and are Rikke's copy read (DW-109); they are not part of this guard.
- The content itself (DW-39, `DAYS` against the programme) needs Rikke and is not touched.

</frozen-after-approval>

## Implementation Notes

Branch `test/fix-restpunkter-2`: spec, the two tests, review fixes (two commits), documents. No product code changed; one template comment in `our_story.html`.

- **`tests/test_guest_page_placeholders.py`:** every guest address for every guest in the database (not only the seed), open and after the deadline, plus a 404 under a code, the privacy page's way back to a step and «Betal senere». A redirect is skipped, but every path must render for some guest, so no path drops out silently. A second test reads every template under `guests/templates`, `wedding/rsvp/templates` and `wedding/templates` (comments removed), which covers what only a draft cookie, a POST, a conflict or an error page shows. The approved sets are exact, and they are listed in the PRD changelog (2026-12-04).
- **`tests/test_admin_rsvp.py`:** the couple's new draft has the first member and the household's revision; a guest's own link names that guest; an existing draft is kept; a draft started from a stored answer also has the first member.
- **Fails when broken:** checked by mutation (Verification Gap and me): `[forslag]` on the front page, `[stilling]` removed, `_owner` returning another member or the first member for a guest, `_merged` with revision 0 all fail.
- **Found on the way:** the template scan first flagged `[data-send-failed]` in `check.html`, which sits inside `{% comment %}`; that was a bug in the first comment-stripping pattern, not a placeholder.

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean (as CI)

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 10), Edge Case Hunter (E, 11), Verification Gap (V, 15).

- B1 / E3 / V a redirect could silently drop a path — medium, patched (every path must render for some guest).
- B2 error pages count as checked — low, patched (scanned pages must be 200, or 404 where meant).
- B3 the plain pages had no status check — low, patched.
- B4 the deadline update could update nothing — low, patched (asserts one row).
- B5 `date.today()` instead of the app's clock — low, patched (`timezone.localdate()`).
- B6 the path list is copied by hand — low, patched another way: the template-source test covers every template whatever its address.
- B7 the pattern test covers too little (comments, upper-case `SCRIPT`, meta, Norwegian letters) — low, patched.
- B8 / V the DW-32 test gave unclear failures — low, patched (status codes, `second.code`).
- B9 the guest's own draft was checked only for `resp` — low, patched (`rev` too).
- B10 no test that an existing draft is kept — low, patched.
- B11 the docstring named private functions — low, patched (describes behaviour).
- E1 / V states only a draft cookie or a POST shows are never rendered — medium, patched by the template-source test.
- E2 / V error pages (400, 403, CSRF, 500, 404 under a code), `robots.txt`, `/personvern/?steg=` not visited — low, patched (template scan, and 404, robots and `?steg=` rendered).
- E4 a guest not in the seed is missed — low, patched (codes from the database).
- E5 / V `[?]`, `[…]`, `[...]` are missed — medium, patched (the PRD names `[? ...]` as forbidden).
- E5b entity-encoded or full-width brackets, `{navn}`, `TODO` — low, rejected: nobody writes a placeholder that way in a template; the source scan would show any literal one.
- E6 `<script>` stripping is case-sensitive, JSON-LD would be hidden — low, patched for case; JSON-LD rejected (no inline scripts on guest pages).
- E7 false positives from HTML comments, escaped JSON or guest data in brackets — low, patched for comments; the rest rejected (none exist; a failure there would be visible and easy to judge).
- E8 the approved sets are a union over guests — low, rejected: the content pages are the same for every guest.
- E9 / V the draft from a stored answer (`seeded_draft`) was not tested — low, patched (`test_the_couples_draft_of_an_answered_household_names_the_first_member`).
- V a roster changed under an existing draft — low, deferred inside spec-4-4's follow-up (unchanged draft logic); DW-32's status says so.
- V `APPROVED` was a snapshot with no source — low, patched (listed in the PRD changelog).
- V the older `[?` checks in `test_practical_and_story_pages.py` and `test_programme_page.py` now overlap — low, rejected: they pin where each token sits, which the guard does not.
- V DW-37, DW-32, spec-7-4 (AC 5, P2 note, follow-up), spec-4-4, MT-119, `our_story.html` comment — low, patched in the documents commit.
