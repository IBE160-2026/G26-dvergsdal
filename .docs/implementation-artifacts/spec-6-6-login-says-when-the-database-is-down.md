---
title: 'Story 6.6 follow-up: the login says so when the limiter cannot reach the database (DW-107)'
type: 'bugfix'
created: '2026-12-04'
status: 'in-progress'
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

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check . && uv run ruff format --check . && uv run djlint templates dashboard/templates guests/templates wedding/templates --check && uv run manage.py makemigrations --check --dry-run` -- clean
