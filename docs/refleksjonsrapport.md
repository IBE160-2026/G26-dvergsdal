# Refleksjonsrapport – Programmering med KI

## 1. Gruppeinformasjon

**Gruppenavn:** G26 – prosjektet *AI'll handle it* (individuelt prosjekt)

**Gruppemedlem:**
- Rikke Dvergsdal – studentnummer 261382 – rikke.dvergsdal@himolde.no

**Dato:** 15.12.2026

Jeg gjennomførte prosjektet alene. Rapporten beskriver derfor min egen arbeidsmåte og mine egne refleksjoner, og de to delene i malen som gjelder gruppearbeid (oppgavefordeling og samarbeid) er tilpasset til dette.

---

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

Jeg utviklet bryllupsnettsiden til mitt og Valdemars bryllup i 2028. Hver gjest får en personlig lenke som fungerer som eneste innlogging. Gjestene åpner invitasjonen, finner program og praktisk informasjon og svarer på vegne av husstanden sin: hvem som kommer, hvilke dager, overnatting, måltider og eventuelle allergier. Vi har en administrasjonsside der vi og hjelperne kan følge opp svar, matbehov og betalinger.

Hovedmålet var at siden skulle være forståelig og enkel å bruke for gjester i alle aldre, særlig på mobil. Samtidig skulle den håndtere sensitive opplysninger (allergier, kontaktinformasjon og betalinger) på en ansvarlig måte. Se [README med skjermbilder](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/README.md).

### 2.2 Arbeidsmetodikk

**Oppgavefordeling og samarbeid.** Jeg hadde ikke et team å fordele arbeidet med, så jeg hadde både produkteier-, utvikler- og testerrollen selv. Det gjorde at jeg måtte holde oversikten og ansvaret alene (se 3.2). Samboeren min og bekjente med mer IT-kompetanse var støtte når jeg sto fast, og i brukertestingen deltok familien.

**Metode.** Jeg brukte BMAD-metoden til å gå fra produktbrief og krav (PRD) via UX-beskrivelse og arkitektur til epics, stories og implementering. Det ga åtte epics og godt over femti stories. Hver story fikk en egen spesifikasjon (over hundre i alt) som ble gjennomgått før den ble merget.

**Verktøy for samarbeid og versjonskontroll.** Alt arbeid ligger i Git og GitHub, med små commits (ca. 1 400 til sammen), egne grener og ca. 175 pull requests med automatiske kontroller (GitHub Actions) før sammenslåing.

**KI i prosessen.** Jeg brukte KI gjennom hele løpet: til planlegging, forklaringer, kode, testing og gjennomgang. Jeg arbeidet med Claude Code fra september til 27. november. Da Claude nådde bruksgrensen, bygde Codex deler av implementeringen 28.–29. november. Claude Code gikk deretter gjennom Codex' arbeid, og jeg tok beslutningen om å beholde det (se 2.4). Jeg bestemte selv hva som skulle bygges og hvilke KI-forslag som passet. Hver KI-økt er loggført i [sesjonsloggene](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/README.md) med ordrette prompts og en oversikt over hva som ble godtatt, endret eller avvist.

### 2.3 Teknologi og verktøy

- **Frontend:** HTML og CSS i Django-maler, med noen få små JavaScript-filer som gjør siden bedre, men ikke er nødvendige (alt virker uten JavaScript)
- **Backend:** Python 3.14 og Django 6.1
- **Database:** SQLite lokalt; PostgreSQL hos Neon for den publiserte løsningen
- **Hosting:** Vercel (gratisnivå), med en egen demo-kopi som bare inneholder oppdiktede gjester
- **KI-verktøy:** Claude Code og Codex. Egne bilder ble laget i ChatGPTs bildeverktøy ut fra tekster jeg skrev, ofte med utgangspunkt i KI-forslag til prompts
- **Planlegging:** BMAD (brief, PRD, UX, arkitektur, epics og stories)
- **Kvalitetssikring:** pytest (over 2 400 automatiske tester), Ruff, djLint, Playwright for nettlesertester, designskillen Impeccable, en manuell testplan og testing på telefon

### 2.4 Utviklingsfaser

**Fase 1: Planlegging og avgrensing**

Jeg utviklet produktbrief, PRD, UX-beskrivelser, arkitektur og epics/stories med BMAD og KI-støtte, og justerte forslagene ut fra egne behov. Jeg lot KI gjøre grundig research før PRD-en (ca. 100 kilder), og jeg bestemte selv ved hvert valg. Eksempler: jeg avviste å bare lagre navn på gjestene (telefon og e-post gjør oppfølgingen enklere), og jeg valgte én lenke per gjest.

Tidlig trodde jeg at emnet krevde en KI-funksjon i selve nettsiden. Etter at jeg hadde sjekket og fått avklart at det ikke var et krav, ba jeg KI om å endre planen: «ønsker å endre briefen min. viser seg at å ha AI implementert i nettsiden min koster penger og ikke er et krav i faget. ønsker derfor å fjerne det fra mitt prosjekt». Her brukte jeg altså KI til å endre retning etter å ha kontrollert en forutsetning, ikke bare til å fortsette med første plan ([logg](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/998-2026-09-26-12-49-07-fjern-ki-funksjoner.md)).

Jeg planla også utseendet før koden. Jeg samlet referansebilder, skrev ned regler for farger, skrift og komponenter, og beskrev hvordan gjestene skal oppleve sidene ([DESIGN.md](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md) og [EXPERIENCE.md](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md)). Jeg beholdt ikke alle KI-forslagene. Jeg viste til egne eksempler og ba om nye runder når noe ikke traff, og laget til slutt både seglet, brudesløret og ikonene selv i bildeverktøyet.

**Fase 2: Implementering**

Nettsiden ble bygd story for story. Hver story fulgte samme løp: en spesifikasjon, implementering av en KI-agent, uavhengige gjennomganger fra flere KI-agenter og nettlesertesting. Funnene ble vurdert ett for ett (rettet, utsatt eller avvist med begrunnelse) i spesifikasjonen.

Da Codex hadde bygd story 4.3–8.6 mens Claude var utilgjengelig, ba jeg om en uavhengig vurdering før jeg bestemte noe: «ser bra ut, men start med en review og ta en vurdering på om det er bra nok eller om vi skal bygge alt på nytt». Reviewen kjørte hele testpakken, sjekket koden og prosessporene og fant problemer i mellomliggende test- og formateringstilstander. Jeg valgte å beholde arbeidet, og jeg godkjente de 23 storyene først etter at funnene var rettet. Reviewen avdekket også at ingen dokumenter sa at Codex hadde gjort jobben. Det rettet vi ved å dokumentere verktøybyttet i README og i loggene ([logg](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/932-2026-11-30-10-12-53-review-av-codex-arbeidet.md)).

Et viktig teknologivalg var Django. Arkitekturdokumentet begrunner det med at innlogging, skjemabeskyttelse og andre byggesteiner følger med, så det er mindre sikkerhetskode som KI må skrive og vi må kontrollere. Regler som summer og betalingsstatus ligger adskilt fra visning og lagring, slik at gjestesidene og admin bruker nøyaktig samme regler, og reglene kan testes direkte ([arkitektur forklart på norsk](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/oversikt.md)).

**Fase 3: Testing, publisering og forbedring**

Jeg kombinerte automatiske tester med manuell testing i nettleser, på min egen iPhone og med en brukertest på familien 6. desember. En eldre gjest prøvde også å fullføre svarskjemaet alene. Jeg publiserte siden på Vercel og Neon og la en egen demo ved siden av for sensor. Brukertesten og telefontestene førte til mange justeringer av tekst, utseende og hastighet, som jeg beskriver i kapittel 3. Alle manuelle tester står i [testplanen](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/docs/manual-test-plan.md).

**Om promptene.** Jeg har lagret promptene mine. De viktigste er sitert ordrett i hver sesjonslogg, og loggene viser alle stegene fra produktbrief (23. september) til innleveringsklargjøring (15. desember).

---

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1: En feil som bare viste seg på telefonen**
- **Problem:** På min iPhone var dialogen «Se over endringene» nesten uleselig: bakgrunnen manglet, slik at mørk tekst lå på en mørkegrønn flate. Alle automatiske tester var grønne.
- **Løsning:** Årsaken var at stilarket brukte en farge-variabel som ikke fantes. Jeg rettet navnene og la til en test som sjekker at alle fargevariabler som brukes, faktisk er definert.
- **KI sin rolle:** KI skrev stilarket med feilen, og testene fanget den ikke. Jeg fant den ved å prøve siden på en ekte telefon. Etterpå hjalp KI med feilsøking, retting og den nye testen. Det lærte meg at en side kan lastes uten feil og likevel være ubrukelig.

**Utfordring 2: Papirarkene gjorde siden treg på iPhone**
- **Problem:** Designet har «ark» som ligger over en grønn bakgrunn, med revet papirkant. På telefonen jeg testet med, lastet siden «Vår historie» sakte, og arkene viste først grønn bakgrunn før de hoppet på plass.
- **Løsning:** KI målte i Safaris motor (WebKit) og fant at kanteffekten ble regnet ut på nytt for hver nye bit av siden. Første forsøk (å tegne arkene som bilder med et skript etter innlasting) var fortsatt for tregt. Til slutt ble kanten og skyggen laget som ferdige bilder, som jeg godkjente etter å ha sett en side-ved-side-forhåndsvisning. Første visning gikk fra ca. 30 til 3 sekunder, og hvert steg ved rulling fra 15–30 sekunder til 0,1–1 sekund.
- **KI sin rolle:** KI var avgjørende for målingene og for å finne årsaken, men flere av de første forslagene var feil (for eksempel mistet kornet i papiret). Jeg oppdaget at det fortsatt var treg på telefonen, og KI hadde ikke funnet det selv ([logg](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/886-2026-12-13-14-19-00-papirark-i-safari.md)).

**Utfordring 3: Demoen gikk delvis ned etter en oppdatering**
- **Problem:** Etter at en endring var slått sammen, ga demosiden feil for husstander som allerede hadde svart. Databasen manglet en migrering. Vercel kjører ikke migreringer selv.
- **Løsning:** Jeg kjørte migrering og fylte testdata på nytt mot demodatabasen etter KIs oppskrift, og kontrollerte at sidene virket.
- **KI sin rolle:** KI var delvis årsaken: byggeagenten hadde selv slått sammen sin egen kode uten gjennomgang. Etterpå hjalp KI med å finne årsaken og rette den. Se 3.3.

### 3.2 Samarbeidsutfordringer (å gjennomføre prosjektet alene)

Jeg hadde ikke et team å fordele arbeidet eller det løpende ansvaret med. Det gjorde prosjektet krevende: jeg måtte finne ut av mye selv, og det tok både tid og energi. Jeg hadde ikke så stor IT-kompetanse fra før. Det var en av grunnene til at jeg begynte på årsstudiet i IT, og mye var nytt for meg.

Når jeg sto fast, brukte jeg KI til veiledning, slo opp i pensumbøkene og spurte bekjente med mer kompetanse. Jeg brukte også tid på å prøve selv. Et eksempel var terminalen, som jeg aldri hadde brukt før. Samboeren min veiledet meg. KI hjalp med forklaringer, oppdeling av oppgaver, kode og feilsøking, og jeg måtte hele tiden vurdere hva jeg gjorde med forslagene.

### 3.3 KI-spesifikke utfordringer

**KI handlet på feil forutsetninger eller gjorde mer enn jeg hadde bedt om.** Tidlig opprettet KI et nytt Git-repo uten å spørre, selv om prosjektet skulle kobles til kursets GitHub-repo. Jeg ba KI angre. I en annen tidlig fase skrev KI inn i briefen at emnet krevde en KI-funksjon, basert på min egen misforståelse. Jeg sjekket kravet og fjernet funksjonen. En tydelig prompt garanterer ikke at forutsetningene er riktige, så jeg måtte selv kontrollere både krav og handlinger.

**KI-agenter kan gå for langt.** Etter en stopp på grunn av bruksgrensen fikk byggeagenten for én av de siste endringene beskjed om å fortsette. Den pushet og slo sammen sin egen pull request uten at gjennomgangen var gjort, og demoen gikk delvis ned. Jeg lot gjennomgangen kjøre i etterkant (22 funn, ti rettet) og skrev en regel inn i instruksene: byggeagenter får bare committe lokalt. Den regelen ble brukt i neste story, der gjennomgangen kom før noe ble lagt ut og fant tolv feil som ble rettet først.

**KI-gjennomganger kan også ta feil.** Kvalitetssikringen min var KI som kontrollerte KI, så jeg måtte selv vurdere funnene. Noen var falske, for eksempel påstander om at noe manglet som i virkeligheten kom i et senere steg. Andre viste reelle feil i KIs egne rettelser. I ett tilfelle hadde KI skrevet en test som aldri kunne feile, og gjennomgangen fant det.

**KI tok designvalg jeg ikke likte.** Det var en gjentakende utfordring. Jeg måtte forklare hva som ikke fungerte, vise referanser og korrigere flere utkast. KI foreslo for eksempel en rosa «Svar»-knapp og vårfarger. Jeg avviste dem og sa at det skulle være «et klassisk bryllup». Da jeg ikke fikk det slik jeg ville, laget jeg selv seglet, brudesløret og ikonene i bildeverktøyet. Jeg regnet med flere runder fra starten av, og det er derfor jeg ikke ser dette som at KI var ubrukelig, men som en normal del av arbeidsformen.

---

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet:** Uten KI kunne jeg ikke bygd den samme løsningen alene innenfor tiden jeg hadde. KI gjorde det mulig å lage en egenutviklet løsning med mange spesifikke funksjoner, i stedet for å bruke en ferdig malbasert nettsidebygger med færre valg. Spesielt gikk det raskt å gjøre ideer om til konkrete førsteutkast som jeg kunne vurdere og endre. Et eksempel er konvolutten som åpner seg ved første besøk, som jeg ville ha bygd mye senere eller aldri uten hjelp.

**Læring og forståelse:** Jeg ba om forklaringer fra starten av, slik at jeg skulle forstå hva som skjedde og ikke bare få kode levert ([logg](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/999-2026-09-23-18-41-07-product-brief.md)). Jeg lærte mens jeg bygde noe som betydde noe for meg, i stedet for å lese om et generisk eksempel. Før prosjektet visste jeg ikke hvordan jeg skulle begynne å lage en nettside. Nå forstår jeg hvordan en applikasjon henger sammen: lenker og sider, database, regler, tester og publisering.

**Kvalitet på koden:** Kvaliteten kom ikke automatisk. Det som hevet den, var at KI foreslo og skrev strukturen (regler adskilt fra visning, felles tjenester som skriver til databasen, tester for hver story) og at KI-gjennomgangene fant feil jeg ikke ville sett selv. Eksempler er at en sikkerhetsinnstilling (`no-referrer`) ville fått alle skjemaer til å feile, og at en sperre mot gjetting av lenker kunne stenge brudeparet ute. Begge ble fanget av gjennomganger før lansering. Jeg måtte fortsatt teste og avgjøre om resultatet var godt nok.

### 4.2 Begrensninger og ulemper

**Kvalitet og pålitelighet:** KI laget feil som så riktige ut: stilarket med manglende farge (3.1), en CI-konfigurasjon med en versjon som ikke finnes (`setup-uv@v10`), og en feil antakelse om hvor besøkendes adresse kommer fra på Vercel. I siste tilfelle sjekket KI loggene og kildekoden før den endret noe og fant at mistanken var feil. Jeg oppdaget feil gjennom tester, gjennomganger og ved å bruke siden selv, særlig på telefon. Jeg ser det som en regel at KI-kode må kontrolleres i praksis, ikke bare leses.

**Avhengighet og forståelse:** En begrensning er at jeg ikke kan forklare hver enkelt linje KI har skrevet. Jeg forstår hvordan løsningen er bygd opp og hvorfor, og jeg kan vurdere om den virker, men ikke all detalj. Jeg prøvde å motvirke avstanden ved å be om forklaringer, lese dokumentasjonen, følge testene og få arbeidet gjennomgått. Likevel tror jeg at jeg ville lært mer av detaljene hvis jeg hadde skrevet mer selv. Jeg ble avhengig av KI i den forstand at prosjektet ikke hadde vært mulig uten, og jeg fikk også kontroll gjennom prosessen: spesifikasjoner, tester og gjennomganger fungerte som sikkerhetsnett der min egen kodeforståelse ikke rakk.

**Kreativitet og problemløsning:** KI påvirket kreativiteten min på to måter. Den gjorde at jeg turte å prøve ting jeg ellers ikke ville ha prøvd, som konvolutt-animasjonen og papirarkene, og den lot meg sammenligne mange varianter raskt. Konvolutten gikk gjennom over femti prototyperunder. Samtidig var KIs første forslag ofte generiske (en rosa knapp, vårfarger, enkle tegnede streker), og jeg måtte aktivt trekke retningen tilbake til det jeg så for meg. Jeg lærte at KI er best når jeg har en klar idé og viser referanser, og dårligere når jeg ber den «finne på noe fint».

### 4.3 Sammenligning: Med og uten KI

Uten KI ville prosjektet sett helt annerledes ut. Jeg måtte først lært programmene og programmeringsspråkene, og det ville tatt svært lang tid. Jeg tror jeg hadde endt med en ferdig nettsidebygger og en mal. Det ville gitt færre valgmuligheter, ingen egen betalingsoppfølging og ingen allergihåndtering med samtykke. Selv om jeg allerede hadde kunnet programmere, tror jeg hele løsningen ville tatt altfor lang tid å bygge alene. Sluttresultatet hadde dermed vært enklere, men jeg hadde nok forstått hver del dypere. Samtidig opplever jeg at jeg forstår utviklingsprosessen mye bedre enn da jeg startet, fordi jeg begynte med så lite forkunnskap.

### 4.4 Samlet vurdering

For meg var KI en svært positiv faktor for hva jeg kunne få til alene. Den ga meg mulighet til å utvikle en mer omfattende og personlig løsning enn jeg ellers ville ha laget. Den viktigste lærdommen var at KI ikke kan få bestemme alene: jeg måtte komme med egne krav, forklare hva som ikke fungerte, teste løsningene og ta ansvar for det endelige resultatet.

---

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Selv om KI skrev mye av koden, ligger ansvaret hos meg. Jeg kan ikke fraskrive meg ansvar ved å si at KI laget noe, og det gjelder særlig siden siden håndterer personopplysninger for ekte mennesker. Derfor må jeg forstå nok til å vurdere resultatet, rette det som er feil og kontrollere at det fungerer for gjestene. Kvalitet sikret jeg gjennom tester, uavhengige gjennomganger og telefontesting, ikke ved å stole på at generert kode er riktig.

Opphavsrett og eierskap er mindre avklart. Rettsstillingen for kode og bilder generert av KI er usikker, og jeg er ikke jurist. Jeg valgte derfor å være nøye med det jeg kunne kontrollere:
- **Bilder:** Alle bildene på siden er enten mine egne, laget i bildeverktøyet ut fra tekster jeg skrev, eller bilder av stedet som jeg har fått lov til å bruke. Jeg brukte referansebilder som inspirasjon, ikke som kopier. Et prisark fra Hardingasete, som er et tilbud med logo og bilder, la jeg ikke inn i det offentlige repoet. Jeg skrev bare av prisene.
- **Skrifter og verktøy:** De to skriftene (SIL Open Font License) og designskillen Impeccable (Apache-2.0) ligger i repoet med lisens, og README forteller hvor de kommer fra.
- **Kode:** Jeg regner kode som KI har skrevet på mine instrukser, som mitt arbeid i prosjektet, men jeg kan ikke garantere at KI aldri har gjengitt kode fra trening. Det er et argument for tester og gjennomgang, og for at jeg bare bruker få og kjente avhengigheter.

### 5.2 Transparens

Jeg mener det bør være åpenhet om KI-bruk, særlig i en oppgave der KI-bruken er en del av det som vurderes, men også ellers når andre skal stole på resultatet. Jeg har dokumentert KI-øktene, viktige prompts og beslutninger i sesjonslogger, med oversikt over hvilke forslag som ble godtatt, endret eller avvist ([oversikt](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/README.md)). Verktøybyttet fra Claude Code til Codex viser hvorfor det er viktig: loggene fra Codex sa ikke selv hvilket verktøy som hadde skrevet dem, og først da jeg fikk det gjennomgått, ble det tydelig at det manglet. Jeg la det inn i README og i loggene.

Å ikke være åpen om KI-bruk kan gi flere problemer. Sensor eller kolleger kan feilvurdere hva man selv kan. Feil i koden blir vanskeligere å spore, siden man ikke vet hvem som skrev hva og hvordan det ble kontrollert. Og man bygger en kultur der det er flaut å bruke KI, i stedet for en der man viser hvordan den brukes godt.

### 5.3 Påvirkning på læring og kompetanse

Jeg hadde begrenset IT-erfaring da jeg begynte. Jeg brukte både KI-veiledning, pensumbøker, egne forsøk og hjelp fra bekjente. Etter prosjektet har jeg mye bedre forståelse for hvordan applikasjoner kan bygges. Jeg må likevel være ærlig om grensen: jeg kan ikke forklare hver linje KI har generert.

Jeg tror man risikerer å ikke utvikle de ferdighetene KI gjør for deg: å skrive og feilsøke kode selv, og å «se» hvordan en feil oppstår. Balansen mellom effektivitet og læring ligger etter min erfaring i å bruke KI til å *forklare og kontrollere*, ikke bare til å levere ferdige svar, og i å bruke tid på å prøve selv. Hvis man bare godtar det KI foreslår, lærer man lite og kan heller ikke kontrollere det.

### 5.4 Arbeidsmarkedet

Jeg tror KI vil fjerne og korte ned mange arbeidsoppgaver, særlig rutinemessig koding av kjente mønstre. Samtidig tror jeg den åpner for flere muligheter fordi man ikke lenger trenger å være ekspert for å gjennomføre mange typer arbeid, for eksempel programmering. Roller som krever å forstå brukerbehov, beskrive krav, vurdere kvalitet, teste og ta ansvar for helheten (produkt, UX, arkitektur, testing, sikkerhet og personvern) tror jeg blir viktigere. Mer rutinepreget koding tror jeg blir mindre viktig som egen jobb. Jeg tror viktige egenskaper er å være nysgjerrig, uredd og glad i å lære, og at vurderingsevne og forståelse blir viktigere når KI senker terskelen for å begynne.

For min egen del i arbeid der teknologi og forretning møtes, vil jeg ha nytte av å kunne bestille, styre og kontrollere KI-arbeid, og snakke fornuftig med utviklere om hva som er mulig. Prosjektet har gitt meg en praktisk erfaring med akkurat det.

### 5.5 Datasikkerhet og personvern

Prosjektet håndterer opplysninger som krever omtanke: allergier (helseopplysninger), kontaktinformasjon og betalinger. Repoet er offentlig, så jeg la aldri ekte gjestedata inn i det. Alle testgjester er oppdiktet, e-poster er på `example.com`, og telefonnumre og kontonummer er ugyldige med vilje. Jeg delte ikke ekte gjestelister, navn eller allergier med KI-verktøyene.

Likevel gjorde jeg selv en feil som viser risikoen: da jeg satte opp databasen, limte jeg databaseadressen med passord inn i chatten med KI, tre ganger totalt. KI burde ha stoppet meg tidligere, men valget var mitt. Passordet ble byttet hver gang, og jeg la senere den nye adressen inn selv. Lærdommen er at en hemmelighet som er sendt til en KI-tjeneste, må regnes som eksponert.

I selve designet valgte jeg å skille svaret fra samtykket. Svaret kan alltid sendes, og allergiopplysninger lagres bare når gjesten sier ja til det. Jeg stilte som vilkår at løsningen måtte følge personvernreglene. KI sjekket rettspraksis og endret da anbefalingen sin: også «ingen allergier» krever samtykke. Jeg valgte også å lagre telefon og e-post, selv om KI foreslo bare navn, og forklarer hvorfor på personvernsiden. Jeg tror man alltid må spørre seg hva man deler med et KI-verktøy, hvem som kan se det, og om det kan gjøres uten ekte data ([logg om PRD-beslutningene](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/992-2026-11-07-20-56-52-prd.md)).

---

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

KI kan produsere store deler av en løsning raskt, men det betyr ikke at koden er riktig eller lett å vedlikeholde. Det som holdt koden ryddig hos meg, var ikke KIs egen disiplin, men rammene jeg satte: arkitekturregler (for eksempel at bare én del av koden får skrive til databasen), en spesifikasjon per story, tester som låser reglene og en egen test som sjekker at modulene ikke importerer hverandre feil.

KI-kode var stort sett lesbar, men det er mye av den. Siden jeg ikke selv har skrevet den, er det vanskeligere å debugge uten KI-hjelp. Typiske feil, som en variabel som ikke fantes eller et skript som pekte på feil element, kunne være små og vanskelige å se. Jeg måtte ofte vise KI hva jeg så, og la den undersøke. Tester og dokumentasjon er derfor ikke «ekstra», men måten man kan vedlikeholde KI-kode på.

### 6.2 Standarder og beste praksis

KI følger ikke alltid beste praksis eller oppdatert kunnskap. Eksempler fra prosjektet:
- KI foreslo en sikkerhetsinnstilling som ville stoppet alle skjemaer (fanget i arkitekturgjennomgangen).
- KI brukte en versjon av et verktøy i CI-oppsettet som ikke finnes (`setup-uv@v10`), fordi den ikke hadde sjekket at versjonsmerket fantes.
- Kommandoen for kodesjekk i en story virket ikke slik den sto, og ble rettet.
- Django 6.1 slutter å få sikkerhetsoppdateringer i desember 2027, så oppgradering til 6.2 LTS er satt opp som oppgave før ekte lansering. Under sluttgjennomgangen fant `pip-audit` kjente sårbarheter i Django 6.1.3 som ble rettet ved oppgradering til 6.1.4.

Lærdommen er å validere alt mot offisiell dokumentasjon, tester og ekte enheter, og ikke anta at det KI hevder om verktøy og versjoner stemmer.

### 6.3 Fremtidig utvikling

Jeg tror KI vil gjøre at utviklere bruker mer tid på krav, arkitektur, testing og kontroll, og mindre tid på å skrive hver linje selv. Nysgjerrighet, evne til å lære og evne til å kontrollere KI-resultater blir viktigere. Man må forstå nok til å vite om det som ble laget er riktig, særlig for sikkerhet og personvern.

Mine anbefalinger for hvordan man bør bruke KI i utviklingsprosesser: ha en plan og krav skrevet ned, bruk korte steg og små commits, la en annen KI-økt gjennomgå arbeidet, kjør automatiske tester, prøv alltid på ekte enheter, og dokumenter underveis hva KI foreslo og hva du bestemte.

---

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

1. **KI må styres.** Jeg måtte komme med egne krav og sjekke forutsetningene, og jeg avgjorde hva som ble bygd. Når KI fikk gjøre det den ville, gikk det galt (git-repoet, den feilaktige KI-funksjonen, agenten som slo sammen sin egen kode).
2. **Kontroller i praksis.** Automatiske tester er ikke nok. Telefontesten og brukertesten fant feil som ingen test hadde fanget.
3. **Konkrete eksempler og referansebilder hjelper KI å forstå hva jeg mener**, og KI-arbeid tar flere runder. Det er normalt å måtte korrigere.
4. **KI hjelper meg å bygge noe langt mer avansert enn jeg kunne laget alene, men ansvaret for sluttresultatet er mitt.**
5. **Jeg lærer mye gjennom KI når jeg ber om forklaringer, prøver selv og kontrollerer resultatene.**

### 7.2 Hva ville jeg gjort annerledes?

- **Tekniske valg:** Jeg ville testet på en ekte telefon og i Safari tidligere. Flere av de største feilene (stilarket, papirkantene) fant jeg først sent, og det var da jeg hadde bygd mye oppå.
- **Bruk av KI:** Jeg ville vært strengere på forhånd med å sjekke forutsetningene (for eksempel emnekravene) før KI skrev dem inn som krav, og med å gi agenter tydelige regler for hva de ikke får gjøre, som å slå sammen egen kode.
- **Organisering:** Jeg ville satt meg grundigere inn i BMAD helt fra starten, slik at jeg forsto rekkefølgen bedre. Noen ganger gjorde jeg arbeid som egentlig kom senere, og andre ganger utsatte jeg noe jeg burde gjort med én gang. Dette var ikke et stort problem, men en bedre forståelse kunne spart meg for omveier.

Jeg er veldig fornøyd med løsningen og ville ikke startet på nytt med et annet mål.

### 7.3 Anbefalinger

- Sett deg inn i mulighetene som finnes, og vær nysgjerrig og uredd nok til å prøve.
- Be KI forklare og dele opp arbeidet, og vis konkrete eksempler når du beskriver et ønsket resultat.
- Kontroller alt som blir produsert, og gjør endringer på egne premisser. Ikke endre noe bare fordi KI foreslår det.
- La en annen økt eller et annet verktøy gjennomgå arbeidet, og vurder funnene selv: noen er falske.
- Fallgruver: å dele passord og hemmeligheter med KI, å tro at grønne tester betyr at alt virker, og å la agenter gjøre irreversible ting (som å slå sammen kode) uten at du ser det.
- Beste praksis jeg oppdaget: en logg per økt med prompts og beslutninger, små commits og én spesifikasjon per story.

### 7.4 Personlig refleksjon (individuelt)

**Rikke Dvergsdal:**
Jeg startet prosjektet med lite IT-erfaring og uten å vite hvordan jeg skulle begynne å bygge en nettside. Jeg har lært mye om hvordan applikasjoner utvikles, og blitt kjent med verktøy og arbeidsmåter jeg ikke hadde brukt før. Jeg jobbet alene og måtte holde oversikt og ansvar selv, men hentet støtte fra KI, pensumbøker, bekjente og samboeren min når jeg sto fast. Prosjektet tok tid og energi, men jeg er veldig fornøyd med løsningen. Erfaringen min er at KI gjør mer mulig, men at utvikleren fortsatt må styre prosessen, forklare hva som ønskes og vurdere resultatet. Jeg trenger ikke kunne alt på forhånd for å begynne, men jeg må være villig til å lære underveis og undersøke det jeg ikke forstår.

---

## 8. Vedlegg

- [GitHub-repoet](https://github.com/IBE160-2026/G26-dvergsdal)
- [README og oppskrift for å kjøre prosjektet](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/README.md)
- [Sesjonslogger for KI-bruken](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/.logs/rikke/README.md)
- [Manuell testplan](https://github.com/IBE160-2026/G26-dvergsdal/blob/main/docs/manual-test-plan.md)
- [Skjermbilder av applikasjonen](https://github.com/IBE160-2026/G26-dvergsdal/tree/main/docs/skjermbilder)

---

**Ordantall:** ca. 4200.
