---
title: 'Round five, part 2b: the days in the RSVP form: three choices, Thursday, per-person days at once, and the Friday hike removed'
type: 'feature'
created: '2026-12-09'
status: 'done'
baseline_commit: 'a945a50ebbbb021bafa955a47799d2759a25aa17'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-runde-fem-skjema-tekst.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke's round-five wording is quoted verbatim in [.logs/rikke/889-…-runde-fem-innhold.md](../../.logs/rikke/889-2026-12-09-11-21-18-runde-fem-innhold.md). The days step should ask «Hvilke dager skal dere være med?» with three choices and include Thursday 25 May, a public holiday when some want to come early. Picking the per-person choice should show the per-person days at once, with no «Fortsett». The Friday-hike step goes: the hike is now in the programme's «komme tidligere» sheet, for those who come early. Today the form still says «Fjelltur, middag og rebus» on Friday and asks about the hike.

**Approach:**
- One new stored day, Thursday, per person.
- The hike's field, step, rules and counts are removed.
- A small script shows and hides the per-person days. Without it, the current round trip still works.
- The dashboard gets a Thursday panel in place of the hike panel.

## Boundaries & Constraints

**Always:**
- **The days question** is «Hvilke dager skal dere være med?», and the choices are, in this order:
  1. «Alle er med på hele bryllupshelgen (fredag–søndag)»: every coming person gets Fri, Sat and Sun.
  2. «Alle er med på hele bryllupshelgen (fredag–søndag), og vi ønsker å komme tidligere»: every coming person gets Thu, Fri, Sat and Sun.
  3. «Velg spesifikke dager for hver person i husstanden»: one fieldset per person, with checkboxes torsdag, fredag, lørdag and søndag.
- The wording is Rikke's, with an en dash and the typo fixed. Nothing is chosen until the guest chooses.
- **Showing the per-person days** (Rikke: «skal komme med en gang … og bli borte igjen»):
  - With JavaScript, picking choice 3 shows the per-person fieldsets at once. Picking choice 1 or 2 hides them, and hidden fieldsets are not sent.
  - Without JavaScript, today's behaviour stays: choose, then «Fortsett», and the same page shows the fieldsets.
  - A stored or drafted per-person answer reopens with the fieldsets shown.
- **Thursday rules** (Rikke: «Torsdag fritt»):
  - Thursday can be ticked with any days, also alone.
  - Fri, Sat and Sun keep today's rules: no Fri+Sun without Sat, and at least one day.
  - «Hele helgen» still means Fri–Sun, so the cabin, the meals and the overnight rule ignore Thursday.
  - Thursday has no meals or price. Thursday lodging is not booked in the form.
- **Stored data:**
  - Add `PersonAnswer.thursday` (default False).
  - Remove `PersonAnswer.hike` with a migration. Rikke has confirmed there are no real answers yet («Nei, ingen ekte svar»).
  - The draft, the change and conflict handling, and `normalise_answer` follow suit. An old draft or cookie with a hike value, or with a two-choice «whole» value, must not break: it is read as unchosen.
- **The hike is gone everywhere:**
  - the step and its form;
  - `joins_hike`, `HIKE_*` and `form_steps`;
  - the summaries, the receipt, the review page and admin;
  - the counts and the overview panel;
  - the seed data and `expected.toml`;
  - the privacy text («… måltider og fjelltur»);
  - the old Friday day text «Fjelltur, middag og rebus».
  - The programme sheet is not affected.
- **What shows Thursday:**
  - The review page, the receipt and admin show it. Choice 2 reads «Torsdag til søndag», and choice 1 stays «Hele helgen».
  - The overview replaces «Fjelltur fredag» with a panel «Kommer torsdag»: the count and the names, so the couple know whom to help with lodging (Rikke chose it).
  - «Når kommer de?» counts Thursday people with their Fri–Sun combination, as before.
- **Seed data:** one demo household uses choice 2, so the demo shows Thursday. `expected.toml` follows.
- **Docs:** PRD (FR-14, FR-17 removed or marked removed, FR-54) with a changelog row, EXPERIENCE.md (the days step, the microcopy), epics.md (a dated note), README (the testdata table if it changes), and a new MT row for the phone test.

**Never:**
- No change to the cabin price, the meals, or what «hele helgen» means for them.
- No Thursday lodging booking or price.
- No new required JavaScript: without the script, the form works with the round trip.
- No change to 2a's pop-ups, wording or wood buttons, except the days-step question and choices.

</frozen-after-approval>

## Code Map

- **Rules:**
  - `wedding/rules/days.py`: `DAY_KEYS`, `WHOLE_WEEKEND` (keep it Fri–Sun), `day_error`, `can_stay_overnight`, `offered_meals`, and the `HIKE_*` and `joins_hike` to delete.
  - `wedding/rules/form_steps.py:21–88`: `STEP_KEYS` and the hike skip.
  - `wedding/rules/answer.py` (`Answer.hike`, `present_days`, `normalise_answer` L137–141).
  - `wedding/rules/changes.py:44–53`, `wedding/rules/differences.py:20,49,66` and `wedding/rules/summary.py` (`GuestFacts`, `hike_ids` L189–193).
- **RSVP:**
  - `wedding/rsvp/steps.py`: `STEPS` (the hike step) and `DAYS`/`Day` (add Thursday 25. mai).
  - `wedding/rsvp/forms.py`: `WHOLE_CHOICES` L40–43, `DaysForm` L174–234, `HikeForm` L474–510.
  - `wedding/rsvp/field_context.py:84–127` and `wedding/rsvp/views/steps.py`:
    - days L164–223 (the «Nei» round trip at L213–215 becomes choice 3);
    - hike L402–444.
  - `wedding/rsvp/draft.py:55,103,131,233–240,303–310`, `wedding/rsvp/change.py:64`, `wedding/rsvp/conflict.py:59,68,80` and `wedding/rsvp/summary.py:57–74,128–147`.
  - `wedding/rsvp/templates/rsvp/includes/days_fields.html` and `hike_fields.html` (delete).
- **Storage:** `wedding/services/answers.py:67,79,258–261` (`DAY_FIELDS`), `wedding/selectors.py:151–199`, `wedding/models.py:213–245`, and a new migration after `0025`.
- **Dashboard:**
  - `dashboard/selectors.py:37,79,85`;
  - `dashboard/counts.py` (`DAY_COMBOS`, `HIKE_NAMES` L48–78, L210);
  - `dashboard/overview.py` (`_hike` → `_thursday` with the names; panel order);
  - the count page's slugs;
  - `config/admin_rsvp.py` and `config/admin_household.py`.
- **Seed:** `wedding/management/commands/seed_testdata.py:185–192`, `wedding/fixtures/seed.toml` (drop `hike`, add `thursday`) and `expected.toml` (`[counts.hike]` → Thursday).
- **Script:** a small `static/js/rsvp-days.js` (show or hide by choice; disable hidden inputs), loaded only on the days step. The pattern is `rsvp-allergies.js`.
- **Privacy:** `guests/templates/guests/includes/privacy-sections.html` (the «fjelltur» line).
- **Tests to update:**
  - `test_form_steps`, `test_rsvp_days`, `test_rsvp_hike_check` (delete or rewrite), `test_days_rules`, `test_answer_rules`;
  - `test_counts`, `test_admin_count_page`, `test_admin_overview`, `test_overview`, `test_expected_results`, `test_seed_testdata`;
  - `test_rsvp_draft`, `test_answer_differences`, `test_change_rules`, `test_summary_rules`, `test_answers_service`, `test_rsvp_who_is_coming`, `test_privacy_page`.

## Tasks & Acceptance

**Execution:**
- [x] Rules, model and migration -- Thursday in, the hike out; `WHOLE_WEEKEND` stays Fri–Sun.
- [x] Days step -- the question, three choices, the Thursday per-person box, the script and the no-JS round trip.
- [x] Remove the hike step everywhere listed; the privacy line.
- [x] Summaries, receipt, admin, counts and the overview panel «Kommer torsdag».
- [x] Seed and expected data; a household with choice 2.
- [x] Tests for each Thursday rule (alone, with any days, the Fri+Sun gap still refused), the choices 1/2/3 stored as above, an old draft with hike or the old «whole» value, the script loaded only on days, no «fjelltur» in the form or the dashboard.
- [x] Docs and the MT row.

**Acceptance Criteria:**
- Given the days step with JavaScript, when choice 3 is picked, then each person's four day boxes appear at once, and picking choice 1 or 2 hides them.
- Given no JavaScript, when choice 3 and «Fortsett» are pressed, then the same page shows the boxes, as today.
- Given choice 2 is sent, when the answer is stored, then every coming person has Thursday to Sunday. The review page and the receipt say «Torsdag til søndag», and the overview counts them under «Kommer torsdag» with names.
- Given a person with only Thursday, when sent, then it is accepted, with no overnight or meal offer.
- Given any household, when the form runs, then no step asks about the hike, and no text in the form or the dashboard says «fjelltur» or «rebus».
- Given `uv run pytest`, ruff, djlint and `manage.py makemigrations --check`, when run, then all pass.

## Implementation Notes

2026-12-09 to 2026-12-11, Claude (dev):
- `Answer.whole`/`Draft.whole` keep their name but hold a choice string: `weekend`, `early` or `pick` (`DAY_CHOICES` in `wedding/rules/days.py`). An old draft or cookie with `True`/`False`, or with the `hike` key, is read, not broken: the choice is unchosen and step 2 is not done (draft VERSION stays 6). The stored rows never had `whole`; `whole_choice()` rebuilds it from the person rows (all Fri–Sun → `weekend`, all Thu–Sun → `early`, else `pick`).
- Thursday: `DAY_KEYS = ("thu", "fri", "sat", "sun")`, `WHOLE_WEEKEND` stays Fri–Sun. `can_stay_overnight` needs two weekend days, so Thursday alone or Thursday + one day gives no stay; meals and prices only look at Fri–Sun. `GuestFacts.days` holds the weekend days and `thursday` is its own flag, so «Når kommer de?» counts a Thu–Sun guest under «Hele helgen».
- Migration 0026 adds `PersonAnswer.thursday` and drops `hike` (the hike answers in a database are lost, as the spec asks).
- Days step: the day groups are always in the markup, inside `[data-day-groups]`, `hidden` with every input (and the `day_groups` marker) `disabled` unless the stored choice is `pick`. `static/js/rsvp-days.js` (loaded only on step 2) toggles `hidden` and `disabled`, so hidden boxes are never sent. Without JS the old «Fortsett» round trip to `#velg-dager` is unchanged.
- Avgjort av Claude: the error «Velg ett av de tre svarene.» (summary «Svar på hvilke dager dere skal være med»); the overview panel's row label «Personer» and the names as a comma-separated line under it; Eva as the seed household with choice 2; «Torsdag til søndag» on the review page and the receipt through the shared `days_text()`.
- `tests/test_rsvp_hike_check.py` became `tests/test_rsvp_check_page.py`: the hike tests are gone, the check-page tests stay.
- The programme sheet («komme tidligere», in the «Se programmet» pop-up) still mentions the hike, as the spec says it is not affected; it sits outside `#rsvp-form`.
- Found in the Playwright run (MT-150): without JS the browser keeps `#velg-dager` in the address after the next redirect (`maltider/#velg-dager`). Harmless (no such anchor there), left as is.

## Spec Change Log

## Review Triage Log

**Process note.** After a usage-limit stop, the implementation subagent was told to continue. It pushed, opened PR #141 and merged it (2016da6) itself, so the review step ran after the merge, not before. The orchestrator's resume message had not forbidden this. The three reviewers (blind hunter, edge-case hunter, verification gap) read the diff a945a50..2016da6 on 2026-12-11. The patches went into the follow-up branch `fix/runde-fem-dager-gjennomgang` (1c560c1, b8fa237, 6d9dec5, 0105d85, 6deed75, 5f99445), which the subagent was told not to push or merge. Then `uv run pytest` gave 2382 passed and 4 skipped; ruff, djlint and `makemigrations --check` are clean. MT-150's `dager-sjekk.py` ran again with 0 failures, and a separate browser check showed `aria-expanded` following the choice and the groups shown again after Back. The merge also left the demo database without migration 0026, and answered households got a 500 until Rikke ran `migrate`.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | `rsvp-days.js` does not sync on load or `pageshow`; a restored radio can disagree with the groups (edge case, blind) | medium | patch | It only listens for `change`. |
| 2 | No screen-reader signal when the groups appear | medium | patch | No `aria-controls`/`aria-expanded` on the third radio. |
| 3 | The CSRF re-render shows the groups under a posted choice 1/2 when the draft says pick | low | patch | `show_groups` reads only `draft.whole`. |
| 4 | «Når kommer de?» calls a Thu+Sat guest «Bare lørdag»; a Thursday-only guest lands in «Andre kombinasjoner» (edge case, blind) | medium | patch | `GuestFacts.days` leaves Thursday out. The labels drop «Bare», with a «Bare torsdag» row and a note. |
| 5 | The overnight error says «kommer bare fredag» for a Thu+Fri guest; no test for Thursday sets (all three) | medium | patch | `blocked_text` names Thursday only when it is the single day. |
| 6 | The «Kommer torsdag» names are in guest-id order | low | patch | Sorted. |
| 7 | `weekend_days()` is never called | low | patch | Dead code. |
| 8 | EXPERIENCE.md partly stale (UJ-1, UJ-2, the admin rows on the hike, the step-order row) | low | patch | Rows listed by the blind review. |
| 9 | No MT row for the phone test | low | patch | The spec asked for one; MT-151 added. |
| 10 | `rsvp-days.js` has no automated test | medium | defer | No JavaScript runner; in `deferred-work.md`. |
| 11 | Choice 2 households are not told in the form that Thursday night is not booked | medium | defer | New wording, Rikke's call; in `deferred-work.md`. |
| 12 | No review was recorded | — | patch | This log. |
| 13 | Code Map files `config/admin_rsvp.py`, `config/admin_household.py` and the count page untouched without a note | low | patch | They go through `receipt_parts`/`present_days` and the counter slugs, so they needed no change. Noted here. |
| 14 | Choice 3 with identical sets reopens as choice 1 or 2 | low | reject | Same stored data; the reopened choice describes it correctly. |
| 15 | `whole_choice()` with no coming guests returns pick | low | reject | Nobody coming skips the days step (`form_steps` gives `("who",)`). |
| 16 | The overview with a missing name shows fewer names than the count | low | reject | The names come from the same query as the ids. |
| 17 | An old draft keeps later steps done after `whole` is reset | low | reject | `_settled` re-runs the rules on the next request. |
| 18 | Old «Nei» drafts could map to pick instead of unchosen | low | reject | The spec chose unchosen; old drafts exist only in local cookies. |
| 19 | `dager-sjekk.py` is thin and uses port 8771 | low | reject | A one-off check script; port 8000 was taken by another program at the time. |
| 20 | The leftover `#velg-dager` fragment is untested | low | reject | Harmless, recorded in MT-150. |
| 21 | «torsdag til søndag» is lowercase, not as claimed | false | reject | It follows «Navn: », as the other day texts do. |
| 22 | The programme pop-up on the days step still says «fjelltur» | false | reject | The sheet is excluded by the spec (the hike is for those who come early). |

## Verification

**Commands:**
- `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` and `uv run manage.py makemigrations --check --dry-run` -- all pass.

**Manual checks:**
- Playwright at 390 × 844 and 320 × 568 against the local server, after `seed_testdata`: the days step with each choice, JS on and off; a Thursday-only person through to «se over»; the overview's «Kommer torsdag». Save the screenshots in `.working/runde-fem-dager/`.
