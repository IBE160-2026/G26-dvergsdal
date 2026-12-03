# P1 6.5: innsendings-id-er etter at en husstand eller person er fjernet

## 2026-12-03 kl. 20:16 — Rikke

### Oppgave

> «/bmad-build neste P1-punkt i deferred-work.md.»

Gruppe A i P1 (personvern og tilgang) hadde ett punkt igjen: DW-58 fra Story 6.5. Hver lagring setter igjen en engangs-id (`Submission`) som peker på det som ble lagret, med et vanlig tall. Når brudeparet fjerner en husstand eller en person, slettes svarene og samtykkene, men id-ene som pekte på dem ble liggende. Ingen regel sa hvilke id-er som skal overleve en fjerning. Tilbakestillingen av testdata gjorde det dessuten annerledes enn fjerningen.

### Plan

- `bmad-build` i full løype, fordi endringen sletter data: [spec](../../.docs/implementation-artifacts/spec-6-5-submissions-after-a-removal.md). Arbeidet ble gjort i en egen worktree (`AI'll handle it 6-5`, grenen `fix/6-5-innsendinger`), siden andre økter kan bruke hovedmappa.
- Claude godkjente specen selv på samme fullmakt som de forrige P1-øktene. Ingenting av dette synes for gjestene eller brudeparet.

### Resultat

- **Regelen:** Id-er som peker på svar og samtykker, slettes i samme transaksjon som dataene. Id-er som stopper et gammelt skjema, beholdes: opprettelse, redigering, fjerning, flytting, lenke, betaling og betalingsmelding. De inneholder bare et tall og et tidspunkt. Primærnøkler gjenbrukes aldri, verken i SQLite eller PostgreSQL, så en id som blir liggende, kan ikke nå nye data. Tilbakestillingen av testdata følger samme regel.
- Commits:
  - `e0efad3`: spec.
  - `e0eca3a`: `forget_data_submissions` i `wedding/services/removals.py`, tilbakestillingen i `wedding/services/testdata.py`, og nye tester i `tests/test_household_removals.py` og `tests/test_seed_testdata.py`.
  - `3a6286c`: specen, et dato-notat under AD-20 i arkitekturen, avkrysning i 6.5-specen og status for DW-58.
- **Feil i prosessen:** Underagenten som skulle implementere, stoppet på et brutt nettverkskall før den hadde endret noe. Claude implementerte specen selv, og det står i specen.
- **KI-styring:** Tre uavhengige reviewere (Blind Hunter, Edge Case Hunter og Verification Gap) kom med 20 funn.
  - Viktigst: en av Claudes egne tester kunne aldri feile. Den skulle vise at et nytt svar ikke får id-en til et slettet svar, men det ble aldri laget noe nytt svar. Testen ble skrevet om til å gjelde samtykker, der den faktisk sjekker noe.
  - Den nye opprydningen av samtykke-id-er som peker på ingenting, hadde ingen test. Testen er lagt til, og den feiler hvis opprydningen fjernes.
  - Docstringen og arkitekturen sa at reset «følger samme regel» og at ekte rader «blir liggende». Det stemte ikke helt, og teksten er rettet.
  - To funn var falske, og to ble avvist med begrunnelse. Ett mulig kappløp mellom sending og fjerning er utsatt i `deferred-work.md`. Alt står i triageloggen i specen.
- **Verifisering:** Hele testpakken: 2044 bestått, 4 PostgreSQL-tester hoppet over lokalt. Ruff og djLint er rene. Mutasjonssjekk: når regelen er slått av, feiler tre fjerningstester. Når opprydningen i reset er fjernet, feiler tre seed-tester, og uten samtykke-opprydningen feiler den nye testen.
- Gruppe A i P1 er dermed ferdig. Neste er gruppe B (svar og betaling), som starter med 4.2.

### Åpne punkter
- Ingen nye for Rikke. Det utsatte kappløpet står i `deferred-work.md`.
