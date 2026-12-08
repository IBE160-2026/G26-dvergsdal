# Runde tre: treknapper, treskilt, blonderamme, hjørner og program

## 2026-12-08 kl. 17:23 — Rikke

### Oppgave
Rikke startet `/bmad-build` og valgte å bygge den godkjente specen for runde tre («1»). Specen samler tilbakemeldingene hennes fra telefontesten av runde to: mer tre, blonderammen tilbake på infosidene, litt større hjørneblomster og ny rekkefølge i programmet.

### Plan
- Spec: [spec-runde-tre-justeringer.md](../../.docs/implementation-artifacts/spec-runde-tre-justeringer.md). Den ble skrevet og godkjent i økta før, [892-…-runde-to-nytt-utseende.md](892-2026-12-08-10-21-41-runde-to-nytt-utseende.md).
- bmad-build: egen gren `feature/runde-tre-bygg`. En byggeagent jobbet bare ut fra specen. Deretter fulgte kontroll av diffen mot oppgavene, tre uavhengige gjennomganger (blind hunter, edge-case hunter, verification gap), sortering av funnene og retting.

### Resultat
- **Bygget** (2bbbe80, 6974a81, 50bd9d0, 39e9e53, 22f076a):
  - `tools/prepare_images.py` farger egne bilder 23 og 24 som eikerammen og lager `treknapp.png`, `treskilt.jpg`, `treskilt-kant.png` og fire hjørner. `blonde.png` er tilbake og byte-lik den gamle. `treplate.png` er fjernet.
  - Treknapp på nav-«Svar» og på hovedknappen nederst på forsiden. Treskilt som bunnfelt: full bredde på telefon, sentrert og maks 640px fra 48em.
  - Blonderamme på «Praktisk» og «Vår historie». Hjørnene er 40 % / 56 % (før 34 % / 50 %). «Hyttene er klare» står før «Fjelltur» på fredag. Bildebudsjettet er 450 KB.
  - DESIGN.md, EXPERIENCE.md, epics.md, egne-bilder.md og testplanen er oppdatert. MT-142 er bestått, og MT-143 er telefontesten Rikke skal gjøre.
- **Avvik KI gjorde fra prototypen, med begrunnelse i specens Implementation Notes:**
  - Bladendene er 18px i stedet for 26px. Med 26px brøt navet over to linjer på 320 og 360px, og heroen ble 592px høy.
  - Kornet er dempet hardere (0.105 i stedet for 0.13), fordi JPEG-komprimeringen gjorde pikslene lysere enn grensen.
  - KI prøvde hjørner på 42 % / 58 %, men forkastet det fordi blomsterbladene havnet over fristlinja.
- **Gjennomgang:** de tre gjennomgangene ga 17 funn. Fem ble rettet (ecb6b87):
  - en utdatert kommentar (62 → 44px);
  - README nevnte fortsatt `treplate`;
  - `border-radius` på treskiltet, som ikke klipper `border-image`;
  - et unntak for hover-fargen i DESIGN.md;
  - et steg for 200 % tekststørrelse i MT-143.

  To ble utsatt til `deferred-work.md` (ingen test av kontrasten på JPEG-kornet, NFR-7 ikke målt med 450 KB). Ti ble avvist med begrunnelse, blant annet at fokusringen allerede dekkes av den globale `:focus-visible`-regelen. Alt står i specens Review Triage Log (868940f).
- **Verifisert:** `uv run pytest` gir 2315 bestått og 4 hoppet over. ruff, ruff format og djlint er rene. Bildeskriptet ble kjørt to ganger, og `git status` var ren etterpå. Jeg har sett gjennom skjermbilder på 390px av forsiden (topp og bunn) og «Praktisk».
- Spec satt til `done` (c42b6f8). Issue «Bygg runde tre» er lukket.

### Åpne punkter
- **Rikke:** test runde tre på telefonen etter deploy (MT-143). Se særlig om bladendene på «Svar»-knappene ser fine ut med 18px, og om navet holder seg på én linje.
- Sett demoen tilbake (Mona står som svart fra forrige testrunde). Punktet står allerede i lista.
- Utsatt i deferred-work: en test av kremkontrasten på `treskilt.jpg` og en måling av NFR-7 med budsjettet på 450 KB.

## 2026-12-08 kl. 19:20 — Rikke

### Oppgave
«sett demoen tilbake. og er alt da klart for mobiltest?»

### Plan
- Sjekke at demoen allerede kjører runde tre, og la Rikke kjøre `seed_testdata` mot demodatabasen. Adressen er et passord, så hun kjørte kommandoene i sin egen terminal etter README.
- Sjekke resultatet på demoen etterpå.

### Resultat
- Demoen kjørte allerede runde tre (`site.css` med treknapp og treskilt), men Mona sto som svart.
- Første forsøk stoppet med «server closed the connection unexpectedly». Siden `seed_testdata` kjører i én transaksjon, ble ingenting lagret. Claude viste til README: bruk Neons direkte adresse uten `-pooler`, og sjekk vertsnavnet med `$env:DATABASE_URL.Split('@')[1]` før kjøring. Andre forsøk gikk gjennom.
- Sjekket på demoen: Mona får igjen «Svar på invitasjonen», med frist torsdag 7. januar 2027 kl. 23:59.
- Svarfristen ble **ikke** satt til 1. mars 2027. Rikke valgte å vente til tilbakestillingen rett før innlevering, siden demoen uansett skal settes tilbake da (punktet fra 2026-12-05 står åpent i `issues.md`). Fram til da stemmer ikke README helt, der det står 1. mars.
- Demoen er klar for mobiltesten MT-143.

### Åpne punkter
- Ingen nye. Mobiltesten (MT-143) og tilbakestillingen før innlevering med frist 1. mars 2027 står allerede i lista.
