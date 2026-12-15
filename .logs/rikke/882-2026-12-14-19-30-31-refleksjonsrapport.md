# Refleksjonsrapport

## 2026-12-14 kl. 19:30 — Rikke

### Oppgave

Rikke ønsket å skrive refleksjonsrapporten i Markdown etter den vedlagte malen. Hun presiserte at rapporten skulle representere henne, beskrive at hun gjennomførte prosjektet individuelt og bygge på hennes egne refleksjoner.

Viktig prompt, ordrett:

> «Rapporten skal levers i MD. Det er også viktig at denne reperseneter meg og hvordan jeg har arbeidet. Den skal ha mine refleksjoner. HVordan annbefaler du at vi jobber oss gjennom den?»

### Plan

- Lese malen og hente prosjektfakta fra README, BMAD-dokumentene, sesjonsloggene og testplanen.
- Intervjue Rikke i små deler om arbeid alene, læring, KI-forslag, etikk og egne anbefalinger.
- Skrive et Markdown-utkast i førsteperson, bygge på svarene hennes og lenke til dokumenterte eksempler.
- Gjennomgå lenker og fjerne uutfylte felt.

### Resultat

- Opprettet [refleksjonsrapporten](../../docs/refleksjonsrapport.md), ca. 3 100 ord. Den følger malen, er skrevet som Rikkes individuelle rapport og inneholder studentnummer og e-post etter hennes opplysning.
- Rapporten bruker konkrete eksempler fra prosjektet, blant annet fjerning av en unødvendig KI-funksjon, gjennomgang av Codex-arbeid, iPhone-feilen, papirarkenes utseende og ytelse, og personvernvalg.
- Alle 21 lokale Markdown-lenker i rapporten peker til eksisterende filer; ingen uutfylte arbeidsfelt står igjen.
- La til et eksempel på styring av KI i [oversikten over sesjonslogger](README.md).
- Commits: `2d0521b` (rapport), `4c39838` (eksempel på KI-styring).

### Åpne punkter

- Rikke leser rapporten og justerer eventuelle formuleringer som ikke kjennes ut som hennes egen stemme før innlevering. Punktet står også i [issues.md](issues.md).

## 2026-12-15 kl. 14:35 — Rikke

### Oppgave

Rikke ba om at den reviderte filen `C:\Users\valde\Downloads\Refleksjonsrapport (1).md` skulle erstatte prosjektets tidligere refleksjonsrapport. Viktige prompts, ordrett: «er denne bedre?» og «last opp denne istede».

### Plan

- Sammenligne den reviderte rapporten med prosjektversjonen og vurdere den opp mot refleksjonsmålet.
- Erstatte `docs/refleksjonsrapport.md` med Rikkes fil.
- Kontrollere at kopien er identisk, og følge prosjektets Git- og sesjonsloggrutine.

### Resultat

- Erstattet `docs/refleksjonsrapport.md` med den reviderte versjonen fra Nedlastinger; SHA-256-kontroll bekreftet at filene er identiske.
- `git diff --check` ga ingen funn. Ingen tester ble kjørt lokalt; GitHub Actions-sjekkene på PR #177 bestod, inkludert begge PostgreSQL-jobbene.
- Rapportendringen ble committet som `1740db4` (`Oppdater refleksjonsrapport med Rikkes versjon`) og slått sammen via PR #177 (`131bbf8`).

### Åpne punkter

Ingen.
