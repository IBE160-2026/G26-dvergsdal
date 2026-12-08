---
title: 'Part A of the envelope spec: the new look from round two (green, sheets, nav «Svar», hero, frames, dividers)'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: 'd9e035a27f42d05bbd20edb59f66d0794c570b46'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-konvolutt-og-nye-farger.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-58-brudeslorhjorner.html'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** On 2026-12-07 Rikke approved a new look for the guest pages in 58 prototype rounds ([parent spec](spec-konvolutt-og-nye-farger.md), «Round two», R1 and R3–R11, plus the calmer sheet texture of decision 8 and the watercolour of decision 11). The site still has the old green, lilies, lace frames and hero seal. On 2026-12-08 she split the parent spec in three and chose to build this part first. The envelope (B) and the link preview (C) are in `deferred-work.md`.

**Approach:** Build the page around the envelope as shown in [konvolutt-58-brudeslorhjorner.html](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-58-brudeslorhjorner.html), outside its `.envelope*` rules. Move it into tokens, `site.css`, the templates and the image pipeline, and update DESIGN.md to match.

## Boundaries & Constraints

**Always:**
- Values as approved: page `#5D6A54` with the prototype's calm fibre tile (fibre across and down); nav bar flat `#56634D` and nav words 20px apart; sheets `#F3EBDB` with the prototype's calmer `--grain-sheet` / `--fibre-sheet`; «Svar» on the recoloured wooden plank (egne bilder 22), cream text with a soft shadow, no border, fallback `#57402F`; no seal on the hero; watercolour 18 as `illustrasjon.jpg`; two swelled rules (84 × 4, ink); more room at the top of the hero; gypsophila corners (19) top-left and bottom-right, half the sheet wide and a little over the edge; oak frame (21) with the photo window 6.5 % in on each side, on the front page and the info pages; the light flower line (20) above and below «Alt om helgen»; gypsophila 07 stays on the RSVP sheet; no frame around the sheets.
- Tokens stay single-sourced: DESIGN.md frontmatter = `:root` in `site.css` (tested).
- Every cream-on-green, ink-on-sheet and cream-on-wood pair is at least 4.5:1, measured and written into DESIGN.md › Contrast.
- NFR-7: the front page's images stay at most 300 KB together, and each file at most 100 KB and at most twice its display width.
- No sideways scroll at 320px; the hero still fits the 360 × 560 and 320 × 568 budget in DESIGN.md.

**Never:** No envelope, cover screen, new seal, favicon or `og:image` work (parts B and C). No new JavaScript. No `PRODUCT.md`/`DESIGN.md` in the repo root.

</frozen-after-approval>

## Code Map

- `static/css/site.css` -- `:root` tokens L67/L71 and textures L185–190 (`--grain-green` gives way to a page tile with `#5D6A54` baked in); `body` L207; nav L577–647 (comment, gap L606, `.nav-bar__svar`); `.front-page` L674; hero L678–785 (`.hero__seal`, `.hero__flowers`, padding, min-height media); garlands L852–866; lace frame L909–954; small-phone nav L1898–1910.
- `guests/templates/guests/front_page.html` -- hero L52–91 (seal, gypsophila to rules and corners); garlands L116–122/L191–197; three frames.
- `guests/templates/guests/practical.html`, `our_story.html` -- frames on the info pages (L58/86/167, L25).
- `tools/prepare_images.py` -- `CUTOUTS`, `illustrasjon.jpg` and `forhandsvisning.jpg` from `04-Illustration.jpg`, `PAGE_GREEN` for the touch icon.
- `.working/` cutouts approved in the prototype: `hjorne-oppe-13.png` (480 × 238), `hjorne-nede-13.png` (480 × 284), `blomsterlinje.png` (592 × 75, light line), `ramme-eik.png` (440 × 437), `treplate-kjolig.png` (300 × 147, recoloured). `cutout-hjorner-brudeslor.py` still globs the trial PNG that was removed on 2026-12-08; its source is now `19-CornerFlowers.jpg`.
- Tests that pin old values: `tests/test_design_system.py` (TEXTURES L50, sheet L477–495, page L500–503, nav L608–651), `tests/test_images.py` (sizes L49–63, front-page budget L182), `tests/helpers.py` L27–32, `tests/test_front_page.py` L200–205, `tests/test_practical_and_story_pages.py` L208/222/312.
- `guests/views.py` `COLOUR_TOKENS` -- the style sample's colours; it follows the tokens.
- Keep: `forhandsvisning.jpg` and its source (part C), `brudeslor.png` (RSVP and the error page), `favicon-32.png` (part B).

## Tasks & Acceptance

**Execution:**
- [x] `mockups/` -- copy the five approved cutouts in as `hjorne-oppe.png`, `hjorne-nede.png`, `blomsterlinje.png`, `ramme-eik.png`, `treplate.png`; point `cutout-hjorner-brudeslor.py` at `19-CornerFlowers.jpg` -- the pipeline reads approved sources from `mockups/`.
- [x] `tools/prepare_images.py` -- add the five cutouts at twice their display width; `illustrasjon.jpg` from `18-Illustration.jpg` (`forhandsvisning.jpg` stays on 04); lift only the plank's lightest grain so cream reaches 4.5:1 behind «Svar»; `PAGE_GREEN` to `#5D6A54`; drop `lilje-*`, `blonde` and `segl.png` from the outputs, then run it -- one reproducible source of every file.
- [x] `static/css/site.css` -- the new tokens, textures, page, nav, «Svar», hero (no seal, rules, corners, padding), dividers and photo frame; rename `.lace-frame*` to `.photo-frame`, `__photo` and `__frame`; update the section comments -- the look as approved, with names that say what they are.
- [x] `front_page.html`, `practical.html`, `our_story.html` -- the markup to match: second rule above the deadline line in all three states, decorative images with `alt=""`, real `width`/`height`.
- [x] `tests/` -- update the pinned values and file lists; add tests for the tile's fill being the page-green token, for no `hero__seal` on the front page, for the two rules and the corners, and for the frame sources on every page -- regression nets for the new look.
- [x] `DESIGN.md` -- frontmatter, colour table, contrast table (new pairs and the plank), Nav bar «Svar», Hero sheet, garlands → flower line, Lace frame → Photo frame, page texture, the «no gold, no metallic» note covering the wood; `EXPERIENCE.md` where it names the seal, lilies or lace on the front page; `static/img/README.md`; `egne-bilder.md` (the trial images were removed); `docs/manual-test-plan.md` gets a manual test for the look on a phone -- docs agree with the code.

**Acceptance Criteria:**
- Given a guest link, when the front page renders, then it has no seal, has watercolour 18, two rules, two corner images, flower lines above and below «Alt om helgen» and three oak frames, and the RSVP sheet still has the gypsophila.
- Given an info page with photos, when it renders, then each photo sits in the oak frame.
- Given 320, 360 and 390px widths, when the front page is viewed, then there is no sideways scroll, the corner flowers do not cover any text, and at 360 × 560 / 320 × 568 the hero fits as before.
- Given `uv run pytest`, ruff and djlint, when run, then all pass.

## Design Notes

- The second rule goes above the deadline line in every state («Svar innen», «Svar sendt», «Svarfristen gikk ut»), so the hero looks the same before and after an answer. The prototype only showed the answered state.
- The prototype gives `.hero__corner` `z-index: 1`, which paints over text. Keep the corners behind the text, and if they still meet text at a width, make them smaller there rather than moving them out of the corner (Rikke: «must lie in the corner»).
- If the corners break the 300 KB budget, store them at 1.5× rather than as JPEG (they need alpha). Write down which you chose.
- `.photo-frame__photo` uses `top/left: 6.5%; width/height: 87%` and `aspect-ratio: 1`.

## Verification

**Commands:**
- `uv run pytest` -- all pass
- `uv run ruff check`, `uv run ruff format --check` and `uv run djlint --check .` -- clean (as in README and CI)
- `uvx --with pillow==13.0.0 python -I tools/prepare_images.py` twice -- `git status` clean after the second run

**Manual checks:**
- Screenshots at 320 × 568, 360 × 560 and 390 × 844 of the front page (unanswered and answered) and «Praktisk», compared with the prototype; show them to Rikke.

## Implementation notes (2026-12-08)

- **Corners at 2×, not 1.5×.** Stored as palette PNG at 448px (twice the widest corner, half of the 448px sheet): 27 KB and 30 KB. The front page's images, the plank included, are 284 KB (290 830 bytes) of the 300 KB budget, so the 1.5× fallback was not needed.
- **Plank at 128px** (the «Svar» button is 64px wide; 56px below 21.25em). Its lightest grain is scaled down in linear light to at most luminance 0.13, so cream is at least 5.07:1 on every pixel.
- **Two new colour tokens**, `nav-green` `#56634D` and `wood` `#57402F`, so the flat bar and the plank's fallback stay single-sourced in DESIGN.md and `:root`.
- **The page tile** is `--paper-green`; `--grain-green` is gone. Measured average `#56634D`, lightest pixel 5.13:1 with cream.
- **Short screens (below 43.75em):** `page-padding-top` 46 → 34px (no seal to clear), the hero +12px at the top and +26px at the bottom, rules 8px apart, and the corners 34 % of the sheet so the bottom one starts where the deadline line ends (504px at 360 × 560). The hero ends at 552px at 360 × 560 and 320 × 568. From 43.75em tall the prototype's values apply (+40 / +44, rules 14 / 16, corners 50 %).
- **Corners behind the text** with `z-index: -1` (above the sheet's `::before`, which comes first in the same stacking context). `.front-page` has `overflow-x: clip`, so the 12px they reach past the sheet never causes sideways scroll where the gutter is 8px.
- **Small-phone nav gap stays 8px** below 21.25em: with 20px the three words and «Svar» do not fit one line at 320px.
- **Forced colours:** the plank image is dropped and «Svar» gets a 1px `ButtonText` border.
- Manual check MT-140 (Playwright) passed; the phone run, MT-141, is open for Rikke.

## Review Triage Log

| # | Layer | Finding | Verdict | Evidence | Route |
|---|---|---|---|---|---|
| 1 | verification-gap, blind | No test guards the plank's contrast (`darken_highlights`, `PLANK_MAX_LUMINANCE`) | medium | `tests/test_images.py` reads no pixel colours of `treplate.png`; dropping the call would pass every test | patch |
| 2 | edge, blind | `.front-page { overflow-x: clip }` has no fallback before Safari 16 | medium | `site.css:689` is the only guard against the corners' 12px reach past an 8px gutter; older iPhones ignore `clip` | patch |
| 3 | edge, blind | Bottom corner at 50 % may meet the deadline line on tall, narrow screens (e.g. 320 × 700) | maybe-false | The 50 % rule (`site.css:801`) is keyed to height only; MT-140 measured 360/390 wide tall screens, not 320 × 700 | patch (measure, fix if it overlaps) |
| 4 | edge, blind | Hover `brightness(1.12)` may drop cream below 4.5:1 on the plank | false (ratio) / low (comment) | Measured from the palette: 5.07:1 at rest, 4.90:1 hovered. The CSS comment «the word keeps its colour» is wrong: the filter lightens the text too | patch (comment + DESIGN.md row) |
| 5 | blind | No `:active` pressed feedback now | false | The old `.nav-bar__svar` had only `:hover` (d9e035a `site.css:645`), no `:active` | reject |
| 6 | edge | «Svar» boundary vs the bar is about 1.5:1 after the cream border went; the row was dropped, not re-measured | low | Rikke approved «no border» (R4); WCAG 1.4.11 does not need a boundary when the label identifies the button, but DESIGN.md does not say so | patch (DESIGN.md note) |
| 7 | blind | Plank stretched by `background-size: 100% 100%` | false | The approved prototype uses the same `center / 100% 100%` (konvolutt-58 L446) | reject |
| 8 | edge, blind | `ramme-eik.png` is 440 × 437 under `aspect-ratio: 1` | low | 0.7 % stretch, not visible; a fix means re-cutting the frame | reject |
| 9 | edge, blind | Spec note says the `page-padding-top` change is short-screen only | low | True, it is global, but the fix edits this build's spec | reject |
| 10 | blind | MT-140 used for two rows | low | `docs/manual-test-plan.md:173-174` | patch |
| 11 | blind | `epics.md` Stories 1.4b and 1.5 still require seal, lily garlands, lace frame, illustration 04 | medium | AGENTS.md: planning docs updated when decisions change; the ACs now contradict the code | patch (dated change notes) |
| 12 | blind | `static/img/README.md` lost «sjekket: ingen signatur eller tekst» for the illustration | low | Checked 18 by eye on 2026-12-08: no signature or text; one line restores the record | patch |
| 13 | blind | EXPERIENCE.md has no rows for rule, corners, plank | low | All three are decorative or covered by the nav-svar row; DESIGN.md has the components | reject |
| 14 | blind | Hero padding as `calc(token + Npx)` instead of new tokens | low | Documented in DESIGN.md › components.hero-panel; no caller diverges | reject |
| 15 | blind | Screenshots not in repo | false | The manual check asks to show them to Rikke, which step 5 does | reject |
| 16 | blind | Corner cutout script writes to scratchpad; copy step manual | low | `.working/` exploration tool; the copy is written in its header comment | reject |
| 17 | blind | No test of tall-screen rule spacing | low | Static CSS values; budget measured in MT-140 | reject |
