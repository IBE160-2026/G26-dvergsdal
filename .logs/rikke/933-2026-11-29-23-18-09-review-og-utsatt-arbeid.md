# Review av 23 stories og oppfølging av utsatt arbeid

## 2026-11-29 kl. 23:18 — Rikke

### Oppgave

> Du får nå to oppgaver som du skal gjøre, først punkt 1 så punkt 2:
>
> 1. **Fullfør review av de 23 storyene som står til review.** Begynn med å kontrollere at implementasjonen og testene oppfyller storyens akseptansekriterier. IKKE oppdater status til `done` når reviewen er gjennomført.
> 2. **Ta de åpne punktene i `deferred-work.md` inn i riktige stories.** Prioriter ting som påvirker personvern, sikkerhet, svar og betaling. Avklar også hvilke punkter som faktisk skal vente til hosting eller brukertest.
>
> Ikke stopp arbeidet for å spørre meg om ting eller av andre grunner. Fortsett til oppgaven er ferdig. For å begrense størrelsen på contextvinduet bruk eks subagenter

### Plan

- Kartlegg de 23 sprintoppføringene og les akseptansekriterier, implementasjon og tester ved `abebc12`. Fordel epics 4–7 mellom tre subagenter og sammenhold funnene med Epic 8, testsuiten og nettleserbevis.
- Før daterte vurderinger og oppfølgingspunkter i storyfilene. Gå deretter gjennom utsatt arbeid og lenk hvert åpent punkt til eier og tidspunkt.

### Resultat

- 23 reviews med vurderinger av akseptansekriterier. Sprintfila og eksisterende statusfelt ble beholdt etter Rikkes instruks. Sju spec-filer hadde allerede `done` og 7.4 hadde `in-progress`, mens sprintfila viser `review` for alle åtte. KI fulgte sprintfila for å velge omfang og registrerte funn som åpne oppgaver. Reviews ligger i `55fd457`, `9a616cc`, `ca9b142`, `514aba5`, `633f93c` og `842912a`.
- 88 kildeoppføringer ble avstemt. Beholdt 32 tidligere avklaringer, bekreftet ytterligere 14 mot gjeldende dokumentasjon, kode og tester og knyttet 42 oppfølgingspunkter til 22 stories. KI la inn egne stories for lokalt arbeid før brukertest og for den senere produksjonskontrollen. Vurderte og beholdt Rikkes beslutning om lokal brukertest med fiktive data. Kilde og destinasjon lenker til hverandre. [Prioritert oversikt](../../.docs/implementation-artifacts/deferred-work.md), commit `e317036`.
- `uv run pytest` ga 1 949 beståtte. Ruff lint, djLint, Django systemkontroll, migrasjonskontroll og `git diff --check` bestod. Ruff format rapporterte fem eksisterende migrasjoner og `wedding/rsvp/payment_forms.py`. Formatoppfølgingen ligger i 1.1.
- Ny kontroll i Edge ved 360, 320 og 180 CSS-piksler bekreftet infosidene uten vannrett rulling. Med fiktiv parkonto, tastatur og JavaScript av ble flytting, lenkerotasjon og samtykkeregistrering gjennomført. Resultatene ligger i storyene og [testplanen](../../docs/manual-test-plan.md), commit `2e40b0e` for MT-120 og MT-121.

### Åpne punkter

- Før lokal brukertest skal oppfølgingen begynne med samtykke, vern av allergidata, kladd og logging. Deretter følger revisjonskonflikter, innstillinger, beløp, betalingsbekreftelse og flytting. Hver story har presise gjenstående kode- og testpunkter. [Prioritert oversikt](../../.docs/implementation-artifacts/deferred-work.md)
- Før innlevering gjenstår formatkontrollen i 1.1 og kvalitetssikringen av innhold og kjørebeskrivelse. Reelle enhets- og skjermleserkontroller ligger i [pussestoryen](../../.docs/implementation-artifacts/spec-pretest-polish.md).
- Hostingavhengige kontroller krever valgt host og testdomene. Fakta i Story 7.4 avventer bekreftet informasjon fra paret eller stedet. [Hostingstory](../../.docs/implementation-artifacts/spec-hosting-and-launch-verification.md)
