---
title: 'Story 6.6 follow-up: repeated log lines are capped'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/.docs/implementation-artifacts/spec-6-6-login-limits-hold-and-failures-are-logged.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Every refused admin login writes a WARNING, a full limiter store also an ERROR, and Django writes a WARNING for every 404 and 429. Refusals cost an attacker almost nothing, so a flood of them can bury the few lines that matter and fill the host's log quota. This is the deferred item from the [6.6 follow-up review](spec-6-6-login-limits-hold-and-failures-are-logged.md).

**Approach:** Add a logging filter to the `errors` handler (WARNING and above, which is what reaches the Vercel runtime log) that lets through at most 20 records per minute for each logger, level and message template. When records were dropped, the next record that gets through says how many, so the log still shows that a flood happened and how big it was. Retention itself is the host's setting and stays with the hosting story.

</frozen-after-approval>

## Implementation Notes

- **Keyed on the source, not the message template (decided by Claude while implementing).** The first draft counted `record.msg` and ran before `MaskLinkCodes`. That broke two things: `tests/test_log_masking.py` requires masking to be the first filter on every handler (AD-15), and Django's `console` handler masks, and so formats, every `django.*` record before the root `errors` handler sees it, so 404s for random paths would each have had a budget of their own. `LogBudget` keys on logger, level, file and line, plus the `status_code` Django puts on `django.request` records and an optional `budget_key` from `extra`. Sources are fixed in the code, so the set of budgets is bounded, and the key does not change when the message is masked. The frozen Intent says «message template»; the source is the stable form of it, and the decision is recorded here for Rikke.
- **The cap:** 20 lines per fixed one-minute window per source and process, plus one line marked `(limit reached: similar lines are dropped for the rest of this minute)`. The first line of a later window says `(N similar lines were dropped before this one)`. Because the 21st line always says the limit was reached, even a short burst that stops shows up in the log. On Vercel each function instance has its own count.
- **Separate budgets (after review):** failed and refused admin logins (`extra={"budget_key": outcome}` in `dashboard/login_limits.py`), and Django's 404, 403, 429 and 500 lines (`status_code`), so a cheap 404 flood cannot hide 429s or a real failed login. All 500s still share one budget per process; a bug that fails 20 times a minute can hide another 500 for the rest of that minute, which the limit note shows.
- **Retention** is set by Vercel, not the app. The exact retention on the Hobby plan was not confirmed here; the hosting story's log task covers checking it in the dashboard and now names the cap.
- **Files:** `config/logging_filters.py` (`LogBudget`), `config/settings.py` (`log_budget` after `mask_link_codes` on `errors`), `dashboard/login_limits.py` (`budget_key`), `tests/test_log_budget.py`, the filter-order assertion in `tests/test_log_masking.py`, the Logs rule in `ARCHITECTURE-SPINE.md`, the hosting story's log task, README («Admin» and the folder overview), the deferred entry and the triage line in [the earlier follow-up](spec-6-6-login-limits-hold-and-failures-are-logged.md).

## Review Triage Log

Blind Hunter (one layer), 12 findings:

- **medium, patched.** A drop count was only written on the next passing line, so a burst that stopped was invisible. The 21st line now says the limit was reached.
- **medium, patched in part.** All 500s share Django's one call site. 4xx and 5xx are now split by status code; 500s from different views still share a budget, recorded above as accepted.
- **medium, patched.** 404, 403 and 429 shared one budget. Split by `status_code`, with a test.
- **medium, patched.** Failed and refused logins shared a budget. Split by `budget_key`, with a test.
- **low, patched.** «20 a minute» was really 20 per fixed window. README, the architecture and the hosting story now say «per one-minute window».
- **low, patched.** README said «the same line» and only under «Admin». It now names the source, the exact note texts and the 404 lines.
- **low, patched.** The README folder overview described only link-code masking. Updated.
- **medium, patched.** No end-to-end test. `test_through_the_configured_logging_a_refusal_flood_is_capped` sends 30 bad logins through the real `errors` handler and counts the lines: 5 failed, 20 refused plus the limit note, and the same for Django's 429 lines.
- **low, recorded.** An unformattable record passes without the note; the test now asserts that, and the code comment says so.
- **low, recorded.** The key changed from the frozen «message template» to the source. Recorded above as decided by Claude.
- **low, patched.** The spec had no review or verification section, and the session was not logged yet. Added; the log follows.
- **low, patched in part.** `clock` now has a type hint and the budget tuple a comment naming its fields. The README quotes the English note texts.

## Verification

- `uv run pytest -q tests/test_log_budget.py tests/test_log_masking.py tests/test_admin_login_limits.py`: 87 passed, 4 PostgreSQL tests skipped.
- Mutation check: keying on the message template fails 4 tests; removing the cap fails 5 (before the review patches).
- `uv run ruff check .` and `uv run ruff format --check .`: clean. Full suite: 2037 passed, 4 PostgreSQL tests skipped locally.
