---
title: 'Story 1.1 follow-up: the README commands match CI, and the README is shorter'
type: 'chore'
created: '2026-12-04'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-1-1-runnable-project-with-one-command-for-tests-and-checks.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The examiner installs, starts and tests the app only from the README, on a clean machine (sensorveiledningen, criterion 6). The README's install command is `uv sync`, while CI runs `uv sync --locked`; it does not say that a few tests skip on SQLite, so «4 skipped» looks like a fault; its status block still says hosting is not chosen; and the «Svarskjemaet» section is one paragraph of about 1 000 words that grew with every story (DW-80, still open after PR #63; triage row «Before hand-in or when next editing the area», first part).

**Approach:** Make every install, start, test and check command in the README the exact command `.github/workflows/checks.yml` runs, and prove them by running them in a fresh clone from GitHub. Rewrite the status block so it no longer needs a new line per story, and replace the long «Svarskjemaet» paragraph with a short overview of the six steps that links to EXPERIENCE.md, epics.md and the manual test plan for the details.

**Decisions (Claude, on the delegation):**
- Install with `uv sync --locked`, the CI command: it installs exactly `uv.lock` and stops with a message instead of silently re-locking if `pyproject.toml` and the lock disagree. MT-1 is updated to the same command.
- uv versions: keep «0.12 or newer», now stated as tested (0.12.24 and 0.13.8 locally, CI uses the newest, 0.13.12 on 2026-12-03).
- The test count is not written in the README (it changes with every story); the skipped tests are named by file and reason instead.
- `makemigrations --check` is named as part of `uv run pytest` (`tests/test_project_setup.py`), since it is not a separate CI step.
- Out of scope, each a separate deferred-work item: the seeded-consent note (7.2) and shared test fixtures (3.5).

</frozen-after-approval>

## Implementation Notes

