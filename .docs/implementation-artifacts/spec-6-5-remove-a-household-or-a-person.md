---
title: 'Story 6.5: Remove a household or a person'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The couple needs to remove someone who is no longer invited and keep the guest counts accurate while protecting live payment facts and avoiding accidental removal.

**Approach:** Expose a couple-only confirmation page for households and for members of households with more than one guest. Require the word FJERN before an atomic removal. Keep the recorded author names of any retained answer or consent event. Block either operation while the household has an active registered payment. On removal of a whole household, keep previously voided transactions with its former numeric ID.

## Boundaries & Constraints

**Always:** Bind confirmation to the target, reviewed roster details, RSVP revision and one-use submission ID. Keep CSRF protection and a no-JavaScript path. Announce the result on Gjester. Preserve real ledger records and keep seed reset repeatable.

</frozen-after-approval>

## Code Map

- `dashboard/removals.py`, `dashboard/templates/dashboard/household_removal.html`, `static/js/household-removal.js` implement the tier-3 confirmation, initial heading focus, cancellation and submit flow.
- `wedding/services/removals.py` applies the signed action with the AD-4 and AD-9 guards.
- `wedding/models.py` and the migration preserve voided payments for removed households without retaining invitation records.
- `wedding/services/testdata.py` distinguishes detached fixture payments from real audit records.
- `dashboard/urls.py`, the household and member editor templates, and Gjester integrate the new actions and result.

## Tasks & Acceptance

- [x] Given a couple account, offer whole-household removal and offer single-person removal when more than one guest remains.
- [x] Given an incorrect confirmation word, explain it alongside the field. Accept case differences and surrounding spaces for FJERN.
- [x] Given a reviewed removal of one person, remove their dependent answer, allergy and consent data. Keep any other person's answer/consent facts and prior author names, and increase the household revision.
- [x] Given a removal with at least one active registered payment, refuse it. After voiding every payment, allow removal and keep every voided ledger row.
- [x] Given success, return to Gjester and announce the result. Verify requests, data integrity, access and the keyboard interaction.

## Implementation Notes

- AD-4 requires durable voided rows as well as eventual removal. Detached rows retain only the previous numeric household ID and the fixture marker needed by seed reset. A database check allows detaching only voided rows.
- A guest removal also changes that household's derived payment message. The shared conflict check prevents making it identical to another household's message.
- The review caught that deleting a used creation token would let a stale form recreate a removed household. Removal retains one-use submission IDs, which hold only numeric object IDs and timestamps.

## Verification

- 11 focused service, database and HTTP tests passed. Both removal routes refused active payments. A correct whole-household removal invalidated both invitation links after CSRF validation.
- Ruff, djLint and JavaScript syntax checks passed. An isolated database upgraded through migration 0017 with existing payments.
- Edge at 360 × 560 verified initial heading focus, Escape returning to the trigger, invalid-word focus, acceptance of mixed case, success focus, hidden last-person removal and helper denial. With JavaScript disabled, the confirmation still refused an active payment.

## Acceptance Review (2026-11-29)

- **AC1, tier-3 confirmation and wrong-word feedback — met.** `dashboard/removals.py` uses a bound form, trims the word, accepts case variants and sets the required capitalization, correction and spelling attributes. `test_confirmation_word_and_success_notice_follow_the_normal_guest_removal_path` covers invalid and valid words. The browser record covers heading focus, invalid-word focus and Escape.
- **AC2, deletion with preservation and announcement — met.** `wedding/services/removals.py` removes the selected guest and increases the household revision in one transaction. The model cascades the removed person's answers, allergy and consent rows while preserving the text attribution of retained records. `test_remove_respondent_preserves_the_other_guests_answer_and_consent` checks those outcomes. Gjester renders the one-time success notice, and the whole-household HTTP test checks that both links are invalidated after CSRF validation.
- **AC3, no last-person action — met.** The edit template hides individual removal for a household of one. `test_no_wrong_household_last_guest_or_stale_removal` checks the service refuses the last-person case, wrong household and stale revision. The recorded browser run checked the hidden link.
- **AC4, active payments block removal — met.** `test_a_payment_blocks_both_whole_household_and_guest_removal` checks both operations and retention of voided history. A database constraint rejects detaching an active payment. The browser record verifies that the payment refusal also works without JavaScript.

The 11 removal tests passed in this review. Story 6.1 tracks direct service coverage for a helper actor. Keyboard interaction and no-JavaScript evidence above come from the recorded Edge run.

## Follow-up from deferred work · 2026-11-29

- [x] **Before local user testing · P1.** Define which submission rows may retain deletion audit/replay context and which answer-submission references must be removed with a deleted household. Test that the intended retained records are non-sensitive and that deleted answers cannot be reused. Keep the test-data reset and production retention policies aligned. [DW-58](deferred-work.md#dw-58) Done 2026-12-03 in [the follow-up spec](spec-6-5-submissions-after-a-removal.md).
