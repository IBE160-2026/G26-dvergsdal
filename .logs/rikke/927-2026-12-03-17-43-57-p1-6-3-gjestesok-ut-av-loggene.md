# P1 6.3: gjestesøket holdes ute av loggene

## 2026-12-03 kl. 17:43 — Rikke

### Oppgave
Neste P1-punkt i `deferred-work.md`:

> «/bmad-build neste P1-punkt i deferred-work.md: 6.3»

I 6.3-reviewen sto det åpent at navnet paret søker etter på Gjester (`?q=Synne`) havnet i loggen. Det må rettes før brukertesten, også når dataene er fiktive.

### Plan
- `bmad-build` i oneshot-løypa: [spec](../../.docs/implementation-artifacts/spec-6-3-keep-guest-searches-out-of-logs.md).
- Arbeidet ble gjort i egen worktree (`AI'll handle it P1`) på grenen `fix/6-3-sokelogg`.
- Utvide loggfilteret som allerede maskerer lenkekoder, og teste det. Tilgangsloggen hos verten hører til hosting-storyen, som allerede har punktet.

### Resultat
- Commit `7953b7b`.
  - `config/logging_filters.py`: verdien i `?q=` blir `[search]`, også når den står prosentkodet i `?next=` etter en innloggingsomdirigering.
  - `tests/test_log_masking.py`: tester for vanlige og kodede søk, gjentatte `q`, tomt søk og andre parametre, og ende-til-ende gjennom de konfigurerte loggerne.
  - Arkitekturen (AD-15) nevner nå søket. P1-boksen i 6.3-specen er krysset av og lenker til den nye specen.
- **KI-styring:**
  - Claude vurderte å maskere alle verdier i spørrestrengen. Det valgte i stedet å maskere bare `q`, fordi en gjennomgang av `request.GET` viste at alle andre parametre er faste ord som `steg` og `svar=lagret`. De gjør loggen lesbar uten å avsløre noe om gjestene.
  - Claude endret selv markøren fra `[søk]` til `[search]`, slik at den vises riktig i alle konsoll-tegnsett.
- **Review (Blind Hunter, 9 funn):**
  - 6 ble rettet:
    - P1-boksen i 6.3 var ikke krysset av.
    - AD-15 i arkitekturen manglet søket.
    - Lista over faste parametre manglet `fra`, `feil` og `sending`.
    - Testbeskrivelsen lovet mer enn testen beviste.
    - Modulbeskrivelsen nevnte bare lenkekoder.
    - Det manglet en test for gjentatt `q`.
  - 2 var falske: hosting-storyen dekker allerede søkeord i tilgangsloggen, og status og verifisering manglet bare fordi arbeidsflyten ikke var ferdig.
  - 1 ble ført som akseptert hull i specen: dobbeltkodede søk og søk skrevet ut som en dict blir ikke maskert. Ingen av delene lages av appen.
- **Verifisering:**
  - Loggmaskering, adminruting og gjestepersonvern: 160 tester besto. Etter review-rettelsene: 62 av 62 i `test_log_masking.py`.
  - Med det gamle filteret feiler 8 av de nye testene.
  - Ruff er grønn. Hele testpakken kjøres i CI på PR-en.

### Åpne punkter
Ingen nye. Resten av P1 (6.6 og 6.5) står allerede i `issues.md` og `deferred-work.md`.
