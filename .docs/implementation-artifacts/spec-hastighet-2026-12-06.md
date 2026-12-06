---
title: 'Speed: long-cached static files, a kept database connection and preloaded fonts'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: 'eea1008ceb20cbc472202a5d3aba25af315b9bcd'
route: 'dispatch'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The family user test (2026-12-06) said «Treg nettside», and Rikke adds that the site «henger seg noen ganger opp». Measured on the demo the same evening: the first request after a pause takes 2.2 s (Vercel cold start plus Neon waking up), later ones 0.45–0.7 s. Every CSS, font and image file is sent with `Cache-Control: public, max-age=0, must-revalidate`, so the phone asks again for all 12–15 files on every page it opens. Django opens a new TLS connection to Neon for every request (`CONN_MAX_AGE` is 0). The fonts are only found after the CSS has arrived.

**Approach:** Rikke: «Gjør det du kan for å forbedre dette.» Four changes:

1. **Hashed file names in production.** With `APP_ENV=production` the static files are collected with Django's `ManifestStaticFilesStorage`, so every file name carries a hash of its content (also the font and image addresses inside `site.css`).
2. **Long cache.** `vercel.json` sends `Cache-Control: public, max-age=31536000, immutable` for `/static/…`. A changed file gets a new name, so nobody sees an old version.
3. **Kept database connection.** PostgreSQL connections are kept for 60 s and checked before reuse (`CONN_MAX_AGE`, `CONN_HEALTH_CHECKS`).
4. **Preloaded fonts.** The fonts the first screen uses are requested together with the CSS.

The cold start (Vercel and Neon's free tiers stop after a few idle minutes) is not fixed here: both free tiers have no setting for it. It is documented as a known limit.

## Boundaries & Constraints

**Always:** Local development, the tests and the README commands work as before, with no `collectstatic`. Every static address goes through `{% static %}`. All assets still come from the site itself (AD-15).

**Never:** No paid plan, no keep-alive pinging, no CDN outside Vercel, no change to the look of any page, no new dependency.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Production page | `APP_ENV=production`, after `collectstatic` | `<link href="/static/css/site.<hash>.css">`; fonts in the CSS have hashed names too | N/A |
| Local / tests | `APP_ENV` unset | `/static/css/site.css`, no manifest needed | N/A |
| Repeat visit | file already in the phone's cache | no request for it at all | N/A |
| Neon closed the kept connection | idle function wakes | health check finds it dead and opens a new one | no error shown to the guest |

</frozen-after-approval>

## Code Map

- `config/settings.py` -- add `STORAGES` after the static settings; manifest storage only when `IS_PRODUCTION`. Vercel runs `collectstatic` in its build with the same environment variables (seen in the build log of `dpl_FhUc6XEmS4nsGaHb4sJZN7gciRt9`).
- `config/env.py` `read_database` -- PostgreSQL branch gets `CONN_MAX_AGE: 60`, `CONN_HEALTH_CHECKS: True`. SQLite branch unchanged.
- `vercel.json` -- add `headers` for `/static/(.*)`.
- `wedding/templates/wedding/base.html` -- preload `fonts/eb-garamond-roman.woff2` (body text on every page).
- `guests/templates/guests/front_page.html` -- in `{% block head %}`, preload `imperial-script-400.woff2` and `eb-garamond-italic.woff2` (the hero uses both).
- `tests/test_settings_guard.py` -- database tests live here; `tests/test_project_setup.py` checks `STATIC_ROOT`.
- `README.md` «Publisere på Vercel og Neon», `.docs/implementation-artifacts/spec-hosting-and-launch-verification.md` -- the known cold-start limit and the cache rule.
- Do not touch: `whitenoise` setup (still serves files under `runserver`), `link-preview.html` (already uses `{% static %}`).

## Tasks & Acceptance

**Execution:**
- [x] `config/env.py` -- connection reuse for PostgreSQL -- one TLS handshake to Neon per minute instead of per request
- [x] `config/settings.py` -- `STORAGES` with manifest storage in production -- hashed names make the long cache safe
- [x] `vercel.json` -- immutable cache header for `/static/` -- repeat visits fetch nothing
- [x] `wedding/templates/wedding/base.html`, `guests/templates/guests/front_page.html` -- font preloads with `crossorigin` -- fonts start downloading with the CSS
- [x] `tests/test_settings_guard.py`, `tests/test_static_cache.py` -- tests: PostgreSQL gets reuse and health checks, SQLite does not; production settings pick the manifest storage; `collectstatic` with it succeeds on the real `static/` and rewrites the font URLs in `site.css`; `vercel.json` has the header for `/static/`; the preloaded fonts exist
- [x] `README.md`, hosting spec -- document cache rule and cold start

**Acceptance Criteria:**
- Given the demo after deploy, when `/static/css/site.<hash>.css` is fetched, then the response has `max-age=31536000, immutable`.
- Given the demo after deploy, when a guest link is opened, then the page answers 200 and all its static files answer 200.
- Given `uv run pytest` and the linters, when run, then all pass.

## Implementation Notes

- Implemented directly by the main session (no implementation subagent), in the worktree `aill-hastighet` on `perf/hastighet`.
- Checked first that Vercel runs `collectstatic` itself: the build log of the live demo deployment shows «Django 6.1.3 detected» and «Running collectstatic...». The storage is therefore chosen in settings, with no build command of our own.
- A manifest `collectstatic` of the real `static/` gave 51 files, the three font addresses in `site.css` hashed, and `url(#edge-b3)` and the `data:` filters left alone.
- **Preview 1** (CLI deploy of a clean `git archive`, `APP_ENV=production` as build and runtime variable, no database): `/` rendered with `site.9c11ef1fbdef.css`, and every hashed file had `max-age=31536000, immutable`. So the manifest reaches the function.
- **Preview 2** after review: the header source only matches hashed names. Hashed CSS, font and image files get the year-long cache, while `/static/css/site.css` keeps Vercel's `max-age=0, must-revalidate`.
- `vercel curl` adds a «Protection Bypass for Automation» secret to the project each time. Claude revoked it after both previews (count 0).
- Not fixed: cold start of Vercel and Neon (free tiers, no setting). It is documented in the README and the hosting spec.

## Spec Change Log

## Review Triage Log

Three reviewers (blind hunter, edge-case hunter, verification gap), 2026-12-06.

| Finding | Verdict | Evidence / route |
|---|---|---|
| A misspelt `{% static %}` name crashes the page under the manifest, and no test sees it (all three reviewers) | medium | Real: `manifest_strict` raises `ValueError`. Patch: test that every `{% static %}` literal in the templates is in the collected manifest. |
| Front-page preloads untested; font test used a hard-coded list | medium | Real. Patch: the front page is rendered and its preload hrefs, `as`, `type` and `crossorigin` are checked, and each file is found. |
| `/static/(.*)` also gives plain names (`site.css`) the year-long cache | medium | Real: the manifest keeps both names. Patch: the source matches only `name.<12 hex>.ext`, tested against the manifest and checked on preview 2. |
| A 404 for an old hashed name may be cached for a year | low | Old hashed names are only in HTML from before a deploy, and guest HTML is `no-store`. Rejected (unlikely). |
| The build relies on Vercel's preset running `collectstatic` | medium (unverified for the future) | True today (build log, two previews). Deferred to deferred-work.md; MT-139 checks it after deploy. |
| `APP_ENV=production` locally needs `collectstatic` first | low | Real, and a direct fix. Patch: a sentence in the settings comment. |
| The settings comment says WhiteNoise serves static files, and the choice over WhiteNoise's compressing storage is not explained | low | Patch: the comment says Vercel serves `/static/` from its CDN, compressed (`Content-Encoding: br` measured). |
| AD-15 not updated | low | Patch: «Added 2026-12-06» note under Assets. |
| The local-storage test checked only `!=` | low | Patch: it checks for exactly `StaticFilesStorage`. |
| The CSS test was brittle (count of 3, double quotes only, fonts only) | low | Patch: every non-`data:`/`#` `url()` in every collected CSS is hashed and exists. |
| The scan for hand-written addresses missed CSS, JS and `STATIC_URL` | low | Patch: it covers templates in `config/` too, and the JS and CSS under `static/`. |
| README and hosting spec timings differ and do not say they were measured before the change | low | Patch: both say 2.2 s and 0.45–0.7 s, measured before the story. |
| The preload markup is repeated three times | low | Rejected: three plain `<link>` tags, and an include would add a layer for no gain. |
| The README puts the cold-start limit among the deploy steps | low | Rejected: it sits in the hosting section, next to what it describes. |
| The spec is unfinished but the hosting spec says «Done» | false | The diff left the spec out on purpose. The spec is `in-review` with the tasks ticked. |

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check .` -- expected: clean

**Manual checks:**
- Preview deploy of the branch to the demo project with production-like build variables: `/` renders, CSS and fonts have hashed names and the long cache header. After merge: the same on the demo, plus a guest link and timing measured before and after.
