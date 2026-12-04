---
title: 'Story 5.2 follow-up: Back and «send again» after a payment is a replay, not a second payment (DW-112)'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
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

Branch `fix/fix-siste-rester-2`: spec, code and tests, review fixes, documents.

- **Files:** `dashboard/views.py` (`_form_submission`, `_earlier_payment`, `_replayed`, `household_payment`, `_payment_confirm_page` now takes the id), `dashboard/templates/dashboard/payment.html` (the hidden `submission` field), `tests/test_registered_payments.py`.
- **How it works:** a GET of the payment page makes a new id (`form_submission`). The preview reads it (`_form_submission`; missing or malformed gives a new one) and asks `_earlier_payment` whether the id is used and, if so, whether it registered this household's payment of the same kind and amount. That is a replay (`_replayed`, the notice from the 5.2 follow-up); any other use gets a new id; an unused id is signed into the confirmation as it is. A well-formed id that was never used is kept even if the browser did not get it from us; it can only point at nothing (this corrects the frozen decision's «a forged … id gets a fresh id»).
- **Changed in review (within the intent):**
  - One form load now gives every preview made from it the same id, so the confirm step checks the same three things: if the id registered another payment (the couple previewed 500, went back, previewed and confirmed 700, then confirmed the 500 page), the 500 page is shown again with a new id and the stale warning instead of being called a replay. Before the review it said «allerede registrert» and saved nothing.
  - The preview's replay check runs before the refund limit: re-posting a refund of the whole balance hit «Refusjonen kan ikke være større enn mottatt beløp.», since the refund itself had used up the balance.
  - `_earlier_payment` looks the id up once and answers both «used?» and «which payment?».
- **Accepted trade-off:** a form restored by Back with the same kind and amount is a replay even if the couple meant a second, equal payment; the notice lands on a fresh form (decision 2).
- **Fails against old code:** with the view and template from `origin/main`, all new tests fail; `test_back_and_send_again_after_a_payment_is_a_replay` also fails if only the context key is added back, on the signed id.
- **Browser:** MT-133, before and after, in Edge.

## Verification

**Commands:**
- `uv run pytest` -- all pass (see the PR checks).
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean. No migration.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 8), Edge Case Hunter (E, 3), Verification Gap (V, 8 plus documents).

- B1 / E2 / V3 two previews from one form share an id, so confirming the other one was called a replay and its payment was lost — high, patched (the confirm step compares household, kind and amount; `test_two_previews_from_one_form_both_count`).
- E1 re-posting a refund of the whole balance gave a refund-limit error instead of the replay notice — medium, patched (replay check before the limit; `test_resending_a_refund_of_the_whole_balance_is_a_replay`).
- B2 other tier-2 flows still make a new id per preview — maybe-false, would be medium for adding a household; deferred (DW-113).
- B3 use a hidden `UUIDField` on `PaymentForm` as `payment_messages.py` does — low, rejected: an invalid id would become an invisible form error; here a missing or broken id simply gets a new one, and the template's field loop would need splitting.
- B4 / V4 the confirm-path form keeping its id was untested — low, patched (assertion in `test_refund_is_revalidated_if_the_ledger_changes_after_preview`).
- B5 two queries on `Submission` for one decision — low, patched (one lookup).
- B6 no test without the field at all, nor another household's equal payment — low, patched for the missing field; the other household is covered by the household filter test (Eva, 300 kr, new id).
- B7 the replay test did not check the first payment was saved — low, patched.
- B8 a `uuid4()` on requests that render no form; a misleading comment — low; the comment is patched, the spare id is rejected (negligible cost).
- E3 a deliberate second equal payment from a restored form is called a replay — false as a bug: decision 2; the landing page has a fresh form.
- V1 the spec says a forged id gets a fresh id; a never-used well-formed id is kept — low, patched in these notes (the frozen block stays).
- V2 the kind filter was untested — low, patched (`test_a_used_id_sent_as_another_kind_gets_a_new_preview`).
- V5 «the next payment gets a new id» only checked trivially — low, rejected: every GET makes a new id (`test_the_form_is_shown_with_a_new_id_each_time`), and registration always redirects to a GET.
- V6 the invalid form's id checked in the context only — low, rejected: the template renders the same variable as the GET test checks in HTML.
- V7 undo through `undo-preview` and refund replays at the preview — low, rejected: `_replayed` is shared and checks `voided_at` only; a refund replay is now covered.
- V8 / D1–D8 / T2 documents and the Edge run not recorded — low, patched in the documents commit (deferred-work DW-112 and DW-113, Story 5.2 spec, the replay spec, the tier-2 spec, AD-20 in the architecture, epics, MT-133, log 902). D9: no PRD, EXPERIENCE or README change needed.
