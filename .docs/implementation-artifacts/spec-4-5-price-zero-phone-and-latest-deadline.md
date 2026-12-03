---
title: 'Story 4.5 follow-up: a free meal or cabin, a phone without digits and the latest deadline'
type: 'bugfix'
created: '2026-12-03'
status: 'in-progress'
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

## Verification

**Commands:**
- `uv run pytest` -- expected: full suite passes.
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- expected: clean.
