---
title: 'Story 6.6 follow-up: the login limit is serialised on PostgreSQL'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-login-limits-hold-and-failures-are-logged.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The shared limiter in `wedding/services/rate_limits.py` reads a row, decides and writes it back inside `transaction.atomic`. On SQLite, the configured IMMEDIATE transactions make that atomic. The hosted site runs on Neon (PostgreSQL, READ COMMITTED), where two simultaneous requests can both pass the scope's capacity count, or both read the same failure count and overwrite each other. Parallel password guesses could then slip past the five-attempt limit, or push a scope past its share so Django culls live locks. This is the deferred item from the [6.6 follow-up review](spec-6-6-login-limits-hold-and-failures-are-logged.md).

**Approach:** On PostgreSQL, `_reserve` and `finish_attempt` take one transaction-scoped advisory lock (`pg_advisory_xact_lock`) on the cache's database before they read, so the limiter's short transactions run one at a time, as on SQLite. The lock ends with the transaction and works behind Neon's transaction pooler. SQLite is unchanged. A test in the CI PostgreSQL job shows that a reservation waits while another transaction holds the lock.

</frozen-after-approval>

## Implementation Notes

- **One lock per scope (after review).** The first version took one lock for the whole limiter. The review pointed out that someone spraying unknown link codes would then slow down the couple's admin login, which is the separation the per-scope share exists for. A scope's count and keys never cross scopes, so a lock per scope is enough. `lock_key(scope)` gives `pg_advisory_xact_lock(_LOCK_CLASS, crc32(scope) - 2**31)`. A login reservation holds two scopes and takes them in sorted order, so two requests cannot deadlock. `Attempt` now carries its scopes, so `finish_attempt` takes the same locks.
- **`_serialise(cache, scopes)`** runs first in `_reserve` and `_finish`. It uses the cache's write alias, as `_has_room` now does too (it used the read alias), so the count runs in the locked transaction. It does nothing unless the vendor is `postgresql`, and raises if it is called outside `transaction.atomic`, where the lock would end with its own statement. `is_blocked` only reads and takes no lock.
- **A 5-second `lock_timeout` (after review).** `pg_advisory_xact_lock` waits forever, so a stuck transaction would queue every login. `SET LOCAL lock_timeout = '5s'` makes the wait raise `OperationalError`; `reserve_attempt` refuses with `Retry-After: 60` like a full store, and `finish_attempt` only logs an ERROR, because the authentication already happened.
- **Why advisory and transaction-scoped.** An advisory lock locks no table row, so it does not wait on other cache traffic. It is released at commit or rollback, so a crashed worker cannot leave it held, and it works behind Neon's pooler in transaction mode, where session-level locks would not. Advisory ids are shared by everything on the database; `_LOCK_CLASS` («RATE») is used for nothing else here.
- **Tests** (skip on SQLite, run in CI's `postgres` job): a reservation and a finish each wait for their scope's lock, checked in `pg_locks` (a waiting advisory lock) and by the result not being there yet; a guest-link reservation does not wait for an admin scope's lock; and a lock held past a 200 ms timeout refuses with 60 seconds and logs the ERROR.
- **Files:** `wedding/services/rate_limits.py`, `tests/test_admin_login_limits.py`, the «Throttling details» row in `ARCHITECTURE-SPINE.md`, the rate-limit task in the [hosting story](spec-hosting-and-launch-verification.md), the deferred-work entry and the triage line in [the previous follow-up spec](spec-6-6-login-limits-hold-and-failures-are-logged.md).

## Review Triage Log

Blind Hunter (one layer), 14 findings:

- **medium, patched.** `reserve_attempt`'s docstring was over 100 characters, so lint failed. Rewrapped.
- **low, patched.** The lock would silently do nothing outside an atomic block, or if the cache used another database than the transaction. `_serialise` now raises outside `transaction.atomic`; the project has one database, so the alias question cannot happen today.
- **low, patched.** `_has_room` counted through the read alias. Now the write alias, the same as the lock.
- **medium, patched.** No timeout on the lock wait. Added the 5-second `lock_timeout` and the refusal.
- **medium, patched.** One global lock tied link-code traffic to the admin login. Now one lock per scope, with a test.
- **medium, patched.** The test proved a delay, not a lock. It now looks for a waiting advisory lock in `pg_locks` and checks that no result exists before release.
- **medium, patched.** The lock in `finish_attempt` was untested. Added a test.
- **low, patched.** The test's cleanup could hide the real failure and leave cache rows. The fixture now starts, releases and joins its own threads and clears the cache at teardown, and the worker's exception is kept.
- **low, patched.** The test imported the private `_serialise`. It now takes the lock with the public `lock_key(scope)`.
- **medium, patched.** The documents disagreed about status, and the deferred entry still said "not yet tested". Status is set below after the CI run; the triage label is now "patched in a follow-up".
- **low, patched.** The spec had no review or verification section. Added.
- **low, patched.** The old triage line called the throttling row "AD-15". Corrected.
- **low, patched.** The hosting story did not mention the lock. Its rate-limit task now does. README already explains how to run the tests against PostgreSQL, so it is unchanged.
- **low, patched.** `ADVISORY_LOCK_ID` was the only public constant and its uniqueness was unstated. Replaced by the private `_LOCK_CLASS` with a comment that advisory ids are shared by the whole database.

## Verification

- Locally (SQLite): `uv run pytest -q tests/test_admin_login_limits.py tests/test_guest_link_limits.py`: 18 passed, 4 PostgreSQL tests skipped. `uv run ruff check .` and `uv run ruff format --check .`: clean.
- **First CI run (PR #82) failed, and two test problems were fixed.** (1) On PostgreSQL the lock adds four queries (lock timeout and lock, in reserve and finish), so the five tests that pin an unknown code's query count expected 21 and got 25. They now add `LIMITER_LOCK_QUERIES` from `tests/helpers.py` (4 on PostgreSQL, 0 on SQLite). (2) The new transactional tests flushed the database at teardown, and the flush recreated the content types. `test_settings_model`'s `serialized_rollback` test then collided with them, on SQLite too, although the lock tests themselves were skipped there. The lock tests now use `serialized_rollback=True` as well, so their flush leaves content types alone.
- CI after the fix: `checks` (SQLite) and `postgres` green. The PostgreSQL job ran 2031 tests, none skipped, so all four lock tests ran.
- Mutation check in CI on a temporary branch (deleted afterwards), with `_serialise` removed from `_reserve` and `_finish`: the three lock tests that depend on it failed on PostgreSQL (plus the ten pinned query counts). The fourth, that link codes do not wait for an admin scope, passes either way, as it should.

