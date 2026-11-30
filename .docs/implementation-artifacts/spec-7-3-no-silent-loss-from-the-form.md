---
title: 'Story 7.3 follow-up: no silent loss of what the guest typed'
type: 'bugfix'
created: '2026-11-30'
status: 'in-progress'
baseline_commit: '063b4bcc4fee2f97abe1b717791774808e445232'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** On the RSVP form a guest can lose what they just typed without being told. In Edge, new free text on the allergy step vanished on reload. «Personvern» in the footer opens the privacy page directly, so nothing is saved and there is no way back to the step, unlike the «Personvern» button in the consent block. On the other steps, autosave waits 220 ms, so the last change can be lost on reload. (P1 from the 2026-11-29 review in `spec-7-3-read-more-inside-the-form-and-the-leave-warning.md`.)

**Approach:** Every in-page way off a form step keeps what was typed. The footer «Personvern» on a form page saves the step to the draft without validating it, like the consent-block button, and the privacy page's back link returns to that step. Pending autosaves on the non-allergy steps are flushed when the page is hidden. The allergy step still never autosaves health data. Instead it says plainly when its answers are kept.

## Boundaries & Constraints

**Always:**
- Decision (2026-11-30, Claude under Rikke's delegation for the P1 run): allergy fields are never autosaved. Health data enters the draft only through an explicit guest action: «Fortsett», «Tilbake», «Personvern» or «Gå uten å sende». The existing test `test_autosave_keeps_the_draft_through_reload_and_refuses_allergy_fields` stays as it is.
- The allergy step shows one short line near the fields: «Det du skriver her, blir tatt vare på når du trykker «Fortsett» eller «Personvern».» It is plain text, not a warning colour.
- The footer «Personvern» on `step.html` and `check.html` goes through the form and saves without validation, and the privacy page's «Tilbake» returns to the same step, or to the check page when the guest came from there. It works without JavaScript. Pages without the RSVP form keep the plain link.
- The privacy page's back link accepts any step slug in `KEY_BY_SLUG` (and keeps `fra=se-over`). An unknown `steg` falls back to «Tilbake til invitasjonen».
- The flush on page hide sends the same `action=autosave` POST as today (cookies, CSRF) for the non-allergy steps only, and only when there are unsaved changes.
- The leave dialog does not open for the footer «Personvern» (EXPERIENCE.md: «Personvern» never triggers it).

**Never:** No autosave of allergy or consent fields. No `beforeunload` prompt (P2, out of scope). No change to what a sent answer contains or to the draft cookie format. No new dependency.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Footer from allergies | POST `action=privacy` with an unfinished allergy note | Note kept in the draft, 303 to `personvern/?steg=allergier`, back link returns to the step with the note | Invalid fields are not validated or rejected |
| Footer from another step | POST `action=privacy` on days, overnight, meals, hike or who | Choices kept, 303 to `personvern/?steg=<slug>`, back link «Tilbake til <step name lower-case> …» returns there | Same |
| Footer from the check page | POST `action=privacy` on the check page | Nothing sent, 303 to `personvern/?steg=se-over`, back link returns to the check page | A POST without a draft stays harmless |
| From the check page via «Endre» | `fra=se-over` on a step | The privacy back link keeps `fra=se-over` | N/A |
| Unknown `steg` | GET `personvern/?steg=finnes-ikke` | «Tilbake til invitasjonen» | N/A |
| Allergy autosave | POST `action=autosave` on allergies | 400, nothing stored (unchanged) | N/A |
| Pending change on hide | Non-allergy step changed less than 220 ms before reload | The change is in the draft after reload | Beacon failure: the normal POST flow is unchanged |

</frozen-after-approval>

## Code Map

- `wedding/rsvp/views/steps.py:390-393` -- today's `action == "privacy"`, allergy step only: it saves without validating, then `_see_other(_keep_from(request, privacy_url, query="steg=allergier"))`. Generalise this to every step and the check page, reusing the unvalidated save path that `back`/`leave` use (`steps.py:625-650`). The check page's handler is in `wedding/rsvp/views/` (`check`/`send` modules).
- `page_context["privacy_step_url"]` -- set where the guest mount builds the context. The couple's mount (`config/admin_rsvp.py`) has no guest privacy page; keep the plain behaviour there (no `privacy_step_url`, so no button).
- `wedding/templates/wedding/components/footer-band.html` -- the footer. Add an optional variant: when the including page passes `privacy_via_form=True`, render «Personvern» as `<button form="rsvp-form" name="action" value="privacy" formnovalidate class="guest-privacy-link">`. Otherwise keep the link. `step.html:111` and `check.html:92` pass it. Check that the check page's form id is `rsvp-form` (or add it).
- `guests/privacy.py:50-58` -- the back link for `steg`. Accept any slug in `wedding.rsvp.steps.KEY_BY_SLUG` and name the step from `STEPS[key]`. Keep `fra=se-over`.
- `static/js/rsvp-leave.js` -- autosave uses a 220 ms timer (`scheduleSave`). Add a `pagehide` handler that sends the pending payload with `navigator.sendBeacon` when the snapshot differs from the last saved one. The allergy step has no `data-rsvp-autosave`, so this never applies there. Make sure the leave dialog does not intercept the footer button.
- `wedding/rsvp/templates/rsvp/includes/allergy_fields.html` -- add the status line.
- Tests: `tests/test_rsvp_who_is_coming.py:783` (autosave), `tests/test_privacy_page.py` (back links), and the allergy and check-page tests in `tests/test_rsvp_allergies.py` and `tests/test_rsvp_hike_check.py`.

## Tasks & Acceptance

**Execution:**
- [ ] `wedding/rsvp/views/` -- handle `action=privacy` on every step and on the check page: save without validation, then 303 to the privacy page with `steg` (and `fra` when present). Nothing is sent.
- [ ] `guests/privacy.py` -- a back link for any known step slug and for `se-over`.
- [ ] `footer-band.html`, `step.html`, `check.html` -- the form-button variant of «Personvern» on form pages.
- [ ] `allergy_fields.html` -- the status line.
- [ ] `static/js/rsvp-leave.js` -- flush pending autosave on `pagehide` with `sendBeacon`, non-allergy steps only.
- [ ] Tests -- one per I/O matrix row, plus: the footer renders as a form button on step and check pages and as a link elsewhere, and the allergy status line is shown.
- [ ] `docs/manual-test-plan.md` -- a new MT row in Edge: type an allergy note and press footer «Personvern» then «Tilbake», and the note is there. Change a day choice and reload at once, and the choice is kept. Run once with JS and once without.

**Acceptance Criteria:**
- Given a guest who has typed on any step, when they use any in-page link or button that leaves the form, then what they typed is either kept or the leave dialog has warned them.
- Given the full suite, when `uv run pytest` runs, then everything passes, and Ruff and djLint are clean.

## Implementation Notes

- Planning (2026-11-30): the spec is about 1,900 tokens, above the 1,600 guide. It was kept whole because the three parts (footer, flush, allergy line) serve one goal; splitting them would leave the same loss open in another path.

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest tests/test_privacy_page.py tests/test_rsvp_allergies.py tests/test_rsvp_who_is_coming.py tests/test_rsvp_hike_check.py` -- expected: all pass
- `uv run ruff check` / `uv run ruff format --check` / `uv run djlint --check .` -- expected: clean (the full suite runs in CI)

**Manual checks:**
- The new MT row in Edge via Playwright, with and without JS, at 360 × 560.
