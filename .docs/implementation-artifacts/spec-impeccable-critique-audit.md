---
title: 'Impeccable critique and audit of the guest and admin pages (DW-68)'
type: 'review'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md'
  - '{project-root}/.docs/implementation-artifacts/spec-pretest-polish.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** DW-68 (Epic 2 retrospective S3, V1, P4; open since Epic 1 action 8) asks for Impeccable `critique` and `audit` on the guest pages, the RSVP form and the admin pages before the local usability test. No such pass has been recorded, so design and accessibility defects that the automated tests cannot see are unknown.

**Approach:** A report only. No code changes. Run the app locally with `seed_testdata` as the README says, look at every page at 1280 × 900 and 360 × 740 in Edge, and run Impeccable's `critique` and `audit` against DESIGN.md and EXPERIENCE.md (not against PRODUCT.md/DESIGN.md in the root, which do not exist and are not created: AGENTS.md). Each finding goes into the triage log below with severity and page, and into `deferred-work.md`, routed to the [pretest polish story](spec-pretest-polish.md) or rejected with reasons. Anything that departs from DESIGN.md or is a bold proposal for colours, type or components is Rikke's choice and goes to `.logs/rikke/issues.md` as a question.

</frozen-after-approval>

## Method

- **Pages (28 per width):** `/`, `/personvern/`, `/stil/`, an unknown link; for Mona and Geir (unanswered): the front page, Program, Praktisk, Vår historie, Personvern, the RSVP start; for Arild's household (four people, answered): the front page and every RSVP step (`/svar/`, `dager`, `overnatting`, `maltider`, `allergier`, `fjelltur`, `se-over`); for Sigmund (paid): the receipt (`/svar/sendt/`) and the payment page (`/svar/betal/`). Admin as `testpar`: login, Oversikt, Gjester, Betalinger, Innstillinger, Allergier, Legg til husstand, one household page.
- **Tools:** Playwright (Python, run with `uv run --no-project --with playwright`, so nothing is added to the project) driving Edge (`channel="msedge"`), full-page screenshots at both widths, axe-core 4 (`axe-playwright-python`, tags wcag2a/2aa/21aa/22aa and best-practice) at 1280, 25 Tab presses per page recording the focused element and its outline, a horizontal-overflow check, a sub-24px target scan, and extra runs at 320 × 568, 180 × 600 (200 % zoom on a phone), `html { font-size: 200% }`, 390 px and 500 px tall, and forced colours. Impeccable's own detector (`impeccable detect --json`) ran on the guest URLs and on the template folders.
- **Degraded run, stated as Impeccable requires:** `⚠️ DEGRADED: single-context (orchestrator asked for one report pass without the three reviewers; no sub-agents)`. Assessment A (design review) was written before the detector output was read. The detector's browser overlay was not used: it needs `impeccable live-server`, and live mode is not set up (AGENTS.md). Admin pages need a login, so the detector's URL scan could not reach them; they got the axe, focus and screenshot checks only. The critique snapshot in `.impeccable/critique/` was not written: this spec is the record.
- **Self-check (instead of three reviewers):** every routed finding was confirmed in code or in a second browser run (file and line in the log). Two first-look findings turned out false and are rejected below.

## Critique (Assessment A)

**Design specificity:** authored, not interchangeable. The cream paper sheets with the soft edge, the wax seal, Rikke's watercolours, the lace frames and EB Garamond on the green make the guest pages unmistakably this wedding. The admin keeps the palette and type with flat panels, which suits an Operate surface.

| # | Heuristic | Guest | Admin | Key issue |
|---|---|---|---|---|
| 1 | Visibility of system status | 4 | 3 | Guest: step counter, «Sist endret», «Svaret er sendt». Admin: focus ring lost inside the date field (I-06) |
| 2 | Match with the real world | 4 | 4 | Plain Norwegian, «Kommer / Kommer ikke», «Skal ha penger tilbake» |
| 3 | User control and freedom | 3 | 3 | «Tilbake», «Endre» per part, «Bytt»; tier-2 dialogs still full-page (already in deferred work) |
| 4 | Consistency and standards | 3 | 3 | The payment report form is the one form built from Django defaults (I-01 to I-03); admin nav and wide pages do not line up (I-09) |
| 5 | Error prevention | 3 | 3 | Confirmation pages, exclusive «Ingen allergier»; the amount field opens a letter keyboard (I-04) |
| 6 | Recognition rather than recall | 4 | 3 | The check page repeats every answer; admin counts are links to the people |
| 7 | Flexibility and efficiency | n/a | 3 | Guest: a one-time task. Admin: search, «Vis alle», no shortcuts needed |
| 8 | Aesthetic and minimalist design | 3 | 3 | The allergy step is very long for a four-person household (I-13); the PC search button is 1100px wide (I-14) |
| 9 | Error recovery | 3 | 3 | Inline «Feil: …» lines (seen in `/stil/`); not exercised beyond that |
| 10 | Help and documentation | 3 | n/a | Contact numbers in every footer, the privacy page inside the form |
| | **Total** | **30/36** | **28/36** | Good |

**Cognitive load:** low on most steps (one question per step, ≤ 4 choices). The allergy step fails «minimal choices»: per person 8 checkboxes, a note, two consent radios and a confirmation, repeated for each person (4,100 px tall at 360 px for three people).

**Emotional journey:** the peak is the front page; the end is the receipt with «Tusen takk …» and the paid line. The valley is the payment report page, which drops out of the design (native controls, colons), at the moment money is involved.

**What works:** the front page fits the first screen with the seal, names, date and deadline; every form step keeps the respondent line and the step count; the admin overview turns every count into a link to the people behind it.

**Persona red flags:** *A guest using a screen reader* hears «Vipps, radio» and «Bank, radio» on the payment page without the question «Hvordan betalte du?» (I-01). *An older guest at 200 % zoom on a phone* sees «betalingsopplysningene» run outside its button (I-05). *Rikke on the PC, keyboard only* loses the focus ring in the deadline field after the first Tab (I-06).

## Audit (Assessment B)

| # | Dimension | Score | Key finding |
|---|---|---|---|
| 1 | Accessibility | 3 | axe: 0 violations on 28 pages; payment radio group without a group name (I-01) |
| 2 | Performance | 3 | Images lazy-loaded and sized; no JS framework; not profiled further |
| 3 | Theming | 3 | All colours are tokens (`static/css/site.css` `:root`); the payment form's native radios ignore them (I-02) |
| 4 | Responsive design | 3 | No overflow at 360, 320 or 200 % text; 4px overflow on the payment page at 180 px (I-05) |
| 5 | Implementation integrity | 3 | Coherent system; one page built from framework defaults |
| | **Total** | **15/20** | Good |

**Detector:** `straggler` 19 times (a single word alone on the last line) on `/`, Program, Praktisk, Personvern, the allergy step, the check page and the receipt (I-11); `wide-tracking` once on `.hero__place` (rejected, I-15); 0 findings in the template scan (it cannot resolve `{% static %}` links, so it is weak there). **axe:** 0 violations; `color-contrast` «incomplete» on every page because text sits on the paper texture; DESIGN.md's contrast method (3 × 3 px averaging) covers that, and the token pairs measure 5.5:1 (ink-muted on panel) to 9.35:1 (ink on panel), cream on page green 4.95:1. **Focus:** every link, button and field showed the 3px ring in the right colour for its surface (cream on green, dark green on cream), except I-06.

## Triage log

Severity is Impeccable's: P0 blocks the task, P1 is a WCAG AA failure or major difficulty, P2 has a workaround, P3 is polish.

| # | Sev | Page | Finding | Evidence (self-check) | Verdict |
|---|---|---|---|---|---|
| I-01 | P1 | Guest payment page `/svar/betal/` | The radio group «Hvordan betalte du?» is a bare `<label>` with no `for`, not a `fieldset`/`legend`, so the question is not the group's name (WCAG 1.3.1; EXPERIENCE.md › Choice control: «Every group is a `fieldset` with the question as `legend`») | `wedding/rsvp/templates/rsvp/pay.html` renders `{{ field.label_tag }}` for every field; served HTML has `<label>Hvordan betalte du?</label>` | routed: pretest polish (DW-89) |
| I-02 | P2 | Guest payment page | The two radios are native 13 × 13 px with the browser's blue, not DESIGN.md's choice control (26px, ink border, green-dark mark, ≥ 44px row); the rest of the form uses it | `static/css/site.css:1410-1428` styles only `input[type="text"]` in `.payment-report-form`; size measured in Edge | routed: pretest polish (DW-90) |
| I-03 | P2 | Guest payment page | Labels get Django's colon: «Beløp du har betalt:», «Hvem betalte? (valgfritt):» (doubled punctuation), while every other form has none | served HTML; `wedding/rsvp/payment_forms.py` sets no `label_suffix` | routed: pretest polish (DW-91) |
| I-04 | P2 | Guest payment page | The amount field has no `inputmode="numeric"`, so a phone opens the letter keyboard; the couple's amount field has it | `dashboard/forms.py:129` has it; `wedding/rsvp/payment_forms.py` does not | routed: pretest polish (DW-92) |
| I-05 | P2 | Guest payment page | At 180 CSS px (200 % zoom on a phone, NFR-5) «Oppdater betalingsopplysningene» runs outside the button and the page scrolls 4px sideways | screenshot and `scrollWidth − clientWidth = 4` at 180 × 600; 0 on the five other guest pages tried | routed: pretest polish (DW-93) |
| I-06 | P2 | Admin Innstillinger | In Edge, Tab inside «Svarfrist» (`type="date"`) moves between day/month/year; after the first move `:focus-visible` is false and the ring disappears (WCAG 2.4.7) | `site.css:344` draws the ring only on `:focus-visible`; Playwright: `[date, focus-visible true, solid]` then `[rsvp_deadline, focus-visible false, none]` | routed: pretest polish (DW-94) |
| I-07 | P3 | Guest payment page | «Du kan nå trygt lukke invitasjonen.» stands under the payment report form, also before the guest has reported anything | `pay.html` prints it unconditionally | routed: pretest polish (DW-95); any new wording is read with Rikke |
| I-08 | P3 | Receipt `/svar/sendt/` | «Trekk samtykket for …» buttons sit straight under the payment lines without a heading or gap, between payment and «Du kan nå trygt lukke …» | screenshot at 360 | routed: pretest polish (DW-96); a heading is copy, read with Rikke |
| I-09 | P3 | Admin Gjester, Betalinger (≥ 60em) | The pages widen to 72rem (Story 8.5) but the nav bar stays in the 480px column, so nav and page title start at different x | screenshots at 1280 | routed: pretest polish (DW-97) |
| I-10 | P3 | Admin household page | «Lag ny lenke til …» sits flush under «Kopier lenke» with no gap | screenshot at 360 | routed: pretest polish (DW-98) |
| I-11 | P3 | `/`, Program, Praktisk, Personvern, allergy step, check page, receipt | 19 one-word last lines («badetøy.», «fotograf.», «nettleseren.») | Impeccable detector; only `site.css:996` uses `text-wrap` | routed: pretest polish (DW-99): `text-wrap: pretty` on body text does not change type, colour or spacing |
| I-12 | P3 | `/stil/` | The style sample shows colours, type, buttons, paper and notices, but not the text field, choice control, status tag, admin panel or dialog, so those cannot be checked there | screenshot | routed: pretest polish (DW-100) |
| I-13 | P3 | Allergy step | A household of four gives 4 × (8 checkboxes + note + consent + confirmation); hiding the categories while «Ingen allergier eller matbehov» is ticked would shorten it | screenshot 4,100px at 360 for three people | **Rikke's choice** (changes EXPERIENCE.md's allergy step): question in issues.md (DW-101) |
| I-14 | P3 | Admin Gjester (PC) | The primary «Søk» button fills the 72rem panel (about 1100px) | screenshot at 1280 | **Rikke's choice** (button component on PC): question in issues.md (DW-102) |
| I-15 | — | Front page | Detector: `letter-spacing: 0.08em` on body text (`.hero__place`) | DESIGN.md line 509 pins small capitals with this spacing for the hero date and place | rejected: the brief wins (DW-103) |
| I-16 | — | Praktisk | «Området rundt» showed an empty lace frame in the full-page screenshot | `loading="lazy"`; a second run scrolled to `#omradet`: `sted-omradet.jpg` loaded, `naturalWidth` 440 | rejected: screenshot artefact (DW-104) |
| I-17 | — | Admin Oversikt | «Senger totalt 8» is a link 9 × 44 px, under 24px wide | WCAG 2.5.8 spacing exception: no other target within 24px; height 44 | rejected (DW-105) |
| I-18 | — | Admin Gjester | «Registrer betaling» shows for households that have not answered or are not coming | money can arrive before an answer and refunds need it; Story 5.2 scope | rejected (DW-106) |

**Already owned, no new entry:** forced colours (Playwright's emulation in Edge did not repaint the page, so nothing was seen; [DW-27](deferred-work.md#dw-27) keeps the real check); the px width breakpoints at `site.css:1793, 1816, 1822` ([DW-29](deferred-work.md#dw-29)); household-row link targets ([DW-81](deferred-work.md#dw-81)); the `[tid]`, `[adresse]` and similar placeholders on Program and Praktisk ([Story 7.4](spec-7-4-programme-and-practical-information.md)); the tier-2 dialogs (5.2 and 8.1 entries).

**DW-68's other parts:** *narrow width:* no horizontal scroll at 360, 320 or with 200 % root text on any page tried; at 180 px only I-05. *`min-height: 400px` (`site.css:638`):* kept. It is a height condition from EXPERIENCE.md › Accessibility Floor («only when the viewport is ≥ 400px tall»), not a width breakpoint, so the em rule does not apply; checked: the nav bar is `relative` at 390px tall and `sticky` at 500px. *Raw px to tokens:* [DW-34](deferred-work.md#dw-34) owns it.

## Questions for Rikke (in `.logs/rikke/issues.md`)

1. **Allergy step (I-13):** hide «Eller kryss av for det som gjelder» and the categories for a person while «Ingen allergier eller matbehov» is ticked? Shorter for big households, but it changes the step's behaviour in EXPERIENCE.md.
2. **Search button on PC (I-14):** keep «Søk» full width at ≥ 60em, or put it beside the field at its natural width?
