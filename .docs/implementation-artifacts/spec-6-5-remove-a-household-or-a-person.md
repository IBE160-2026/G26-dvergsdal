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
