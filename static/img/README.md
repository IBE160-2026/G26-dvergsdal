# Bilder

Alle bildene på nettsiden er Rikkes egne eller bilder av stedet som Rikke har fått lov til å bruke (EXPERIENCE.md › Inspiration & Anti-patterns). Ingen blomster, segl, rammer eller ikoner er tegnet i kode (UX-DR4, DESIGN.md › Shapes); bare konvolutten er tegnet i SVG, etter Rikkes bilde 16, som selv ikke brukes. Utklippene ble laget under UX-arbeidet med skriptene i `.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-*.py`, og de fra runde to i konvoluttprototypene (hjørnene, blomsterlinja og eikerammen) ble godkjent av Rikke 2026-12-07 og kopiert til `mockups/` ([spec](../../.docs/implementation-artifacts/spec-runde-to-nytt-utseende.md)). I runde tre (2026-12-08, [spec](../../.docs/implementation-artifacts/spec-runde-tre-justeringer.md)) kom blonderammen tilbake på infosidene, og treknappen og treskiltet ble laget av egne bilder 23 og 24. Skriptet farger treverket likt eikerammen (snitt og spredning per fargekanal) og gjør de lyseste årene mørkere, så kremfarget tekst har minst 4,5:1 på hver piksel; det sjekker de ferdige filene og stopper hvis en piksel er for lys. I runde fire (2026-12-08, [spec](../../.docs/implementation-artifacts/spec-runde-fire-justeringer.md)) fikk «Svar» i menyen en høyere plakett så bladene blir mindre, bladhjørnene på skiltet mistet sin egen kantlist, skiltet ble litt mørkere, og blomsterlinja lages nå av Rikkes gjennomsiktige egne bilder 25. I del B av konvoluttspecen (2026-12-11, [spec](../../.docs/implementation-artifacts/spec-konvolutt-apning.md)) kom bronseseglet (egne bilder 17) på konvolutten og som ikon i fanen og på hjemskjermen, og akvarell 15 ble bakgrunnen bak konvolutten.

Filene her er laget av [tools/prepare_images.py](../../tools/prepare_images.py) fra kildene i tabellen. Hver fil er høyst dobbelt så bred som den vises (skarp på mobilskjermer), aldri forstørret, og høyst 100 KB. Bildene forsiden bruker, også treverket stilarket henter, er til sammen høyst 450 KB. Konvoluttens bakgrunn og seglet er ikke med, fordi de bare hentes ved første besøk, mens konvolutten vises. Grensen var 300 KB til runde tre, da Rikke valgte 450 KB så treskiltet nederst er skarpt på PC (2026-12-08). Skiltet ligger nederst på siden, så forsiden er fortsatt brukbar på under 3 sekunder på 4G (NFR-7). Foto og illustrasjon er progressiv JPEG uten metadata, utklipp og ikoner er PNG med 256 farger og gjennomsiktighet. Ingen WebP eller AVIF, så eldre iPader viser alt.

| Fil | Kilde | Vises som | Filbredde |
|---|---|---|---|
| `favicon-32.png` | `ux/egne-bilder/17-Stamp.jpg`, bronseseglet klippet ut av den svarte bakgrunnen | Ikon i nettleserfanen, gjennomsiktig. Bronseseglet erstattet det grønne seglet fra 06 i del B av konvoluttspecen (2026-12-11); det grønne måtte gjøres dobbelt så lyst for å synes i fanen, bronseseglet er lyst nok som det er | 32 px |
| `apple-touch-icon.png` | `ux/egne-bilder/17-Stamp.jpg`, som over | Ikon på hjemskjermen (iOS), seglet på `page-green` fordi iOS gjør gjennomsiktig svart | 180 px |
| `segl.png` | `ux/egne-bilder/17-Stamp.jpg`, klippet ut som i `.working/cutout-segl-2.py`: alt som ikke henger sammen med det svarte hjørnet, krympet 2 px i kanten (et minimumsfilter på 5 × 5 px) og myknet | Seglet på klaffen på konvolutten, om lag 72 px (19 % av konvolutten). Stilarket henter det bare når konvolutten vises, ved første besøk, så det teller ikke i forsidebudsjettet | 148 px |
| `konvolutt-bakgrunn.jpg` | `ux/egne-bilder/15-Bakgrunn.jpg` | Bakgrunnen bak konvolutten ved første besøk, under et mørkt slør (`cover`). Lagret med JPEG-kvalitet 60 i stedet for 76, fordi akvarellens fine detaljer ellers passerer 100 KB; sløret skjuler tapet. Hentes bare når konvolutten vises, så det teller ikke i forsidebudsjettet | 540 px |
| `brudeslor.png` | `mockups/brudeslor.png` (fra egne-bilder 07-Flowers.jpg) | Brudeslør, 180 px i svarfeltet og på siden for ugyldige lenker | 448 px |
| `hjorne-oppe.png` | `mockups/hjorne-oppe.png` (fra egne-bilder 19-CornerFlowers.jpg, laget med `.working/cutout-hjorner-brudeslor.py`) | Brudeslørgrener i hjørnet oppe til venstre på invitasjonen, 46 % av arket på lave og 57 % på høye skjermer (høyst om lag 255 px, så fila er om lag 1,75 ganger visningsbredden) | 448 px |
| `hjorne-nede.png` | `mockups/hjorne-nede.png` (samme kilde og skript) | Brudeslørgrener i hjørnet nede til høyre på invitasjonen, som hjørnet oppe | 448 px |
| `blomsterlinje.png` | `ux/egne-bilder/26-FlowerLineWhite.png` (Rikkes helt hvite, gjennomsiktige PNG). Det svake sløret (alfa opptil 8) fjernes, og bildet klippes til det synlige; fargene endres ikke. Byttet fra 25 (med kremfarget strek) i runde fem, fordi Rikke ville ha linja helt hvit; 25 erstattet 20 i runde fire, fordi de hvite blomstene på hvitt ble hule | Blomsterlinje over og under «Alt om helgen», 296 px | 592 px |
| `ramme-eik.png` | `mockups/ramme-eik.png` (fra egne-bilder 21-PhotoFrame.png) | Eikeramme rundt bildene på forsiden, 136 px. Fargen på treverket er hentet herfra | 440 px (kilden er 440) |
| `blonde.png` | `mockups/blonde.png` (fra egne-bilder 11-Frame.jpg, farget kremhvit) | Blonderamme rundt bildene på «Praktisk» og «Vår historie», 220 px (tilbake i runde tre, samme fil som før runde to) | 320 px (kilden er 320) |
| `treknapp.png` | `ux/egne-bilder/23-WoodButton.png`, farget som eikerammen, lyseste årer dempet | Valnøttplaketten bak hovedknappen i svarfeltet på forsiden. Lagt som `border-image`, der bare endene med bladene (44 px av fila, 18 px på siden) skjæres ut, så bare midten strekkes | 480 px |
| `treknapp-nav.png` | `treknapp.png` med det midterste båndet av rader (37–45) strukket 14 rader, 480 × 96 | Plaketten bak «Svar» i menyen (runde fire). Endene tegnes 15 px brede; fordi plaketten er høyere, blir bladene mindre med samme knapphøyde | 480 px |
| `treskilt.jpg` | `ux/egne-bilder/24-WoodSign.png`, midten av plata uten kant og blader, farget og dempet, og mørknet som under et lag av `rgb(22,13,6)` med 13 % (runde fire) | Treverket i bunnfeltet, lagt én gang med `cover`, aldri gjentatt. Høyst 640 px bredt. JPEG gir små lyse ringer, så årene her dempes litt mer (relativ luminans 0,105 mot 0,13) | 1040 px |
| `treskilt-kant.png` | `ux/egne-bilder/24-WoodSign.png`, de fire hjørnene og kantene av lista rundt plata, mørknet som treverket | Kantlista rundt bunnfeltet, `border-image` 7 px. Midten er gjennomsiktig | 228 px |
| `treskilt-oppe-venstre.png`, `treskilt-oppe-hoyre.png`, `treskilt-nede-venstre.png`, `treskilt-nede-hoyre.png` | `ux/egne-bilder/24-WoodSign.png`, de utskårne bladene i hvert hjørne, mørknet som treverket. De ytterste 17 px langs de to ytre sidene, der lista lå, tones bort over 5 px, så skiltets egen kant er den eneste kanten (runde fire) | Bladhjørnene i bunnfeltet, 36 px (64 px til runde fire), som glir over i treverket | 128 px (beholdt fra 64 px-tida; mer enn dobbelt visningsbredde, men filene er bare om lag 5 KB) |
| `illustrasjon.jpg` | `ux/egne-bilder/18-Illustration.jpg` (sjekket for øyet 2026-12-08: ingen signatur eller tekst) | Akvarellen av klokkehuset og hovedhuset i toppen, 262 px (byttet fra 04 i runde to) | 524 px |
| `forhandsvisning.jpg` | Den lukkede konvolutten fra `guests/templates/guests/includes/envelope.html` med seglet fra `ux/egne-bilder/17-Stamp.jpg`, tegnet i en nettleser av [tools/link_preview.py](../../tools/link_preview.py) til 1000 × 525 (1,91:1). Konvolutten fyller hele bildet uten bakgrunn (Rikke, 2026-12-13, [spec](../../.docs/implementation-artifacts/spec-konvolutt-forhandsvisning.md)) | Forhåndsvisningen når en lenke deles i SMS, Messenger og lignende (`og:image`, story 1.4c, FR-4). Samme bilde for alle gjester, uten navn, dato eller sted; seglets R&V er det samme for alle (Rikkes valg). Ingen side laster det, så det teller ikke med i forsidebudsjettet | 1000 px |
| `papirkant.png` | Filteret `edge-b3` i `wedding/templates/wedding/components/paper-filters.html`, kjørt én gang i en nettleser på et hvitt kvadrat (AD-22, 2026-12-13). Bare alfakanalen brukes | Den revne kanten på papirarkene, `mask-border` på `.paper-sheet::before`: fire hjørner og 360 px kant mellom dem som gjentas langs arket uten skjøt. Erstatter filteret, som var for tregt på iPhone («Vår historie») | 1224 px (3 px per CSS-piksel) |
| `papirskygge.png` | Samme filter, bare skyggen | Skyggen under papirarkene, `border-image` på `.paper-sheet::after`, 20 px ut fra arket. Midten er tom | 864 px (2 px per CSS-piksel) |
| `oss-strand.jpg` | `mockups/us1-utsnitt.jpg` (utsnitt av egne-bilder 12-Us1.jpg) | Brudeparet, «Vår historie» på forsiden | 400 px (kilden er 400) |
| `oss-utsikt.jpg` | `ux/egne-bilder/13-Us2.jpg` | Brudeparet på siden «Vår historie», 220 px | 440 px |
| `sted-middag.jpg` | `ux/stedet/01-Venue.jpg` | «Programmet» på forsiden | 440 px |
| `sted-tunet.jpg` | `ux/stedet/03-Venue.jpg` | «Praktisk informasjon» på forsiden og «Hardingasete og hyttene» | 440 px |
| `sted-kirka.jpg` | `ux/stedet/18-Kirka.jpg` | «Vielsen» på «Praktisk informasjon», 220 px | 440 px |
| `sted-omradet.jpg` | `ux/stedet/12-Area.jpg` | «Området rundt» på «Praktisk informasjon», 220 px | 440 px |
| `ikoner/ikon-01-fjelltur.png` … `ikoner/ikon-12-avreise.png` | `mockups/ikoner/` (fra egne-bilder 14-Icons.jpg) | Programikonene, 56 px | 112 px |

De tolv ikonene er `ikoner/ikon-01-fjelltur.png`, `ikoner/ikon-02-hytte.png`, `ikoner/ikon-03-rebus.png`, `ikoner/ikon-04-middag.png`, `ikoner/ikon-05-stamp.png`, `ikoner/ikon-06-frokost.png`, `ikoner/ikon-07-yoga.png`, `ikoner/ikon-08-bil.png`, `ikoner/ikon-09-ringer.png`, `ikoner/ikon-10-lunsj.png`, `ikoner/ikon-11-fest.png` og `ikoner/ikon-12-avreise.png`.

`mockups/` er `.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/mockups/`, og `ux/` er `.docs/planning-artifacts/ux/`.

## Slik lages filene på nytt

Kjør fra rotmappen i repoet (Git Bash, PowerShell eller en terminal på macOS/Linux):

```bash
uvx --with pillow==13.0.0 python -I tools/prepare_images.py
```

Papirkanten og skyggen (`papirkant.png`, `papirskygge.png`) lages ikke av Rikkes bilder, men av filteret for den revne kanten, med [tools/paper_edge.py](../../tools/paper_edge.py). Det trenger Playwright og Microsoft Edge eller Playwrights Chromium (`uvx --with playwright==1.66.0 python -m playwright install chromium`):

```bash
uvx --with playwright==1.66.0 --with pillow==13.0.0 python -I tools/paper_edge.py
```

Forhåndsvisningsbildet (`forhandsvisning.jpg`) tegnes på samme måte av konvolutten på forsida, med [tools/link_preview.py](../../tools/link_preview.py). Endres konvolutten eller seglet, kjøres det på nytt:

```bash
uvx --with playwright==1.66.0 --with pillow==13.0.0 python -I tools/link_preview.py
```

Pillow brukes bare av disse skriptene og er ikke en avhengighet for appen. Skriptet gir de samme filene hver gang, så `git status` er ren etter en ny kjøring. Bytter Rikke ut et bilde, legges den nye kilden der tabellen viser, og kommandoen kjøres på nytt; filene her redigeres aldri for hånd.
