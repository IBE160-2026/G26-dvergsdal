---
title: 'Pretest polish, part 3: tier-2 dialogs for payments and moves, and the payment sort case'
type: 'feature'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-pretest-polish.md'
  - '{project-root}/.docs/implementation-artifacts/spec-5-2-payment-confirmation-replay.md'
  - '{project-root}/.docs/implementation-artifacts/spec-8-1-6-2-move-replay-and-follow-up.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** Three entries in deferred-work.md are routed to the [pretest polish story](spec-pretest-polish.md). (1) From the 5.2 follow-up: registering a payment and undoing an older payment use bare server pages; EXPERIENCE.md › Admin protection tiers asks for a tier-2 dialog, and the older-undo page has neither «Avbryt» nor the status the undo leads to. (2) From the 8.1/6.2 follow-up: moving a guest has the full-page confirmation with the right focus, but not the dialog. (3) From Story 5.3 P3: no test puts «Ikke betalt» next to a fully refunded «Ingenting å betale» row that still has active ledger entries.

**Approach:** Keep the server confirmation pages as tier 1 (no JavaScript) and let one small script turn their panel into a modal `<dialog role="alertdialog">`, the pattern of `household-removal.js` and `withdrawal-confirm.js`. Avbryt, Escape and a click on the backdrop all go to the «Avbryt» link, which points at the button that opened the confirmation, so focus lands back on it. The result after confirming is a focused notice. Add the sort case as a test.

**Decisions (Claude, on the delegation; EXPERIENCE.md wins):**
- One shared script, `static/js/admin-confirm-dialog.js`, driven by `data-confirm-dialog` on the panel and `data-confirm-cancel` on «Avbryt», used by the three pages. `settings-confirm.js` and `household-removal.js` are left as they are (their own behaviour: «Gå tilbake» uses history; the removal focuses the typed field).
- Initial focus, with and without JavaScript: «Avbryt» (`autofocus`), or the warning/error notice when the page has one (exactly one `autofocus`).
- «Avbryt» targets: payment confirmation → `#se-over` (the «Se over» button); older undo → `#angre-<payment id>` (that row's «Angre registreringen»); move → `#flytt-<guest id>` as today. The link is a normal `href`, so tier 1 behaves the same; the script uses `location.replace` so Back does not land on the posted page.
- Results get focus: «Registrert: …» becomes a success notice, and the undo, replay and error notices get `focus`; only one per page (error, then undo, then replay, then registered).
- The older-undo confirmation shows the status after the undo («Da er X av Y mottatt.» and the status tag), worked out when the page is shown, like the registration page. It is not signed into the token: the undo voids that one row whatever else has changed, and the page after shows the real status.
- Layout: payment and undo confirmations use the move page's panel (`admin-panel settings-confirm`, heading inside, `settings-confirm__actions` with «Avbryt» as a secondary button first). No wording changes except «Avbryt» on the undo page and the projected lines, which reuse the registration page's sentences.
- Sort case: a unit test on `build_payments_list` with names chosen so alphabetical order would put the «Ingenting å betale» row first.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Confirmation opens with JS | «Se over», «Angre registreringen» on an older row, «Se gjennom flytting» | Modal alertdialog, focus on «Avbryt» | No `HTMLDialogElement`: page stays tier 1 |
| Cancel | «Avbryt», Escape or backdrop click | Back on the page with focus on the trigger, nothing saved | N/A |
| Stale payment confirmation | numbers changed | Dialog opens with the «Obs:» notice focused | N/A |
| Confirm | primary button | Page with the result notice focused | Error notice focused |
| No JavaScript | same flows | Same pages as before, now with `autofocus` and the fragments | N/A |

</frozen-after-approval>

## Implementation Notes

## Verification

**Commands:**
- `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- all clean.

**Manual checks:** Playwright against Edge with and without JavaScript, recorded as MT rows.
