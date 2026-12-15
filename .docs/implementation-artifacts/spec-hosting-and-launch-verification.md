# Hosting story — deployment and launch verification

**Status (2026-12-15)** Vercel Hobby and Neon in Frankfurt were selected and configured on 2026-11-30; the course demo is a separate Vercel/Neon project with fictional data. The production settings, deployment instructions and app-side checks are implemented. This story's operational launch verification is still incomplete: backup/restore, a synthetic RSVP and secure-cookie check on the live site, a few host/privacy decisions, and timing under real load remain before real guest data is used.

## Acceptance and verification

- [x] Choose EU/EEA hosting and decide who controls the accounts: Rikke and Valdemar own the Vercel and Neon accounts; Neon is in Frankfurt, functions run in `fra1`, and the free `vercel.app` address is accepted. Backup/restore is tracked separately below. The existing privacy page and Story 7.1 own disclosure and data-sharing details before real guest records are used.
- [x] Implement app-side log redaction and bound repeated log lines; the 1-hour Vercel Hobby runtime-log retention was checked and accepted by Rikke. **Known platform exception:** Vercel's own request log can show the URL path, including a guest code, for that hour and cannot be masked on Hobby. App logs continue to redact codes and search terms. See DW-05 and the [log-retention decision](#log-retention--2026-12-03).
- [x] Implement production HTTPS/proxy settings, secure session and CSRF cookies, trusted origins, HSTS and noindex behavior for Django responses; `check --deploy` is clean with production values. The Vercel edge's own HTTP 308 has no body and sits outside Django; this is the documented AD-15 exception. **Live check still open:** verify the actual `csrftoken` has `Secure` and run a synthetic RSVP before admitting real guest data (DW-24).
- [x] Confirm that rate-limit identity uses the intended client address: Vercel sets `REMOTE_ADDR` from the client's address. The 1-hour log retention was accepted; timing under real load is still open. See Stories 6.6 and 8.6 for application behavior and the PostgreSQL advisory lock with a 5-second timeout ([spec](spec-6-6-login-limits-lock-on-postgresql.md)).
- [x] Run `manage.py check --deploy` with production values and test the settings guard in CI. **Before real guest data:** complete a synthetic RSVP on the live site, verify the secure cookie and remove synthetic records. The app-side check is not a substitute for this live run.
- [x] Check the deployed generic preview on a real phone: the envelope was confirmed in SMS and Messenger on 2026-12-14 (MT-157). Messenger's separate draft-cookie persistence limitation is documented as DW-64; it does not change the link preview.
- [ ] Schedule a database dump outside Neon and rehearse a restore using fictional data.
- [ ] Decide the remaining operational controls before real guest data: host/data-processing terms, deletion and retention workflow, and where production errors should notify the couple. See the open items in `issues.md` and the privacy page/Story 7.1.
- [ ] Check rate-limit response timing under realistic production load.

## Follow-up from deferred work · 2026-11-29

- [x] **After hosting is chosen · P1.** Verify production access logging. App logs mask codes and searches; Rikke accepted that Vercel Hobby request logs may show a code for one hour because the platform cannot mask it. [DW-05](deferred-work.md#dw-05)
- [x] **After hosting is chosen · P1.** Configure TLS scheme and trusted proxy addresses; verify secure links and HTTPS Open Graph URLs. Production settings and live `https` metadata are recorded in [the production-settings follow-up](spec-hosting-production-settings.md). [DW-06](deferred-work.md#dw-06)
- [x] **After hosting is chosen · P1.** Put Django's noindex middleware before `SecurityMiddleware` and test its HTTPS redirect. Vercel's edge 308 is a bodyless redirect outside the app and is documented as the accepted AD-15 exception. [DW-07](deferred-work.md#dw-07)
- [x] **After a test hostname is available.** Check the deployed generic Messenger/SMS preview with a fictitious invite. The current envelope preview passed on 2026-12-14 (MT-157). Messenger draft persistence remains a separate known limitation (DW-64). [DW-08](deferred-work.md#dw-08)
- [ ] **Before real guest data · P1.** Verify live origins and the actual `Secure` cookie, run an end-to-end synthetic RSVP, and remove test records. Production settings and `check --deploy` are complete; this human-run host verification is not. [DW-24](deferred-work.md#dw-24)

## Decisions · 2026-11-30

Rikke's answers to the open hosting questions, given while preparing the first test on a real phone.

- **Domain.** Rikke owns it.
- **Who has access to the hosting accounts, the database and backups.** Rikke and Valdemar (the groom), and nobody else. This narrows the earlier plan, which left the question open. It covers the hosting side only: the helper role inside the app (PRD, read-only view) is a separate question and is unchanged until Rikke decides otherwise.
- **Vercel Hobby.** Rikke accepts the Hobby plan for the couple's private wedding.
- **Still open before real guest data.** External backup and restore rehearsal, the live synthetic RSVP and secure-cookie check, host/data-processing terms, and operational decisions for data deletion, retention and error notification. The host and region questions are settled below.

## Production settings · 2026-12-04

Done by Claude in [a follow-up](spec-hosting-production-settings.md), the part that needs no account access. With `APP_ENV=production` the app now sets `SECURE_PROXY_SSL_HEADER`, `SECURE_SSL_REDIRECT`, secure session and CSRF cookies, `CSRF_TRUSTED_ORIGINS` (derived from `ALLOWED_HOSTS`, so no new Vercel variable) and HSTS for one hour without subdomains or preload. The guard also refuses a weak `SECRET_KEY` (Django's `security.W009` rule) and `*` in `ALLOWED_HOSTS`. `manage.py check --deploy` is clean with production values, and a test keeps it so; three checks are silenced with reasons in `config/settings.py`. The noindex middleware is first, so Django's own HTTPS redirect is noindex too.

**Checked on the live site (2026-12-04, before the change):** `http://` gets Vercel's own `308` to `https://` (no `X-Robots-Tag`, no body; outside the app), and `og:image` on a 404 page is already `https://`, so Django already saw HTTPS. Vercel sends its own `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload` on `*.vercel.app`.

**Still open here:** live cookie and synthetic-RSVP verification (DW-24), external backup/restore, data-processing and operational controls, and rate-limit timing under real load. Platform log behavior and the noindex exception are documented and accepted; the current envelope preview was confirmed in SMS and Messenger (MT-157).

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
- [x] `migrate` runs against Neon, and the couple's accounts are made on the host (no test data; `seed_testdata` still refuses production). The demo reset/migration is separately documented in README.
- [ ] Keep a scheduled dump outside the hosting account and rehearse restore on fictional data.
- [x] README documents how the site is deployed and which variables Vercel needs.
- [x] A second Vercel project with its own Neon database and fictional data is available for the assessor.
- [x] Phone checks recorded in `docs/manual-test-plan.md`: envelope preview (MT-157), leave warning (MT-117) and VoiceOver announcement «Kopiert» (MT-52) passed. The remaining accessibility/device checks are MT-137, MT-138 and MT-161 in the pretest story.
