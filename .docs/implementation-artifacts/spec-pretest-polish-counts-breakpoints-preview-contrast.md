---
title: 'Pretest polish, part 2: count headings, household targets, em breakpoints, spacing tokens, link preview and icons in contrast themes'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-pretest-polish.md'
  - '{project-root}/.docs/implementation-artifacts/spec-8-5-admin-tables-on-pc.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The rest of the [pretest polish story](spec-pretest-polish.md)'s design checklist that Claude can do alone (part 1 was PR #100):
- DW-77: count pages read «Betaling: Delbetalt: 0 husstander» and «Fjelltur: vil gå: 3 personer», with two colons.
- DW-81: a household link that lands on a Gjester row is not highlighted. On a PC (≥ 60em) `#husstand-<id>` points into the hidden phone list, so the return link and the after-save redirect land at the top (spec 8.5, P2). «Allergilisten» and «Legg til husstand» reuse the back link's `count-back` class.
- DW-29: three px width breakpoints are left (`339.98px`, `299.98px`, `259.98px`), against DESIGN.md › Narrow widths.
- DW-34: RSVP form CSS uses raw px where a spacing token has the same value.
- DW-28: `og:title` is still «Invitasjon»; Rikke chose «Bryllupsinvitasjon» and «Åpne lenken for å se den.» on 2026-11-21.
- DW-27: the dark programme icons almost disappear on a dark contrast theme; Rikke chose a white circle behind them on 2026-11-21.
- DW-26: MT-11 has to be measured again at 360 × 560 and 320 × 568.

**Approach:** Small, separate fixes in Python, templates, CSS and tests, each following DESIGN.md or Rikke's recorded choice. No migration.

**Decisions (Claude, on the delegation; DESIGN.md and Rikke's choices win):**
- DW-77: when a count title already has a colon («Betaling: Delbetalt», «Fjelltur: vil gå»), the number follows after « · », the site's separator: «Betaling: Delbetalt · 0 husstander». Every other heading keeps EXPERIENCE.md's «Kommer: 9 personer». One helper builds the heading. The `[forslag]` copy review stays with Rikke's general copy read.
- DW-81: `:target` marks the phone row with a 4px `green-dark` bar on the left and the field surface behind it. A small script (`admin-row-target.js`, progressive enhancement) handles a PC. If the `#husstand-<id>` target is not displayed, it scrolls to `#husstand-tabell-<id>`, gives it the same mark and moves focus there. The fragments in `config/admin_rsvp.py` stay. In forced colours the mark is a `Highlight` outline. The two links get their own class `admin-link` with the same target size, so `count-back` means only «back». The muted note contrast is already measured in DESIGN.md › Contrast pairs (ink-muted on panel-cream, 4.95:1 or more), so nothing changes there.
- DW-29: the three breakpoints become `21.2487em`, `18.7487em` and `16.2487em` (the same widths at 16px text). They are checked in Edge at default and 20px text, and the test's `PX_ALLOWED` becomes empty.
- DW-34: in the RSVP form section, raw `4/8/12/16/20/24/32px` in margin, padding and gap become `--space-1` … `--space-7`. Values without a token (6, 18, 22, 26px) and borders and radii stay.
- DW-28: Rikke's wording exactly. The page `<title>` «Invitasjon» does not change.
- DW-27: under `forced-colors: active` the icons get `forced-color-adjust: none`, a white background, `border-radius: 50%` and 4px padding. Playwright's emulation repaints only what CSS asks, so the check in Edge shows the circle; the real Windows contrast theme is Rikke's check (MT-2 row).
- DW-26: MT-11 is measured again in Edge and recorded; no code change.

</frozen-after-approval>

## Implementation Notes

## Review Triage Log

## Verification

- `uv run pytest`, ruff, ruff format, `djlint --check .` and `makemigrations --check` are clean.
- Edge (Playwright): the count pages; Gjester with `#husstand-<id>` at 360 and 1280; the front page and Program at 360 × 560, 320 × 568, 300 × 568 and 180 × 320, with default and 20px text; Program with forced colours emulated, dark.
