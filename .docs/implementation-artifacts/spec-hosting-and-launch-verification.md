# Hosting story — deployment and launch verification

**Status** Planned when a host and test hostname are selected. Verification takes place on that environment with fictional data before real guest records or invitations are used. The local usability test can run independently. This story covers NFR-3, NFR-4, AD-15 and the architecture’s deferred hosting requirements.

## Acceptance and verification

- [ ] Choose EU/EEA hosting and define who controls domain, TLS, backups and restore, logs and monitoring, maintenance, and deletion. Verify restore and expiration on fictional data with the selected host.
- [ ] Keep all production request, proxy and platform logs free of personal invitation codes and guest search terms. Check privacy-safe authentication event logging from Story 6.6. Document collection and retention at the site and verify the chosen host’s log behavior.
- [ ] Validate scheme, canonical hosts, trusted origins, secure session/CSRF cookies and proxy behavior in the actual environment. Verify privacy headers on redirects and error pages, and correct HTTPS URLs in link metadata.
- [ ] Confirm that rate-limit identity uses the intended client address and that retention and response timing fit the real worker capacity. See Stories 6.6 and 8.6 for the application behavior.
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

## Demo mode · 2026-11-30

**Why.** The assessor and the group need an address to open on a real phone (MT-10, Messenger). The project's Vercel deployment has no database (`db.sqlite3` is not in git, and Vercel has no durable disk), so every link there ended on "Dette er en privat invitasjon". The real hosting above is not decided yet and the ready date is 1 November 2027, so the demo is deliberately smaller.

**Decision.** `DEMO=true` makes the app build its database in the temporary folder at start-up and fill it with the fictional data of `seed_testdata`. Answers sent on the demo may disappear when the host restarts the function; the README says so. SQLite and AD-5 are unchanged for real production.

- [ ] `DEMO` is read through `config/env.py` like the other settings (AD-14) and is refused together with real guest data: not combinable with `APP_ENV=production` unless the database is the demo one.
- [ ] The demo database is created and seeded at start-up, never committed.
- [ ] Tests prove that demo mode seeds, and that production without `DEMO` still refuses `seed_testdata`.
- [ ] README: the demo address, test links, test logins and the limitation above.
- [ ] Run the manual tests on a real phone on the demo address (iPhone, Messenger, VoiceOver) and record the result in `docs/manual-test-plan.md`.
