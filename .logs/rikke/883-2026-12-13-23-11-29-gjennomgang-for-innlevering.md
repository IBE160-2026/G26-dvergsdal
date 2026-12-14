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

### Resultat
- Vielsesfeltet sier nå «Strandebarm kirke» og «Adresse: Strandebarmsvegen 250, 5630 Strandebarm». Fjernet 11 km; beholdt kjøretiden på omtrent 15 minutter.
- Oppdatert testsjekk, MT-158 og Story 7.4-spesifikasjonen så de følger den nye ordlyden.
- Ikke kjørt tester lokalt. MT-158 på Rikkes telefon må gjentas etter deploy.

### Åpne punkter
- Rikke må gjenta MT-158 på telefonen etter at denne rettelsen er deployet.
