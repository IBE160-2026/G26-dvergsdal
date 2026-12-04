---
title: 'Story 5.2 follow-up: Back and «send again» after a payment is a replay, not a second payment (DW-112)'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-5-2-payment-confirmation-replay.md'
  - '{project-root}/.docs/implementation-artifacts/spec-pretest-polish-tier-2-dialogs.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** DW-112, confirmed in Edge (Playwright, 2026-12-04): register 123 kr, press Back, accept Edge's «Vil du sende inn skjemaet på nytt?», and the form is posted again. The preview gets a new one-time id (`_payment_confirm_page` makes a fresh `uuid4`), so «Registrer betalingen» on that page saves a second 123 kr. The replay protection from the 5.2 follow-up (spec-5-2-payment-confirmation-replay.md) only covers a confirmation posted twice, since it keys on the id signed into the confirmation.

**Approach:** The one-time id is made when the form is shown, not when it is previewed. The form carries it as a hidden field; the preview signs that id into the confirmation. A re-posted form therefore carries the id of the payment it already registered, and the preview step answers it like a replayed confirmation: no confirmation dialog, back to the payment page with the existing notice («Denne betalingen var allerede registrert, så den ble ikke registrert en gang til.», or the undone variant). After a registration the page is loaded again (redirect), so the next payment gets a new id.

**Decisions (Claude, on the delegation):**
- The preview treats a used id as a replay only when it is this household's payment with the same kind and amount. Any other use (a changed amount on a form restored by Back, an id from another household, a forged or missing id) gets a fresh id and a normal preview, so a deliberate new payment is never refused.
- Same kind and amount from a restored form counts as a replay even if the couple meant a second, equal payment: the notice says nothing was registered, and the page it lands on has a fresh form for registering it again. Doing nothing silently twice is the error to avoid; an extra click is not.
- An invalid form keeps the posted id, so fixing a typo does not lose it. The id is a plain UUID, not signed: it only selects which earlier row the couple's own page may point to, and the check above refuses anything that is not that row.
- Nothing changes in the confirm step, the service or the database (no migration).

</frozen-after-approval>

## Implementation Notes

