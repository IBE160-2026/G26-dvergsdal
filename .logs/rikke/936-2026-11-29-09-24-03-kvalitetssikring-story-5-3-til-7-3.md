# Kvalitetssikring av Story 5.3–7.3

## 2026-11-29 kl. 09:24 — Rikke

### Oppgave

> er de bra og alt er klart til videre arbied, eller bør det gjennomarbiedes på nytt o kkvalitetssikres?

### Plan

- Kjør hele testpakken på én ren revisjon og gå gjennom kritiske flyter uavhengig.

### Resultat

- Ren revisjon `e32e411` ga 1 893 beståtte tester. Ruff, migreringskontrollen og djLint besto.
- Uavhengig HTTP-reproduksjon fant en kombinasjon av gammel allergifane og nyere utkast som gjenoppretter tilbaketrukket allergi og samtykke ved innsending.
- Edge ved 360 × 560 viste at avgang fra et tomt førstesteg kan opprette et utkast. Nye valg på Dager ble ikke bevart ved Tilbake eller oppdatering.
- Lesegjennomgangen identifiserte også to adminforløp som bør testes. En kontaktendring kan gjenåpne håndtert refusjon, og samtidig fjerning kan gi ulike husstands-ID-er mellom fakta- og navneoppslag.

### Åpne punkter

- Rett sammenfletting av POST og nyere utkast etter tilbaketrekking, og legg til en HTTP-test med to faner.
- Samkjør oppførselen ved avgang, Tilbake og tomme skjema i Story 7.3.
- Gjennomgå gjenåpning av refusjon ved innstillingslagring og konsistent lesing ved samtidig fjerning.
