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

## 2026-12-07 kl. 21:38 — Rikke

### Oppgave
Rikke ville pusse siden rundt konvolutten videre før byggingen: blomstene på arkene, bakgrunnsfargen, menyen, «Svar»-knappen, bilderammene og pyntet rundt «Alt om helgen». Første prompt i runden, ordrett: «prøv nå de nyeste blomstene. og gi ordentlig plass på toppen av arket som du har gjort nederst. Og dropp blomstene i midten. ha heller en kort strek som er tykkere i midten enn i endene.» Økten endte med «da er jeg fornøyd. klar til å avslutte denne chatten og begynne byggingen i en ny».

### Plan
- Fortsette med prototyper i `.working/` (runde 15–58), vise hver runde i nettleseren og stille ett spørsmål om gangen.
- Skrive valgene inn i specen som «runde to» (R1–R11), slik at byggingen tar begge rundene: [spec-konvolutt-og-nye-farger](../../.docs/implementation-artifacts/spec-konvolutt-og-nye-farger.md).

### Resultat
44 nye prototyperunder (`konvolutt-15` til `konvolutt-58-brudeslorhjorner.html`), commit `35159c7`. Valgte bilder lagret som egne bilder 19–22 og beskrevet i `egne-bilder.md` (`324a64c`). Specen har fått en tabell med Rikkes nye valg, som erstatter grønnfargen, arkfargen, menyteksturen og seglet over invitasjonen (`e5f6006`). Ingen kode i nettsiden er endret ennå.

Hva KI foreslo, og hvordan Rikke styrte det:

- **Streken midt på arket:** KI viste fem strekvarianter. Rikke: «ingen av strek-alternativene var fine», og ba om en klassisk strek, «lang og fin». Den ble en svulmende strek (84 px, tykkest i midten).
- **Blomstene i hjørnene:** «blomstene skal ikke stå skrått inn i invitasjonen, de skal ligge i hjørnet», og de skal ligge «oppå», litt ut på det grønne. Da KI klippet ut brudeslør fra krempapir, ble kronbladene borte på det grønne («over det grønne er de nesten borte»). KI laget en ny utklipping med lysere kronblader. Rikke prøvde epleblomster en lang stund, ba om «mindre rosa og mer hvite», og endte med brudesløret (bilde 19).
- **Bakgrunnen:** Rikke avviste glatte, dype grønnfarger, vårfarger («de blir for barnslige. er et klassisk bryllup»), oliven («for mose og gult»), ti lyse og mørke farger, bytte av farger (grønne ark på krem) og to av sine egne lange akvareller som bakgrunn. Hun justerte grønnfargen to ganger («litt for gul», «bitte litt for blå») og endte på `#5D6A54`. Arkene ble «hakket hvitere».
- **Menyen og «Svar»:** KI foreslo en rosa knapp i epleblomstfarge. Rikke: «ikke rosa knapp». Hele menyen i tre ble prøvd og forkastet. «Svar» ble Rikkes treplate, og Rikke ba om at den skulle ha «samme farge og tone som rammene … kjøligere». KI justerte først bare snittfargen. Da KI sammenlignet bildene, hadde de lyse årene fortsatt mer oransje enn rammen. KI matchet derfor både snitt og spredning per farge.
- **Akvarellen øverst:** KI fjernet den blågrå himmelen fra den kjølige akvarellen etter Rikkes ønske. Første forsøk gjorde også taket på huset lysere. KI så det på skjermbildet og skjermet huset. Rikke gikk likevel tilbake til «det godkjente bildet» (18), og avviste også et fjordutsnitt og strektegningen (05).
- **Rammer og pynt:** Blonderammen ble byttet med en eikeramme (21). Liljene rundt «Alt om helgen» ble byttet med en blomsterlinje (20). KI tegnet streken lys på det grønne, fordi den olivengrønne streken forsvant der. En treramme rundt arkene ble prøvd og forkastet. Svararket beholdt brudesløret fra bilde 07.
- **Feil KI fant i egne prototyper:** Streken i arket ble 262 px bred mens konvolutten åpnet seg, fordi en regel for konvoluttens SVG-er også traff streken. Det ble rettet og ført i specen for byggingen. To ganger overstyrte en eldre regel menyfargen, og én gang ble teksten i bunnfeltet mørk på mørkegrønt. KI så det på skjermbildene og rettet det før Rikke fikk dem.

### Åpne punkter
- Bygg runde to i specen (R1–R11) sammen med konvoluttåpningen.

## 2026-12-08 kl. 08:31 — Rikke

### Oppgave
Rikke startet `/bmad-build` for å bygge konvolutt-specen. To valg underveis, ordrett: «Bygg konvolutt-specen» og, om de løse forsøksbildene i `egne-bilder/`, «Rydd i mappa. behold det som brukes, og fjern det som ikke brukes. nummerer osv». Til oppdelingen svarte hun «Del i tre, A først», og til specen «Godkjenn og stopp».

### Plan
- Rydde `egne-bilder/` før byggingen, og jobbe i en egen worktree (`AI'll handle it-konvolutt`, grenen `feature/konvolutt-og-nye-farger`).
- bmad-build steg 1–2: undersøke koden og skrive en spec som oppfyller «Ready for Development».
- Spec for del A: [spec-runde-to-nytt-utseende](../../.docs/implementation-artifacts/spec-runde-to-nytt-utseende.md).

### Resultat
- **Bildemappa:** 56 forsøksbilder uten nummer flyttet til papirkurven (ikke slettet for godt, de var aldri i git). Alle valgte bilder fantes allerede som 15–22, og specen sa at forsøkene skulle holdes utenfor git. To av dem var Rikkes lange akvareller, forkastet som sidebakgrunn (R1). Igjen står 01–22 uten hull og `egne-bilder.md`.
- **KI-forslag, godtatt:** KI så at specen egentlig rommer tre leveranser og over 1600 tokens, og foreslo å dele den: A (nytt utseende fra runde to), B (konvoluttåpningen og nytt segl) og C (konvolutten i lenkeforhåndsvisningen). Rikke valgte å bygge A først. B og C står i `deferred-work.md`, og den opprinnelige specen har fått en lapp om delingen (commit `635eaa6`).
- **Spec for del A** skrevet og godkjent, status `ready-for-dev` (commit `4b62289`). Beslutninger KI tok selv og skrev ned der: den andre streken står over svarlinja i alle tre tilstander; `.lace-frame` får nytt navn, `.photo-frame`; de godkjente utklippene fra `.working/` flyttes til `mockups/`; de ubrukte `segl.png`, `lilje-*` og `blonde.png` fjernes fra `static/img/`.
- **Funn:** Kremfarget tekst på treplaten bak «Svar» har bare 2,5:1 på de lyseste flekkene. Specen sier at bare de lyseste flekkene dempes, så kontrasten blir minst 4,5:1. Alle de andre nye fargeparene er regnet ut og holder (for eksempel 4,97:1 krem på `#5D6A54` og 9,99:1 blekk på `#F3EBDB`).
- **Funn:** `cutout-hjorner-brudeslor.py` leste et av forsøksbildene som ble fjernet. Specen peker det om til `19-CornerFlowers.jpg`.
- Ingen kode i nettsiden er endret ennå.

### Åpne punkter
- Bygg del A: [spec-runde-to-nytt-utseende](../../.docs/implementation-artifacts/spec-runde-to-nytt-utseende.md) (ny bmad-build-økt).
- Lag spec for og bygg del B, konvoluttåpningen med nytt segl (deferred-work.md).
- Lag spec for og bygg del C, konvolutten i lenkeforhåndsvisningen (deferred-work.md). **Rikke** velger bakgrunnen der.
