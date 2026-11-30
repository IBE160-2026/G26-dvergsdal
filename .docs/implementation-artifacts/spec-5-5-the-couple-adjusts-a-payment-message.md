---
title: 'Story 5.5: The couple adjusts a payment message'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
baseline_commit: '631e1bfa26183fdb2566cd82966ae7b1aedef386'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** Households can share a payment message when they have the same names, and the couple cannot currently disambiguate the message.

**Approach:** Show the effective message on the payment detail page. Let the couple replace it using A10, or clear the field to restore the message derived from guest names. Before saving, check the proposed message against every other household's effective message. Name the conflicting household and keep the form open so the couple can choose a unique message.

## Boundaries & Constraints

**Always:** Store only a manually adjusted message. Run the same comparison when an override is cleared or a household is created, including the seed command. Keep creation and message edits in transactions. Let helpers view the current message and restrict writes to the couple.

</frozen-after-approval>

## Code Map

- `wedding/rules/households.py` owns message derivation from the invitation names. The optional override is the only additional input.
- `wedding/models.py`, `wedding/migrations/`, and `wedding/services/payment_messages.py` store and validate adjustments.
- `wedding/services/households.py:create_household` is the common creation path used by the seed command and available to Story 6.4.
- `dashboard/payment_messages.py` and `dashboard/templates/dashboard/payment_message.html` implement A10 in the existing admin frame. The payment detail page links to the editor for the couple.
- `guests/status_views.py:_sent_money` supplies the guest payment message to the payment details page.

## Tasks & Acceptance

- [x] Given a household's names and no adjustment, the admin detail and guest payment instructions show the same derived message.
- [x] Given a couple account, saving an adjustment updates both pages. Clearing a saved adjustment restores the derived message.
- [x] Given an identical effective message belonging to another household, editing, clearing or creating cannot persist the conflict and the response names the existing household.
- [x] Given a helper, payment details remain readable and posting an edit is refused.
- [x] Verify the services, seed rollback, and normal HTTP entry points with pytest. Check that the migration matches the model.

## Implementation Notes

- The duplicate warning requires choosing a distinct message before saving. This follows FR-71's stated goal of identifying a single household per payment and the unique-message decision in the PRD pre-mortem.
- Comparison uses the literal effective message after trimming the outer whitespace of an adjustment. Saving the default text leaves the override empty so subsequent name changes can still update the derived message.
- The write records a household-scoped submission ID. Replaying an already used ID leaves newer edits intact. Seed reset removes these IDs only for the households it replaces.

## Review Triage Log

- The existing test of 50 unique guest codes created ten households with the same names. Its household names are now distinct, which preserves the code test and keeps it valid under the payment-message rule.
- The first end-to-end run found that the guest receipt referenced an undefined household variable. The receipt now uses the household resolved by the guest actor.

## Verification

- 90 tests passed in the payment-message, household, seed, service-write and architecture modules.
- Ruff and djLint passed. Django detected no pending migration, and an isolated SQLite database migrated and seeded successfully.
- Edge at 393 × 852 with JavaScript disabled passed the named warning, preserved input, save and guest visibility, clear to restore, and helper read-only checks.

## Acceptance review (2026-11-29)

1. [The admin editor](../../dashboard/payment_messages.py) and [guest payment view](../../guests/status_views.py) use the same rule for the effective payment message. [test_payment_messages.py](../../tests/test_payment_messages.py) verifies the derived default and visibility of a couple's override.
2. [The write service](../../wedding/services/payment_messages.py) stores only a distinct manual override and clears it when the couple restores the default. The test checks clearing and submitting the literal derived value. An already-used submission ID leaves a newer edit intact.
3. The shared duplicate check compares effective messages and names the conflicting household. Tests cover collisions with defaults and overrides, retained input, clear and create refusal, and transaction rollback for a conflicting fixture reset. [Household creation and editing](../../wedding/services/households.py) both use the same check.
4. The route and service enforce couple writes. Helper HTTP read and write tests, plus the login and CSRF tests, cover the relevant boundaries.

MT-110 records the mobile browser pass with JavaScript disabled. No new acceptance finding. The sprint record lists this story as `review`. The pre-existing spec frontmatter has `done` from the build.
