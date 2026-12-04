# DW-37 og DW-32: plassholdervern for alle gjestesidene og første medlem som svarer

## 2026-12-04 kl. 16:10 — Rikke

### Oppgave
Fra koordinatorens restpunkter: «2. DW-37 (den delen som ikke krever innhold): utvide plassholdervernet til alle gjestesidene … Hvis den sier at «[stilling]» skal tillates frem til Rikke leverer teksten, følg det. … 3. DW-32: en test som beviser at det er første medlem som svarer.» Den andre av tre PR-er (innlogging i [906](906-2026-12-04-15-49-41-dw-107-innlogging-uten-database.md), husstandsskjemaet i [904](904-2026-12-04-16-30-00-dw-33-like-navn-i-husstand.md)). Begge er bare tester, så de går i samme PR.

### Plan
- Spec: [spec-7-4-placeholder-guard-and-4-4-first-member.md](../../.docs/implementation-artifacts/spec-7-4-placeholder-guard-and-4-4-first-member.md), godkjent av Claude på Rikkes fullmakt.
- Egen worktree (`test/fix-restpunkter-2`), bmad-build (lett løype), tre reviewere.

### Resultat
- **DW-37:** `tests/test_guest_page_placeholders.py` åpner hver gjesteside for hver gjest, før og etter fristen, og leser kildeteksten til alle gjestemalene. Bare Vår historie («[stilling]», som Rikke bestemte 23. november), Program og Praktisk informasjon kan ha plassholdere, og bare nøyaktig de godkjente. De er nå listet i PRD-endringsloggen. Fylles et faktum inn, feiler testen til unntaket fjernes. Innholdet selv (DW-39) er ikke rørt.
- **DW-32:** to tester i `tests/test_admin_rsvp.py` viser at brudeparets nye utkast har første medlem som svarer og husstandens revisjon, at et utkast som finnes beholdes, og at et utkast fra et lagret svar også har første medlem.
- Ingen produktkode er endret (bare en malkommentar i `our_story.html`).
- Sjekker: hele pytest, ruff, djlint og makemigrations grønne. Ingen migrering.
- **Styring av KI:** KIs første vern besøkte bare sidene en GET uten informasjonskapsel kan nå, og hoppet over omdirigeringer uten å telle dem. Edge Case Hunter og Verification Gap viste at utkastforslaget, feilsammendraget og feilsidene da aldri ble sjekket, og at «[?]» slapp gjennom selv om PRD-en forbyr `[? ...]`. KI la til en sjekk av malenes kildetekst og krevde at hver sti vises minst én gang. Forslag om å fange HTML-kodede klammer og `TODO` ble avvist som urealistiske i maler.

### Åpne punkter
- Ingen nye. DW-39 (programmet mot dagssammendragene) venter fortsatt på Rikkes innhold.
