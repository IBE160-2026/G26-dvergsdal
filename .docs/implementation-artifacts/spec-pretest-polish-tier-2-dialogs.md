---
title: 'Pretest polish, part 3: tier-2 dialogs for payments and moves, and the payment sort case'
type: 'feature'
created: '2026-12-04'
status: 'done'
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

Commits on `fix/polish-dialoger`: spec `3ca3249`, code and tests `d32ffe6`, MT-131 `bf4c703`, ruff `4e1a1e4`, review fixes `2c3c127`, then documents.

- **Script:** `static/js/admin-confirm-dialog.js` moves the `[data-confirm-dialog]` panel into a modal `<dialog role="alertdialog">` (label and description copied from the panel), focuses the `[autofocus]` element (or «Avbryt»), and leaves through the `[data-confirm-cancel]` link with `location.replace` on «Avbryt», Escape, a backdrop click or a `close` without `cancel` (the Chromium case found in 7.2). Without «Avbryt», or without `showModal`, the page stays tier 1. After a form is sent nothing cancels any more.
- **Departure from the Decisions, found in the browser:** «Avbryt» could not be a bare fragment. The confirmation is posted to `…/betaling/`, so `…/betaling/#se-over` only changed the fragment of the posted page and left the dialog (and, without JavaScript, the page) in place. The links are `…/betaling/?avbrutt=1#se-over` and `…?avbrutt=1#angre-<id>`; the view ignores the query (`test_the_cancel_address_shows_the_plain_payment_page`). The review then found that a form posted from that cancelled address recreated the problem, so every form on the payment page and both confirmations post to the bare path. The move page needs neither: it is posted to the move path and «Avbryt» goes to the household.
- **Undo projection:** `PaymentPosition.after_undo(kind, amount)` gives the status after one row is voided. When the undo would leave a refund above what is received, the service refuses it (`UNDO_FUNDS_REFUND`, now a constant in `wedding/rules/payments.py` used by both), so the confirmation shows that refusal as a focused error with only «Avbryt», instead of a negative amount.
- **Result focus:** «Registrert: …» is now the success notice (text built in the view with `kroner`, as `dashboard/forms.py` does). The view gives focus to at most one of undone, replay, registered; the error notice only appears on POST re-renders, where none of the others can.
- **Forced colours:** `dialog.settings-confirm` had `border: 0` with higher specificity than the forced-colours `.admin-panel` border, so the settings dialog and the three new ones had no edge there; it is now in the forced-colours border rule.
- **EXPERIENCE.md › Dialog** says the result is a `role="status"` element. The notice rule (1.4a) forbids a live region at load, so the result is a focused notice without a role, as MT-127 already accepted for moves; a dated note in EXPERIENCE.md records it.
- **Sort case (5.3 P3):** `test_not_paid_sorts_before_a_fully_refunded_nothing_to_pay_row` builds the positions by hand; it fails if the two ranks are swapped (checked by editing `_ORDER`). That a receipt and an equal refund give this position through the database is already covered by `test_active_money_keeps_a_declined_household_listed_until_receipt_is_voided` and the 5.2 tests.
- **Failing against old code:** with the templates and view stashed, 5 of the first 6 dialog tests failed.

## Verification

**Commands:**
- `uv run pytest` -- 2183 passed, 4 skipped before review; see the session log for the final run after merging `origin/main`.
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean.

**Manual checks:** MT-131, Playwright against Edge at 360 × 560 with and without JavaScript, run again after the review fixes.

## Review Triage Log

Three reviewers ran as separate subagents on `3ca3249..4e1a1e4`: Blind Hunter on the diff only, Edge Case Hunter and Verification Gap with the repository. The Edge Case Hunter was stopped by the usage limit and resumed.

**Patched**
- «Avbryt» stops working after one cancel: forms post to the current URL, which then has `?avbrutt=1`, so the next confirmation sits on the cancel link's own address (Edge Case Hunter). Verdict: high; the couple is stuck in the modal, also without JavaScript. Every payment form names the bare path; test and MT-131 step.
- Escape or «Avbryt» after the confirm button was pressed can cut off the redirect, so the change is saved while the page looks cancelled (Edge Case Hunter; also the `close` fallback). Verdict: medium. A `submit` listener ends cancelling.
- The older-undo preview shows a negative amount for an undo the service refuses (Edge Case Hunter). Verdict: medium; misleading consequence on a tier-2 page. Refused in the confirmation; test with Eva.
- The script hides the confirmation if «Avbryt» is missing (Blind Hunter, Edge Case Hunter). Verdict: low; no page lacks it today, but the guard is one line. Checked before anything moves.
- No dialog edge in forced colours (Edge Case Hunter). Verdict: medium (the settings dialog had it already). Fixed in CSS.
- Not tested: the one-autofocus rule when several notices wait in the session, the move page's autofocus count, the cancel address itself (Verification Gap 5, 7, 14; Blind Hunter). Added. The stale confirmation with JavaScript (Verification Gap 11) is now an MT-131 step.
- `after_undo`: bare `ValueError` message and the unknown-kind check repeated per parameter (Blind Hunter). Verdict: low. Clearer message, own test, amount in the parameters.
- The redundant-looking focus calls had no comment (Blind Hunter). Verdict: low. Commented.
- Documents: Implementation Notes, status, issues.md, the EXPERIENCE.md role note, MT-131 detail and uncommitted doc edits (Verification Gap 1–4, 12). Done.

**Deferred**
- Back after confirming re-posts the preview with a new one-time id, so a second confirmation registers a second payment (Edge Case Hunter). Older than this change; maybe-false, would be medium. New deferred-work entry (DW-112, confirmed in Edge and fixed 2026-12-04 in [spec-5-2-back-and-resend-is-a-replay.md](spec-5-2-back-and-resend-is-a-replay.md)).

**Rejected**
- No CSS for the dialog (Blind Hunter). False: `dialog.settings-confirm` and its `::backdrop` are in `static/css/site.css`.
- Two notices could both get focus with `payment_error` (Blind Hunter). False: `payment_error` is only set on POST re-renders and the other notices only on GET.
- The projection could subtract an already voided row (Blind Hunter). False: undo-preview loads the row with `voided_at__isnull=True`.
- The payment headings lost `admin-title` and differ from the move heading (Blind Hunter). Verdict: low; they now match the move page's heading inside the same panel.
- No `aria-describedby` on the move refusal; `aria-modal` redundant (Blind Hunter). Verdict: low; the refusal notice has focus and is read; `aria-modal` matches the other three dialog scripts.
- View builds the «Registrert» sentence; repeated template comment and script include (Blind Hunter). Verdict: low; same pattern as `dashboard/forms.py`; three one-line includes.
- No automated JavaScript test (Blind Hunter, Verification Gap 8). Verdict: low; the project has no JavaScript test runner, and every dialog script so far is covered by an MT row in Edge.
- The sort test is in the same commit as the dialogs and uses hand-built positions (Blind Hunter, Verification Gap 9). Verdict: low; the spec covers both, and the database path is covered elsewhere (Implementation Notes).
- Leftover session notices take focus on the cancel page (Edge Case Hunter). Verdict: low; needs a result that was never shown, which the submit guard now prevents in the race case.
- Dragging a selection onto the backdrop cancels; the undo target can be gone; `?avbrutt=1` stays in the address bar (Edge Case Hunter). Verdict: low; same backdrop rule as the withdrawal dialog, focus then starts at the top, and the query has no meaning.
- `HTMLDialogElement` missing and Back after cancel are not run (Verification Gap 10, 13). Verdict: low; the first is the no-JavaScript page already checked, the second is recorded as not run in MT-131.
