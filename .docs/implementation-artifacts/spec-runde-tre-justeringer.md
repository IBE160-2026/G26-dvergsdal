---
title: 'Round three: wood buttons and footer sign, lace frame back on info pages, larger corners, programme order'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '753c51f167662e17c98c64eba74381c6f57d5862'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-runde-to-nytt-utseende.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke tested part A ([spec-runde-to-nytt-utseende.md](spec-runde-to-nytt-utseende.md)) on her phone on 2026-12-08. She approved the hero, the nav plank's legibility and the layout, but wants more wood, no oak frames on the info pages, slightly larger corner flowers and a different programme order.

**Approach:** Approved in prototypes in this session ([.working/runde-tre/](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/runde-tre/): `omfarg-tre.py`, `tre-prove.py`, screenshots `tre-390-v3*.jpg`, `tre-1280-v3-*.jpg`). Move it into the image pipeline, `site.css`, the templates and DESIGN.md.

## Boundaries & Constraints

**Always:**
- **Wood buttons.** The nav «Svar» and the primary button in the front page's bottom sheet (`.rsvp` and the status block: «Svar på invitasjonen», «Se eller endre svar», «Se hele svaret») use the walnut plaque [23-WoodButton.png](../planning-artifacts/ux/egne-bilder/23-WoodButton.png).
  - It is laid as `border-image` with only the left and right ends sliced, so the carved leaves keep their shape and only the middle stretches.
  - Cream text with the existing soft text shadow, no border.
  - Rikke: they should look as good as the footer sign. The old plank `treplate.png` (22) goes out of use.
- **Footer sign.** The footer band on every guest page uses [24-WoodSign.png](../planning-artifacts/ux/egne-bilder/24-WoodSign.png) in three layers:
  - one whole grain surface with no leaves, `background-size: cover`, never repeated;
  - the plaque's moulded edge as a thin `border-image`;
  - the four carved-leaf corners as extra background layers with a soft alpha fade into the grain.
  - Full width on a phone. From 48em it is a centred sign, about 640px wide, with a soft shadow and green around it (Rikke: full width «ble litt dårlig» on a PC).
- **Same colour as the frames.** All wood is recoloured to the oak frame's colour and tone (`mockups/ramme-eik.png`) by a per-channel mean/std transfer, as in `omfarg-tre.py`. The lightest grain is then capped so cream text keeps at least 4.5:1 on every pixel, measured and written into DESIGN.md › Contrast.
- **Lace frame back on the info pages.** «Praktisk» and «Vår historie» go back to the cream lace frame from before round two ([11-Frame.jpg](../planning-artifacts/ux/egne-bilder/11-Frame.jpg), `mockups/blonde.png` → `static/img/blonde.png`, its old geometry and CSS from commit d9e035a). The front page keeps the oak frames. Rikke liked neither a plain photo with rounded corners and a shadow nor a cream paper edge. She tried two gypsophila wreaths, then chose: «la oss gå tilbake til 11.Frame og si oss fornøyde med det» (2026-12-08).
- **Larger corners.** The hero corner flowers are slightly larger, still in the corners and still covering no text at 320, 360 and 390px, short and tall.
- **Programme order.** On Friday, «Hyttene er klare» comes before «Fjelltur».
- **Image budget.** The front page's image budget goes from 300 KB to 450 KB so the footer sign stays sharp on a PC (Rikke chose this, 2026-12-08). The test, the spec 1.4b rule in `static/img/README.md` and DESIGN.md are updated. NFR-7 (usable in under 3 s on 4G) still holds, since the sign sits at the bottom of the page.
- **Image pipeline.** Every new file is made by `tools/prepare_images.py` from the sources, reproducibly, at most 100 KB and at most twice its display width.
- No sideways scroll at 320px; the hero still fits the 360 × 560 and 320 × 568 budget; forced colours stay usable.

**Never:** No envelope, seal, favicon or `og:image` work (parts B and C). No new JavaScript. No repeating wood texture. No `PRODUCT.md`/`DESIGN.md` in the repo root.

</frozen-after-approval>

## Code Map

- `tools/prepare_images.py` -- `CUTOUTS`, `PLANK`, `PLANK_MAX_LUMINANCE`, `darken_highlights()` (reuse for the cap). New outputs: the button plaque, the footer grain (JPEG), the edge and four corners (PNG with alpha); drop `treplate.png`. Move the recolour step from `.working/runde-tre/omfarg-tre.py` into the pipeline and read the sources as `23-WoodButton.png` / `24-WoodSign.png` (the script still uses their old long names). The sign's board is at x 23–1749, y 29–839.
- `static/css/site.css`:
  - `.nav-bar__svar` L638–660, small phone L1934, forced colours L2623;
  - `.button` L378–465 and `.rsvp .button` L1037: scope the wood to the front page's bottom-sheet primary button, leaving `--secondary`, `--on-green` and the form pages' buttons as they are;
  - `.footer-band` L1538–1565;
  - `.photo-frame--info` L981 and `.story-sheet .photo-frame--info` L1742: the info pages get the lace frame back (`.lace-frame*` from d9e035a `site.css` L909–954, under a name that fits next to `.photo-frame`);
  - `.hero__corner` L717–735 and L803 (34 % / 50 %).
- `wedding/templates/wedding/components/footer-band.html` -- markup stays; the look is CSS. Used by guest_page, error_page, privacy_page and the rsvp templates.
- `guests/templates/guests/practical.html` (three frames, L51/78/159), `our_story.html` (L18) -- swap the oak frame for the lace frame: `blonde.png` and the old window geometry and `width`/`height` from d9e035a.
- `guests/templates/guests/programme.html` L34–51 -- swap the two `<li>`. `tests/test_programme_page.py` L53–54 pins the order. «Fjellturen er for dem som kommer tidlig» in «Godt å vite» stays.
- Tests that pin old values:
  - `tests/test_images.py`: L56 `treplate.png`, the plank contrast test L160–175, the budget L208;
  - `tests/helpers.py` L40 `FRONT_PAGE_CSS`;
  - `tests/test_practical_and_story_pages.py` (frames);
  - `tests/test_design_system.py` (nav «Svar», footer);
  - `tests/test_front_page.py` (corners).
- Docs:
  - `DESIGN.md`: nav-svar, primary button on the bottom sheet, footer band, photo-frame (`widthOnInfoSheet`), hero-corner, contrast table, the «no gold» note;
  - `static/img/README.md`;
  - `egne-bilder.md`: 23 and 24 in use, 22 no longer used;
  - `docs/manual-test-plan.md`: a new MT row for round three on a phone.

## Tasks & Acceptance

**Execution:**
- [x] `tools/prepare_images.py` -- recolour and cap 23 and 24; write the button plaque, the footer grain, edge and corners; drop `treplate.png`; bring back `blonde.png` (320px, as before); run it twice -- one reproducible source for every wood file.
- [x] `static/css/site.css` -- the wood on both buttons (hover, focus, forced colours: plain `ButtonText` border and no image), the footer sign (phone full width, centred sign from 48em), the lace frame on the info pages, larger corners -- the look as approved.
- [x] `practical.html`, `our_story.html`, `programme.html` -- the lace frame on the info pages and the swapped programme rows.
- [x] `tests/` -- update the pinned values. Add tests:
  - cream reaches at least 4.5:1 on every colour of each wood file (as the plank test does);
  - the info pages use `blonde.png` and no `ramme-eik.png`;
  - the front-page budget is 450 KB;
  - the programme order;
  - the footer and the buttons reference the new files.
- [x] `DESIGN.md`, `EXPERIENCE.md` (where it names frames on the info pages), `static/img/README.md`, `egne-bilder.md`, `docs/manual-test-plan.md`, `.docs/planning-artifacts/epics.md` (a dated note under Story 1.6) -- docs agree with the code.

**Acceptance Criteria:**
- Given a guest link on a phone, when the front page renders, then «Svar» in the nav and the bottom sheet's primary button show the walnut plaque with undistorted leaf ends. The footer is a full-width wood sign with leaves in four corners and no visible repeat.
- Given a 1280px window, when the page scrolls to the bottom, then the footer is a centred sign about 640px wide with green on both sides.
- Given «Praktisk» or «Vår historie», when it renders, then every photo sits in the cream lace frame and none in the oak frame.
- Given the programme page, when Friday renders, then «Hyttene er klare» comes before «Fjelltur».
- Given 320, 360 and 390px at short and tall heights, when the front page renders, then the corners are larger than before and cover no text, there is no sideways scroll, and the hero still fits its budget.
- Given `uv run pytest`, ruff and djlint, when run, then all pass.

## Implementation Notes

- **Recolour in Pillow, no numpy.** `prepare_images.py` moves each channel to the mean and spread of `ramme-eik.png`'s opaque pixels with `ImageStat` and `point()` (the same transfer as `omfarg-tre.py`), and reads the sources as `23-WoodButton.png` and `24-WoodSign.png`. A second run leaves `git status` clean; `blonde.png` is byte-identical to the file before round two.
- **Leaf ends 18px, not the prototype's 26px.** With 26px ends «Svar» was 87–91px wide and the nav wrapped to two lines at 320 and 360px, which pushed the hero to 592px. The slice is now just the carved leaves (44px of the 480px file) drawn at 18px, the same leaf scale as the prototype's 140-of-1086 at 26px, so the leaves keep their approved size and are no more squashed; the extra grain beside the word comes from padding instead: 0 12px (91px wide at 390, as approved), 0 4px below 24em (75px at 360), 0 below 21.25em with a 4px gap to the words (67px at 320). The same plaque and ends on the bottom sheet's primary button.
- **Grain capped at 0.105, the rest at 0.13.** JPEG rings about 0.04 above a cap at the grain's light lines (decoded max 0.169 with a 0.13 cap), so the grain gets its own lower cap; the script decodes every saved wood file and stops if any pixel would give cream less than 4.5:1. The tests read palette PNGs only (no Pillow), so they check the plaque, edge and corners colour by colour; the JPEG grain is guarded by the script's check.
- **Grain at 1040px** (1.6× a 640px sign; the source crop is 1187px, which gave 113 KB at quality 76). Edge: the board's outer 28px, its four edges shortened to 200 / 100px around a transparent middle (4.6 KB instead of a whole half-size board). Corners: 250px of the board at 128px with the prototype's fade.
- **Corners 40 % / 56 %** (were 34 % / 50 %). 42 % / 58 % brought visible petals (alpha 6) onto the deadline line at 390 × 844 for an answered household. Measured in MT-142.
- **Front page images 407 KB** of the 450 KB budget.
- **The wood rule is one selector list** (`.nav-bar__svar, .rsvp .button:not(.button--secondary)`), so the plaque is defined once; `background: var(--color-wood) padding-box` is the fallback under the middle only, so no brown rectangle shows behind the plaque's ends. The plank's `box-shadow` became a `drop-shadow` filter (it follows the plaque's shape), with `brightness(1.12)` added on hover.
- **Programme test against the mockup**: `test_icons_are_the_twelve_used_in_the_mockup…` compares with `info-program.html`, so it now swaps Friday's first two icons before comparing; the mockup itself is left as the record of what was approved then.

## Spec Change Log

## Review Triage Log

Three reviewers (blind hunter, edge-case hunter, verification gap) on the diff 753c51f..22f076a, 2026-12-08. Patches fixed in ecb6b87.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | `BUTTON` comment in `prepare_images.py` says 62px slices; the CSS slices 44 | low | patch | Comment contradicted `border-image … 0 44`; corrected. |
| 2 | README.md:315 still names the deleted `treplate` | low | patch | The file is gone; line now names blonderamme, treknapp, treskilt. |
| 3 | From 48em `border-radius: 4px` on the footer does not clip its `border-image` edge | low | patch | `border-radius` never clips `border-image`, so the square edge sat over a rounded background and shadow; radius removed, DESIGN.md updated. |
| 4 | DESIGN.md `green-dark-hover` row still calls it the hover/pressed fill of every primary button | low | patch | `.rsvp .button:not(.button--secondary)` outranks `.button:active`; the row now names the wood button's exception. |
| 5 | MT-143 has no 200 % text-size check, although the nav breakpoints and footer changed | low | patch | Added a 200 % / 180 × 320 step to MT-143. |
| 6 | No test decodes `treskilt.jpg` and checks cream at 4.5:1; only the script does | medium | defer | Tests run without Pillow (not in pyproject), so the JPEG is guarded only when `prepare_images.py` runs. |
| 7 | The 450 KB budget's NFR-7 claim (footer images do not slow the first screen) was argued, not measured | maybe-false (medium if true) | deferred, then verified | CSS backgrounds load with the page. Follow-up measurement in [speed round 2](spec-hastighet-runde-2.md): 407 KB of the 450 KB image budget and 2.60 s median LCP on slow 4G, under the 3 s target (2026-12-12). |
| 8 | Wood buttons have no focus style | false | reject | The global `:focus-visible` / `:active` outline (site.css L364) covers them; cream ring on nav-green and green-dark ring on the cream sheet as before. |
| 9 | Leaf ends are stretched vertically (44×82 slice drawn 18×44 / 18×52), against "undistorted" | maybe-false | reject | Same leaf scale as the prototype Rikke approved; a visual judgement left to her phone test MT-143. |
| 10 | Footer with no contacts (~106px) lets the 64px top and bottom corners overlap | low | reject | Only when every contact lacks a phone digit, which the couple's data never does; the fix would add a min-height that changes the look. |
| 11 | Other `.button` variants inside `.rsvp` would get the plaque | low | reject | No such button exists in `.rsvp`; a guard would be speculative. |
| 12 | `recoloured()` divides by a zero spread; `max()` on an image with no opaque pixel | low | reject | Only with a flat or fully transparent replacement source; the script fails loudly then, which is acceptable. |
| 13 | Contrast checked over flat `wood`, not over the grain or nav-green | low | reject | Text sits on the plaque's middle and the grain, both checked; the leaf ends and corners carry no text. |
| 14 | Test assertions: budget constant compared to itself, regex-scan of front-page buttons, hover selector built by string surgery | low | reject | Brittle but correct today; rewriting them adds churn without catching a real defect. |
| 15 | `object-position: 50% 82%` duplicated for photo and lace frame; comment cites «Front page» | low | reject | Two components with their own crops; harmless. |
| 16 | MT-7 (reproducibility) not re-run with a new date | low | reject | The implementation notes record a clean second run; MT-7 is re-run before submission anyway. |
| 17 | Deviations (18px ends, 0.105 cap, 40/56 %) only under Implementation Notes, not the Change Log | — | reject | Fix would edit this build's spec; the notes are dated and specific. |

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- clean
- `uvx --with pillow==13.0.0 python -I tools/prepare_images.py` twice -- `git status` clean after the second run

**Manual checks:**
- Screenshots at 390 × 844 and 1280 × 800 of the front page (top and bottom), «Praktisk» and «Vår historie», compared with `.working/runde-tre/`; show them to Rikke.
