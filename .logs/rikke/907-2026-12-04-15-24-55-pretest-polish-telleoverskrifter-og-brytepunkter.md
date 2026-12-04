# Pretest-polish: telleoverskrifter, brytepunkter, forhåndsvisning og kontrast

## 2026-12-04 kl. 15:24 — Rikke

### Oppgave
Dette var del 2 av pretest-polish for design og tilgjengelighet. Koordinatoren ga dette oppdraget: «DW-77 (dobbelt kolon i telleoverskrifter), DW-81 (`:target`-markering), DW-29/34 (px-brytepunkter og avstandstokens), DW-28 (`og:title`), DW-27 (hvit sirkel bak programikonene) … Hvis tvungne farger ikke kan sjekkes i Edge, skriv det.» Del 1 er PR #100, se [909](909-2026-12-04-09-06-43-pretest-polish-betalingsskjema-og-fokus.md).

### Plan
- Spec: [spec-pretest-polish-counts-breakpoints-preview-contrast.md](../../.docs/implementation-artifacts/spec-pretest-polish-counts-breakpoints-preview-contrast.md). Claude godkjente den på Rikkes delegasjon.
- Arbeidet ble gjort i en egen worktree (`fix/polish-design-2`), med bmad-build og tre gjennomlesere (Blind Hunter, Edge Case Hunter, Verification Gap).
- Alt ble målt i Edge med Playwright, både bredt og smalt, med 16px og 20px tekst og med tvungne farger.

### Resultat
- **DW-77:** `count_heading` setter bare inn kolon når tittelen ikke allerede har en. Ellers brukes «·» (`dashboard/counts.py`).
- **DW-81:**
  - Telefonlista markerer målraden med en grønn stolpe og en lys flate.
  - På PC markerer `static/js/admin-row-target.js` tabellraden, ruller den fram og gir den fokus.
  - Etter lagring får raden ikke fokus, så skjermleseren leser «Svaret er lagret.» først. Dette kom fra Edge Case Hunter.
- **DW-29:** de siste px-brytepunktene er gjort om til em. Tre like blokker er slått sammen.
- **DW-34:** avstandene på 4px i svarskjemaet bruker nå `--space-1`. Polstringen `20px 18px` i skjemaarket ble stående med vilje (begrunnet i specen).
- **DW-28:** lenkeforhåndsvisningen viser «Bryllupsinvitasjon» med teksten «Åpne lenken for å se den.».
- **DW-27:**
  - Med tvungne farger får programikonene en hvit sirkel.
  - Tvungne farger kunne emuleres i Edge, og sirklene vises der.
  - Ekte kontrasttema i Windows står som MT-130, som Rikke må kjøre selv.
- **Funnet underveis:** varsler som lå rett på den grønne admin-sida, hadde tilstandsfargen sin på grønt, med kontrast på rundt 1,6:1. De har nå en krembakgrunn.
- **DW-26 (målt):**
  - På 360 × 560 består siden.
  - På 320 × 568 feiler MT-11 (578px). Grunnen er at «Hardingasete · Hardanger» brytes over to linjer.
- **Commits:**
  - `17c6785` spec
  - `4f419cb` kode
  - `c21da0d` DESIGN.md
  - `6107abb` rettelser etter gjennomgangen
  - `22bda3c` dokumenter
  - en djlint-formatering og en sammenslåing med main (min DW-107 ble DW-109)
- **Sjekker:** ruff, djlint og makemigrations er grønne. Hele pytest-kjøringen etter sammenslåingen er grønn. Ingen migrasjon.
- **Styring av KI:** Edge Case Hunter viste at KI hadde gitt den nye krembakgrunnen en fokusring for lyse flater, men ringen tegnes utenfor varselet, på grønt (1,8:1). Overstyringen ble fjernet. KI ville også gjøre «Svaret er lagret.» til en live-region. Det ble avvist fordi varselkomponenten forbyr live på et varsel som finnes når siden lastes. I stedet får raden ikke fokus etter lagring.

### Åpne punkter
- MT-11 på 320 × 568: avgjør om stedslinja i heltefeltet skal strammes inn eller polstringen gjøres mindre på små telefoner, eller om 578px kan godtas.
- MT-130: kjør ekte kontrasttema i Windows på Program og se at ikonene står i hvite sirkler.
- DW-109: «Senger totalt: 3 personer» bør leses sammen med Rikkes gjennomgang av admintekstene.
