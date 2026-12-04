---
title: 'Hosting follow-up: a warning when production has no client address (DW-108), and DW-110 kept open'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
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

Branch `fix/fix-siste-rester-3`: spec, code and tests, review fixes, documents.

- **Files:** `config/middleware.py` (`_warn_without_address`, called by `guest_link_throttle_middleware`), `tests/test_guest_link_limits.py`, `tests/test_admin_login_limits.py`; README, the architecture's «Throttling details», the hosting spec and deferred-work.
- **Where:** the guest-link middleware sees every request that reaches the app (not static files from WhiteNoise or Django's HTTPS redirect, which answer before it; corrects «every request» in the frozen block). It covers the admin login and the link pages, so the login needs no warning of its own; its `address=-` lines stay as they are.
- **Label:** «empty» or «not a plain IP address» (renamed in review from «not one address»: a port or brackets are as likely as a list). The value itself is never logged (AD-15).
- **Budget:** `LogBudget` lets 20 lines a window through plus the «limit reached» line, so 21 a minute per instance; its own tests (`tests/test_log_budget.py`) pin the budget, and this record carries its own `budget_key`.
- **Not caught:** a CDN or proxy in front of Vercel gives one shared valid address, which no check here can tell from a real visitor. That stays a setup to check again in the architecture.
- **DW-110, corrected reason:** the frozen block says the fix needs the limiter's own write path. The Edge Case Hunter showed it does not: contention is raised before `cache.set` (advisory lock or BEGIN IMMEDIATE), so `_NotStored` already means a refused write, and `reserve_attempt_or_raise` could raise `LimiterUnavailable` for it. It stays open for another reason: the 6.6 review decided a lost write keeps the 429 text (pinned by `test_a_lost_write_still_refuses_the_login_as_too_many_attempts`), and reversing a review decision should be its own change. The harm is still the wording only. Written in DW-110's triage line.
- **No MT row:** `APP_ENV=production` cannot be reached locally; the automated tests and an open launch check in the hosting spec (no such line in Vercel's log for ordinary page loads) cover it.
- **Fails against old code:** the three warning cases fail (no record); the negative and the username tests pass on old code by design.

## Verification

**Commands:**
- `uv run pytest` -- all pass (see the PR checks).
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean. No migration.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 9), Edge Case Hunter (E, 6 plus a DW-110 verdict), Verification Gap (V, 9 plus documents).

- E1 / B4 «not one address» is wrong for a single address with a port or brackets — low, patched (label, a port case in the test).
- E2 a CDN in front still makes no sound — low, rejected as code: not detectable from one valid address; the spec's claim is narrowed above and in DW-108's status.
- E3 the cap is 21, not 20 — low, rejected: older behaviour of `LogBudget` (the 21st line carries the «limit reached» note); written above.
- E4 / B3 / V1 the budget is not tested end to end for this record — low, rejected: `LogBudget` keys on `budget_key`, which the test asserts, and the budget itself has its own tests.
- E5 a request without `X-Forwarded-For` on Vercel would warn — maybe-false, would be low; an open launch check in the hosting spec.
- E6 / B2 / V6–V8 / D1–D5 documents and the spec not updated — low, patched in the documents commit.
- DW-110 verdict: the stated reason did not hold — patched in the notes and the DW-110 triage line; the entry stays open for the 6.6 decision.
- B1 the spec has no notes, matrix or verification — low, patched (notes and verification; the matrix is the test parametrisation).
- B5 / V4 «sees every request» — low, patched in the notes.
- B6 / V3 only one of two addresses checked as absent — low, patched.
- B7 no IPv6 or unparsable-outside-production case — low, patched.
- B8 the warning names no route — low, rejected: the login's own lines give `address=-` for the login, and a route would add little to a platform-wide state.
- B9 a comment inside the call — low, patched.
- V2 nothing shows the username limit still holds without an address — low, patched (`test_without_an_address_the_username_limit_still_holds`).
- V5 nothing shows the warning stays silent on Vercel — maybe-false; the launch check above.
- D6 the identity spec's E7 row — rejected: done specs are history; DW-108 and the architecture link here, as in the DW-107 review.
- D7 no MT row — agreed; reason above.
- V9 the DW-110 decision in the log — patched (log 902).
