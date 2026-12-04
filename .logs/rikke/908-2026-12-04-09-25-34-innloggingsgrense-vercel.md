# Innloggingsgrense på Vercel

## 2026-12-04 kl. 09:25 — Rikke

### Oppgave
Punktet «rate-limit identity» i hostingstoryen og grensen fra story 6.6. Orkestratoren skrev: «På den ekte siden (Vercel) ga én innlogging med feil passord 429 allerede på første forsøk. Mistanken er at grensen bruker `REMOTE_ADDR`, som bak Vercel ikke er den besøkendes adresse, slik at alle teller som én, og brudeparet kan bli stengt ute.» Oppdraget var å undersøke først, uten nye innlogginger mot produksjon og uten å endre noe i Vercel, og bare rette adressen hvis mistanken stemte.

### Plan
- Les koden (`dashboard/login_limits.py`, `wedding/services/rate_limits.py`, `config/middleware.py`) og Vercels kjøretidslogg (bare lesing, Vercel MCP).
- Sjekk Vercels dokumentasjon og kildekoden til Python-runtimen for hvor `REMOTE_ADDR` kommer fra.
- Gjør så rettelsen bevisene peker på, med `bmad-build` (lett løype), tre reviewere og triagelogg: [spec-hosting-rate-limit-identity.md](../../.docs/implementation-artifacts/spec-hosting-rate-limit-identity.md).

### Resultat
**Årsak, fra loggen:** Den avviste forespørselen (`POST /admin/logg-inn/`, 02:10:09 UTC) logget først `Rate limit lock was not granted in time; attempt refused` og så `Admin login refused: … retry_after=60`. `retry_after=60` betyr at grensen stengte fordi databasekallet feilet, ikke fordi noen hadde prøvd for mange ganger (da ville tallet vært opptil 900). Hele forespørselen tok 0,45 sekunder, mot en låsetid på 5 sekunder, så meldingen var feil. Koden kalte enhver `OperationalError` en låsetimeout, og den egentlige databasefeilen (trolig tilkoblingen til Neon) ble aldri logget. GET av innloggingssiden bruker ikke databasen, så POST-en var instansens første databasekall.

**Mistanken stemte ikke.** Vercels Python-runtime (`vc_init.py`) setter `REMOTE_ADDR` fra `x-forwarded-for`, og den overskriver Vercel med klientens IP. `127.0.0.1` i loggen er runtimens interne socket. Adressen ble derfor ikke endret. Appen leser fortsatt bare `REMOTE_ADDR`, og beslutningen står i arkitekturen (Throttling details).

**Lagrede tellere:** ingen. Forespørselen ble avvist før noe ble skrevet, så det er ingenting å nullstille. Kommandoen for å åpne en stengt innlogging før tiden står likevel i README («Admin»).

**Endring (PR, se under):**
- `wedding/services/rate_limits.py`: bare en ekte låsetimeout (SQLSTATE `55P03`) logges som lås. Alle andre databasefeil (`DatabaseError`, også en manglende tabell, som før ga 500) stenges på samme måte og logges som `Rate limit database error (<klasse>, sqlstate=…): <hele meldingen på én linje>`, med egen loggkvote per utfall.
- `tests/test_admin_login_limits.py`: sju nye tester med ekte psycopg-feil, og adressetesten endrer nå også `X-Real-IP`. De to første testene feiler mot gammel kode.
- Dokumenter: AD Throttling details (adressekilde, forutsetningene WSGI og ingen proxy foran Vercel, den aksepterte risikoen for å stenge ute per brukernavn), hostingstoryen, README, DW-107 (ærlig tekst/503 ved databasefeil) og DW-108 (varsel ved tom adresse).
- Commits: spec `277b3ad`, kode `32d6932`, dokumenter `638e6bb`, rettelser etter gjennomgang `957a54f`, triage `b7c5332`.

**KI-styring:**
- KI fant at mistanken i oppdraget var feil og bygde ikke den foreslåtte header-lesingen. Loggen og Vercels kildekode viste en annen årsak.
- Reviewerne avviste deler av KIs første rettelse:
  - Blind Hunter og Edge Case Hunter viste at loggen bare tok med første linje, mens libpq skriver årsaken (`FATAL: …`) på en senere linje. KIs egen test bekreftet dermed at årsaken forsvant.
  - De viste også at bare `OperationalError` ble fanget. En manglende tabell ga da 500, også etter en vellykket innlogging.
  - KI rettet begge.

### Åpne punkter
- **Rikke:** etter at PR-en er deployet, logg inn én gang med riktig passord på den ekte siden. Blir du avvist, åpne Vercel → Logs og se etter linjen `Rate limit database error (…)`, som nå sier hva som feiler (for eksempel tilkoblingen til Neon). Send den til Claude. Sjekk også at `uv run manage.py createcachetable` er kjørt mot Neon (README, «Publisere på Vercel og Neon»).
- Ærlig melding og 503 når grensen ikke når databasen ([DW-107](../../.docs/implementation-artifacts/deferred-work.md#dw-107)), i pretest-polish-storyen.
- Varsel i loggen hvis adressen er tom i produksjon ([DW-108](../../.docs/implementation-artifacts/deferred-work.md#dw-108)).
