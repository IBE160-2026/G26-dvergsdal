# Rikkes valg og oversikt over åpne punkter

## 2026-12-05 kl. 08:45 — Rikke

### Oppgave
Rikke ba om «en god og grundig oversikt over hva du trenger at jeg gjør og hvordan jeg skal gjøre det». Ut fra svarene hennes bygde Claude det hun hadde avgjort.

Rikkes svar, ordrett:

> 1. skriv forslag 2. ja 3. Det du mener er best 4. Det du mener er best 5. Slå dem av 6. Godta 7. Ja. Kan det gjøres nå eller bør det gjøres når vi er helt ferdig og fornøyde med nettsiden?

> 1. A, bare at jeg ønkser "Dersom kjøkkenet allerede har fått dem..."

> 7. Demo nå · punkt 2: Alt er bra

### Plan
- Claude gikk gjennom de 45 åpne punktene i `issues.md` og sorterte dem i: spørsmål, tekster å godkjenne, telefontester, skjermleser og kontrasttema, sjekker i Vercel, sjekk fra en fersk klone, ting som kan vente til 2027, og det Claude gjør selv.
- Svarene ble bygd som én `bmad-build`-story: [spec-rikkes-decisions-2026-12-05.md](../../.docs/implementation-artifacts/spec-rikkes-decisions-2026-12-05.md). Arbeidet ble gjort i en egen worktree på grenen `fix/rikkes-valg-2026-12-05`.
- Konfigvalgene (forhåndsvisninger av, DW-05 godtatt) fikk egne commits.

### Resultat
**KI-forslag og hva som skjedde med dem:**
- Samtykkedialogen: Claude foreslo tre ordlyder (A, B og C) og anbefalte A. Rikke valgte A, men **endret** begynnelsen til «Dersom kjøkkenet allerede har fått dem, …». Ny tekst: «Allergiopplysningene til <navn> slettes. Dersom kjøkkenet allerede har fått dem, ber vi kjøkkenet slette dem også.» (`6d2f72e`)
- Spørsmål 3 og 4 overlot Rikke til Claude:
  - Søk-knappen står ved siden av feltet fra 60em (`f0aa529`).
  - Stedslinja får 0.05em bokstavavstand under 22.5em, så toppfeltet slutter på 552 px ved 320 × 568. MT-11 består igjen (`872dd43`).
- DW-101: allergikategoriene skjules når «Ingen allergier eller matbehov» er krysset av (`fb9006f`). Arilds steg 5 ble 3 683 px høyt i stedet for 4 697 px (MT-134).
- Vercel deployer bare `main` (`"main": true, "**": false`), og README er oppdatert (`a85312b`). Claude sjekket først i Vercels dokumentasjon at en gren deployes når minst én regel sier ja, og at `*` ikke matcher grenenavn med skråstrek.
- Rikke godkjente alle forslagstekstene. EXPERIENCE.md er merket, og DW-109 er lukket med «Senger totalt» uendret (`813e4e0`).
- I oversikten **rettet Claude seg selv**. Den foreslo telefontester som Rikke allerede hadde kjørt 2026-11-30 (testplanen, «Telefontest på ekte iPhone»). Punktene er lukket nedenfor.
- I DESIGN.md hadde Claude skrevet at Rikke hadde godkjent luften i toppfeltet. Det sto ikke på lista hun godkjente, så påstanden ble fjernet før commit.

**Kvalitetssikring:**
- Blind Hunter fant 12 punkter. 8 ble rettet (`b718e33`): feil MT-nummer, manglende test for søkeknappen, ufullstendige rader i testplanen, et notat på feil sted i DESIGN.md, en løs regex og manglende statuser i utsatt arbeid. 3 ble avvist med begrunnelse i spec-fila: `aria-expanded`, et eget token for 0.05em og den gamle mockupen. Det siste punktet, at sesjonsloggen og issues.md manglet, er løst med denne loggen.
- Feil funnet underveis: Claudes første CSS-regel brøt `test_jump_links_stack…`, fordi prosjektet har én blokk per brytepunkt. En dato i malkommentaren brøt `test_no_name_or_date…`. Begge ble rettet.
- Sjekker: `uv run pytest` ga 2252 bestått og 4 hoppet over. `ruff check`, `ruff format --check` og `djlint --check` er grønne. Playwright 1.65.2 mot Edge 158 kjørte MT-11, MT-134 og MT-135.

**Lukket i issues.md:** samtykkeordlyden, DW-101, DW-102, MT-11, forhåndsvisningene, DW-05, DW-109 og [forslag]-lesingen (punktene fra 2026-11-26 og 2026-11-27). I tillegg punktene som telefontesten 2026-11-30 allerede dekket: forsida på iPhone, MT-117, «Kopiert» med VoiceOver, admin på telefonen og Messenger-testen (som feilet og er ført som DW-64). Punktet om `serialized_rollback` fra 2026-11-16 ble også lukket, siden det var løst 2026-12-04.

### Åpne punkter
- **Demo til sensor (Rikke ba om den nå):** eget Neon- og Vercel-prosjekt med oppdiktede data og demo-adressen i README. Står allerede i issues.md (2026-11-30). Claude veileder Rikke steg for steg.
- **Rikke:** hør allergisteget med NVDA. Kryss av «Ingen allergier eller matbehov» og hør at det er forståelig at kategoriene forsvinner (MT-134 er kjørt uten skjermleser).
- Etter at PR-en er slått sammen: sjekk i Vercel at en ny gren ikke lager en forhåndsvisning.
