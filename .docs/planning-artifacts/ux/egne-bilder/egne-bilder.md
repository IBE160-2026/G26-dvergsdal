# Egne bilder

Bilder Rikke har laget selv til bryllupsnettsida, og bilder av oss. I motsetning til [inspirasjonsbildene](../inspirasjon/inspirasjon.md) brukes disse på selve nettsida. Illustrasjonene, seglet, blomstene og blonderammen er laget med et KI-bildeverktøy. Bildene av oss er våre egne, og Rikke valgte å legge dem i repoet (2026-11-15).

Bildene lå først i inspirasjonsmappa som nummer 14–24, og ble flyttet hit og fikk nye numre 2026-11-15. Det gamle nummeret står under hvert bilde, så det går an å følge dem i UX-loggen ([.memlog.md](../../ux-designs/ux-aill-handle-it-2026-11-10/.memlog.md)), som bruker de gamle numrene.

Nettsida bruker utklipp av bildene, ikke filene her direkte. Utklippene ligger i [mockups/](../../ux-designs/ux-aill-handle-it-2026-11-10/mockups/) og lages med skriptene [cutout-segl-brudeslor.py](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-segl-brudeslor.py), [cutout-liljer-blonde.py](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-liljer-blonde.py) og [cutout-hjorner-brudeslor.py](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-hjorner-brudeslor.py). [tools/prepare_images.py](../../../../tools/prepare_images.py) lager filene nettsida bruker fra utklippene.

Rikkes prøvebilder fra runde to (PNG-filene med lange navn, som «Luftige brudeslørsgrener på krempapir.png») ble fjernet fra mappa 2026-12-08, etter at de valgte var lagret som 15–22. «Lagret fra» under hvert bilde forteller hvilken prøvefil det var.

Tekstene under «Rikkes notat» er Rikkes egne ord. Resten er skrevet av Claude ut fra UX-arbeidet; ret gjerne.

## Slik fyller du ut

Kopier blokka under for hvert nytt bilde og bytt ut filnavnet.

```markdown
## 14-filnavn.jpg
Viser:
Brukes på nettsida:
```

---

## 01-Illustration.jpg
Tidligere: 14-Illustration.jpg
Viser: Tunet på Hardingasete en kveld med lysslynger, malt i full farge.
Brukes på nettsida: Nei. Var et av forslagene til illustrasjonen i toppfeltet; 04 ble valgt.
Rikkes notat:
Liker: Har ved hjelp av AI lagd denne illustrasjonen av området vi skal gifte oss.
Liker ikke: KLarer ikke bestemme meg for om jeg liker den stilen best eller den som er i noen av de andre bildene med helt enkle illustrasjoner med grønne streker. Liker alle.
Ta med: Kanskje?

## 02-Illustration.jpg
Tidligere: 15-Illustration.jpg
Viser: Stedet som grønn strektegning, som et gammelt kobberstikk, på kremfarget papir.
Brukes på nettsida: Nei. Forslag I5 til toppfeltet; 04 ble valgt.
Rikkes notat:
Liker: Har ved hjelp av AI lagd denne illustrasjonen av området vi skal gifte oss.
Liker ikke: KLarer ikke bestemme meg for om jeg liker den stilen best eller den som er i noen av de andre bildene med mer maleripreg. Liker alle.
Ta med: Kanskje?

## 03-Illustration.jpg
Tidligere: 16-Illustration.jpg
Viser: Klokkehuset og hovedhuset mellom furutrær, med lysslynger, som myk akvarell som toner ut i krem.
Brukes på nettsida: Nei. Forslag I6 til toppfeltet; 04 ble valgt.
Rikkes notat:
Liker: Har ved hjelp av AI lagd denne illustrasjonen av området vi skal gifte oss.
Liker ikke: KLarer ikke bestemme meg for om jeg liker den stilen best eller den som er i noen av de andre bildene med mer maleripreg eller mer strektegning. Liker alle.
Ta med: Kanskje?

## 04-Illustration.jpg
Tidligere: 17-Illustration.jpg
Viser: Samme motiv som 03, men lysere og kjøligere, i salviegrønt og grått.
Brukes på nettsida: Ja, som forhåndsvisning når lenken deles (`forhandsvisning.jpg`), til del C av konvoluttspecen bytter den ut. Var illustrasjonen (I7) i toppfeltet på forsida til 2026-12-08, da 18 tok over.

## 05-Illustration.jpg
Tidligere: 18-Illustration.jpg
Viser: Samme motiv som 03 og 04, som lett, grønn strektegning.
Brukes på nettsida: Nei. Forslag I8 til toppfeltet; 04 ble valgt.

## 06-Stamp.jpg
Tidligere: 19-Stamp.jpg
Viser: Et blankt, mørkegrønt voksegl med «R&V», på svart bakgrunn.
Brukes på nettsida: Nei, siden 2026-12-11, da bronseseglet (17) overtok som ikon i nettleserfanen og på hjemskjermen. Lå 74 px over toppkanten på invitasjonen til 2026-12-08 (runde to: ikke segl på arket). Utklipp: `mockups/segl.png`.

## 07-Flowers.jpg
Tidligere: 20-Flowers.jpg
Viser: Brudeslør: to kvister som krysser hverandre, med grønne stilker og hvite blomster.
Brukes på nettsida: Ja. Over linja om barnefritt bryllup i svarfeltet (180 px) og på siden for ugyldige lenker. Var også skillelinje i toppfeltet (224 px) til 2026-12-08, da to svulmende streker tok over. Utklipp: `mockups/brudeslor.png`.

## 08-FlowersDraft.jpg
Tidligere: 21-Flowers.jpg
Viser: Første utgave av liljene, med et rutemønster bakt inn i bildet.
Brukes på nettsida: Nei. Rutemønsteret ga ujevne kanter da bildet ble klippet ut, så Rikke laget 09 og 10 på svart bakgrunn i stedet.

## 09-FlowersTop.jpg
Tidligere: 21-FlowersTop.jpg
Viser: Liljer som buer med midten høyt.
Brukes på nettsida: Nei, ikke lenger. Lå over overskriften «Alt om helgen» på forsida til 2026-12-08, da blomsterlinja 20 tok over. Utklipp: `mockups/lilje-topp.png`.

## 10-FlowersBottom.jpg
Tidligere: 21-FlowersBottom.jpg
Viser: Liljer som buer med midten lavt.
Brukes på nettsida: Nei, ikke lenger. Lå under det siste temaet i «Alt om helgen» til 2026-12-08, da blomsterlinja 20 tok over. Utklipp: `mockups/lilje-bunn.png`.

## 11-Frame.jpg
Tidligere: 23-Frame.jpg (erstattet 22-Frame.jpg, som Rikke slettet)
Viser: En tynn blonderamme på svart bakgrunn.
Brukes på nettsida: Ja, igjen. Farget kremhvit rundt bildene på «Praktisk» og «Vår historie» (220 px). Var også rundt bildene i «Alt om helgen» til 2026-12-08, da eikerammen 21 tok over begge steder. Samme dag (runde tre) kom blonderammen tilbake på infosidene: Rikke likte verken et bilde med runde hjørner og skygge eller en kremfarget papirkant, prøvde to kranser av brudeslør, og valgte så: «la oss gå tilbake til 11.Frame og si oss fornøyde med det». Utklipp: `mockups/blonde.png`.

## 12-Us1.jpg
Tidligere: 24-Us1.jpg
Viser: Rikke og Valdemar på stranda.
Brukes på nettsida: Ja. Ved «Vår historie» i «Alt om helgen» på invitasjonen, som et utsnitt sentrert på oss to. Bare der, ikke på «Vår historie»-sida (Rikke, 2026-11-15). Utklipp: `mockups/us1-utsnitt.jpg`.

## 13-Us2.jpg
Tidligere: 24-Us2.jpg
Viser: Rikke og Valdemar med utsikt.
Brukes på nettsida: Ja. Øverst på «Vår historie»-sida (het «Om oss» til 2026-11-15), i blonderamme (220 px; eikerammen en del av 2026-12-08). Ble først prøvd ved «Vår historie» på invitasjonen, der bildet fra stranda (12) ble valgt.

## 14-Icons.jpg
Viser: Tolv små strektegninger på svart bakgrunn, i et rutenett med fire kolonner og tre rader: fjell med sti, hytte, rebus (ark med spørsmålstegn og blyant), tallerken med kniv og gaffel, stamp med damp, kaffekopp, yoga, veteranbil, giftringer, piknikkurv, to champagneglass og koffert.
Brukes på nettsida: Ja. Ett ikon over hver hendelse i tidslinja på Programmet, 56 px. Utklipp: `mockups/ikoner/ikon-01-fjelltur.png` til `ikon-12-avreise.png`, laget med [cutout-ikoner.py](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-ikoner.py) og farget i samme mørke farge som teksten. Laget av Rikke med en prompt fra Claude (2026-11-15).

## 15-Bakgrunn.jpg
Viser: Tunet på Hardingasete mellom høye furutrær, som akvarell i stående format.
Brukes på nettsida: Ja, siden 2026-12-11. Bakgrunnen bak konvolutten ved første besøk, under «Du er invitert!», med en mørk tone over så teksten kan leses (Rikke, 2026-12-07), som `konvolutt-bakgrunn.jpg` ([del B](../../../implementation-artifacts/spec-konvolutt-apning.md)). [Spec](../../../implementation-artifacts/spec-konvolutt-og-nye-farger.md)

## 16-Konvolutt.jpg
Viser: En grønn konvolutt med gullsegl, lukket og åpen.
Brukes på nettsida: Nei. Forbilde for konvolutten, som er tegnet i kode etter dette bildet (Rikke: «ønsker at den skal se sånn ut», 2026-12-07). Bildet ser ut som et produktbilde, så selve bildet brukes ikke.

## 17-Stamp.jpg
Viser: Et matt, varmt bronsefarget voksegl med «R&V» i skråskrift, på svart bakgrunn.
Brukes på nettsida: Ja, siden 2026-12-11. Seglet på klaffen på konvolutten (`segl.png`) og ikonet i fanen og på hjemskjermen, i stedet for seglet fra 06 ([del B](../../../implementation-artifacts/spec-konvolutt-apning.md)). Etter runde to (2026-12-08) er det ikke segl over invitasjonen. Valgt 2026-12-07 etter 14 forsøk i grønt, elfenben og bronse, laget med en prompt fra Claude. Rikke syntes det gamle seglet så «litt rart» ut på den mørkegrønne konvolutten. Lagret fra «Varm gyllen bronseforsegling med R&V.png».

## 18-Illustration.jpg
Viser: Klokkehuset og hovedhuset mellom furutrær, som lys akvarell som toner ut i hvitt.
Brukes på nettsida: Ja. Akvarellen i toppfeltet på invitasjonen, hel og 262 px bred (`illustrasjon.jpg`), siden 2026-12-08. Valgt 2026-12-07 blant fire nye akvareller. Lagret fra «Akvarell av klokkehus og trehus.png».

## 19-CornerFlowers.jpg
Viser: To luftige grener av brudeslør på kremhvitt papir, én oppe til venstre og én nede til høyre.
Brukes på nettsida: Ja, siden 2026-12-08. I hjørnene på invitasjonsarket, oppe til venstre og nede til høyre, litt ut over kanten og ned på det grønne; halve arket bredt på høye skjermer, litt mindre på lave, så blomstene ikke møter teksten. Utklipp: `mockups/hjorne-oppe.png` og `mockups/hjorne-nede.png`, laget med [cutout-hjorner-brudeslor.py](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-hjorner-brudeslor.py). Valgt 2026-12-07 etter mange forsøk med epleblomster og brudeslør. Utklippet må gjøre blomstene lysere, ellers forsvinner de på det grønne (Rikke: «over det grønne er de nesten borte»). Lagret fra «Luftige brudeslørsgrener på krempapir.png».

## 20-FlowerLine.jpg
Viser: En tynn, olivengrønn strek med en liten bukett brudeslør i midten, på hvit bakgrunn.
Brukes på nettsida: Nei, ikke lenger. Lå over og under «Alt om helgen» på forsida (296 px) fra 2026-12-08, i stedet for liljene fra 09 og 10, til runde fire samme dag, da 25 tok over: hvite blomster på hvit bakgrunn lot seg ikke klippe ut rent, så kronbladene ble hule. Utklipp: `mockups/blomsterlinje.png`. Valgt 2026-12-07. På det grønne tegnes streken lys, fordi den olivengrønne streken nesten ikke synes der. Lagret fra «Minimalist olivengrønn blomsterlinje.png».

## 21-PhotoFrame.png
Viser: En kvadratisk ramme i mørk eik med utskårne blader i hjørnene, med gjennomsiktig midte.
Brukes på nettsida: Ja, siden 2026-12-08, i stedet for blonderammen fra 11: rundt bildene på forsida (136 px). Var også på infosidene (220 px) til runde tre samme dag, da blonderammen kom tilbake der. Fargen og tonen på treknappen (23) og treskiltet (24) er hentet herfra. Utklipp: `mockups/ramme-eik.png`. Valgt 2026-12-07 foran en kremhvit og en mørkere, utsmykket treramme. Lagret fra «Rustikk eikeramme med bladmotiver.png», med de gjennomsiktige kantene skåret bort.

## 22-WoodPlank.png
Viser: En mørk treplate med utskårne blader i hjørnene, med gjennomsiktig bakgrunn.
Brukes på nettsida: Nei, ikke lenger. Var bakgrunnen på «Svar»-knappen i menyen 2026-12-08, til runde tre samme dag, da valnøttplaketten 23 tok over (Rikke ville ha mer tre, like fint som treskiltet 24). Utklipp: `mockups/treplate.png`, der fargen er justert til samme kjølige brunfarge som eikerammen i 21; `tools/prepare_images.py` gjør i tillegg de lyseste årene mørkere, så den kremhvite teksten kan leses (Rikke: «samme farge og tone som rammene har. altså kjøligere»). Valgt 2026-12-07. Lagret fra «Mørk treplate med utskårne blader.png», nedskalert til 760 px bredde fordi knappen er liten.

## 23-WoodButton.png
Viser: En lang, mørk valnøttplakett med utskårne blader i alle fire hjørner, med gjennomsiktig bakgrunn.
Brukes på nettsida: Ja, siden 2026-12-08 (runde tre): bak «Svar» i menyen og hovedknappen i svarfeltet på forsida («Svar på invitasjonen», «Se eller endre svar», «Se hele svaret»), i stedet for treplata fra 22. `tools/prepare_images.py` lager `static/img/treknapp.png` direkte fra denne fila: skjærer bort den gjennomsiktige kanten, farger treverket likt eikerammen i 21 (snitt og spredning per fargekanal) og demper de lyseste årene så den kremhvite teksten har minst 4,5:1. På siden skjæres bare endene med bladene ut, så bare midten strekkes. Valgt i prototypen 2026-12-08 ([.working/runde-tre/](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/runde-tre/)). Lagret fra «Mørk valnøttplakett med bladutskjæringer.png».

## 24-WoodSign.png
Viser: En stor, mørk treplakett med en smal kantlist og utskårne blader i alle fire hjørner.
Brukes på nettsida: Ja, siden 2026-12-08 (runde tre): bunnfeltet på alle gjestesidene, i full bredde på mobil og som et skilt midt på siden (høyst 640 px) på PC. `tools/prepare_images.py` skjærer ut plata (x 23–1749, y 29–839), farger den likt eikerammen i 21 og lager fire filer: treverket uten blader og kant (`treskilt.jpg`, lagt én gang, aldri gjentatt), kantlista (`treskilt-kant.png`) og de fire bladhjørnene (`treskilt-oppe-venstre.png` osv.), som glir over i treverket. De lyseste årene dempes så den kremhvite teksten har minst 4,5:1 på hver piksel. Valgt i prototypen 2026-12-08. Lagret fra «Detaljert utskåret treplakett med bladmotiver.png».

## 25-FlowerLine.png
Viser: Den samme tynne, olivengrønne streken med en liten bukett brudeslør i midten, men med gjennomsiktig bakgrunn.
Brukes på nettsida: Fra 2026-12-08 (runde fire) til 2026-12-09 (runde fem, erstattet av 26): over og under «Alt om helgen» på forsida, 296 px, i stedet for 20. Rikke laget den som gjennomsiktig PNG fordi utklippet av 20 ga hule kronblader. `tools/prepare_images.py` lager `static/img/blomsterlinje.png` direkte fra denne fila: skjærer den til det synlige og farger den rette streken utenfor buketten lys krem (`#E7E0CC`), som før, fordi den olivengrønne nesten ikke synes på det grønne. Stilkene og blomstene beholder fargene. Prøvene ligger i [.working/runde-fire/](../../ux-designs/ux-aill-handle-it-2026-11-10/.working/runde-fire/). Valgt 2026-12-08. Lagret fra «Dekorativ blomsterdekorasjon med brudeslør.png».

## 26-FlowerLineWhite.png
Viser: Den samme tynne streken med en liten bukett brudeslør i midten, men helt hvit: blomster, stilker og strek, på gjennomsiktig bakgrunn (2172 × 724).
Brukes på nettsida: Ja, siden 2026-12-09 (runde fem): over og under «Alt om helgen» på forsida, 296 px, i stedet for 25. Rikke ville ha blomsterlinja helt hvit. `tools/prepare_images.py` lager `static/img/blomsterlinje.png` direkte fra denne fila: fjerner det svake sløret med alfa 1–8, skjærer den til det synlige og skalerer den til 592 px bredde. Fargene endres ikke, så bildet er hvitt slik Rikke tegnet det. Spesifikasjonen er [spec-runde-fem-innhold.md](../../../implementation-artifacts/spec-runde-fem-innhold.md). Lagret fra «Hvit baby’s-breath blomsterlinje.png».
