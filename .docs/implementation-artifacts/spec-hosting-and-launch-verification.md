# Hosting story — deployment and launch verification

**Status** Planned when a host and test hostname are selected. Verification takes place on that environment with fictional data before real guest records or invitations are used. The local usability test can run independently. This story covers NFR-3, NFR-4, AD-15 and the architecture’s deferred hosting requirements.

## Acceptance and verification

- [ ] Choose EU/EEA hosting and define who controls domain, TLS, backups and restore, logs and monitoring, maintenance, and deletion. Verify restore and expiration on fictional data with the selected host.
- [ ] Keep all production request, proxy and platform logs free of personal invitation codes and guest search terms. Check privacy-safe authentication event logging from Story 6.6, and that the app's cap on repeated lines (20 lines per one-minute window per source, [spec](spec-6-6-log-volume-is-bounded.md)) fits the host's log quota. Document collection and retention at the site and verify the chosen host’s log behavior.
- [ ] Validate scheme, canonical hosts, trusted origins, secure session/CSRF cookies and proxy behavior in the actual environment. Verify privacy headers on redirects and error pages, and correct HTTPS URLs in link metadata.
- [ ] Confirm that rate-limit identity uses the intended client address and that retention and response timing fit the real worker capacity. See Stories 6.6 and 8.6 for the application behavior. On PostgreSQL the limiter's transactions take turns per scope through an advisory lock with a 5-second timeout ([spec](spec-6-6-login-limits-lock-on-postgresql.md)); check the wait under real load. *Identity confirmed 2026-12-04 ([follow-up](spec-hosting-rate-limit-identity.md)): on Vercel `REMOTE_ADDR` is the client address. Timing under real load is still open.*
- [ ] Run the production Django deployment checks. Verify the guard against placeholder production settings and test data. Verify a complete fictional RSVP, then remove test records and accounts before admitting real guest data.
- [ ] Run MT-10 using a test hostname and a fictitious link in Messenger and SMS. Check the actual preview contains only the approved generic text and image. The local metadata update is tracked in Story 1.4c.

## Follow-up from deferred work · 2026-11-29

- [ ] **After hosting is chosen · P1.** Verify masking or disable excess access logging across the production proxy/server/host. Guest codes and guest search terms must stay out of logs. Keep app-level redaction under Story 6.3. [DW-05](deferred-work.md#dw-05)
- [ ] **After hosting is chosen · P1.** Configure TLS scheme and trusted proxy addresses according to the actual request chain. Verify secure links and privacy-safe Open Graph URLs with fictional data. [DW-06](deferred-work.md#dw-06)
- [ ] **After hosting is chosen · P1.** Assert noindex headers at every production response boundary including the host’s HTTP-to-HTTPS redirects. [DW-07](deferred-work.md#dw-07)
- [ ] **After a test hostname is available.** Run MT-10 for the real Messenger/SMS preview with a fictitious invite, after settings/log guards are in place. Treat local metadata and Messenger draft persistence as separate checks. [DW-08](deferred-work.md#dw-08)
- [ ] **After hosting is chosen · P1.** Set and document production secrets/host/TLS origins, run deployment checks, and gate access until fixture data and migration placeholders are cleared. Validate actual origins/cookies and an end-to-end synthetic RSVP before admitting real guest data. [DW-24](deferred-work.md#dw-24)

## Decisions · 2026-11-30

Rikke's answers to the open hosting questions, given while preparing the first test on a real phone.

- **Domain.** Rikke owns it.
- **Who has access to the hosting accounts, the database and backups.** Rikke and Valdemar (the groom), and nobody else. This narrows the earlier plan, which left the question open. It covers the hosting side only: the helper role inside the app (PRD, read-only view) is a separate question and is unchanged until Rikke decides otherwise.
- **Vercel Hobby.** Rikke accepts the Hobby plan for the couple's private wedding.
- **Still open before real guest data.** The EU/EEA region for functions and database, restore rehearsal and the data processing agreement. The real site is expected to use Vercel with a hosted PostgreSQL in an EU region, which changes the production rule in AD-5; that change is made in the architecture when the story is built, not before.

## Production settings · 2026-12-04

Done by Claude in [a follow-up](spec-hosting-production-settings.md), the part that needs no account access. With `APP_ENV=production` the app now sets `SECURE_PROXY_SSL_HEADER`, `SECURE_SSL_REDIRECT`, secure session and CSRF cookies, `CSRF_TRUSTED_ORIGINS` (derived from `ALLOWED_HOSTS`, so no new Vercel variable) and HSTS for one hour without subdomains or preload. The guard also refuses a weak `SECRET_KEY` (Django's `security.W009` rule) and `*` in `ALLOWED_HOSTS`. `manage.py check --deploy` is clean with production values, and a test keeps it so; three checks are silenced with reasons in `config/settings.py`. The noindex middleware is first, so Django's own HTTPS redirect is noindex too.

**Checked on the live site (2026-12-04, before the change):** `http://` gets Vercel's own `308` to `https://` (no `X-Robots-Tag`, no body; outside the app), and `og:image` on a 404 page is already `https://`, so Django already saw HTTPS. Vercel sends its own `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload` on `*.vercel.app`.

**Still open here:** platform request logs (DW-05), the end-to-end synthetic RSVP on the host and the placeholder/test-data check before real guests (DW-24, by a person), MT-10 (DW-08). Rate-limit identity is settled below.

## Speed · 2026-12-06

Done in [the speed story](spec-hastighet-2026-12-06.md), after the family user test said «Treg nettside». Static files get hashed names in production (`ManifestStaticFilesStorage`, Vercel runs `collectstatic` in its build) and `vercel.json` sends `Cache-Control: public, max-age=31536000, immutable` for hashed names under `/static/`. Before, every file came with `max-age=0, must-revalidate`, so each page asked again for 12–15 files. PostgreSQL connections are kept for 60 s with health checks, and the fonts on the first screen are preloaded.

**Known limit:** Vercel's function and Neon's compute both stop after a few idle minutes on the free tiers, and neither has a setting for it. The first visit after a pause took 2.2 s on the demo (2026-12-06, before this story), later ones 0.45–0.7 s. Keep-alive pinging was ruled out in the story. The site relies on Vercel's Django preset running `collectstatic` (seen in the build log); MT-139 checks it after a deploy.

## Rate-limit identity · 2026-12-04

Done by Claude in [a follow-up](spec-hosting-rate-limit-identity.md), after the first wrong-password login on the live site got 429 «For mange innloggingsforsøk» at once.

**What the log showed (Vercel runtime log, read only).** The refusal came from the limiter's fail-closed branch (`retry_after=60`) after an `OperationalError`, which the code logged as «lock was not granted in time» although the request took 0.45 s against a 5-second lock timeout. The real database error was not logged. Nothing was stored, so no counter needs resetting.

**Address.** Vercel's Python runtime sets `REMOTE_ADDR` from `X-Forwarded-For`, which Vercel's edge overwrites with the client's public IP (its docs: to prevent spoofing). So every visitor has their own address in the limiter, and the app keeps reading `REMOTE_ADDR` only. The `127.0.0.1` in the runtime's access lines is its internal socket. Decision and the accepted lockout risk in the architecture (Throttling details).

*Added 2026-12-04 ([DW-108](spec-hosting-warn-without-client-address.md)):* in production a request that reaches the app without a usable `REMOTE_ADDR` logs `Rate limit has no client address (…)` (budgeted, without the value). Launch check, open: after deploy, Vercel's runtime log shows no such line for ordinary page loads; if it does, find which requests come without an address before trusting the address limits.

**Change.** Only a PostgreSQL lock timeout is logged as a lock; any other database error is logged as `Rate limit database error (<class>, sqlstate=…): <message>`, so the next refusal names its cause. Rikke's next step is in issues.md.

## Log retention · 2026-12-03

**Fact.** Vercel keeps runtime logs for 1 hour on the Hobby plan (1 day on Pro, 30 days with Observability Plus), per the Limits table in [Runtime logs](https://vercel.com/docs/logs/runtime). In the dashboard: the project, **Logs** in the sidebar, and the **Timeline** selector shows how far back the logs go. Times are in UTC.

**Decision (Rikke, 2026-12-03: «1 time»).** One hour is enough for the couple's private wedding site. It keeps personal data out of long-lived logs; the cost is that traces of an attack at night are gone by morning, while the login and link limits keep working regardless. No paid log plan or log drain. This settles the retention half of the log task above; the volume half is capped in the app ([spec](spec-6-6-log-volume-is-bounded.md)).

## Hosting decision · 2026-11-30

**Why.** The project's Vercel deployment has no database (`db.sqlite3` is not in git and Vercel has no durable disk), so every guest link there ended on "Dette er en privat invitasjon". Rikke wants the site ready for the real wedding and does not want to pay. A first idea, a throw-away demo database in `/tmp` seeded at start-up, was dropped: it would have been built and then replaced.

**Decision.** Vercel Hobby runs the app; PostgreSQL at Neon (free plan, EU region) stores the answers. The engine follows `DATABASE_URL`: unset means SQLite, so `uv run manage.py migrate` and the test commands in the README are unchanged. AD-5 is updated with the reason. A domain name of its own would cost money and is not needed now; the `vercel.app` address is free.

**Facts checked.** Neon's free plan has 1 GB per project and 100 compute hours a month without a card ([limits](https://neon.com/faqs/free-plan-limits-and-quotas)). Its restore window is short, 6 hours to 1 day depending on the source ([history window](https://neon.com/docs/postgres/backup-restore/history-window)), so the couple's own backups are needed. Whether Postgres can be created in Frankfurt on the free plan is checked when the project is made.

**Steps.**
- [x] Settings read `DATABASE_URL` through `config/env.py` (AD-14); `.env.example` and tests cover it.
- [x] The suite runs on SQLite and on PostgreSQL (CI job `postgres`, PostgreSQL 17, since 2026-11-30). First run: 1991 of 1992 passed; the one failure was `test_sqlite_options_and_no_atomic_requests`, which asserted the SQLite engine and now reads the SQLite options from an empty environment. No application code needed a change for PostgreSQL.
- [x] Neon project in an EU region (`eu-central-1`, Frankfurt), connected to Vercel as `DATABASE_URL`; Vercel functions pinned to `fra1` in `vercel.json`. The deployment is checked after the merge.
- [ ] `migrate` runs against Neon, the couple's accounts are made on the host (no test data, `seed_testdata` still refuses production).
- [ ] Scheduled dump kept outside the hosting account, restore rehearsed on fictional data.
- [ ] README: how the site is deployed, which variables Vercel needs.
- [ ] A second Vercel project with its own free Neon database and fictional data, for the assessor.
- [ ] Manual tests on a real phone (MT-10 Messenger, leave warning, VoiceOver), recorded in `docs/manual-test-plan.md`.
