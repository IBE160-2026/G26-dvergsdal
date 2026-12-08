# Runde to: nytt utseende (del A)

## 2026-12-08 kl. 10:21 — Rikke

### Oppgave
Rikke startet `/bmad-build` og valgte å fortsette den eneste aktive specen, [spec-runde-to-nytt-utseende.md](../../.docs/implementation-artifacts/spec-runde-to-nytt-utseende.md) (del A av konvolutt-specen), med svaret «1». Målet var å bygge utseendet hun godkjente i runde to av prototypene (2026-12-07) inn i gjestesidene.

### Plan
- Specen var `ready-for-dev`, så bmad-build gikk rett til steg 3 (implementering).
- Arbeidet ble gjort i en egen worktree, `C:\Rikke IBE160\AI'll handle it-utseende`, på grenen `feature/runde-to-nytt-utseende`, fordi andre økter kan dele hovedmappa.
- En underagent implementerte fra specen. Tre uavhengige gjennomgangsagenter (Blind Hunter, Edge Case Hunter og Verification Gap) så på diffen. Claude sjekket hvert funn mot koden før det ble rettet eller avvist.

### Resultat
- **Bygd** (commit fecd796, 6f80924, 3c83744):
  - Grønn side `#5D6A54` med papirfiber og flat menylinje `#56634D`.
  - Ark `#F3EBDB` og «Svar» på treplanke.
  - Ingen segl på forsida, akvarell 18 og to svulmende streker.
  - Brudeslør i hjørnene og blomsterlinje rundt «Alt om helgen».
  - Eikerammer på forsida og infosidene.
  - DESIGN.md, EXPERIENCE.md, egne-bilder.md og bilde-README er oppdatert.
  - Ny manuell test MT-140 (Playwright) er bestått.
- **Gjennomgangen ga 17 funn** (triagelogg i specen). Åtte ble rettet (commit 19e1a2a, f66a38f, 676d2f4, 4678eac, 6dbc521, 3a8eb01):
  - Ny test som sikrer at krem tekst har minst 4,5:1 på hver farge i treplanken. Den ble kontrollert ved å slå av mørkleggingen, og da feilet testen.
  - `overflow-x: hidden` som reserve for Safari før versjon 16.
  - Kontrasten ved hover (4,91:1) og «Svar» mot menylinja (1,51:1, begrunnet med WCAG 1.4.11) står nå i DESIGN.md.
  - Telefontesten har fått eget nummer, MT-141.
  - Daterte endringsnotater i epics.md for Story 1.4b, 1.5 og 1.6.
  - Bilde-README registrerer igjen at akvarell 18 er sjekket for signatur og tekst.
- **KI-forslag som ble avvist etter kontroll:**
  - Påstanden om at hover-kontrasten faller under 4,5:1. Claude målte 4,90:1 fra paletten.
  - Påstanden om at planken strekkes feil. Den godkjente prototypen bruker samme `100% 100%`.
  - Påstanden om at det mangler `:active`-tilstand. Den gamle knappen hadde ingen.
  - Seks småfunn uten reell skade, som 0,7 % strekk i rammen og manglende tester av statiske CSS-verdier.
- **Underagentens egen avgjørelse:** hjørnene på 50 % ble beholdt på høye, smale skjermer. Den målte at boksen overlapper svarfrist-linja, men bildet er gjennomsiktig der (alfa ≤ 1).
- **Verifisert:** `uv run pytest` ga 2284 passed og 4 skipped. ruff, ruff format og djlint er rene. Bildeløypa gir samme resultat ved to kjøringer.
- Specen ble satt til `done` i commit 622e909.

### Åpne punkter
- **Rikke:** se det nye utseendet på telefonen etter deploy (MT-141), både forsida før og etter svar og «Praktisk».
- Hjørnebukettene er 34 % av arket på lave skjermer (under 43,75em), ikke 50 % som i prototypen, slik at de ikke dekker «Se svaret». Rikke godtok dette på spørsmålet «Er det greit at hjørnebukettene er litt mindre på lave skjermer?» med «ja» (2026-12-08).
