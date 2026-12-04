---
title: 'Pretest polish, part 2: count headings, household targets, em breakpoints, spacing tokens, link preview and icons in contrast themes'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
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

Commits on `fix/polish-design-2`: spec `17c6785`, code and tests `4f419cb`, DESIGN.md `c21da0d`, then review fixes and documents.

- **Files:**
  - Count headings: `dashboard/counts.py` (`count_heading`) and `dashboard/views.py`.
  - Gjester: `dashboard/templates/dashboard/guests.html` (script, `admin-link`/`admin-link-line`) and the new `static/js/admin-row-target.js`.
  - Link preview: `wedding/templates/wedding/components/link-preview.html`.
  - CSS: `static/css/site.css`.
  - Tests: `test_counts.py`, `test_admin_count_page.py`, `test_admin_guests_page.py`, `test_design_system.py`, `test_form_components.py`, `test_guest_privacy.py`.
  - Documents: DESIGN.md (Narrow widths, Programme icon, Admin screens), EXPERIENCE.md (A3), the 1.4c and 8.5 specs, and the manual test plan (MT-10, MT-11, MT-76, MT-129, MT-130).
- **DW-29:** the narrow gutters (`259.98px`) and the one-sided timeline (`16.2487em`) are now the same query, so the three blocks of that width are merged into one, after the small-phone and stack blocks as before. The tests' `NARROW_QUERY` and `TIMELINE_QUERY` are now the same string.
- **Edge (MT-129):**
  - At 16px text every measurement is the same as before.
  - At 20px text, 360 × 560 takes the 12px gutter and stacks the topic rows. The hero ends at 848px, against 882 before.
  - No page scrolls sideways at 180 to 360px.
- **DW-26 / MT-11:**
  - 360 × 560 passes: the hero ends at 552px.
  - 320 × 568 fails: the hero ends at 578px because «Hardingasete · Hardanger» needs 279px and has 276px, so it wraps.
  - The cause is the hero spacing Rikke chose on 2026-11-21, not this change: the result is the same with `text-wrap: pretty` switched off.
  - No code change. It is a question for Rikke.
- **DW-34 deviation:** `.form-sheet { padding: 20px 18px }` stays raw. Half a token pair (`var(--space-5) 18px`) reads worse than two measured values from the mockup. Only the 4px values had a token to map to.
- **DW-81 focus:** after a save (`?svar=lagret`) the row is marked and scrolled into view but does not take focus, so «Svaret er lagret.» is still read from the top, as before (Edge Case Hunter). The notice component forbids `live` on a notice that is there at load.
- **Found on the way:** on Gjester, Oversikt, the household page and Innstillinger, notices placed straight on the green admin page had their state colour on page-green. «Svaret er lagret.» read `rgb(61, 90, 42)` on the green, about 1.6:1. `.admin-main > .notice` now has `panel-cream` behind it (DESIGN.md › Notice: «on cream»). The focus ring keeps the green-page colour because it is drawn outside the notice.
- **Tests that fail on the old code:** the count heading tests, the em-breakpoint test, the preview test, and the icon, row-mark, notice and spacing-token CSS tests.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 11), Edge Case Hunter (E, 12 incl. checked-clean areas), Verification Gap (V, 9 to-do points).

| # | Finding | Verdict | Route |
|---|---|---|---|
| E1 | `--focus-color: focus-on-panel` on a notice straight on the green puts a dark ring on the green (1.8:1) | high | patch: override removed; the ring stays cream on green |
| E2 | After a save the row took focus, so a screen reader skipped «Svaret er lagret.» | medium | patch: no row focus with `?svar`; `live` rejected (the component forbids it at load) |
| E3 | The table wrapper clips a row's outline; forced-colours mark looks like focus | medium | patch: outlines drawn inside (`outline-offset` negative) |
| E4 | Widening from phone to PC does not mark the row | low | patch: `matchMedia` change listener |
| E5, B5 | Hash change left the old mark, or removing tabindex dropped focus to body | low | patch: the old mark is cleared first; tabindex is left on the old row |
| B1 | DESIGN.md programme-icon row still said «not built yet» | low | patch |
| B3, V | EXPERIENCE.md A3 and DESIGN.md Admin screens/Notice lacked the new rules | low | patch: dated notes |
| B4 | Dead comment above the removed `PX_ALLOWED` | low | patch |
| B6, E8 | The page test copies the separator rule | low | patch: `test_count_heading_never_has_two_colons` with literal headings in `test_counts.py` |
| B8 | New literal `padding: 4px` | low | patch: `var(--space-1)` |
| B9 | Forced-colours outline on every cell | low | patch: on the row |
| B10 | The two links still sat in `count-back-line` | low | patch: `admin-link-line` |
| B11, V, E9 | Narrow widths header still in px only | low | patch: em first |
| B2 | MT-8/MT-10 and the 1.4c spec not updated | false | MT-10 and the 1.4c note were updated; MT-8's expected column has no preview text |
| B7, V | The script's behaviour has no automated test | low | reject: no browser test runner in the project; MT-129 records the Edge run |
| V | DW-34 not tested; 20px in `.form-sheet` | low | patch: `test_rsvp_form_spacing_uses_the_tokens`; the 20px deviation is recorded above |
| V | MT-76 expected, MT-2/icons for Rikke, 1.4c checkbox, issues.md entries | low | patch: MT-76 updated, MT-130 added for Rikke, checkbox ticked, issues.md in the session log |
| V | Old specs and retros still say 339.98px or `count-back` | false | historical records of what was true then; the current rules are in DESIGN.md |
| E6 | The row background is only 1.13:1 against the panel | low | reject: the 4px green-dark bar (9:1) carries the mark; the surface is a soft extra |
| E11 | The icon is drawn at 48px inside the circle, and its corners are clipped | low | reject: the line drawings have empty corners; the Edge screenshot shows whole icons |
| E8 | «Senger totalt: 3 personer» counts beds as people | low | defer: older than this change, DW-109 in deferred-work |

## Verification

- `uv run pytest`, ruff, ruff format, `djlint --check .` and `makemigrations --check` are clean.
- Edge (Playwright): the count pages; Gjester with `#husstand-<id>` at 360 and 1280; the front page and Program at 360 × 560, 320 × 568, 300 × 568 and 180 × 320, with default and 20px text; Program with forced colours emulated, dark.
