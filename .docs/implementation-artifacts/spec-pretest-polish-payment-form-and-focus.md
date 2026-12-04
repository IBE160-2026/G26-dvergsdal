---
title: 'Pretest polish, part 1: the guest payment form, the date-field focus ring and the small layout findings'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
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

## Review Triage Log

## Verification

- `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run djlint --check .` (or as CI runs it) and `uv run manage.py makemigrations --check` all clean.
- Edge (Playwright, `channel="msedge"`) at 1280 × 900, 360 × 740 and 180 × 600: payment page (normal and with an error), receipt, `/stil/`, admin Gjester, Betalinger and a household page; Tab through «Svarfrist» and read `outlineStyle` on every stop. Before and after screenshots in the session log folder are not committed (they are build output); the measurements are recorded here.
