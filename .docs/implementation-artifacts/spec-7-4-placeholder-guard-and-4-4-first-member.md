---
title: 'Story 7.4 and 4.4 follow-up: a placeholder guard over every guest page, and the couple’s first member as respondent (DW-37, DW-32)'
type: 'chore'
created: '2026-12-04'
status: 'in-progress'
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

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean (as CI)
