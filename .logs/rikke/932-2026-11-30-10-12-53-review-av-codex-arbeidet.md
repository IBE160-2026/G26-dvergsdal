# Review av Codex-arbeidet

## 2026-11-30 kl. 10:12 — Rikke

### Oppgave

> «mens du var tom for usage har en annen AI bygget resten av storiene. […] Har du tilgang til alt det?»
> «ser bra ut, men start med en review og ta en vurdering på om det er bra nok eller om vi skal bygge alt på nytt»

Claude fikk ikke kjøre mens bruksgrensen var nådd, så Codex (OpenAI) bygde story 4.3–8.6 den 28. og 29. november. Story 4.2 (PR #56) ble laget av Claude 27. november. Rikke ville vite om arbeidet holder mål, eller om alt skal bygges på nytt.

### Plan

- Kartlegge hvor arbeidet ligger: grener, worktrees og forholdet til `main` og GitHub.
- Kjøre hele kvalitetskjeden fra README: `pytest`, `ruff check`, `ruff format --check`, `djlint --check` og migrasjonssjekk.
- Kontrollere prosessporene mot sensorveiledningens kriterium 1: specs, sesjonslogger, commit-størrelser og issues.md.
- Stikkprøve koden: filstørrelser, rester etter KI-forsøk, løse filer, `wedding/services/payments.py` og `wedding/services/rate_limits.py`.

### Resultat

**Vurdering: arbeidet beholdes. Det bygges ikke på nytt.** Kvaliteten er høy. Å bygge på nytt ville slettet prosessporene (kriterium 1, 30 %) uten å gi bedre kode.

Funn:

- Grenen `codex/story-8-1-move-guest` har 87 commits som ikke er på `main`: 6 fra 27.11., 34 fra 28.11. og 47 fra 29.11. Den inneholder også 4.2 og 4.3. Grenen finnes bare lokalt og er ikke pushet. `main` på GitHub slutter ved story 4.1, og PR #56 (4.2) står fortsatt åpen.
- Worktreet `AI'll handle it QA 4.4-4.5` står på `28c4425` («Logg: story-4-5-innstillinger»). Det er ikke en egen kopi, men en del av samme repo.
- Tester: `uv run pytest` ga 1949 bestått på 4 min 11 s. `ruff check` og `djlint --check` var rene, og `makemigrations --check` viste ingen endringer.
- Seks filer feiler `ruff format --check`, blant annet `wedding/migrations/0011_alter_submission_kind.py`. Avviket var allerede kjent og står i issues.md.
- Prosess: alle stories fra 4.4 til 8.6 har en spec i `.docs/implementation-artifacts/`, en sesjonslogg med ordrett prompt og reviewtriage (godtatte og avviste funn) og manuelle tester (MT-104 og utover, kjørt med Playwright i Edge). Sprint-status og issues.md er oppdatert. De fleste commits er små og avgrensede. Den største er refaktoreringen `1bb1342` med 1131 nye linjer, og den er begrunnet i storyen.
- Kode: ingen TODO-er, `print`, utkommentert kode eller løse filer i rotmappen, og verken `db.sqlite3` eller `.env` er sporet. Betalingstjenesten bruker transaksjoner, låser rader og lagrer én gangs innsendings-ID-er slik at et gjentatt skjema ikke registrerer samme betaling to ganger. Rate-limiteren lagrer koder og adresser som HMAC i stedet for i klartekst. Sentrale filer holder seg under rundt 800 linjer.
- Svakheter:
  1. Ingen dokumenter sier at Codex gjorde arbeidet. Loggene skriver som om det var samme agent. Det svekker sporbar KI-bruk og er viktig for refleksjonsrapporten (del 2).
  2. Commit-meldingene blander norsk og engelsk.
  3. Alle 23 stories står som `review`. Rikke har ikke godkjent noen av dem.
  4. Arbeidet ligger på én lang gren uten PR-er. Tidligere fikk hver story sin egen PR.
- Begrensning: dette var en stikkprøve, ikke en linje-for-linje-gjennomgang av alle 16 700 linjene. Codex kjørte selv review per story, og det finnes en samlet review fra 29.11. (`933-…`).

Det ble ikke endret noen kode i denne økten.

**Oppfølging samme dag** (Rikke: «kjør på»): Historikken var lineær, så den ble delt ved grensene mellom epicene, og hver epic fikk sin egen gren og PR. PR-ene bygger på hverandre, så hver av dem viser bare sin egen epic. Alle grenene er pushet:

| PR | Gren | Base | Siste commit |
|---|---|---|---|
| #56 (fantes fra før) | `feat/4-2-ingen-svar-overskrives` | `main` | `3452904` |
| #57 | `epic/4-endre-svar-til-fristen` | #56 | `28c4425` |
| #58 | `epic/5-betaling` | #57 | `bb7a38e` |
| #59 | `epic/6-gjesteliste-og-oppfolging` | #58 | `fae1ecf` |
| #60 | `epic/7-personvern-og-ferdig-skjema` | #59 | `9b9d073` |
| #61 | `epic/8-ekstra` | #60 | toppen |

Hver PR-beskrivelse sier at Codex bygde koden og lenker til denne loggen. Ingen PR er merget, fordi storiene venter på Rikkes godkjenning. Videre arbeid fortsetter på `epic/8-ekstra`. Den lokale grenen `codex/story-8-1-move-guest` peker på samme commit og kan slettes.

**Dokumentasjon av verktøybyttet** (Rikke: «ja»): Under arbeidet viste git-historikken at Claude laget story 4.2 (PR #56) 27. november. Codex begynte med 4.3 den 28. november. Reviewen over hadde regnet 4.2 med til Codex, og det er rettet. Commit `959b8e2`:
- `.logs/rikke/README.md` har fått avsnittet «KI-verktøy», en tabell over hvilket verktøy som laget hva, og et nytt eksempel øverst i lista over styring av KI.
- `README.md` lenker til tabellen under Dokumentasjon.
- Beskrivelsene i PR #57–#61 er rettet til «28. og 29. november».


**Godkjenning og merge** (Rikke: «jeg godkjenner storiene. må jeg gjøre noe mer, eller holder det at jeg sier det?»): Det holder å si det, og sitatet over er godkjenningen.
- `af26923`: de seks filene som ikke var formatert, er formatert. Det lukker formatpunktet fra Story 1.1.
- `1553e1c`: story 4.4–8.6 og epic 4–8 er satt til `done` i sprint-status og specene. Story 7.4 er done, men fakta om programtider, adresse og transport er fortsatt åpne i issues.md.
- **Funn i Codex-arbeidet:** CI på PR-kjeden viste at mellomtilstandene var røde. Det feilet formatering i #57–#60 og tester i #58 og #59: `test_the_submission_model` og `test_the_frame_is_on_every_admin_page_for_a_logged_in_admin`. Codex hadde lagt til nye `Submission`-typer og et skript i adminrammen uten å oppdatere testene. Etter 5.5 ble bare 90 målrettede tester kjørt, og forventningene ble først rettet i `acdd6f1` (epic 7). Toppen var grønn. Forklaringen ble lagt som kommentar på #57–#60. En første versjon av kommentaren påsto at Codex-loggene rapporterte grønne fulle kjøringer. Det stemte ikke med logg 937 og ble rettet.
- PR-ene ble merget ovenfra og ned (#61 → #57 inn i hver sin base), slik at `main` bare fikk den grønne sluttilstanden. #56 ble merget til `main` (`160b0c1`) etter grønn CI på hele kjeden.
- Kontroll: CI var grønn på #61 og på #56 med hele kjeden (99 commits).

### Åpne punkter

- Oppdater README-beskrivelsen av testdata etter Story 7.2. Dette er resten av formatpunktet fra 29.11.
