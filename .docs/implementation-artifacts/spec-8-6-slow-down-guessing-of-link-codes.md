---
title: 'Slow down guessing of link codes'
type: 'feature'
created: '2026-11-29'
status: 'review'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '2a12532'
context:
  - .docs/implementation-artifacts/epic-8-context.md
---

<frozen-after-approval reason="Rikke delegated continuation through planned Epic 8 stories">

## Intent

**Problem:** Repeated guesses of invitation codes from one network should take longer, without locking out a guest sharing that network.

**Approach:** Reuse the database-backed rolling limiter from Story 6.6. Count unknown, correctly formatted invitation codes per server-observed IP. Once 20 have failed in 15 minutes, delay each subsequent code request from that IP by at least one second for 15 minutes; valid codes still resolve.

**Boundaries & Constraints**

**Always:** No personal data in cache keys; honor the trusted `REMOTE_ADDR` only; keep valid links accessible with delay; use shared limiter; never expose whether a guessed code exists via a special throttle response.

**Never:** Trust forwarded headers, return a lockout/429 for guests, count malformed paths or static/admin requests, or persist guessed codes.

## Acceptance

- 20 unknown code attempts from one IP within 15 minutes activate a 15-minute delay for later invitation-code requests.
- A valid invitation code from a limited IP succeeds after the delay.
- The delay expires; another IP is unaffected; forwarded headers cannot evade the limit.
- Tests prove request behavior and avoid recording code values.

## Implementation notes

- guest_link_throttle_middleware checks the shared limit before resolving a 22-character guest code; if active, it sleeps one second and still lets normal routing continue.
- resolve_code records only failed, correctly formatted lookups using the existing database cache limiter. The request-local context deduplicates repeated resolver calls from error handlers. Cache keys remain HMAC digests of the IP; guessed codes are not stored.
- A shared database cache check adds one read to code-bearing requests. A failed, well-formed code also reserves and completes one failed attempt; the existing query-count assertions document this cost.

## Verification

uv run pytest tests/test_guest_link_limits.py tests/test_admin_login_limits.py -- 8 passed. The affected guest request budget and middleware-order suite (including test_project_setup) -- 280 passed.

Full suite: uv run pytest -- 1,949 passed.

uv run ruff check ., Ruff formatting checks for the changed Python files, uv run djlint --check ., uv run python manage.py makemigrations --check --dry-run, and git diff --check -- passed.

MT-124 passed in Edge with isolated fixture data. After the limit took effect, a valid link returned 200 after 1.09 seconds and an unknown link returned 404 after 1.05 seconds. The valid link returned after 0.05 seconds once the test clock advanced by 901 seconds. The separate-address case is covered by the HTTP tests.

## Verification

Commands and manual/security checks are recorded after implementation.
</frozen-after-approval>

## Code review — 2026-11-29

Reviewed implementation at `abebc12`. AC numbers follow the order above.

| Acceptance criterion | Evidence and verdict |
| --- | --- |
| 1. Window and threshold | The shared limiter starts the 15-minute lock on the twentieth failure. The middleware delays subsequent code-path requests by one second; `test_twenty_unknown_codes_delay_later_valid_code_but_allow_it` and MT-124 verify it. |
| 2. Valid code still opens | The middleware continues routing after delay; the tests and MT-124 show valid 200 and unknown 404 after delay. |
| 3. Expiry, separate IP and forwarded headers | Separate-address and clock-expiry tests pass in the recorded suite. Static inspection confirms it takes the server-observed address and ignores forwarded headers. The guest-link tests lack a direct assertion of that contract. |
| 4. Request behavior and no stored codes | Request tests exercise actual resolution with sleep patched; MT-124 records timing. Static inspection shows deduplication uses request-local state and the shared cache stores hashed address keys and timestamps/counters. The tests do not inspect persisted state to verify this privacy property. |

- [ ] **P2, local verification.** Add direct guest-link test coverage for the trusted address, malformed path exclusion, one recorded failure per request and code-free persisted state, using the current defensive test fixtures.
- [ ] **Hosting validation.** Verify that the deployed server receives the intended client address through the selected trusted proxy setup. Also validate cache retention and timing at the configured worker capacity with the Story 6.6 follow-up.
