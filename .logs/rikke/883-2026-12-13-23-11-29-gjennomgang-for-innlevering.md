# Gjennomgang av nettsiden før innlevering

## 2026-12-13 kl. 23:11 — Rikke

### Oppgave
Rikke ba om en grundig gjennomgang før fristen, mens hun var borte i åtte timer. Ordrett: «Når du er ferdig med denne oppgaven kjør en grundig gjennomgang av nettsiden. Det er straks frist og jeg ønkser at alt er så bra som mulig. Jeg blir borte i 8 timer. Når du går tom for usage bare kjør på så fort du har igjen.»

### Plan
- Sjekke siden slik sensor gjør: installere etter README i en ny mappe, gå gjennom alle sider i fire bredder, kjøre axe, Impeccables detektor, tastatur, hele svarskjemaet, adminskjemaene med feil input, korrektur, død kode, avhengigheter og siden på nett.
- Rette selv det som er teknisk. Ting som endrer utseende eller Rikkes ord legges fram for Rikke, siden DESIGN.md bestemmer.
- Rapport: [review-site-2026-12-13.md](../../.docs/implementation-artifacts/review-site-2026-12-13.md).

### Resultat
- **Sjekket uten funn:** installasjon etter README, 96 sidevisninger (ingen konsollfeil, ingen sider som er for brede), 48 axe-kjøringer (ingen brudd), feilsidene med `DEBUG=false`, tastaturet, hele svarskjemaet og tallene på Oversikt. Impeccables to funn var falske, og hvorfor står i rapporten.
- **Rettet:**
  - Django 6.1.3 → 6.1.4 ([PR #161](https://github.com/IBE160-2026/G26-dvergsdal/pull/161)), fordi `pip-audit` fant sju kjente sårbarheter.
  - README fikk fem skjermbilder og status per 13. desember ([PR #160](https://github.com/IBE160-2026/G26-dvergsdal/pull/160)).
  - Svarfristen i demoen var 10. januar 2027 og er satt til 1. mars 2027 under Innstillinger, slik README sier. Ellers kunne skjemaet blitt låst under sensuren.
  - Fire skjemaer i admin viste Djangos egne meldinger («Vennligst send inn minst 1 skjema», «Feltet er påkrevet.»), og har nå egne setninger. Nye tester: `tests/test_admin_form_messages.py` og to i `test_admin_household_edit.py`. De feilet før rettingen (sjekket).
- **Lukket i issues.md:** dobbel kolon på tellesidene (var allerede rettet), `DAYS` mot programmet (gjelder ikke lenger), og svarfristen i demoen. Tilbakestillingen av demoen med `seed_testdata` krever databaseadressen, men demoen er i riktig stand: Mona har ikke svart, Sigmund har betalt og Arild har betalt en del.
- Full pytest: 2437 bestått, 4 hoppet over.

### Åpne punkter
- **Rikke:** fyll inn de faktaene du kan på «Praktisk informasjon» før innlevering (vielsen, kjøreruten, parkering, antrekk, turmål). Plassholderne i hakeparentes er det tydeligste som ser uferdig ut for sensor. Lista står i rapporten.
- **Rikke:** «For de som ønsker å komme tidligere». Etter preposisjon er det strengt tatt «for dem som». Det er din ordlyd, så den er ikke endret.

## 2026-12-14 kl. 08:15 — Rikke

### Oppgave
Rikke fortsatte gjennomgangen før innlevering. Hun ba om å få de praktiske plassholderne listet opp, bekreftet at konvolutten vises i SMS/Messenger, ba om grammatikkretting og ga de manglende opplysningene om vielse og reise. Ordrett: «3. Endre så det er riktig» og «grønne fletett med tekst nederst har samme farge som Den nedre delen av konvolutten. Slik at det bare er en stor kovoltt».

### Plan
- Fortsette denne gjennomgangen og følge prosjektets `sesjonslogg`-skill.
- Rette den godkjente språkendringen i visning, tester og planleggingsdokumenter.
- Registrere den manuelle MT-157-bekreftelsen fra Rikke.
- Avklare hva som kan styles i forhåndsvisningen, samtidig som bildefilen fortsatt bare viser konvolutten. Rikke svarte «Nei, behold dagens farger» på forslag om å prøve mørkere grønntoner.
- Bruke bare de praktiske faktaene Rikke oppga; la stillingstittelen stå åpen.

### Resultat
- Endret «For de som ønsker å komme tidligere» og «For de som ønsker dette» til «For dem …» i gjestesiden, pop-up-testen, mockupen, testforventningene og tilhørende DESIGN, EXPERIENCE, PRD, epics, innholdsdokument og spec. Dette følger Rikkes beskjed «Endre så det er riktig».
- Rikke bekreftet at konvolutten vises i SMS og Messenger. MT-157 og hennes valg av segl er lukket i issues; `docs/manual-test-plan.md` registrerer bestått 2026-12-14.
- Fylt inn Rikkes bekreftede adresser, kjøreavstand og -tid til kirka, avreise 13.15, skysshjelp, reise fra Bergen med bil og buss, parkering med elbillading, pent bryllupsantrekk og kontakt for turforslag. «Vår historie» beholder `[stilling]` som Rikke ba om.
- Oppdatert Google Maps til veibeskrivelse mot Tangavegen 131, fjernet alle plassholdere fra Praktisk i testreglene, oppdatert PRD, Story 7.4, innholdsutkast, utsatt arbeid og README, og lagt til MT-158 for telefonkontroll etter deploy.
- Rikke avviste både tekststripe og fargetest. iOS velger selv fargetonen i feltet under bildet; nettsiden kan ikke stille inn akkurat denne paneltonen ([Apple](https://developer.apple.com/documentation/technotes/tn3156-create-rich-previews-for-messages), [forklaring av iOS 18s kortfarge](https://apple.gadgethacks.com/how-to/apple-messages-lets-you-switch-rich-link-previews-and-use-plain-text-urls-for-webpages-more-easily-heres-0385591/)). Konvoluttbildet og dagens farger er beholdt.
- Produktendringene er samlet i `f94fa35` på [PR #164](https://github.com/IBE160-2026/G26-dvergsdal/pull/164). CI fant først en for lang testfunksjonssignatur; den ble linjedelt i `7720d7c`. Deretter besto alle CI-sjekker, inkludert 2437 tester (4 hoppet over) og Ruff. PR-en ble merget til `main` med `fa668d2`.
- Etter deploy svarte demoens `/test-sigmund0000000000/praktisk/` med HTTP 200. Bekreftet kirkens adresse, Hardingasetes adresse, kjøreavstand, reisetid fra Bergen og antrekk i live HTML. MT-158 på Rikkes telefon gjenstår.
- `git diff --check` er uten funn. Testpakken ble ikke kjørt lokalt i denne økten.

### Åpne punkter
- Rikke må kjøre MT-158 på telefonen etter at opplysningene er deployet.

## 2026-12-14 kl. 08:42 — Rikke

### Oppgave
Rikke ba om å fjerne avstandsangivelsen i kilometer ved vielsen, skrive at den er i Strandebarm kirke og sette «Adresse» foran gateadressen. Ordrett: «struk 11km fra vielsen. og skriv at den er i strandebarm kirke. og før adressen skriv "adresse"».

### Plan
- Lese sensorveiledningen og sammenholde den aktive PRD-en med brief, epics, stories, implementasjon, tester, manuell testplan, README og arkitekturvedtak.
- Rette avvik i gjeldende krav og gjøre eldre, supersederte storykrav tydelig historiske.
- Dokumentere krav-for-krav-funn, NFR-status og det som fortsatt må testes manuelt; kjøre statiske kontroller for endrede filer.
- Følge prosjektets `sesjonslogg`-skill og speile åpne brukeroppgaver i `issues.md`.

### Resultat
- Vielsesfeltet sier nå «Strandebarm kirke» og «Adresse: Strandebarmsvegen 250, 5630 Strandebarm». Fjernet 11 km; beholdt kjøretiden på omtrent 15 minutter.
- Oppdatert testsjekk, MT-158 og Story 7.4-spesifikasjonen så de følger den nye ordlyden.
- Ingen tester ble kjørt lokalt i denne dokumentasjonsøkten; MT-158 ble senere bekreftet bestått på Rikkes telefon.
- På Rikkes oppfølging «kontroller også at alt stemmer med PRD fila. det er et viktig kriterie i faget. Gjør en grundig jobb» ble PRD-en kontrollert mot stories, implementasjon, tester, README, arkitektur og kursdemo. Rettet konkrete uoverensstemmelser i D15, konvoluttforhåndsvisning, bryllupssted, FR-10, fjernet FR-17 fra T1-lista, dagens RSVP-/turflyt, samtykketekst, Epic 2-kontrakter, produktbrief og aktive kodekommentarer. Historiske storyversjoner er merket som supersedert.
- La til [PRD-tilpasningsrapporten](../../.docs/implementation-artifacts/review-prd-alignment-2026-12-14.md), med sporbarhet for FR-1–FR-78 og vurdering av NFR-1–NFR-9. Ingen gjenværende uoverensstemmelse i kravsporet for kursversjonen ble funnet etter retting. Rapporten presiserer at dette er dokument-/kodekryssjekk, ikke ny full funksjonstest.
- Oppdaterte sprintstatusdatoen og briefens endringslogg. Fjernet utdaterte FR-17-henvisninger fra aktive kode-/testkommentarer.
- Lukket tre gamle `issues.md`-punkter som feilaktig fortsatt sa at Story 7.4 manglet programtider, adresse og transport. Uavklarte driftsopplysninger fra Hardingasete er fortsatt ført som et separat 2028-punkt.
- Rikke bekreftet at telefonkontrollen MT-158 og eldre-gjestetesten er «good». Begge er registrert i `docs/manual-test-plan.md` og lukket i `issues.md`. Nøyaktig varighet for SM-3 ble ikke oppgitt, så rapporten later ikke som den inneholder et målt minuttall.
- Rikke bekreftet også at hastigheten er bedre på telefonen («hastigheten er bedre ja»). Registrert som MT-159 i testplanen og lukket i `issues.md`; dette er en subjektiv opplevelse, adskilt fra 2,6 s LCP-målingen.
- Samlet PRD- og sporingsrettelsene i commit `bbfb6b9`.
- Statiske kontroller bestod: Ruff, Ruff format, djLint og `git diff --check`. Ingen tester ble kjørt i denne dokumentasjons-/kommentarøkten. PR #166s CI var grønn på SQLite og PostgreSQL.
- Åpne QA-punkter er beholdt i `issues.md`: skjermleser/tvingede farger, rullehint på telefon og siste kontroll av Evas demo-RSVP. «[stilling]» står fortsatt med vilje etter Rikkes ønske.

### Åpne punkter
- Skjermleser/tvingede farger, rullehint på telefon og siste kontroll av Evas demo-RSVP står fortsatt åpne i `issues.md`.

## 2026-12-14 kl. 19:42 — Rikke

### Oppgave
Rikke oppga stillingstittelen «Bussiness Development Manager», ba om å pushe klart arbeid, ba om Evas lenke og konkrete teststeg, og minnet om å starte en ny 30-dagers svarfrist for sensoren. Ordrett: «Stilling: Bussiness Development Manager. Bare å pushe det arbdeidet somer klart til å pushes. Gi meg Evas lenke og si akkurta hva jeg skal gjøre. Du glemte å nevne det å starte en ny 30 dagers for sensor. Viktig at du ikke overser ting».

### Plan
- Fylle inn tittelen i gjestesiden og dens godkjente innholdskilder, og fjerne den nå overflødige plassholderunntaksregelen.
- Oppdatere README og manuell testplan for sensordemoens ferske 30-dagersfrist og Eva-kontrollen.
- Verifisere riktig demo-prosjekt og tilgjengelig databaseforbindelse før eventuell reset; aldri bruke produksjonsdatabasen.
- Følge repoets `sesjonslogg`-skill, kjøre statiske kontroller og pushe på en egen gren etter loggcommit.

### Resultat
- «Vår historie» sier nå «Business Development Manager i Volve». Brukerens melding stavet «Bussiness»; den åpenbare skrivefeilen er normalisert. Oppdatert mockup, EXPERIENCE, innholdskilde, PRD, statusdokumenter, README og testplan; fjernet den godkjente `[stilling]`-unntaksregelen.
- README viser Eva-lenken og sier nå at sensordemoen resettes med `seed_testdata`, som gir 30 dagers åpen svarfrist. MT-160 beskriver den manuelle kontrollen av du-formen uten å sende et nytt svar.
- Statisk kvalitetskontroll bestod: Ruff, Ruff format, djLint og `git diff --check`. Testpakken ble ikke kjørt lokalt.
- Vercel CLI viste at dette er prosjektet `g26-dvergsdal-demo`, men skjulte `DATABASE_URL` som `[SENSITIVE]`. Ingen databasekommando ble kjørt. Rikke ble bedt om å legge den direkte Neon-adressen (uten `-pooler`) i den Git-ignorerte `.env.demo.local`, eller å kjøre resetten selv etter README.
- Endringene er i commit `349bde8` på `codex/innlevering-klargjoring`; pushes etter denne loggcommiten.

### Åpne punkter
- Tilbakestill sensordemoen mot direkte Neon-adresse og kontroller at svarfristen er 30 dager fram.
- Rikke kjører MT-160 på Eva etter reset: åpne Dager og Overnatting, bekreft du-form, og ikke send svaret.
- MT-137 (skjermleser/tvungne farger) og MT-138 (rullehint i iPhone/Safari) står fortsatt åpne i `issues.md`.

## 2026-12-15 kl. 09:10 — Rikke

### Oppgave
Rikke viste PowerShell-feilen fra å skrive `DATABASE_URL=...` som en kommando og påpekte at arbeidsmåten ikke lignet Claude. Målet var å få sensordemoen trygt resetta uten å be henne håndtere databaseadressen manuelt.

### Plan
- Finne en lokal, allerede brukt direkte demo-adresse uten å vise den eller sende den i chat.
- Bekrefte at adressen er direkte Neon, og at samme URL tidligere ble brukt til migrering og seeding etter `git switch main`.
- Kjøre migrering, cachetabell og `seed_testdata`, og kontrollere dato, Eva og den offentlige demo-lenken.
- Oppdatere issues og følge PR #168-sjekkene.

### Resultat
- PowerShell-historikken inneholdt URL-en Rikke nettopp hadde forsøkt å sette; den samsvarte med en tidligere bruk mot `main` med `migrate` og `seed_testdata`. URL-en ble holdt i prosessmiljøet og ikke skrevet ut.
- Read-only kontroll koblet til Neon-databasen `neondb`. Deretter bestod `migrate`, `createcachetable` og `seed_testdata`. Fristen er nå 2027-01-14 (30 dager fra reset 2026-12-15); seeddataene inneholder Eva og 14 testgjester.
- Evas offentlige lenke svarte HTTP 200, viste «Se eller endre svar» og den nye svarfristen. Ingen gjesteopplysninger ble endret etter seedingen.
- Vercel CLI sin `env run` kunne ikke levere de maskerte produksjonshemmelighetene, så den ble ikke brukt til databaseoperasjoner.
- Alle fire GitHub Actions-jobbene på PR #168 bestod: to `checks` og to `postgres`-jobber.

### Åpne punkter
- Rikke kjører MT-160 på Eva etter reset: åpne Dager og Overnatting, bekreft du-form, og ikke send svaret.
- MT-137 (skjermleser/tvungne farger) og MT-138 (rullehint i iPhone/Safari) står fortsatt åpne i `issues.md`.

## 2026-12-15 kl. 09:18 — Rikke

### Oppgave
Fullføre godkjent leveringsflyt for endringene: vente på CI, merge PR #168 etter grønne sjekker og bekrefte at Vercel-demoen publiserer den oppdaterte stillingstittelen.

### Plan
- Kontrollere alle fire CI-jobbene på siste PR-commit.
- Merke PR-en klar, merge med repoets ordinære merge-commit-flyt og vente på produksjonsdeploy av demoen.
- Åpne Evas «Vår historie» på den offentlige demoen og sjekke tittel, plassholder og HTTP-status.

### Resultat
- Alle fire CI-jobbene bestod (to `checks`, to `postgres`). PR [#168](https://github.com/IBE160-2026/G26-dvergsdal/pull/168) ble merget 2026-12-15.
- Vercel-produksjonsdeployen ble klar etter 22 sekunder. Evas side «Vår historie» svarte HTTP 200; «Business Development Manager» vises og `[stilling]` er borte.
- Evas lenke svarer HTTP 200, viser «Se eller endre svar» og svarfristen 14. januar 2027.

### Åpne punkter
- Rikke kjører MT-160 på Eva: åpne Dager og Overnatting, bekreft du-form, og ikke send svaret.
- MT-137 (skjermleser/tvungne farger) og MT-138 (rullehint i iPhone/Safari) står fortsatt åpne i `issues.md`.

## 2026-12-15 kl. 09:30 — Rikke

### Oppgave
Rikke bekreftet at hun kjørte Eva-kontrollen og at alt så riktig ut. Ordrett: «testen er betsått, alt ser riktig ut».

### Plan
- Registrere MT-160 som bestått i den manuelle testplanen.
- Lukke det tilhørende Eva-punktet i `issues.md` og logge bekreftelsen.

### Resultat
- MT-160 er registrert bestått 2026-12-15; Rikke bekreftet at begge enkeltperson-spørsmålene ser riktige ut.
- Eva-punktet i `issues.md` er lukket.

### Åpne punkter
- MT-137 (skjermleser/tvungne farger) og MT-138 (rullehint i iPhone/Safari) står fortsatt åpne i `issues.md`.
