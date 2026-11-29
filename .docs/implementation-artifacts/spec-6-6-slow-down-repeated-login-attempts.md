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
