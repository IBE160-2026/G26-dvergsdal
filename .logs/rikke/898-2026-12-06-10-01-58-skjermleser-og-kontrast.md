# Skjermleser og kontrast

## 2026-12-06 kl. 10:02 — Rikke

### Oppgave
Punkt 2 på Rikkes liste ([mt-1-fra-ny-klone](899-2026-12-06-09-45-45-mt-1-fra-ny-klone.md)): høre allergisteget og de tre admin-dialogene med en ekte skjermleser, og se programikonene med et ekte kontrasttema. Playwright har kjørt de samme stegene, men kan ikke høre hva som blir lest opp.

Prompter: «klar for punkt to. hva skal jeg gjøre?», «er dette for å teste nettsiden eller teste at nettsiden fungerer med prating?» og «alt funker».

### Plan
- Claude skrev en trinnvis oppskrift: installere NVDA, (a) MT-134 på Arilds lenke, (b) MT-131 som testpar, (c) MT-130 med Natthimmel. Alt kjøres i demoen, slik at den ekte databasen ikke blir rørt.
- Claude forklarte forskjellen på å teste funksjonen (gjort med Playwright) og å høre opplesningen (bare et menneske kan gjøre det).
- Føre resultatene inn i testplanen og lukke punktene.

### Resultat
- Rikke: alle tre bestått. I (a) forsto hun at kategoriene forsvant. I (b) sa NVDA «varseldialog», leste spørsmålet og leste resultatmeldingen. I (c) sto ikonene i hvite sirkler.
- KI rettet seg selv: i oppsummeringen fra forrige økt sto Monas lenke for MT-134. Claude sjekket testplanen, som bruker Arilds lenke med fire personer, og ga den lenken i stedet.
- `docs/manual-test-plan.md`: MT-130 fikk dato og resultat. MT-131 og MT-134 fikk hver en ny rad for Rikkes NVDA-test (commit 13a1ba0).
- `issues.md`: lukket MT-130 (2026-12-04), admin-dialogene med skjermleser (2026-12-04) og allergisteget med NVDA (2026-12-05).

### Åpne punkter
- Ingen nye. Punkt 3 (forhåndsvisning i Messenger og SMS) og punkt 4 (logger etter innlogging) står allerede i `issues.md`.
