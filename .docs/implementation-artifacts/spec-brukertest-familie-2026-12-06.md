---
title: 'Changes after the family user test (2026-12-06)'
type: 'feature'
created: '2026-12-06'
status: 'in-progress'
baseline_commit: 'bc207217d393e8ff3496362ad02b4db793f23f79'
route: 'dispatch'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke tested the invitation on family on 2026-12-06 (session log `brukertest-familie`). The testers found one real bug: on step 2, «Nei» followed by «Fortsett» shows an error before any day groups have been shown. They also found unclear wording, and the front page did not make them scroll. The cabin choice reads as vague, it is not clear that guests may stay elsewhere, yoga sounds demanding, and the tab icon is too dark to see.

**Approach:** One story with small changes, design documents updated first. Rikke approved the texts word for word on 2026-12-06:

1. **Hero greeting.** «Kjære <household names>» goes above «Rikke & Valdemar», in the same italic style as «inviterer dere til sitt bryllup» (names italic too). The «for <names>» line below the place goes away.
2. **More air in the hero** on screens tall enough for it. The 360 × 560 and 320 × 568 budget (hero ends above the fold) is kept.
3. **Scroll hint** below the hero sheet, so guests see there is more below. Rikke turned down a static text line and a static arrow («Elsker ingen av de to. Kunne det var mer animasjo/bevegelse?») and chose variant C from two videos: a cream down-arrow alone, a link to «Alt om helgen» with a hidden text, which bobs gently three times (under 5 seconds, WCAG 2.2.2) shortly after load and then stands still. It does not move with `prefers-reduced-motion: reduce`.
4. **Yoga.** The programme event is «Yoga for amatører». «Godt å vite» reads «Yogaen holdes av vår venn Einar, som er stiv som en stokk, så her kan alle møte opp akkurat som de er. Ta med treningstøy.»
5. **Bug, step 2.** Autosave already stores `whole=False` when «Nei» is clicked, so `_which_days` thinks the day groups were on the page and validates empty days. Whether the groups were shown is read from a hidden marker the template writes with the groups, not from the draft.
6. **Step 2 choice** becomes «Nei, velg dager for hver person».
7. **Cabin.** The step 3 choice becomes «Ja, en seng på en av hyttene hele helgen – <price>». «Les mer om hyttene» adds «Dere får senger på rom bare med dem dere bor sammen med til vanlig, ikke med andre gjester.»
8. **Staying elsewhere.** Step 3 says «Dere kan også bo et annet sted, for eksempel på et hotell i nærheten. Velg da «Nei» her.» Praktisk informasjon gets a paragraph headed «Vil dere bo et annet sted?».
9. **Tab icon** lighter (favicon only. The seal on the page and the apple-touch icon stay as they are).

Speed (long caching of static files, cold start) is a separate story.

## Boundaries & Constraints

**Always:** Server-rendered and works without JavaScript. One-person households keep «deg»/«du» where texts already vary. Texts exactly as approved. Breakpoints in em.

**Never:** No change to prices, rules, the draft cookie format or the database. No new fonts or colours.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Nei after autosave | Draft `whole=False` from autosave, POST `whole=no`, no marker, no days | 302 to `#velg-dager`, no error, step not done | — |
| Nei with groups shown, nothing ticked | POST `whole=no` + marker, no days | 303 `?feil=1`, «Velg minst én dag for …» | as today |
| Nei with groups shown, valid days | POST with marker and days | step done, continue | — |
| No JS, first Nei | Draft `whole=None`, POST `whole=no` | reveal as today | — |

</frozen-after-approval>

## Code Map

- `guests/templates/guests/front_page.html` -- hero markup: `.hero__invites`, `.hero__household` (to move/restyle).
- `static/css/site.css:691-765` -- hero styles. The small-phone block is at ~1828, the narrow block at ~1857. Add height-based air with `@media (min-height: …em)` so the 560/568px budget is untouched.
- `wedding/rsvp/views/steps.py:146-160` (`_days_switched`), `163-215` (`_which_days`) -- the bug. `DaysForm` is in `wedding/rsvp/forms.py:168`; add a `groups_shown()` reading the marker.
- `wedding/rsvp/templates/rsvp/includes/days_fields.html` -- write the hidden marker inside `{% if show_groups %}`.
- `wedding/rsvp/forms.py:42` (`WHOLE_CHOICES`), `234-237` (`OvernightForm` labels; `PRICE_LABEL` «Hytte hele helgen» stays).
- `wedding/rsvp/templates/rsvp/includes/overnight_fields.html` -- details text, elsewhere line.
- `guests/templates/guests/programme.html:113,169` -- yoga name and «Godt å vite».
- `guests/templates/guests/practical.html` -- the Hardingasete sheet (`#stedet`), add the paragraph.
- `tools/prepare_images.py:143-145` -- favicon from the seal; lighten only the favicon, then regenerate `static/img/favicon-32.png`.
- Check-page and conflict lines use «hytte hele helgen» (EXPERIENCE.md:140). Leave them as they are, because they are summaries.
- Docs: DESIGN.md (hero order lines 496, 522, 657; budget note), EXPERIENCE.md rows 116, 121, 130, 133; `docs/manual-test-plan.md` (MT-11 re-run).
- Tests asserting old texts: `tests/test_front_page.py`, `test_programme_page.py`, `test_rsvp_days.py`, `test_rsvp_overnight_meals.py`, `test_rsvp_conflict*.py`, `test_private_invitation.py`, `test_log_masking.py`, `test_images.py`.

## Tasks & Acceptance

**Execution:**
- [ ] DESIGN.md, EXPERIENCE.md -- record the 2026-12-06 decisions -- design first.
- [ ] `days_fields.html`, `forms.py`, `steps.py` -- marker + `groups_shown()` used in both `_which_days` and `_days_switched`; new wording -- bug 5, item 6.
- [ ] `tests/test_rsvp_days.py` -- regression test for the matrix; update posts that rely on the draft -- bug 5.
- [ ] `front_page.html`, `site.css` -- greeting, air, scroll hint -- items 1–3.
- [ ] `programme.html`, `practical.html`, `overnight_fields.html`, `forms.py` -- items 4, 7, 8.
- [ ] `tools/prepare_images.py`, `static/img/favicon-32.png`, `static/img/README.md` -- item 9.
- [ ] Update affected tests; MT-11 re-run in `docs/manual-test-plan.md`.

**Acceptance Criteria:**
- Given a household with JavaScript on, when the guest clicks «Nei» on step 2 and presses «Fortsett», then the day groups appear with no error.
- Given the front page at 360 × 560 and 320 × 568, then the hero still ends above the fold. At 390 × 844 it has more vertical space than before, and the scroll hint is visible.
- Given the front page, then «Kjære <names>» stands above the names in the invites style, and no «for <names>» line remains.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest` -- all green (4 skipped on SQLite)
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- clean

**Manual checks:**
- Playwright against Edge: hero bottom at 390 × 844, 360 × 560 and 320 × 568, step 2 «Nei» with JS on.
