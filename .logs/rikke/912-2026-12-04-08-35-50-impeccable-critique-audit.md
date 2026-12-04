# Impeccable critique og audit

## 2026-12-04 kl. 08:35 — Rikke

### Oppgave
DW-68 fra Epic 2-retrospektivet: kjør Impeccable (`critique` og `audit`) på de viktigste gjeste- og adminsidene og `/stil/`, før den lokale brukertesten. Bare rapport, ingen kodeendringer. Orkestratoren skrev blant annet ordrett:

> «Du skal IKKE rette noe i koden her. Hvert funn føres: i triageloggen i en ny, kort spec (`.docs/implementation-artifacts/spec-impeccable-critique-audit.md`) med alvorlighetsgrad og side; som oppføring i `deferred-work.md` rutet til pretest-polish-storyen (`spec-pretest-polish.md`) eller avvist med begrunnelse. Funn som strider mot DESIGN.md, eller er dristige forslag som endrer farger, skrift eller komponenter, er Rikkes valg.»

Rammen var Rikkes «Gjør det du kan gjøre, så gjør vi det som trenger meg» (2026-12-04) og AGENTS.md om Impeccable: designet står i DESIGN.md og EXPERIENCE.md under `.docs/planning-artifacts/ux-designs/`, ingen `init`/`document`, ingen PRODUCT.md/DESIGN.md i rotmappen, ingen hook, live-modus eller telemetri.

### Plan
- Egen worktree og gren `docs/impeccable-gjennomgang`. Appen startet med `migrate` og `seed_testdata` slik README sier (på port 8137, så andre økter ikke kolliderer).
- Playwright mot Edge (kjørt med `uv run --no-project --with playwright`, ingenting lagt til i prosjektet): skjermbilder av 28 sider i 1280 og 360 px, axe-core, 25 Tab-trykk per side, sjekk av sideveis rulling og små trykkflater, og ekstra kjøringer i 320, 180 px, 200 % tekst, 390/500 px høyde og tvungne farger.
- Impeccables egen detektor (`impeccable detect`) på gjesteadressene og malmappene. Kritikken (vurdering A) skrevet før detektorresultatet ble lest.
- Egenkontroll i stedet for tre reviewere: hvert funn stikkprøvd i koden eller i en ny nettleserkjøring.
- Spec: [spec-impeccable-critique-audit.md](../../.docs/implementation-artifacts/spec-impeccable-critique-audit.md).

### Resultat
- **Spec** `2667c8f`: metode, kritikk (Nielsen 30/36 for gjestesidene, 28/36 for admin), audit (15/20), triagelogg med 18 funn (I-01 til I-18) og to spørsmål til Rikke.
- **deferred-work.md og pretest-polish-storyen** `06c1c58`: DW-68 lukket med lenke til specen. Nye oppføringer DW-89 til DW-106: tolv rutet til pretest-polish (1 P1, 5 P2, 6 P3), to til Rikke (DW-101, DW-102) og fire avvist. Pretest-polish-storyen har fått en egen avkrysningsliste for funnene.
- **Viktigste funn:** betalingssiden for gjester (`/svar/betal/`) er den eneste siden bygd av Djangos standardskjema: radiogruppen mangler `fieldset`/`legend` (P1, WCAG 1.3.1), radioknappene er nettleserens 13 px-knapper i stedet for DESIGN.md sin valgkontroll, etikettene har kolon («Hvem betalte? (valgfritt):»), beløpsfeltet mangler `inputmode="numeric"`, og knappeteksten «Oppdater betalingsopplysningene» går ut av knappen ved 180 px. I Innstillinger forsvinner fokusringen i datofeltet etter første Tab i Edge.
- **Godt:** axe fant 0 brudd på 28 sider, alle fokusringer ellers synlige i riktig farge, ingen sideveis rulling i 360, 320 eller med 200 % tekst, og tokenkontrastene er 4,95:1 til 9,35:1.
- **KI-styring:** KI avviste to av sine egne førsteinntrykk etter kontroll. Den tomme blonderammen under «Området rundt» var et skjermbildeartefakt av `loading="lazy"` (bildet lastes, `naturalWidth` 440). Detektorens advarsel om bred bokstavavstand på stedet i heltefeltet ble avvist fordi DESIGN.md låser nettopp den avstanden («briefen vinner»). To forslag som ville endret komponenter eller oppførsel (kortere allergisteg, smalere søkeknapp på PC) ble ikke rutet til bygging, men lagt fram for Rikke.
- **Ikke gjort, med vilje:** Impeccables overlay i nettleseren (krever `live-server`, som ikke er satt opp) og lagring av kritikken i `.impeccable/critique/` (specen er referansen). Admin-sidene fikk ikke detektorens URL-skann fordi de krever innlogging. Tvungne farger ble ikke vurdert: emuleringen i Edge malte ikke siden om, så DW-27 eier fortsatt den sjekken. Ingen kode endret, så testpakken ble ikke kjørt.

### Åpne punkter
- **Rikke:** skal allergisteget skjule kategoriene for en person når «Ingen allergier eller matbehov» er krysset av? (DW-101)
- **Rikke:** skal «Søk» på Gjester være like bred som panelet på PC, eller stå ved siden av feltet i naturlig bredde? (DW-102)
- Rettelsene DW-89 til DW-100 gjøres i pretest-polish-storyen.
