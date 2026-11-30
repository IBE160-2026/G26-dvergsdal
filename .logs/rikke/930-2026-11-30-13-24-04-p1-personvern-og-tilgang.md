# P1-rettinger: personvern og tilgang

## 2026-11-30 kl. 13:24 — Rikke

### Oppgave

> «ja»

Svaret gjaldt spørsmålet «Skal jeg starte med P1-rettingene?». Det er rundt 19 punkter som Codex-reviewen 29.11. merket «før lokal brukertest». Gruppe A (personvern og tilgang) kommer først.

### Plan

- Kjøre `bmad-build` for hvert punkt. Arbeidsflyten krever at uavhengige mål deles opp, så hvert punkt får egen spec, egen review og egen PR. Punktene står allerede i `deferred-work.md` og er ikke lagt inn på nytt.
- Rekkefølge i gruppe A: 7.2 (bekreftelse før samtykket trekkes) først, fordi første trykk slettet helseopplysninger. Deretter 7.3, 7.1, 6.1, 6.3, 6.6 (logg), 6.6 (grense) og 6.5.
- Under Rikkes fullmakt godkjenner Claude selv ved checkpointene og avgjør spørsmål om spec og ordlyd (se minnet «Goal-kjøring: avgjør selv»).

### Resultat

**7.2: bekreftelse før samtykket trekkes** ([spec](../../.docs/implementation-artifacts/spec-7-2-confirm-withdrawal-dialog.md))

- Spec `169b846`. Implementering og review i `8e1ed85`. Lenke fra det opprinnelige funnet i `3d30742`.
- Hvordan det virker nå:
  - Første trykk viser «Trekke samtykket for <navn>?» med «Avbryt» og «Slett allergiopplysningene». Bare det siste sletter.
  - Uten JavaScript fungerer det som en vanlig side. Med JavaScript blir den en modal dialog med fokus på «Avbryt».
  - «Avbryt» går tilbake dit gjesten startet, enten Personvern eller kvitteringen.
- **KI-styring:** Specen var skrevet av Claude. I/O-matrisen der sa at en gjest som allerede var trukket, skulle gi 403. Tre uavhengige reviewere (Blind Hunter, Edge Case Hunter og Verification Gap) fant at det gir en «ingen tilgang»-side i helt vanlig bruk: en annen fane, eller et annet husstandsmedlem som trakk samtykket først.
  - Claude endret beslutningen under Rikkes fullmakt: egen husstand får meldingen «Samtykket er ikke lenger aktivt.».
  - Første implementasjon ble lagt til side, specen ble oppdatert (`5c1547c`), og koden ble bygd på nytt.
- **Funn i KI-koden som ble rettet:**
  - Under nettlesertesten flyttet nettleseren fokus bak dialogen.
  - «Avbryt» bare rullet siden i stedet for å laste den på nytt.
  - I runde 2 fant reviewen at Escape i Chromium kan lukke dialogen uten at siden lastes på nytt, slik at spørsmålet forsvinner. Rettet med en `close`-lytter.
  - Det manglet tester for de skjulte feltene og for stilarket, som har fått nytt navn (`guest-dialog.css`).
- **Review:** 28 funn i to runder. Ett ble en spec-loop, tre ble rettet direkte, og to er utsatt i `deferred-work.md`: ordlyden om kjøkkenet og enhetstester av MT-125. De øvrige ble avvist med begrunnelse i specens triagelogg.
- **Verifisering:**
  - Før review-rettelsene: hele testpakken 1968 bestått, og Ruff og djLint grønne.
  - Etter rettelsene: de berørte testfilene besto. Den siste kjøringen av hele pakken ble stoppet av Claude Code fordi maskinen nesten var tom for minne, så CI på PR-en er den fulle kontrollen.
  - MT-125 er kjørt med Playwright i Edge med og uten JavaScript. Escape-rettelsen er ikke kjørt på nytt i nettleser.


**7.3: ingen stille tap fra svarskjemaet** ([spec](../../.docs/implementation-artifacts/spec-7-3-no-silent-loss-from-the-form.md))

- Spec `a98f71c`, implementering og review `e9989ab`.
- Hva som er endret:
  - «Personvern» i bunnfeltet lagrer steget og fører tilbake til det.
  - En autolagring som venter, sendes når siden skjules.
  - Allergisteget sier når svarene tas vare på.
- **KI-styring:** Claude valgte å ikke autolagre helseopplysninger, selv om det ville løst problemet raskest. Allergisteget sier i stedet når svarene lagres. Beslutningen står i specen og i EXPERIENCE.md.
  - Underveis brøt subagentens `:active`-regel en designtest. Den ble fjernet, og testen ble stående.
  - Reviewen fant 14 punkter. Tre ble rettet: en docstring som motsa seg selv, et notat i EXPERIENCE.md, og en test som beviser at sending virker etter en tur innom Personvern.
  - Ett mulig kappløp er utsatt: beacon og en autolagring som allerede er sendt. Ett funn var falskt: `_settled` fjerner allerede svar som ikke gjelder.
- Verifisering: berørte testfiler (310) og lint er grønne, og MT-126 er kjørt i Edge med og uten JS. Hele testpakken kjøres i CI.


**Feil i prosessen: to økter i samme mappe** (oppdaget 13:50)

- **Hva skjedde:** Klokken 13:43 byttet en annen Claude-økt (hosting, `ai-ll-handle-it-72`) den felles arbeidsmappen til `docs/hosting-beslutninger-og-demo`, mens denne økten jobbet med 7.3. De tre 7.3-commitene havnet på den grenen, og PR #66 merget derfor bare spec-commiten.
- **Hvordan det ble oppdaget:** Testfila manglet 7.3-testene under arbeidet med neste punkt. `git reflog` viste byttet.
- **Hvordan det ble rettet:**
  - Commitene er plukket over på `fix/7-3-retting` fra `main` (`1b03528`, `c94bcb6`, `c0f27e1`), og lenken i 7.3-specen peker nå på riktig hash.
  - Den andre økten har fått beskjed om ikke å merge de tre commitene fra sin gren.
  - Begge øktene jobber nå i hver sin git-worktree: denne i `AI'll handle it P1`, hosting i `hosting-wt`.
- **Læring:** Når to KI-økter kjører samtidig, må hver ha sin egen worktree. Sjekk at PR-en faktisk inneholder implementasjonen før merge, med `gh pr view --json commits`.


**7.1: personvernsiden forklarer kladden** ([spec](../../.docs/implementation-artifacts/spec-7-1-privacy-page-explains-the-draft.md), oneshot)

- Commit `8e072ee`. «Kladd»-avsnittet sier nå:
  - at kladden bare ligger i nettleseren
  - at den kan inneholde allergier uten samtykke, også for andre i husstanden
  - at andre i samme nettleser kan se den
  - når den slettes
  - hva den andre informasjonskapselen er
- **Funn i KI-teksten:** Claude skrev først «senest etter 90 dager». Blind Hunter viste at informasjonskapselen signeres på nytt ved hver lagring, så de 90 dagene regnes fra siste lagring. Påstanden ville gitt gjestene feil informasjon. Den er rettet, og en test låser formuleringen til `MAX_AGE`. Delte nettlesere og `rsvp_visit` manglet også.
- Underveis ble 7.1-arbeidet flyttet til egen worktree. Testfila måtte oppdateres til `main` etter 7.3-rettingen, ellers ville 7.3-testene blitt slettet.


**6.1: hjelperens svarvisning følger gjeldende samtykke** ([spec](../../.docs/implementation-artifacts/spec-6-1-helper-summary-follows-consent.md), oneshot)

- Samtykkefilteret ligger nå i én felles funksjon, `wedding.selectors.consented_sent_answer`, som både husstandssiden og hjelperens svarvisning bruker.
- **Kvalitetssikring:** Den nye testen ble mutasjonssjekket. Den feilet med den gamle koden og besto med rettelsen.
  - Blind Hunter fant at testen likevel kunne bestå av feil grunn, fordi den ikke sjekket at allergien vises før tilbaketrekkingen. Det er rettet.
  - Under mutasjonssjekken tilbakestilte `git checkout` den ukommitterte rettelsen ved et uhell. Den ble hentet fra en sikkerhetskopi tatt rett før, og testene ble kjørt på nytt.

### Åpne punkter

- Rikke: se ordlyden i dialogen. «Kjøkkenet får ikke vite om dem» stemmer ikke med personvernsiden når kjøkkenet allerede har fått listen (deferred-work.md, knyttet til DW-82).
- Rikke: kjør MT-125 på telefonen med VoiceOver, og se at Escape og «Avbryt» lukker dialogen.
- `.gitignore` har to ukommitterte linjer (`.vercel`, `.env*`) som ikke kommer fra Claude. Rikke bør sjekke dem, fordi `.env*` også treffer `.env.example`.
- Resten av gruppe A (6.3, 6.6 ×2 og 6.5) og hele gruppe B gjenstår.
