# Konvolutten som lenkeforhåndsvisning

## 2026-12-13 kl. 22:26 — Rikke

### Oppgave
Del C av konvoluttspecen: når en gjestelenke sendes, skal forhåndsvisningen (`og:image`) vise den grønne konvolutten i stedet for akvarellen. Første prompt, ordrett: «er alt klart til å bygge at kovlolutten er bildet når man sender invitasjonen?» Claude svarte at bare valget av bakgrunn manglet. Rikke svarte ordrett: «skal bare være kovloutten. Den skal fylle hele uten bakgrunn».

### Plan
- `bmad-build`, rute oneshot, spec: [spec-konvolutt-forhandsvisning.md](../../.docs/implementation-artifacts/spec-konvolutt-forhandsvisning.md).
- Tegne bildet av den samme konvolutten som ligger på forsida (`envelope.html`) med et Playwright-skript, slik `tools/paper_edge.py` gjør, og vise Rikke resultatet før byggingen.
- Egen worktree (`AI'll handle it-forhandsvisning`, gren `feat/konvolutt-forhandsvisning`).

### Resultat
- **KI viste bildet før byggingen og spurte om én ting.** Claude så at seglet har R&V, mens MT-10 sa «ingen initialer». Valgene var A (behold seglet) og B (konvolutt uten segl). Rikke, ordrett: «A. ser bra ut. Er bygging neste?»
- **Nytt skript `tools/link_preview.py`.** Det leser filteret og tegningene fra `envelope.html` og klipper seglet fra egne bilder 17 i større størrelse. Så lager det `static/img/forhandsvisning.jpg` på 1000 × 525, med konvolutten helt ut til kantene. `prepare_images.py` lager ikke lenger bildet, ellers ville en ny kjøring satt akvarellen tilbake. Skriptet gir samme fil hver gang (sjekket med md5).
- `og:image:alt` er nå «En mørkegrønn konvolutt, lukket med et segl i bronse.»
- **Testene fant en konflikt, og Claude avgjorde den fordi Rikke var borte.** 21 tester feilet fordi den nye bildeteksten nevner «segl» og «konvolutt» på alle sider. Siden for ugyldige lenker (G1) og feilsidene skal ikke vise seglet (FR-5). Samtidig skal forhåndsvisningen være lik for alle adresser (FR-4), så en gjettet lenke ikke kan skilles fra en ekte. Claude beholdt én forhåndsvisning for alle adresser og leser FR-5 som det siden selv viser. Testene hopper bare over `og:image:alt`. Valget er skrevet inn i EXPERIENCE.md (G1), AD-15 og spec-en.
- **Kodegjennomgang** (Blind Hunter, én underagent): 12 funn. 11 er rettet: seglet ligger nå på hele piksler, sitatet er ordrett, testene unntar mindre enn før, og MT-8, MT-10 og MT-157 er oppdatert. Ett funn er utsatt: det finnes ingen test av skriptets lesing av `envelope.html` (deferred-work.md). Funnene står i spec-ens triagelogg.
- Dokumenter: DESIGN.md, ARCHITECTURE-SPINE (AD-15), EXPERIENCE.md (G1), `static/img/README.md`, README (tools), testplanen (ny MT-157) og deferred-work.md (del C «built»).
- Commits `4cb4ef6`, `f64ac6f`, `1737f1c`, `b9f251c`, `3cc50c5`, `d435e98`, `de7d459`, `9d871fa` og `bbe2fec`. Full pytest: 2429 bestått, 4 hoppet over. ruff og djlint er grønne.

### Åpne punkter
- **Rikke:** MT-157 etter deploy: send en gjestelenke fra demoen til deg selv i SMS og Messenger, og se at konvolutten vises.
- **Rikke:** godta eller endre Claudes valg om at siden for ugyldige lenker (G1) får samme forhåndsvisning med seglet som alle andre adresser. Alternativet er en konvolutt uten segl i alle forhåndsvisninger.
