---
title: 'Round five, part 1: an all-white flower line, the real programme times, a «komme tidligere» sheet and the new Hardingasete text'
type: 'feature'
created: '2026-12-09'
status: 'done'
baseline_commit: '34b960f036549a9a50cf39920e47a91779516211'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-runde-fire-justeringer.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** On 2026-12-09 Rikke sent round five. She split it in two («Del i to»), and this spec is part 1, the content. The RSVP form is part 2, recorded in `deferred-work.md`. Part 1 covers four things:
- The flower line around «Alt om helgen» should be all white.
- The programme has real times, without the hike and the rebus.
- Guests who want to come on Thursday need a word, without anyone feeling expected to.
- The Hardingasete text on «Praktisk» is replaced with hers.

**Approach:** Text and template changes, one new CSS component (a `<details>` sheet, so no script), and the flower line made from her new white PNG. The prototype is in [.working/runde-fem/](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/runde-fem/): `tidlig-ark.py`, `tidlig-ark.jpg`.

## Boundaries & Constraints

**Always:**
- **Flower line:**
  - `blomsterlinje.png` is made from her new file, renamed to `26-FlowerLineWhite.png` in `egne-bilder/`. It is all white (flowers, stems and line) on transparency, 2172 × 724.
  - Drop the faint alpha haze, crop to the opaque box and resize to 592px wide.
  - No recolouring: the image stays white, as she drew it.
  - Remove the old cream recolouring step, its constants and its test, and add a test that the file is near-white.
- **Programme:** times are written Norwegian-style, with a full stop between hours and minutes and an en dash for ranges (Rikke gave them as «18-21»).
  - **Fredag:**
    - Hyttene er klare: 12.00
    - Middag: 18.00–21.00
    - Badstue, stamp og mingling: 20.00–22.00
    - The hike («Stryk fjellturen») and the rebus («Stryk rebusen») are removed, and the hike line in «Godt å vite» goes too.
  - **Lørdag:**
    - Yoga for amatører: 08.30–09.00
    - Frokost: 09.30–11.00
    - Vi drar til kirka: 13.15
    - Vielsen: 14.00
    - «Lunsj og cider utenfor kirka» (renamed): Etter vielsen
    - Middag og fest: Fra 16.30
  - **Søndag:**
    - Frokost: 08.00–10.00
    - Hyttene skal være tomme: 13.00
  - Names, icons and «Godt å vite» are otherwise as now.
- **«Komme tidligere» sheet** (Rikke chose A, 2026-12-09):
  - It is a small paper sheet between the voluntary line and «Fredag»: a `<details>` whose `<summary>` reads «For de som ønsker å komme tidligere», in italic. A thin chevron sits on the right. It does not move or animate; it points up when the sheet is open.
  - Closed by default. When open, a hairline under the summary, then this text:
    - «Torsdag 25. mai er en nasjonal helligdag. Vi vet at noen derfor tar seg fri fra jobb 26. mai og ønsker å komme tidligere til Hardanger. **Dette er ikke noe vi forventer.**»
    - «For de som ønsker dette, kan vi hjelpe med å finne overnatting torsdag til fredag. Formiddagen fredag 26. mai tenker vi å gå en fjelltur, og alle som vil, er hjertelig velkommen til å bli med!»
  - Her capitals «DETTE ER IKKE NOE VI FORVENTER» are rendered in bold, in normal case, as shown in the prototype. Typos are fixed: «overnatting», «torsdag», «ønsker».
  - Keyboard: the summary is focusable, at least 48px tall, with a visible focus ring. Forced colours show the chevron.
- **Praktisk › Hardingasete og hyttene:** the paragraphs are replaced by her text (spelling fixed: «Hardingasete tilbyr overnatting til alle…», «Hardingasete» capitalised). The `h3` «Vil dere bo et annet sted?» and its paragraph are kept. «hardingasete.no» and «Instagram» become two links to `https://www.hardingasete.no/` and `https://www.instagram.com/hardingasete/`, with `rel="noreferrer"`. The removed sentences (cleaning, room sharing, sauna) go.
- **Vielsen** on «Praktisk» reads «Lørdag 27. mai kl. 14.00» (the time is now known).
- Planning docs follow the change: EXPERIENCE.md programme events, PRD FR-9 (no hike or rebus in the programme; the Thursday sheet), DESIGN.md (`flower-divider`, the new sheet), the mockup `info-program.html` that the tests compare against, `egne-bilder.md` (entry 26), and a dated note in epics.md.
- No sideways scroll at 320px or 180 × 320. The front page images stay within 450 KB. Every image comes from `tools/prepare_images.py`, reproducibly.

**Never:**
- No change to the RSVP form, the `hike` field, the dashboard or the privacy text (part 2).
- No new JavaScript.
- The hike and rebus icon files are not removed yet (part 2 decides the hike).
- No `PRODUCT.md`/`DESIGN.md` in the repo root.

</frozen-after-approval>

## Code Map

- `tools/prepare_images.py`:
  - L138–147 `FLOWER_LINE` and its constants.
  - L399 `prepare_flower_line()`: simplify to haze, crop and resize.
  - The header comment (L13, L29–31) names 25.
- `guests/templates/guests/programme.html`:
  - the timelines and Friday's «Godt å vite»;
  - the new `<details>` goes after `.voluntary-line`.
- `guests/templates/guests/practical.html`: `#vielsen` (`kl. [tid]`) and `#stedet`.
- `guests/templates/guests/front_page.html`: the flower line's `height` follows the new file's height at 296px wide.
- `static/css/site.css`:
  - `.info-sheet` is at L1783.
  - The `<details>`/`summary` pattern to reuse is `.respondent__switch` at L1193 (marker hidden, min target).
  - Add a `.early-sheet` block near the info sheets, with a forced-colours rule.
- `tests/`:
  - `test_programme_page.py`: `EVENTS` L52–70; L221 (the allowed times); L235 (the mockup icons); L261–266; L371–374 (the round-three hike order test, which goes).
  - `test_practical_and_story_pages.py`: L192 and L252.
  - `test_images.py` and `test_design_system.py`: the flower line's cream tests from round four.
  - Add tests for the sheet: closed `details`, the summary text, the two paragraphs, and that it comes before `#fredag`.
- `.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/mockups/info-program.html`: the test oracle for the programme text. Update its events and its «Godt å vite», and add the sheet.
- Docs:
  - EXPERIENCE.md L116 and L199;
  - PRD FR-9 L335;
  - DESIGN.md;
  - `egne-bilder.md`;
  - `static/img/README.md`;
  - epics.md;
  - `docs/manual-test-plan.md`: MT-145's result is not run; add MT-146 for round five on the phone.

## Tasks & Acceptance

**Execution:**
- [x] Rename `.docs/planning-artifacts/ux/egne-bilder/Hvit baby’s-breath blomsterlinje.png` to `26-FlowerLineWhite.png` (`git mv` after adding); update `egne-bilder.md`. Keep 25 as history.
- [x] `tools/prepare_images.py` -- the white flower line; run twice; `git status` clean after the second run.
- [x] `programme.html` and `site.css` -- the times, the removals, the sheet.
- [x] `practical.html` -- the new Hardingasete text and the Vielsen time.
- [x] The mockup and the tests -- as in the Code Map.
- [x] Docs in the Code Map.

**Acceptance Criteria:**
- Given the programme on a phone, when it loads, then the sheet is closed above «Fredag» with a still chevron. Tapping it opens the text, and tapping again closes it.
- Given Friday, when it renders, then it lists only Hyttene er klare 12.00, Middag 18.00–21.00 and Badstue, stamp og mingling 20.00–22.00, and no «fjelltur» text is left outside the sheet.
- Given Saturday and Sunday, when they render, then the times are as listed.
- Given «Praktisk», when it renders, then «Hardingasete og hyttene» has Rikke's text with two working links, and Vielsen says kl. 14.00.
- Given «Alt om helgen», when it renders, then the flowers, stems and line are white.
- Given `uv run pytest`, ruff and djlint, when run, then all pass.

## Implementation Notes

- **Wording correction (Rikke, 2026-12-14):** At Rikke's request, «For de som ønsker å komme tidligere» and «For de som ønsker dette» use «dem» after the preposition. The rendered page, mockup, tests, EXPERIENCE.md, DESIGN.md, epics.md and PRD FR-9 follow.

- **The Hardingasete text was added after the subagent.** The spec named the change but did not quote Rikke's text, so the implementation subagent left `#stedet` unchanged rather than invent it. The orchestrating session had her message (2026-12-09) and added it: three paragraphs, the kept «Vil dere bo et annet sted?», and a closing line «For mer informasjon om Hardingasete, se deres nettside og Instagram» with the two links (`rel="noreferrer"`). Fixes: «tilbyr bo» → «tilbyr overnatting», «hardingasete» capitalised. The test now pins the new sentences and that the old ones are gone, and a new test checks both links. `programmet-og-praktisk.md` and the Story 1.6 note in epics.md follow.
- **Flower line haze is alpha 1–8, not 1–2.** 26 has specks of alpha 3–8 well outside the drawing (57 005 pixels from row 176 to 484); with the round-four threshold of 2 the box was 2076 × 309 and its outer rows were empty after scaling, so «crop to the opaque box» failed. At 8 (about 3 %, unseen on the green) the box is 2045 × 266 and the file is 592 × 77; the template's `height` went from 40 to 39. The script runs byte-identical twice.
- **«Near-white» test.** The drawing has soft grey shading inside the flowers (about 6 % of the drawn pixels have a channel below 200), so the test asks that every pixel with alpha above 128 is untinted (channels within 12 of each other; the round-four cream had a spread of 27), that at least 90 % are near-white and that the mean is at least 230 (measured 237.8).
- **Sheet padding 8px 22px, not 0 22px as in the prototype.** With no vertical padding the summary's 3px focus ring at 3px offset lay on the green page above and below the sheet, where the dark green ring has little contrast. 8px keeps it on the sheet, clear of the wavy edge; the closed sheet is 16px taller than in `tidlig-ark.jpg`. The mockup and DESIGN.md › early-sheet say the same.
- **Times are plain text** in the existing `span`, as before; EXPERIENCE.md said `<time>`, which the build had not used since Story 7.4, so the row now says plain text. The test accepts a time as `HH.MM`, `HH.MM–HH.MM`, «Fra HH.MM» or «Etter vielsen».
- **Placeholders.** «[tid]» and «[turmål og møtested]» are gone from the programme, and «[tid]» from Praktisk, so they left `APPROVED` in `test_guest_page_placeholders.py` (the test requires every approved token to still be present); the PRD changelog has a row.
- **Not changed:** `flower-divider` in DESIGN.md is the RSVP gypsophila; the flower line is `flower-line`, which is what was updated. The hike and rebus icon files stay (part 2). The RSVP hike step, the dashboard and the privacy text are untouched.
- **Screenshots** at 390 × 844, 320 × 568 and 180 × 320 (`.working/runde-fem/resultat.jpg`, script `skjermbilder.py`): document width equals the viewport on the programme (sheet closed and open), Praktisk and the front page; the summary is 48px tall at 390 and 72px where it wraps; a click opens and a second click closes the sheet; Tab reaches the summary and Enter opens it; under forced colours the chevron is drawn.

## Spec Change Log

## Review Triage Log

Three reviewers (blind hunter, edge-case hunter, verification gap) on the diff 34b960f..HEAD, 2026-12-09. Patches sent back to the implementation subagent.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | `egne-bilder.md` entry 26 says haze alpha 1–2; the code uses 8 (all three reviewers) | low | patch | `FLOWER_LINE_HAZE = 8`; README, DESIGN.md and this spec say 8. |
| 2 | The RSVP form still says «Fjelltur, middag og rebus» on Friday and asks about the hike; the sheet does not say how to sign up (edge case, verification gap, blind) | medium | defer | `steps.py:112`, `forms.py:484`. The intent keeps the form out of part 1 («No change to the RSVP form»); part 2 rewrites both. Recorded in `deferred-work.md`. |
| 3 | The content doc does not say Rikke's 12.00 / 13.00 replace the cabin periods Hardingasete confirmed | low | patch | Changelog row 2026-11-29 kept the periods; the new row needs the source. |
| 4 | FR-9 still says everyone sees the hike, now behind a closed sheet | low | patch | The PRD sentence contradicts the closed sheet. |
| 5 | The room-sharing sentence (user test 2026-12-06) and «Prisen for hytta står i svarskjemaet» dropped without a note | low | patch | Rikke replaced the whole text; a changelog note says so. |
| 6 | MT-145 still open, expecting a cream line | low | patch | Marked replaced by MT-146. |
| 7 | MT-146 misses the links, the keyboard and 180 × 320; no record of the Playwright run or the 450 KB budget | low | patch | Rows added, budget measured. |
| 8 | The mockup intro still says the times are placeholders | low | patch | `info-program.html` ~L458. |
| 9 | The link test fails with a bare KeyError | low | patch | `assert url in hrefs` first. |
| 10 | Redundant `"open" not in attrs` after an exact attrs check | low | patch | Deleted. |
| 11 | The round-five session log cited by `deferred-work.md` does not exist yet | false | reject | It is written at the end of the session (CLAUDE.md, sesjonslogg), before the PR. |
| 12 | The spec is still in review with empty logs | false | reject | The review was running; this log and the status follow. |
| 13 | `height="39"` could drift from the file; no test ties them | low | reject | `.details__divider` has `height: auto`, so no distortion; same rejection as round four #15. |
| 14 | `skjermbilder.py` lacks an argv check and does not report the Tab count; no 180 × 320 focus-ring screenshot | low | reject | A one-off prototype script under `.working/`; the keyboard and widths are now in the MT row. |

## Verification

**Commands:**
- `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- all pass.
- `uvx --with pillow==13.0.0 python -I tools/prepare_images.py` twice -- `git status` clean after the second run.

**Manual checks:**
- Screenshots at 390 × 844 and 320 × 568: the programme with the sheet closed and open, «Praktisk» › Hardingasete, and «Alt om helgen». Save them in `.working/runde-fem/` and show them to Rikke.
