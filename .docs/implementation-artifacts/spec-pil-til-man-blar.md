---
title: 'Scroll hint: slow bob until the guest scrolls'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** After [spec-brukertest-familie-2026-12-06](spec-brukertest-familie-2026-12-06.md) was deployed, Rikke wrote (2026-12-06): «pilen beveger seg ikke på mobil, og på pc gjør den bare tre raske bevegelser så gir seg». On a PC the three short bobs (about 4s, built to stay under WCAG 2.2.2's 5s) were too little and too fast.

**Approach:** Rikke watched two videos. She chose E: the arrow bobs slowly (2s per bob, 12px, starting after 0.6s) and keeps bobbing until the guest scrolls. When the guest scrolls, the hint fades out, which stops the motion. It never moves under `prefers-reduced-motion: reduce`. She accepts that the arrow moves for more than 5s, because scrolling hides it (WCAG 2.2.2 allows «hide» as the mechanism). The front page keeps having no JavaScript (AD-15, Story 1.5), so the fade is a CSS scroll-driven animation, `animation-timeline: scroll()`, inside `@supports`. A browser without it just keeps the slow bob.

Not settled yet: why the arrow does not move on Rikke's phone. The likely cause is that «Reduser bevegelse» / «Fjern animasjoner» is on, and then standing still is correct. She has been asked to check. If the setting is off, it needs its own debugging.

</frozen-after-approval>

## Implementation Notes

- `static/css/site.css`: the bob on `.scroll-hint__arrow` is `2s ease-in-out 0.6s`, 12px. The fade (`scroll-hint-fade`) is on the link, `animation-timeline: scroll(root)`, range 40px to 160px, inside `@supports (animation-timeline: scroll())`, which also makes the bob infinite. Both sit inside the one `prefers-reduced-motion: no-preference` block.
- **Deviation from the Intent, after review:** the Intent says a browser without scroll-driven animations «just keeps the slow bob». Blind Hunter showed that this breaks WCAG 2.2.2 there, because nothing hides it. Outside `@supports` the arrow now bobs twice (under 5s) and stands still. Rikke's choice (slow bob until scrolling) holds wherever the fade works, including Chrome, Edge and Safari 26.
- The fade range was first `0 80px`. On 360 × 560, where the hint sits just below the fold, the arrow would have faded as it came into view, so the range starts at 40px (MT-138: fully on screen at 40px).
- `.scroll-hint:focus-visible { animation: none; }`: a keyboard user who tabs to a faded hint sees it, focus ring and all. The arrow keeps bobbing while focused; that is the hint working as intended, and the guest can scroll on.
- `tests/test_design_system.py::test_nothing_moves_by_itself` pins the exact declarations and that the bob is on the arrow, the fade on the link and `animation: none` on `:focus-visible`.
- Docs: DESIGN.md Scroll hint row rewritten (old values moved to a history note), EXPERIENCE.md Scroll hint and Page rows, epics Story 1.5 AC and UX-DR54, change-log row. Manual test MT-138 (MT-137 marked superseded).
- Verification: `uv run pytest` 2258 passed, 4 skipped; ruff and djlint clean. MT-138 passed with Playwright against Edge 158.

## Review Triage Log

Layers run: Blind Hunter only (oneshot route).

- B1 Story 1.5 AC still said «three short bobs within 5 seconds»: medium, patched.
- B2 MT-137 used twice, old row describes superseded behaviour: low, patched (new row is MT-138, old one marked superseded).
- B3 EXPERIENCE.md Page row said «no scroll effects»: low, patched with an exception.
- B4 Old behaviour still the main sentence in DESIGN/EXPERIENCE: low, patched (history moved to a note).
- B5 Fallback without `animation-timeline` bobs forever with no hide, against WCAG 2.2.2: medium, patched (two bobs outside `@supports`).
- B6 On 360 × 560 the hint would fade as it scrolled into view: medium, patched (range 40px to 160px, measured).
- B7 Spec unfinished: true at review time; finished here.
- B8 Open phone question not in issues.md: low, patched in the session log.
- B9 Fallback path and real devices untested: maybe-false, deferred to Rikke (iPhone/Safari check in issues.md); the fallback is pinned by the design test. Rikke reported the device check on Chrome/iPhone 13 with an iOS version before 27.3 and the fallback check in a browser without scroll-driven animations approved on 2026-12-15; the exact iOS version and fallback browser/version were not supplied.
- B10 CSS section header named variant C: low, patched.
- B11 Test checked strings, not which element: low, patched (selectors are pinned).
- B12 Focused hint keeps bobbing, undecided: false as a bug. It is the intended hint; recorded as a decision above.

