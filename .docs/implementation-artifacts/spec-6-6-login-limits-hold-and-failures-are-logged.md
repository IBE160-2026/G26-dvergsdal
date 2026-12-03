---
title: 'Story 6.6 follow-up: login limits hold when the store is full, and failed logins are logged'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-slow-down-repeated-login-attempts.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Two P1 items remain open in [spec 6.6](spec-6-6-slow-down-repeated-login-attempts.md). (1) The limiter's Django `DatabaseCache` culls rows when it holds more than `MAX_ENTRIES` (4096), and the cull can delete live failure counts, locks and pending reservations, so someone who sprays usernames or link codes from many addresses can wipe a lock. A cache write that fails is also dropped silently, and `reserve_attempt` assumes it was stored. (2) A failed admin login leaves no trace in any log ([DW-71](deferred-work.md#dw-71)), so the couple cannot see that someone is guessing passwords.

**Approach:** (1) Make the limiter refuse rather than forget: before a reservation adds new rows, count the unexpired rows, and when they would pass `MAX_ENTRIES` (raised to 50 000) refuse the attempt with a one-minute retry. Django's cull then only ever removes expired rows. Read back every reservation write and refuse the attempt if it did not persist. The unknown-link middleware (Story 8.6) treats a full store as locked and delays code requests by its usual second, so guests still get in. (2) Log every failed and every refused admin login as a WARNING on the `dashboard.login` logger, naming the username and address only by a short keyed digest, never in clear text and never with the password. Log a full store or a lost write as an ERROR.

</frozen-after-approval>

## Implementation Notes

- **Refuse, not cull.** Django 6.1's `DatabaseCache._cull` deletes expired rows first and live rows only while more than `MAX_ENTRIES` live rows remain. `_has_room` in `wedding/services/rate_limits.py` counts a scope's live rows (`cache_key LIKE <scope prefix>%`, `expires >= now` on the database clock, as the cache uses) and refuses a reservation that would add a row beyond the scope's share. Existing rows are updated, never added, so a tracked username or address keeps working while its scope is full. `finish_attempt` only updates rows that `reserve_attempt` created.
- **A share per scope (after review).** The first version counted the whole store. The review showed that one IPv6 connection could then fill it with unknown link codes and lock the couple out. Keys are now `attempt:v2:<scope>:<digest>` (the scope is a fixed name, not personal data), and each scope may hold `MAX_ENTRIES // 4` = 12 500 live rows. Three scopes are in use, so the shares and their markers stay below `MAX_ENTRIES`. Old `v1` rows simply expire.
- **IPv6 counts as its /64** in `rate_limit_address`, for both the admin and the link limits, since one connection usually has a whole /64.
- **Fail closed, decided by Claude.** A full admin share refuses the login with `Retry-After: 60` (`UNAVAILABLE_RETRY_SECONDS`) and the usual «For mange innloggingsforsøk» notice. Failing open would let an attacker who fills the store guess passwords freely; failing closed stops new logins for a minute at a time, and only after 12 500 distinct usernames or addresses (/64s) inside about 16 minutes. The README «Admin» section says so.
- **Guest links (Story 8.6).** When a reservation finds its scope full it sets a «full» marker for 60 seconds. `is_blocked` reads the limit and the marker in the one `get_many` it already made, so normal guest pages cost no extra query; an untracked address gets the usual one-second delay while the marker is there, and a valid code is still resolved.
- **Lost writes.** `cache.set` on `DatabaseCache` swallows a `DatabaseError`. `_reserve` reads every row back; a mismatch raises `_NotStored`, which rolls back the transaction, logs an ERROR on `wedding.rate_limits` and refuses with 60 seconds. `finish_attempt` cannot undo an authentication that already ran, so it only logs the ERROR.
- **The login log.** `dashboard/login_limits.py` logs `Admin login failed: user=<12 hex> address=<12 hex>` and `Admin login refused: … retry_after=<s>` as WARNING on `dashboard.login`. The digest is `salted_hmac` with its own salt (not the cache key), over the same normalised username and address as the limits, so ` TestPar ` and `testpar` give the same code and repeated guesses can be counted. An empty or invalid value is `-`. Successful logins are not logged. The logger propagates to the root `errors` handler (WARNING, `MaskLinkCodes`), so `LOGGING` is unchanged.
- **Query counts.** A request with an unknown link code now makes 21 queries instead of 18 (the scope count and two read-backs); the five tests that pin it were updated. Valid guest pages are unchanged.
- **Files:** `wedding/services/rate_limits.py`, `dashboard/login_limits.py`, `config/settings.py` (`MAX_ENTRIES` 4096 → 50 000), `tests/test_admin_login_limits.py`, the query counts in `tests/test_error_pages.py`, `test_info_pages.py`, `test_private_invitation.py` and `test_rsvp_who_is_coming.py`, the comment in `dashboard/templates/dashboard/login.html`, AD-15 and the throttling row in `ARCHITECTURE-SPINE.md`, README «Admin», the two P1 boxes in [spec 6.6](spec-6-6-slow-down-repeated-login-attempts.md) and DW-71.

## Review Triage Log

Blind Hunter (one layer; Edge Case and Acceptance layers skipped for a oneshot), 9 findings:

- **high, patched.** One IPv6 host could fill the whole store with unknown link codes and, with fail-closed, lock the couple out of admin. Fixed with a share per scope and /64 grouping; `test_spraying_link_codes_never_fills_the_admin_logins_share` and `test_an_ipv6_network_counts_as_one_address`.
- **medium, patched in a follow-up.** On PostgreSQL (READ COMMITTED) parallel workers can all pass the count and push a scope past its share. The limiter was correct on SQLite's IMMEDIATE transactions. Recorded in deferred-work.md and the architecture's «Throttling details» row, and fixed the same day in [the PostgreSQL lock spec](spec-6-6-login-limits-lock-on-postgresql.md).
- **medium, patched.** Every guest page ran an extra `COUNT(*)`. Replaced by the «full» marker read in the existing `get_many`.
- **low, patched.** A full store shows the same notice as a real lockout. The README now explains the state and the log line that tells them apart; a separate text was not added, because it would tell an attacker that the store is full.
- **medium, patched.** Missing tests: added a view test of a full admin share (429, `Retry-After: 60`, both log lines), a test that expired rows free a scope and Django's real cull keeps a live lock, and the IPv6 test. Mutation check: disabling the room check, the per-scope share, the /64 grouping or the read-back each fails at least one test.
- **medium, patched in a follow-up.** Refused attempts write a log line each, so an attacker can make the log large. Volume is capped in [the log volume spec](spec-6-6-log-volume-is-bounded.md); retention stays with the hosting story's log item.
- **false.** "The spec is in-progress and lacks sections." It was mid-workflow; a oneshot spec has only Intent, notes and this log by design. Finalised below.
- **low, recorded.** Fail-closed was decided by Claude, not Rikke. Recorded above as «decided by Claude» and in the session log, as agreed for the goal run.
- **low, patched.** `_has_room` read settings with `KeyError` risk; it now uses the cache's own `_max_entries` and `_table`, names the Django behaviour it relies on, and the test fixture keeps `CULL_FREQUENCY`.

## Verification

- `uv run pytest -q tests/test_admin_login_limits.py tests/test_guest_link_limits.py`: 18 passed.
- Full suite before the review patches: only pinned query counts failed. After them `uv run pytest -q`: 2027 passed.
- `uv run ruff check .` and `uv run ruff format --check .`: clean. `uv run manage.py makemigrations --check --dry-run`: no changes.
