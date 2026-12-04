# Docs-opprydding: åpne punkter

## 2026-12-04 kl. 08:20 — Rikke

### Oppgave
Del av runden der Rikke sa «Gjør det du kan gjøre, så gjør vi det som trenger meg» (2026-12-04). Oppdraget fra orkestratoren: «få `.logs/rikke/issues.md` og `.docs/implementation-artifacts/deferred-work.md` til å stemme med virkeligheten etter PR #63–#96 … Kryss bare av når du har bevis. Ellers lar du punktet stå, eventuelt med en presisering.» Ren dokumentopprydding, så `bmad-build` og de tre reviewerne ble ikke brukt; i stedet egenkontroll mot koden.

### Plan
- Egen worktree og gren `docs/docs-opprydding-apne-punkter` fra `origin/main` (`a8ac6c6`).
- Gå gjennom alle åpne punkter i issues.md og hver «Routed for …»-oppføring i deferred-work.md uten lukket status, og sjekke dem mot kode, tester, specer, logger og PR-ene (`gh pr view`).

### Resultat
- **issues.md** (`374dbfd`): åtte punkter krysset av med dato og bevis:
  - «Personvern og sikkerhet før lokal brukertest»: #65, #66–#67, #68, #78, #80, #81–#83.
  - «Svar og betaling før lokal brukertest»: #86, #89–#90, #91, #92, #93.
  - «Del det lange avsnittet under «Svarskjemaet»»: PR #94, `07b5f30`.
  - «Claude, story 4.5: hver gjest betaler selv»: PR #90, DW-43.
  - «story 1.3: `transaction=True` / `serialized_rollback`»: de to testene som trenger det, har det; den tredje trenger ikke Settings-raden.
  - «`APP_ENV=production` på serveren»: satt i Vercel 2026-11-30 (logg 929, README).
  - MT-10 (1.4c) og MT-1 (1.4b) fikk en presisering og står åpne.
- **deferred-work.md** (`1ce527b`):
  - DW-57 lukket: `_changed_text` finnes ikke lenger, brudeparet får den navngitte konfliktmeldingen siden story 4.2 (`ca25a28`), testet i `tests/test_rsvp_conflict.py`.
  - DW-32 fikk status «still open, partly covered»: grenene kjøres i `tests/test_admin_rsvp.py`, men ingen test sjekker at svareren er første medlem.
  - Triageraden «P1 privacy and security» er markert ferdig, med PR-er og specer.
- Sjekket og latt stå (åpne på ekte):
  - DW-27 (ikonsirkel i kontrasttema), DW-28 (`og:title` er fortsatt «Invitasjon»), DW-29 (px-brytepunktene), DW-77 (dobbel kolon) og DW-81 i pretest-polish.
  - DW-33 (like navn), DW-76 (`frame()`-overstyringen finnes fortsatt) og DW-82 (allergiliste til Hardingasete).
  - DW-05/06/07/24 (ingen `SECURE_PROXY_SSL_HEADER`, `CSRF_TRUSTED_ORIGINS` eller `SESSION_COOKIE_SECURE` i `config/`) og DW-08.
  - DW-11/12/37/39/88 (oppfølgingen i 7.4 er ikke huket av), og enhets- og brukertestpunktene.
- KI-styring: KI lot være å lukke DW-32, selv om testene kjører begge grenene, fordi oppføringen ber om en påstand som ingen test har. Ført i README-lista.

### Åpne punkter
Ingen nye. De gjenstående står allerede i issues.md og deferred-work.md.
