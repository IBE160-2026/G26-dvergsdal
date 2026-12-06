---
title: 'Changes after the family user test (2026-12-06)'
type: 'feature'
created: '2026-12-06'
status: 'done'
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
- [x] DESIGN.md, EXPERIENCE.md -- record the 2026-12-06 decisions -- design first.
- [x] `days_fields.html`, `forms.py`, `steps.py` -- marker + `groups_shown()` used in both `_which_days` and `_days_switched`; new wording -- bug 5, item 6.
- [x] `tests/test_rsvp_days.py` -- regression test for the matrix; update posts that rely on the draft -- bug 5.
- [x] `front_page.html`, `site.css` -- greeting, air, scroll hint -- items 1–3.
- [x] `programme.html`, `practical.html`, `overnight_fields.html`, `forms.py` -- items 4, 7, 8.
- [x] `tools/prepare_images.py`, `static/img/favicon-32.png`, `static/img/README.md` -- item 9.
- [x] Update affected tests; MT-11 re-run in `docs/manual-test-plan.md`.

**Acceptance Criteria:**
- Given a household with JavaScript on, when the guest clicks «Nei» on step 2 and presses «Fortsett», then the day groups appear with no error.
- Given the front page at 360 × 560 and 320 × 568, then the hero still ends above the fold. At 390 × 844 it has more vertical space than before, and the scroll hint is visible.
- Given the front page, then «Kjære <names>» stands above the names in the invites style, and no «for <names>» line remains.

## Implementation Notes

- Built directly from the spec in this session (no implementation subagent), in the worktree `aill-brukertest` on `fix/brukertest-familie`, in small commits: bug fix (with a regression test that failed first: 303 to `?feil=1`), wording, front page, yoga, cabin texts, practical page, favicon, design docs, test plan.
- Order: the code commits came before the DESIGN/EXPERIENCE commit, against «design first». The decisions were in the approved spec before any code, and the documents were updated in the same branch before review.
- Bug 5: `DaysForm.groups_shown()` reads the hidden `day_groups=shown` marker that `days_fields.html` writes with the groups (or any posted day, for a page from before this change). `_which_days` and `_days_switched` both use it instead of `draft.whole is False`. Two older tests posted «Nei» as if the groups were shown, without the marker. They now send it, as a real page does (`test_no_day_for_anyone_after_the_reveal`, `test_endre_keeps_fra_on_velg_and_the_day_groups`).
- Front page: the greeting reuses `.hero__invites` (plus `.hero__greeting` for its margin). Air from `@media (min-height: 43.75em)`. The scroll hint's animation sits in the single `prefers-reduced-motion: no-preference` block, because `tests/test_design_system.py` reads one block per query. `test_nothing_moves_by_itself` now allows exactly this one animation. The hidden link text is «Bla ned til resten av invitasjonen», because «Alt om helgen» in it would come before the section in the page order test.
- Practical page: Rikke approved the step-3 sentence. On the practical page it ends «Svar da «Nei» på overnatting i svarskjemaet», since that page is not the form. The room line is repeated there. The `h3` gets its own `.info-sheet h3` rule with the «Godt å vite» values. A shared selector broke a design test that reads that rule alone. That was fixed in a follow-up commit, after one commit went in with a failing test because of a `&&` chain that did not stop on the failure.
- Favicon: `FAVICON_BRIGHTNESS = 2.0` in `tools/prepare_images.py`, picked from a preview of 1.0/1.6/2.0/2.4 on light and dark tabs. A second run gives a byte-identical file, and only `favicon-32.png` changed.
- Measured (MT-11, Edge 158): the hero ends at 544px at 360 × 560 and 320 × 568 (before 552px), and at 608px at 390 × 844. The hint ends at 658px there and at 594px, just below the fold, on the two small sizes.
- Verification: full `uv run pytest` 2256 passed, 4 skipped before review, and 2258 passed, 4 skipped after the review patches. `ruff check`, `ruff format --check` and `djlint --check .` exit 0. `ruff check`, `ruff format --check` and `djlint --check` are clean. Playwright runs: MT-136 (step 2 with JS) and MT-137 (animation and reduced motion).

## Spec Change Log

## Review Triage Log

Three layers in one pass: Blind Hunter (B), Edge Case Hunter (E) and Verification Gap (V).

- B1 UX-DR54 changed, but Story 1.5's AC and the epics change log were not: medium, patched (AC note and change-log row).
- B2 EXPERIENCE.md still has «for Sigmund og bestemor» in Hero lines, the Hero sheet row and UJ-1: medium, patched.
- B3 DESIGN.md hero-spacing paragraph is stale; new values are off the 4-based scale; −16px is undocumented: medium, patched (the paragraph names the greeting, the air, the −0.01em, the hint's margins, and why 10/14px stay: Rikke approved them in the screenshot).
- B4 The content source `ux/innhold/programmet-og-praktisk.md` has the old yoga text and lacks the room and stay-elsewhere texts: medium, patched.
- B5 / E3 Possible loss of saved days on a «Nei» reveal without the marker: false. `Draft` keeps `days` only while `whole` is False (draft.py, «kept only after «Nei»»), and the GET page writes the groups and the marker whenever `whole` is False. A page without the marker therefore never meets saved days. A test written to show the loss failed for this reason and was removed together with the trial patch.
- B6 `.info-sheet h3` duplicates the «Godt å vite» rule: low, rejected. A shared selector broke `test_good_to_know_values_follow_design`, which reads that rule alone. Merging means changing the test for 4 lines of CSS.
- B7 The room line sits both in `OvernightForm.ROOMS_TEXT` and in `practical.html`: low, rejected. Info-page text lives in its templates by design (practical.html header: «The text lives here»), and each copy has a test.
- B8 MT-11 was not run for the longest household: high, patched. «Kjære Arild, Marie, Filippa og Leone» wrapped at 320px and the hero ended at 570px, past the 568px fold (552px before the story). −0.01em letter spacing below 21.25em keeps it on one line (544px for all four test households), with a CSS test. 340 × 568 (654px, 662px before the story) is deferred as pre-existing.
- B9 The hint's target size, focus and forced colours are untested: low, partly patched. Playwright measured 44 × 44 and a 3px focus ring (MT-137). A screen reader and forced colours are deferred.
- B10 The hint jumps past the lead-in and the garland: false as a defect. The target is «Alt om helgen», where the content starts, as Rikke chose (link to «Alt om helgen»).
- B11 The Scroll hint row has no frontmatter key, and the template header order omits the hint: the key part is false (no token exists, and the rule is «where one exists»). The header order was patched.
- B12 `test_household_line_and_du_or_dere` no longer tests du/dere: false. It still checks «inviterer deg/dere» and the lead-in for both forms.
- E1 A page served before deploy (groups, no marker, nothing ticked) reveals again instead of erroring: low, rejected. It only happens in the deploy window, the guest just sees the groups again, and a fallback would add a branch.
- E2 The same old page, then autosave or «Velg», keeps unticked days: low, rejected for the same reason. The next page carries the marker.
- E4 / E5 Stale DESIGN hero-spacing paragraph and EXPERIENCE Hero sheet row: duplicates of B3 and B2, patched there.
- V1 No test posts the marker with no days to autosave or «Velg»: medium, patched (`test_autosave_with_the_groups_and_no_box_ticked_clears_the_days`).
- V-other: same as E1, rejected.

## Verification

**Commands:**
- `uv run pytest` -- all green (4 skipped on SQLite)
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- clean

**Manual checks:**
- Playwright against Edge: hero bottom at 390 × 844, 360 × 560 and 320 × 568, step 2 «Nei» with JS on.
