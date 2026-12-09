---
title: 'Round five, part 2a: the RSVP form''s texts and look: pop-ups for the programme, Hardingasete and privacy, new wording, wood «Fortsett»'
type: 'feature'
created: '2026-12-09'
status: 'done'
baseline_commit: 'ac9e4d38aaefaa1f2f6466dc6c872afb3070b6ea'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** On 2026-12-09 Rikke asked for round five's RSVP changes. Her words are quoted verbatim in [.logs/rikke/889-…-runde-fem-innhold.md](../../.logs/rikke/889-2026-12-09-11-21-18-runde-fem-innhold.md). She split the work («Del i to, 2a først»):
- **2a, this spec:** everything that does not change what is stored.
- **2b, deferred** in `deferred-work.md`: the three day choices, Thursday, the per-person days shown at once, and the hike step removed.

**Approach:** Wording changes, three pop-ups using the existing `guest-dialog` pattern, and the wood plaque on the forward buttons. The prototype is [.working/runde-fem-skjema/allergitekst.jpg](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/runde-fem-skjema/allergitekst.jpg).

## Boundaries & Constraints

**Always:**
- **Pop-ups** (Rikke: «pop up vindu som kan krysses ut igjen»):
  - Each pop-up is a modal `<dialog class="guest-dialog paper-sheet">` with a heading and a close button «Lukk» (an × with that accessible name) at the top.
  - Esc and a click on the backdrop close it, and focus returns to the button that opened it.
  - The content scrolls inside the dialog on small screens.
  - A small script opens it.
  - **Without JavaScript** (AD-1):
    - The programme and Hardingasete buttons are links to their pages with `target="_blank"` and `rel="noopener"`.
    - «Les mer om personvern» keeps today's `action=privacy` submit, which saves the step and goes to the privacy page.
  - **One source per text.** The pop-ups render the same template includes as the pages:
    - the programme's day sheets and the «komme tidligere» sheet;
    - Praktisk › «Hardingasete og hyttene» (Rikke's text from part 1);
    - the privacy page's sections, without the withdrawal dialog.
- **Days step:**
  - The day list with its info (`ul.day-list`) is replaced by a button «Se programmet», which opens the programme pop-up.
  - The question and the choices are unchanged (they belong to 2b).
- **Overnight step:**
  - The question is «Skal du bo på Hardingasete?» when the invitation says «deg» (one invited, `households.py:102`), otherwise «Skal dere bo på Hardingasete?».
  - The lead's «Hyttene er leid» becomes «Rommene bookes».
  - The price label «Hytte hele helgen» becomes «Pris for overnatting hele helgen».
  - The `PAY_NOTE`/`FREE_NOTE` line is removed from this step only. The meals step keeps it (Rikke: «Bare overnatting»).
  - The `<details>` «Les mer om hyttene» is replaced by a button «Praktisk informasjon om Hardingasete», which opens the Hardingasete pop-up.
  - The «bo et annet sted» line stays.
- **Allergy step:**
  - The four-paragraph consent text becomes Rikke's own, plus one sentence she approved: «Informasjon om allergier og matbehov er for at kjøkkenet skal kunne tilpasse maten. Vi ber om samtykke for hver enkelt person. Samtykket kan trekkes tilbake når som helst.»
  - Below it is a secondary button «Les mer om personvern», which opens the privacy pop-up.
  - The line «Det du skriver her, blir tatt vare på …» goes away.
  - «Dette er valgfritt.», the `id="samtykke-tekst"` that the consent groups point to, and the per-person fields are unchanged.
  - Bump `CONSENT_TEXT_VERSION` with the new hash, as the test pairs them.
- **Forward buttons:**
  - On the step that comes right before «se over», the «Fortsett» label reads «Se over svarene».
  - Every «Fortsett» and «Se over svarene» on the form steps get the same walnut plaque as «Svar på invitasjonen» (`treknapp.png` border-image, cream text, hover, and the forced-colours fallback).
  - «Tilbake» and the other secondary buttons stay as they are.
  - Cream keeps 4.5:1 on the plaque.
- The texts follow DESIGN.md and EXPERIENCE.md, which get the pop-up, button and wording changes. The PRD changes where its FR text quotes old wording. `docs/manual-test-plan.md` gets a new MT row for phone testing.
- No sideways scroll at 320px or 180 × 320. Every dialog works with the keyboard alone and in forced colours.

**Never:**
- No change to stored data, `DAY_KEYS`, the days question and its choices, the hike step, the dashboard or the counts (that is 2b).
- No change to the meals step's pay note.
- No duplicated copy of the programme, Hardingasete or privacy text.
- No `PRODUCT.md`/`DESIGN.md` in the repo root.

</frozen-after-approval>

## Code Map

- `wedding/rsvp/steps.py`:
  - `STEPS` L48–90: `Step.question` is static, so the overnight question needs the deg/dere rule (`wedding/rules/households.py:102`).
  - Find where `step.question` reaches the template (the h1 and the title) and pass the household's form.
- `wedding/rsvp/forms.py`:
  - `PAY_NOTE`/`pay_note` L53–64: keep them, the meals step uses them.
  - `OvernightForm` L247–278: `PRICE_LABEL`, `ROOMS_TEXT` (now unused, so delete it and its test) and `lead()`.
- `wedding/rsvp/templates/rsvp/includes/`:
  - `days_fields.html` L15–21 (the day list);
  - `overnight_fields.html` (the pay note, the `<details>`);
  - `allergy_fields.html` L23–34;
  - `consent_text.html`;
  - `wedding/services/consent.py` `CONSENT_TEXT_VERSION`.
- `wedding/rsvp/templates/rsvp/step.html` L75 and L90: «Fortsett» (and the hidden Enter copy). The last-step test is `next_step(...)` being the check page, in `wedding/rules/form_steps.py:62–88` / `wedding/rsvp/views/steps.py`.
- **Dialog pattern:**
  - `wedding/rsvp/templates/rsvp/includes/leave.html`, `static/css/guest-dialog.css`, `static/js/rsvp-leave.js` L20–35 (showModal, closing on the backdrop, returning focus).
  - Add a small `static/js/rsvp-info-dialog.js` driven by `data-` attributes, loaded where the leave assets are loaded.
- **Shared text:**
  - Split `guests/templates/guests/programme.html` (the sheet and three days), `practical.html` `#stedet` and `privacy_page.html` (the sections) into includes. The pages render the same includes.
  - The pop-ups need the prices and the code the pages get (`programme_prices`, the `code` for URLs).
- **CSS:**
  - `static/css/site.css` L667–687 (`.nav-bar__svar, .rsvp .button:not(.button--secondary)`), padding L1104–1106, forced colours L2787–2801: extend to the form's forward buttons.
  - `tests/test_design_system.py:709–729` asserts that `.button` has no `treknapp`: keep the rule scoped, for example `.form-actions .button:not(.button--secondary)`.
- **Tests that pin the old texts:**
  - `test_rsvp_days.py` (day-list lines);
  - `test_rsvp_overnight_meals.py` L137–160, 323, 344–360;
  - `test_rsvp_allergies.py` L37, 212–216;
  - `test_rsvp_who_is_coming.py` L446–447, 744 (`DAYS` tied to programme.html);
  - `test_form_steps.py` L87–103;
  - `test_privacy_page.py`, `test_programme_page.py`, `test_practical_and_story_pages.py` (the includes must keep the pages identical).
- **Docs:**
  - EXPERIENCE.md L218 (the read-more disclosure), L234 (Dialog), the Microcopy rows;
  - DESIGN.md (the Wood button, Dialog);
  - PRD FR-16/FR-26/FR-32 wording;
  - epics.md, a dated note.

## Tasks & Acceptance

**Execution:**
- [x] Includes for the programme, Hardingasete and privacy text; the pages unchanged in output.
- [x] The dialog markup, the script and CSS; the no-JS fallbacks.
- [x] Days, overnight and allergy steps -- the wording and buttons above; the consent version bump.
- [x] `step.html` and `site.css` -- «Se over svarene» and the wood plaque on the forward buttons.
- [x] Tests -- the new texts, the deg/dere question, the dialogs present with the shared content, the fallbacks (link `href`/`target`, the privacy submit), «Se over svarene» only on the last step, the plaque rule scoped, the consent hash and version.
- [x] Docs in the Code Map, and the MT row.

**Acceptance Criteria:**
- Given the days step with JavaScript, when «Se programmet» is pressed, then the programme opens in a pop-up, and «Lukk», Esc or a tap outside closes it, with focus back on the button.
- Given no JavaScript, when the programme or Hardingasete button is pressed, then the page opens in a new tab. When «Les mer om personvern» is pressed, then the step is saved and the privacy page opens.
- Given the overnight step for Synne (one invited), when it renders, then it asks «Skal du bo på Hardingasete?», with «Rommene bookes» and «Pris for overnatting hele helgen», and no pay note.
- Given the allergy step, when it renders, then the consent text is Rikke's three sentences and the button below opens the privacy text.
- Given the last step before «se over», when it renders, then the forward button reads «Se over svarene». Earlier steps read «Fortsett». Both are wood plaques.
- Given `uv run pytest`, ruff and djlint, when run, then all pass.

## Implementation Notes

2026-12-09, Claude (dev):
- Includes: `guests/templates/guests/includes/` (programme-days, programme-early, practical-hardingasete, privacy-sections), each taking `in_dialog` to drop the `paper-sheet` class; the privacy include leaves out the withdrawal UI in the pop-up. The three pages render the same as before (compared whitespace-normalised).
- Pop-ups: `rsvp/includes/info-dialogs.html` + `info-dialog.html`, outside `#rsvp-form` (no nested forms), guest mount only (they need the code); `static/js/rsvp-info-dialog.js` loads from `step.html` only on steps with a pop-up. «Lukk» comes first in the markup and floats right of the heading, so it gets focus on open; the body is a focusable labelled region so the keyboard can scroll it.
- `Step.question_to_one` + `heading(to_one)` for du/dere (UX-DR51 `speaks_to_one`); `continue_label` is «Se over svarene» when `next_step` is None.
- Removed as dead after the change: `Day.summary`, `ROOMS_TEXT`, the `day_list`/`rooms_text` field context, the `.day-list` CSS. `pay_note` stays for the meals step.
- Consent: version 2026-12-09, hash `c131baff…`.
- Found in the Playwright run (MT-149) and fixed: at 180 × 320 the heading «Praktisk informasjon» pushed the pop-up wider than the screen and the paper sheet slid off the text when focus went to ×. Fixed with `overflow: clip`, the floated ×, and the narrow gutter/padding and body-size heading below 16.25em.

## Spec Change Log

## Review Triage Log

Three reviewers (blind hunter, edge-case hunter, verification gap) on the diff ac9e4d3..22006f9, 2026-12-09. Patches sent back to the implementation subagent and fixed in af60a4c; MT-149's Playwright script re-run afterwards, all checks passed.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | On the CSRF-failure render the programme pop-up gets no `programme_prices` and says «dekker vi» for paid meals | medium | patch | `guests/views.py` CSRF path builds `page_context` without the prices; the prices are now computed where the dialog renders. |
| 2 | External links inside the pop-ups (Datatilsynet, hardingasete.no, Instagram) leave the form; the allergy step is not autosaved | medium | patch | Open in a new tab when `in_dialog`. |
| 3 | «Se over svarene» on the who step when a draft says nobody comes | low | patch | `form_steps` gives `("who",)`, so the next step is the check page until «Kommer» is ticked; never on the who step. |
| 4 | Modifier clicks on the link openers open the pop-up instead of a new tab | low | patch | Skip when a modifier or a non-left button. |
| 5 | Privacy text in the pop-up says «numrene nederst på siden» | low | patch | The bottom of the page is behind the modal. |
| 6 | The Hardingasete pop-up repeats «Svar da «Nei» …» next to the step's own line | low | patch | Left out `in_dialog`. |
| 7 | Dialog title and included section headings at the same level and the same style | medium | patch | Headings one level down `in_dialog`; the title larger. |
| 8 | At cabin price 0 the overnight step no longer says the couple covers it | low | patch | Rikke struck the paying sentence only; `FREE_NOTE` shown at price 0. |
| 9 | PRD FR-19 and the EXPERIENCE.md Consent block row still describe in-place read-more and recipients in the step text | low | patch | Rewritten to the pop-ups and Rikke's text. |
| 10 | The privacy dialog and script load on the CSRF path with no opener | low | patch | Only with the opener. |
| 11 | The hidden «(åpnes i ny fane)» on the no-JS links is untested; a dead-code assertion; a typo | low | patch | Test added, assertion and typo fixed. |
| 12 | `allergitekst.py` unformatted, and its «K» text is not what shipped | low | patch | Formatted; the docstring says Rikke replaced the draft. |
| 13 | The room-sharing sentence from the family user test (2026-12-06) is no longer anywhere on the site | low | reject | Rikke replaced the Hardingasete text herself in part 1 and asked for the «Les mer om hyttene» drop-down to become the practical-info pop-up; one reading. Raised with her in the summary. |
| 14 | No automated test runs `rsvp-info-dialog.js` | medium | defer | No JavaScript test runner; MT-149's script checks it. In `deferred-work.md`. |
| 15 | A double click can open and at once close the pop-up via the backdrop | low | reject | Unlikely on a button; a fix adds timing code. |
| 16 | The couple's form says «Skal du bo …» for a one-person household | low | reject | The couple fills in on the guest's behalf, and the other questions use the guest's voice too. |
| 17 | `programme_prices` computed for every RSVP request | low | patch | Folded into #1. |
| 18 | The script-count assertions are hard to read | low | reject | Correct as written; a refactor of test style. |
| 19 | The spec's review logs are empty and the status is in review | false | reject | The review was running; this log follows. |

## Verification

**Commands:**
- `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- all pass.

**Manual checks:**
- Playwright at 390 × 844, 320 × 568 and 180 × 320 against the local server: each pop-up open and closed, keyboard only, forced colours, JavaScript off. Save the screenshots in `.working/runde-fem-skjema/` for Rikke.
