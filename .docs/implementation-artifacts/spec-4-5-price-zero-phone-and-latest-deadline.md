---
title: 'Story 4.5 follow-up: a free meal or cabin, a phone without digits and the latest deadline'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the P1 deferred-work run (felles instruks, 2026-12-03), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** Now that the couple can edit settings (Story 4.5), four values reach guests in ways nobody checked. A price of 0, which Rikke allowed on 2026-11-21 (DW-14), still makes the programme say «Middagen betales selv: 0 kr.» and steps 3–4 say «hver gjest betaler selv» and «Begge nettene betales» (DW-43). A phone with no digit («ring meg») is saved and then silently disappears from every guest page (DW-22). The latest date a date field accepts, 31 December 9999, makes the deadline rule overflow, so every guest page gives 500 (DW-35). A price above the database's integer range gives 500 on PostgreSQL (4.5 acceptance review P2).

**Approach:** Show free items as covered by the couple; refuse a phone without digits and an out-of-range price in both the settings form and `update_settings`; make the deadline rule treat the latest date as never closing.

**Decisions (Claude, on the delegation; wording follows the existing «… dekker vi» on step 3–4):**
- Programme at price 0: «**Middagen dekker vi.**» / «**Frokosten dekker vi.**» instead of «… betales selv: 0 kr.»
- Step 3 at cabin price 0: the lead ends «Overnattingen dekker vi.» instead of «Begge nettene betales …». The pay note on a step where every price shown is 0: «Dette dekker vi, i tillegg til lunsj og middag på bryllupsdagen.» If any price on the step is above 0, the current note stays (the free item then has no price, as Rikke decided).
- Phone: form error «Skriv et telefonnummer med sifre, eller la feltet stå tomt.»; service `InvalidSettings` «{label} må ha minst ett siffer.» A phone counts as dialable exactly when `wedding.rules.contacts.tel_number` gives a number, so the footer rule and the check are the same rule.
- Price bound: 100 000 kr per price, a whole order of magnitude above any real price, which keeps every household total far inside the payment bound (`MAX_REGISTERED_AMOUNT`). Form error «Prisen kan være høyst 100 000 kr.»
- Deadline: the rule, not the form, handles 31 December 9999 (never closes), so no caller can overflow it.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Free dinner | `price_friday_dinner = 0` | Programme «Middagen dekker vi.»; step 4 option without price | N/A |
| Free cabin | `price_cabin_weekend = 0` | Step 3 lead «… Overnattingen dekker vi.», no price line, free note | N/A |
| Mixed meals | One meal 0, others priced | Step 4 keeps the «hver gjest betaler selv» note | N/A |
| Phone without digit | «ring meg» or «(0)» | Field error, no preview; service refuses | Settings unchanged |
| Price too large | 100 001 | Field error, no preview; service refuses | Settings unchanged |
| Latest deadline | 9999-12-31 saved | Settings, guest pages and status work; answer stays open | No 500 |

</frozen-after-approval>

## Implementation Notes

- **Route:** the light (oneshot) route; no migration. Split from the [stale-preview follow-up](spec-4-5-stale-settings-preview.md) (PR #89), which shares the triage row.
- **Built:** `wedding/rsvp/forms.py::pay_note` and `FREE_NOTE`, and `OvernightForm.lead(price)`; `wedding/rsvp/field_context.py` passes the cabin price and the prices of the meals actually offered on step 4. The programme's three meal rows branch on 0. `wedding/services/settings.py` has `PHONE_FIELDS` and `MAX_PRICE`; `dashboard/forms.py` mirrors both (`max_value`, `clean_contact_*_phone`). `wedding/rules/deadline.py::is_past_deadline` returns False for `date.max`; no other code adds a day to the deadline (searched for `timedelta` on the deadline).
- **Price formatting in errors:** both error texts use the `kroner` filter function, so the bound reads «100 000 kr» with no-break spaces like every other amount; it is the shared formatter already used by `wedding/rsvp/forms.py`.
- **Mixed meals:** a free meal in a step that also has priced meals is shown without a price under the ordinary pay note, as Rikke decided 2026-11-21; the programme says «… dekker vi» for it. Marking the free option on step 4 would be new wording for an unlikely setting, so it is left out.
- **Tests:** the eleven new tests failed against the old code (checked with `git stash`), except the guard that one free meal keeps the pay note.
- **Docs:** PRD FR-32 and FR-64, epics Story 2.3 and 4.5, EXPERIENCE.md microcopy, specs 1.7, 2.3 and 4.5 and DW-14/22/35/43 in deferred-work.md.

## Spec Change Log

- 2026-12-03, after review (Blind Hunter): the frozen decision said step 3's lead ends «Overnattingen dekker vi.». With the free note under it, the step said the couple covers it twice. The lead now stops after the dates and the note carries the message. Avoids a doubled sentence; keep the free note.
- 2026-12-03, after review (Verification Gap): «(0)» has a digit, so «minst ett siffer» / «med sifre» was wrong for it. The texts are now «Skriv et telefonnummer som kan ringes, eller la feltet stå tomt.» and «{label} må være et nummer som kan ringes.»; the rule (`tel_number` gives a number) is unchanged.

## Verification

**Commands:**
- `uv run pytest` -- expected: full suite passes.
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- expected: clean.

## Review Triage Log

Three reviewers ran as separate subagents (Blind Hunter on the diff only, Edge Case Hunter and Verification Gap with the repository). 28 findings, plus the documentation list.

**Blind Hunter (13)**
- Spec unfinished; planning docs and EXPERIENCE.md not updated: patched (this section, notes, PRD, epics, EXPERIENCE.md, DW statuses).
- Step 3 says «dekker vi» twice at cabin 0: medium, patched (Spec Change Log).
- Mixed meals: a free meal is not marked on step 4: low, rejected with reasoning in Implementation Notes.
- `pay_note([])` returns the pay note: false as a defect; step 4 is skipped when no meal is offered (Edge Case Hunter confirmed); a unit test now pins it.
- Service imports `kroner` from a template-tag module: low, rejected; it is a plain function already shared with the RSVP forms, and moving it is a refactor outside this change.
- Two tests spell «100 000 kr» differently: false; `page_text` turns no-break spaces into spaces, the service test checks the raw string.
- Form bounds and a valid phone untested: patched, `test_the_bounds_themselves_reach_the_preview`.
- 9999-12-31 test weak (no 302 check, loose status codes): patched; exact 302/200, the front page's «fram til … 9999 kl. 23:59» and the open form.
- Other deadline arithmetic not guarded: false; nothing else adds a day to the deadline (search noted in Implementation Notes).
- Deadline unit test thin: low; it checks `date.max` and `date.max − 1` on its last day; rejected beyond that.
- Programme «0 kr» assertion too loose: patched (now «betales selv» absent, Sunday case added).
- Intent miscounts the problems: low, rejected (frozen wording, no effect).

**Edge Case Hunter (6)**
- All four prices at 0 still listed as unfilled on Oversikt: low, rejected; all-zero is also the migration placeholder, and the notice is the couple's own reminder (spec-settings-not-filled-in-notice).
- Oversikt's gap check used `strip`, so a stored digitless phone gave no notice: medium, patched; `settings_gaps` now uses `tel_number`, with a test.
- Legacy invalid values block later saves: low, rejected; the field error names the field, no 500.
- «+47» or «0» pass: low, rejected; the couple types their own numbers and sees them in the preview.
- Both phones blank leaves «Ring oss» with no number after the deadline: low, older than this change, rejected; Oversikt lists blank phones as unfilled.
- 9999-12-31 promises «kl. 23:59» but never closes: false in practice; the date cannot be reached.

**Verification Gap (9, plus documentation)**
- Deadline route test loose and status routes not visited: patched (exact codes, front page text, open form); the other status routes share the same `is_past_deadline` call.
- DW-14 Sunday branch never rendered at 0: patched.
- Free dinner label on step 4 not checked: patched in `test_one_free_meal_keeps_the_pay_note`.
- `offered_prices` vs all prices, and `pay_note` branches: unit test patched; a household offered only some meals is rejected as low (the list comprehension is shown by the unit test and the code).
- Phone test only for contact 1, blank phone over HTTP missing: patched (both fields, blank in the bounds test).
- Price bound only for the cabin, no DB check, no 100 000 form case: patched (all four, unchanged row, 100 000 and 0 reach the preview).
- Zero price through the form untested: patched (bounds test).
- `MAX_PRICE` vs payment bound not pinned: low, rejected; plain arithmetic in the comment.
- «(0)» error text wrong for its input: medium, patched (Spec Change Log).
- Documentation list: deferred-work, spec 4.5, spec 2.3, spec 1.7, EXPERIENCE.md, PRD FR-32/FR-64 and epics 2.3/4.5 patched. DESIGN.md «Godt å vite» and the content draft for Story 7.4 describe the priced case only and are left to Story 7.4, which rewrites that text. MT-105 is not re-run; HTTP tests cover the field errors.
