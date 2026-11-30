# Epic 7 Context: Guests understand their privacy and get a finished form

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Finish the guest side of the T2 course version so guests can trust the invitation with their information and plan the weekend. Guests read a plain-Norwegian privacy page, withdraw allergy consent for a household member at any time (also after the deadline), open "Les mer" inside a form step without leaving it, and are warned before leaving an unsent answer. The Programme and Practical information pages get their full text. Facts the couple has not yet supplied stay as visible square-bracket placeholders. Rikke authorised this on 2026-11-29. The placeholders mark missing facts honestly and must never pass as guessed facts.

## Stories

- Story 7.1: The privacy page
- Story 7.2: Withdraw consent
- Story 7.3: "Read more" inside the form and the leave warning
- Story 7.4: The full text of the programme and practical information

## Requirements & Constraints

- **Privacy page content:** what is collected and why (including the phone numbers and emails the couple enters), that Rikke and Valdemar are joint controllers, the legal basis per kind of data, who sees it, when it is deleted (by 31 August 2028, emailed copies included), the guest's rights (withdrawal, complaint to Datatilsynet) and how to contact the couple. Legal bases: legitimate interest for names, households, links, contact details, answers and payments. Explicit consent (Art. 9(2)(a)) for allergies, including «Ingen allergier eller matbehov». Legal obligation to prove consent (Art. 7(1)) for consent records. Allergy names and needs also go to Hardingasete's kitchen.
- **Linked from:** the footer of every guest page, under the sheet on the private-invitation page, and the consent block. Without a valid link the page shows only the general parts, with no names and no withdrawal list. The page must also say that the map link leaves the site for an external service.
- **Withdrawal:** available through the personal link at any time, never blocked by the deadline lock. It deletes that person's allergy data and marks the household «Endret».
- **Leave warning:** it shows only when an in-page link leaves the form or check page with an unsent answer. «Fortsett», «Tilbake», reload and «Personvern» from the consent block never trigger it, because the draft is kept on the phone.
- **Full text:** the programme goes day by day (when cabins are ready and must be empty, what costs money, what to bring, all voluntary; rebus, sauna/hot tub and yoga are information only). Practical information covers the ceremony in Strandebarm kirke, transport, parking, venue and cabins, the area, dress code, house rules and the packing list. Use the best-known times, and list open items in the PRD change log. Hardingasete's final times come in early 2028.
- **Placeholders:** a test fails if any guest page contains an editorial `[? ...]` marker. Descriptive placeholders such as `[tid]` or «[stilling]» are allowed only for facts the couple has not supplied.
- **Data and layout:** only fictional data goes in the repo, tests, screenshots and AI tools. There is no horizontal scroll at 360×560, 320×568 and 180×320. Record the checks in the manual test plan, including the leave warning on iOS Safari and in Messenger's in-app browser.

## Technical Decisions

- This is a server-rendered Django monolith, and core content works without JavaScript. Info-page text lives in templates, not the database.
- Only `wedding/services/` writes, with one `transaction.atomic()` per service and an explicit actor. `withdraw_consent` deletes the person's `Allergy` row and appends a `Consent` row with event `withdrawn`. It also bumps `Household.revision` and calls the single `mark_changed` helper. It must refuse a person id from another household, and a test must prove the refusal.
- Allergy state follows one rule, with three admin states. *Ingen allergiopplysninger lagret* deliberately covers not answered, refused and withdrawn. A draft never carries consent «Ja» across a revision change, so an old draft can never re-store a withdrawn allergy.
- The deadline is decided by one function in Oslo time. It locks only guest sends that change answer content. Withdrawal is never locked.
- There is one RSVP form in `wedding/rsvp/`. "Les mer" is a native `<details>` element. The draft is the signed `rsvp_draft` cookie. «Personvern» in the consent block is a button that saves the step to the draft without validating it, then opens the privacy page. «Tilbake» returns to the same step, or to the check page when the guest came from there.
- Guest pages never leak the link. Outbound links such as the map button use `rel="noreferrer"`. Templates escape all text, and there are no HTML or Markdown content fields.
- The test seed applies the withdrawn consent from `seed.toml` through `withdraw_consent`, and the expected-results tests assert that household.

## UX & Interaction Patterns

- The privacy page uses the info-page frame (UX-DR31) with these sections in order: Hva vi lagrer, og hvorfor · Hvem som ser det · Når det slettes · Rettighetene dine · Trekke samtykket.
- **Withdrawal list (UX-DR32),** on the privacy page and beside the allergies in the answer view. Each person with consent-based data gets «Trekk samtykket for <navn>». A person with nothing stored gets «Ingen allergiopplysninger lagret.» The dialog is «Trekke samtykket for <navn>?», with «Avbryt» focused and «Slett allergiopplysningene». Afterwards the page confirms with «Allergiopplysningene til <navn> er slettet.»
- **Leave dialog (UX-DR27):** «Svaret er ikke sendt ennå. Det du har fylt ut, er tatt vare på på denne telefonen.» It has two buttons, «Bli og fullfør svaret» and «Gå uten å sende».
- **"Les mer" (UX-DR22)** expands in place, for example «Les mer om hyttene».
- **Info pages:** a back link, a «Hopp til» nav, sections in reading order and a bottom back link. The map button is outlined, «Åpne veibeskrivelse i kart», and searches by the venue name until the street address is confirmed.
- **Visual style:** keep the cream paper sheets on olive green, EB Garamond, a single column and the warm plain-Norwegian voice. Colour is never the only signal.

## Cross-Story Dependencies

- Story 7.1's consent-block button and return path build on the allergy step (Story 2.4) and the draft cookie (Story 2.9). Story 7.2 renders its withdrawal list on the 7.1 page.
- Story 7.2 relies on consent storage (2.6b), revision checks (4.2), the «Endret» marker (4.1), the deadline lock (4.3), the admin allergy states (Epic 3), and the seed and expected-results list (1.3, 3.5).
- Story 7.3 extends the shared RSVP form (Epic 2) and the draft (2.9).
- Story 7.4 fills the page shells from Stories 1.6 and 1.7. Its text must agree with the RSVP day descriptions and prices (4.5). The map-link disclosure goes on the 7.1 page.
