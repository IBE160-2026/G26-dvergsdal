# Betalingsliste og oppfølging

## 2026-11-29 kl. 07:55 — Rikke

### Oppgave

> Fortsett nå byggingen av nettsiden. Story 5.3 er neste.
>
> Gjenbruk `payment_status` med aktive betalinger og svarstatus. Kontroller betalingslisten, avvik og oversiktstall mot `expected.toml`, og vis beregnet status i registreringsbekreftelsen.
>
> Når du er ferdig med en story fortsetter du med neste.

Brukeren ba om å holde kontekstvinduet lite med parallelt arbeid, og delegerte prosjektvalgene. Etter avbruddet ba hun om «fortsett».

### Plan

- Les vurderingsgrunnlaget og Epic 5, og bruk samme betalingsregel for liste, oversikt og bekreftelse.
- La subagenter skrive uavhengige tester og neste stories. Integrer, test og commit hver story for seg.
- Viderefør oppfølging av rapporterte tilbakebetalinger til Story 6.2.

### Resultat

- Bygde Betalinger (Story 5.3, `ae1e745`). Sammenlignet statusen for alle sju husstander, rapportavvikene, listesummene og oversiktstallene med den uendrede håndregnede fasiten. Registreringsbekreftelsen viser beregnet status. En uavhengig gjennomgang fant at en umulig refusjon kunne nå bekreftelsen og at store heltall kunne overskride databasens område. Refusjonen blir nå stoppet i skjemaet, og beløpsgrensen håndheves også i tjenesten.
- Gjesten ser restbeløp eller refusjon fra egen rapport (Story 5.4, `bdd8998`). KI valgte å skjule betalingsinstruksjonene når rapporten dekker totalen, samtidig som gjesten fortsatt kan korrigere rapporten. 96 målrettede tester besto.
- Brudeparet kan justere og nullstille betalingsmeldingen (Story 5.5, `bb7a38e`). KI valgte å kreve en unik effektiv melding ved konflikt, og varslet navngir husstanden. HTTP-testene fanget en feil referanse i gjestevisningen. Den ble rettet til å bruke husstanden fra gjesteaktøren. Etter rettingen besto 90 målrettede tester.
- Hjelpere kan lese innsendte svar (Story 6.1, `1f4ef5e`). 39 tester i de berørte modulene besto. Oppfølgingslisten (Story 6.2, `0dd8a38` og `3ad89fe`) viser de første to punktene, lar paret merke og angre og tar med rapportert tilbakebetaling. 67 målrettede tester besto. Edge-verifikasjonen målte svarlinjen til y=506 på 360 × 560.
- Nettleserkjøringene for Story 5.3 til 6.2 er ført i [den manuelle testplanen](../../docs/manual-test-plan.md).

- Story 6.3–6.5 la til gjestesøk, kopierbare lenker, husstandsredigering og skrevet fjerningsbekreftelse. Gjennomgangen fanget at en gammel opprettingsforespørsel kunne gjenskape en fjernet husstand. Innsendings-ID-en beholdes for å stoppe omspilling.
- Story 6.6 begrenser feil ved innlogging. En ren arbeidskopi med låste avhengigheter startet med README-stegene. Et sjette ugyldig forsøk på samme brukernavn svarte 429.
- Story 7.1–7.3 la til personvern med retur til utkastet, tilbaketrekking av samtykke og en dialog som bevarer utkast ved eksplisitt avgang. Seed bruker tilbaketrekkingstjenesten for Synne. Tallfasiten er uendret. Edge-verifikasjonen av avgang dekket fokus, Escape og bevaring av et ufullstendig svar.

- Hele testpakken ga 1 891 beståtte. Den siste testen hadde en utdatert forventning til skript på et delvis svar og besto etter retting. Den ekstra regresjonstesten for avgang på kontrollsiden besto også. Edge bekreftet at avgang fra kontrollsiden ikke sender svaret.

### Åpne punkter

- Story 7.3 trenger fysisk test i iOS Safari og Messenger. Nettleserens lukkevarsel er utelatt fordi det samme varselet ville slått inn ved vanlig oppdatering.
- Story 7.4 har manglende opplysninger om programtider, adresse og transport i innholdsutkastet.

