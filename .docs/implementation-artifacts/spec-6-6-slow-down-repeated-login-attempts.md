---
title: 'Story 6.6: Slow down repeated login attempts'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
baseline_commit: '5af18478fde28424b1b75edb313e726361534f37'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** The admin login lets a caller keep trying passwords. A successful login needs to keep its ordinary session and destination behaviour.

**Approach:** Count login failures over a rolling 15-minute window. After 5 for the same username or 20 from the same address, refuse further attempts for the affected scope for 15 minutes. Use a dedicated Django database cache with a configured entry limit and return a Norwegian message with a retry time. Share the limiter with the later unknown-link story (NFR-4).

## Boundaries & Constraints

Use the server's remote address, and record no cleartext identifiers or entered passwords in the cache. Failed attempts alone establish a full lock. Pending attempts must hold a slot until authentication finishes so simultaneous requests cannot skip the limit. SQLite transactions cover only short cache reads and updates.

</frozen-after-approval>

## Code Map

- `wedding/services/rate_limits.py` holds reservations and failure windows in a named database cache.
- `dashboard/login_limits.py` derives the two admin buckets and returns 429 on the existing login form.
- `wedding/migrations/0018_rate_limit_cache.py` calls Django's idempotent cache-table creation command. Existing databases and empty installations run the same migration.
- `tests/test_admin_login_limits.py` exercises the shared service and admin login through the public route.

## Tasks & Acceptance

- [x] Given five username failures or twenty address failures in the rolling window, when another login uses the affected scope, then show the refusal and keep the lock fixed.
- [x] Given the lock has expired, when the credentials are valid, then the normal login succeeds.
- [x] Given concurrent attempts, when a limit would be exceeded, then later callers receive a retry without entering password authentication.
- [x] Given a fresh database, when the README's migration command runs, then the cache table exists and login works without a manual schema step.

## Implementation Notes

- The shared service reserves both scopes in one short SQLite IMMEDIATE transaction and finalises them in a second. Authentication occurs between those transactions. A success releases only its reservation. A worker stopped mid-authentication releases its held capacity through a one-minute reservation lifetime.
- The username is trimmed, normalised and folded for the limit. The address comes from `REMOTE_ADDR` and is canonicalised. Both are used only to compute a keyed digest in namespaced cache keys. The optional forwarded header plays no part.
- The fixed lock begins when the threshold failure completes. A request turned away does not move its expiry. A concurrent request waiting for an unfinished authentication can retry after one second.
- Reversing the migration leaves the unmanaged cache table present, unused by older application code. Django's `createcachetable` is safe to repeat when the migration is applied again.

## Review Triage Log

- The architecture check flagged the initial cache writer outside the service package. Moving it to `wedding/services/rate_limits.py` keeps both cache mutations at the service layer and the login view focused on HTTP.
- The HTTP test checks that a blocked request skips the authentication form's password check, including when a correct password is submitted during the lock.

## Verification

- `uv run pytest tests/test_admin_login_limits.py tests/test_admin_login.py tests/test_only_services_write.py tests/test_architecture_imports.py` passed with 54 tests. Ruff and `uv run manage.py makemigrations --check` passed.
- A separate run migrated a fresh SQLite file with WAL and started 20 simultaneous workers. Five reserved a slot, fifteen received a retry and the five completed failures created the full 15-minute lock.
- Edge at 360 × 560 with JavaScript disabled used a fresh migrated and seeded database. Five wrong passwords produced the normal error. The next POST returned 429 with `Retry-After: 900`. The focused notice fit on screen, the username remained and the password field was empty. After advancing the test clock by fifteen minutes, the correct credentials opened Oversikt.

## Acceptance Review (2026-11-29)

- **AC1, two rolling limits and a fixed refusal — met under normal cache operation.** `dashboard/login_limits.py` normalizes the username and derives the address from `REMOTE_ADDR`. `tests/test_admin_login_limits.py` checks five username failures across addresses, twenty address failures, both thresholds and a refusal that leaves the lock expiry intact. `wedding/services/rate_limits.py` uses keyed cache identifiers and the shared database cache with explicit capacity. Cache pressure can remove live enforcement state as described below.
- **AC2, ordinary login after expiry — met.** The HTTP tests exercise expiry for each scope, verify that the blocked request skips authentication, and check that valid credentials work after the wait. The recorded Edge run also covers the focused Norwegian notice and blank password field.
- **AC3, pending requests respect the limit — met under normal cache operation.** The SQLite write transactions in `reserve_attempt` and `finish_attempt` are short and atomic. The automated test reserves overlapping slots sequentially and checks completion and expiry. The earlier run with 20 simultaneous workers supplies the actual parallel verification. Cache saturation remains uncovered.
- **AC4, migrated cache on a clean installation — met for the tested local environment.** `wedding/migrations/0018_rate_limit_cache.py` creates the cache table via Django's command, and README describes the migration. The test database and the earlier fresh-database run exercised migration and successful login. A new machine-level walkthrough was outside this review.

### Review Findings

- [x] **P1 · Preserve active limiter state when cache storage is under pressure.** `config/settings.py:127` enables Django DatabaseCache culling at a fixed capacity. The backend can discard unexpired rows under pressure, and `wedding/services/rate_limits.py:107` assumes cache writes persist even when the backend drops a write. The fixed lock and pending-slot guarantees then cease to hold. Establish an explicit protective policy when the limiter is full or cannot persist a reservation, and cover it before deployment for both consumers, including Story 8.6. Verify trusted address propagation separately when hosting is chosen. Done 2026-12-03 in [the follow-up spec](spec-6-6-login-limits-hold-and-failures-are-logged.md); trusted addresses and production capacity stay with the [hosting story](spec-hosting-and-launch-verification.md).

The focused login-limit tests passed in this review. The earlier browser and parallel-worker runs supply the platform-specific evidence described above.

## Follow-up from deferred work · 2026-11-29

- [x] **Before local user testing · P1.** Make failed admin login outcomes observable via a privacy-preserving app log. Verify credentials, raw usernames and guest links are absent. Configure production collection and retention in the hosting story. [DW-71](deferred-work.md#dw-71). Done 2026-12-03 in [the follow-up spec](spec-6-6-login-limits-hold-and-failures-are-logged.md).
- [ ] **Deployment dependency.** The [hosting story](spec-hosting-and-launch-verification.md) checks proxy-provided client identity, log retention and production capacity. The application-side checks above can run using local fixtures.
