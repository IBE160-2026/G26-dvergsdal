# Refleksjonsrapport – Programmering med KI

## 1. Gruppeinformasjon

**Prosjekt:** G26 – *AI'll handle it*

**Prosjektmedlem:** Rikke Dvergsdal (arbeidet individuelt)

**Studentnummer:** 261382

**E-post:** rikke.dvergsdal@himolde.no

**Dato:** 15.12.2026

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

Jeg utviklet bryllupsnettsiden til mitt og Valdemars bryllup i 2028. Gjestene åpner invitasjonen med en personlig lenke, finner program og praktisk informasjon og kan svare for husstanden sin. Vi har en administrasjonsside for å følge opp svar, matbehov og betalinger. Et viktig mål var at nettsiden skulle være forståelig og brukbar for gjester i ulike aldre, særlig på mobil ([prosjektbeskrivelse og skjermbilder i README](../README.md)).

### 2.2 Arbeidsmetodikk

Jeg gjennomførte prosjektet alene i tråd med faget, og brukte BMAD-metoden til å gå fra produktbrief og krav til UX-beskrivelser, arkitektur, epics, stories og implementering. Jeg brukte KI som støtte gjennom planlegging, programmering og gjennomgang. Jeg arbeidet med Claude Code fra september til 27. november. Da Claude nådde bruksgrensen, brukte jeg Codex 28.–29. november til deler av implementeringen. Claude Code gjennomgikk arbeidet etterpå og ble brukt videre. Jeg tok beslutningene om hva som skulle bygges og hvilke forslag som passet prosjektet. Verktøybyttet og styringen av KI-forslagene er dokumentert i [sesjonsloggene](../.logs/rikke/README.md).

Arbeidet ble organisert i Git med små endringer, grener og pull requests. KI-øktene og viktige prompts er dokumentert i `.logs/rikke/`. Jeg brukte også automatiske tester og kodekontroller, manuelle tester i nettleser og testing på telefon. Familien brukertestet nettsiden 6. desember 2026; testplanen dokumenterer også en test der en eldre gjest prøvde å fullføre svarskjemaet alene.

### 2.3 Teknologi og verktøy

- **Backend og nettsider:** Python 3.14 og Django 6.1
- **Database:** SQLite lokalt; PostgreSQL hos Neon for den publiserte løsningen
- **KI-verktøy:** Claude Code og Codex
- **Planlegging:** BMAD
- **Versjonskontroll:** Git og GitHub
- **Visuelle ressurser:** egne bilder og bildeverktøy brukt i designarbeidet
- **Kvalitetssikring:** pytest, Ruff, djLint, manuell testplan og testing på telefon

### 2.4 Utviklingsfaser

**Fase 1: Planlegging og avgrensing**

Jeg utviklet produktbrief, PRD, UX-beskrivelser, arkitektur og epics/stories med BMAD og KI-støtte. Jeg justerte forslagene ut fra egne behov og vurderinger. Tidlig i prosjektet trodde jeg at emnet krevde en KI-funksjon i selve nettsiden. Etter at jeg fikk avklart at dette ikke var et krav, fjernet jeg KI-assistentene fra planen fordi de ville koste penger å drifte ([sesjonslogg om endringen](../.logs/rikke/998-2026-09-26-12-49-07-fjern-ki-funksjoner.md)).

Jeg ba KI om å endre planen slik: «ønsker å endre briefen min. viser seg at å ha AI implementert i nettsiden min koster penger og ikke er et krav i faget. ønsker derfor å fjerne det fra mitt prosjekt». Det er et eksempel på at jeg brukte KI til å endre retning etter at jeg hadde sjekket forutsetningen, ikke bare til å fortsette med den første planen.

Jeg planla også utseendet før implementeringen. Jeg samlet referansebilder, skrev ned hvordan farger, typografi og komponenter skulle brukes, og laget en UX-beskrivelse av hvordan gjestene skulle oppleve sidene. Jeg beholdt ikke alle KI-forslagene: jeg viste til egne eksempler og ba om nye runder når et forslag ikke passet. Dette arbeidet ligger i [designbeskrivelsen](../.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md) og [opplevelsesbeskrivelsen](../.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md).

**Fase 2: Implementering**

Nettsiden ble bygd story for story. Jeg brukte først Claude Code, og Codex overtok deler av implementeringen da Claude nådde bruksgrensen. Jeg ba deretter Claude om å vurdere om Codex-arbeidet holdt mål. Reviewen fant blant annet problemer i mellomliggende test- og formateringstilstander. Jeg valgte å beholde arbeidet, men sørget for at funnene ble rettet og at endelig tilstand var kontrollert ([sesjonslogg om reviewen](../.logs/rikke/932-2026-11-30-10-12-53-review-av-codex-arbeidet.md)).

Jeg ba om en uavhengig vurdering før jeg avgjorde om koden skulle beholdes: «ser bra ut, men start med en review og ta en vurdering på om det er bra nok eller om vi skal bygge alt på nytt». Jeg brukte denne kontrollen til å ta en beslutning basert på testresultater og kodegjennomgang, ikke bare på at en KI hadde fullført oppgaven.

Et viktig teknologivalg var Django som rammeverk. Arkitekturdokumentet begrunner valget med at innlogging, skjemabeskyttelse og andre byggesteiner følger med i ett Python-program. Dermed var det mindre sikkerhetskode å få KI til å generere og kontrollere. Regler som summer og betalingsstatus ble skilt fra visning og datalagring, slik at samme regler kan brukes av gjestesidene og admin og testes direkte ([arkitektur forklart på norsk](../.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/oversikt.md)).

**Fase 3: Testing og forbedring**

Jeg kombinerte automatiserte tester med manuell testing, også på min egen telefon. En test på iPhone avdekket en dialog med manglende bakgrunnsfarge som de automatiske testene ikke hadde fanget. Feilen ble rettet, og det ble lagt til en test som sjekker at brukte CSS-fargevariabler er definert. Brukertesting og egne telefontester førte også til flere justeringer av innhold, utseende og ytelse ([manuell testplan](manual-test-plan.md)).

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Feil i stilarket som bare ble synlig på telefon**

Under en manuell test på iPhone var dialogen «Se over endringene» nesten uleselig: bakgrunnen manglet, slik at den mørke teksten lå mot en mørkegrønn flate. Årsaken var at stilarket viste til en CSS-variabel som ikke var definert. Variabelnavnene ble rettet, og en automatisk test ble lagt til for å kontrollere at CSS-variabler som brukes faktisk finnes. Dette viste meg at en side kan lastes og samtidig ha en alvorlig visuell feil som vanlige automatiske tester ikke oppdager. KI hjalp med feilsøking og retting etter at jeg hadde fanget problemet på telefonen ([testplanen](manual-test-plan.md)).

**Demoen trengte en databaseoppdatering etter en endring**

Etter en sammenslåing manglet demodatabasen en migrering, og husstander som allerede hadde svart, fikk en feilmelding. Vercel kjører ikke databasemigreringene automatisk. Jeg fikk instruksjoner om å kjøre migreringen og fylle testdata på nytt, gjennomførte dem mot demodatabasen og kontrollerte at sidene virket igjen. Dette gjorde meg mer oppmerksom på at kodeendringer og databaseendringer må følges opp sammen når appen publiseres ([sesjonslogg om runde fem](../.logs/rikke/889-2026-12-09-11-21-18-runde-fem-innhold.md)).

### 3.2 Å gjennomføre prosjektet alene

Jeg hadde ikke et team å fordele arbeidet eller det løpende ansvaret med. Det gjorde prosjektet krevende: jeg måtte finne ut av mye selv, og det tok både tid og energi. Jeg hadde ikke så stor IT-kompetanse fra før – det var en av grunnene til at jeg begynte på årsstudiet i IT – og mye av arbeidet var nytt for meg.

Når jeg sto fast, brukte jeg KI til veiledning, slo opp i pensumbøkene og spurte bekjente med mer kompetanse. Jeg brukte også tid på å prøve å finne ut av ting selv. Et eksempel var Terminalen, som jeg aldri hadde brukt før; samboeren min veiledet meg i hvordan jeg skulle bruke den. KI hjalp meg både med forklaringer, oppdeling av oppgaver, kode og feilsøking. Jeg forsøkte å bruke KI så godt som mulig gjennom hele prosessen, samtidig som jeg måtte vurdere hva jeg skulle gjøre med forslagene.

### 3.3 KI-spesifikke utfordringer

KI kunne handle på en feil forutsetning eller gjøre noe jeg ikke hadde bedt om. Tidlig opprettet KI et nytt Git-repo uten å spørre, selv om prosjektet skulle kobles til gruppens repo. Jeg ba KI angre endringen. I en annen tidlig fase skrev KI inn at emnet krevde en KI-funksjon i nettsiden, basert på min egen misforståelse av emnekravet. Da jeg fikk dette avklart, endret jeg briefen og fjernet funksjonene fra planen. Disse hendelsene viser at en tydelig prompt ikke alene garanterer at forutsetningene er riktige; jeg måtte selv kontrollere både krav og handlinger ([logger fra briefarbeidet](../.logs/rikke/999-2026-09-23-18-41-07-product-brief.md) og [endringen av KI-funksjonene](../.logs/rikke/998-2026-09-26-12-49-07-fjern-ki-funksjoner.md)).

En gjentakende utfordring var at KI tok designvalg jeg ikke var enig i. Jeg måtte forklare hva som ikke fungerte, vise til referanser og korrigere flere utkast før uttrykket nærmet seg det jeg ønsket. I noen tilfeller tok jeg selv over bildearbeidet og laget eller justerte bildene i Chat CPT som jeg benyttet for å lage bildene. Dette var ikke et tegn på at KI var ubrukelig for meg; jeg forventet at arbeidet skulle gå gjennom flere runder.

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

KI hjalp meg på tvers av hele arbeidsprosessen: med forklaringer når jeg møtte nye begreper, med å dele opp oppgaver, skrive kode og finne feil. Jeg forsøkte å utnytte KI så godt som mulig, samtidig som jeg selv måtte arbeide med å forstå hva forslaget gjorde og om det passet behovet mitt.

**Effektivitet og produktivitet:** Uten KI kunne jeg ikke bygget den samme løsningen alene innenfor tiden jeg hadde. KI gjorde det mulig å jobbe med en egenutviklet løsning og mange spesifikke funksjoner, i stedet for å velge en ferdig malbasert nettsidebygger med færre valgmuligheter. KI kunne også hjelpe meg med å gjøre ideer om til konkrete førsteutkast som jeg kunne vurdere og endre.

**Læring og forståelse:** Jeg ba om forklaringer fra starten av. Når jeg ikke visste hvordan jeg skulle gå videre, kunne jeg spørre KI om veiledning, men jeg brukte også pensumbøker, egne forsøk og hjelp fra bekjente. For meg var styrken at jeg kunne lære mens jeg bygget noe som betydde noe for meg, ikke bare lese om et generisk eksempel.

**Kvalitet på løsningen:** KI gjorde det mulig å gjennomføre og kontrollere et stort omfang av arbeid, men kvaliteten kom ikke automatisk av at kode ble generert. Jeg måtte teste, be om gjennomganger og gjøre egne vurderinger. Eksempelet med iPhone-dialogen og papirkanten viser at løsningen måtte ses og prøves i praksis. KI var nyttig både som kodehjelp og som partner i å analysere feil, men jeg måtte fortsatt avgjøre om resultatet var godt nok.

Før prosjektet visste jeg ikke engang hvordan jeg skulle begynne å lage en nettside. Nå har jeg mye bedre forståelse for hvordan applikasjoner bygges, og opplever at jeg har lært utrolig mye. Fra starten av gjorde jeg det tydelig at jeg ville ha forklaringer underveis, slik at jeg kunne forstå hva som skjedde og ikke bare få kode levert ([sesjonslogg fra produktbriefen](../.logs/rikke/999-2026-09-23-18-41-07-product-brief.md)).

### 4.2 Begrensninger og ulemper

KI tok mange designvalg jeg ikke likte, så jeg måtte korrigere og prøve igjen. Eksempel vis har jeg, som del av designet, "ark" som ligger over en bakgrunn. På disse arkene står de informasjon gjestene skal lese. Tanken er at det er som å få en fysisk invitasjon på ark. Papirkantene på arkene er et eksempel på korrigering: både utseendet og måten effekten ble tegnet på, påvirket resultatet. Jeg fant fram eksempler på hvordan jeg ville at kanten skulle se ut, beskrev retningen og jobbet gjennom flere runder. Senere så jeg på telefonen at siden «Vår historie» fortsatt lastet sakte, og at papiret først viste en grønn bakgrunnen før det hoppet på plass. KI undersøkte årsaken, viste meg en forhåndsvisning av en løsning med ferdige kantbilder, og jeg godkjente den før den ble bygd. I WebKit-målinger på PC falt første visning fra rundt 30 til 3 sekunder, og hvert steg ved scrolling fra 15–30 sekunder til 0,1–1 sekund. Dette lærte meg at konkrete bildeeksempler gjør det lettere for KI å forstå hva jeg mener, og at KI kan trenge flere runder både for å treffe uttrykket og finne feil.

Jeg oppfatter ikke slike feil og bomskudd som grunn til å stole mindre på KI: jeg vet at KI kan gjøre feil, og jeg regner ikke med at første forsøk blir perfekt. For meg er arbeidet med KI iterativt. Det er likevel jeg som menneske som står ansvarlig for det som blir produsert, så jeg må vurdere resultatet i stedet for å godta det automatisk ([sesjonslogg om papirkantene og hastigheten](../.logs/rikke/886-2026-12-13-14-19-00-papirark-i-safari.md)).

En begrensning for meg er at jeg ikke kan forklare hver enkelt linje KI har skrevet. Det betyr at jeg må være bevisst på forskjellen mellom å kunne bruke og vurdere en løsning på overordnet nivå og å forstå all implementasjonsdetalj. Jeg forsøkte å motvirke avstanden ved å be om forklaringer, lese dokumentasjonen, følge tester og få arbeidet gjennomgått. Jeg synes ikke førsteutkastene måtte være perfekte for at KI skulle være nyttig; det avgjørende var at jeg kunne få fram hva jeg ønsket og kontrollere de senere versjonene.

### 4.3 Sammenligning: med og uten KI

Uten KI ville prosjektet sett helt annerledes ut. Jeg måtte først lære programmene og programmeringsspråkene selv, og det ville tatt svært lang tid. Jeg tror derfor at jeg hadde endt med å bruke en ferdig nettsidebygger og en mal. Det ville gitt meg færre valgmuligheter, og jeg hadde på ingen måte kunnet lage den samme nettsiden. Selv om jeg allerede hadde kunnet programmene og språkene, tror jeg det ville tatt altfor lang tid å utvikle hele løsningen alene uten KI. Samtidig føler jeg at jeg fikk en dypere forståelse av utviklingsprosessen enn jeg hadde da jeg startet, fordi jeg begynte med så lite forkunnskap.

### 4.4 Samlet vurdering

For meg var KI en svært positiv faktor for hva jeg kunne få til i dette prosjektet alene. Det ga meg mulighet til å utvikle en mer omfattende og personlig løsning enn jeg tror jeg ellers ville ha laget. Den viktigste betingelsen var at KI ikke fikk bestemme alene: jeg måtte komme med egne krav, forklare hva som ikke fungerte, teste løsningene og ta ansvar for det endelige resultatet.

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Selv om KI skrev koden, mener jeg at ansvaret ligger hos meg som menneske og den som står bak prosjektet. Jeg kan ikke fraskrive meg ansvar ved å si at KI laget noe. Derfor må jeg forstå nok til å vurdere resultatet, rette det som er feil og kontrollere at det fungerer for gjestene.

### 5.2 Transparens

Jeg har dokumentert KI-øktene, viktige prompts og beslutninger i sesjonsloggene. Der står det også når KI-forslag ble godtatt, endret eller avvist. Det gjør verktøybruken og arbeidsprosessen synlig for andre som skal vurdere prosjektet ([oversikt over sesjonsloggene](../.logs/rikke/README.md)).

### 5.3 Påvirkning på læring og kompetanse

Jeg hadde begrenset IT-erfaring da jeg begynte, og mye var nytt. Jeg brukte derfor både KI-veiledning, pensumbøker, egne forsøk og hjelp fra bekjente. Før prosjektet visste jeg ikke hvordan jeg skulle starte på en nettside; etter prosjektet har jeg langt bedre forståelse for hvordan applikasjoner kan bygges. Jeg må likevel være ærlig om grensen for forståelsen min: jeg kan ikke forklare hver enkelt linje KI-en har generert. Jeg oppfatter ikke at det var hensikten med dette faget, men jeg må kunne forstå hoveddelene og kontrollere at løsningen virker og følger kravene.

### 5.4 Arbeidsmarkedet

Jeg tror KI vil fjerne og korte ned på mange arbeidsoppgaver. Samtidig tror jeg den vil åpne for flere muligheter fordi man ikke lenger trenger å være ekspert for å gjennomføre mange typer arbeid, for eksempel programmering. Viktige egenskaper tror jeg er å være nysgjerrig og uredd, prøve nye muligheter og være glad i å lære. KI kan senke terskelen for å begynne, men jeg tror fortsatt at vurderingsevne og forståelse blir viktig.

### 5.5 Datasikkerhet og personvern

Prosjektet håndterer opplysninger som krever omtanke, blant annet allergier, kontaktinformasjon og betalinger. Planen og arkitekturen skiller mellom svar og samtykke til å lagre allergiopplysninger. Jeg valgte også å lagre telefonnummer og e-post for å gjøre oppfølging enklere, selv om KI foreslo å begrense lagringen til navn. Det viser at personvernvalg må veies mot hvordan løsningen faktisk skal brukes. Jeg la ikke ekte gjestedata eller hemmeligheter inn i KI-verktøyene. Det er viktig for meg at man tenker gjennom hvilken informasjon man deler, særlig når et prosjekt behandler personopplysninger ([sesjonslogg om PRD-beslutningene](../.logs/rikke/992-2026-11-07-20-56-52-prd.md)).

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

KI kan produsere store deler av en løsning raskt, men det betyr ikke automatisk at koden er riktig eller lett å vedlikeholde. Jeg brukte stories og arkitekturdokumenter for å holde arbeidet strukturert, og tester og review for å finne feil. Jeg forstår mye mer av hvordan applikasjonen henger sammen enn jeg gjorde ved starten, men jeg kan ikke gå gjennom hver linje KI skrev og forklare den. For meg ble derfor tester og forklaringer av arkitekturen viktige måter å kontrollere helheten på.

### 6.2 Standarder og beste praksis

Jeg erfarte at KI-forslag måtte kontrolleres mot krav, tester, reelle nettlesere og telefoner. For eksempel viste iPhone-testen at en side som teknisk lastet, likevel kunne være vanskelig å lese. I et annet tilfelle viste Safari-målinger at den visuelle papirkanteffekten var en stor ytelsesflaskehals; løsningen ble laget som bilder, kontrollert i flere nettlesere og fulgt av tester ([testplan](manual-test-plan.md), [sesjonslogg om papirark](../.logs/rikke/886-2026-12-13-14-19-00-papirark-i-safari.md)).

### 6.3 Fremtidig utvikling

Jeg tror nysgjerrighet, evne til å lære og evne til å kontrollere KI-resultater blir viktigere for utviklere. Det blir nyttig å kunne utforske funksjoner og verktøy man ikke kunne brukt før, men man må også forstå nok til å vite om det som ble laget er riktig. Erfaringen min er at KI gjør det mulig å prøve mer, men at jeg selv må veilede den og ta stilling til resultatet.

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

1. Konkrete eksempler og referansebilder hjelper KI å forstå hva jeg mener.
2. KI-arbeid tar flere runder; det er normalt å måtte korrigere forslag.
3. KI kan hjelpe meg å bygge noe langt mer avansert enn jeg kunne laget alene, men jeg har ansvaret for sluttresultatet.
4. Jeg kan lære mye gjennom KI når jeg ber om forklaringer, prøver selv og kontrollerer resultatene.

### 7.2 Hva ville jeg gjort annerledes?

Jeg er veldig fornøyd med løsningen og ville ikke startet prosjektet på nytt med et annet mål. Det jeg ville gjort annerledes, er å sette meg grundigere inn i BMAD helt fra starten, slik at jeg forsto rekkefølgen på prosessen bedre. Noen ganger gjorde jeg arbeid som egentlig skulle komme senere. Andre ganger utsatte jeg noe fordi jeg trodde det hørte til et senere steg, selv om jeg burde ha gjort det grundigere med én gang. En bedre forståelse av metoden kunne spart meg for omveier og gjort det lettere å vite hva jeg skulle gjøre videre. Men dette var ikke et stort problem. 

### 7.3 Anbefalinger

Jeg vil anbefale andre studenter å sette seg inn i mulighetene som finnes, og være nysgjerrige og uredd nok til å prøve. Be KI forklare og dele opp arbeidet, og vis gjerne konkrete eksempler når du skal beskrive et ønsket resultat. Samtidig må man kontrollere det som blir produsert og gjøre endringer på egne premisser. Ikke endre noe bare fordi KI foreslår det, og ikke la KI ta over styringen eller stole blindt på den. Det er brukeren som må veilede KI og ta ansvar for valgene.

### 7.4 Personlig refleksjon

Jeg startet prosjektet med lite IT-erfaring og uten å vite hvordan jeg skulle begynne å bygge en nettside. Jeg har lært mye om hvordan applikasjoner kan utvikles, og blitt kjent med verktøy og arbeidsmåter jeg ikke hadde brukt før. Jeg jobbet alene og måtte holde oversikt og ansvar selv, men hentet støtte fra KI, pensumbøker, bekjente og samboeren min når jeg sto fast. Prosjektet tok tid og energi, men jeg er veldig fornøyd med løsningen. Erfaringen min er at KI gjør mer mulig, men at utvikleren fortsatt må styre prosessen, forklare hva som ønskes og vurdere resultatet. Jeg trenger ikke kunne alt på forhånd for å begynne, men jeg må være villig til å lære underveis og undersøke det jeg ikke forstår.

## 8. Vedlegg

- [GitHub-repoet](https://github.com/IBE160-2026/G26-dvergsdal)
- [README og oppskrift for å kjøre prosjektet](../README.md)
- [Sesjonslogger for KI-bruken](../.logs/rikke/README.md)
- [Manuell testplan](manual-test-plan.md)

**Ordantall:** ca. 3 100.
