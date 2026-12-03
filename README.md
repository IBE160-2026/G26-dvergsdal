# G26 — AI'll handle it

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

**AI'll handle it** er bryllupsnettsiden til Rikke og Valdemar. Hver gjest får en personlig lenke som er den eneste innloggingen: der ser gjesten invitasjonen, programmet og praktisk informasjon, og svarer for husstanden sin. Brudeparet og hjelperne får en oversikt over svar, allergier og betalinger. Nettsiden er laget for gjester i alle aldre på mobil, og den er utviklet med KI og BMAD-metoden.

Repoet inneholder applikasjonen og dokumentasjonen av utvikling, testing og kvalitetssikring med KI.

> **Status (30. november 2026):** Alle de åtte epicene i [planen](.docs/planning-artifacts/epics.md) er bygd.
>
> - **Gjestene** kan svare, endre svaret fram til fristen, melde fra om betaling, lese personvernsiden og trekke tilbake samtykke.
> - **Brudeparet** kan følge med på svar, allergier, betalinger og oppfølging. Paret kan også redigere husstander og innstillinger. Hjelperne kan se alt, men ikke endre noe.
>
> Dette gjenstår:
>
> - Fakta om programmet, adressen og transporten mangler. Til de er bekreftet, står plassholdere i hakeparentes («[…]»).
> - Siden skal testes på telefon og med skjermleser før brukertesten.
> - Hosting er ikke valgt.
>
> Se [sprintstatus](.docs/implementation-artifacts/sprint-status.yaml) og [utsatt arbeid](.docs/implementation-artifacts/deferred-work.md).

## Forutsetninger

| Verktøy | Versjon | Merknad |
|---|---|---|
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | 0.13 (0.12 virker også) | Installerer riktig Python og alle avhengigheter |
| Python | 3.14 | Trenger ikke installeres selv: uv henter versjonen i `.python-version` |
| Git | hvilken som helst nyere | For å klone repoet |

Appen bruker SQLite, som følger med Python. Den trenger ingen database-server, ingen kontoer og ingen nøkler, og kjører på Windows, macOS og Linux.

## Installere og starte

```bash
git clone https://github.com/IBE160-2026/G26-dvergsdal.git
cd G26-dvergsdal
uv sync
uv run manage.py migrate
uv run manage.py runserver
```

Åpne <http://127.0.0.1:8000/> i nettleseren. Den viser siden for ugyldige lenker, «Dette er en privat invitasjon», fordi invitasjonen bare åpnes med en personlig lenke; fyll inn testdata (se [Testdata](#testdata)) og åpne en testlenke for å se den. Stilprøven ligger på <http://127.0.0.1:8000/stil/>. Stopp serveren med `Ctrl+C`.

`uv sync` installerer Python 3.14 og de låste versjonene i `uv.lock`. `migrate` lager den lokale databasen `db.sqlite3` og cachetabellen for innloggingsgrensen. Git ignorerer databasen.

## Testdata

Én kommando fyller databasen med fiktive husstander, gjester, innstillinger og to testbrukere fra [wedding/fixtures/seed.toml](wedding/fixtures/seed.toml). Kjør den etter `migrate`:

```bash
uv run manage.py seed_testdata
```

Kommandoen skriver ut en testlenke per gjest og innloggingene under. Den kan kjøres så ofte du vil: den sletter først testhusstandene fra forrige kjøring med alt som er i dem (også en gjest som er lagt til i en testhusstand senere) og testbrukerne, men aldri husstander eller brukere den ikke har laget selv, og den fjerner innsendingene (`Submission`) som hørte til testhusstandenes svar. Innstillingene (priser, kontaktpersoner, kontonummer og svarfrist) erstattes med testverdiene fra `seed.toml` hver gang, og kommandoen skriver det ut, fordi svarfristen må være 30 dager fra dagen den kjøres. Er en lenkekode eller et brukernavn fra `seed.toml` allerede i bruk av husstander eller brukere den ikke har laget, stopper den uten å endre noe. Den kjører bare når `APP_ENV` ikke er satt eller er `local`, så testdata aldri havner på den ekte nettsiden.

Alle personene er oppdiktet, bortsett fra Rikke og Valdemar: e-postene er på `example.com`, telefonnumrene begynner med `+47 000`, og kontonummeret har feil kontrollsiffer. Svarfristen settes til 30 dager etter dagen kommandoen kjøres, så svarskjemaet er åpent.

| Gjest | Husstand | Testlenke |
|---|---|---|
| Sigmund | Sigmund og bestemor | <http://127.0.0.1:8000/test-sigmund0000000000/> |
| bestemor | Sigmund og bestemor | <http://127.0.0.1:8000/test-bestemor000000000/> |
| Arild | Arild, Marie, Filippa og Leone | <http://127.0.0.1:8000/test-arild000000000000/> |
| Marie | Arild, Marie, Filippa og Leone | <http://127.0.0.1:8000/test-marie000000000000/> |
| Filippa | Arild, Marie, Filippa og Leone | <http://127.0.0.1:8000/test-filippa0000000000/> |
| Leone | Arild, Marie, Filippa og Leone | <http://127.0.0.1:8000/test-leone000000000000/> |
| Synne | Synne | <http://127.0.0.1:8000/test-synne000000000000/> |
| Tor | Tor og Hilde | <http://127.0.0.1:8000/test-tor00000000000000/> |
| Hilde | Tor og Hilde | <http://127.0.0.1:8000/test-hilde000000000000/> |
| Eva | Eva | <http://127.0.0.1:8000/test-eva00000000000000/> |
| Jonas | Jonas og Ida | <http://127.0.0.1:8000/test-jonas000000000000/> |
| Ida | Jonas og Ida | <http://127.0.0.1:8000/test-ida00000000000000/> |
| Mona | Mona og Geir | <http://127.0.0.1:8000/test-mona0000000000000/> |
| Geir | Mona og Geir | <http://127.0.0.1:8000/test-geir0000000000000/> |

Åpne lenkene mens `uv run manage.py runserver` kjører. Hver lenke åpner invitasjonen til husstanden sin, for eksempel «for Sigmund og bestemor»; menyen øverst går til de tre infosidene. `/` og en ukjent lenke viser siden for ugyldige lenker. Andre gale adresser viser også siden for ugyldige lenker, eller, når adressen begynner med en gyldig lenke, en feilside med brudeparets telefonnumre (se [Feilsider](#feilsider)).

Terminalen der serveren kjører, viser `/[code]/` i stedet for lenkekoden, for eksempel `"GET /[code]/ HTTP/1.1" 200` for en testlenke og `"GET /[code]/ HTTP/1.1" 404` og `Not Found: /[code]/` for en ukjent lenke. En lenkekode er gjestens eneste innlogging, så den skal ikke havne i en logg (story 1.4c).

| Brukernavn | Passord | Rolle |
|---|---|---|
| `testpar` | `bryllup-test-2028` | Brudeparet |
| `testhjelper` | `bryllup-test-2028` | Hjelper |

Logg inn med dem på <http://127.0.0.1:8000/admin/logg-inn/> (se [Admin](#admin)).

`seed.toml` inneholder svar, allergier, samtykker, Synnes tilbaketrekking, betalingsrapporter og registrerte betalinger. Seed-kommandoen bruker de samme tjenestene som appen. Fasiten er regnet ut for hånd, og commit-meldingen forklarer hvordan den ble kontrollert. [Fasit](wedding/fixtures/expected.toml)

## Admin

Brudeparet og hjelperne logger inn med brukernavn og passord på `/admin/logg-inn/`. Etter innlogging åpnes Oversikt, med lenker til Gjester, Betalinger og Innstillinger. Uten innlogging sender sidene under `/admin/` deg til innloggingssiden. Økten varer i 20 timer fra siste bruk. Kjør `seed_testdata` og logg inn med `testpar` eller `testhjelper`. [Testdata](#testdata)

Etter fem feil passord for samme brukernavn, eller tjue fra samme adresse, i løpet av 15 minutter, stenges innloggingen for dem i 15 minutter. Hvert mislykket eller stengt forsøk skrives i terminalen som `Admin login failed: user=… address=…` (eller `refused`), der brukernavnet og adressen bare vises som en kort kode. Navn, adresse og passord havner aldri i loggen. Fylles lageret for innloggingsgrensen opp (over 12 500 ulike brukernavn eller adresser på et kvarter, altså et angrep), stenges nye innlogginger i ett minutt om gangen med samme melding, og terminalen viser `Rate limit store is full` (story 6.6). Hver slags logglinje skrives høyst 20 ganger i hvert minutt-vindu (regnet fra første linje): den 21. får tillegget `(limit reached: similar lines are dropped for the rest of this minute)`, og den første i neste vindu sier `(N similar lines were dropped before this one)`. Det gjelder også 404-linjene over, slik at et angrep ikke drukner resten av loggen.

Under **Betalinger** ser du gjeldende totalsum, registrert netto, manglende betaling og refusjon per husstand. Brudeparet kan registrere betalinger, angre en registrering eller endre betalingsmeldingen. En gjests kvittering bruker gjestens egen betalingsrapport for å vise hvor mye som gjenstår eller skal betales tilbake.

**Trenger oppfølging** viser de første to punktene på Oversikt. Brudeparet kan merke punkter som håndtert, angre på samme side og se håndterte punkter fra «Vis håndterte».

På **Gjester** kan du søke med hele eller deler av navnet og åpne husstandens svar, kontaktopplysninger og betalinger. Brudeparet kan kopiere en gjestelenke fra husstandssiden.

Brudeparet kan også legge til og redigere husstander. For å fjerne en person eller husstand må paret bekrefte med «FJERN» og først angre eventuelle aktive betalingsregistreringer.

Det finnes ingen selvregistrering, ingen «glemt passord» og ikke Djangos egen admin-side, og `createsuperuser` brukes ikke. Ekte kontoer lages bare på maskinen der appen kjører, med:

```bash
uv run manage.py create_admin <brukernavn> --role couple
uv run manage.py create_admin <brukernavn> --role helper
```

`couple` er brudeparet (full tilgang) og `helper` en hjelper (ser alt, endrer ingenting). Kommandoen spør om passordet to ganger og sjekker at det er godt nok; passordet kan ikke gis som argument. Et brukernavn som finnes fra før, eller en annen rolle, blir avvist med en melding og ingenting lagres. Ekte kontoer er ikke testdata, så `seed_testdata` lar dem stå.

## Svarskjemaet

Fyll inn testdata og start serveren (se [Testdata](#testdata)), åpne en testlenke, for eksempel <http://127.0.0.1:8000/test-sigmund0000000000/>, og trykk «Svar på invitasjonen» nederst i svarfeltet. Skjemaet åpnes på `/<kode>/svar/` med steg 1, «Hvem kommer?», der hver person i husstanden får «Kommer» eller «Kommer ikke». «Bytt» (i husstander med flere enn én person) endrer hvem som svarer.

Steg 1 til 6 og «Se over svaret» er bygd. Steg 2, «Er alle som kommer, med hele helgen?», viser de tre dagene med dato og hva som skjer. «Ja» går videre; «Nei» viser på samme side en gruppe med dagene for hver person som kommer. Dagene må komme etter hverandre, så fredag og søndag uten lørdag gir en feilmelding. Steg 3, «Hvem skal overnatte på Hardingasete?», viser prisen for hytte hele helgen per person og gir «Ja» eller «Nei» for hver som kommer; den som bare er med én dag, kan ikke velge «Ja» og får forklaringen. Steg 4, «Hvilke måltider skal vi bestille?», viser bare måltidene hver person kan få ut fra dagene sine, med pris. Begge stegene viser «Totalt for husstanden» under valgene. Summen regnes alltid ut på serveren; med JavaScript oppdateres den også mens gjesten velger, ved at skjemaet sendes til `POST /<kode>/svar/sum/?steg=<steg>`, som bare svarer med summen og ikke lagrer noe. Endres dagene eller hvem som kommer, fjernes valg som ikke lenger gjelder, og stegene etter steg 2 må gås gjennom igjen. Steg 5, «Allergier og matbehov», er valgfritt: for hver person som kommer, «Ingen allergier eller matbehov» eller faste kategorier og en kort merknad (høyst 200 tegn), og «Ja»/«Nei» til at opplysningene lagres, uten at noe er valgt på forhånd. Den som svarer for andre, må bekrefte at de vet om det og er enige. Uten «Ja» kan gjesten gå videre, men skjemaet sier at opplysningene ikke blir lagret. Allergiene lagres når svaret sendes, og bare med «Ja» (story 2.6b): «Nei» sletter lagrede opplysninger, et nytt svar uten samtykkesvar lar dem stå, og den som ikke lenger kommer, får dem slettet. Hvert «Ja» og «Nei» lagres som en samtykkehendelse med hvem som svarte, når og versjonen av samtykketeksten. Med JavaScript fjerner «Ingen …» krysset i kategoriene og omvendt; uten JavaScript gir begge kryss en feilmelding. Steg 6, «Hvem blir med på fjellturen fredag?», gir «Ja», «Nei» eller «Kanskje» for hver som er med fredag; er ingen med fredag, hoppes steget over. «Se over svaret» (`/<kode>/svar/se-over/`) sier først at svaret ikke er sendt ennå, og viser så én del per steg med svaret for hver person, «Ikke oppgitt» for det som er hoppet over, en advarsel når allergier ikke blir lagret uten samtykke, og «Totalt for husstanden». «Endre» åpner steget med `?fra=se-over`, og «Fortsett» eller «Tilbake» fører da tilbake til «Se over svaret»; har endringen lagt til en person eller en dag, kommer stegene med nye spørsmål først. «Send svaret» lagrer svaret (story 2.6a): knappen viser «Sender …» mens svaret sendes, informasjonskapselen med utkastet slettes, og gjesten kommer til «Svaret er sendt» (`/<kode>/svar/sendt/`) med «Sendt av <navn> <dag og dato> kl. <tid>.» og deretter kvitteringen (story 2.7): brudeparets takk («Tusen takk …» når noen kommer, «Så leit …» når ingen kommer), «Dette har dere svart» med de samme linjene som på «Se over svaret» uten «Endre», «Totalt for husstanden» og lenken «Til invitasjonen». Skal husstanden betale noe, kommer «Betal nå» og «Betal senere» over «Du kan nå trygt lukke invitasjonen.». «Betal nå» åpner «Slik betaler du» (`/<kode>/svar/betal/`) med beløpet, Vipps-nummeret og kontonummeret fra innstillingene og betalingsmeldingen «Bryllup <navnene>» som tekst som kan markeres; med JavaScript i en sikker sammenheng (https eller localhost) får hver rad en «Kopier»-knapp. «Betal senere» viser at den samme lenken alltid viser hva som er igjen å betale. Sendingen er trygg ved feil og gjentak (story 2.6c): skjemaet på «Se over svaret» har en engangs innsendings-ID og summen siden viste som skjulte felt. Trykkes «Send svaret» to ganger, eller sendes samme side på nytt, lagres svaret én gang og gjesten kommer til «Svaret er sendt». Har noen andre i husstanden sendt et svar etter at gjesten begynte (story 4.2), lagres ingenting, og «Se over svaret» viser et varsel som sier hvem som sendte og når, med én linje for hver forskjell mellom det gjesten har fylt ut og det som er sendt (for eksempel «Filippa: du svarte hytte hele helgen, Arild sendte overnatter ikke»); samtykket til allergier må da gis på nytt. Et skjema som ble åpnet før den andre sendte, bærer revisjonen det ble åpnet ved i et skjult felt (`revisjon`), så sendingen avvises også når gjesten ikke har noe utkast i nettleseren ennå. Har summen endret seg (ny pris eller en endring i en annen fane), eller teksten om samtykke, lagres ingenting, og siden sier hva som skjedde. Feiler lagringen eller forbindelsen, står alt igjen, knappen blir «Send svaret» igjen, og meldingen sier «Prøv igjen» og gir brudeparets telefonnumre. Har svarfristen gått ut når svaret sendes, lagres ingenting, og gjesten ser «Svarfristen har gått ut». Et senere steg sender gjesten tilbake til det første steget som ikke er besvart. Kommer ingen, går «Fortsett» rett til «Se over svaret». Ingenting lagres i databasen før svaret sendes: til da ligger svaret i informasjonskapselen `rsvp_draft` i nettleseren. En øktkapsel, `rsvp_visit` (verdien «1», ingen svar), settes ved hvert innsendte steg og forsvinner når nettleseren lukkes; uten den, og med et utkast, viser hver adresse under `/<kode>/svar/` først «Vil du fortsette der du slapp?» (story 2.9). Etter fristen sletter forsiden og «Svarfristen har gått ut» utkastet. Svarfristen er 30 dager etter at `seed_testdata` ble kjørt; etter fristen ser ubesvarte husstander «Svarfristen har gått ut», mens besvarte husstander sendes til det skrivebeskyttede svaret. Har husstanden svart (story 2.8), viser forsiden statusfeltet «Svaret er sendt» der svarfeltet sto, med «Sendt av …», «Totalt for husstanden» og, når noe skal betales, «Slik betaler du»; «Svar» i menyen og «Se svaret» i toppfeltet fører dit. Før fristen (story 4.1) står der også «Dere kan endre svaret fram til … kl. 23:59.» og knappen «Se eller endre svar», som åpner skjemaet med det sendte svaret utfylt og «Sist endret av <navn>, <dato> kl. <tid>» øverst; et urørt skjema oppretter ikke utkast, og «Send svaret» krever et utkast i nettleseren, så en gammel fane kan ikke sende det lagrede svaret på nytt. Sendes et endret svar, settes brudeparets «Endret»-markør (`Household.changed_at`); første svar og et uendret svar setter den ikke. Etter fristen går besvarte husstander til det skrivebeskyttede svaret (`/<kode>/svar/sendt/`), mens ubesvarte ser «Svarfristen har gått ut»; utkast slettes.

## Tester og sjekker

Alle testene kjøres med én kommando:

```bash
uv run pytest
```

På GitHub kjører de samme testene to ganger for hver pull request: mot SQLite (som lokalt) og mot PostgreSQL 17, siden den ekte siden bruker Postgres. Vil du kjøre dem mot Postgres selv, setter du `DATABASE_URL` til en tom testdatabase du kan miste før du kjører `uv run pytest`; pytest lager og fjerner en egen `test_`-database ved siden av.

Kodesjekkene (de samme som GitHub Actions kjører på hver push og pull request, se [.github/workflows/checks.yml](.github/workflows/checks.yml)):

```bash
uv run ruff check
uv run ruff format --check
uv run djlint --check .
```

Feiler en sjekk, retter disse kommandoene det meste automatisk:

```bash
uv run ruff check --fix
uv run ruff format
uv run djlint --reformat .
```

Ruff sjekker og formaterer Python-koden, djLint sjekker Django-malene.

### Manuell test av låst svarfrist

Etter `uv run manage.py seed_testdata` kan du prøve de låste visningene lokalt. Sett fristen to dager tilbake, slik at den helt sikkert har passert i Europe/Oslo:

```bash
uv run manage.py shell -c "from wedding.models import Settings; import datetime; Settings.objects.filter(pk=1).update(rsvp_deadline=datetime.date.today()-datetime.timedelta(days=2))"
```

Åpne Maries testlenke for å se «Se hele svaret» og den skrivebeskyttede oversikten. Åpne Monas testlenke for å se at toppfeltet og svarfeltet viser fristen og telefonnumrene uten en svar-knapp. Kjør `uv run manage.py seed_testdata` etterpå for å gjenopprette den åpne fristen. Hele nettleserflyten står i [MT-103](docs/manual-test-plan.md#mt-103).

### Manuell test av parets svar

Etter `uv run manage.py seed_testdata` kan du sette fristen to dager tilbake med kommandoen over, logge inn som `testpar` og åpne «Endre svaret» fra Gjester. På allergisteget vises samtykket som tekst. Du kan endre allergifeltene for personer med lagret «Ja». Send svaret og åpne gjestelenken for å kontrollere at den viser «Sendt av Rikke og Valdemar». Logg inn som `testhjelper`, åpne «Se svaret» og kontroller at de innsendte svarene og totalsummen vises som tekst. Et POST-forsøk som hjelper skal gi 403. Kjør `uv run manage.py seed_testdata` etterpå. [Manuell testplan](docs/manual-test-plan.md)

### Fasit-testene

Tallene brudeparet ser, skal stemme med en liste som er regnet ut for hånd: [wedding/fixtures/expected.toml](wedding/fixtures/expected.toml). Listen er talt opp fra testdataene i `seed.toml` og reglene i kravene, ikke regnet ut av appen: Claude talte, en annen agent talte på nytt uten å se tallene, og Rikke kontrollerte et utvalg for hånd. [tests/test_expected_results.py](tests/test_expected_results.py) er beviset på at appen og listen er enige:

- Tellingene på Oversikt, inkludert betalingspanelet, sammenlignes med fasiten på regelnivå, i tellingsregisteret og på de ferdige sidene.
- Hver husstands totalsum, betalinger, status og rapportavvik kontrolleres mot fasiten. Det samme gjelder hver gjests oppmøtestatus og allergitilstand.
- De fire håndregnede låsetidspunktene i `expected.toml` testes mot samme deadline-regel som svarflyten bruker.
- Vakttester sørger for at listen selv henger sammen med `seed.toml` og med seg selv, og at en ny del av listen ikke blir stående uten en test.

Kjør dem med:

```bash
uv run pytest tests/test_expected_results.py
```

En endring i listen er alltid en egen commit med begrunnelsen i meldingen, aldri en endring for å få en test til å gå grønn: viser en test en forskjell, er appen feil, med mindre tellingen for hånd viser noe annet. Testdataene inneholder også at Synne trakk tilbake samtykket til allergiopplysningene (story 7.2). Nøtteallergien hennes er derfor slettet, og tallene i `seed_testdata` stemmer direkte med fasiten.

Sjekker som ikke kan automatiseres, for eksempel hvordan sidene ser ut på en smal mobilskjerm, står i [docs/manual-test-plan.md](docs/manual-test-plan.md).

## Feilsider

Feilsidene vises bare når `DEBUG` er av; med `DEBUG` på (standard lokalt) viser Django sine egne feilsøkingssider. Med `DEBUG=false` serveres stilarket og bildene fra `staticfiles/`, så kjør `collectstatic` først. I PowerShell:

```powershell
uv run manage.py seed_testdata
uv run manage.py collectstatic --noinput
$env:DEBUG='false'; $env:ALLOWED_HOSTS='localhost'; uv run manage.py runserver
```

I bash, zsh eller Git Bash er siste linje `DEBUG=false ALLOWED_HOSTS=localhost uv run manage.py runserver`. Med `ALLOWED_HOSTS=localhost` svarer serveren bare på `localhost`, ikke på `127.0.0.1`. I PowerShell gjelder variablene til de fjernes; for å kjøre serveren vanlig igjen etterpå, kjør `Remove-Item Env:DEBUG, Env:ALLOWED_HOSTS`. Åpne så:

- <http://localhost:8000/hei/x/>: siden for ugyldige lenker, «Dette er en privat invitasjon», med status 404.
- <http://localhost:8000/test-sigmund0000000000/finnes-ikke/>: «Vi finner ikke denne siden», med knappen «Tilbake til invitasjonen» og brudeparets telefonnumre nederst.

`staticfiles/` holdes ute av git. Feilsidene for 500 (noe gikk galt hos oss), 400 (for eksempel en adresse serveren ikke svarer på) og et skjema som ble avvist av CSRF-sjekken dekkes av de automatiske testene i [tests/test_error_pages.py](tests/test_error_pages.py), og alle feilsidene sjekkes i en nettleser i MT-22 i [docs/manual-test-plan.md](docs/manual-test-plan.md).

## Stilprøve

<http://127.0.0.1:8000/stil/> viser invitasjonens farger, de to skriftene, de fire knappene, papirarket og de fire varslene, slik de er beskrevet i [DESIGN.md](.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md). Siden er laget for å se designet og gjøre de manuelle testene MT-2 til MT-4 (høykontrast, redusert bevegelse og fonter) i [docs/manual-test-plan.md](docs/manual-test-plan.md). Den inneholder ingen personopplysninger, leser ingenting fra databasen og finnes bare når `APP_ENV` er `local`; med `APP_ENV=production` gir `/stil/` siden for ugyldige lenker med status 404.

## Innstillinger

Appen trenger ingen innstillinger for å kjøre lokalt: alt har trygge standardverdier, og det trengs ingen `.env`-fil. Innstillingene leses fra miljøvariabler, og alle står med eksempelverdier i [.env.example](.env.example).

| Variabel | Standard lokalt | Standard i produksjon | Forklaring |
|---|---|---|---|
| `APP_ENV` | `local` | (settes til `production`) | `local` eller `production`, skrevet nøyaktig slik. Alt annet (for eksempel `prod`) gjør at appen nekter å starte. |
| `DEBUG` | `true` | `false` | Djangos feilsøkingssider. |
| `SECRET_KEY` | en fast nøkkel bare for lokal bruk | ingen brukbar: den lokale nøkkelen godtas ikke | Signeringsnøkkel. Produksjon må ha sin egen lange, tilfeldige nøkkel. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | tom: må settes | Kommaseparerte domenenavn nettsiden svarer på. |
| `DATABASE_URL` | tom: den lokale filen `db.sqlite3` | adressen til PostgreSQL-databasen | `postgresql://bruker:passord@vert/database?sslmode=require`. Tom betyr SQLite, som kommandoene over bruker. Adressen inneholder passordet og skal aldri committes eller limes inn i chat. |

Med `APP_ENV=production` nekter appen å starte hvis `DEBUG` er på, `SECRET_KEY` mangler eller er den lokale nøkkelen, eller `ALLOWED_HOSTS` er tom. Meldingen sier hva som må rettes. En `DATABASE_URL` som ikke er en PostgreSQL-adresse nektes også, uten å gjenta adressen i meldingen.

Slik bruker du en egen innstillingsfil (valgfritt):

```bash
cp .env.example .env
uv run --env-file .env manage.py runserver
```

`.env` holdes ute av git og skal aldri committes.

## Publisere på Vercel og Neon

Den ekte siden kjører på [Vercel](https://vercel.com) (Hobby, gratis) med en PostgreSQL-database hos [Neon](https://neon.com) (gratis, region Frankfurt). Vercel har ingen varig disk, derfor brukes ikke SQLite der. Begrunnelsen står i [AD-5](.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/ARCHITECTURE-SPINE.md) og [hosting-storyen](.docs/implementation-artifacts/spec-hosting-and-launch-verification.md). Sensor trenger ikke dette for å kjøre appen: kommandoene under [Installere og starte](#installere-og-starte) bruker SQLite.

Sett disse miljøvariablene i Vercel (Settings → Environment Variables → Production). `DATABASE_URL` og `SECRET_KEY` legges inn som «Sensitive»:

| Variabel | Verdi |
|---|---|
| `APP_ENV` | `production` |
| `DEBUG` | `false` |
| `SECRET_KEY` | en lang, tilfeldig nøkkel: `uv run python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `ALLOWED_HOSTS` | domenet, for eksempel `g26-dvergsdal.vercel.app` |
| `DATABASE_URL` | tilkoblingsadressen fra Neon (Connection string) |

`vercel.json` legger funksjonene i Frankfurt (`fra1`). Deretter lages tabellene og kontoene fra en maskin med tilgang til databasen. Sett `DATABASE_URL` i terminalen først, så den aldri havner i en fil:

```powershell
$env:DATABASE_URL = 'lim-inn-adressen-her'
uv run manage.py migrate
uv run manage.py createcachetable
uv run manage.py create_admin <brukernavn> --role couple
```

Lukk terminalvinduet etterpå. Nye versjoner publiseres av Vercel når en pull request slås sammen i `main`. Endres en miljøvariabel, må siden deployes på nytt. `migrate` lager også innstillingene med plassholdere (alle priser 0 kr): brudeparet må fylle dem ut under **Innstillinger** i admin før noen svarer. Neons gratisnivå har bare kort gjenopprettingshistorikk, så sikkerhetskopiering er ikke løst ennå; se hosting-storyen.

## Mappestruktur

```text
.
├── vercel.json               Vercel: funksjonene kjører i Frankfurt (fra1)
├── config/                   Django-innstillinger, rot-URL-er, WSGI/ASGI, mellomvare og loggfilter
│   ├── env.py                Leser miljøvariabler og vakten for produksjon
│   ├── middleware.py         Mellomvare: X-Robots-Tag: noindex på hvert svar
│   ├── error_handlers.py     Feilsidene for hele nettstedet: brudeparets egne under /admin/, gjestenes ellers
│   ├── admin_rsvp.py         Kobler svarskjemaet inn under /admin/ for brudeparet og hjelperne (story 4.4 og 6.1)
│   ├── admin_household.py    Viser det lagrede svaret på husstandssiden i admin (story 6.3)
│   └── logging_filters.py    Loggfiltre: lenkekoder blir [code], gjestesøk blir [search], og like linjer begrenses
├── wedding/                  Dataeieren: modeller (også brukermodellen) og forretningslogikk
│   ├── rules/                Rene regelfunksjoner uten Django: summer, tellinger, frist, betalingsstatus, oppfølgingspunkter, forskjeller mellom svar og prisendringer
│   ├── services/             Den eneste koden som skriver til databasen: svar, samtykke, betalinger og betalingsrapporter, husstander, flytting, fjerning, nye lenker, innstillinger og innloggingsgrenser (rate_limits.py)
│   ├── rsvp/                 Svarskjemaet, brukt av både gjester og brudeparet: stegene, skjemaene, utkastet i informasjonskapselen, konflikter mellom svar (conflict.py), tilbaketrekking av samtykke (withdrawal.py) og oppsummeringen på «Se over svaret»
│   │   ├── views/            Visningene, delt i felles kode, stegene, sendingen og tilbudet om å fortsette et utkast
│   │   └── templates/rsvp/   Malene for et steg, «Se over svaret», kvitteringen «Svaret er sendt» (sent.html), «Slik betaler du» (pay.html) og delene (hvem som svarer, feiloppsummeringen, includes/pay-row.html med én betalingsrad)
│   ├── templatetags/         Malfilteret `kroner`, som skriver alle beløp likt (1 450 kr)
│   ├── selectors.py          Lesespørringer for visningene
│   ├── actors.py             Hvem som handler: gjest, admin, system eller operatøren som kjører create_admin
│   ├── links.py              Gjør en personlig lenkekode om til en gjest
│   ├── management/commands/  Kommandoer: seed_testdata fyller inn testdata, create_admin lager en ekte konto
│   ├── fixtures/             Testdata (seed.toml) og fasit (expected.toml)
│   ├── templates/wedding/    Grunnmalen (base.html), felles deler som varselet, lenkeforhåndsvisningen og bunnfeltet, og robots.txt
│   └── migrations/           Databasemigrasjoner
├── guests/                   Gjestesidene: forsiden og infosidene under /<kode>/, status, kvittering og betaling (status_views.py), personvernsiden (privacy.py), siden for ugyldige lenker og stilprøven /stil/
│   └── templates/guests/errors/  Feilsidene for 404, 500, 400 og CSRF, med rammen error_page.html ved siden av (story 1.8); siden for utløpt svarfrist, rsvp_closed.html, ligger ved siden av errors/ (story 2.1)
├── dashboard/                Sidene for brudeparet og hjelperne under /admin/: innlogging, Oversikt med «Trenger oppfølging», tellesidene, Gjester med søk og husstandssider, allergilisten, Betalinger og Innstillinger, og brudeparets egne feilsider. Én modul per område (for eksempel payments.py, attention.py, household_edit.py, moves.py, removals.py, link_rotation.py og login_limits.py)
├── static/                   CSS, JavaScript, fonter og bilder, alt fra egen server
│   ├── css/site.css          Stilarket: alle fargene, avstandene og skriftstørrelsene fra DESIGN.md
│   ├── css/style-sample.css  Oppsettet for stilprøven /stil/, lastes bare der
│   ├── js/                   Små skript som gjør sidene bedre, men ikke er nødvendige (alt virker uten JavaScript): totalsummen mens gjesten velger, «Sender …», «Kopier», varsel når man forlater skjemaet, og bekreftelser i admin
│   ├── fonts/                Imperial Script og EB Garamond som WOFF2, med lisens og README
│   └── img/                  Rikkes bilder (segl, blomster, blonderamme, illustrasjon, foto, ikoner), med README
├── tests/                    pytest-testene, én fil per område (for eksempel test_admin_payments.py, test_consent_withdrawal.py og test_guest_moves.py). test_expected_results.py sjekker tallene mot fasiten, og test_architecture_imports.py passer på at modulene ikke importerer hverandre på tvers
├── tools/                    Hjelpeskript for utviklere: prepare_images.py lager bildene i static/img/
├── docs/                     Referansestoff: sensorveiledningen og manuell testplan
├── .docs/                    Det som lages underveis: planlegging og implementering (BMAD)
├── .logs/rikke/              Logg over KI-økter og issues.md med åpne punkter
├── .github/workflows/        GitHub Actions: tester og kodesjekker
├── _bmad/                    BMad-oppsett og skript
├── .claude/skills/           BMad-skills, sesjonslogg-skillen og designskillen Impeccable som KI-agenten bruker
├── .impeccable/config.json   Innstilling for Impeccable: telemetri av
├── manage.py                 Djangos kommandolinjeverktøy
├── pyproject.toml, uv.lock   Avhengigheter og verktøyoppsett, låst med uv
├── .python-version           Python 3.14
├── .env.example              Alle innstillingene med eksempelverdier
├── .gitattributes            Linjeskift for Impeccable-skriptet og robots.txt (alltid LF)
├── AGENTS.md                 Instruksjoner for KI-agenter
└── CLAUDE.md                 Laster inn AGENTS.md og sensorveiledningen, og krever sesjonslogg
```

Hvorfor koden er delt slik, står i arkitekturen under.

`.docs/` og `docs/` har forskjellige roller: `.docs/` er det BMad-verktøyene lager (stien er satt i `_bmad/config.toml`), mens `docs/` er fast referansestoff.

## Dokumentasjon

- [Sensorveiledning del 1](docs/sensorveiledning/sensorveiledning-del1.md): vurderingskriteriene arbeidet styres etter
- [Instruksjoner for KI-agenter](AGENTS.md)
- Planleggingsdokumenter i [.docs/planning-artifacts/](.docs/planning-artifacts/):
  - [Product brief](.docs/planning-artifacts/briefs/brief-aill-handle-it-2026-09-23/brief.md)
  - [PRD](.docs/planning-artifacts/prds/prd-aill-handle-it-2026-11-07/prd.md)
  - [UX: utseende (DESIGN.md)](.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md) og [oppførsel (EXPERIENCE.md)](.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md)
  - Arkitektur: [forklart på norsk](.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/oversikt.md), [reglene koden følger (ARCHITECTURE-SPINE.md)](.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/ARCHITECTURE-SPINE.md) og [begrunnelsen for hvert valg](.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/.memlog.md)
  - [Epics og stories](.docs/planning-artifacts/epics.md)
- Implementering i [.docs/implementation-artifacts/](.docs/implementation-artifacts/): spesifikasjon per story og [sprintstatus](.docs/implementation-artifacts/sprint-status.yaml)
- [Manuell testplan](docs/manual-test-plan.md)
- [Sesjonslogg](.logs/rikke/): prompts, KI-økter og beslutninger, koblet til commits, og [åpne punkter](.logs/rikke/issues.md)
- [KI-verktøy](.logs/rikke/README.md#ki-verktøy): Prosjektet er laget med Claude Code. Story 4.3–8.6 ble bygd med Codex (OpenAI) 28. og 29. november, mens Claude Code hadde nådd bruksgrensen. Claude gikk gjennom arbeidet før det ble merget.

## Bilder

Alle bildene i [static/img/](static/img/) er Rikkes egne eller bilder av stedet som Rikke har lov til å bruke. [static/img/README.md](static/img/README.md) viser kilden til hver fil, og filene lages på nytt med `uvx --with pillow==13.0.0 python -I tools/prepare_images.py` fra rotmappen. Pillow trengs bare til dette skriptet og er ikke en avhengighet for appen.

## Fonter og lisenser

Skriftene Imperial Script og EB Garamond ligger i [static/fonts/](static/fonts/) og er lisensiert under SIL Open Font License 1.1. Lisensene ligger ved siden av fontfilene, og [static/fonts/README.md](static/fonts/README.md) viser hvor filene er hentet fra og kommandoene som laget dem.

Designskillen [Impeccable](https://github.com/pbakaus/impeccable) i [.claude/skills/impeccable/](.claude/skills/impeccable/) er lisensiert under Apache-2.0. Lisensen og NOTICE.md ligger i mappen, og [AGENTS.md](AGENTS.md) beskriver hvordan den brukes i prosjektet.

## Medlemmer

- Rikke Dvergsdal
