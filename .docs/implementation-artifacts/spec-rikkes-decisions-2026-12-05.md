---
title: "Rikke's decisions 2026-12-05: withdrawal wording, allergy categories, search button, place line"
type: 'feature'
created: '2026-12-05'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Four open questions from the 2026-12-04 Impeccable critique, the 7.2 follow-up review and MT-11 waited for Rikke. On 2026-12-05 she answered them (session log `oversikt-over-apne-punkter`), so the guest form, the withdrawal dialog, the admin search and the hero on small phones can now follow her choices.

**Approach:** Four small changes, with the design documents updated first:

1. **Withdrawal dialog wording** (deferred-work.md, the unnumbered 7.2 follow-up entry about «Kjøkkenet får ikke vite om dem»). Rikke chose variant A in her own words: the consequence line becomes «Allergiopplysningene til <navn> slettes. Dersom kjøkkenet allerede har fått dem, ber vi kjøkkenet slette dem også.» This matches the privacy page. Buttons and the result notice are unchanged.
2. **DW-101: yes.** On step 5, while a person's «Ingen allergier eller matbehov» is ticked, that person's «Eller kryss av for det som gjelder:» line and category checkboxes are hidden. Unticking it shows them again. This is a JavaScript enhancement only: without JS everything stays visible and the server's conflict error still applies. The note, consent and confirmation stay visible. If the page loads with a conflict («Ingen» together with a category), nothing is hidden, so the guest can fix it.
3. **DW-102: Rikke left the choice to Claude.** On admin Gjester at ≥ 60em, the «Søk» button sits beside the search field at its natural width, aligned to the field's bottom edge. Below 60em it stays full width under the field.
4. **MT-11 at 320 × 568: Rikke left the choice to Claude.** Below 22.5em the place line «Hardingasete · Hardanger» gets tighter letter spacing (0.05em instead of 0.08em), so it stays on one line and the hero ends above the fold. The type size, the small capitals and the 0.08em at 360px and wider are unchanged. DESIGN.md records it as approved by delegation.

</frozen-after-approval>

## Implementation Notes

- Planned files:
  - Wording: `wedding/rsvp/templates/rsvp/includes/withdrawal-confirm.html`, `tests/test_consent_withdrawal.py` and EXPERIENCE.md › Consent & Privacy.
  - Allergy step: `wedding/rsvp/templates/rsvp/includes/allergy_fields.html` (wrap the or-line and the boxes in `[data-allergy-categories]`), `static/js/rsvp-allergies.js`, `tests/test_rsvp_allergies.py` and EXPERIENCE.md (allergy step).
  - Search: `dashboard/templates/dashboard/guest_search.html` and `static/css/site.css`.
  - Place line: `static/css/site.css` (the existing `@media (max-width: 22.49em)` block) and DESIGN.md › Narrow widths.
  - Bookkeeping: `docs/manual-test-plan.md` (MT-11 re-run and a new row for the allergy reveal) and `deferred-work.md` statuses.
- No migration and no server-side rule changes.
