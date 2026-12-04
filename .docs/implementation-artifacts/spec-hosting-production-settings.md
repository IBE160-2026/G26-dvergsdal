---
title: 'Hosting story follow-up: HTTPS, secure cookies and a stricter production guard'
type: 'feature'
created: '2026-12-04'
status: 'done'
baseline_commit: '546b196f6c3034eba44b595cd3c22ab7a0525c54'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-hosting-and-launch-verification.md'
  - '{project-root}/.docs/planning-artifacts/architecture/architecture-aill-handle-it-2026-11-16/ARCHITECTURE-SPINE.md'
  - '{project-root}/docs/sensorveiledning/sensorveiledning-del1.md'
---

<frozen-after-approval reason="Approved by Claude on Rikke's delegation for the deferred-work run (felles instruks, 2026-12-04; CLAUDE.md 2026-11-30), the same mandate as the earlier P1 sessions">

## Intent

**Problem:** The site runs on Vercel with Neon and `APP_ENV=production`, but `config/settings.py` has none of Django's HTTPS settings: no `SECURE_PROXY_SSL_HEADER`, `CSRF_TRUSTED_ORIGINS`, secure session/CSRF cookies or HSTS (DW-06, DW-24), and `manage.py check --deploy` reports one error and four warnings. The production guard accepts a short `SECRET_KEY` and `ALLOWED_HOSTS=*` (issues.md, 2026-11-16). DW-07 asks that a redirect to HTTPS carries `X-Robots-Tag` too.

**Approach:** Turn the HTTPS settings on only when `APP_ENV=production`, derived from what is already set (no new variable), make the guard refuse a weak key and a wildcard host, put the noindex middleware first so every Django response including its own HTTPS redirect carries the header, and prove it with tests, including one that runs `check --deploy` with production values and expects no issues.

**Decisions (Claude, on the delegation):**
- `CSRF_TRUSTED_ORIGINS` is derived from `ALLOWED_HOSTS` (`https://host`, and `https://*.example.com` for `.example.com`), so Vercel needs no new variable and a missing one cannot take the site down.
- `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`: Vercel's edge is the only way in and sets the header. Checked live 2026-12-04: `http://` gets Vercel's own 308 to `https://`, and `og:image` on the live 404 page is already `https://`, so Django already sees HTTPS; the setting keeps it so on a host whose WSGI adapter does not.
- `SECURE_SSL_REDIRECT = True` in production. On Vercel it never fires (the edge redirects first); it covers another host. No redirect loop is possible: Django already sees `https`.
- HSTS: `SECURE_HSTS_SECONDS = 3600` (one hour), no `includeSubDomains`, no preload. The domain may change to Rikke's own, and a long or preloaded HSTS cannot be withdrawn quickly; one hour is the value Django's docs suggest for a first rollout. On `*.vercel.app` Vercel already sends its own two-year preloaded header for its domain, so this changes nothing there today. `security.W005` and `security.W021` are silenced with that reason.
- `mail.E001` (console mail backend) is silenced: the site never sends email by design, and the console backend keeps anything Django tries to send out of the network.
- Guard: `SECRET_KEY` must pass Django's own `security.W009` rule (at least 50 characters, at least 5 distinct, not `django-insecure-`), and `ALLOWED_HOSTS` must not contain `*`. The README's key command gives 67 characters, the one used for Vercel on 2026-11-30.
- DW-24's «refuse to start while test data or migration placeholders exist» is rejected: settings cannot read the database, and refusing startup on data would take the guest pages down while the couple fills in settings. The seed already refuses outside `local` (AD-14), and Oversikt already lists unfilled settings (Story 4.5 follow-up).

## Boundaries & Constraints

**Always:** Local development, `.env.example` and the test suite behave exactly as before. Every new value is visible in settings and covered by a test.

**Never:** Set or change Vercel variables (Rikke does that). Touch templates or CSS (another session owns them). Add `includeSubDomains` or preload.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Local | no variables | secure flags off, HSTS 0, no SSL redirect, no proxy header | N/A |
| Prod, all set | `APP_ENV=production`, 50+ char key, `ALLOWED_HOSTS=a.example,.b.example` | cookies secure, HSTS 3600, redirect on, origins `https://a.example`, `https://*.b.example` | N/A |
| Prod, short key | key under 50 characters or under 5 distinct | refuses to start, names SECRET_KEY | message lists every problem |
| Prod, wildcard | `ALLOWED_HOSTS=*` or containing `*` | refuses to start, names ALLOWED_HOSTS | same |
| HTTP request | production settings, no `X-Forwarded-Proto: https` | 301 to https with `X-Robots-Tag: noindex` | N/A |
| Proxy says https | `X-Forwarded-Proto: https` | normal page, `og:image` is `https://` | N/A |

</frozen-after-approval>

## Code Map

- `config/env.py` -- `production_problems` (extend), add `csrf_trusted_origins(hosts)`; pure functions, unit-tested
- `config/settings.py` -- production block after the guard; `MIDDLEWARE` order; `SILENCED_SYSTEM_CHECKS`
- `config/middleware.py` -- docstring says noindex sits after SecurityMiddleware; update
- `tests/test_settings_guard.py` -- matrix tests; `load_settings`, `REAL_KEY` (54 chars) reusable; add `check --deploy` subprocess test
- `tests/test_guest_privacy.py:211`, `tests/test_project_setup.py:78` -- middleware order assertions to update
- `dashboard/views.py:277` -- `admin_seen` cookie already follows `SESSION_COOKIE_SECURE`; `wedding/rsvp/draft.py` follows `IS_PRODUCTION`; no change
- `README.md` («Miljøvariabler», «Publisering»), `.env.example` -- key rule and wildcard refusal; no new variable
- `ARCHITECTURE-SPINE.md` AD-14 / AD-15 -- dated notes; hosting spec, deferred-work DW-05/06/07/24

## Tasks & Acceptance

**Execution:**
- [x] `config/env.py` -- key and wildcard rules in `production_problems`; `csrf_trusted_origins` -- one place for each rule
- [x] `config/settings.py` -- production-only HTTPS block, noindex first, silenced checks with reasons
- [x] `config/middleware.py` -- docstring
- [x] `tests/test_settings_guard.py`, `tests/test_production_https.py` -- matrix, request-level redirect/proxy tests, `check --deploy` clean
- [x] `tests/test_guest_privacy.py`, `tests/test_project_setup.py` -- new order
- [ ] README, `.env.example`, AD-14/AD-15, hosting spec, deferred-work -- keep the plan living

**Acceptance Criteria:**
- Given production values, when `uv run manage.py check --deploy` runs, then it reports no issues.
- Given no variables, when the suite runs, then all existing tests pass unchanged apart from the middleware-order assertions.

## Implementation Notes

Implemented directly by Claude (not a separate implementation subagent: the session already held the whole investigation). Commits on `fix/fix-produksjonsinnstillinger`: spec `546b196`, code and tests `ce182c6`, README/AD-14/AD-15 `31cfa72`, then review fixes and documents.

- **Files:** `config/env.py` (`is_strong_secret_key`, stricter `production_problems`, `csrf_trusted_origins`), `config/settings.py` (production HTTPS block, `SILENCED_SYSTEM_CHECKS`, noindex first), `config/middleware.py` (docstring), `tests/test_settings_guard.py`, new `tests/test_production_https.py`, the two middleware-order tests.
- **Mutation check:** with the old `config/settings.py` the redirect-noindex test, both settings tests and the `check --deploy` test fail.
- **Deviation from the frozen intent (review B3):** `.example.com` now gives only `https://example.com`, not `https://*.example.com`. A wildcard origin would make `ALLOWED_HOSTS=.vercel.app` trust every other Vercel site, and a form posted to the host it came from already passes Django's same-origin check, so the wildcard bought nothing.
- **Not verified here:** the live cookies and a synthetic RSVP on Vercel after deploy (DW-24, a person); Vercel's own request log (DW-05).

## Spec Change Log

## Review Triage Log

Three layers as subagents: Blind Hunter (B, 11), Edge Case Hunter (E, 2), Verification Gap (V, no gaps; 158 tests in the touched files pass, every changed behaviour has a failing-if-broken test).

| # | Finding | Verdict | Route |
|---|---|---|---|
| B1 | AD-14 links to a spec that is not in the diff | false | the spec was committed as the baseline (`546b196`) and exists in the branch |
| B2 | DW-06/07/24 and the issues.md item from 2026-11-16 not closed | low | patch: statuses in deferred-work.md, issues.md closed in the session log |
| B3 | `.example.com` → `https://*.example.com` would trust every tenant of a shared suffix like `.vercel.app` | medium | patch: no wildcard origin, test pins `.vercel.app` → `https://vercel.app` |
| B4 | No POST through the CSRF check behind the proxy | low | patch: `test_forms_are_accepted_from_the_site_only` (own origin passes, another site 403) |
| B5 | README/.env.example name only the 50-character rule | low | patch: all three parts of W009 named |
| B6 | The explicit `LOCAL_SECRET_KEY` check was dropped; only the prefix catches it | low | patch: equality check restored |
| B7 | README implies plain `check --deploy` is clean, which it is not locally | low | patch: «med produksjonsverdier», names the test |
| B8 | HSTS reasoning ignores Vercel's own HSTS | false | recorded: the hosting spec notes Vercel's two-year header on `*.vercel.app` (checked live) |
| B9, E1 | Trusting `X-Forwarded-Proto` assumes the proxy is the only way in; a direct client could spoof https | low | patch: the assumption is written in README and AD-14; on Vercel the edge sets the header and no direct route exists |
| B10, E2 | A host with port, scheme or IPv6 gives a wrong origin, and the guard passes it | low | reject: such a host already gives 400 on every request before this change, so it is noticed at once; a guard would add branches for a setting set once |
| B11 | `check --deploy` test asserts Django's exact wording with «3 silenced» | low | patch: asserts exit code and «no issues» only |

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check . && uv run ruff format --check . && uv run djlint --check .` (as CI) -- clean
- `uv run manage.py makemigrations --check --dry-run` -- no changes
- `APP_ENV=production SECRET_KEY=<60 chars> ALLOWED_HOSTS=example.com uv run manage.py check --deploy` -- no issues

**Manual checks:**
- After merge and deploy: `curl -I https://<site>/admin/login/` shows `Secure` on `csrftoken`; guest 404 page still 200/404 as before.
