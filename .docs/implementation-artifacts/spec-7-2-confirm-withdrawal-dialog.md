---
title: 'Story 7.2 follow-up: confirm before withdrawing consent'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
baseline_commit: '574f36521a592d23565aaa47a96c7411abf0fec7'
route: 'dispatch'
review_loop_iteration: 1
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
- The guest id is checked against the household before the confirmation is shown, and again by `withdraw_consent`. A guest from another household gives 403 and shows nothing. A guest in the same household who no longer has anything withdrawable (already withdrawn in another tab or by another member) gets the friendly notice «Samtykket er ikke lenger aktivt.» and the current list, the same message the confirm step gives.
- After «Slett allergiopplysningene» the guest lands on the privacy page at `#trekke-samtykket` with the success notice, whichever page they started from.
- Decision (2026-11-30, Claude under Rikke's delegation for the P1 run, review loop 1): the stale-but-own-household case gives a notice, not 403, because a second tab or a household member acting first is ordinary use.
- The one-use `submission` key still travels to the final POST unchanged, so a repeated confirmation stays idempotent.

**Never:** No change to `withdraw_consent`, the models or the draft rules. No GET that deletes. No new dependency. Do not change other privacy-page text (Story 7.1's follow-ups own that).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Ask | POST `guest`, `submission`, no `confirm` | 200, confirmation for that person, allergy still stored, no consent event | N/A |
| Confirm | POST `guest`, `submission`, `confirm=1` | Allergy deleted, «withdrawn» event, success notice | Service errors show `withdrawal_error` as today |
| Cancel | Follow «Avbryt» | Data unchanged; lands on the receipt or the privacy page | N/A |
| From receipt | POST with `fra=svar` | Confirmation's «Avbryt» points to the receipt | Unknown `fra` value → privacy page |
| Foreign | `guest` from another household, ask or confirm | 403, nothing rendered or changed | `PermissionDenied` |
| Stale own | `guest` in the household but no longer withdrawable, ask or confirm | 200, notice «Samtykket er ikke lenger aktivt.», no confirmation, nothing changed | `withdrawal_error` |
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
- [x] `guests/privacy.py` -- without `confirm`: validate the id against `withdrawable_guests`, raise 403 if it is not there, and put `withdrawal_confirm` (id, name, submission, cancel URL) in the context without writing anything. With `confirm=1`: the existing `withdraw_consent` path. Derive the cancel URL from `fra`.
- [x] `wedding/rsvp/templates/rsvp/includes/withdrawal-confirm.html` (new) -- the confirmation block: heading, consequence, an «Avbryt» link and a form whose button is «Slett allergiopplysningene» (hidden `guest`, `submission`, `confirm=1`), with the ids the dialog's labels point to. Include it from `privacy_page.html`.
- [x] `wedding/rsvp/templates/rsvp/includes/withdrawal.html`, `sent.html` -- add the hidden `fra` field and pass the origin.
- [x] `static/js/withdrawal-confirm.js` (new), `static/css/rsvp-leave.css` -- upgrade the block to a modal dialog and share the dialog styles. Load the script only when the confirmation is rendered.
- [x] `tests/test_consent_withdrawal.py` -- update the direct POSTs to confirm, and add tests for every row of the I/O matrix: ask writes nothing, confirm from both entries, cancel targets, foreign and non-withdrawable ids give 403, and a repeated confirm is idempotent.
- [x] `docs/manual-test-plan.md` -- add an MT row: the dialog opens with «Avbryt» focused, Esc cancels, it is used with and without JS, and both entries are covered.

**Acceptance Criteria:**
- Given a guest taps «Trekk samtykket for bestemor», when the page answers, then bestemor's allergy information is still stored and the dialog asks «Trekke samtykket for bestemor?».
- Given JavaScript is off, when the guest confirms, then the deletion works exactly as with JavaScript.
- Given the full suite, when `uv run pytest` runs, then everything passes, and Ruff and djLint are clean.

## Design Notes

KEEP from the first implementation (reverted in review loop 1 only because of the stale-own decision; these worked and must survive):
- The trigger form posts to `personvern/?bekreft#trekke-samtykket`, so the confirmation's address differs from «Avbryt»'s and «Avbryt» reloads instead of only scrolling. The view ignores `bekreft`; only `confirm=1` decides.
- `withdrawal-confirm.js` follows `settings-confirm.js`, adds `role="alertdialog"` itself (the block is a labelled `role="group"` without JS), and refocuses «Avbryt» on `load`, but only when focus is not already inside the dialog.
- Rename `static/css/rsvp-leave.css` to `static/css/guest-dialog.css` with the class `guest-dialog`, used by `leave.html`, `leave-assets.html` and the privacy page.
- The AD-15 link check in `tests/test_guest_privacy.py` treats `{{ confirm.cancel_url }}` as internal, and `tests/test_front_page_status.py` expects the `?bekreft` address.
- MT-125 in `docs/manual-test-plan.md` stays, re-run after the change.

## Implementation Notes

- **`?bekreft` on the trigger form.** A link to the same address with only a different `#fragment` is a same-page jump, so «Avbryt» to `personvern/#trekke-samtykket` from the confirmation (also posted to `personvern/#trekke-samtykket`) only scrolled and left the dialog standing. The list's form now posts to `personvern/?bekreft#trekke-samtykket`; the view ignores the query, and only `confirm=1` decides ask or delete. Found in the Playwright run, covered by `test_the_question_has_an_address_of_its_own`.
- **Focus after load.** The browser focuses the `#trekke-samtykket` section after the deferred script has opened the modal, which left focus on `<body>` behind it. `withdrawal-confirm.js` puts focus back on «Avbryt» on `load`.
- **`role="alertdialog"` comes from the script**, as in `settings-confirm.js`. Without JavaScript the block stays inside the sheet as a labelled `role="group"`, since a non-modal alertdialog would be wrong.
- **Shared dialog CSS.** `static/css/rsvp-leave.css` is renamed to `static/css/guest-dialog.css` and styles `dialog.guest-dialog`; `leave.html`, `leave-assets.html` and the privacy page use it (review loop 1, finding 4).
- **Stale own guest (review loop 1).** On the ask step an id that is in the household (`household_members`) but not in `withdrawable_guests` gives the notice «Samtykket er ikke lenger aktivt.» and the current list instead of 403; only a foreign id gives 403. The text is a constant in `guests/privacy.py` matching the `ServiceError` from `withdraw_consent`, which is not changed. Covered by `test_an_own_guest_already_withdrawn_elsewhere_gets_a_notice` for both ask and confirm.
- **Refocus guard (review loop 1).** The `load` refocus only moves focus to «Avbryt» when focus is not already inside the dialog.
- **Receipt test.** `tests/test_front_page_status.py` now expects the trigger form's `?bekreft` address.
- **AD-15 link check.** `tests/test_guest_privacy.py` treats `{{ confirm.cancel_url }}` as internal, like `back_url`, because the view builds it with `reverse`.

## Spec Change Log

## Review Triage Log

Review pass 1 (2026-11-30): Blind Hunter (BH), Edge Case Hunter (EC), Verification Gap (VG).

| # | Finding | Verdict | Evidence / route |
|---|---|---|---|
| 1 | BH, EC: the ask step gives 403 for an own-household guest already withdrawn (second tab, other member, resubmit), while confirm shows a notice | medium | `_withdrawal_response` raises `PermissionDenied` when the id is not in `withdrawable_guests`; the frozen matrix required it. intent_gap, decided by Claude under delegation (see Boundaries), loop 1 |
| 2 | VG, BH: no HTTP test for a `ServiceError` on confirm (withdrawn elsewhere between ask and confirm) | medium | No test posts `confirm=1` after a withdrawal under another key. Covered by the new «Stale own» matrix row in loop 1 |
| 3 | EC, BH: the `load` refocus pulls focus back to «Avbryt» after the guest has tabbed on | low | Real only if Tab is pressed before `load`; fix is one condition. Folded into Design Notes for loop 1 |
| 4 | BH: `rsvp-leave.css` now styles a shared class but keeps the old name | low | Developer confusion only; direct rename. Folded into Design Notes for loop 1 |
| 5 | BH, EC: after deleting from the receipt the guest lands on Personvern | low | The success notice and the back link are shown; decided as intended behaviour in Boundaries. Rejected as a defect |
| 6 | BH: the dialog says «Kjøkkenet får ikke vite om dem» while the 7.1 text says the kitchen is asked to delete data it already has | medium | Real once allergy data has gone to Hardingasete. The wording is Rikke's approved EXPERIENCE.md text and the 7.1 text predates this change. defer (pre-existing), tied to DW-82 |
| 7 | VG, BH: `withdrawal-confirm.js` behaviour (focus, Esc, backdrop) has no automated test | low | The repo has no JS test runner; all scripts are verified by hand in the manual test plan (MT-125 here). Rejected: the fix is new test infrastructure |
| 8 | BH: `cancel` not null-checked, `aria-describedby` could become "null" | false | The template always renders both the link and the ids together with `data-withdrawal-dialog` |
| 9 | BH: `aria-modal` is redundant with `showModal()` | false | Harmless and identical to `settings-confirm.js`; no user-visible defect |
| 10 | BH: `?bekreft` is unexplained | false | Explained in the template comment and in Design Notes |
| 11 | BH: narrowing `except ValueError` turns service `ValueError`s into 500 | false | `withdraw_consent` raises no `ValueError` (checked by VG in `wedding/services/consent.py`) |
| 12 | BH: the confirmation could render without a `code` | false | `withdrawal_confirm` is only set on the coded path; the public path raises `PermissionDenied` on POST |
| 13 | BH: the planning files are missing from the reviewed diff | false | The spec is the claims file by design; `.gitignore` and the epic context are not part of this change |
| 14 | BH: MT-125 lacks a PC width, forced colours, a screen reader and a human run | low | Real gaps in manual coverage; screen reader and a human run need Rikke's devices. defer to the pretest polish story's device checks |

Review pass 2 (2026-11-30, after loop 1):

| # | Finding | Verdict | Evidence / route |
|---|---|---|---|
| 15 | BH, EC: in Chromium a modal opened without user activation can close on Escape without a cancelable `cancel`, leaving no question and no buttons | medium | `withdrawal-confirm.js` only navigated from `cancel` and the backdrop click. patch: a one-time `leave()` also runs on `close` |
| 16 | BH: the tests never check the hidden `guest` and `submission` rendered in the confirm form | medium | `_confirm_fields` read them from `response.context`. patch: the ask test asserts both hidden inputs in the HTML |
| 17 | VG: the rename to `guest-dialog.css` is untested on both pages, and nothing checks the file exists | medium | No test referenced the stylesheet or the class. patch: link, class and `finders.find` asserted on the confirmation page and an RSVP step page |
| 18 | BH: `NO_LONGER_ACTIVE` repeats the service's literal | low | Only cosmetic drift; the fix edits `withdraw_consent`, which Never forbids. Rejected |
| 19 | BH: without JS, focus is not moved to the confirmation block | low | The section is the fragment target and the question is its first content; screen reader plus no JS is rare. Rejected |
| 20 | BH, EC: the spec's task text still says 403 and `rsvp-leave.css` | false | The fix would edit this build's spec; the Boundaries, matrix and Design Notes carry the current decisions. Rejected |
| 21 | BH: MT-125 covers only phone width, forced colours and reduced motion | carried | Same as #14: deferred to the pretest polish device checks |
| 22 | BH: the MT-125 result cell is hard to audit | low | Documentation style; the bugs found are in this log and the session log. Rejected |
| 23 | BH: `withdrawable_guests` is queried twice on ask | low | Negligible cost; a withdrawal between the two reads gives a correct newer list. Rejected |
| 24 | BH: a confirm from the receipt ends on Personvern | carried | Same as #5: intended, written in Boundaries |
| 25 | BH: no JS test; `aria-modal` redundant | carried | Same as #7 and #9 |
| 26 | BH: `confirm` other than "1" shows the question again | false | Intended: only `confirm=1` deletes; anything else is the safe ask path |
| 27 | EC: an own guest with GIVEN consent but nothing stored gets «ikke lenger aktivt» on ask while a forged confirm would withdraw | low | The button is only rendered for withdrawable guests, so ask for such a guest needs a forged POST; the result is harmless. Rejected |
| 28 | EC: a synthesized click at 0,0 on the dialog counts as a backdrop tap | low | Keyboard and assistive clicks target the buttons, not the dialog element. Rejected |

## Verification

**Commands:**
- `uv run pytest tests/test_consent_withdrawal.py tests/test_privacy_page.py` -- expected: all pass
- `uv run pytest` / `uv run ruff check` / `uv run ruff format --check` / `uv run djlint --check .` -- expected: clean

**Manual checks:**
- Edge via Playwright: run the new MT row with JS on and off, from the privacy page and from the receipt.
