# Verifikasjon før Story 5.3

## 2026-11-28 kl. 22:54 — Rikke

### Oppgave

> fullfør det. og minske så kontekstvinduet slik at vi er klare til videre bygging

Lukk nettlesertestene og verifiser koden før videre bygging. Samle overleveringen på ett sted.

### Plan

- Kjør MT-104–106 i Edge med Playwright og egne databaser med fiktive data.
- Kjør hele testpakken, lint og migreringskontroll på den gjeldende appkoden.

### Resultat

- MT-104–106 besto. Testscriptet for MT-104 ble rettet til å svare for begge i den ubesvarte husstanden. [Testplanen](../../docs/manual-test-plan.md) er oppdatert i `b4c7c85`.
- Alle 1 773 tester besto på appkoden som inneholder den siste rettelsen av angremeldingen. Ruff og migreringskontrollen passerte. Appkoden ble ikke endret i denne økten.
- Branch `codex/story-5-3-payment-status` inneholder Story 5.2 med rettelsene og MT-107. MT-104–107 er lukket i testloggen. Sprintfila har de fire ferdig testede storyene i `review`.

### Åpne punkter

- Story 5.3 er neste. Les [AGENTS.md](../../AGENTS.md), vurderingsgrunnlaget, [Epic 5-konteksten](../../.docs/implementation-artifacts/epic-5-context.md) og Story 5.3 i [epics.md](../../.docs/planning-artifacts/epics.md). Gjenbruk `payment_status` med aktive betalinger og svarstatus. Kontroller betalingslisten, avvik og oversiktstall mot `expected.toml`, og vis beregnet status i registreringsbekreftelsen.
