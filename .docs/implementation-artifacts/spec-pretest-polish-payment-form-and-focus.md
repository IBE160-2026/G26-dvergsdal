---
title: 'Pretest polish, part 1: the guest payment form, the date-field focus ring and the small layout findings'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-pretest-polish.md'
  - '{project-root}/.docs/implementation-artifacts/spec-impeccable-critique-audit.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The Impeccable critique and audit (DW-68, PR #98) routed DW-89 to DW-100 to the [pretest polish story](spec-pretest-polish.md). The guest payment page `/svar/betal/` is the one form that does not follow DESIGN.md: the question «Hvordan betalte du?» is a bare `<label>` instead of a fieldset legend (WCAG 1.3.1, DW-89), the radios are native 13px controls instead of the choice control (DW-90), labels end in Django's colon (DW-91), the amount field opens the letter keyboard (DW-92), and at 180 CSS px the button text runs out of the button (DW-93). In admin, the focus ring disappears inside the «Svarfrist» date field after the first Tab (WCAG 2.4.7, DW-94). Six P3 findings remain: the closing line on the payment page before any report (DW-95), the withdrawal buttons flush under the receipt's payment lines (DW-96), the admin nav narrower than the wide Gjester/Betalinger pages (DW-97), the rotate-link line flush under «Kopier lenke» (DW-98), one-word last lines (DW-99) and components missing from `/stil/` (DW-100).

**Approach:** Render the payment form by hand with the existing components: `.text-field` for the amount and the payer name (label above, error line between label and field, `aria-describedby`/`aria-invalid`), and a borderless `fieldset.form-group` with the question as `legend` and `.choice` rows for «Vipps» and «Bank», as steps 1–6 do. Fix the rest in CSS and templates. No guest or admin wording changes; DW-101 and DW-102 stay with Rikke.

**Decisions (Claude, on the delegation; DESIGN.md wins):**
- Error lines follow DESIGN.md › Text field and Choice control: icon + «Feil: …» in the error colour, the same markup as the allergy note. The error texts themselves are unchanged.
- `PaymentReportForm` gets `label_suffix=""` and `inputmode="numeric"` on `amount`, so the form object itself is right even where it is rendered elsewhere; the template reads labels and values from the form.
- DW-93: `.button` gets `overflow-wrap: anywhere` and `hyphens: auto` (the page is `lang="nb"`), so a long word breaks inside every button instead of only this one. No wording change.
- DW-94: the focus ring is also drawn on `:focus` for text-entry controls (`input` other than radio/checkbox, `select`, `textarea`). Browsers already show `:focus-visible` on every focused text field, so the only visible change is that the ring stays inside a date field. DESIGN.md › Focus ring gets a dated note.
- DW-95: the closing line «Du kan nå trygt lukke invitasjonen.» shows on the payment page only when a report exists (then nothing is left undone); before a report it is left out. No new wording.
- DW-96: the withdrawal buttons on the receipt get their own spaced group (`space-4` above, `space-3` between), no heading, since a heading is new guest copy for Rikke. The privacy page keeps its own heading.
- DW-97: at ≥ 60em the nav's inner column follows `.admin-main--wide-list` (72rem) with `:has()`; older browsers keep today's 480px nav.
- DW-98: `space-2` above the rotate-link line.
- DW-99: `text-wrap: pretty` on `p`, `li`, `dd` and `dt`; headings keep `balance`.
- DW-100: `/stil/` gets a «Skjema» section (text field, text field with error, choice control as radio and checkbox) and an «Administrasjon» section (admin panel with both status tags and a static sample of the confirmation dialog).

</frozen-after-approval>

## Implementation Notes

Commits on `fix/polish-design-1`: spec `bf5f91e`, code and tests `020d1e2`, DESIGN.md `9af071d`, then review fixes and documents.

- **Files:** `wedding/rsvp/payment_forms.py` (`label_suffix=""`, widget classes, `inputmode`), `wedding/rsvp/templates/rsvp/pay.html` and the new `includes/payment-text-field.html`, `static/css/site.css` (the old `.payment-report-form` rules removed), `wedding/rsvp/templates/rsvp/sent.html`, `dashboard/templates/dashboard/household.html`, `guests/templates/guests/style_sample.html`, `static/css/style-sample.css`, DESIGN.md (Focus ring note, Typography note), `docs/manual-test-plan.md` (MT-128).
- **DW-94 departs from the frozen decision.** `:focus` did not work: in Edge, once Tab moves into the day/month/year parts, the date input matches neither `:focus-visible` nor `:focus`, only `:focus-within` (Playwright: `[focus, focus-visible, focus-within]` = `[False, False, True]`). After review the selector was also narrowed from every text-entry control to date and time inputs, because `select:focus-within` would ring on a mouse click (Blind Hunter, Edge Case Hunter). Result in Edge: `outline-style` `solid` on both stops inside «Svarfrist» (was `solid`, `none`).
- **DW-93:** `hyphens: auto` is inherited from `body`, so only `overflow-wrap: anywhere` was added. `body`'s `break-word` did not help, because it does not lower a flex item's minimum width. Edge at 180 × 600: `scrollWidth − clientWidth` 4 → 0.
- **Found on the way (DW-96):** `.form-sheet p { margin: 0 }` overrode `.receipt-close` and `.receipt-back`, so the closing line sat flush under the buttons on the receipt and the payment page. Both rules now name `.form-sheet`, so their intended `space-4`/`space-3` applies.
- **DW-97** also widens `.admin-readonly` (the helper's read-only line), which sits between the nav and the page. Consequence, accepted: on PC the nav's left edge moves between a wide list and a narrow page, as `main` already did.
- **DW-100:** the two dialogs are shown open and `position: relative` in the page flow. `static` let the paper sheet's `::before` edge escape to the top of the page; seen in the first screenshot.
- **Tests that failed on the old code:** the three payment page tests, the focus-ring test and the four CSS/`/stil/` tests (8 failed with the code changes stashed). Edge screenshots at 1280 × 900, 360 × 740 and 180 × 600 were looked at before and after; they are not committed.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 13), Edge Case Hunter (E, 6 findings, the rest checked clean), Verification Gap (V, 12).

| # | Finding | Verdict | Route |
|---|---|---|---|
| B1, E3 | The `:focus-within` ring on every non-radio input and `select` rings a mouse-clicked select, so «nothing else changes» is false | medium | patch: narrowed to date and time inputs; CSS comment, DESIGN.md note and test follow |
| E1 | After a failed correction the page shows «Feil: …» and «Du kan nå trygt lukke invitasjonen.» together | medium | patch: `payment_report and not form.errors`; the DW-95 test posts `abc` and checks |
| E6 | The admin dialog sample on `/stil/` lacks `admin-panel`, so its focus ring is cream on cream and it does not look like the real one | medium | patch: `admin-panel settings-confirm`, as the scripts build it |
| B2, B3, V (manual plan) | No manual row records the Edge run (DW-94 Tab, 180 px with a report, nav, `/stil/`) | low | patch: MT-128 with the measurements |
| B4 | `text-wrap: pretty` and the button's `overflow-wrap` are not in DESIGN.md | low | patch: dated note under Typography |
| B5, V (DW status) | DW-89 to DW-100 not updated | false | updated in the documents commit; DW-94 and DW-91 wording corrected after V |
| V (pretest spec) | The pretest polish spec had a duplicated section after my edit | low | patch: the original lines are ticked, the duplicate removed |
| V, DW-91 | `label_suffix` is untested because the template writes labels by hand | low | patch: `test_payment_form_labels_have_no_colon` checks `label_tag()` |
| V, DW-98 | Only the markup is tested, not the spacing rule | low | patch: the test also checks the CSS rule |
| B11 | The receipt test matched raw CSS text | low | patch: uses `_declarations` |
| B8 | The `/stil/` error sample showed an empty field and no hint | low | patch: a 200+ character note and the hint |
| V (spec) | `:focus` → `:focus-within`, inherited `hyphens`, the receipt spacing fix and `.admin-readonly` not recorded in the spec | low | patch: Implementation Notes |
| B6 | One commit covers twelve findings | low | reject: one coherent change (the payment form, one CSS file, its tests); the spec, review fixes and documents are separate commits |
| B7, V | `pay-list__after` is an odd BEM name | low | reject: the links list is a `dl.pay-list`, so it is an element of that block; renaming adds churn |
| B9 | 22px `form-group` vs 24px `text-field` spacing | false | both are the existing components used on every step (DESIGN.md › Form step) |
| B10 | No `autocomplete` on the payer, no hint for whole kroner; iOS `numeric` has no space key | low | reject: the payer may be someone else; the parser accepts `1450`, and the couple's field already uses `numeric`; the error line explains the format |
| B12, B13 | The withdrawal group's empty state and the no-report spacing are untested | low | reject: «Ingen allergiopplysninger lagret.» had the same margin before; `space-3` under the button is the existing `.receipt-back` rule |
| E2 | The method fieldset has no red border on error | false | DESIGN.md › Choice control: «no border on the group», one error line under the legend |
| E4 | The nav's left edge moves between wide and narrow admin pages on PC | low | reject: it follows `main`, which is the point of DW-97; recorded under Implementation Notes |
| E5 | The sample dialogs keep the height cap and do nothing | low | reject: a local style page; the look is what is checked |
| V (MT-2, MT-11, MT-54) | `/stil/` has more buttons than MT-2 says; `text-wrap` may change hero lines (MT-11); MT-54 ran without a report | low | MT-128 covers 180 px with a report; MT-11 is re-measured in the next pretest polish PR (DW-26); MT-2 needs a contrast theme on Rikke's machine with DW-27 |

## Verification

- `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run djlint --check .` (or as CI runs it) and `uv run manage.py makemigrations --check` all clean.
- Edge (Playwright, `channel="msedge"`) at 1280 × 900, 360 × 740 and 180 × 600: payment page (normal and with an error), receipt, `/stil/`, admin Gjester, Betalinger and a household page; Tab through «Svarfrist» and read `outlineStyle` on every stop. Before and after screenshots in the session log folder are not committed (they are build output); the measurements are recorded here.
