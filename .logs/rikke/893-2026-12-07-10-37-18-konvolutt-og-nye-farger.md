# Konvolutt og nye farger

## 2026-12-07 kl. 10:37 — Rikke

### Oppgave
Rikke ville at lenken til invitasjonen skulle vise en grønn konvolutt i SMS i stedet for akvarellen, og at konvolutten skulle åpne seg når gjesten trykker. Første prompt, ordrett: «Når jeg sender lenken til invitasjonen ønsker jeg at bilde ikke skal være området i akvarell de ser på SMS før de trykker, men en grønn konvolutt. […] Ønsker at vi også nå lager animasjonen hvor konvolutten åpner seg og at invitasjonen kommer ut. Når en gjest trykker på konvolutten skal bilde 15 […] fylle skjermen med konvolutten liggende oppå i midten. […] Det skal over stå "Du er invitert", og under stå "Trykk på konvolutten for å åpne invitasjonen". Så skal Konvolutten åpne seg og invitasjonen skal komme ut av konvolutten og ta over skjermen og se slik ut som den gjør nå.» Økten endte med «da er jeg omsider fornøyd. kjør en compact og gjør klar til å implementere alle endringene i nettsiden».

### Plan
- Lage prototyper i `.working/` med den ekte forsiden, vise Rikke hver runde i nettleseren og stille ett spørsmål om gangen (minnet «vis, ikke forklar design»).
- Når hun er fornøyd: skrive ned alle valgene i en spec, slik at implementeringen kan skje i en egen story: [spec-konvolutt-og-nye-farger](../../.docs/implementation-artifacts/spec-konvolutt-og-nye-farger.md).

### Resultat
14 prototyperunder (`konvolutt-1` til `konvolutt-14-*.html`), commit `da1433c`. Hva KI foreslo, og hvordan Rikke styrte det:

- **Konvolutten:** KI tegnet først en enkel grønn konvolutt i kode. Rikke syntes den var «for simpel» og la inn bilde 16 som forbilde. KI tegnet konvolutten etter bildet, men brukte ikke selve bildet fordi det ser ut som et produktbilde. Senere ba Rikke om «mer tekstur, og ikke laser-rette kanter». KI la inn bølgete kanter, som Rikke to ganger syntes var «hakkete». Det viste seg at baksiden, forsiden og klaffen fikk hver sin bølge som ikke lå over hverandre. KI fjernet bølgen og beholdt bare en myk kant.
- **Bevegelsen:** «Går litt for fort», og arket skal ikke «hoppe over konvolutten». KI lot konvolutten gli ned mens arket står stille. Rikke korrigerte to ganger: konvolutten skal falle helt ut, og i én bevegelse. Den siste hakken kom av at den åpne klaffen var synlig da fallet stoppet. Seglet skal følge klaffen «slik det er i virkeligheten» i stedet for å forsvinne.
- **Lesbarhet:** «Vanskelig å lese den hvite teksten». KI la inn en mørkere tone bak tekstlinjene og gjorde teksten større og ikke-kursiv.
- **Grønnfargen:** KI viste konvoluttens oliven (Rikke: «for oliven»), tre mørkegrønne, barkvarianter og blålige og varme varianter. Rikke valgte `#2F3D27`, en roligere tekstur med fibre «ikke kun horisontal, men også vertikal», varmere ark `#EDE2CC` med mindre flekker og mer luft i menyen.
- **Seglet:** Det gamle seglet ble borte på den mørke konvolutten. KI skrev en prompt til Rikkes bildeverktøy (svart bakgrunn, matt, ikke gull etter DESIGN.md). Rikke laget 14 segl og valgte et varmt bronsesegl, mot regelen om «ingen gull». Det er notert i spec-en som hennes valg. Hun laget også fire nye akvareller og valgte «klokkehus og trehus».
- Egne bilder 15–18 er lagt inn og beskrevet i `egne-bilder.md` (commit `893516c`). Rikkes forsøksbilder i PNG holdes utenfor git.
- Spec med alle valgene og planen: commit `191d43a`.
- Ingen kode i nettsiden er endret ennå.

### Åpne punkter
- Bygg spec-konvolutt-og-nye-farger inn i nettsiden (bmad-build).
- **Rikke:** velg bakgrunnen til forhåndsvisningsbildet med konvolutten når KI viser forslag.
- **Rikke:** slett eller flytt forsøksbildene (PNG) i `egne-bilder/` som ikke ble valgt. De ligger ukommittert i mappa.
