---
title: 'Story 1.1 follow-up: the README commands match CI, and the README is shorter'
type: 'chore'
created: '2026-12-04'
status: 'done'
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

Commits on `docs/docs-1-1-readme-ci`: spec `261d943`, README and MT-1 `07b5f30`, review fixes, then the deferred-work and spec updates.

- **Files:** `README.md` (status block, uv row, install command and its explanation, test section, «Svarskjemaet»), `docs/manual-test-plan.md` (a new MT-1 row under the 1.1 rows; the 2026-11-16 rows stay as history, as the table's own rule says), `.github/workflows/checks.yml` (comment only: it claimed every README command runs in CI), `deferred-work.md` (DW-80 and the triage row), the 1.1 spec's follow-up checklist.
- **Deviation from decision 3 (review, Blind Hunter 10):** the README now says «4 tester» are skipped, because «de få» left the examiner unsure whether 4 was right. The number is tied to its cause (every skip comes from the `lock_holder` fixture's one `pytest.skip`), and `uv run pytest -rs` is given for checking. A new PostgreSQL-only test must update the number; this is recorded here because the decision block is frozen.
- **Command-by-command check against `checks.yml`:** `uv sync --locked`, `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` are identical in both; CI has no other step. `migrate`, `runserver` and `seed_testdata` are not in CI and are covered by MT-1.
- **uv versions:** CI run 47157918894 (main, 2026-12-03) logs «Could not determine uv version … Falling back to latest» and «Successfully installed uv version 0.13.12»; tests took 87.88 s there. Locally uv 0.13.8 ran every command and uv 0.12.24 (`uvx --from 'uv==0.12.*'`) ran `uv sync --locked` and `manage.py check`, so the README says exactly that.
- **Verification:** worktree: `uv run pytest` 2124 passed, 4 skipped; Ruff, Ruff format, djLint and `makemigrations --check` clean. Fresh GitHub clone of the pushed branch at `07b5f30` without `.env`: see the MT-1 row of 2026-12-04.

## Review Triage Log

Three layers, run as subagents: Blind Hunter (B, 10 findings, relayed by the orchestrator after a usage-limit stop), Edge Case Hunter (E, re-run after the limit) and Verification Gap (V, re-run after the limit).

| # | Layer | Finding | Verdict | Route |
|---|---|---|---|---|
| B1, E2, V6 | B, E, V | The 2026-11-16 MT-1 row still says `uv sync`; the new row sat after 2.6a with story «1.1 (DW-80)» | low | patch: row moved under the 1.1 rows, story «1.1», and it says it replaces `uv sync` from the rows above. The old rows are not rewritten: the plan's rule is a new line per run, so history stays |
| B2 | B | Status says the site runs on Vercel but gives no address | low | patch: one sentence on why the address is not in the README (the invitation is private, links are personal) |
| B3 | B | Open list misses backups; the date will age | low | patch for backups (matches the Vercel section). Date rejected: a dated status is the point |
| B4 | B | «Svarskjemaet» lost its story numbers | low | patch: every step and paragraph names its story (2.1–2.9, 4.1–4.3, checked against epics.md) |
| B5, E6 | B, E | Dropped facts: `rsvp_visit`, the sum endpoint, secure context and JavaScript for «Kopier», the consent confirmation, «Kommer ingen» | low | patch: all five back in one line each |
| B6, V4 | B, V | «Testet med 0.12.24» promised more than was run; CI's uv version unproven | medium | patch: README says what ran with which version; the CI log lines and run id are in Implementation Notes |
| B7, V5, V7 | B, V | The clean-clone run was on `e7c9823`, before the README change; result lacked GitHub/.env/seed evidence; DW-80 closed before that | medium | patch: re-run from a GitHub clone of the pushed branch, recorded in MT-1 before DW-80 is committed as done |
| B8 | B | MT-1 checked only HTTP 200 | low | patch: the re-run checks page text («Dette er en privat invitasjon», «for Sigmund og bestemor», «Logg inn») and the seed output |
| B9, V9 | B, V | DW-80, the 1.1 checklist and this spec not updated; no verification list | low | patch: done in this change (Implementation Notes above) |
| B10, V2 | B, V | Vague test wording vs the frozen «no count» decision | low | patch, with the deviation recorded above |
| V3 | V | «1,5–3,5 minutter» lower bound unproven | low | patch: «rundt halvannet minutt på GitHub» (87.88 s in run 47157918894) and «tre til fire minutter» on a laptop (3:19 and 3:24 here) |
| V1 | V | MT-1 and the workflow comment said CI runs every README command | low | patch: both now say only install, tests and checks match CI |
| V8 | V | No evidence in this change that the site is live | low | reject: the hosting setup and the Neon migrations are logged (`.logs/rikke/929-…-hosting-vercel-neon.md`, issues.md 2026-12-03), and the status links the Vercel section, which links the hosting story |
| E1 | E | README said six steps and only step 6 is skipped; steps 3 and 4 also skip (`wedding/rules/form_steps.py`, `applies`) | medium | patch: «opptil seks steg», and steps 3 and 4 say when they are skipped |
| E3 | E | CI does not pin uv, so `--locked` could fail with a future uv and README gives no fallback | low | patch: one sentence: `uv sync` without `--locked` works but may change `uv.lock`. Pinning uv in CI rejected: it would stop CI from catching exactly that |
| E4 | E | «4 skipped» assumes `DATABASE_URL` is unset | low | patch: «Med SQLite (`DATABASE_URL` ikke satt)» |
| E5 | E | No fallback if port 8000 is busy | low | patch: `runserver 8001` |
