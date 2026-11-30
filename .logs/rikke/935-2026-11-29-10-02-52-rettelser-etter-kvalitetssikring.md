# Rettelser etter kvalitetssikring

## 2026-11-29 kl. 10:02 — Rikke

### Oppgave

> fiks opp i det

> Fortsett

### Plan

- Gjenskap feilene fra gjennomgangen. Rett og test samtykke, skjemanavigasjon og adminlesing.

### Resultat

- eb0665a filtrerer eldre allergifelt ved tilbaketrekking og beholder øvrige personers verdier. En HTTP-test med nyere utkast og gammel fane kontrollerer den endelige innsendingen.
- Samme commit gjør at Tilbake bevarer nye valg og at tom avgang ikke oppretter utkast. Edge fant at et skjemafelt skygget for JavaScript-egenskapen for innsendingens adresse. Etter rettingen besto tom avgang, oppdatering etter autosvar og Tilbake ved 360 × 560.
- c48cbd2 bruker faktisk prisendring for refusjonsoppfølging. Kontaktendring lar en håndtert refusjon ligge. Adminlistene bygger radene i en felles lesetransaksjon.
- Hele testpakken besto på ren revisjon eb0665a, 1 911 tester. Ruff, djLint og migreringskontrollen besto.

### Åpne punkter

- MT-117 og MT-118 gjenstår på iOS Safari og Messenger. Umiddelbar oppdatering før et autosvar kan fortsatt miste siste valg. Allergisteget lagres ved en uttrykkelig skjemahandling.
