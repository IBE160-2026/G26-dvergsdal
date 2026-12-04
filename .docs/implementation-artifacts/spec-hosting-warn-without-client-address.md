---
title: 'Hosting follow-up: a warning when production has no client address (DW-108), and DW-110 kept open'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-hosting-rate-limit-identity.md'
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-login-says-when-the-database-is-down.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** DW-108: in production, an empty or unparsable `REMOTE_ADDR` turns the login's address limit and the guest-link limit off without a word. Vercel sets one address today, so the state is not reachable now, but a platform or setup change (a proxy in front, another handler) would make it silent. DW-110: a database that answers reads but refuses writes makes the login say «For mange innloggingsforsøk» (429) instead of the DW-107 text.

**Approach:** DW-108: the guest-link middleware, which sees every request, logs a budgeted warning on `wedding.rate_limits` when `APP_ENV=production` and the request has no usable client address: «Rate limit has no client address (empty|not one address): address limits are off». The log never contains the raw value, since it could hold addresses. DW-110 is not changed: it stays open with the reason below.

**Decisions (Claude, on the delegation):**
- Only in production: locally and in tests the test client and `runserver` always set an address, and a warning there would only be noise.
- The warning has its own log budget (`budget_key`), so a platform change gives at most about 20 lines a minute per instance, not one per request.
- DW-110 stays deferred: telling a refused write from contention needs the limiter's own write path instead of Django's cache API (`DatabaseCache.set` swallows the error), which is a rewrite of the limiter's storage for a state not seen live. The harm is the wording only: a database that refuses writes cannot save a login session either. The condition and what would prove it are already in DW-110.

</frozen-after-approval>

## Implementation Notes

