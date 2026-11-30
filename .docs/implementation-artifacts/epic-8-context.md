# Epic 8 Context: Cut-first extras

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Epic 8 contains T3 improvements that extend the working guest and admin flows: household membership and personal-link management, phone-recorded consent, price-change impact warnings, wider-screen admin tables, and throttling of unknown link attempts. It is explicitly cut first if the course deadline requires it; unfinished work moves to 2027 with a reason recorded in the PRD.

## Stories

- Story 8.1: Move a guest to another household
- Story 8.2: A new link for one guest
- Story 8.3: The couple registers consent given by phone
- Story 8.4: Warning when prices change after households have answered
- Story 8.5: The admin pages on a PC screen
- Story 8.6: Slow down guessing of link codes

## Requirements & Constraints

- Household and guest records remain editable by the couple; helpers are read-only. Couple-only actions require the appropriate protection tier and explicit confirmation before consequential changes.
- A guest keeps an individual personal link. A link change must affect only that guest, and deactivated codes must never be reissued. Unknown or deactivated links reveal no guest or event details.
- Attendance answers follow household membership. Moving a guest clears their attendance answers, retains person-owned consent and allergy information, and updates derived totals and counts. A household cannot be left empty by a move.
- Payment messages are derived from household names unless overridden. Before a membership change that alters either effective message, detect duplicates on both affected households and explain conflicts.
- Allergy information is sensitive health data. It is stored only with consent; any consent recorded by the couple must retain the person who recorded it, the channel, the exact consent-text version, and time.
- Derived totals, counts, statuses and price-change effects are computed from stored facts through shared rules, never separately reimplemented in views or templates.
- Admin phone layouts remain unchanged when PC-width tables are added. Security throttling slows guessing while preserving valid access from shared networks.

## Technical Decisions

- Django server-rendered monolith, SQLite through the ORM, and vanilla JavaScript only for progressive enhancement.
- Only `wedding/services/` writes data. Each write service uses one transaction, receives an explicit actor, enforces the couple role, and has tests for authorization and relevant cross-record boundaries.
- Household revisions protect against silent overwrites. Bump revisions for membership changes that alter a household's answers or totals.
- Keep link-code resolution centralized. Never write on GET; mask personal codes in logs; do not put them in external URLs.
- Keep rules as pure functions over plain values. Use existing payment-message, total, consent, deadline and throttling rules where applicable.
- HTML forms and POST-redirect-GET are the baseline. Destructive or tier-2 actions need accessible, keyboard-operable confirmation dialogs and safe cancellation.

## UX & Interaction Patterns

- Reuse the established admin frame, cream panels, 44px targets, explicit status labels and phone-first layouts.
- Tier-2 dialogs state the concrete consequence and focus the safe action first; cancellation restores focus, confirmation moves focus to an announced result.
- Wide tables may appear only at PC widths; preserve the existing compact phone rows.

## Cross-Story Dependencies

- Stories 8.1–8.3 build on Story 6.4 household editing, Story 6.5 removal, Story 6.3 guest links, and Epic 7's consent withdrawal rules.
- Story 8.4 extends Story 4.5 settings changes and the shared household-total rule.
- Story 8.6 reuses Story 6.6's shared limiter; valid links must still work after throttling is triggered.
