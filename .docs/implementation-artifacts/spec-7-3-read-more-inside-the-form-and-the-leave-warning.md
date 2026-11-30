---
title: 'Read more inside the form and the leave warning'
type: 'feature'
created: '2026-11-29'
status: 'done'
---

## Implementation Notes

- Cabin information expands in place with the browser's details element.
- The guest can explicitly leave from every RSVP step and the review page. The modal focuses the stay control. Escape leaves the form intact. Confirming posts to the current step, preserves the entered draft with the current validation rules and returns to the invitation without submitting an RSVP.
- Without JavaScript the exit button submits the same draft-preserving action directly. Step navigation and the privacy button are outside the exit handler.
- The browser provides no reliable distinction between closing a tab and a toolbar reload in its `beforeunload` event. The application uses a dialog for explicit exits to preserve the ordinary reload behavior specified in FR-78.
- Back saves edits before opening the previous step. Leaving a fresh, untouched invitation form skips the dialog and creates no draft. The browser autosaves changes on steps without editable allergy fields to the existing draft cookie. Reload restores completed saves. An immediate reload, an offline request, or the allergy step's unsubmitted edits can still lose this page's latest changes. The allergy step uses an explicit form submission for its draft updates.

## Verification

- An HTTP test posts an incomplete step and checks that the invitation opens and the partial answer stays in the draft.
- Edge at 360 × 560 opened the dialog, focused the stay button, closed it on Escape and preserved the partial answer on exit and return.
- Real iOS Safari and Messenger validation remains open.

## Review 2026-11-29

Gjennomgått mot Story 7.3 i [epics.md](../planning-artifacts/epics.md), i kriterienes rekkefølge.

| AC | Resultat | Grunnlag |
|---|---|---|
| 1. Les mer i skjemaet | Oppfylt | `wedding/rsvp/templates/rsvp/includes/overnight_fields.html` har et innebygd `details` med hytteforklaring. `test_open_overnight` verifiserer markeringen og den dynamiske prisen på samme side. |
| 2. Avgang fra skjema og kontrollside | Delvis oppfylt | `static/js/rsvp-leave.js` åpner dialogen for «Til invitasjonen» ved et eksisterende utkast eller endringer, med fokus på fortsett-knappen. HTTP-testene `test_leaving_step_one_keeps_a_partial_answer_without_sending` og `test_leaving_the_check_page_does_not_send` verifiserer at avgang ikke sender svar. Personvernlenken i fellesbunnen går utenom dialogen, og det finnes ingen nettleserprompt ved lukking av fane. |
| 3. Navigasjon, oppdatering og faktisk mobil | Delvis oppfylt | Tilbake, Fortsett og knappen «Personvern» i samtykkeblokken bruker egne handlinger uten advarsel. Testene `test_back_from_days_preserves_choice_without_completing_the_step`, `test_autosave_keeps_the_draft_through_reload_and_refuses_allergy_fields` og personverntesten dekker lagringsflytene. Siste endringer er utsatt ved oppdatering, og MT-117/118 mangler iOS Safari og Messenger. |

- **P1 – tap av siste allergiopplysninger i kladden.** *(Løst 2026-11-30 i [spec-7-3-no-silent-loss-from-the-form.md](spec-7-3-no-silent-loss-from-the-form.md), commit `e9989ab`.)* I Edge 158 forsvant ny fritekst i allergisteget ved vanlig oppdatering. Personvernlenken i bunnen åpnet også personvernsiden direkte uten dialog eller den samme returadressen som samtykkeblokkens knapp. Andre steg har et vindu på minst 220 ms før autosave startes og kan miste siste endring ved nettfeil. Gjør lagringsstatus og virkningen av avgang tydelig, og verifiser bevaring ved oppdatering og at begge personverninnganger oppfører seg riktig. Eventuell lagring av helsefelt må følge personvernkravene i 7.1 og 7.2.
- **P2 – fanen lukkes uten varsel.** `beforeunload` er utelatt fordi nettleseren ikke pålitelig skiller fanestenging fra verktøylinje-oppdatering. AC 2 og 3 trenger en felles, etterprøvbar regel for dette. Prøv løsningen med fiktive data i iOS Safari og Messenger, og registrer eventuelle nettleserbegrensninger i MT-117/118.

HTTP- og maltestene for relevante steg, personvern og kontrollside bestod. MT-117/118 dokumenterer tidligere bestått eksplisitt avgang og fokus i Edge.
