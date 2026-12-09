# Runde fire: mindre blader, mørkere treskilt, større hjørner og ny blomsterlinje

## 2026-12-08 kl. 21:40 — Rikke

### Oppgave
Rikkes mobiltest av runde tre (MT-143), ordrett: «Bladene på alt av tre utenom rammene blir litt for store. Og hjørnene på den store trebiten nederst på siden er doble. Menyen holder seg på en linje. Fortsatt ingen konvolutt. På blomstene over og under "alt om helgen" er det gjort en dårlig klippejobb.» Senere: «Blomstene på forsiden som ligger over arket kan være litt større.»

### Plan
- Finne årsakene i nærbilder av demoen i telefonoppløsning. Vise Rikke ferdige prøver og stille ett spørsmål om gangen.
- Skrive [spec-runde-fire-justeringer.md](../../.docs/implementation-artifacts/spec-runde-fire-justeringer.md), og så bygge med bmad-build: en byggeagent, tre gjennomganger og retting. Prøvene ligger i `.working/runde-fire/`.
- Forrige økt: [891-…-runde-tre-justeringer.md](891-2026-12-08-17-23-25-runde-tre-justeringer.md).

### Resultat
- **Årsaker funnet av KI:**
  - Hjørnebildene i treskiltet hadde med en bit av skiltets kantlist, så hvert hjørne fikk to kanter.
  - Blomsterlinja (20) er hvite blomster på hvit bakgrunn. KI prøvde tre måter å klippe på. Alle ga enten hule blomster eller hvite kanter langs stilkene, og KI rådet Rikke til å lage bildet på nytt. Rikke la inn en ny, gjennomsiktig PNG (25).
- **Hvordan Rikke styrte prøverundene:**
  - KIs variant B/C for knappene (ni-deling) ga stripete midtparti og ble forkastet av KI selv.
  - Varianten der knappene ble bygd som skiltet, ble valgt for skiltet (C), men Rikke ville ikke ha knappen mindre: «ikke gjør svar-knappen mindre».
  - En lys strek på den lange knappen var en feil i KIs eget bildeutsnitt, ikke på siden.
  - Rikke syntes skiltet ble «hakket for mørkt» og valgte en mellomting (13 %).
  - Begge forslagene til flate kanter (F og G) ble avvist: «vi gjør ikke endring på kantene».
  - For Svar-knappen laget KI en høyere plakett, så bladene ble mindre mens knappen beholdt størrelse og kant: «ble bra!».
  - Hjørneblomstene: Rikke valgte «litt større» (46 % / 62 %). Byggeagenten målte at 62 % la blomster under «Se svaret» hos gjester som har svart. Rikke valgte da like store hjørner, 57 % (Y).
- **Bygget** (2b257d2–a9dd30d):
  - `treknapp-nav.png` med 15 px ender;
  - skilthjørner på 36 px uten kantlist;
  - skiltet mørkere (kontrasten for kremteksten gikk fra 4.65 til 5.50:1);
  - hjørneblomster på 46 % / 57 %;
  - `blomsterlinje.png` laget fra 25 med kremfarget strek.
- **Gjennomgang** (17 funn, se specens Review Triage Log):
  - Rettet i 4466a16:
    - tester for plakettens høyde, blomsterlinjas farge og skiltets mørkning;
    - utdaterte størrelser i dokumentasjonen;
    - en tydelig feilmelding i bildeskriptet;
    - MT-145 som egen rad for telefontesten.
  - To eldre feil ble funnet ved å måle etter svarfristen, og ført i `deferred-work.md`.
- **Verifisert:** `uv run pytest` ga 2331 bestått og 4 hoppet over. ruff og djlint er rene. Bildeskriptet ble kjørt to ganger uten endringer i git. Playwright-målingen for tre husstander i sju størrelser er bestått (MT-144). Specen er satt til `done` (ae01dcd).
- MT-143 er ført med Rikkes funn. Punktet om å teste runde tre på telefon er lukket.

### Åpne punkter
- **Rikke:** test runde fire på telefonen etter deploy (MT-145): bladene, skiltet, hjørneblomstene og blomsterlinja.
- Konvolutten (del B) er fortsatt ikke bygd.
- Utsatt i deferred-work: etter svarfristen ligger hjørneblomsten under «Ring oss» på PC for gjester som ikke har svart, og heroen er 27 px for høy på små telefoner i samme tilstand. Begge feilene er eldre enn runde fire.
