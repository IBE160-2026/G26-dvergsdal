---
title: 'Part B: the envelope opening on the first visit, with the new bronze seal'
type: 'feature'
created: '2026-12-11'
status: 'done'
baseline_commit: '7539747c8f5525125930149d21605c54edeabd71'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-konvolutt-og-nye-farger.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-14-gyllen.html'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke wants the invitation to arrive in an envelope (2026-12-07, verbatim in [spec-konvolutt-og-nye-farger.md](spec-konvolutt-og-nye-farger.md)): on the first visit the guest sees picture 15 with a green envelope, «Du er invitert!» above it and «Trykk på konvolutten for å åpne invitasjonen» below. On a tap the envelope opens, the invitation comes out and becomes the front page as it looks today. Rikke split that spec, and part B is in `deferred-work.md`. On 2026-12-11 she said «kjør på med konvolutten».

**Approach:** Build decisions 1–5, 10, R2 and R6 and the «Rules that still hold» of the parent spec, from the approved prototype `konvolutt-14-gyllen.html`. The prototype is the reference for the look and the timing, not production code. The new bronze seal (egne bilder 17) goes on the envelope, the favicon and the home-screen icon. Part C, the envelope as the link preview, is not built here.

## Boundaries & Constraints

**Always:**
- **First visit only, per device.** The cover is skipped without JavaScript, without `localStorage`, and under `prefers-reduced-motion: reduce`. In those cases the page is exactly as today.
- **No flash.** On a first visit the invitation is not seen before the cover, and on later visits the cover is not seen.
- **The invitation stays in the page under the cover.** The envelope is a `<button>` named «Åpne invitasjonen»; Enter and Space work. When the opening ends, focus and scroll are at the top of the invitation.
- **A second tap during the animation jumps straight to the invitation.**
- **Timing** (decision 5): the flap opens 0–1.4 s, the sheet rises 1.3–2.5 s, the envelope falls 2.6–4.8 s, then the sheet becomes the hero and the cover fades 4.9–6.3 s.
- **The seal rides with the flap.** There is no seal on the invitation sheet (R6).
- **The envelope keeps its deep green `#2F3D27`** (R2).
- **Scripts are external files in `static/js/`**, as the repo does elsewhere.
- **Picture 15** is fetched only when the cover is shown, and stays within the 100 KB per-file budget.
- **The front page's «no JavaScript» rule** gets one recorded exception: the envelope, as progressive enhancement only. It goes into the architecture spine and EXPERIENCE.md.

**Never:**
- The link preview (`og:image`, part C).
- Other pages: the envelope is only on the guest front page `/<code>/`.
- A «Hopp over» button, sound, or autoplay without a tap.
- Committing Rikke's trial PNGs: the sources are `egne-bilder/15-Bakgrunn.jpg` and `17-Stamp.jpg`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| First visit | JS on, storage empty, motion allowed | The cover with the envelope and the two lines; a tap plays the opening and ends on the invitation; the flag is stored | N/A |
| Later visit | Flag stored | The invitation at once, with no cover flash and picture 15 not fetched | N/A |
| Reduced motion | `prefers-reduced-motion: reduce` | The invitation at once; no flag is needed | N/A |
| No JavaScript | Scripts off | The page is as today; the cover never shows | N/A |
| Storage blocked | `localStorage` throws | The invitation at once | Caught; no error in the console |
| Second tap | A tap during the animation | The invitation at once, the cover gone, focus on the invitation | N/A |
| Keyboard | Tab to the envelope, Enter or Space | Same as a tap | N/A |

</frozen-after-approval>

## Code Map

- **`guests/templates/guests/front_page.html`** — Extends `guest_page.html` → `wedding/base.html`. `{% block head %}` (42–54) holds only font preloads; add the gate script and `envelope.js` there. The hero `div.paper-sheet.hero` is at 57–103. Include the cover component in `{% block main %}`.
- **`guests/status_views.py:44` `front_page`** — The view; no change is expected.
- **New: `guests/templates/guests/includes/envelope.html`** — The cover, the title, a `<button class="envelope">` with the inline SVG (from the prototype, lines 447–507, without the hero seal at 123) and the hint.
- **New: `static/js/envelope-gate.js`** — Tiny and blocking (not `defer`) in `<head>`. It sets a class on `<html>` when the cover should show, so CSS can show the cover from the first paint.
- **New: `static/js/envelope.js`** — `defer`. It runs the opening (prototype JS 509–598: clone the hero into the card, timers 1300/2600/4900 ms, `finish()`), stores the flag and moves focus.
- **`static/css/site.css`** — Envelope styles from the prototype (321–446). The cover is `display:none` unless the html class is set, so picture 15 is not fetched otherwise. Keep `.envelope .hero__rule { width: 84px; height: 4px; }`. Motion goes only inside the `prefers-reduced-motion: no-preference` block.
- **`tools/prepare_images.py`** — `main()` at 412, icons at 429–435 (now from `MOCKUPS/"segl.png"`). Add:
  - a cut-out of 17 for the envelope seal (the method is in `.working/cutout-segl-2.py`);
  - the favicon and apple-touch icon from the new seal;
  - the cover background from 15.
  The output must stay reproducible.
- **`static/img/README.md`** — List the new images.
- **`tests/test_front_page.py`** — `test_no_script_no_form_and_only_our_own_host` (358) asserts no `<script`. Change it to allow exactly the two envelope scripts. `test_images_are_exactly_the_front_page_set` (341). `test_hero_has_no_seal_…` (226) must still hold for the hero.
- **`tests/test_images.py`** — Planned images (50–51, 134), `test_static_img_holds_only_the_planned_files` (334), the 100 KB budget (350), NFR-7 (355, 450 KB; picture 15 is not counted, since it loads only on a first visit — write that down), the README test (364).
- **`tests/test_design_system.py`** — `test_nothing_moves_by_itself` (268) lists the allowed motion. Add the envelope's transitions there, by name.
- **`tests/helpers.py:61`** — `IMPERSONAL_FORBIDDEN` contains «segl». It is for the impersonal pages; check that the envelope stays on the front page only.
- **Docs:**
  - DESIGN.md:765 «Envelope reveal [If time]»: the row, the seal and the «no gold» exception.
  - EXPERIENCE.md:322–331 (acceptance) and the «No JavaScript» row at 475.
  - ARCHITECTURE-SPINE.md:63: the JavaScript exception, as a new AD.
  - PRD 3.3 and the epics: «If time» becomes built.
  - `docs/manual-test-plan.md`: a new MT row.
  - deferred-work.md: close part B.

## Tasks & Acceptance

**Execution:**
- [x] `tools/prepare_images.py`, `static/img/*`, `static/img/README.md`, `tests/test_images.py` — Make the new seal cut-out, the favicon and touch icon from 17, and the cover background from 15 — Decision 10 and the cover.
- [x] `guests/templates/guests/includes/envelope.html`, `front_page.html` — The cover and the envelope, included only on the front page — Decisions 1–3.
- [x] `static/js/envelope-gate.js`, `static/js/envelope.js` — The gate, the opening, the skip, the flag, focus, the reduced-motion and storage guards — Decisions 4–5 and the rules.
- [x] `static/css/site.css` — The cover, the envelope, the flap, the seal and the fall, with motion only under `no-preference` — Decisions 1–5.
- [x] `tests/test_front_page.py`, `tests/test_design_system.py`, a new `tests/test_envelope.py` — Markup: button name, texts, hidden by default, scripts only on the front page, no seal on the hero; the allowed motion — The I/O matrix, where it can be tested server-side.
- [x] A Playwright check in `.working/konvolutt-apning/` (Edge, 390 × 844 and 320 × 568) — The first visit, a reload, the second tap, the keyboard, reduced motion and no JS — The matrix in a real browser.
- [x] Docs as listed in the Code Map, plus a new MT row for Rikke's phone test — Traceability.

**Acceptance Criteria:**
- Given a first visit on a phone, when the guest taps the envelope, then the flap opens with the seal, the sheet rises, the envelope falls off the screen, and the sheet becomes the front page as today, in about 6.3 s.
- Given the opening has ended, when the guest reloads, then the invitation shows at once.
- Given any page other than the guest front page, then no envelope script or markup is present.
- Given the browser tab, then the favicon and the home-screen icon are the bronze seal.

## Review Triage Log

Three reviewers (blind hunter, edge-case hunter, verification gap) read the diff 7539747..675bd6f on 2026-12-11, before anything was pushed.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | `scrollTo({behavior: "instant"})` can throw in an older browser, after the flag is stored, leaving the cover stuck | medium | patch | An invalid ScrollBehavior enum value throws a TypeError (WebIDL); there is no catch. |
| 2 | The second click of a double-click, or a held Enter, skips the whole opening | low | patch | The skip listeners count every click and keydown. |
| 3 | Focus that reaches the page by other means (screen-reader cursor, find-in-page) leaves the cover on with scrolling locked | medium | patch | Only `focusout` from the cover, a tap or the end remove it. |
| 4 | `getItem` works but `setItem` throws: the cover on every visit | medium | patch | The gate reads but never writes; `remember()` swallows the error. |
| 5 | A first visit with `#fragment` loses its jump target | low | patch | `finish()` always scrolls to the top. The gate now skips the cover when there is a hash. |
| 6 | The fallback waits for `load`, so a failed `envelope.js` leaves a dead cover until all images load | low | patch | Also checked on `DOMContentLoaded`. |
| 7 | The cover fades 5.0–6.1 s, not 4.9–6.3 s (decision 5) | low | patch | `.is-settling` used 1.1 s with a 0.1 s delay. |
| 8 | Landscape and short phones cut off the title or hint | medium | patch | The envelope was sized by width only, under `overflow: hidden`. |
| 9 | The `konvolutt-sjekk.py` docstring says MT-38 | low | patch | The row is MT-152. |
| 10 | The text says the seal edge shrinks 5 px; `MinFilter(5)` erodes 2 px | low | patch | Text corrected; the image is unchanged. |
| 11 | A design test depends on the exact whitespace in site.css | low | patch | Normalised like `test_nothing_moves_by_itself`. |
| 12 | spec-1-5 still says the front page has no script | low | patch | A dated pointer to AD-21. |
| 13 | The gate and opening logic is tested only as text; no JS runs in pytest (also: Esc, leaving mid-opening, setItem-only failure untested) | medium | defer | No JS runner in CI; MT-152's Playwright script runs them by hand. In deferred-work.md. |
| 14 | The cover background (540 px) is soft on a wide PC screen | low | defer | The watercolour sits under a dark scrim; a wider file breaks the 100 KB budget. In deferred-work.md. |
| 15 | Tab out keeps focus on the nav link, not the invitation top | low | reject | That is a skip, not the end of the opening; focus stays where the guest put it, which is recorded in Implementation Notes. |
| 16 | No check that the stamp's corner is black / EXIF orientation of 17 | low | reject | The source is fixed, the output is reproducible and was checked visually; unlikely in use. |
| 17 | Scrim colours are written as `rgb(20 26 12 / …)`, not the token | low | reject | An alpha form of `--color-scrim`; no named place where it diverges. |
| 18 | A tap before `envelope.js` runs does nothing | low | reject | The deferred script is small and runs before most taps; adding a "loading" state adds complexity. |
| 19 | The spec status is not closed | false | reject | It is `in-review` during review, and is closed in step 5. |
| 20 | No session log | false | reject | The log is written after review (CLAUDE.md). |

## Implementation Notes

**Working rules (from the orchestrator, before implementation):** Work on branch `feature/konvolutt-apning`. Commit locally in small commits with Norwegian messages ending in `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Never push, open a pull request or merge: review comes first. Port 8766 is taken by another program; use another port for a local server.

**Decisions made in the build (2026-12-11):**
- **The cover comes first in the body**, before the nav bar (front_page.html overrides `content` and puts the include before `block.super`, not inside `main` as the Code Map said), so it is in the first paint and the first thing Tab reaches.
- **Tab out of the cover skips it** (focus stays where Tab put it), so no keyboard user ever focuses a link hidden under the cover; a second key (Enter, Space, Esc) during the opening jumps to the end like a second tap. Not a «Hopp over» button.
- **The gate also skips the cover under forced colours** and when the browser cannot animate elements, and at `load` it takes the cover away again if envelope.js has not marked it ready (a failed download), so the cover can never be stuck.
- **The seal is a CSS background** on `.envelope__seal`, not an `<img>`, so it is fetched only when the cover shows; the page's images stay exactly the front-page set.
- **`.envelope__art` instead of `.envelope svg` plus the `.hero__rule` guard**: only the envelope's own drawings fill their box, which fixes the prototype's stretched rule at the root (the parent spec allowed either). The browser check measures the rules at 84px throughout.
- **The motion is CSS transitions by state class** (`is-opening`, `is-rising`, `is-falling`, `is-settling`), all in the reduced-motion block and listed in `test_nothing_moves_by_itself`; only the card's flight into the hero's place is a Web Animations call in envelope.js, as in the prototype. The sheet gets no seal of its own (R6), so the prototype's seal fade-in is gone.
- **The flag `konvolutt-apnet` is stored on the tap**, not only at the end, so a guest who leaves during the opening is not shown the cover again; focus ends on the hero sheet (`tabindex="-1"` set by the script), whose ring is drawn in cream because it lies on the green.
- **Picture 15 is 540px at JPEG quality 60** (80 KB): at the usual quality 76 even 540px passed the 100 KB budget. The tab icon is no longer brightened: that was for the dark green seal.
- **Contrast of the cover's words** was measured (MT-152): with the text shadow at least 4.25:1 behind the title and 5.97:1 behind the hint; without it the hint's lightest spot is 3.3:1. The scrim is Rikke's approved look, so this is in `deferred-work.md` for her, not changed.

**After review (2026-12-11, commits 52dc8e3, 5ad5b5d, b22ad09, 41e5ade):** These replace the matching lines above.
- Any focus outside the cover skips it, from a `focusin` listener on `document`. This covers Tab, a screen-reader cursor and find-in-page.
- The fallback runs on `DOMContentLoaded`, not on `load`.
- The gate also skips the cover when the URL has a `#fragment`, or when a test write to `localStorage` fails.
- The cover fades from 4.9 to 6.3 s.
- The envelope is also limited by height (`(100svh - 240px) * 750 / 510`), so that landscape phones fit.
- MT-152 ran again: 86 of 86 checks passed, including 844 × 390 and 667 × 375.
