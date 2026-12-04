---
title: 'Hosting story follow-up: rate-limit identity on Vercel and an honest limiter error log'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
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

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check .` -- clean
- `uv run manage.py makemigrations --check --dry-run` -- no changes
