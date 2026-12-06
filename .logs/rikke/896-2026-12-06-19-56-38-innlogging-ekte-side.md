# Innlogging på den ekte siden

## 2026-12-06 kl. 19:56 — Rikke

### Oppgave
Punkt 4 på Rikkes liste: logge inn én gang på den ekte siden og se at innloggingsgrensen ikke gir `Rate limit …`-linjer i Vercel-loggen. Claude leste loggen selv med Vercel-verktøyene i stedet for at Rikke lette i Vercel.

Prompter: «hva er brukernavnet mitt?», «kommer ikke in på hverken min eller valdar sin. må ha nye passord tror jeg» og «inne».

### Plan
- Brukernavnet: Claude søkte bare etter `create_admin …`-linjene i PowerShell-historikken, så ingen databaseadresse ble lest. Den viste `rikke` og `valdemar` (couple).
- Da innloggingen feilet: lese Vercel-loggen før nye passord blir laget.
- Etter rettingen: lese loggen igjen, se på deployments og `X-Vercel-Id`.

### Resultat
- Funn: alle innloggingsforsøk ga 503 med `Rate limit database error … password authentication failed`. Det var nettsidens databasepassord, ikke Rikkes, som ble avvist. Databasepassordet ble byttet i Neon 2026-12-05 ([demo-for-sensor](900-2026-12-05-17-31-06-demo-for-sensor.md)), men den ekte sidens `DATABASE_URL` i Vercel var ikke rettet. Den ekte siden var derfor uten database fram til denne økten.
- KI-styring: Rikke trodde hun trengte nye passord. Loggen viste at det ville vært feil tiltak. Claude ba henne la passordene være og lage en ny `DATABASE_URL` i stedet.
- Rikke rettet `DATABASE_URL` i Vercel og redeployet. Hun kom inn, og Oversikt og Betalinger svarer 200.
- DW-107 virket som planlagt: databasefeilen ga 503 og en ærlig melding, ikke «feil passord» eller en krasj.
- Sjekket:
  - Ingen `Rate limit has no client address` i loggen.
  - Grenene til PR #115–#118 laget ingen forhåndsvisning.
  - Funksjonene kjører i `fra1` (`X-Vercel-Id: sin1::fra1::…`).
- `DisallowedHost` for deploymentens egen adresse etter redeploy er forventet, fordi `ALLOWED_HOSTS` bare har domenet.
- `README.md`: ny setning om å bytte `DATABASE_URL` i Vercel når databasepassordet byttes (commit 5353d04).
- Rikke: «ingen advarsler» på Oversikt. Innstillingene på den ekte siden er fylt ut.
- `issues.md`: lukket fem punkter (også advarselen på Oversikt); (innlogging, ingen klientadresse, forhåndsvisning av grener, fra1).

### Åpne punkter
- Ingen nye. DW-110 står fortsatt åpent. Punkt 6 (nullstille demoen og sette svarfristen til 1. mars 2027) gjøres rett før 15. desember.
