# README og rydding etter epic 8

## 2026-11-30 kl. 11:15 — Rikke

### Oppgave

> «gjør det du kan og skal gjøre, og gi en en tydleig oversikt over hva jeg skal gjøre»

Alle epicene var merget til `main`. Rikke ville at Claude skulle ta det som kunne gjøres uten henne, og gi en tydelig liste over det bare hun kan gjøre.

### Plan

- Gå gjennom de åpne punktene i `issues.md` og triagen i `deferred-work.md`, og dele dem i tre: små dokumentasjons- og repo-oppgaver nå, de større P1-rettingene før brukertesten, og det som krever Rikke.
- README: oppdatere statusavsnittet, setningen om Synne og mappestrukturen (DW-80 under Story 1.1, DW-59 under Story 7.2).
- Kjøre README-oppskriften i en helt ren klone fra GitHub, slik sensor vil gjøre.
- Føre inn i arkitekturen at svarskjemaet kobles inn i admin gjennom `config/`. Codex innførte det i Story 4.4 uten å oppdatere arkitekturen.
- Slette lokale grener som er merget, og fjerne worktreet `AI'll handle it QA 4.4-4.5`.

### Resultat

- **README:**
  - Statusavsnittet sa fortsatt at betalinger og epic 4–8 «kommer». Nå sier det at alle åtte epicene er bygd og hva som gjenstår.
  - Setningen om at testdataene venter på Story 7.2, er erstattet med at tilbaketrekkingen ligger i seed-en. Det er kontrollert i `seed.toml` og `test_seed_testdata.py`.
  - Mappestrukturen nevner nå `config/admin_rsvp.py`, `config/admin_household.py`, `wedding/rsvp/views/`, `guests/privacy.py`, `guests/status_views.py`, de nye modulene i `dashboard` og skriptene i `static/js/`. Testlista er gjort generell i stedet for å liste filer per story.
- **Arkitektur:** `ARCHITECTURE-SPINE.md` har fått en «Changed»-merknad for Story 4.4 og 6.3. Den forklarer at adapterne ligger i `config/` fordi `dashboard` ikke får importere `wedding/rsvp/`. Merknaden sier også at den ble skrevet i etterkant, etter reviewen av Codex-arbeidet.
- **Ren klone:** `git clone` fra GitHub (main `8cd9bc5`) til en tom mappe, deretter nøyaktig kommandoene i README: `uv sync`, `migrate` og `seed_testdata` gikk uten feil. `pytest` ga 1949 bestått. `ruff check`, `ruff format --check` og `djlint --check .` var grønne. Ingen steg manglet.
- **Rydding:** 28 lokale grener som var merget til `main`, er slettet med `git branch -d`. Grenene på GitHub står igjen, fordi PR-kommentarer lenker til dem. Det rene worktreet `AI'll handle it QA 4.4-4.5` er fjernet med `git worktree remove`, og det gamle worktreet `aill-svar` er ryddet bort med `git worktree prune`.
- Dette lukker README-delen av DW-80 og DW-59. Kontrollen fra en ren installasjon i DW-80 er gjort.

### Åpne punkter

- Kortere tekst under «Svarskjemaet» i README. Avsnittet er ett langt avsnitt og kan deles. Det hører til P2 under Story 1.1.
- P1-rettingene før lokal brukertest (personvern og tilgang først, deretter svar og betaling) er ikke startet. Se triagen i `deferred-work.md`. De står allerede i `issues.md` fra 29.11.
