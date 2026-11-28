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
