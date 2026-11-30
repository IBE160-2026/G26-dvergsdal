# Epic 7 Context: Guests understand their privacy and get a finished form

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Complete the guest-facing privacy and RSVP details needed for the T2 course version. Guests should understand how allergy data is handled, be able to withdraw consent, get context without losing their place in the form, and plan the wedding weekend from the Programme and Practical information pages. The full-information story normally uses final copy from the couple; this build may retain clearly marked square-bracket placeholders for facts that are not yet known, as explicitly requested by Rikke. Those placeholders must be visible as honest missing-information markers, never guessed facts.

## Stories

- Story 7.1: The privacy page
- Story 7.2: Withdraw consent
- Story 7.3: Read more inside the form and the leave warning
- Story 7.4: The full text of the programme and practical information

## Requirements & Constraints

- Programme covers the weekend day by day, including cabin readiness and checkout, what is optional, what costs money, and what guests should bring. Activities remain informational except the Friday hike RSVP choice.
- Practical information covers the Strandebarm ceremony and its time/address/directions, transport, parking, Hardingasete and cabins, nearby area, dress code, house rules, and packing list.
- Unknown details such as times, addresses, transport, parking, route, clothing guidance, and other couple-specific facts remain explicit `[tid]`, `[adresse]`, or similarly descriptive placeholders. Do not invent specifics or imply a placeholder is confirmed.
- Use best-known times where available and identify open timing questions in the PRD change log. Hardingasete's final schedule is expected in early 2028.
- Preserve privacy: allergy data is health data, stored only with consent, and test/demo artifacts use fictional guests only.
- Retain phone-first reflow with no horizontal scroll at 360×560, 320×568, and 180×320. Record the check in `docs/manual-test-plan.md`.

## Technical Decisions

- Server-rendered Django monolith; all core content and navigation work without JavaScript.
- In the course version, info-page copy lives in templates, not the database. Editable plain-text fields are deferred to 2027. Keep image choice, content order, and layout in code.
- Guest paths remain under `/<code>/`; programme `/program/`, practical `/praktisk/`, privacy `/personvern/`. Guest links and personal data must not leak through outbound links or logs.
- Use escaped template text. Do not add arbitrary HTML/Markdown content fields.

## UX & Interaction Patterns

- Reuse the approved cream paper sheets on olive green, EB Garamond body typography, existing page frame, and mobile-first single column.
- Info pages start with a back link, then compact `nav` labelled «Hopp til» when sections exist, then sections in reading order and a bottom back link. Each target is keyboard-focusable and remains visible below the sticky nav; use the established HTML scroll padding behavior.
- The programme has one ordered list per day; times use `<time>`, icons are decorative, and alternating event placement is CSS only. Put «Godt å vite» under each day.
- The practical page sections stay in this order: Vielsen, Hardingasete og hyttene, Hvordan komme seg dit, Husregler, Antrekk, Ta med, Området rundt. A map link is allowed only when its destination address exists; use an outlined button, `rel="noreferrer"`, and the privacy disclosure required for the external map service.
- Keep bracketed unknowns legible and explicit in the same warm, plain Norwegian voice. Never use color alone to communicate meaning.

## Cross-Story Dependencies

- Story 7.2 builds on consent storage and withdrawal rules from Story 2.6b and uses seeded fictional data plus expected-results checks from Stories 1.3 and 3.5.
- Story 7.3 extends the shared RSVP form from Epic 2 and relies on the existing signed draft behavior.
- Story 7.4 fills page shells created in Stories 1.6 and 1.7 and must keep text in agreement with the RSVP day descriptions and prices configured by Story 4.5.
- The user explicitly authorizes marked placeholders for missing details, superseding Story 7.4's original no-placeholder assertion; update that story's acceptance criteria and PRD change log to document this scoped deviation.
