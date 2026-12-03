# P1 4.2: konfliktmeldingen og revisjonen på alle steg

## 2026-12-03 kl. 21:13 — Rikke

### Oppgave

> «/bmad-build neste P1-punkt i deferred-work.md»

Gruppe A i P1 var ferdig, så neste var gruppe B (svar og betaling), som starter med Story 4.2. Den hadde to åpne punkter:

- **DW-56:** Når et svar ikke ble sendt fordi husstanden var endret, sa meldingen alltid «Arild sendte et svar … etter at du begynte». Men fem andre handlinger endrer også husstanden: å trekke samtykke, et samtykke brudeparet registrerer, en ny gjest, en flytting og en fjerning. Meldingen kunne derfor gi Arild skylden for noe han ikke hadde gjort.
- **DW-87:** Bare allergisteget husket hvilken revisjon skjemaet ble åpnet på. Mistet gjesten informasjonskapselen midt i skjemaet, kunne svaret hennes overskrive et nyere svar fra en annen i husstanden uten noen melding.

### Plan

- `bmad-build` i full løype, fordi endringen trenger en migrering: [spec](../../.docs/implementation-artifacts/spec-4-2-conflict-cause-and-lost-cookie.md). Arbeidet ble gjort i en egen worktree (`AI'll handle it 4-2`, grenen `fix/4-2-revisjon`).
- Claude godkjente specen selv på samme fullmakt som de forrige P1-øktene. Brukerne merker bare at én setning nå blir riktig.

### Resultat

- **Regelen:** Det lagrede svaret husker hvilken revisjon sendingen ga husstanden (`HouseholdAnswer.revision`, migrering `0025`). Meldingen nevner den som sendte, og når, bare hvis det fortsatt er husstandens revisjon, altså når sendingen var den siste endringen. Ellers sier den «husstanden er endret etter at du begynte». Svar som ble sendt før migreringen, får alltid den generelle setningen, fordi en gjetning kunne gitt feil person skylden. Den egne spørringen for flyttinger er fjernet.
- **Revisjonen på alle steg:** Alle steg med et utkast har nå det skjulte feltet `revisjon`, også når utkastet kommer fra informasjonskapselen. Det gjelder også når et steg vises på nytt etter en CSRF-feil.
- Commits:
  - `358530f`: spec.
  - `32635d5`: feltet, migreringen, `send_answer`, `conflict_notice`, stegene og testene (implementert av en underagent).
  - `4222bb9`: rettelser etter gjennomgangen.
  - `aa5d62a`: specen, AD-9 i arkitekturen, 4.2-specen og status for DW-56 og DW-87.
- **KI-styring:** Tre uavhengige reviewere (Blind Hunter, Edge Case Hunter og Verification Gap) ga 15 funn.
  - Viktigst: den første setningen ga ikke lenger Arild skylden, men linjene under gjorde det fortsatt («Arild sendte hytte hele helgen», «du og Arild har ulike opplysninger om allergier»). Etter en tilbaketrekking ga allergilinjen altså Arild skylden for noe han ikke gjorde. Claude hadde selv skrevet i specen at linjene skulle beholde ordlyden, og underagentens test sjekket nettopp den feilen. Claude endret specen og valgte ny ordlyd uten avsender: «svaret som er lagret, sier …» og «allergier og matbehov er ikke de samme som i svaret som er lagret».
  - En husstand som ble fjernet mens meldingen ble laget, ga en feil (500). Det er rettet.
  - Testen for at en ny sending etter en annen endring igjen nevner avsenderen, manglet. Den er lagt til.
  - Ett mulig kappløp i `send_answer`, som fantes fra før, er utsatt i `deferred-work.md`. To funn var falske og ti ble avvist med begrunnelse. Alt står i triageloggen i specen.
  - Underagenten sjekket at de tre nye testene for informasjonskapselen feiler mot den gamle koden.
- **Verifisering:** Hele testpakken: 2059 bestått, 4 PostgreSQL-tester hoppet over lokalt. Ruff, djLint og `makemigrations --check` er rene.
- Neste i gruppe B er 4.5 og 8.4 (gamle priser og innstillinger i forhåndsvisningen).

### Åpne punkter
- **Rikke:** kjør `uv run manage.py migrate` mot Neon, slik README viser under publisering. Vercel kjører ikke migreringer selv, og uten migrering `0025` får nettsiden feil ved alt som leser svarene. Rikke har gjort det samme kveld. Det utsatte kappløpet står i `deferred-work.md`.
