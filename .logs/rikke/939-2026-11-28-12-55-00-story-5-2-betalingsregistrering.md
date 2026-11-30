# Story 5.2 – Paret registrerer betalinger

## 2026-11-28 kl. 12:55 — Rikke

### Oppgave

Fortsette den planlagte storyrekken etter Story 5.1.

### Plan

- Opprette en egen branch for Story 5.2.
- Starte med den eksisterende Epic 5-konteksten og Story 5.2s akseptansekriterier før kode endres.

### Resultat

- Leste Story 5.2, Epic 5-konteksten og sensorveiledningen før implementasjon.
- La til `Payment`, migrering, validerte tjenester for mottatt/refundert betaling og idempotent voiding. Kun brudeparet og systemaktøren kan skrive; refusjon kan ikke overskride aktive mottak.
- La til den minste adminflyten per husstand: registrer, se over, bekreft og angre. Hjelper-POST-er avvises.
- Seed-data laster rapporter og betalinger gjennom tjenestene; reset voider fixture-rader før de fjernes som testdata.
- La til route-/servicetester og MT-107. Uavhengig review fant og rettet manglende eldre-angring med bekreftelse, uspesifisert reset-rekkefølge for refusjoner, kappløp i innsendinger og manglende dekning av helperens ruteavslag og fixture-fakta.
- `ruff`, migreringskontroll, 38 målrettede tester og den endelige fulle testen med 1 771 tester passerer.

### Åpne punkter

- Kjør MT-107 manuelt i nettleser før merge.

## 2026-11-28 kl. 22:46 — Rikke

### Oppgave

> gjør det og alt annet du mener er best for prosjektet

Rikke ba KI følge opp stikkprøven av de siste storyene. Den hadde avdekket at en avvist refusjon eller angring kunne gi 500.

### Plan

- Rette avslaget og sjekke begge feilstiene med rutetester.
- Kjøre MT-107 i Edge med en egen testdatabase og avstemme sprintstatusen.

### Resultat

- I `1e44a52` viser avvist refusjon og angring et fokusert feilvarsel. Testene bekrefter at betalingsdataene står og at refusjonsbeløpet beholdes i skjemaet.
- KI fant også at en URL kunne velge straksangring for en eldre post, og at angremeldingen kunne bli stående under neste avslag. Nå kommer kvitteringene fra økten og vises én gang.
- 75 relevante tester besto. MT-107 besto med Playwright i Edge uten JavaScript på 393 × 852. Sprintfila ble flyttet fra `backlog` til `review`.
- Fullpakken ga 1 773 beståtte tester før siste justering av angremeldingen. De 75 testene og den siste Edge-kjøringen dekket også den justeringen.

### Åpne punkter

- Story 5.3 skal også vise beregnet husstandsstatus i registreringsbekreftelsen. Dette er ført inn i epics.
