# Pretest-polish del 1: betalingsskjemaet, fokus og P3-funnene

## 2026-12-04 kl. 09:06 — Rikke

### Oppgave
Første del av pretest-polish-storyen etter Impeccable-gjennomgangen (PR #98): rette funnene DW-89 til DW-100 som Claude kan gjøre alene. Orkestratoren skrev blant annet ordrett:

> «Impeccable-funnene DW-89 til DW-100: betalingsskjemaet med fieldset/legend, valgkontroll, kolon, inputmode og 180 px-overløp, fokusringen i Svarfrist og P3-punktene. […] Ikke gjør DW-101/DW-102 (Rikkes valg) […]. Følg DESIGN.md. […] Bekreft visuelle endringer med skjermbilder i Edge (Playwright), bred og smal.»

Rammen var Rikkes «Gjør det du kan gjøre, så gjør vi det som trenger meg» (2026-12-04).

### Plan
- Egen worktree og gren `fix/polish-design-1`. Arbeidet er delt i PR-er etter område. Dette er den første (betalingsskjema, fokus, P3). Tellesider, brytepunkter, metadata og kontrasttema kommer i neste.
- `bmad-build` i den lette løypa (ingen migrering). Specen er godkjent av Claude på fullmakten: [spec-pretest-polish-payment-form-and-focus.md](../../.docs/implementation-artifacts/spec-pretest-polish-payment-form-and-focus.md).
- Før- og etterskjermbilder i Edge (Playwright) ved 1280, 360 og 180 px. Tab gjennom «Svarfrist», med `outline-style` målt ved hvert stopp.
- Tre reviewere som underagenter: Blind Hunter, Edge Case Hunter og Verification Gap.

### Resultat
- **Commits:**
  - `bf5f91e` spec
  - `020d1e2` kode og tester
  - `9af071d` DESIGN.md
  - `1c03b17` rettelser etter gjennomgangen
  - `ee5ccc2` dokumenter
- **Betalingssiden** (`/svar/betal/`) bruker nå de samme komponentene som resten av skjemaet:
  - tekstfelt med etiketten over;
  - spørsmålet «Hvordan betalte du?» som `legend` i et fieldset;
  - 26 px valgrader for «Vipps» og «Bank»;
  - ingen kolon etter etikettene;
  - `inputmode="numeric"` på beløpet;
  - feil som «Feil: …»-linjer med `aria-describedby`.
- **Knappetekst ved 200 % zoom:** knappene bryter lange ord (`overflow-wrap: anywhere`). Ved 180 px gikk sideveis rulling fra 4 til 0.
- **Fokusringen i «Svarfrist»:** den blir nå stående når Tab går inn i dag, måned og år. Edge målte `solid, none` før og `solid, solid` etter.
- **P3-funnene:**
  - Avslutningslinjen på betalingssiden vises bare når en betaling er meldt og siden ikke viser feil.
  - Samtykkeknappene på kvitteringen er en egen gruppe med luft.
  - Admin-navigasjonen følger de brede sidene på PC.
  - «Lag ny lenke til …» har fått luft over seg.
  - Løpende tekst har `text-wrap: pretty`.
  - `/stil/` viser også tekstfelt, valgkontroll, admin-panel, statusmerker og begge dialogene.
- **Funnet underveis:** `.form-sheet p { margin: 0 }` overstyrte avstanden over avslutningslinjen og «Til invitasjonen». Den avstanden er rettet.
- **Tester:**
  - 12 nye eller endrede tester. Åtte av dem feilet mot den gamle koden.
  - Hele pakken, ruff, djLint og `makemigrations --check` er grønne.
  - MT-128 i den manuelle testplanen har Edge-målingene.
- **Dokumenter:**
  - DW-89 til DW-100 er satt til ferdig i deferred-work.md, og linjene er krysset av i pretest-polish-storyen.
  - DESIGN.md har fått to daterte merknader: fokusringen under Focus ring, og tekstbryting under Typography.
- **KI-styring:**
  - Specen sa `:focus` for datofeltet. Målingen i Edge viste at verken `:focus-visible` eller `:focus` gjelder når fokus står inne i dag/måned/år, bare `:focus-within`. KI endret løsningen etter målingen i stedet for å stole på planen, og skrev avviket i specen.
  - To reviewere viste at den første regelen også ga ring ved museklikk på en nedtrekksliste. KI snevret regelen inn til dato- og tidsfelt.
  - Edge Case Hunter fant at avslutningslinjen sto sammen med en feilmelding etter en mislykket retting. Det ble rettet.
  - KI avviste fem forslag med begrunnelse i triageloggen. Ett av dem var å gi radiogruppen rød kant ved feil: DESIGN.md sier «no border on the group».
- **Ikke gjort, med vilje:**
  - DW-101 og DW-102, som er Rikkes valg.
  - Kontrasttema og skjermleser.
  - MT-11 måles på nytt i neste PR (DW-26), fordi `text-wrap: pretty` kan endre linjeskift i heltefeltet.

### Åpne punkter
Ingen nye. Punktet «Rett Impeccable-funnene DW-89 til DW-100» i issues.md er lukket.
