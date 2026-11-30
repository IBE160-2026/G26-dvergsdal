# Epic 5 Context: Payments are reported, registered and matched

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Let guests report payments and let the couple register money received or refunded, then derive each household's payment position from those records and current RSVP answers. This gives the couple a reliable way to reconcile what guests say they paid with the amounts the site calculates.

## Stories

- Story 5.1: The guest reports "I have paid"
- Story 5.2: The couple registers money received and refunded
- Story 5.3: Payment status and the payments list
- Story 5.4: The guest sees what remains or will be refunded
- Story 5.5: The couple adjusts a payment message

## Requirements & Constraints

Guest payment reports are optional, use whole kroner, and can be replaced by a later correction. A report records the amount, method (Vipps or bank), optional payer name and timestamp; one current report belongs to each household. Reports remain available after the RSVP deadline. The guest may report only when the household owes money. The site derives totals and payment status from answers, current prices, reports and registered transactions; it does not store derived balances. Payments received or refunded are separate durable records, and undo is represented by voiding, never deletion. Payment messages are per household.

## Technical Decisions

Keep domain decisions in pure functions under `wedding/rules/`, database writes in `wedding/services/`, and read composition in selectors. Guest-facing routes and templates live under `guests/`; schema changes use migrations. Reuse the shared amount parser and money formatting conventions, and enforce whole-kroner non-negative input at the domain boundary as well as in forms. Respect the existing household link authorization and CSRF protections.

## UX & Interaction Patterns

On the receipt/payment details and answered status block, show «Jeg har betalt» only when something is owed. Prefill the amount owed; let the guest choose Vipps or bank and optionally name another payer. After saving, show the reported amount and date in the status block with a clear correction path. Forms need visible labels, field-level errors, retained input and keyboard access; payment details remain selectable text.

## Cross-Story Dependencies

Story 5.1 introduces the current household payment report. Story 5.2 adds registered receipts/refunds. Story 5.3 derives and lists payment status from both kinds of records; Story 5.4 exposes changed balances to guests. Story 5.5 handles household-specific payment messages.
