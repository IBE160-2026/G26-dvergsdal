# Deferred work

Findings from build reviews that belong to a later story. Each entry names the spec that found it.

## Triage after the 23 story reviews · 2026-11-29

Use the linked story for implementation and verification. The original entries below retain their source, evidence and previous decisions. The numbered decisions link to their destination. A routed item remains open in the owning story.

| When | First work and owning stories |
| --- | --- |
| Before the local usability test, with fictional data | **P1 privacy and security:** [7.1](spec-7-1-the-privacy-page.md) for browser-draft disclosure, [7.2](spec-7-2-withdraw-consent.md) for the withdrawal confirmation, [7.3](spec-7-3-read-more-inside-the-form-and-the-leave-warning.md) for draft preservation, [6.1](spec-6-1-helpers-see-everything-and-change-nothing.md) for consent-gated summaries, [6.3](spec-6-3-find-a-guest-and-copy-their-link.md) for log redaction, and [6.6](spec-6-6-slow-down-repeated-login-attempts.md) for privacy-preserving login logs and retained limits. Every part of this row is done (checked 2026-12-04): 7.2 in PR #65 ([spec](spec-7-2-confirm-withdrawal-dialog.md)), 7.3 in #66–#67 ([spec](spec-7-3-no-silent-loss-from-the-form.md)), 7.1 in #68 (DW-47), 6.1 in #78 ([spec](spec-6-1-helper-summary-follows-consent.md)), 6.3 in #80 ([spec](spec-6-3-keep-guest-searches-out-of-logs.md)) and 6.6 in #81–#83 (DW-71). Their review follow-ups (the withdrawal wording for Rikke, MT-125 by a person, the 7.3 beacon race) are separate entries further down. |
| Before the local usability test, after privacy and access work | **P1 RSVP and payment:** [4.2](spec-4-2-no-answer-is-overwritten-without-anyone-seeing-it.md) for revision conflicts and cookie loss, [4.5](spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md) and [8.4](spec-8-4-warning-when-prices-change-after-answers.md) for stale price/settings previews (done 2026-12-03: stale previews in [one follow-up](spec-4-5-stale-settings-preview.md), DW-14, DW-22, DW-35 and DW-43 in [another](spec-4-5-price-zero-phone-and-latest-deadline.md)), [5.1](spec-5-1-the-guest-reports-i-have-paid.md) for amount bounds (done 2026-12-03 in [a follow-up](spec-5-1-guest-report-amount-bound.md)), [5.2](spec-5-2-the-couple-registers-money-received-and-refunded.md) for payment confirmation replay (done 2026-12-03 in [a follow-up](spec-5-2-payment-confirmation-replay.md), with the stale confirmation, the seed reset ordering and DW-74), and [8.1](spec-8-1-move-a-guest-to-another-household.md) with [6.2](spec-6-2-needs-attention-at-the-top.md) for moving guests and follow-up state (done 2026-12-03 in [a follow-up](spec-8-1-6-2-move-replay-and-follow-up.md); the tier-2 dialog for the move goes to the pretest polish story). Every part of this row is done. |
| Before and during the local usability test | [Pretest polish story](spec-pretest-polish.md) for design and device checks. Observe Back/CSRF, leftover URL fragments and Draft offer recovery in the test. Reopen their implementation if participants hit the recorded symptoms. |
| When confirmed content arrives | [7.4](spec-7-4-programme-and-practical-information.md) for the programme, transport, address and map destination. Known-fact consistency and placeholder tests can run before hand-in. [7.1](spec-7-1-the-privacy-page.md) owns the minimum-data handoff decision before sharing real allergy information with the venue. |
| When hosting is chosen, before launch | [Hosting story](spec-hosting-and-launch-verification.md) for proxy, TLS, production logging, deployment checks, and real Messenger/SMS previews on a test hostname. |
| Before hand-in or when next editing the area | [1.1](spec-1-1-runnable-project-with-one-command-for-tests-and-checks.md) for README and CI commands (done 2026-12-04 in [a follow-up](spec-1-1-readme-matches-ci.md), DW-80), [7.2](spec-7-2-withdraw-consent.md) for the README’s outdated seeded-consent note (done: fixed 2026-11-30 in PR #63, checked and closed 2026-12-04 in [a follow-up](spec-7-2-readme-seeded-consent-note.md), DW-59)., and [3.5](spec-3-5-tests-prove-the-numbers-match-the-expected-results-list.md) for shared test fixtures (done 2026-12-04 in [a follow-up](spec-3-5-shared-seed-fixtures.md), DW-84; DW-85 was already closed by Story 7.2). Every part of this row is done. |

- <a id="dw-01"></a>source_spec: `.docs/implementation-artifacts/spec-1-4a-the-invitation-s-colours-type-buttons-and-notices.md`
  summary: A notice inserted after page load with `live=True` arrives with its text already inside the new `role="status"`/`role="alert"` element, which some screen readers do not announce; the story that first inserts notices with JavaScript should keep an empty live region in the page at load and put only the text into it.
  evidence: maybe-false, would be medium. Nothing inserts notices with JavaScript yet (all of 1.4a is server-rendered and JS-free), so it cannot be observed now. It is settled by testing the first in-page insertion (for example «Kopiert» in Story 2.7 or the conflict notice in Story 4.2) with NVDA and VoiceOver.
  status (2026-11-26, Story 2.7): code side done: «Slik betaler du» has one empty `role="status"` span per row in the server HTML, and rsvp-copy.js only sets its text («Kopiert»); MT-52 checks the proxy (empty at load, only the clicked one filled) with Playwright. Still open for Rikke: hear it announced with NVDA or VoiceOver. Story 4.2 (2026-11-27): the conflict notice is not an in-page insertion (it is server-rendered with focus on load, `autofocus`, no `role`; a test pins both), so it does not need this check; only «Kopiert» remains.
  triage (2026-11-29, DW-01): Routed for device check before user testing. [Story 2.7](spec-2-7-the-receipt-and-how-to-pay.md).

- source_spec: `.docs/implementation-artifacts/spec-1-4b-paper-rikke-s-images-and-the-private-invitation-page.md`
  summary: A wrong link with more than one path segment (for example `/hei/x/`) shows Django's own 404 page (with the URL list when DEBUG is on) instead of G1; Story 1.8 should set `handler404` to a G1-style page.
  evidence: low. Verified with the test client during the 1.4b review; the story only covers an unknown code or the bare address.
  status: done in Story 1.8 (`guests.views.page_not_found` gives G1 with 404; `tests/test_error_pages.py`).

- <a id="dw-03"></a>source_spec: `.docs/implementation-artifacts/spec-1-4b-paper-rikke-s-images-and-the-private-invitation-page.md`
  summary: No manual check covers Safari, iOS or old iPads, where `filter: url(#edge-b3)` on `::before` and `background-blend-mode` with an SVG data-URI are weakest; the flat fallback is only claimed.
  evidence: medium. Claude can only drive Edge. Settled by Rikke opening `/` on an iPhone or iPad and checking the sheet shows the paper or the flat 5px cream fallback.
  triage (2026-11-29, DW-03): Routed for device check before user testing. [Story 1.4b](spec-1-4b-paper-rikke-s-images-and-the-private-invitation-page.md).

- <a id="dw-04"></a>source_spec: `.docs/implementation-artifacts/spec-1-4b-paper-rikke-s-images-and-the-private-invitation-page.md`
  summary: `admin/` (Story 3.1) and `robots.txt` (Story 1.4c) must be routed above the catch-all `<str:code>/`, and their tests must prove `/admin/` and `/robots.txt` do not render G1.
  evidence: medium. `<str:code>/` matches any single segment and APPEND_SLASH redirects `/admin` and `/robots.txt` to it; the rule lives only in the `config/urls.py` docstring.
  status: robots.txt done in Story 1.4c (routed above the guest include; `tests/test_guest_privacy.py` proves it is plain text, not G1). `admin/` done in Story 3.1 (`path("admin/", include("dashboard.urls"))` above the guest include; `tests/test_admin_routing.py` proves `/admin/`, `/admin` and `/admin/program/` never render G1, and that every reserved first segment is in `NOT_LINK_CODES`).
  triage (2026-11-29, DW-04): Checked and closed. Both routes are ordered and covered by `tests/test_guest_privacy.py` and `tests/test_admin_routing.py`. [Story 1.4c](spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md).

- <a id="dw-05"></a>source_spec: `.docs/implementation-artifacts/spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md`
  summary: Hosting (no story yet): the web server's or platform's own access log (gunicorn, nginx, the host's request log) writes the full path, link code included; it must mask the first segment the same way as `config/logging_filters.py` or be turned off (AD-15: production access logs must mask the code too).
  evidence: medium. Only Django's own loggers are masked; no production server is chosen yet, so its log cannot be configured or tested.
  triage (2026-11-29, DW-05): Routed for after hosting is chosen · P1. [hosting story](spec-hosting-and-launch-verification.md).
  status (2026-12-04, [follow-up](spec-hosting-production-settings.md)): still open. The app's own logs mask codes and searches; Vercel's request log (kept 1 hour on Hobby, Rikke's decision 2026-12-03) shows the path and cannot be masked on that plan. Needs a look in the Vercel dashboard by Rikke.
  status (2026-12-05): accepted by Rikke. Vercel's own request log may show a link code for one hour on Hobby; the app's logs stay masked.

- <a id="dw-06"></a>source_spec: `.docs/implementation-artifacts/spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md`
  summary: Hosting (no story yet): behind a TLS proxy, set `SECURE_PROXY_SSL_HEADER` (and trust only the proxy's header), or `request.scheme` stays `http` and `og:image` says `http://`, which chat apps may refuse or fetch insecurely.
  evidence: medium. `tests/test_guest_privacy.py` proves the tag follows the request scheme (`secure=True` gives `https://`); the proxy setting depends on the host.
  triage (2026-11-29, DW-06): Routed for after hosting is chosen · P1. [hosting story](spec-hosting-and-launch-verification.md).
  status (2026-12-04, [follow-up](spec-hosting-production-settings.md)): done. `SECURE_PROXY_SSL_HEADER` is set with `APP_ENV=production`; `tests/test_production_https.py` proves `X-Forwarded-Proto: https` gives an `https://` og:image and no redirect. The live 404 page already had `https://` before the change.

- <a id="dw-07"></a>source_spec: `.docs/implementation-artifacts/spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md`
  summary: Hosting (no story yet): if `SECURE_SSL_REDIRECT` is turned on, SecurityMiddleware answers the HTTP-to-HTTPS redirect itself, before `noindex_middleware` (which sits after it), so that redirect has no `X-Robots-Tag`. Either redirect at the proxy, or move the noindex middleware above SecurityMiddleware and test the redirect's headers.
  evidence: low. The redirect itself carries no page content, but AD-15 says every response; nothing redirects to HTTPS today.
  triage (2026-11-29, DW-07): Routed for after hosting is chosen · P1. [hosting story](spec-hosting-and-launch-verification.md).
  status (2026-12-04, [follow-up](spec-hosting-production-settings.md)): done. The noindex middleware is first in `MIDDLEWARE`, and `test_plain_http_is_redirected_to_https_with_noindex` proves Django's redirect carries the header. On Vercel the edge answers `http://` with its own bodiless 308 before Django runs; that response is outside the app and accepted (AD-15 note).

- <a id="dw-08"></a>source_spec: `.docs/implementation-artifacts/spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md`
  summary: Hosting (no story yet): MT-10 in `docs/manual-test-plan.md` (a test link pasted into Messenger and an SMS shows the watercolour, «Invitasjon» and the description, no names) can only run once the site has a public address.
  evidence: medium. The tags are tested; what each app actually shows is not.
  triage (2026-11-29, DW-08): Routed for after a test hostname is available. [hosting story](spec-hosting-and-launch-verification.md).
  status (2026-12-14): done for the current envelope preview: Rikke confirmed it appears in SMS and Messenger (MT-157). Messenger on iPhone may still show only the address, as documented from MT-10; no guest name, date or location is exposed.

- source_spec: `.docs/implementation-artifacts/spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md`
  summary: Story 1.8: a 400 page for `DisallowedHost` (a request with a host not in `ALLOWED_HOSTS`) that extends `base.html` must not call `request.get_host` in the link preview, or it raises `DisallowedHost` again while rendering the error page. Render it without `request` (the preview then leaves out `og:image`) or give it its own template.
  evidence: medium. `link-preview.html` builds `og:image` from `request.get_host` whenever `request` is set; Django's default 400 page does not use our templates, so it cannot happen until 1.8 adds one.
  status: done in Story 1.8 (`guests.views.bad_request` renders without `request`; `tests/test_error_pages.py` posts a bad `Host`).

- source_spec: `.docs/implementation-artifacts/spec-1-5-the-invitation-front-page.md`
  summary: An unknown second segment under a valid code (for example `/<code>/svar/`) shows Django's own 404 instead of G1; Story 1.8's handler404 should cover every unmatched path.
  evidence: low. Same case as the multi-segment paths deferred by 1.4b.
  status: done in Story 1.8 (G1 without a valid code, «Vi finner ikke denne siden» with the phones under one; `/<code>/svar/` itself is routed in Story 2.1).

- <a id="dw-11"></a>source_spec: `.docs/implementation-artifacts/spec-1-6-practical-information-and-our-story-pages.md`
  summary: Story 7.4: add «Åpne veibeskrivelse i kart» to «Hvordan komme seg dit» on Praktisk informasjon once the real address exists. Choose the map service first, give the link `rel="noreferrer"` (AD-15), and say on the privacy page (Story 7.1) that the link leaves the site for that service.
  evidence: medium. The approved mockup has the button, but there is no address yet and no map service decided, so Story 1.6 leaves it out (DESIGN.md › Info pages and EXPERIENCE.md › Info sheet carry the dated note).
  triage (2026-11-29, DW-11): Routed for when the address is confirmed · P2. [Story 7.4](spec-7-4-programme-and-practical-information.md).
  status (2026-12-14): done. Rikke supplied the Hardingasete address; the link opens Google Maps directions to Tangavegen 131, 5620 Tørvikbygd, with `rel="noreferrer"`. MT-158 checks it on her phone after deployment.

- <a id="dw-12"></a>source_spec: `.docs/implementation-artifacts/spec-1-7-the-programme-page.md`
  summary: Story 7.4: the programme's placeholder times are plain («10:00», as approved in the mockup), not bracketed, so the «[…]» placeholder test does not catch them. Replace them, and the rest of the programme text, from the content draft `ux/innhold/programmet-og-praktisk.md`, and decide du/dere for the lines that say «dere» (the voluntary line and «Meld dere på»), since a one-person household reads the same text today. The ceremony time stands both on Praktisk informasjon («Lørdag 27. mai kl. [14:00]», `guests/templates/guests/practical.html`) and in the programme («14:00 Vielsen»), with nothing tying them, so update both pages together.
  evidence: medium. Story 1.7 keeps the mockup's times and text on purpose (AD-17, the real text belongs to 7.4); `tests/test_programme_page.py` compares the page with the mockup, so it will fail when 7.4 changes the text and must be updated with it.
  triage (2026-11-29, DW-12): Routed for before hand-in and when facts are confirmed · P2. [Story 7.4](spec-7-4-programme-and-practical-information.md).
  status (2026-12-14): done for the ceremony and travel facts Rikke supplied. Remaining Hardingasete schedule facts are outside the course submission and are not shown as invented times.

- source_spec: `.docs/implementation-artifacts/spec-1-7-the-programme-page.md`
  summary: Story 2.3: when the RSVP form picks a kroner display (thousands with a space, for example «1 450 kr»), use the same display for the programme's meal prices in «Godt å vite», which today print the plain int («340 kr.»).
  evidence: low. Every meal price is under 1000 kr, so the plain int reads correctly now; the first amount ≥ 1000 (the cabin weekend or a total) appears in Story 2.3.
  status: done in Story 2.3 (the `kroner` filter in `wedding/templatetags/money.py` writes every amount in the form and the programme's three prices, with no-break spaces).

- <a id="dw-14"></a>source_spec: `.docs/implementation-artifacts/spec-1-7-the-programme-page.md`
  summary: Story 4.5 (the settings admin page): a meal price of 0 (a fresh `migrate` without the seed, or a meal the couple pays for) renders «Middagen betales selv: 0 kr.» in the programme's «Godt å vite». Decide how a price of 0 is handled before the couple can save one: refuse it, or let the programme show the meal as free.
  evidence: low. `update_settings` accepts 0 (`wedding/services/settings.py:90`); invitations are not sent before the real prices are entered, so no guest sees it today.
  decision: Rikke, 2026-11-21: let the programme show the meal as free (the couple covers it), and the RSVP form show it without a price. A price of 0 is allowed.
  triage (2026-11-29, DW-14): Routed for before local user testing · P1. [Story 4.5](spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md).
  status (2026-12-03): done in the [follow-up](spec-4-5-price-zero-phone-and-latest-deadline.md): a meal at 0 reads «**Middagen dekker vi.**» / «**Frokosten dekker vi.**» (`guests/templates/guests/programme.html`; `test_a_free_meal_is_covered_by_the_couple` checks each day at 0 and priced).

- source_spec: `.docs/implementation-artifacts/spec-1-8-error-pages-that-still-show-how-to-reach-the-couple.md`
  summary: Story 3.1: the error handlers are site-wide, so `/admin/` paths get the impersonal guest error pages («ta kontakt med brudeparet direkte»), and a 404 under `/admin/` gives G1. Decide the couple's own 404, 500 and CSRF pages there (for example by checking the path in `guests.views._reachable` or the handlers, or a dashboard frame). Add `admin` to `NOT_LINK_CODES` in `config/logging_filters.py`, as already planned.
  evidence: medium. Nothing is routed under `/admin/` yet, so a guest page is the right answer today; once the dashboard exists, a logged-in couple who meets an error would see a guest page that tells them to contact themselves.
  status: done in Story 3.1 (`config/error_handlers.py` sends `/admin/…` to the couple's own 403, 404, 500 and CSRF pages in `dashboard/errors.py`; `admin` is in `NOT_LINK_CODES`; `tests/test_admin_errors.py`).

- source_spec: `.docs/implementation-artifacts/spec-1-8-error-pages-that-still-show-how-to-reach-the-couple.md`
  summary: Story 3.1: there is no `handler403`, so a `PermissionDenied` (the admin raises it for staff without a permission) still gets Django's own bare 403 page. Decide the couple's own 403 together with their 404, 500 and CSRF pages.
  evidence: low. `config/urls.py` sets only `handler400`, `handler404` and `handler500`; no guest code raises `PermissionDenied`, so only the admin can reach it (1.8 review, blind and edge-case layers).
  status: done in Story 3.1 (`handler403` is the dispatcher's: the couple's 403 under `/admin/`, a new impersonal `guests/errors/forbidden.html` elsewhere).

- source_spec: `.docs/implementation-artifacts/spec-1-8-error-pages-that-still-show-how-to-reach-the-couple.md`
  summary: Epic 2 (the RSVP form): `handler400` treats every 400 as an untrusted host, so a form POST under a valid link that trips `RequestDataTooBig`, `TooManyFieldsSent` or a bad multipart body gets the impersonal 400 page with no back button and no phones. Decide there whether a 400 that is not `DisallowedHost` should use `_reachable`.
  evidence: medium. `guests.views.bad_request` never looks up the code; unreachable today because no guest view reads a request body (1.8 review, blind layer).
  status: decided in Story 2.1: the 400 stays impersonal. The step forms are urlencoded with fewer than 20 fields, far below `DATA_UPLOAD_MAX_NUMBER_FIELDS` (1000) and `DATA_UPLOAD_MAX_MEMORY_SIZE` (2.5 MB), so only a forged request can trip `RequestDataTooBig` or `TooManyFieldsSent`, and that request is not owed a personal page.

- source_spec: `.docs/implementation-artifacts/spec-1-8-error-pages-that-still-show-how-to-reach-the-couple.md`
  summary: Before go-live: `MaskLinkCodes` only masks a path that starts with `/`, so a link code in a slash-less path inside a log record (such as Django's `Resolver404` text `{'path': '<code>/finnes-ikke/'}` in a chained traceback) is logged unmasked. Widen `_PATH` in `config/logging_filters.py`, or mask `Resolver404`'s `path`.
  evidence: low. Found while patching 1.8: the new `_reachable` warning chained the `Resolver404` on a 404 and leaked the code; fixed there with `__suppress_context__`. No other known log line carries a slash-less path.
  status: done in Story 3.1 (a second pass masks a bare 22-character code, so `{'path': '<code>/x/'}` shows `[code]`; `tests/test_log_masking.py`).

## From the Epic 1 retrospective (2026-11-21)

Routed from [epic-1-retro-2026-11-21.md](epic-1-retro-2026-11-21.md); the finding id in brackets points to the source there.

- source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (B1)
  summary: Story 3.1 (before the login adds `?next=`) and before go-live: widen `_PATH` in `config/logging_filters.py` (or add a pass for bare 22-character link-code tokens) so a code is masked also when percent-encoded (`?next=%2F<code>%2F`), in brackets (`[/<code>/]`), after a colon (`path:/<code>/`) or without a slash (`code=<code>`). Add each shape to `tests/test_log_masking.py`. Extends the 1.8 «before go-live» entry above.
  evidence: medium. Each shape was checked against `mask_link_codes` in the retrospective and passed through unmasked.
  status: done in Story 3.1 (percent-encoded, bracketed, colon-prefixed and slash-less shapes are masked, each in `tests/test_log_masking.py`, with a test of the real warnings after a login redirect; closes sprint action `epic-1-retro-item-4`).

- source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (B6, B7)
  summary: Story 2.1: decorate the guest read views (`front_page`, `info_page`) with `@require_safe`, so a POST to `/<code>/` gets 405 instead of «Skjemaet ble ikke sendt», and set `Cache-Control: private, no-store` on guest responses (with a test next to the `X-Robots-Tag` test) before the first page shows answer state.
  evidence: low today (no answer state yet), medium once Epic 2 stores answers.
  status: done in Story 2.1 (`front_page` and `info_page` have `@require_safe` and `@never_cache`; the RSVP views, `csrf_failure`, `page_not_found` and `server_error` have `@never_cache`; `tests/test_guest_privacy.py` checks `Cache-Control` private/no-store and the 405).

- source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (R6, B9)
  summary: Story 2.6d (extends the seed): `seed_testdata` overwrites the single real `Settings` row every run (`seed_testdata.py:80`), although its docstring promises to replace only its own test data. Write settings only while the row still holds the migration placeholders, or say plainly in the help and output that settings are replaced. Also test the «Fant ikke eller kunne ikke lese» path (missing and invalid `seed.toml`) and assert the role labels «(brudeparet)» / «(hjelper)» in the printout.
  evidence: medium. Found by the edge-case and verification-gap lenses; the overwrite was confirmed in the code.
  status: done in Story 2.6d. Settings stay replaced every run, on purpose: writing them only over the placeholders would freeze the deadline at the first run's date + 30 (epics 1.3). It is now stated plainly in the help, the printed line «Innstillingene er erstattet med testverdiene fra seed.toml.», the module docstring and README (`wedding/management/commands/seed_testdata.py`, `README.md`). `tests/test_seed_testdata.py` tests a missing and an invalid `seed.toml` and the «(brudeparet)» / «(hjelper)» labels.

- <a id="dw-22"></a>source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (B5)
  summary: Story 4.5 (settings page): `update_settings` accepts a phone with no digit («ring meg»), and `tel_number` then returns "", so the contact silently vanishes from every guest page. Refuse a non-empty phone without a digit. Decide this together with the price-0 entry above.
  evidence: low. Only reachable once the couple can edit settings.
  triage (2026-11-29, DW-22): Routed for before local user testing · P1. [Story 4.5](spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md).
  status (2026-12-03): done in the [follow-up](spec-4-5-price-zero-phone-and-latest-deadline.md): the settings form and `update_settings` refuse a phone `tel_number` cannot dial, and Oversikt's settings notice counts such a phone as unfilled (`tests/test_admin_settings.py`, `tests/test_settings_service.py`, `tests/test_settings_gaps.py`).

- source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (B8)
  summary: The next story that touches `config/settings.py`: add a test that `whitenoise.runserver_nostatic` is in `INSTALLED_APPS` before `django.contrib.staticfiles`, as `test_noindex_middleware_comes_before_whitenoise` does for the middleware. Removing the line leaves all 666 tests green, and it is the exact bug MT-8 found in 1.4c.
  evidence: medium. Mutation-tested in the retrospective.
  status: done in Story 2.1 (`test_runserver_nostatic_comes_before_staticfiles` in `tests/test_guest_privacy.py`).

- <a id="dw-24"></a>source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (B2, B3, B4)
  summary: Hosting (no story yet): read `CSRF_TRUSTED_ORIGINS` and the proxy header from env (and list them in `.env.example`), run `manage.py check --deploy` in the production checks, and refuse to start in production while test data (`is_test_data`) exists or while the settings row still holds the migration placeholders (blank phones, price 0, deadline 2028-01-04). Without `CSRF_TRUSTED_ORIGINS` behind a TLS proxy, every RSVP POST lands on the friendly CSRF page.
  evidence: medium. Joins the hosting entries above and the 2026-11-16 issues.md item on a stricter production guard.
  triage (2026-11-29, DW-24): Routed for after hosting is chosen · P1. [hosting story](spec-hosting-and-launch-verification.md).
  status (2026-12-04, [follow-up](spec-hosting-production-settings.md)): settings part done: trusted origins derived from `ALLOWED_HOSTS` (no new variable), proxy header, secure cookies, HSTS, and `check --deploy` clean in a test (`test_check_deploy_is_clean_with_production_values`). Refusing to start while test data or the settings placeholders exist is rejected: settings cannot read the database, a refusal would take guest pages down while the couple fills in settings, the seed refuses outside `local` (AD-14) and Oversikt lists unfilled settings. Still open, for a person: a synthetic RSVP end to end on the host and checking the live cookies, before real guests.

- <a id="dw-25"></a>source_spec: `.docs/implementation-artifacts/epic-1-retro-2026-11-21.md` (D1, D2, S2, S3, A2, A3)
  summary: Code tidy-ups for the next story that touches each place: move the copied test helpers (`_row_counts`, `make_admin`, `_get`, `tel:` parsing) into `tests/helpers.py` or a fixture; split `tests/test_design_system.py` when Epic 2 adds form components; rename `_not_found` / `NOT_FOUND` in `guests/views.py`. In Story 3.1, add a test that every reserved first segment is in `NOT_LINK_CODES`, and a test that `guests` and `dashboard` never import each other.
  evidence: low. Maintainability only.
  status: partly done in Story 2.1: `_not_found` / `NOT_FOUND` are renamed `_unknown_link` / `PAGE_NOT_FOUND`, `_row_counts` is `row_counts()` in `tests/helpers.py`, and the form components have their own `tests/test_form_components.py`. Done in Story 3.1: `make_admin` is in `tests/helpers.py` (`test_households.py`, `test_settings_service.py` and `test_users_service.py` import it), and `tests/test_admin_routing.py` (every reserved first segment is in `NOT_LINK_CODES`) and `tests/test_architecture_imports.py` (`guests`, `dashboard` and `wedding.rsvp` never import each other the wrong way) exist. Done in Story 3.5 (2026-11-27): `tel_rows()` and `load_expected()` are in `tests/helpers.py`. The three local `_get` helpers (`test_error_pages.py`, `test_practical_and_story_pages.py`, `test_programme_page.py`) stay by decision: they differ in signature and in what they assert, so a shared one would need flags that hide that.
  triage (2026-11-29, DW-25): Checked and closed. Shared helpers and import checks exist. The different `_get` wrappers remain by the recorded design decision. [Story 3.5](spec-3-5-tests-prove-the-numbers-match-the-expected-results-list.md).

## From Rikke's answers to the open points (2026-11-21)

Rikke's choices from [svar-pa-apne-punkter](../../.logs/rikke/965-2026-11-21-13-12-43-svar-pa-apne-punkter.md), for a polish story before the usability test.

- <a id="dw-26"></a>source_spec: `.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md`
  summary: Epic 1 polish (before the usability test): build Rikke's 2026-11-21 front-page choice. In `static/css/site.css` set `--letter-spacing-place-line` to 0.08em, `--space-page-padding-top` 46px, `--space-hero-padding-top` 26px, `--space-hero-padding-bottom` 22px, 4px below `.hero__illustration`, 2px below `.hero__invites` and the divider, 6px above `.hero__household` and 4px above `.hero__deadline`, and update the comment above `.hero`. Re-measure MT-11 at 360 × 560 and 320 × 568.
  evidence: high. Rikke chose B from screenshots (DESIGN.md › Hero spacing, note 2026-11-21); measured with injected CSS: place line 26px (one line), hero ends at 550px.
  status: done 2026-11-21 on `docs/svar-pa-apne-punkter`, because `tests/test_design_system.py` checks that the CSS tokens match DESIGN.md, so the two had to change together. MT-11 still re-measures it in the browser.
  triage (2026-11-29, DW-26): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).
  status: measured 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): 360 × 560 passed (552 px), while 320 × 568 initially failed (578 px). Rikke approved tighter place-line spacing; the change shipped and MT-11 passed again at 320 × 568 on 2026-12-05 ([log 901](../../.logs/rikke/901-2026-12-05-08-45-50-rikkes-valg-og-oversikt.md)). A later 340 × 568 observation (654 px) is a separate layout issue tracked in `issues.md`.

- <a id="dw-27"></a>source_spec: `.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md`
  summary: Epic 1 polish: under `@media (forced-colors: active)` give the programme icons `forced-color-adjust: none`, a white background, `border-radius: 50%` and 4px padding, so they stay visible on a dark contrast theme (DESIGN.md › programme-icon). Check with Playwright `forcedColors: 'active'`, `colorScheme: 'dark'`.
  evidence: high. Rikke chose this on 2026-11-21 from screenshots; today the dark PNGs almost disappear on the black sheet.
  triage (2026-11-29, DW-27): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): under forced colours the programme icons have `forced-color-adjust: none`, white background, 50% radius and 4px padding; Edge with emulated dark forced colours shows the white circles. The real Windows contrast theme is MT-2 on Rikke's machine. `test_programme_icons_stand_on_a_white_circle_in_forced_colours`.

- <a id="dw-28"></a>source_spec: `.docs/implementation-artifacts/spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md`
  summary: Epic 1 polish: change the link preview to `og:title` «Bryllupsinvitasjon» and `og:description` «Åpne lenken for å se den.» in `wedding/templates/wedding/components/link-preview.html`, `tests/test_guest_privacy.py` and the expected result of MT-8 and MT-10 in `docs/manual-test-plan.md`; note the change in the 1.4c spec. Still no names, date or place.
  evidence: high. Rikke's wording, 2026-11-21 (replaces «Invitasjon» / «En personlig invitasjon. Åpne lenken for å se den.»).
  triage (2026-11-29, DW-28): Routed for before local user testing · P2. [Story 1.4c](spec-1-4c-guest-pages-stay-private-headers-link-previews-and-logs.md).
  status: done 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): `og:title` «Bryllupsinvitasjon», `og:description` «Åpne lenken for å se den.»; `tests/test_guest_privacy.py`, MT-10's expected result and a note in the 1.4c spec.

## From Story 2.1 (2026-11-21)

- <a id="dw-29"></a>source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: Convert the three px breakpoints left in `static/css/site.css` (`max-width: 339.98px`, `299.98px` and `259.98px`, the Narrow widths section) to em, re-measured at the default text size and at 20px default text, in the Impeccable pass (Epic 1 retrospective action 8) or the next story that touches them. `tests/test_form_components.py` allows exactly these three; remove each from `PX_ALLOWED` as it is converted.
  evidence: medium. DESIGN.md › Narrow widths (rule of 2026-11-21) says every layout breakpoint is in em; Stories 1.5 to 1.7 each found a px breakpoint that broke at 20px default text.
  triage (2026-11-29, DW-29): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): `21.2487em`, `18.7487em`, `16.2487em`; the narrow gutters share the timeline's query; `PX_ALLOWED` is gone. Edge at 16px text: unchanged; at 20px: a 360px phone takes the small-phone gutter and stacks the topic rows; no sideways scroll at 180–360 px. DESIGN.md › Narrow widths note.

- source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: Story 4.3 (locked states after the deadline): add a README step and a manual-test row that reaches the closed page and the answered household's read-only answer view by hand.
  evidence: low. Blind review.
  status: done in Story 4.3; README and MT-103 describe setting the deadline two days back, checking both states and restoring the seed afterwards.

- source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: Stories 2.2–2.5: give the step registry (`wedding/rsvp/steps.py`) a `question` field so each step's heading lives in one place, and keep the yes/no values and summary texts next to the form they belong to.
  evidence: low. Blind review; step 1's question is hard-coded in `_render_step` today.
  status: done in Story 2.2 (`Step.question` in `wedding/rsvp/steps.py` is each step's `h1`; the yes/no values, choice labels, error lines and summary texts of steps 1 and 2 are in `wedding/rsvp/forms.py` next to `WhoIsComingForm` and `DaysForm`).

- <a id="dw-32"></a>source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: Story 4.4 (the couple's mount): test the non-guest branches of `_owner` and `_merged` in `wedding/rsvp/views.py` (first member as respondent, revision 0) when the form is mounted for the couple.
  evidence: low. Blind review; untested until a second mount exists.
  triage (2026-11-29, DW-32): Routed for when next extending admin RSVP tests · P3. [Story 4.4](spec-4-4-the-couple-fills-in-or-changes-any-household-s-answer.md).
  status (2026-12-04): still open, partly covered. The functions now live in `wedding/rsvp/views/common.py`. `tests/test_admin_rsvp.py` runs both non-guest branches (`test_the_couple_can_record_a_first_answer_through_the_shared_form` starts with no draft, and `test_couple_opens_the_prefilled_form_without_a_respondent_switch` checks the rendered `revisjon`), but no test asserts that the respondent is the first member.
  status (2026-12-04): done in [a follow-up](spec-7-4-placeholder-guard-and-4-4-first-member.md): `test_the_couples_new_draft_names_the_first_member_and_the_households_revision` (no draft: first member, the household's revision, here 3; a guest's own link names that guest; an existing draft is kept) and `test_the_couples_draft_of_an_answered_household_names_the_first_member` (a draft started from the stored answer) in `tests/test_admin_rsvp.py`. Both fail when `_owner` returns another member. A roster changed under an existing draft is not tested; spec-4-4 keeps it for when the draft logic changes.

- <a id="dw-33"></a>source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: Household editing: two members with the same name read the same in legends, error lines and the error summary. Warn or require distinct names when the couple adds a guest.
  evidence: low. Blind review; no seed household has duplicates.
  triage (2026-11-29, DW-33): Routed for before local user testing · P2. [Story 6.4](spec-6-4-add-and-edit-households.md).
  status (2026-12-04): done in [a follow-up](spec-6-4-same-name-in-one-household.md): the household form (add and edit) refuses a name that reads the same as an earlier person's (case, spaces, invisible characters and Unicode forms ignored) with «Navnet er likt navnet til person N. Skriv noe som skiller dem, for eksempel etternavnet.» on the later person. Rule `same_name_as_earlier` in `wedding/rules/households.py`; tests in `tests/test_households.py` (also the seed) and `tests/test_admin_household_edit.py`. Moving a guest is DW-111 (done 2026-12-04).

- <a id="dw-34"></a>source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: The Impeccable pass (Epic 1 retrospective action 8): map the RSVP form's raw px values in `static/css/site.css` to the spacing tokens where DESIGN.md allows.
  evidence: low. Blind review.
  triage (2026-11-29, DW-34): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): the raw `4px` margins and paddings in the RSVP form section are `--space-1`; values with no token (6, 18, 22, 26px), borders and radii stay.

- <a id="dw-35"></a>source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: The settings-editing story: validate `rsvp_deadline`; `date.max` makes `is_past_deadline` overflow on `deadline + 1 day` and every /svar/ address would give 500.
  evidence: low. Edge-case review; not reachable until the couple can edit the deadline.
  triage (2026-11-29, DW-35): Routed for before local user testing · P1. [Story 4.5](spec-4-5-the-couple-changes-the-deadline-prices-and-contact-details.md).
  status (2026-12-03): done in the [follow-up](spec-4-5-price-zero-phone-and-latest-deadline.md): `is_past_deadline` treats 9999-12-31 as never closing; `test_the_latest_date_as_deadline_keeps_settings_and_guest_pages_working` saves it and opens settings, Oversikt, the front page and the form.

- <a id="dw-36"></a>source_spec: `.docs/implementation-artifacts/spec-2-1-start-the-answer-who-is-coming.md`
  summary: The CSRF 403 re-render of a step is still a POST response, so the browser's Back to it asks for a resubmission (the invalid-«Fortsett» case was fixed with PRG in 2.1). Revisit if the usability test meets it.
  evidence: low. Found by the orchestrator in Edge; only after an expired token or blocked cookies.
  triage (2026-11-29, DW-36): Routed for only if user testing reproduces it · P3. [Story 2.1](spec-2-1-start-the-answer-who-is-coming.md).

## From Rikke's decisions (2026-11-23)

- <a id="dw-37"></a>source_spec: `.docs/planning-artifacts/epics.md` (Story 7.4)
  summary: Story 7.4: the placeholder test (a guest page with a square-bracket placeholder fails) must allow «[stilling]» in Vår historie (`guests/templates/guests/our_story.html`). Rikke's job title is not decided before the course submission, so the placeholder stays on purpose through submission. Allow exactly that one string on that one page, and fill it in, and remove the exception, once the title is decided.
  evidence: high. Rikke, 2026-11-23: «[Stilling] skal stå slik den er siden det ikke er bestemt enda. Blir ikke bestemt før innlevering.»
  triage (2026-11-29, DW-37): Routed for before hand-in · P2. [Story 7.4](spec-7-4-programme-and-practical-information.md).
  status (2026-12-14): done in [a follow-up](spec-7-4-placeholder-guard-and-4-4-first-member.md): `tests/test_guest_page_placeholders.py` opens every guest address for every guest (open and after the deadline, plus a 404 under a code), and reads every guest template's source outside comments, so states only a draft cookie or a POST shows are covered too. Rikke supplied the practical facts and her title, «Business Development Manager» in Volve; the page and mockup are updated and no placeholder exception remains. «[?]», «[…]» and «[...]» are caught too.

## From Story 2.2 (2026-11-23)

- source_spec: `.docs/implementation-artifacts/spec-2-2-which-days-each-person-comes.md`
  summary: Story 2.3: when step 2's answer changes, drop the later steps' `done` keys and the overnight/meal/hike choices that depended on a removed day (FR-75), in `_settled` (`wedding/rsvp/views.py`) and `normalise_answer`.
  evidence: low. Edge-case review; unreachable in 2.2 because the frames never mark a step done.
  status: done in Story 2.3 (`normalise_answer` drops stays and meals the days no longer allow; `handle_step` removes overnight, meals, allergies and hike from `done` when `present_days` changes).

- <a id="dw-39"></a>source_spec: `.docs/implementation-artifacts/spec-2-2-which-days-each-person-comes.md`
  summary: Story 7.4: align the step-2 day summaries in `DAYS` (`wedding/rsvp/steps.py`) with the final programme text, or test them against `programme.html` as the names and dates already are.
  evidence: low. Blind and intent-alignment review.
  triage (2026-11-29, DW-39): Routed for known facts before hand-in · P2. [Story 7.4](spec-7-4-programme-and-practical-information.md).

- source_spec: `.docs/implementation-artifacts/spec-2-2-which-days-each-person-comes.md`
  summary: Story 2.3: `rsvp/step.html` chooses its include and the `h1` id by branching on the step key; pass the include name and heading id from the view when the third step arrives.
  evidence: low. Blind review.
  status: done in Story 2.3 (`Step.fields_template` in the registry; the `h1` always has `id="sporsmal"`).

- <a id="dw-41"></a>source_spec: `.docs/implementation-artifacts/spec-2-2-which-days-each-person-comes.md`
  summary: Rikke: approve or change step 2's [forslag] texts and layout (day list, «Velg dagene for hver person», checkbox groups); run MT-27 locally to see it.
  evidence: low. Blind review; no rendered mockup covers step 2.
  status: avgjort av Claude 2026-11-23: kept unchanged, because they follow FR-14 og FR-70 and the form-step pattern in DESIGN.md, and nothing in the PRD or DESIGN.md contradicts them (goal-run rule, Rikke 2026-11-23).
  triage (2026-11-29, DW-41): Checked and closed. Existing decision retained and MT-27 already exercised the step; general copy validation remains in the pretest story. [Story 2.2](spec-2-2-which-days-each-person-comes.md).

- <a id="dw-42"></a>source_spec: `.docs/implementation-artifacts/spec-2-2-which-days-each-person-comes.md`
  summary: After step 2 the address keeps `#velg-dager` on the next step, because the browser carries the fragment through the redirect. Revisit if the usability test notices it.
  evidence: low. Found by the orchestrator in Edge (MT-27); nothing scrolls since no later page has that id.
  triage (2026-11-29, DW-42): Routed for only if user testing reproduces it · P3. [Story 2.2](spec-2-2-which-days-each-person-comes.md).

## From Story 2.3 (2026-11-23)

- <a id="dw-43"></a>source_spec: `.docs/implementation-artifacts/spec-2-3-overnight-stay-meals-and-the-running-total.md`
  summary: Story 4.5: with a cabin or meal price of 0 the pay note («hver gjest betaler selv») and the cabin lead («Begge nettene betales …») on steps 3–4 still say guests pay; adjust the texts together with the programme's price-0 entry.
  evidence: low. Blind review; no price is 0 until the couple can edit Settings in Story 4.5.
  triage (2026-11-29, DW-43): Routed for before local user testing · P1. [Story 2.3](spec-2-3-overnight-stay-meals-and-the-running-total.md).
  status (2026-12-03): done in the [follow-up](spec-4-5-price-zero-phone-and-latest-deadline.md): at cabin price 0 step 3's lead stops after the dates, and a step where every price is 0 gets «Dette dekker vi, i tillegg til lunsj og middag på bryllupsdagen.»; a step with any price keeps the pay note (`tests/test_rsvp_overnight_meals.py`).

## From Story 2.4 (2026-11-23)

- <a id="dw-44"></a>source_spec: `.docs/implementation-artifacts/spec-2-4-allergies-and-consent.md`
  summary: Story 7.1: add the «Personvern» link (FR-66) to the consent text on step 5 when the privacy page exists.
  evidence: decided in the spec; the page does not exist yet.
  triage (2026-11-29, DW-44): Checked and closed. `allergy_fields.html` uses the consent privacy button; `test_consent_button_saves_a_draft_and_opens_privacy_without_validating` asserts it. [Story 7.1](spec-7-1-the-privacy-page.md).
- source_spec: `.docs/implementation-artifacts/spec-2-4-allergies-and-consent.md`
  summary: Story 2.5: the check page shows the FR-28 warning with `not_saved` from `wedding/rules/allergies.py`.
  evidence: decided in the spec.
  status: done in Story 2.5 (wedding/rsvp/summary.py)
- <a id="dw-46"></a>source_spec: `.docs/implementation-artifacts/spec-2-4-allergies-and-consent.md`
  summary: Story 2.6b reads `CONSENT_TEXT_VERSION` and the draft's `cons`/`conf` when storing allergies; AD-18's «no consent Ja across a revision change» is enforced by the revision check of 2.6c/2.9.
  evidence: decided in the spec.
  status: storage done in Story 2.6b (wedding/services/answers.py); the «no consent Ja across a revision change» part done in Story 2.6c (wedding/rsvp/views.py clears `cons` and `conf` on a revision conflict). Covered by 2.6c + 2.9 (2026-11-26): Story 2.9 also clears `cons`, `conf` and `cv` when the household changed since the draft started (wedding/rsvp/draft.py `_cleaned`).
  triage (2026-11-29, DW-46): Checked and closed. The recorded revision handling and draft-cleanup coverage already settle this entry. [Story 2.6c](spec-2-6c-a-send-that-fails-or-repeats-is-safe.md).

- <a id="dw-47"></a>source_spec: `.docs/implementation-artifacts/spec-2-4-allergies-and-consent.md`
  summary: Story 7.1: the privacy page says that the answer in progress, including allergies a guest typed but did not consent to, lives only in the guest's own browser cookie until it is sent or expires (90 days).
  evidence: low. Blind review; AD-8 keeps everything entered in the draft and nothing is stored on the server.
  triage (2026-11-29, DW-47): Routed for before local user testing · P1. [Story 7.1](spec-7-1-the-privacy-page.md).
  status (2026-11-30): done in [spec-7-1-privacy-page-explains-the-draft.md](spec-7-1-privacy-page-explains-the-draft.md).

- <a id="dw-48"></a>source_spec: `.docs/implementation-artifacts/spec-2-4-allergies-and-consent.md`
  summary: Story 2.6b/2.6c: record which consent-text version the guest saw, so a version change between step 5 and sending is caught together with the revision check.
  evidence: low. Blind review; the draft holds no consent-text version today.
  status: moved to Story 2.6c (2026-11-24): it bumps the draft format once for both the total snapshot and the seen version; 2.6b records the version current at send. Done in Story 2.6c (wedding/rsvp/draft.py `cv`, wedding/services/answers.py `ConsentTextChanged`).
  triage (2026-11-29, DW-48): Checked and closed. `cv` and `ConsentTextChanged` implement the recorded change; no further work from this entry. [Story 2.6c](spec-2-6c-a-send-that-fails-or-repeats-is-safe.md).

## From Story 2.5 (2026-11-23)

- source_spec: `.docs/implementation-artifacts/spec-2-5-the-friday-hike-and-the-check-page.md`
  summary: Story 2.6a gives «Send svaret» its POST handler (the check page's POST only redirects back today), the «Sender …» busy state, and a friendly CSRF result on the check page (it shows the generic 403 page today). The check page must also store the total it showed in the draft (AD-8 snapshot), so a price change before sending is caught.
  evidence: decided in the spec.
  status: done in Story 2.6a for the POST handler, the busy state and the CSRF result; the total snapshot moved to Story 2.6c (see «From Story 2.6a»). The total snapshot done in Story 2.6c (wedding/rsvp/templates/rsvp/check.html hidden `sum`, not a draft field).

## From Story 2.6a (2026-11-24)

- source_spec: `.docs/implementation-artifacts/spec-2-6a-send-the-answer.md`
  summary: Story 2.6c stores the total the check page showed in the draft and compares it with the recalculated total at send (AD-7 «Price change before sending»), refusing with the check page and a notice when they differ. Moved from 2.6a: 2.6c owns that refusal, and writing the snapshot on the check page's GET would break AD-8's «written only on Fortsett or Velg».
  evidence: decided in the spec (Design Notes).
  status: done in Story 2.6c (wedding/services/answers.py `TotalChanged`), as a hidden form field instead of a draft field.

- source_spec: `.docs/implementation-artifacts/spec-2-6a-send-the-answer.md`
  summary: Story 2.6c: the «Sender …» button stays busy if the navigation is aborted (Esc or a network failure) or the send fails; reset it so the guest can try again.
  evidence: low. Edge Case Hunter and Blind review; a reload restores it today.
  status: done in Story 2.6c (static/js/rsvp-send.js sends with fetch and resets the button on a network failure).

## From Story 2.6b (2026-11-24)

- source_spec: `.docs/implementation-artifacts/spec-2-6b-allergies-are-stored-only-with-consent.md`
  summary: Story 2.6c: two concurrent first sends for one household can both create a guest's `Allergy` (or `PersonAnswer`) and the second fails with an IntegrityError; the submission id and revision check (or a row lock) should make the second send safe.
  evidence: Edge Case Hunter; `send_answer` takes no row lock.
  status: done in Story 2.6c (wedding/services/answers.py: the revision check refuses the second send; a same-id race is caught on the unique `Submission.key` and lands on the sent page, wedding/rsvp/views.py `_send`).

- <a id="dw-53"></a>source_spec: `.docs/implementation-artifacts/spec-2-6b-allergies-are-stored-only-with-consent.md`
  summary: The story that adds guest deletion (4.x/7.2): test that deleting the respondent sets other guests' `Consent.given_by` to null and keeps `given_by_name`, and that deleting a guest removes their `Allergy` and `Consent` rows (AD-4).
  evidence: Verification-gap review; no guest-deletion path exists yet.
  triage (2026-11-29, DW-53): Checked and closed. `tests/test_household_removals.py` checks respondent NULL, preserved giver name, and deletion of the removed guest’s Allergy and Consent. [Story 6.5](spec-6-5-remove-a-household-or-a-person.md).

## From Story 2.6c (2026-11-24)

- source_spec: `.docs/implementation-artifacts/spec-2-6c-a-send-that-fails-or-repeats-is-safe.md`
  summary: Story 4.2 (retargeted from 4.1 on 2026-11-27): on a revision conflict, show the guest «what differs» between their draft and the answer sent meanwhile (AD-9); 2.6c shows only who sent it and when.
  evidence: decided in the spec; it belongs with changing a sent answer.
  status: done in Story 4.2 (2026-11-27): `answer_differences` (wedding/rules/differences.py) and `conflict_notice` (wedding/rsvp/conflict.py); the notice is a warning with one line per difference.

- source_spec: `.docs/implementation-artifacts/spec-2-6c-a-send-that-fails-or-repeats-is-safe.md`
  summary: Story 2.6d: `seed_testdata` does not remove `Submission` rows, so they keep pointing at answers the seed deleted.
  evidence: Orchestrator, MT-45 database check; the Submission count grew across seeds.
  status: done in Story 2.6d (`wedding/services/testdata.py` deletes the test households' answer `Submission`s before the households; `tests/test_seed_testdata.py` checks 6 test submissions after a second run and that a real one survives).

- <a id="dw-56"></a>source_spec: `.docs/implementation-artifacts/spec-2-6c-a-send-that-fails-or-repeats-is-safe.md`
  summary: Stories 4.x: the conflict notice names the last sender and time; once a revision can be bumped by something other than a send (guest moves, overrides, withdrawals), it must not name a send as the cause.
  evidence: Edge Case Hunter; today only sends bump the revision.
  status: still open (2026-11-27): after Story 4.1 only sends bump the revision; decide at the first non-send bump (Story 4.4 or Epic 7).
  triage (2026-11-29, DW-56): Routed for before local user testing · P1. [Story 4.2](spec-4-2-no-answer-is-overwritten-without-anyone-seeing-it.md).
  status (2026-12-03): done in the [Story 4.2 follow-up](spec-4-2-conflict-cause-and-lost-cookie.md): `HouseholdAnswer.revision` records the revision a send produced; `conflict_notice` names the sender only while that is still the household's revision, otherwise «husstanden er endret etter at du begynte». Tests cover all five non-send services.

- <a id="dw-57"></a>source_spec: `.docs/implementation-artifacts/spec-2-6c-a-send-that-fails-or-repeats-is-safe.md`
  summary: Story 4.4: the couple's mount gets the generic conflict notice (`_changed_text` for non-guest actors); give it a fitting text and a test.
  evidence: Blind Hunter; the couple's mount does not exist yet.
  triage (2026-11-29, DW-57): Routed for before local user testing · P2. [Story 4.4](spec-4-4-the-couple-fills-in-or-changes-any-household-s-answer.md).
  status (2026-12-04): done, checked against the code. `_changed_text` no longer exists: since Story 4.2 (commit `ca25a28`, 2026-11-27) `conflict_notice` in `wedding/rsvp/conflict.py` takes the couple's `household` and gives the couple the same notice as a guest, naming the last sender, the time and the differences (the DW-56 rule applies to both). `test_the_couple_sees_the_latest_sender_and_differences` and `test_a_stale_household_object_is_re_read` in `tests/test_rsvp_conflict.py` cover the couple's actor, and the first test checks the couple's username is never shown.

- <a id="dw-58"></a>source_spec: `.docs/implementation-artifacts/spec-2-6c-a-send-that-fails-or-repeats-is-safe.md`
  summary: Stories 4.x/7.2: `Submission.object_id` is a plain integer; decide what happens to `Submission` rows when a `HouseholdAnswer` is deleted.
  evidence: Blind Hunter; no deletion path exists yet.
  triage (2026-11-29, DW-58): Routed for before local user testing · P1. [Story 6.5](spec-6-5-remove-a-household-or-a-person.md).
  status (2026-12-03): done in [spec-6-5-submissions-after-a-removal.md](spec-6-5-submissions-after-a-removal.md): answer and consent ids are deleted with the removed data, guard ids are kept, and the reset follows the same rule.

- <a id="dw-59"></a>source_spec: `.docs/implementation-artifacts/spec-2-6d-test-data-with-answers-and-a-real-browser-send.md`
  summary: Story 3.5: Synne's nut allergy and her «Ja» to consent are stored by the seed until Story 7.2 loads the withdrawal, so `expected.toml` (`nuts = 0`, `nothing_stored = 4`) holds only after it. 3.5's counts against `expected.toml` must load the withdrawal first or be ordered after 7.2.
  evidence: decided in the spec; `consent_withdrawn` is ignored by `seed_testdata` until Story 7.2.
  status: closed for 3.5 (2026-11-27): the fixture `seeded_with_synne_withdrawal` in `tests/conftest.py` applies the withdrawal, so 3.5's tests match `expected.toml` with no offset. Re-opened for Story 7.2: load the withdrawal in the seed and delete the fixture, `test_the_seed_alone_differs_from_expected_only_by_synne_until_7_2` and `SYNNE_UNTIL_7_2` in `tests/helpers.py` (with its uses in `test_admin_allergy_page.py`).
  triage (2026-11-29, DW-59): Routed for before course hand-in · P3. [Story 7.2](spec-7-2-withdraw-consent.md).
  status (2026-12-04): done. The README passage was corrected on 2026-11-30 (commit `069cce9`, PR #63): it says the seed contains Synne's withdrawal, her nut allergy is deleted, and `seed_testdata` matches `expected.toml` directly. Checked against `seed_testdata.py` (`withdraw_consent` for `consent_withdrawn`), `seed.toml` and `expected.toml` (`nuts = 0`, `has_allergies = 2`, `nothing_stored = 4`); `tests/test_expected_results.py` runs on the plain seed. The fixture `seeded_with_synne_withdrawal`, the pin test and `SYNNE_UNTIL_7_2` were removed in `f0b93f8` (Story 7.2, see DW-85). The story spec already ticked this item on 2026-11-30; only this entry and the triage row were stale. The manual test plan got a dated note for the Oversikt rows that still expected the offset. [Follow-up spec](spec-7-2-readme-seeded-consent-note.md).

- <a id="dw-60"></a>source_spec: `.docs/implementation-artifacts/spec-2-6d-test-data-with-answers-and-a-real-browser-send.md`
  summary: Stories 5.2 and 7.2: `reset_test_data` deletes only `kind=ANSWER` Submissions; widen it to the Submission kinds those stories add for test households, or they will be orphaned like the answer rows were before 2.6d.
  evidence: Blind Hunter and Edge Case Hunter, 2.6d review; `wedding/services/testdata.py`.
  triage (2026-11-29, DW-60): Checked and closed. `wedding/services/testdata.py` now cleans payment, void and withdrawal submission records. The distinct seed reset ordering finding stays in Story 5.2. [Story 2.6d](spec-2-6d-test-data-with-answers-and-a-real-browser-send.md).
  status (2026-12-03): the seed reset ordering finding is done in [spec-5-2-payment-confirmation-replay.md](spec-5-2-payment-confirmation-replay.md): the reset voids refunds before receipts, and `test_a_reseed_succeeds_after_a_fixture_receipt_was_replaced_under_its_refund` covers a corrected ledger.

- <a id="dw-61"></a>source_spec: `.docs/implementation-artifacts/spec-2-7-the-receipt-and-how-to-pay.md`
  summary: `_receipt` in `guests/views.py` calls `guest_balance(total, None)`, so the receipt and «Slik betaler du» always show the full total as owed; Story 5.1 («Jeg har betalt») must pass the household's reported amount there instead of None.
  evidence: certain, would be medium once 5.1 lands. No payment report exists before Story 5.1, so None is correct today; recorded only in the `_receipt` and `guest_balance` docstrings until now.
  triage (2026-11-29, DW-61): Checked and closed. Guest receipt money uses the current report via `guests/status_views.py`; `tests/test_payment_reports.py` and receipt tests cover this. [Story 5.1](spec-5-1-the-guest-reports-i-have-paid.md).

- source_spec: `.docs/implementation-artifacts/spec-2-8-the-household-s-status-on-the-invitation.md`
  summary: An answered household can still POST a send from an old draft (another tab or phone). GETs of every `/svar/` address redirect to `#status` (Story 2.8), but POSTs rely only on the Story 2.6c revision-conflict handling; Story 4.1 (change the answer) must decide how a re-send from a stale draft is guarded.
  evidence: medium, Blind Hunter, 2.8 review; `guests/views.py` `_rsvp` redirects GET/HEAD only.
  status: done in Story 4.1 (2026-11-27): a send needs a real cookie draft; without one `handle_step` writes nothing and sends the guest (303) to step 1; a stale cookie draft is still refused by the 2.6c revision check.

## From Story 2.9 (2026-11-26)

- source_spec: `.docs/implementation-artifacts/spec-2-9-an-interrupted-answer-is-kept-on-the-phone.md`
  summary: Story 4.1: an answered household's draft cookie gets no notice and no offer and is never deleted, also after the deadline (its form GETs go to `#status` first). 4.1 decides what happens to it when the form reopens for changing an answer (EXPERIENCE: offered with the conflict notice).
  evidence: decided in the spec (Never: answered household); `guests/views.py` `front_page` ignores the cookie when answered, and `_rsvp` redirects before the deadline check.
  status: done in Story 4.1 (2026-11-27): before the deadline the status block warns «Du har endringer som ikke er sendt ennå.» and the form offers the draft; after the deadline the front page deletes the cookie.
- <a id="dw-64"></a>source_spec: `.docs/implementation-artifacts/spec-2-9-an-interrupted-answer-is-kept-on-the-phone.md`
  summary: Check on a real phone and in Messenger's in-app browser that closing the app drops the session cookie `rsvp_visit`, so the Draft offer appears; if not, the guest lands on the step with all answers filled in.
  evidence: medium. Blind and intent-alignment review; Edge only simulated a restart by keeping cookies with expires > 0. Check on Rikke's devices (issues.md).
  triage (2026-11-29, DW-64): Routed for device check before user testing. [Story 2.9](spec-2-9-an-interrupted-answer-is-kept-on-the-phone.md).
  device check (2026-11-30, Rikke, iPhone): in Safari the Draft offer appears after closing the browser and opening the link again. In Messenger it does not: the page looks like a first visit, so the draft cookie is gone too, not only `rsvp_visit`. The app's logic works; the in-app browser does not keep cookies after Messenger is closed. Decision (Rikke, 2026-11-30): kept as a known limitation. The draft only helps in Safari and similar browsers; a guest who closes Messenger in the middle of an answer starts again. Storing drafts on the server was considered and not chosen, because it would break the rule that nothing is saved before the answer is sent (AD-8, PRD privacy). Revisit only if real guests run into it. Recorded in `docs/manual-test-plan.md`, section «Telefontest på ekte iPhone, 2026-11-30».
- source_spec: `.docs/implementation-artifacts/spec-2-9-an-interrupted-answer-is-kept-on-the-phone.md`
  summary: Story 4.1: tell the guest why «Ja, fortsett» opens step 1 with consent cleared after the household changed.
  evidence: low. Blind review; rare, needs a new text.
  status: done in Story 4.1 (2026-11-27): the Draft offer adds «Husstanden er endret siden du begynte. Du må se over svaret på nytt fra steg 1, og samtykke til å lagre allergier må gis på nytt.»
- <a id="dw-66"></a>source_spec: `.docs/implementation-artifacts/spec-2-9-an-interrupted-answer-is-kept-on-the-phone.md`
  summary: A CSRF failure on the Draft offer's POST shows the step with the CSRF notice instead of the offer again.
  evidence: low. Blind and edge-case review; expired token only, the guest can continue.
  triage (2026-11-29, DW-66): Routed for user-testing follow-up · P3. [Story 2.9](spec-2-9-an-interrupted-answer-is-kept-on-the-phone.md).

## From the Epic 2 retrospective (2026-11-26)

- <a id="dw-67"></a>source_spec: `.docs/implementation-artifacts/epic-2-retro-2026-11-26.md`
  summary: Story 4.4 (the couple's mount): before the form is mounted a second time, split `wedding/rsvp/views.py` (1,528 lines, 52 functions) into step handlers, send and draft offer, and move the receipt and status views out of `guests/views.py` (600 lines, was 245).
  evidence: S1 and S2 in the retrospective, measured with `ast` and `wc -l`.
  status: open.
  triage (2026-11-29, DW-67): Checked and closed. The shared RSVP handlers are now in `wedding/rsvp/views/`; receipt/status views are in `guests/status_views.py`. [Story 4.4](spec-4-4-the-couple-fills-in-or-changes-any-household-s-answer.md).

- <a id="dw-68"></a>source_spec: `.docs/implementation-artifacts/epic-2-retro-2026-11-26.md`
  summary: A polish story after Epic 2 and before the usability test: Impeccable `critique` and `audit` on the guest pages and the RSVP form (open since Epic 1 action 8), the three px breakpoints at `static/css/site.css:1704, 1727, 1733` converted to em, `min-height: 400px` at line 625 checked, raw px mapped to tokens where DESIGN.md allows. Anything Impeccable suggests that departs from DESIGN.md goes to Rikke first.
  evidence: S3, V1 and P4 in the retrospective.
  status: done 2026-12-04 in [the Impeccable critique and audit](spec-impeccable-critique-audit.md): 28 pages at 1280 and 360 px in Edge, axe-core, focus, overflow and the Impeccable detector. The findings are DW-89 to DW-106 below (routed to the pretest polish story, two questions for Rikke, four rejected). The narrow-width check found only DW-93; `min-height: 400px` is kept (a height condition from EXPERIENCE.md, checked at 390 and 500 px tall). The px breakpoints stay with DW-29 and the spacing tokens with DW-34.
  triage (2026-11-29, DW-68): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).

- source_spec: `.docs/implementation-artifacts/epic-2-retro-2026-11-26.md`
  summary: Tidy-up for the next story that touches them: rename `tests/test_send_answer.py` to `test_answers_service.py` and `tests/test_rsvp_send.py` to `test_rsvp_send_views.py`, and extend the Story 3.1 import test to cover `wedding.rsvp`.
  evidence: D2 and A1 in the retrospective.
  status: done in Story 3.1 (renamed `tests/test_answers_service.py` and `tests/test_rsvp_send_views.py`, docstrings rewritten by topic; the import test covers `wedding.rsvp`).

- source_spec: `.docs/implementation-artifacts/spec-3-1-the-couple-logs-in.md`
  summary: Show the helper's read-only line «Du kan se alt, men ikke endre noe.» (DESIGN.md) under the admin nav for the helper role. Story 3.2 is the first admin page with content a helper cannot change.
  evidence: Blind Hunter in the 3.1 review; `dashboard/templates/dashboard/admin_base.html` shows nothing role-specific.
  status: done in Story 3.2 (`dashboard/navigation.py` `frame()` gives `read_only` for the helper role, `admin_base.html` shows the line under the nav; `tests/test_admin_overview.py`).

- <a id="dw-71"></a>source_spec: `.docs/implementation-artifacts/spec-3-1-the-couple-logs-in.md`
  summary: Log failed logins on `/admin/logg-inn/` with the username masked, before go-live. The slowed state is Story 6.6, but until then the login has no brute-force protection or failure log (test data only until the site is live).
  evidence: Blind Hunter in the 3.1 review; the comment in `login.html` points to Story 6.6.
  status: open.
  triage (2026-11-29, DW-71): Routed for before local user testing · P1. [Story 6.6](spec-6-6-slow-down-repeated-login-attempts.md).
  status (2026-12-03): done in [spec-6-6-login-limits-hold-and-failures-are-logged.md](spec-6-6-login-limits-hold-and-failures-are-logged.md); production collection and retention stay with the hosting story.

- source_spec: `.docs/implementation-artifacts/spec-3-2-answer-progress-and-the-summary.md`
  summary: Story 3.3 makes every count above 0 a link to the people behind it (the id tuples from `wedding/rules/summary.py`); Story 3.4 sets the address of «Se hva alle har svart», which is plain text until then.
  evidence: Story 3.2 shows every count and «Se hva alle har svart» as plain text, since the lists page does not exist (no dead link).
  status: done in Story 3.3 (every count above 0 links to `/admin/tall/<slug>/`) and Story 3.4 («Se hva alle har svart» links to `/admin/gjester/`, `tests/test_admin_overview.py`).

- source_spec: `.docs/implementation-artifacts/spec-3-2-answer-progress-and-the-summary.md`
  summary: `dashboard.access.admin_actor` is no longer used by any view (Oversikt used it only for the username, which Story 3.2 dropped). Remove it or use it in the first admin write (Epic 4 or 5).
  evidence: `grep admin_actor dashboard` finds only its definition.
  status: done in Story 3.2 (removed from `dashboard/access.py`; the first admin write builds its `AdminActor` where it needs one).

- <a id="dw-74"></a>source_spec: `.docs/implementation-artifacts/spec-3-2-answer-progress-and-the-summary.md`
  summary: `payment_status` gives `not_paid` when refunded exceeds received (negative net), and the Betaling panel is tested only with received and refunded 0.
  evidence: Edge Case Hunter and Blind Hunter in the 3.2 review; `dashboard/overview.py` passes 0 until payments exist.
  status: open. Story 5.2 owns the rule's real inputs and the tests with amounts.
  triage (2026-11-29, DW-74): Routed for when next editing payment rules · P3. [Story 5.3](spec-5-3-payment-status-and-the-payments-list.md).
  status (2026-12-03): done in [spec-5-2-payment-confirmation-replay.md](spec-5-2-payment-confirmation-replay.md). The state cannot be stored (`register_payment` refuses a refund above received, `void_payment` refuses an undo that would leave one; `tests/test_registered_payments.py`), and the Betaling panel has real amounts (`tests/test_admin_payments.py`, `tests/test_expected_results.py`). Two rows in `tests/test_payment_rules.py` pin the pure rule's `not_paid` fallback for refunded above received, also with total 0.

- <a id="dw-75"></a>source_spec: `.docs/implementation-artifacts/spec-3-2-answer-progress-and-the-summary.md`
  summary: Unknown allergy or meal keys in stored data would raise `ValueError` and give a 500 on Oversikt.
  evidence: Blind Hunter in the 3.2 review; `meal_eaters` and `allergy_category_ids` raise on unknown keys.
  status: open. Values are validated at send; add a fallback only if Story 6.x finds a way for bad data to get in.
  triage (2026-11-29, DW-75): Checked and closed. `PersonAnswer` and `Allergy` use fixed columns and admin selectors produce only registered keys. Epic 6 adds no path to unknown keys. No fallback needed for this entry. [Story 3.2](spec-3-2-answer-progress-and-the-summary.md).

- <a id="dw-76"></a>source_spec: `.docs/implementation-artifacts/spec-3-2-answer-progress-and-the-summary.md`
  summary: `frame()` and the error handler's override of `read_only` is awkward, and the muted italic «Se hva alle har svart» note has unchecked contrast.
  evidence: Blind Hunter in the 3.2 review.
  status: open. Tidy when Story 6.1 builds the admin nav; contrast in the Impeccable polish story.
  triage (2026-11-29, DW-76): Routed for when next editing admin framing · P3. [Story 6.1](spec-6-1-helpers-see-everything-and-change-nothing.md).
  status (2026-12-04): closed without code in [the DW-33 follow-up](spec-6-4-same-name-in-one-household.md). The override in `dashboard/errors.py` `_frame` is one line whose docstring says why (the helper's read-only line belongs to working pages); a parameter on `frame()` would be API for one caller. `test_the_helper_line_is_not_on_the_login_page_or_error_pages` in `tests/test_admin_overview.py` pins it. The note is now an underlined, upright link in `ink-muted` (5.50:1 on `panel-cream`, measured in DW-81; `tests/test_admin_overview.py` pins the link), and `overview/_progress.html`'s stale comment is fixed.

- <a id="dw-77"></a>source_spec: `.docs/implementation-artifacts/spec-3-3-every-count-opens-the-people-behind-it.md`
  summary: Count-page headings read «Betaling: Delbetalt: 0 husstander» and «Fjelltur: vil gå: 3 personer» (double colon); the wording is `[forslag]`.
  evidence: Blind Hunter and Edge Case Hunter in the 3.3 review; seen in MT-76.
  status: open (Impeccable polish story, epic 2 retro item 11).
  triage (2026-11-29, DW-77): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): `count_heading()` puts « · » before the number when the title has a colon: «Betaling: Delbetalt · 0 husstander», «Fjelltur: vil gå · 3 personer»; `test_count_headings_have_one_colon`.

- source_spec: `.docs/implementation-artifacts/spec-3-3-every-count-opens-the-people-behind-it.md`
  summary: `tests/test_admin_count_page.py` imports `HELPER_LINE`, `log_in_as` and `SYNNE_UNTIL_7_2` from other test modules; move them to `tests/helpers.py`.
  evidence: Blind Hunter in the 3.3 review.
  status: done in Story 3.4 (the three now live in `tests/helpers.py`).

- <a id="dw-79"></a>source_spec: `.docs/implementation-artifacts/spec-3-3-every-count-opens-the-people-behind-it.md`
  summary: Household rows on the count page do not link to the household page A6.
  evidence: Blind Hunter in the 3.3 review; A6 is built in Story 6.3, not 3.4.
  status: re-opened for Story 6.3. Story 3.4 made the household rows on A3 (and every Gjester row, `id="husstand-<id>"`) link to the Gjester row; Story 6.3 must point both at the real household page A6 and drop the anchors if unused.
  triage (2026-11-29, DW-79): Checked and closed. Both count and guest list names link to the household page. Keep the original fragment for RSVP return links and repair its desktop target in Story 8.5. [Story 6.3](spec-6-3-find-a-guest-and-copy-their-link.md).

- <a id="dw-80"></a>source_spec: `.docs/implementation-artifacts/spec-3-3-every-count-opens-the-people-behind-it.md`
  summary: The README status paragraph keeps growing with every story.
  evidence: Blind Hunter in the 3.3 review (also 3.2).
  status: done 2026-12-04 in [a follow-up](spec-1-1-readme-matches-ci.md). The status block no longer grows per story (it links sprint status, deferred work and issues instead), and the «Svarskjemaet» paragraph (about 1 000 words) is a short list of the six steps with story numbers and links to EXPERIENCE.md, epics.md and the manual test plan. The README install command is now `uv sync --locked` like CI, and the four SQLite skips are explained. Checked from a fresh GitHub clone (MT-1, 1.1 row of 2026-12-04).
  triage (2026-11-29, DW-80): Routed for before course hand-in · P2. [Story 1.1](spec-1-1-runnable-project-with-one-command-for-tests-and-checks.md).

- <a id="dw-81"></a>source_spec: `.docs/implementation-artifacts/spec-3-4-the-overview-of-every-household-and-the-allergy-list.md`
  summary: No `:target` highlight when a household link lands on a Gjester row; «Allergilisten» on Gjester reuses the `count-back` class of the back link.
  evidence: Blind Hunter and Edge Case Hunter in the 3.4 review.
  status: open (Impeccable polish story, epic 2 retro item 11).
  triage (2026-11-29, DW-81): Routed for before local user testing · P2. [pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 2](spec-pretest-polish-counts-breakpoints-preview-contrast.md): `:target` marks the phone row (4px green-dark bar, field surface; outline in forced colours); `admin-row-target.js` scrolls to and marks the table row on a PC and focuses it (Edge at 1280: the row is in view, Tab goes to its first link); after a save the «Svaret er lagret.» notice keeps focus, and the row is still scrolled into view and marked. «Legg til husstand» and «Allergilisten» use `admin-link`. Muted note contrast is already in DESIGN.md › Contrast pairs.

- <a id="dw-82"></a>source_spec: `.docs/implementation-artifacts/spec-3-4-the-overview-of-every-household-and-the-allergy-list.md`
  summary: The allergy list has no print view, sort by name or export for Hardingasete.
  evidence: Blind Hunter in the 3.4 review; the list is in guest id order.
  status: open (Epic 7 decides how the list reaches the caterer).
  triage (2026-11-29, DW-82): Routed for before sharing real data · P1. [Story 7.1](spec-7-1-the-privacy-page.md).

- <a id="dw-83"></a>source_spec: `.docs/implementation-artifacts/spec-3-4-the-overview-of-every-household-and-the-allergy-list.md`
  summary: A household with no guests is missing from Gjester; Story 6.3 must also repoint the `husstand-<id>` links to A6.
  evidence: Edge Case Hunter and Blind Hunter in the 3.4 review.
  status: open (Story 6.3).
  triage (2026-11-29, DW-83): Checked and closed. Normal household writes preserve at least one member, and direct A6 links exist. See Story 8.5 for the separate desktop fragment issue. [Story 6.3](spec-6-3-find-a-guest-and-copy-their-link.md).

- <a id="dw-84"></a>source_spec: `.docs/implementation-artifacts/spec-3-5-tests-prove-the-numbers-match-the-expected-results-list.md`
  summary: `guest_id` and the `seed.toml` load are still duplicated between `tests/test_expected_results.py`, `tests/test_overview.py` and `tests/test_admin_allergy_page.py`.
  evidence: Blind Hunter in the 3.5 review.
  status: open (move to `tests/helpers.py` the next time one of those files is touched).
  triage (2026-11-29, DW-84): Routed for when next editing these tests · P3. [Story 3.5](spec-3-5-tests-prove-the-numbers-match-the-expected-results-list.md).
  status (2026-12-04): done in [a follow-up](spec-3-5-shared-seed-fixtures.md). `load_seed()`, `SEED_FILE`, `EXPECTED_FILE` and `guest_id()` are in `tests/helpers.py`; no test module except `tests/helpers.py` reads `seed.toml` or `expected.toml` itself (13 modules changed, wider than the three named here), and `guest_id` has one definition, which now fails with the key unless exactly one guest matches. Lookups that differ in behaviour stay local, as the 3.5 follow-up asks: `household_id` in `test_expected_results.py`, `_household_id` (`name__iexact`) in `test_admin_payments.py` and the three `_get` helpers (DW-25). The app keeps its own `SEED_PATH`, so the tests read the file independently of the code they test. Same result before and after: 2124 passed, 4 skipped.

- <a id="dw-85"></a>source_spec: `.docs/implementation-artifacts/spec-3-5-tests-prove-the-numbers-match-the-expected-results-list.md`
  summary: Story 7.2: when the seed loads Synne's withdrawal, check that the state it stores equals the fixture's `Consent.WITHDRAWN` row (and whether `Allergy` rows are deleted), then delete `seeded_with_synne_withdrawal`, the seed-alone pin test and `SYNNE_UNTIL_7_2`.
  evidence: Blind Hunter in the 3.5 review; the fixture inserts the event directly because no withdrawal flow exists before 7.2.
  status: open (Story 7.2).
  triage (2026-11-29, DW-85): Checked and closed. `seed_testdata` now calls `withdraw_consent` and `test_seed_testdata.py` checks the event and allergy removal. The interim fixture, pin and constant are gone. [Story 7.2](spec-7-2-withdraw-consent.md).

## From Story 4.1 (2026-11-27)

- source_spec: `.docs/implementation-artifacts/spec-4-1-see-or-change-the-answer-before-the-deadline.md`
  summary: Story 4.2: a form opened before another member's send, then continued with no cookie draft, is seeded at the newer revision, so its first step overwrites the other member's change with no conflict notice (AD-9).
  evidence: medium, Blind Hunter, 4.1 review; `seeded_draft` takes `household.revision` at the first POST. The stale revision has to travel with the opened form for the 2.6c check to fire.
  status: done in Story 4.2 (2026-11-27): the seeded form carries a hidden `revisjon`; `opened_at` (wedding/rsvp/change.py) starts a cookie-less first POST at it, so the 2.6c check fires at send.

## From Story 4.2 (2026-11-27)

- <a id="dw-87"></a>source_spec: `.docs/implementation-artifacts/spec-4-2-no-answer-is-overwritten-without-anyone-seeing-it.md`
  summary: A step form rendered from a cookie draft carries no `revisjon`; if the cookie is lost before the next POST the form is seeded at the newest revision and another member's newer answer can be overwritten without a notice.
  evidence: low, Edge Case Hunter, 4.2 review; narrower than the 4.1 hole. Render `revisjon` = `draft.rev` on every step if it shows up in the usability test.
  status: done 2026-12-03 in the [Story 4.2 follow-up](spec-4-2-conflict-cause-and-lost-cookie.md): every step with a draft renders `revisjon` = `draft.rev`, also after a CSRF failure; a two-client test loses the cookie mid-form and the send is refused.
  triage (2026-11-29, DW-87): Routed for before local user testing · P1. [Story 4.2](spec-4-2-no-answer-is-overwritten-without-anyone-seeing-it.md).

## Plan note (2026-11-27)

- See the [pretest polish story](spec-pretest-polish.md). A polish story is planned after epic 4/5, before the usability test (Rikke, 2026-11-27: «ja»): Impeccable `critique` and `audit` on the guest and admin pages, the double-colon headings, the `:target` highlight, muted-note contrast, and the px breakpoints in site.css.
- <a id="dw-88"></a>source_spec: `.docs/planning-artifacts/epics.md` (Story 7.4)
  summary: The final programme and practical copy still await confirmed schedule, travel and address details in `programmet-og-praktisk.md`.
  evidence: The source is marked draft and leaves ceremony time, venue street address and transport unanswered. The fallback for unconfirmed times begins on 10 December 2026.
  triage (2026-11-29, DW-88): Routed for when content is confirmed · P2. [Story 7.4](spec-7-4-programme-and-practical-information.md).
  status (2026-12-14): done. Practical details and Rikke's confirmed title, «Business Development Manager» in Volve, are now on the guest pages; no visible placeholders remain.

- source_spec: `.docs/implementation-artifacts/spec-7-2-confirm-withdrawal-dialog.md`
  summary: The withdrawal dialog's approved wording «Kjøkkenet får ikke vite om dem» contradicts the privacy page («Har kjøkkenet allerede fått dem, ber vi kjøkkenet om å slette dem også») once allergy data has gone to Hardingasete; Rikke should choose one wording before any handoff.
  evidence: Review pass 1 of the 7.2 follow-up (2026-11-30). EXPERIENCE.md › Consent & Privacy has the dialog text, and `guests/templates/guests/privacy_page.html` has the 7.1 text. Tied to DW-82 (the minimum data the kitchen gets).
  status (2026-12-05, [spec](spec-rikkes-decisions-2026-12-05.md)): done. Rikke chose «Dersom kjøkkenet allerede har fått dem, ber vi kjøkkenet slette dem også.», which matches the privacy page.

- source_spec: `.docs/implementation-artifacts/spec-7-2-confirm-withdrawal-dialog.md`
  summary: MT-125 (the withdrawal dialog) was run only by the AI agent in Edge at 360 × 560. A PC width, forced colours, a screen reader reading the alertdialog, and a run by a person remain.
  evidence: Review pass 1 of the 7.2 follow-up (2026-11-30). Belongs with the device and screen-reader checks in `spec-pretest-polish.md`.

- source_spec: `.docs/implementation-artifacts/spec-7-3-no-silent-loss-from-the-form.md`
  summary: The `pagehide` beacon in `rsvp-leave.js` does not abort an autosave `fetch` that is still in flight, so if the older request's response is processed after the beacon, the draft cookie could end up with the older snapshot.
  evidence: maybe-false, would be medium. Found by Blind Hunter and Edge Case Hunter in the 7.3 follow-up review (2026-11-30). It is unclear whether browsers apply `Set-Cookie` from a fetch that is cancelled by navigation. Settle it with a Playwright run that throttles the network, changes a field, waits 250 ms and then reloads at once. If the stale value comes back, abort the in-flight controller before sending the beacon.

## From the Story 6.6 follow-up (2026-12-03)

- source_spec: `.docs/implementation-artifacts/spec-6-6-login-limits-hold-and-failures-are-logged.md`
  summary: Hosting story: on PostgreSQL the limiter's count-then-insert in `wedding/services/rate_limits.py` is not serialised (READ COMMITTED), so parallel workers can push a scope past its share and let Django cull live locks. Take a lock (for example `pg_advisory_xact_lock` or `SELECT … FOR UPDATE` on a row) in `_reserve`, or keep SQLite.
  evidence: Blind Hunter in the follow-up review; correct on SQLite's IMMEDIATE transactions.
  status (2026-12-03): done in [spec-6-6-login-limits-lock-on-postgresql.md](spec-6-6-login-limits-lock-on-postgresql.md).

- source_spec: `.docs/implementation-artifacts/spec-6-6-login-limits-hold-and-failures-are-logged.md`
  summary: Hosting story: every refused admin login writes a WARNING (and a full store an ERROR), so an attacker can make the log large. Set log volume limits and retention together with the hosting story's log item, or log only the first refusal per key per window.
  evidence: Blind Hunter in the follow-up review; harmless on a local machine.
  status (2026-12-03): volume done in [spec-6-6-log-volume-is-bounded.md](spec-6-6-log-volume-is-bounded.md); retention stays with the hosting story's log task.

- source_spec: `.docs/implementation-artifacts/spec-6-5-submissions-after-a-removal.md`
  summary: A re-send of a household's answer that commits while the couple removes that household could leave an `ANSWER` id pointing at nothing, since `send_answer` does not lock the household row.
  evidence: maybe-false, would be medium. Edge Case Hunter, DW-58 review. Settled by a PostgreSQL test that runs `send_answer` and `remove_invitation` in two connections at once; the next reseed's sweep removes any such id meanwhile.

- source_spec: `.docs/implementation-artifacts/spec-4-2-conflict-cause-and-lost-cookie.md`
  summary: `send_answer` reads the household revision, compares it, and then raises it with an unconditional `F("revision") + 1`; a non-send change that commits between the check and the update is not caught, so the send overwrites without a notice (AD-9).
  evidence: maybe-false, would be medium. Blind Hunter, 4.2 follow-up review. The race predates this change and the blame rule stays right (the stored revision is still the last change). Settled by a PostgreSQL test with two connections; the likely fix is `filter(pk=…, revision=revision).update(…)` and `RevisionConflict` when no row changes.

## From the Story 4.5 stale-preview follow-up (2026-12-03)

- source_spec: `.docs/implementation-artifacts/spec-4-5-stale-settings-preview.md`
  summary: On PostgreSQL a guest's `send_answer` reads `Settings` and checks the shown total at the old prices before it waits on the household row that a settings confirmation has locked; when the new prices commit, the send continues and stores an answer checked against prices that are no longer stored, outside the count the couple confirmed. A household created and answered after the lock is the same gap.
  evidence: maybe-false, would be medium. Edge Case Hunter in the follow-up review; older than the follow-up (Story 8.4's lock). Settled by a PostgreSQL test with two connections; the likely fix is to read the settings row `FOR SHARE` (or lock the household first) in `send_answer` so the total check and the price save are ordered.

## From the Story 5.2 confirmation-replay follow-up (2026-12-03)

- source_spec: `.docs/implementation-artifacts/spec-5-2-payment-confirmation-replay.md`
  summary: Pretest polish story: the payment registration and the undo of an older payment use server confirmation pages only; add the planned tier-2 dialog with safe focus, Escape and focus back to the trigger (EXPERIENCE «Protection tiers»), a visible «Avbryt» and the projected status on the older-undo page, and extend MT-107 to the JavaScript path.
  evidence: 5.2 acceptance review P2 «Complete the tier-2 interaction»; `dashboard/templates/dashboard/payment_confirm.html` and `payment_undo_confirm.html` have no dialog. Design and device work, not part of the replay fix. [Pretest polish story](spec-pretest-polish.md).
  status (2026-12-04): done in [pretest polish, part 3](spec-pretest-polish-tier-2-dialogs.md). Both confirmations open as a modal alertdialog with JavaScript (`static/js/admin-confirm-dialog.js`) and stay pages of their own without it; «Avbryt», Escape and the backdrop return focus to «Se over» or to that row's «Angre registreringen»; the older-undo page has «Avbryt» and the status after the undo; the result notice has focus. `tests/test_admin_confirm_dialogs.py`; MT-131 extends MT-107 to the JavaScript path. A screen reader on Rikke's devices is not checked.

- source_spec: `.docs/implementation-artifacts/spec-5-2-payment-confirmation-replay.md`
  summary: The payment confirmation compares the shown consequence before `register_payment_once` takes the household lock, so a payment, answer or price change that commits in that window is saved under the old projected numbers; the refund rule itself is still checked under the lock.
  evidence: maybe-false, would be low to medium. Edge Case Hunter in the follow-up review. The settings confirmation (Story 4.5/8.4) has the same shape. Settled by a PostgreSQL test with two connections; the fix would pass the shown values into the service and compare them after the lock.

## From the Story 8.1/6.2 move follow-up (2026-12-03)

- source_spec: `.docs/implementation-artifacts/spec-8-1-6-2-move-replay-and-follow-up.md`
  summary: Pretest polish story: moving a guest uses a full-page tier-2 confirmation (focus on «Avbryt» at open, «Avbryt» back to `#flytt-<id>`, focused result notice); add the planned JavaScript dialog with Escape and focus trapped (EXPERIENCE «Protection tiers», epic-8 context) together with the payment confirmations above.
  evidence: 8.1 code review P2 «confirmation accessibility». The focus parts are done and checked in Edge (MT-127); only the dialog form is left, which is design work shared with the 5.2 entry above. [Pretest polish story](spec-pretest-polish.md).
  status (2026-12-04): done in [pretest polish, part 3](spec-pretest-polish-tier-2-dialogs.md), with the same script: the confirmation step is a modal alertdialog, Escape and «Avbryt» go back to `#flytt-<id>` with focus on the link (MT-131).

## From the Impeccable critique and audit (2026-12-04)

- <a id="dw-89"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Guest payment page `/svar/betal/`: the radio group «Hvordan betalte du?» has a bare `<label>` without `for` instead of a `fieldset` with the question as `legend`, so a screen reader does not hear the question with «Vipps» and «Bank» (WCAG 1.3.1; EXPERIENCE.md › Choice control).
  evidence: I-01. `wedding/rsvp/templates/rsvp/pay.html` renders `{{ field.label_tag }}` for every field; the served HTML has `<label>Hvordan betalte du?</label>`.
  triage (2026-12-04, DW-89): Routed for before local user testing · P1. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): the method question is the `legend` of a borderless fieldset; `test_payment_form_uses_a_fieldset_choice_rows_and_text_fields`.

- <a id="dw-90"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Guest payment page: the two radios are native 13 × 13 px browser controls, not DESIGN.md's choice control (26px box, ink border, green-dark mark, ≥ 44px row) used everywhere else in the form.
  evidence: I-02. `static/css/site.css` styles only `input[type="text"]` inside `.payment-report-form`; measured in Edge.
  triage (2026-12-04, DW-90): Routed for before local user testing · P2. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): «Vipps» and «Bank» are `.choice` rows (26px, ≥ 44px row) like the rest of the form; same test.

- <a id="dw-91"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Guest payment page: labels carry Django's colon suffix («Beløp du har betalt:», «Hvem betalte? (valgfritt):», doubled punctuation); no other form has it. Set `label_suffix=""`.
  evidence: I-03. Served HTML; `wedding/rsvp/payment_forms.py` sets no `label_suffix`.
  triage (2026-12-04, DW-91): Routed for before local user testing · P2. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): `label_suffix=""` on the form and hand-rendered labels; `test_payment_form_labels_have_no_colon` and the page test.

- <a id="dw-92"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Guest payment page: the amount field has no `inputmode="numeric"`, so a phone opens the letter keyboard; the couple's amount field has it.
  evidence: I-04. `dashboard/forms.py:129` versus `wedding/rsvp/payment_forms.py`.
  triage (2026-12-04, DW-92): Routed for before local user testing · P2. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): `inputmode="numeric"` on the amount widget; same test.

- <a id="dw-93"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Guest payment page at 180 CSS px (200 % zoom on a phone, NFR-5): «Oppdater betalingsopplysningene» runs outside its button and the page scrolls 4px sideways. Let the button text break (for example `overflow-wrap`/`hyphens` with `lang="nb"`) without changing the wording.
  evidence: I-05. Playwright in Edge at 180 × 600: `scrollWidth − clientWidth` = 4, screenshot; 0 on five other guest pages.
  triage (2026-12-04, DW-93): Routed for before local user testing · P2. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): `.button` has `overflow-wrap: anywhere`; Edge at 180 × 600: `scrollWidth − clientWidth` 4 → 0; `test_a_long_word_breaks_inside_a_button`.

- <a id="dw-94"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Admin Innstillinger: inside «Svarfrist» (`type="date"`) Tab moves between day, month and year in Edge, and after the first move `:focus-visible` no longer matches, so the focus ring disappears (WCAG 2.4.7). Draw the ring on `:focus` for text-entry fields, or with `:focus-within`.
  evidence: I-06. `static/css/site.css:344` draws the ring only on `:focus-visible`; Playwright read `focus-visible true, solid` and then `false, none` on the same field.
  triage (2026-12-04, DW-94): Routed for before local user testing · P2. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): date and time fields also ring on `:focus-within` (`:focus` did not match inside the date parts in Edge either); Playwright in Edge: `outlineStyle` `none` → `solid` on the second Tab stop; DESIGN.md › Focus ring note; `test_focus_ring_on_focus_and_press_in_the_surface_colour`.

- <a id="dw-95"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Guest payment page: «Du kan nå trygt lukke invitasjonen.» stands under the payment report form even before the guest has reported anything. Show it only where it is true, or move it; read any new wording with Rikke.
  evidence: I-07. `pay.html` prints it unconditionally.
  triage (2026-12-04, DW-95): Routed for before local user testing · P3. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): the closing line shows only when a report exists, no new wording; `test_closing_line_shows_only_after_a_report`.

- <a id="dw-96"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Receipt `/svar/sendt/`: the «Trekk samtykket for …» buttons sit straight under the payment lines with no heading or gap. Give them their own group; a heading is guest copy and is read with Rikke.
  evidence: I-08. Screenshot at 360 px.
  triage (2026-12-04, DW-96): Routed for before local user testing · P3. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): the withdrawal buttons are a spaced group (`space-4` above, `space-3` between) without a new heading; the closing and back lines also got their intended space back (`.form-sheet p` had zeroed them); `test_the_withdrawal_buttons_are_their_own_group_on_the_receipt`.

- <a id="dw-97"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Admin Gjester and Betalinger at ≥ 60em: the page widens to 72rem (Story 8.5) but the nav bar stays in the 480px column, so the nav and the title start at different places. Let the nav follow the page width.
  evidence: I-09. Screenshots at 1280 px.
  triage (2026-12-04, DW-97): Routed for before local user testing · P3. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): at ≥ 60em the nav and the read-only line follow `.admin-main--wide-list` through `:has()`; `test_the_admin_nav_follows_the_wide_list_pages`, screenshot at 1280.

- <a id="dw-98"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Admin household page: «Lag ny lenke til …» sits flush under «Kopier lenke» with no gap.
  evidence: I-10. Screenshot at 360 px.
  triage (2026-12-04, DW-98): Routed for before local user testing · P3. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): `space-2` above «Lag ny lenke til …»; `test_admin_household_details.py` checks the markup and the rule.

- <a id="dw-99"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: One-word last lines (19) on `/`, Program, Praktisk, Personvern, the allergy step, the check page and the receipt. Add `text-wrap: pretty` to body text; it changes no type, colour or spacing.
  evidence: I-11. Impeccable detector `straggler`; only `site.css:996` uses `text-wrap` today.
  triage (2026-12-04, DW-99): Routed for before local user testing · P3. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): `text-wrap: pretty` on `p`, `li`, `dt`, `dd`; `test_body_text_avoids_one_word_last_lines`.

- <a id="dw-100"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: `/stil/` shows colours, type, buttons, paper and notices but not the text field, choice control, status tag, admin panel or dialog, so those components cannot be checked on the style sample.
  evidence: I-12. Screenshot of `/stil/`.
  triage (2026-12-04, DW-100): Routed for before local user testing · P3. [Pretest polish story](spec-pretest-polish.md).
  status: done 2026-12-04 in the [pretest polish, part 1](spec-pretest-polish-payment-form-and-focus.md): `/stil/` has «Skjema» (text field, error, radio, checkbox) and «Administrasjon» (panel, both status tags, both dialogs shown open in the flow); `test_style_sample_shows_the_form_admin_and_dialog_components`.

- <a id="dw-101"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Allergy step: a household of four gets four sets of 8 checkboxes, a note, consent and a confirmation. Proposal: hide the categories for a person while «Ingen allergier eller matbehov» is ticked.
  evidence: I-13. 4,100px tall at 360 px for three people. It changes the step's behaviour in EXPERIENCE.md, so it is Rikke's choice.
  triage (2026-12-04, DW-101): Question for Rikke in `.logs/rikke/issues.md`; not built until she answers.
  status (2026-12-05, [spec](spec-rikkes-decisions-2026-12-05.md)): done. Rikke said yes; rsvp-allergies.js hides the or-line and categories while «Ingen …» is ticked (MT-134).

- <a id="dw-102"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Admin Gjester on a PC: the primary «Søk» button fills the 72rem panel (about 1100px). Proposal: put it beside the field at its natural width at ≥ 60em.
  evidence: I-14. Screenshot at 1280 px. A change to the button component on PC, so it is Rikke's choice.
  triage (2026-12-04, DW-102): Question for Rikke in `.logs/rikke/issues.md`; not built until she answers.
  status (2026-12-05, [spec](spec-rikkes-decisions-2026-12-05.md)): done. Rikke left it to Claude; «Søk» sits beside the field at natural width from 60em (MT-135).

- <a id="dw-103"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Detector `wide-tracking`: `letter-spacing: 0.08em` on `.hero__place`.
  evidence: I-15.
  triage (2026-12-04, DW-103): Rejected: DESIGN.md › Typography pins small capitals with this spacing for the hero date and place; the brief wins.
  note (2026-12-05, [spec](spec-rikkes-decisions-2026-12-05.md)): below 22.5em the place line now takes 0.05em so it fits a 320px phone (MT-11); 0.08em stays from 22.5em up.

- <a id="dw-104"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Praktisk: «Området rundt» showed an empty lace frame in a full-page screenshot.
  evidence: I-16.
  triage (2026-12-04, DW-104): Rejected: a screenshot artefact of `loading="lazy"`; scrolled to `#omradet`, `sted-omradet.jpg` loads with `naturalWidth` 440.

- <a id="dw-105"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Admin Oversikt: the link «8» (Senger totalt) is 9 × 44 px, under 24px wide.
  evidence: I-17.
  triage (2026-12-04, DW-105): Rejected: WCAG 2.5.8's spacing exception applies (no other target within 24px) and the height is 44px.

- <a id="dw-106"></a>source_spec: `.docs/implementation-artifacts/spec-impeccable-critique-audit.md`
  summary: Admin Gjester: «Registrer betaling» shows for households that have not answered or are not coming.
  evidence: I-18.
  triage (2026-12-04, DW-106): Rejected: money can arrive before an answer, and a refund needs the same page (Story 5.2).

- <a id="dw-107"></a>source_spec: `.docs/implementation-artifacts/spec-hosting-rate-limit-identity.md`
  summary: When the limiter cannot reach the database, the login shows «For mange innloggingsforsøk» with 429, although nobody tried too often; a separate text («Innloggingen virker ikke akkurat nå. Prøv igjen om litt.») and 503 would tell the couple the truth.
  evidence: low. Seen live on 2026-12-04 (first wrong password got 429; the log showed a database error). The login cannot work without the database anyway, so only the wording is wrong. A full store keeps the 429 text on purpose (spec-6-6-login-limits-hold-and-failures-are-logged.md, review finding on telling an attacker the store is full).
  triage (2026-12-04, DW-107): Routed to the [pretest polish story](spec-pretest-polish.md) or the next edit of `dashboard/login_limits.py`; wording is Claude's under the delegation, but templates belong to the polish session.
  status (2026-12-04): done in [a follow-up](spec-6-6-login-says-when-the-database-is-down.md): a database error other than contention gives «Innloggingen virker ikke akkurat nå. Prøv igjen om litt.» with 503 and `reason=unavailable` in the log; contention, a full store and a lost write keep the 429 text. `tests/test_admin_login_limits.py` pins both sides. No template change.

- <a id="dw-108"></a>source_spec: `.docs/implementation-artifacts/spec-hosting-rate-limit-identity.md`
  summary: In production, an empty or list-valued `REMOTE_ADDR` silently turns the login's address limit and the guest-link limit off; a budgeted warning would make a platform change visible.
  evidence: maybe-false, would be medium. Vercel's runtime today always sets `REMOTE_ADDR` from its own `X-Forwarded-For` (vc_init.py), and Vercel overwrites that header with one address, so the state is not reachable now. It would be proved by a log line `address=-` on a real request.
  triage (2026-12-04, DW-108): Deferred to the hosting story; the condition is written in the architecture (Throttling details).
  status (2026-12-04): done in [a follow-up](spec-hosting-warn-without-client-address.md): with `APP_ENV=production`, a request that reaches the app without a usable address (empty, a list, a port or anything `ip_address` rejects) logs `Rate limit has no client address (empty|not a plain IP address): address limits are off` on `wedding.rate_limits` with its own log budget, never the raw value. `tests/test_guest_link_limits.py` pins it; `tests/test_admin_login_limits.py` pins that the username limit still holds. A CDN in front of Vercel (one shared valid address) is not caught; that stays in the architecture as a setup to check again. After deploy: no such line for ordinary page loads (hosting story).

## From the pretest polish, part 2 (2026-12-04)

- <a id="dw-109"></a>source_spec: `.docs/implementation-artifacts/spec-pretest-polish-counts-breakpoints-preview-contrast.md`
  summary: The count page for «Senger totalt» reads «Senger totalt: 3 personer»; the beds are counted per person, but the heading could say what is counted more plainly. Read with Rikke's copy review of the `[forslag]` admin texts.
  evidence: Edge Case Hunter printed every count heading for 0 and 1; older than this change.
  triage (2026-12-04, DW-109): Routed to Rikke's copy read of the admin texts · P3.
  status (2026-12-05, [spec](spec-rikkes-decisions-2026-12-05.md)): closed. Rikke read the admin texts, «Senger totalt» included, and said all of them are fine; the heading stays as built.

## From the DW-107 follow-up (2026-12-04)

- <a id="dw-110"></a>source_spec: `.docs/implementation-artifacts/spec-6-6-login-says-when-the-database-is-down.md`
  summary: A database that answers reads but refuses writes (Neon over its storage quota, a read-only transaction, disk full, a statement timeout on the UPDATE) makes Django's `DatabaseCache.set` swallow the error, so the limiter sees a lost write and the login says «For mange innloggingsforsøk» with 429 instead of the DW-107 text, and the log names no cause.
  evidence: maybe-false, would be medium. Edge Case Hunter, from `django/core/cache/backends/db.py` (`_base_set` catches `DatabaseError` and returns False). Not seen live. It would be proved by a Neon branch over quota showing `Rate limit reservation was not stored` on the first login; fixing it needs the limiter's own write path instead of the cache API.
  triage (2026-12-04, DW-110): Kept open · P3, reviewed in [spec-hosting-warn-without-client-address.md](spec-hosting-warn-without-client-address.md). The Edge Case Hunter showed the code change is small (contention is raised before `cache.set`, so `_NotStored` can only mean a refused write, and `reserve_attempt_or_raise` could send it to `LimiterUnavailable`), but a lost write keeping the 429 text is a decision of the 6.6 review (`test_a_lost_write_still_refuses_the_login_as_too_many_attempts`), and reversing it should be its own change with that review's reason re-read. The harm is the wording only: a database that refuses writes cannot save a login session either. Only Neon/PostgreSQL is affected; SQLite read-only already fails at BEGIN IMMEDIATE and gets the DW-107 text.

## From the DW-33 follow-up (2026-12-04)

- <a id="dw-111"></a>source_spec: `.docs/implementation-artifacts/spec-6-4-same-name-in-one-household.md`
  summary: Moving a guest into another household (Story 8.1, `wedding/services/moves.py`) does not check names, so «Ola» can be moved into a household that already has «ola», and that household then cannot be saved in the household form until one is renamed. The move should refuse it with the same rule (`same_name_as_earlier`).
  evidence: medium. Edge Case Hunter and Verification Gap in the DW-33 review; the move dialog was being reworked in a parallel session, so it was not touched here.
  status (2026-12-04): done in [a follow-up](spec-8-1-move-refuses-same-name.md): `move_guest` and the move page's choice step refuse a person whose name reads the same as someone in the target («Mål-husstanden har allerede en person som heter «…». Gi en av dem et navn som skiller dem, for eksempel med etternavnet, før du flytter personen.»), with the DW-33 rule (`move_name_problem` in `wedding/rules/households.py`). The choice step also says a target is full before the confirmation. The review widened the rule's invisible characters (soft hyphen, word joiner, direction marks), which the household form shares. Tests in `tests/test_guest_moves.py` and `tests/test_households.py`; MT-132.

## From the pretest polish, part 3 (tier-2 dialogs, 2026-12-04)

- <a id="dw-112"></a>source_spec: `.docs/implementation-artifacts/spec-pretest-polish-tier-2-dialogs.md`
  summary: After confirming a payment, Back and «send again» re-posts the preview, which gets a new one-time id, so confirming that page registers a second real payment instead of a replay.
  evidence: maybe-false, would be medium. Edge Case Hunter in the part 3 review; older than the dialogs (`_payment_confirm_page` gives every preview a fresh `uuid4`). The couple still sees and confirms a full confirmation, so it is not silent. Settled by a browser run of confirm, Back, resubmit, confirm; a fix would be POST/redirect/GET for the preview or a signed preview id reused per form load.
  triage (2026-12-04, DW-112): Routed for when next editing payment rules · P3, [Story 5.2](spec-5-2-the-couple-registers-money-received-and-refunded.md). Not needed before the usability test: the couple sees and confirms a second full confirmation.
  status (2026-12-04): done in [a follow-up](spec-5-2-back-and-resend-is-a-replay.md). Confirmed in Edge first (123 kr, Back, «Vil du sende inn skjemaet på nytt?», confirm: two payments). The one-time id is now made when the form is shown (a hidden `submission` field), not when it is previewed; a re-posted form whose id registered this household's payment of the same kind and amount goes back to the payment page with the replay notice. The entry's «signed preview id per form load» was taken in another shape: the id is a plain UUID, checked against household, kind and amount. MT-133.

## From the DW-112 follow-up (2026-12-04)

- <a id="dw-113"></a>source_spec: `.docs/implementation-artifacts/spec-5-2-back-and-resend-is-a-replay.md`
  summary: The other tier-2 flows still give each preview a new one-time id (`dashboard/household_edit.py` add and edit, `consent_registration.py`, `link_rotation.py`, `removals.py`), so Back and «send again» after a confirmed change can show a fresh confirmation. Check each flow for what a second confirmation would do.
  evidence: maybe-false, would be medium for adding a household (a second household with the same people); Blind Hunter in the DW-112 review. Moving a guest is safe (the re-post finds the guest gone and gives 404). Adding the same household twice is probably refused by the payment-message uniqueness check, which nobody has checked in a browser. Settled by the MT-133 steps on each flow.
- source_spec: `.docs/implementation-artifacts/spec-brukertest-familie-2026-12-06.md`
  summary: At 340 × 568 the hero sheet ends at 654px, below the fold, for every test household (662px before this story).
  evidence: Measured in Edge 158 with Playwright on 2026-12-06 (MT-11 row of the same date). The small-phone tightening starts below 21.25em (340px), so 340px gets the normal gutter and padding. This is pre-existing, and 340px is not one of DESIGN.md's checked widths.
  status (2026-12-15): Rikke accepts this as a known limitation for course submission; no layout change was made.
- source_spec: `.docs/implementation-artifacts/spec-brukertest-familie-2026-12-06.md`
  summary: The scroll hint has not been tried with a screen reader or under forced colours.
  evidence: MT-137 checked the animation, the reduced motion, the focus ring and the 44 × 44 target in Edge. The arrow uses `currentColor`, so forced colours should keep it visible, but this has not been checked.
  status (2026-12-15): Rikke reported the MT-137 screen-reader/forced-colours follow-up approved; the confirmation did not identify the device, browser, screen reader or observed output.
- source_spec: `.docs/implementation-artifacts/spec-hastighet-2026-12-06.md`
  summary: Production now depends on Vercel's Django preset running `collectstatic` in the build; without the manifest every page answers 500.
  evidence: Edge-case and verification-gap review, 2026-12-06 (medium, unverified for the future). The build log of `dpl_FhUc6XEmS4nsGaHb4sJZN7gciRt9` shows «Running collectstatic...», and two previews of the branch rendered with hashed names. Nothing in the repo pins the build step; MT-139 checks it after each deploy. A `buildCommand` in `vercel.json` would pin it, but might replace the preset's own steps and needs a trial deploy.

## From the envelope spec, split on 2026-12-08

- source_spec: `.docs/implementation-artifacts/spec-konvolutt-og-nye-farger.md`
  summary: The envelope reveal (part B): the cover screen with picture 15, the SVG envelope, the opening animation, the new seal (egne bilder 17) on the envelope, favicon and home-screen icon, and the first-visit, reduced-motion and no-JavaScript rules (decisions 1–5, 10 and R2 of that spec).
  evidence: Rikke chose on 2026-12-08 to split the spec in three and build part A, the new look from round two, first, so the envelope opens into the finished page and each pull request stays small enough to check properly.
  status (2026-12-11): done in [spec-konvolutt-apning.md](spec-konvolutt-apning.md), after Rikke said «kjør på med konvolutten». The cover, the envelope as a button, the opening with decision 5's timing, the bronze seal on the flap and in both icons, and the first-visit, reduced-motion, no-JavaScript and storage rules; the front page's one script is architecture AD-21. Tests in `tests/test_envelope.py`, the browser check MT-152 and Rikke's phone test MT-153.
- source_spec: `.docs/implementation-artifacts/spec-konvolutt-og-nye-farger.md`
  summary: The green envelope as the link preview (part C, decision 12): render the closed envelope with the seal at 1000 × 525 as the new `og:image`, after Rikke has picked the background from rendered options.
  evidence: Split off on 2026-12-08 with part B. It reuses the envelope SVG from part B, and its background is an open choice for Rikke.
  status (2026-12-13): built in [spec-konvolutt-forhandsvisning.md](spec-konvolutt-forhandsvisning.md). Rikke chose no background: «skal bare være kovloutten. Den skal fylle hele uten bakgrunn». After seeing the rendered picture she kept the seal's R&V (option A). `tools/link_preview.py` draws it from the page's envelope; Done once Rikke has seen it in an SMS (MT-157).

## From part B of the envelope spec, 2026-12-11

- source_spec: `.docs/implementation-artifacts/spec-konvolutt-apning.md`
  summary: The hint under the envelope («Trykk på konvolutten for å åpne invitasjonen», 22px, weight 500) leans on its text shadow for contrast. Measured in Edge (MT-152): with the shadow the lightest 3 × 3 px behind its letters gives at least 5.97:1, and behind «Du er invitert!» at least 4.25:1 (large text, 3:1 needed); without the shadow the lightest spot behind the hint is 3.3:1 at 360 × 560. A slightly stronger scrim behind the hint would give 4.5:1 without the shadow, but the scrim is Rikke's approved look (decision 1), so it is her call.
  evidence: low. WCAG does not count text shadows, but a dark halo right behind the letters is what the eye reads against, and the hint is also the button's description in words. Rikke sees it on her phone in MT-153.
  status: done 2026-12-13. Rikke chose B, a stronger glow, over keeping it (A) or a visible dark band (C). The hint now has three layers (2px at 95 %, 8px at 90 %, 20px at 70 %), so the wall behind the words is darker; `tests/test_envelope.py`.
- source_spec: `.docs/implementation-artifacts/spec-konvolutt-apning.md`
  summary: The envelope has only been tried in Edge (Chromium) with Playwright. Safari on iPhone (the 3D flap with `backface-visibility`, `overflow: hidden` on `<html>` under the cover, and `scrollTo` with `behavior: "instant"`) and a screen reader are untried.
  evidence: medium until MT-153 is run on Rikke's iPhone. The prototype was approved on her phone, and the CSS and timing are the prototype's.

## From round three, 2026-12-08

- source_spec: `.docs/implementation-artifacts/spec-runde-tre-justeringer.md`
  summary: No automated test checks cream contrast on the footer grain `static/img/treskilt.jpg` (4.65:1, the tightest pair); only `tools/prepare_images.py` decodes it and checks.
  evidence: Verification-gap review (medium). Tests run without Pillow, so a re-exported or hand-edited JPEG with lighter grain would pass every test. A test with Pillow as a dev dependency, or a pinned hash of the file, would close it.
  status (2026-12-15): Rikke accepts the missing regression test as a known quality limitation for course submission; the measured contrast remains 4.65:1.
- source_spec: `.docs/implementation-artifacts/spec-runde-tre-justeringer.md`
  summary: NFR-7 (front page usable in under 3 s on 4G) is argued, not measured, for the 450 KB image budget with the footer sign's six images.
  evidence: Blind-hunter review (medium, unverified). CSS backgrounds on the always-rendered footer load with the page and compete with the fonts and hero; a throttled 4G measurement recorded in the manual test plan would settle it.
  status (2026-12-12): measured after the font optimization in [speed round 2](spec-hastighet-runde-2.md): the front page uses 407 KB of its 450 KB image budget, and its slow-4G median LCP is 2.60 s, within the 3 s NFR-7 target. The later change also reduced the full first-page transfer from 811 KB to 702 KB.

## From round four, 2026-12-08

- source_spec: `.docs/implementation-artifacts/spec-runde-fire-justeringer.md`
  summary: With the deadline passed, an unanswered household's hero on a PC (1280 × 800) has the bottom gypsophila corner under the end of «Svarfristen gikk ut … · Ring oss».
  evidence: Measured in the round-four review (alpha 252 at 57 %, and the same at round three's 56 %), so the problem is older. Only after the deadline, on wide screens. A smaller bottom corner in the expired state, or the line wrapping earlier, would fix it; Rikke should see it first.
- source_spec: `.docs/implementation-artifacts/spec-runde-fire-justeringer.md`
  summary: With the deadline passed, an unanswered household's hero ends at 578.6px at 320 × 568 and 360 × 560, below the 552px fold budget.
  evidence: Measured in the round-four review; the same before round three (753c51f). The longer deadline-passed line causes it.

## From round five, 2026-12-09

- source_spec: none
  summary: Round five, part 2, the RSVP form: «Hvilke dager skal dere være med?» with three choices (whole weekend / whole weekend and coming earlier / pick days per person, shown at once and including Thursday), programme, Hardingasete and privacy as pop-ups, «Skal du/dere bo på Hardingasete?», «Rommene bookes», «Pris for overnatting hele helgen», the price sentence removed, less text under allergies, the Friday-hike step removed, «Se over svarene» on the last step, and wood plaques on «Fortsett».
  evidence: Rikke chose on 2026-12-09 to split her round-five message in two. Part 2 changes the data model (Thursday, the hike field), the dashboard counts and the exports, so it gets its own spec after part 1 (flower line, programme, the «komme tidligere» sheet, the Hardingasete text). Her wording is quoted verbatim in `.logs/rikke/` for round five.
  status: done 2026-12-09 in [part 2a](spec-runde-fem-skjema-tekst.md) and [part 2b](spec-runde-fem-dager.md).
- source_spec: `.docs/implementation-artifacts/spec-runde-fem-innhold.md`
  summary: Until part 2 ships, the RSVP form describes the old Friday: the day choice reads «Fjelltur, middag og rebus» (`wedding/rsvp/steps.py:112`), and the hike step says «Fjellturen er fredag, for dem som kommer tidlig» (`wedding/rsvp/forms.py:484`). The programme no longer has a rebus, and its «komme tidligere» sheet does not say to sign up for the hike in the form.
  evidence: Edge-case and verification-gap reviews of round five part 1 (2026-12-09). Part 2 removes the hike step and rewrites the day question, so the day label and the hike text go there, and so does the EXPERIENCE.md Programme timeline row «the hike is chosen in the RSVP form».
  status: done 2026-12-09 in [part 2b](spec-runde-fem-dager.md): the day labels have no activity text, and the hike step is gone.
- source_spec: none
  summary: Round five, part 2b, the days in the RSVP form: «Hvilke dager skal dere være med?» with three choices («Alle er med på hele bryllupshelgen (fredag-søndag)», «… og vi ønsker å komme tidligere», «Velg spesifikke dager for hver person i husstanden»), Thursday as a day, the per-person choices shown at once when the last choice is picked (and hidden again), and the Friday-hike step and its data removed, with the dashboard, counts, summaries and seed data following.
  evidence: Rikke chose on 2026-12-09 to split part 2 again and build 2a first (text and look, nothing stored changes). 2b changes `PersonAnswer`, `DAY_KEYS`/`WHOLE_WEEKEND`, the draft, the counts and the overview (mapped in the 2a session). Her wording is in `.logs/rikke/889-2026-12-09-11-21-18-runde-fem-innhold.md`.
  status: done 2026-12-09 in [part 2b](spec-runde-fem-dager.md).
- source_spec: `.docs/implementation-artifacts/spec-runde-fem-skjema-tekst.md`
  summary: The pop-up script `static/js/rsvp-info-dialog.js` (open without following the link or submitting, Esc/«Lukk»/backdrop close, focus back to the opener) has no automated test; only MT-149's Playwright script and the phone test MT-148 check it.
  evidence: Verification-gap review (2026-12-09). The repo has no JavaScript test runner, and its other scripts are checked the same way through MT rows; re-run `.working/runde-fem-skjema/popup-sjekk.py` after any change to the script, or add Playwright to the test suite.
- source_spec: `.docs/implementation-artifacts/spec-runde-fem-dager.md`
  summary: `static/js/rsvp-days.js` (show the per-person days on choice 3, hide and disable them on 1 and 2) has no automated test; only MT-150's `dager-sjekk.py` runs it.
  evidence: Verification-gap and blind reviews (2026-12-11). Same gap as `rsvp-info-dialog.js` in 2a; the server drops days posted with choice 1 or 2, so a broken script degrades to the «Fortsett» round trip.
- source_spec: `.docs/implementation-artifacts/spec-runde-fem-dager.md`
  resolved: 2026-12-11, Rikke: «Skriv en bra setning du». The overnight step shows «Natten fra torsdag til fredag er ikke med her, men vi hjelper dere gjerne med å finne overnatting.» when someone comes Thursday (branch feature/torsdag-overnatting).
  summary: Households that pick choice 2 (or tick Thursday) are not told in the form that Thursday night is not booked through the form; only the programme's «komme tidligere» sheet says the couple will help find lodging.
  evidence: Blind review (2026-12-11). The overnight step says «Rommene bookes for hele helgen, fra fredag 26. mai …». Any new line is new wording, so it waits for Rikke's choice.
- source_spec: `.docs/implementation-artifacts/spec-konvolutt-apning.md`
  summary: The envelope's gate and opening (`envelope-gate.js`, `envelope.js`) are tested only as source text in pytest; their behaviour (first visit, flag, skip, focus, fallback, Esc, leaving mid-opening, a setItem-only storage failure) runs only in MT-152's hand-run Playwright script.
  evidence: Verification-gap and blind reviews (2026-12-11). The repo has no JavaScript runner in CI; the same gap is recorded for rsvp-days.js and rsvp-info-dialog.js.
- source_spec: `.docs/implementation-artifacts/spec-konvolutt-apning.md`
  summary: The cover background `konvolutt-bakgrunn.jpg` (540 px) is stretched and soft on a wide PC screen.
  evidence: Blind review (2026-12-11). A wider file would break the 100 KB per-file budget; a second file for wide screens is possible if Rikke finds it too soft on a PC.

## From part C of the envelope spec, 2026-12-13

- source_spec: `.docs/implementation-artifacts/spec-konvolutt-forhandsvisning.md`
  summary: No automated test checks that `tools/link_preview.py` still finds the filters and four drawings in `envelope.html`, so a change to the envelope template breaks the preview's redrawing silently until someone reruns the tool.
  evidence: low. The tool imports Playwright, which the test environment does not have; the tool stops with a clear message when the template changes shape. A test would need the parsing split into a module without Playwright.

## From the site review, 2026-12-13

- source_spec: `.docs/implementation-artifacts/review-site-2026-12-13.md`
  summary: Admin forms showed Django's own messages («Vennligst send inn minst 1 skjema», «Feltet er påkrevet.», «Velg et gyldig valg») for an empty household, an empty payment, an empty price and an empty move target.
  evidence: found by sending empty and wrong input through Playwright and Django's test client.
  status: done 2026-12-13. Each field has the couple's own sentence; `tests/test_admin_form_messages.py` and two tests in `tests/test_admin_household_edit.py` guard them.
- source_spec: `.docs/implementation-artifacts/review-site-2026-12-13.md`
  summary: The placeholders on «Praktisk informasjon» ([adresse], [rute], [antrekk], [turmål] and more) and [stilling] in «Vår historie» are still on the page at submission.
  evidence: only Rikke has the facts; the review lists every placeholder. Story 7.4's open content item in `issues.md`.
  status (2026-12-14, updated after the title was supplied): done. Practical information and the title in Vår historie are filled from Rikke's confirmed facts.

