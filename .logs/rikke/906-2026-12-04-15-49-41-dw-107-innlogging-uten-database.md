# DW-107: innloggingen sier fra når databasen ikke svarer

## 2026-12-04 kl. 15:49 — Rikke

### Oppgave
Koordinatoren ga oppdraget: «små restpunkter Claude kan gjøre alene … 1. DW-107: ærlig melding og 503 når grensen for innloggingsforsøk stenger på grunn av en databasefeil, i stedet for «for mange forsøk» (se PR #101 og spec-6-6).» Restpunktene ble delt i tre PR-er etter område: innlogging (denne), tester for gjestesidene og svarskjemaet (DW-37, DW-32), og husstandsskjemaet (DW-33, DW-76). Grunnen er at hver PR da rører ett område og kan leses for seg.

### Plan
- Spec: [spec-6-6-login-says-when-the-database-is-down.md](../../.docs/implementation-artifacts/spec-6-6-login-says-when-the-database-is-down.md), godkjent av Claude på Rikkes fullmakt.
- Egen worktree (`fix/fix-restpunkter`), bmad-build (lett løype), tre reviewere (Blind Hunter, Edge Case Hunter, Verification Gap).

### Resultat
- `wedding/services/rate_limits.py`: ny `reserve_attempt_or_raise` som kaster `LimiterUnavailable` ved databasefeil. `reserve_attempt` (som lenkegrensen bruker) avviser fortsatt stille, som før.
- `dashboard/login_limits.py`: innloggingen viser «Innloggingen virker ikke akkurat nå. Prøv igjen om litt.» med 503 og `Retry-After: 60`, og loggen får `refused … reason=unavailable`. Kø om låsen (låsetimeout, deadlock, serialiseringsfeil, SQLite opptatt), fullt lager og tapt skriving gir fortsatt 429 «For mange innloggingsforsøk».
- Malen er uendret (teksten går gjennom den samme varsellista).
- README (Admin) og arkitekturens «Throttling details» er oppdatert. DW-107 er ferdig i deferred-work.md. Nytt utsatt punkt: DW-110 (en database som svarer på lesing, men ikke skriving, gir fortsatt 429).
- Commits: `3fd1237` spec, `d8bead9` kode og tester, `a730d2f` rettelser etter gjennomgang, `397c2f5` dokumenter.
- Sjekker: hele pytest, ruff, ruff format, djlint og makemigrations grønne. Ingen migrasjon.
- **Styring av KI:** KIs første versjon regnet bare PostgreSQLs låsetimeout som «mange samtidige forsøk». Blind Hunter og Edge Case Hunter viste at en deadlock (når cache-oppryddingen krysser grensene), en serialiseringsfeil og SQLites «database is locked» er samme slags kø, og at de ville gitt «virker ikke» feilaktig. KI samlet dem i én liste. Blind Hunter påpekte også at loggfunksjonen styrte programflyten via en returverdi; det ble et eget predikat. Forslaget om å endre navnet `UNAVAILABLE_RETRY_SECONDS` ble avvist (navnet er eldre og brukes i tjue tester).

### Åpne punkter
- DW-110: en database som svarer på lesing, men ikke skriving (Neon over kvoten), gir fortsatt «For mange innloggingsforsøk». Krever en egen skrivevei i grensen; utsatt.
