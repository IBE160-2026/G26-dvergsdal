# Status- og innleveringsklarhet

## 2026-12-15 kl. 12:41 — Rikke

### Oppgave

Rikke ba: «hva gjenstår? Gjør en grundig vurdring og gjennomgang». Etterpå presiserte hun: «jeg har last og fikset på refleksjonsnotatet. Gjør det du kan for å ferdigstille, og si akkurat hva jeg skal gjøre». Hun bekreftet dermed selv at refleksjonsnotatet er lest og rettet. Senere svarte hun ordrett:

> 1. godkjent
> 2. godkjent
> 3. godkjent
> 4. gjør det du
> 5. godkjenner

Hun bekreftet de tre kontrollene, ba meg føre dem inn i testplanen, og godtok de kjente begrensningene for innleveringen.

Rikke presiserte senere:

> chrome  på iphone.
> i en nettleser uten støtte for scroll-drevne animasjoner er godkjent

Hun la til:

> Iphone 13, iOS versjoen før 27.3. Chrome

### Plan

- Lese sensorveiledningen, `AGENTS.md`, `CLAUDE.md` og sesjonsloggkravet.
- Sammenholde README, issues, sprintstatus, utsatt arbeid, siste PRD-gjennomgang og manuell testplan.
- Kontrollere om arbeidsgrenen viser siste leverte tilstand, og skille innleveringsarbeid fra senere produksjonsarbeid.
- Lukke refleksjonsnotatpunktet etter Rikkes bekreftelse, rette utdaterte statusnotater og bare krysse av handlinger når kildebelegg finnes.
- Lage konkrete steg for manglende menneskekontroller og skille før-innlevering fra før-ekte-gjester.

### Resultat

- Sensorveiledningens sju kriterier er brukt som ramme. Alle åtte epics står som ferdige, og PRD-til-implementering-gjennomgangen fant ingen gjenværende kravsporingsmismatch for kursversjonen.
- Site review 2026-12-13 dokumenterer en ren installasjon etter README, 96 sidevisninger i fire bredder, 48 axe-kjøringer uten funn, tastatur- og RSVP-gjennomgang og 2 437 beståtte tester med 4 hoppet over. Dette er tidligere dokumentasjon; testpakken ble ikke kjørt i denne økten.
- Manuell testplan viser at MT-158 (praktiske fakta), MT-159 (opplevd hastighet) og MT-160 (du-form for Eva) er bestått. MT-160 er nå tatt inn i PRD-til-implementering-gjennomgangen.
- Rikke bekreftet at hun selv har lest og rettet refleksjonsnotatet. Punktet er lukket uten at KI åpnet eller skrev om refleksjonen hennes.
- README-statusen er datert 15. desember og skiller gjenværende innleveringskontroller fra arbeid før ekte gjester. PRD-gjennomgangen, pretest-/hostingbeskrivelsene og sprintens retrospektive handlingspunkter er oppdatert mot testplan, logger og utsatt arbeid.
- Fant at Epic 2-retrospektivens skjermleserkrav for feiloppsummeringen ikke hadde et dokumentert menneskelig resultat, selv om den brede oppgaven var lukket. La til MT-161 med NVDA/VoiceOver-steg; på det tidspunktet sto også oppfølgingene i MT-137 og MT-138 åpne.
- Oppdaterte `deferred-work.md` og runde-tre-spesifikasjonen: 450 KB-budsjettet er 407 KB og sakte-4G LCP er 2,60 s, mens 340 × 568-arket og kontrastregresjonstest for `treskilt.jpg` står som egne punkter.
- Første statuskontroll viste `origin/main` på `7891c40` og arbeidsgrenen `codex/refleksjonsrapport` 17 commits bak. Etter innhenting av siste `origin/main` (`6bbcfb0`) fortsatte arbeidet på `codex/finalize-submission-2026-12-15`.
- Dokumentasjonsavstemmingen er i commit `129dff0` (`Avstem innleverings- og lanseringsstatus`): README, manual test plan, PRD-alignment, pretest/hosting, deferred work, sprint status og KI-styringsindeksen. Commits for sesjonsloggen og `issues.md` holdes separat.
- Ingen produktkode ble endret. KI kjørte ingen testpakke eller live-tjeneste; `git diff --check` bestod.
- Etter dokumentasjonscommiten ble PR #172 merget til `main` som `9828741`; alle fire CI-jobbene var grønne. Sluttkontrollen fant én utdatert parentes i en eldre, lukket issue om README-notatet for Story 7.2; den ble rettet i en egen dokumentasjonscommit.
- Rikke bekreftet MT-137, MT-138 og MT-161 som «godkjent» og presiserte at MT-138 ble kjørt i Chrome på iPhone 13 med en iOS-versjon før 27.3. Hun godkjente også fallback-kontrollen i en nettleser uten støtte for scroll-drevne animasjoner. Resultatene ble registrert i testplanen; eksakt iOS-versjon, nettleserversjon for fallback, skjermleser for MT-137/161 og detaljerte observasjoner ble ikke oppgitt. KI observerte ikke testene selv.
- Rikke godtok 340 × 568-arket under folden, manglende kontrastregresjonstest og 404 for favicon/hjemskjermikon som kjente begrensninger for innleveringen. README, `issues.md` og utsatt arbeid oppgir at de ikke ble rettet.
- Avstemmingen etter Rikkes bekreftelse er i dokumentasjonscommit `42ddaf2`: testplan, README, PRD-til-implementering-gjennomgang, pretest-/pilspesifikasjoner, sprintstatus, deferred work og KI-styringsindeks.
- Rikke presiserte Chrome på iPhone 13 med iOS-versjonen før 27.3 for MT-138 og godkjente også fallback-kontrollen i en nettleser uten støtte for scroll-drevne animasjoner. Testplanen og PRD-/pretest-/pilspesifikasjonene ble justert i commit `4a080d2`; eksakt iOS-versjon og fallback-nettleser/versjon ble ikke oppgitt.
- MT-138-miljøet ble presisert videre i dokumentasjonscommit `13e8aaa`: iPhone 13, Chrome, iOS før 27.3. Eksakt iOS-versjon og observasjoner er fremdeles ikke oppgitt.
- PR #173 rettet den foreldede Story 7.2-parentesen og ble merget som `89ac4c0`; alle fire CI-jobbene bestod.
- Sluttkontroll 2026-12-15 kl. 14:56 på `main` (`03e0ad9`): `uv run pytest` ga 2 437 bestått og 4 forventet hoppet over på 295,26 sekunder; `ruff check`, `ruff format --check` og `djlint --check .` bestod. GitHub Actions for `03e0ad9` fullførte med grønt resultat, og sensordemoens forside og Monas testlenke svarte 200.
- Repoet var rent før loggføringen. `.env.local`, lokal SQLite-database og bygge-/testcache er ignorert; `.env.example` er den eneste sporede env-filen. Ingen produktkode eller tester ble endret i sluttkontrollen.

### Åpne punkter

- Før ekte gjester i 2027: ta ekstern sikkerhetskopi og øv på restore; kontroller at produksjonen ikke har testdata/plassholdere, kjør og fjern et syntetisk RSVP og sjekk `csrftoken`-attributtet `Secure`; avtal databehandling, oppbevaring/sletting og varsling om feil; bestem hyttepris og endelig svarfrist når Hardingasete sender tallene; og oppgrader Django 6.1 til 6.2 LTS. Detaljene står i `issues.md` og hosting-storyen.
