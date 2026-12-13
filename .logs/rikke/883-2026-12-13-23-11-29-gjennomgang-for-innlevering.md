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
