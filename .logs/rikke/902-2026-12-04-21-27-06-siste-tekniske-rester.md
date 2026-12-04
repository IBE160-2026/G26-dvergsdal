# Siste tekniske rester i deferred-work (DW-111, DW-112, DW-108, DW-110)

## 2026-12-04 kl. 21:27 — Rikke

### Oppgave
Del av runden der Rikke sa: «Gjør det du kan gjøre, så gjør vi det som trenger meg». Orkestratoren ga denne underagenten de siste tekniske restene i `deferred-work.md`:

> 1. DW-111: flytting av en gjest til en annen husstand sjekker ikke om noen der allerede har et navn som leses likt. Bruk samme regel som husstandsskjemaet fikk i PR #106 (DW-33).
> 2. DW-112: går man tilbake etter en bekreftet betaling og sender skjemaet på nytt, får forhåndsvisningen en ny engangs-id, slik at en ny bekreftelse kan lagre betalingen én gang til. Vurder og rett, eller avvis med begrunnelse […]. Sjekk i nettleser (Playwright, Edge) om det skjer.
> 3. DW-110 […] og DW-108 (varsel ved tom adresse): gjør dem hvis de er små og tydelige, ellers la dem stå med begrunnelse.

### Plan
- Tre PR-er, én per område, hver med `bmad-build` (lett løype, ingen migrering), tre reviewere (Blind Hunter, Edge Case Hunter, Verification Gap) og triagelogg i specen. Specene ble godkjent av Claude på Rikkes fullmakt (CLAUDE.md 2026-11-30).
- Specer: [spec-8-1-move-refuses-same-name.md](../../.docs/implementation-artifacts/spec-8-1-move-refuses-same-name.md), [spec-5-2-back-and-resend-is-a-replay.md](../../.docs/implementation-artifacts/spec-5-2-back-and-resend-is-a-replay.md), [spec-hosting-warn-without-client-address.md](../../.docs/implementation-artifacts/spec-hosting-warn-without-client-address.md).
- DW-112 ble først gjenskapt i Edge før koden ble rørt.

### Resultat
- **PR #107 (DW-111, slått sammen):** `move_guest` og valgsteget på flyttesiden avviser en person med et navn som leses likt i mål-husstanden («Mål-husstanden har allerede en person som heter «…». Gi en av dem et navn som skiller dem, for eksempel med etternavnet, før du flytter personen.»). Commits 8430194, aacf7b1, c6ee349, 36049a0. MT-132 bestått i Edge med og uten JavaScript.
  - KI foreslo bare navnesjekken i valgsteget. Edge Case Hunter viste at paret da kunne bli bedt om å gi nytt navn for en flytting som uansett ville blitt avvist fordi mål-husstanden var full; valgsteget sjekker nå full husstand først, i samme rekkefølge som tjenesten (rettet).
  - Feilen sto i en `role="alert"` som var der fra start, uten kobling til lista; nå har lista `aria-invalid`, `aria-describedby` og fokus (rettet).
  - Den delte regelen fra DW-33 lot myk bindestrek, ordbinder og retningsmerker slippe gjennom; de er lagt til (rettet).
  - Full testkjøring fant at `widget.attrs.update(...)` ble lest som en ORM-skriving av AD-3-vakten; skrevet om til enkelttilordninger (rettet før push).
- **PR #108 (DW-112, slått sammen):** gjenskapt i Edge: 123 kr registrert, Tilbake, «Vil du sende inn skjemaet på nytt?», bekreft → to rader. Rettet ved at betalingsskjemaet får engangs-id-en når det vises (skjult felt), og forhåndsvisningen signerer den. Etter rettingen gir samme kjøring meldingen «Denne betalingen var allerede registrert …» og én rad (MT-133). Commits a45d7c2, de855c2, 5ed1043.
  - **Gjennomgangen fant en feil KI selv hadde laget:** med én id per skjema delte to forhåndsvisninger fra samme skjema id. Forhåndsviste paret 500, gikk tilbake og bekreftet 700, ble 500-bekreftelsen kalt «allerede registrert» uten å være lagret (Blind Hunter og Edge Case Hunter, bevist med test). Bekreftelsessteget sjekker nå husstand, type og beløp og viser siden på nytt med ny id (rettet).
  - En refusjon av hele saldoen som ble sendt på nytt, traff refusjonsgrensen i stedet for gjentakelsesmeldingen (rettet: sjekken går før grensen).
  - Reviewerens forslag om et skjult `UUIDField` i skjemaet ble avvist: en ødelagt id ville blitt en usynlig skjemafeil.
  - De andre nivå 2-flytene lager fortsatt ny id per forhåndsvisning: ført som DW-113.
- **PR (DW-108, denne grenen):** med `APP_ENV=production` logger mellomvaren `Rate limit has no client address (empty|not a plain IP address): address limits are off`, med eget loggbudsjett og aldri selve verdien. Commits 02a24bd og review-rettelsene etter.
  - **DW-110 står, men med rettet begrunnelse.** KI skrev i specen at rettingen krever limiterens egen skrivevei. Edge Case Hunter viste at det er feil: kø/lås-feil kastes før `cache.set`, så en tapt skriving betyr allerede en avvist skriving, og endringen er liten. KI godtok funnet, men lot DW-110 stå fordi 6.6-gjennomgangen bevisst bestemte at en tapt skriving skal gi 429-teksten (testen `test_a_lost_write_still_refuses_the_login_as_too_many_attempts`); å snu en tidligere review-beslutning bør være en egen endring. Skrevet i DW-110 og specen.
- Tester: hele pakken grønn i hver gren før push (siste: 2239 bestått, 4 hoppet over); ruff, djLint og `makemigrations --check` rene. Ingen migreringer.
- Lukket i `issues.md`: DW-111 (i #107) og varselet for tom adresse (DW-108). Oppdatert: DW-110-linja.

### Åpne punkter
- **Rikke:** etter neste deploy, se i Vercel → Logs at linja `Rate limit has no client address` ikke dukker opp ved vanlige sidevisninger (åpen lanseringssjekk i hostingstoryen).
- DW-110 (tapt skriving gir 429-teksten) og DW-113 (Tilbake og «send på nytt» i de andre nivå 2-flytene) står i `deferred-work.md`; Claude kan ta dem.
