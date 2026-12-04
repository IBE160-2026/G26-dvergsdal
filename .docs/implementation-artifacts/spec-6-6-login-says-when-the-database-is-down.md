---
title: 'Story 6.6 follow-up: the login says so when the limiter cannot reach the database (DW-107)'
type: 'bugfix'
created: '2026-12-04'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-login-limits-hold-and-failures-are-logged.md'
  - '{project-root}/.docs/implementation-artifacts/spec-hosting-rate-limit-identity.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** When the login limiter's transaction fails with a database error (Neon unreachable, too many connections, a missing table), `reserve_attempt` refuses the attempt (fail closed, right) and the login page says «For mange innloggingsforsøk. Prøv igjen om litt.» with 429. Seen live on 2026-12-04 (PR #101): the first wrong password got 429. Nobody tried too often, so the couple is told something false and may wait for a lock that does not exist (DW-107).

**Approach:** The limiter tells its caller why it refused. A database error, other than a PostgreSQL lock timeout, is «unavailable»; the login then shows «Innloggingen virker ikke akkurat nå. Prøv igjen om litt.» with status 503 and the same `Retry-After` (60 s). Everything else stays 429 with the old text: real thresholds, a full store (the 6.6 review decided an attacker must not learn that the store is full), a lost write, and a lock that was not granted in time (that only happens when other limiter transactions hold the lock, which is what many simultaneous attempts look like).

**Decisions (Claude, on the delegation):**
- The text is DW-107's own proposal, plain bokmål, no blame, says what to do. It goes through the existing `problems` list in `login.html`, so the template is not touched (templates belong to the polish sessions).
- `reserve_attempt` keeps its `(attempt, retry_after)` shape for its other caller (the guest-link counter) and for the existing tests; a new `LimiterUnavailable` exception is raised by a sibling function the login uses, and `reserve_attempt` turns it into the same refusal as before. Fail closed is unchanged everywhere.
- The refused login is logged as `refused ... reason=unavailable` on the same budget as other refusals, so the log still names every refused login without a name or address.

</frozen-after-approval>

## Implementation Notes

Branch `fix/fix-restpunkter`: spec, code and tests, review fixes, then documents.

- **Files:** `wedding/services/rate_limits.py` (`LimiterUnavailable`, `reserve_attempt_or_raise`, `_error_code`, `_is_contention`, `_CONTENTION_CODES`; `reserve_attempt` now wraps the new function), `dashboard/login_limits.py` (`UNAVAILABLE_TEXT`, the 503 branch, `_refused` shared by both refusals), `tests/test_admin_login_limits.py`, README (Admin), ARCHITECTURE-SPINE.md (Throttling details).
- **Changed in review (within the intent):** the first version treated only a PostgreSQL lock timeout as contention. The Blind Hunter and Edge Case Hunter showed that a deadlock (40P01), a serialisation failure (40001) and SQLite's busy/locked database are the same kind of contention, so they keep 429 too (`_CONTENTION_CODES`). The first version also let the logging function decide the control flow by returning a bool; the classification is now its own predicate.
- **Template untouched:** the text goes through the existing `problems` list in `login.html` (an error notice with focus), the same as the 429 text.
- **Manual test:** no new MT row. The automated tests drive the real view with the database call failing; stopping Neon by hand would add nothing the tests do not check, and the wording is visible in the test.
- **Fails against old code:** `test_a_database_error_refuses_the_login_and_logs_the_real_cause` gives 429 on `HEAD~1` (checked by the Verification Gap reviewer); the new unit tests need the new names.

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .`, `uv run manage.py makemigrations --check --dry-run` -- clean (as CI)

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 10), Edge Case Hunter (E, 6), Verification Gap (V, 13).

- B1 nested italics in the spine note break the Throttling row — low, patched (plain sentence).
- B2 / E3 SQLite busy gives 503 — low, patched (`_CONTENTION_CODES`).
- E2 a deadlock or serialisation failure (the cull crosses scopes) gives 503 — low, patched (same set).
- B3 a missing table says «Prøv igjen om litt» for good — low, rejected: a deploy error the operator sees in the log line `Rate limit database error (UndefinedTable, sqlstate=42P01)`; README's deploy steps run `createcachetable` through `migrate`.
- B4 / V2 no login-level test that a lost write keeps 429 — medium, patched (`test_a_lost_write_still_refuses_the_login_as_too_many_attempts`); a full store already has `test_a_full_admin_share_refuses_the_login_and_logs_it`.
- B5 / V3 the lock-timeout login test checks less — low, patched (Retry-After, log without `reason=unavailable`).
- B6 the logging function decides the control flow — low, patched (`_is_contention`).
- B7 `UNAVAILABLE_RETRY_SECONDS` is now a misleading name — low, rejected: the name and its comment («when the store is full or a write was lost») predate DW-107 and twenty tests use it; a rename is churn without a behaviour change.
- B8 no `reason=throttled` on the 429 line — low, rejected: the 429 line is the old format that README describes; only the new case needs a marker.
- B9 / V4 the guest-link path is not addressed or tested — low, patched: spine says it refuses quietly as before, and `test_a_database_that_is_down_never_breaks_a_guest_link` pins it.
- B10 / V8 / V9 DW-107 entry and spec not updated in the code commit — low, patched in the documents commit (the spec was the branch's first commit).
- B11 the 503 notice may have no styling — false: `login.html` renders every `problems` entry with the shared error notice and focus.
- V1 the 503 page's username, `no-store` and password are not pinned — low, patched.
- V5 a missing table is not tested as unavailable — low, patched (parametrised test).
- V6 the address is not checked absent from the log — low, patched.
- V7 the exception's cause is unpinned — low, patched.
- V10 README says the login is closed «på samme måte» — medium, patched.
- V11 parent 6.6 spec has no forward note — low, rejected: done specs are history; the spine and DW-107 link here.
- V12 login.html comment and the manual test plan — low, rejected (template belongs to the polish sessions; see Implementation Notes on MT).
- E1 a database that refuses writes but answers reads (read-only Neon, disk full, statement timeout) gives `_NotStored` and so 429 — maybe-false, would be medium: Django's `DatabaseCache` swallows the write error, so the limiter cannot tell it from a lost write without its own write path. Deferred (DW-110).
- E4 `InterfaceError` is not a `DatabaseError` and gives a 500 — low, rejected: psycopg raises it for a closed cursor, a programming state not shown reachable here; the 500 page is still correct and logged.
- E5 with a session cookie and the database down, `LoginView.dispatch` reads the session first and gives a 500 — low, rejected: older than DW-107 and outside the limiter; the couple's 500 page says «Noe gikk galt».
- E6 the `reason=unavailable` line shares the refused log budget — low, rejected: the database error line has its own budget, so the cause is never lost.
