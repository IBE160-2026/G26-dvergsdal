---
title: 'Hosting story follow-up: rate-limit identity on Vercel and an honest limiter error log'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-hosting-and-launch-verification.md'
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-slow-down-repeated-login-attempts.md'
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-login-limits-lock-on-postgresql.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** On the live site (Vercel + Neon) the first admin login with a wrong password got 429 «For mange innloggingsforsøk». The suspicion was that the limiter counts `REMOTE_ADDR`, which behind Vercel would be the proxy, so every visitor shares one address and the couple can be locked out. The hosting story still has «confirm that rate-limit identity uses the intended client address» open.

**Findings (2026-12-04, read-only):**
- Vercel's runtime log for the refused request (`POST /admin/logg-inn/`, 02:10:09 UTC) shows, in order: `Rate limit lock was not granted in time; attempt refused`, then `Admin login refused: user=… address=8e1d411830cd retry_after=60`. `retry_after=60` is `UNAVAILABLE_RETRY_SECONDS`, the fail-closed branch, not a counted lock (that would be up to 900). The whole request took about 0.45 s, far below the 5-second `lock_timeout`, so the message is wrong: `reserve_attempt` catches every `OperationalError` and calls it a lock timeout. The login page's GET touches no database, so this POST was the instance's first database query; the real error (most likely the connection to Neon) is not in the log.
- The address suspicion does not hold. Vercel's Python runtime (`vercel_runtime/vc_init.py`, the WSGI handler) sets `REMOTE_ADDR` from the `x-forwarded-for` header, falling back to `x-real-ip`. Vercel's docs: it overwrites `X-Forwarded-For` with the client's public IP «to prevent IP spoofing», and `x-real-ip` is identical. The `127.0.0.1` in the runtime's access log is the runtime's internal socket, not `REMOTE_ADDR`. The logged address digest was a valid address (not `-`).
- Nothing was stored: the refusal happened before any reservation was written, and `finish_attempt` never ran. No counter needs resetting.

**Approach:** Keep `REMOTE_ADDR` (decision below). Make the limiter's error log say what actually failed: a lock timeout (SQLSTATE `55P03`) keeps its message; any other database error is logged as such with the driver's exception class, SQLSTATE and the error's first line, so the next attempt on Vercel names the cause. Record the address decision, the DoS assessment and the reset command in the architecture and the hosting story.

**Decisions (Claude, on the delegation):**
- **Address source: `REMOTE_ADDR`, no header code in the app.** On Vercel it already is the client address (runtime sets it from the overwritten header); locally it is the socket address. Reading `HTTP_X_REAL_IP` ourselves under `APP_ENV=production` would give the same value and add a code path that trusts a header on any other host. If a future host puts a proxy address in `REMOTE_ADDR`, that host's adapter must be checked again (written in AD).
- **Refusal stays fail-closed with the same notice.** A database that cannot be reached cannot authenticate either. A separate «login unavailable» text and status 503 is a UX change, deferred to deferred-work.
- **DoS by username:** Story 6.6 chose 5 failures per username in 15 minutes with a fixed 15-minute lock and said nothing about deliberate lockout. Anyone who knows a username can keep it locked. Accepted for a private wedding site: usernames are never shown on the site, the couple has two accounts, and the lock ends after 15 minutes or with the reset command. Recorded in AD as an accepted risk.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Lock timeout | `OperationalError` caused by SQLSTATE `55P03` | 429, Retry-After 60, log «lock was not granted in time» | fail closed |
| Other database error | `OperationalError`, e.g. connection failed, no SQLSTATE | 429, Retry-After 60, log «Rate limit database error (<class>, sqlstate=-): <first line>; attempt refused» | fail closed |
| Same in `finish_attempt` | as above, after authentication | log «…; result not stored» | login result unchanged |

</frozen-after-approval>

## Implementation Notes

Implemented directly by Claude (the session held the investigation). Commits on `fix/fix-innloggingsgrense-vercel`: spec `277b3ad`, code and tests `32d6932`, documents `638e6bb`, review fixes `957a54f`, then this triage.

- **Files:** `wedding/services/rate_limits.py` (`_log_database_error`, `_LOCK_NOT_AVAILABLE`, `_LOGGED_MESSAGE_LENGTH`; `reserve_attempt` and `finish_attempt` call it), `tests/test_admin_login_limits.py` (seven new tests, real `psycopg` error classes wrapped as Django does; the address test now also changes `X-Real-IP`), README («Admin»: the new log line and the reset command), AD Throttling details, the hosting story.
- **Deviation from the frozen intent (review B2/E3):** the wrappers catch `django.db.DatabaseError`, not only `OperationalError`. On PostgreSQL a missing `wedding_rate_limits` table is a `ProgrammingError` and gave a 500 (on SQLite it is an `OperationalError` and gave 429); in `finish_attempt` such an error replaced a successful login with a 500. The frozen intent already says «any other database error ... fail closed».
- **Deviation (review B1/E1):** the whole message is logged on one line (lines joined by ` | `, cut at 500 characters), not only the first line: libpq puts the reason of a failed connection on a later line.
- **Mutation checks:** with the code before this change, the two first database-error tests fail; without the `budget_key` the budget test fails.
- **Reset:** nothing was stored by the refused request, so nothing needs resetting. If a lock ever must be lifted early: `uv run manage.py shell -c "from django.core.cache import caches; caches['rate_limits'].clear()"` with `DATABASE_URL` set (README «Admin»), which empties only the limiter's table.
- **Not verified here:** the real cause on Vercel. It appears in the next refused login's log line; Rikke's step is in issues.md.

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 6), Edge Case Hunter (E, 9), Verification Gap (V, 4). `tests/test_admin_login_limits.py` mutated by V: SQLSTATE and the cap were unproven; the rest failed as expected.

| # | Finding | Verdict | Route |
|---|---|---|---|
| B1, E1, E2 | Only the first line is logged; libpq's reason is on a later line, and 200 characters can cut it off | medium | patch: all lines joined with ` | `, cap 500; the test expects `FATAL: too many connections` |
| B2, E3 | Only `OperationalError` is caught: a missing table (`ProgrammingError`) or `InterfaceError` gives 500, also after a successful login | medium | patch: `DatabaseError`; `test_a_missing_table_is_refused_too_not_a_server_error` |
| B3, E4 | Both outcomes now log from one line and share one `LogBudget`, so link-code refusals can hide «result not stored» | medium | patch: `extra={"budget_key": outcome}`; `test_refused_attempts_cannot_use_up_the_lost_result_log_budget` fails without it |
| B4, V3 | Tests use a stand-in, not psycopg's own errors | low | patch: `psycopg.OperationalError`, `errors.LockNotAvailable`, `TooManyConnections`, `UndefinedTable`, raised `from` as Django's wrapper does |
| B5 | The lock line drops the SQLSTATE | low | patch: `(sqlstate=55P03)` added; the PostgreSQL test's substring still matches |
| B6, V2 | Cap and empty message untested | low | patch: `test_a_long_or_empty_driver_message_stays_one_bounded_line` |
| V1 | A real SQLSTATE is never shown in the log | low | patch: `test_a_database_error_with_a_sqlstate_names_it` (53300) |
| V4 | Not reading `X-Real-IP` is unguarded | low | patch: the 20-failure test also changes `X-Real-IP` |
| E5 | SQLite errors always show `sqlstate=-` | low | patch: falls back to `sqlite_errorname` |
| E6 | A 22-character Neon endpoint id could be masked as `[code]` | low | reject: privacy-safe, the message keeps the rest of the host |
| E7 | Empty `REMOTE_ADDR` (both headers missing) fails open silently | maybe-false (medium) | defer: [DW-108](deferred-work.md#dw-108); not reachable on Vercel today, condition written in the AD |
| E8 | A proxy or CDN in front of Vercel would make visitors share one address, or give a list | low | patch (docs): the AD says nothing may sit in front of Vercel; not parsing the list on purpose, since its first element is client-supplied |
| E9 | The decision rests on the WSGI handler; ASGI would take the address from uvicorn | low | patch (docs): the AD ties it to `WSGI_APPLICATION` |

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check .` -- clean
- `uv run manage.py makemigrations --check --dry-run` -- no changes
