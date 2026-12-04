# Hosting: produksjonsinnstillinger for HTTPS og strengere vakt

## 2026-12-04 kl. 08:56 — Rikke

### Oppgave
Underagent i deferred-work-kjøringen. Oppdraget, ordrett (utdrag): «Ditt punkt: hostingstoryen […], den delen Claude kan gjøre alene. […] ifølge oppryddingen i PR #97 finnes ikke `SECURE_PROXY_SSL_HEADER`, `CSRF_TRUSTED_ORIGINS`, `SESSION_COOKIE_SECURE`/`CSRF_COOKIE_SECURE` (og HSTS) i `config/`. `check --deploy` er heller ikke ren eller sjekket.» Innstillingene skulle bare gjelde med `APP_ENV=production`, ingen ny Vercel-variabel om mulig, og HSTS kort og uten preload.

### Plan
- Sjekke den levende siden først med `curl`: Vercel svarer `http://` med sin egen 308, og `og:image` var allerede `https://`. Django så altså HTTPS allerede, så innstillingene kunne ikke gi en omdirigeringsløkke.
- `/bmad-build`, full løype fordi en sammenslåing publiseres til den ekte siden: [spec-hosting-production-settings.md](../../.docs/implementation-artifacts/spec-hosting-production-settings.md), godkjent av Claude på Rikkes fullmakt.
- Tre reviewere som subagenter (Blind Hunter, Edge Case Hunter, Verification Gap).

### Resultat
- `config/env.py`, `config/settings.py`: med `APP_ENV=production` settes `SECURE_PROXY_SSL_HEADER`, `SECURE_SSL_REDIRECT`, sikre session- og CSRF-cookies, `CSRF_TRUSTED_ORIGINS` (avledet av `ALLOWED_HOSTS`, ingen ny variabel) og HSTS i én time uten subdomener og preload, fordi domenet kan bli byttet. Vakten avviser nå `SECRET_KEY` som bryter Djangos W009-regel og `*` i `ALLOWED_HOSTS`. noindex-mellomvaren står først, så Djangos egen HTTPS-omdirigering også er noindex (DW-07). `check --deploy` er ren; tre unntak (W005, W021, mail.E001) er begrunnet i settings.
- Tester: `tests/test_production_https.py` (ny) og nye tester i `tests/test_settings_guard.py`, blant annet en som kjører `check --deploy` med produksjonsverdier. Fire av dem feiler mot gammel `settings.py`.
- Dokumenter: README, `.env.example`, AD-14/AD-15 i arkitekturen, hosting-storyen og DW-05/06/07/24 i deferred-work. DW-06 og DW-07 er ferdige, og innstillingsdelen av DW-24 er ferdig. Startnekt ved testdata/plassholdere i DW-24 er avvist med begrunnelse. DW-05 står åpen.
- Commits: `546b196` spec, `ce182c6` kode og tester, `31cfa72` dokumenter, `9d6b1c4` rettelser etter gjennomgang, deretter dokumentcommit.
- Hva KI foreslo og hva som ble valgt:
  - **Endret etter gjennomgang:** KIs egen plan avledet `.example.com` til jokertegnopphavet `https://*.example.com`. Blind Hunter viste at `ALLOWED_HOSTS=.vercel.app` da ville stole på skjemaer fra alle andre Vercel-sider. Nå avledes bare eksakte opphav, og en test sjekker det.
  - **Godtatt:** en CSRF-test som poster bak proxyen (eget opphav går gjennom, et annet nettsted gir 403), at den lokale nøkkelen avvises eksplisitt igjen, og en mer presis README.
  - **Avvist:** en vakt mot port, skjema eller IPv6 i `ALLOWED_HOSTS`. Slike verdier gir allerede 400 på alle forespørsler og blir oppdaget med en gang.
  - **Avvist:** DW-24s ønske om at appen skal nekte å starte så lenge det finnes testdata eller plassholdere. Settings kan ikke lese databasen, og en slik nekt ville tatt ned gjestesidene mens brudeparet fyller ut innstillingene.

### Åpne punkter
- **Rikke:** sjekk i Vercel-dashbordet (Logs) om Vercels egen forespørselslogg viser lenkekoden i stien. Den kan ikke maskeres på Hobby, og den lagres i én time (DW-05).
- Før ekte gjester: et oppdiktet svar fra start til slutt på den ekte siden, og sjekk at `csrftoken` har `Secure` (DW-24).
