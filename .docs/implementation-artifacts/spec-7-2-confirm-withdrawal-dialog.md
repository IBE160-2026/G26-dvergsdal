---
title: 'Story 7.2 follow-up: confirm before withdrawing consent'
type: 'bugfix'
created: '2026-11-30'
status: 'in-progress'
baseline_commit: '574f36521a592d23565aaa47a96c7411abf0fec7'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Trekk samtykket for <navn>» on the privacy page and the answer receipt is a direct POST, so one tap deletes a person's allergy information with no confirmation. Story 7.2's acceptance criteria and EXPERIENCE.md require a confirmation dialog first (P1 from the 2026-11-29 review in `spec-7-2-withdraw-consent.md`).

**Approach:** The first POST only shows a confirmation for the chosen person. Nothing is deleted until the guest presses «Slett allergiopplysningene». The confirmation is server-rendered so it works without JavaScript, and a small script turns it into a modal dialog with «Avbryt» focused, following the settings confirmation pattern.

## Boundaries & Constraints

**Always:**
- Wording from EXPERIENCE.md › Consent & Privacy: heading «Trekke samtykket for <navn>?», consequence «Allergiopplysningene til <navn> slettes. Kjøkkenet får ikke vite om dem.», buttons «Avbryt» and «Slett allergiopplysningene». The result notice «Allergiopplysningene til <navn> er slettet.» is unchanged.
- The confirmation is a `role="alertdialog"` labelled by its heading and described by the consequence sentence. With JS, «Avbryt» gets focus, and Esc or a backdrop tap cancels.
- «Avbryt» deletes nothing and leads back to where the guest started: the receipt (`guests:rsvp_sent`) when the withdrawal came from there, otherwise the privacy page at `#trekke-samtykket`.
- The guest id is checked against the household before the confirmation is shown, and again by `withdraw_consent`. A guest from another household or one who is not withdrawable gives 403 and shows nothing.
- The one-use `submission` key still travels to the final POST unchanged, so a repeated confirmation stays idempotent.

**Never:** No change to `withdraw_consent`, the models or the draft rules. No GET that deletes. No new dependency. Do not change other privacy-page text (Story 7.1's follow-ups own that).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Ask | POST `guest`, `submission`, no `confirm` | 200, confirmation for that person, allergy still stored, no consent event | N/A |
| Confirm | POST `guest`, `submission`, `confirm=1` | Allergy deleted, «withdrawn» event, success notice | Service errors show `withdrawal_error` as today |
| Cancel | Follow «Avbryt» | Data unchanged; lands on the receipt or the privacy page | N/A |
| From receipt | POST with `fra=svar` | Confirmation's «Avbryt» points to the receipt | Unknown `fra` value → privacy page |
| Foreign or not withdrawable | `guest` from another household, or without stored consent | 403 on ask, nothing rendered or changed | `PermissionDenied` |
| Malformed | Non-integer `guest` or bad `submission` | 403 | `PermissionDenied` |

</frozen-after-approval>

## Code Map

- `guests/privacy.py::privacy_page` -- the only POST target for withdrawal (the receipt's form posts here too). Split into ask (no `confirm`) and confirm. Reuse `withdrawable_guests(actor.household)` to validate the id on ask.
- `wedding/rsvp/templates/rsvp/includes/withdrawal.html` -- the list of trigger buttons used on both pages. Add a hidden `fra` field, which the receipt sets to `svar`.
- `wedding/rsvp/templates/rsvp/sent.html:81` -- includes the list. Pass `withdrawal_origin="svar"` to it.
- `guests/templates/guests/privacy_page.html:85-95` -- the `#trekke-samtykket` section. Render the confirmation block there when `withdrawal_confirm` is in the context, in place of the list.
- `wedding/rsvp/templates/rsvp/includes/leave.html` and `static/css/rsvp-leave.css` -- the existing guest dialog. Reuse its look (`paper-sheet`, backdrop, forced-colours border) for the new dialog; generalise the CSS selector rather than copy it.
- `static/js/settings-confirm.js` -- the pattern to follow: move a server-rendered block into a `<dialog role="alertdialog">`, call `showModal()`, focus the safe button, and treat Esc or a backdrop click as cancel. The new script is `static/js/withdrawal-confirm.js`.
- `tests/test_consent_withdrawal.py:39-53,138-141` -- these currently withdraw with one direct POST. They must send `confirm=1`.

## Tasks & Acceptance

**Execution:**
- [ ] `guests/privacy.py` -- without `confirm`: validate the id against `withdrawable_guests`, raise 403 if it is not there, and put `withdrawal_confirm` (id, name, submission, cancel URL) in the context without writing anything. With `confirm=1`: the existing `withdraw_consent` path. Derive the cancel URL from `fra`.
- [ ] `wedding/rsvp/templates/rsvp/includes/withdrawal-confirm.html` (new) -- the confirmation block: heading, consequence, an «Avbryt» link and a form whose button is «Slett allergiopplysningene» (hidden `guest`, `submission`, `confirm=1`), with the ids the dialog's labels point to. Include it from `privacy_page.html`.
- [ ] `wedding/rsvp/templates/rsvp/includes/withdrawal.html`, `sent.html` -- add the hidden `fra` field and pass the origin.
- [ ] `static/js/withdrawal-confirm.js` (new), `static/css/rsvp-leave.css` -- upgrade the block to a modal dialog and share the dialog styles. Load the script only when the confirmation is rendered.
- [ ] `tests/test_consent_withdrawal.py` -- update the direct POSTs to confirm, and add tests for every row of the I/O matrix: ask writes nothing, confirm from both entries, cancel targets, foreign and non-withdrawable ids give 403, and a repeated confirm is idempotent.
- [ ] `docs/manual-test-plan.md` -- add an MT row: the dialog opens with «Avbryt» focused, Esc cancels, it is used with and without JS, and both entries are covered.

**Acceptance Criteria:**
- Given a guest taps «Trekk samtykket for bestemor», when the page answers, then bestemor's allergy information is still stored and the dialog asks «Trekke samtykket for bestemor?».
- Given JavaScript is off, when the guest confirms, then the deletion works exactly as with JavaScript.
- Given the full suite, when `uv run pytest` runs, then everything passes, and Ruff and djLint are clean.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest tests/test_consent_withdrawal.py tests/test_privacy_page.py` -- expected: all pass
- `uv run pytest` / `uv run ruff check` / `uv run ruff format --check` / `uv run djlint --check .` -- expected: clean

**Manual checks:**
- Edge via Playwright: run the new MT row with JS on and off, from the privacy page and from the receipt.
