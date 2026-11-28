# Epic 6 Context: The couple manages the guest list and follows up

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Give the couple a dependable admin workspace for following up invitations, finding and contacting guests, and maintaining households. Helpers see the same planning information in read-only form. Login throttling protects the workspace.

## Stories

- Story 6.1: Helpers see everything and change nothing
- Story 6.2: "Needs attention" at the top
- Story 6.3: Find a guest and copy their link
- Story 6.4: Add and edit households
- Story 6.5: Remove a household or a person
- Story 6.6: Slow down repeated login attempts

## Requirements & Constraints

Both roles can see answers, payment positions, and stored allergy information. The couple alone can change data and see invitation link codes. Put actionable cases on Oversikt: missing answers, guests coming without stored allergy information, payment-report discrepancies, refunds owed and changed answers. Include an over-total guest report even before money is registered. A fresh event must appear even if a previous event for the same person or household was handled.

Searching by part of a guest name ignores case for Norwegian letters too. Each household has up to eight people and provides the answers, contact details and payment status for the group. New people start unanswered. Removing the last person requires removing the household. Before removal, check for active payments. Preserve the attribution of answers or consent records that remain when their author is removed.

## Technical Decisions

All admin mutations check `require_couple` in services. Helpers receive no invitation codes in rendered pages. Build attention items from domain rules, with one kind, subject and event time each. Persist handled timestamps and compare them to current event times. Reuse the existing answer and payment rules. Raising the revision when members change protects open RSVP drafts. Use a shared database-cache limiter for repeated failed sign-ins, with separate budgets for username and address, so the link resolver can later reuse the same mechanism.

## UX & Interaction Patterns

Place the helper's read-only explanation immediately under the Admin nav. Show values as text and omit mutation controls. Keep the first two attention items visible alongside answer progress on the small reference screen, with a link to the rest. Marking an item changes it in place and moves focus to an untimed undo. Provide clear empty states, selectable fallback text if the clipboard fails, and tappable contact details. Preserve form input and focus when validation fails, and announce save or removal outcomes. Edits with consequences use a preview; removal requires the user to type FJERN.

## Cross-Story Dependencies

The Overview, Gjester and allergy pages are built in Epic 3. The current answer and changed marker come from Epic 4. Epic 5 supplies payment status, discrepancies and adjusted payment messages. Check effective payment-message uniqueness during household changes. Story 6.3 makes the household page the destination for household count rows and links it to the shared answer form and payment history. Extend the helper tests as later stories introduce services or navigation.
