# Status- og innleveringsklarhet

## 2026-12-15 kl. 12:41 — Rikke

### Oppgave

Rikke ba: «hva gjenstår? Gjør en grundig vurdring og gjennomgang». Etterpå presiserte hun: «jeg har last og fikset på refleksjonsnotatet. Gjør det du kan for å ferdigstille, og si akkurat hva jeg skal gjøre». Hun bekreftet dermed selv at refleksjonsnotatet er lest og rettet.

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
- Fant at Epic 2-retrospektivens skjermleserkrav for feiloppsummeringen ikke hadde et dokumentert menneskelig resultat, selv om den brede oppgaven var lukket. La til MT-161 med NVDA/VoiceOver-steg; MT-137 og MT-138 står også åpne.
- Oppdaterte `deferred-work.md` og runde-tre-spesifikasjonen: 450 KB-budsjettet er 407 KB og sakte-4G LCP er 2,60 s, mens 340 × 568-arket og kontrastregresjonstest for `treskilt.jpg` står som egne punkter.
- Første statuskontroll viste `origin/main` på `7891c40` og arbeidsgrenen `codex/refleksjonsrapport` 17 commits bak. Etter innhenting av siste `origin/main` (`6bbcfb0`) fortsatte arbeidet på `codex/finalize-submission-2026-12-15`.
- Dokumentasjonsavstemmingen er i commit `129dff0` (`Avstem innleverings- og lanseringsstatus`): README, manual test plan, PRD-alignment, pretest/hosting, deferred work, sprint status og KI-styringsindeksen. Commits for sesjonsloggen og `issues.md` holdes separat.
- Ingen produktkode ble endret. Ingen testpakke eller live-tjeneste ble kjørt; `git diff --check` bestod.
- Etter dokumentasjonscommiten ble PR #172 merget til `main` som `9828741`; alle fire CI-jobbene var grønne. Sluttkontrollen fant én utdatert parentes i en eldre, lukket issue om README-notatet for Story 7.2; den ble rettet i en egen dokumentasjonscommit.

### Åpne punkter

- Rikke kjører MT-137 og MT-138 på bla-ned-pila, og MT-161 med NVDA/VoiceOver på svarskjemaets feiloppsummering. Stegene står i `docs/manual-test-plan.md` og `issues.md`.
- Ta stilling til visnings-/vedlikeholdspunktene i `issues.md`: arket går under kanten ved 340 × 568, `treskilt.jpg` mangler en automatisk kontrastregresjonstest, og `/favicon.ico` og `/apple-touch-icon.png` gir 404. Favicon må løses uten at seglet vises på G1; ingen designendring er gjort uten Rikkes valg.
- Før ekte gjester i 2027: ta ekstern sikkerhetskopi og øv på restore; kontroller at produksjonen ikke har testdata/plassholdere, kjør og fjern et syntetisk RSVP og sjekk `csrftoken`-attributtet `Secure`; avtal databehandling, oppbevaring/sletting og varsling om feil; bestem hyttepris og endelig svarfrist når Hardingasete sender tallene; og oppgrader Django 6.1 til 6.2 LTS. Detaljene står i `issues.md` og hosting-storyen.
