---
title: 'Round four: smaller leaves on the wood, a darker footer sign without double corners, larger hero corners, a clean flower line'
type: 'feature'
created: '2026-12-08'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/spec-runde-tre-justeringer.md'
  - '{project-root}/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke tested round three ([spec-runde-tre-justeringer.md](spec-runde-tre-justeringer.md)) on her phone on 2026-12-08. The nav stays on one line, but:
- the leaves on the wood are a little too large;
- the footer sign's corners are double: each corner image carries its own piece of the sign's moulding inside the sign's edge;
- the sign is a little too light and draws too much attention;
- the corner flowers on the hero may be a little larger;
- the flower line around «Alt om helgen» is badly cut. The source (20) is white flowers on white, so the petals came out hollow.

**Approach:** The choices were made from rendered prototypes in this session. They are kept in [.working/runde-fire/](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/runde-fire/), with screenshots and scripts. The work moves into `tools/prepare_images.py`, `site.css` and DESIGN.md. Rikke made a new flower line as a transparent PNG, [25-FlowerLine.png](../planning-artifacts/ux/egne-bilder/25-FlowerLine.png).

## Boundaries & Constraints

**Always:**
- **Footer sign** (`kanter.jpg` F/G for colour, `bladstorrelse.jpg` C for leaves):
  - The corners are 36px instead of 64px.
  - Each corner image carries only the carved leaves on grain, with no moulding (`corners.py` masks the outer 17px of the 128px file with a 5px ramp). The sign's own 7px edge is the only edge.
  - The sign's grain, edge and corners are darkened by the same amount, as if under a 13 % layer of `rgb(22,13,6)`. Rikke: «fargen er fin».
- **Edges unchanged.** The moulded edges of the sign and of both wood buttons stay as they are now. Rikke rejected the flat-edge options («vi gjør ikke endring på kantene»).
- **«Svar på invitasjonen»** (the bottom sheet's primary button) is unchanged.
- **Nav «Svar»** keeps its size and edge but has slightly smaller leaves (`svar-blader.jpg`, approved «ble bra!»):
  - A plaque made from `treknapp.png` with the middle band of rows (37–45) stretched by 14 rows, 480 × 96.
  - The ends are drawn 15px wide.
  - The padding gives the same total width at every breakpoint as today (30px per side; 22 below 24em; 18 below 21.25em).
- **Hero corners** are 46 % / 62 % (the «Litt større» option in `hjorneblomster.jpg`), still covering no text.
- **Flower line:**
  - `blomsterlinje.png` is made by the pipeline from 25, cropped to its opaque box.
  - The thin straight line outside the bouquet is recoloured to the current cream line colour (about `#E7E0CC`). The stems and flowers keep their colours.
  - The file is 592px wide.
- Every file comes from `tools/prepare_images.py`, reproducibly. Cream keeps at least 4.5:1 on every pixel of every wood file. The front page stays within 450 KB, with no sideways scroll at 320px. The hero still fits 360 × 560 and 320 × 568, and forced colours still work.

**Never:**
- No envelope (part B).
- No new JavaScript.
- No change to the long button or to the edges.
- No `PRODUCT.md`/`DESIGN.md` in the repo root.

</frozen-after-approval>

## Code Map

- `tools/prepare_images.py`:
  - `BUTTON`, `prepare_wood()` (L315): add the nav plaque `treknapp-nav.png`.
  - `sign_corner()` (L284), `SIGN_CORNERS`, `SIGN_CORNER_SIZE`: mask the moulding; the output stays 128px for 36px on the page, under the 2× rule.
  - `SIGN_GRAIN` and `sign_edge()`: add the darkening; run `check_cream_contrast` on every file.
  - `CUTOUTS` L77: `blomsterlinje.png` now comes from `OWN_IMAGES / "25-FlowerLine.png"` through a new step (crop, cream line) instead of `MOCKUPS / "blomsterlinje.png"`.
- `static/css/site.css`:
  - The wood rule L663–679: give `.nav-bar__svar` its own `border-image` and `border-width`.
  - Small-phone rules at about L1980 (`max-width: 23.9987em`) and L2024 (padding 0).
  - `.footer-band` L1598–1609: 64px → 36px.
  - `.hero__corner` L739 (40 %) and L823 (56 %).
- `tests/`: the hero-corner widths `test_design_system.py` L920–933; the footer layers L705–709; `test_images.py` widths L54–63 (add `treknapp-nav.png`); `tests/helpers.py` `FRONT_PAGE_CSS` (so the wood contrast test covers the new PNG); `test_front_page.py` L253.
- Docs:
  - DESIGN.md `nav-svar`, `wood-button`, `footer-band`, `hero-corner`, `flower-divider`, contrast table;
  - `egne-bilder.md` (20 replaced by 25);
  - `static/img/README.md`;
  - `epics.md` (a dated note under Story 1.5);
  - `docs/manual-test-plan.md` (MT-143 result: Rikke, 2026-12-08, these findings; a new MT-144 for round four).

## Tasks & Acceptance

**Execution:**
- [ ] `tools/prepare_images.py` -- nav plaque, masked 128px corners, darkened sign files, flower line from 25 with a cream line; run it twice -- every file from one reproducible source.
- [ ] `static/css/site.css` -- the nav «Svar» ends and padding, the 36px corners, the hero corners at 46 % / 62 % -- the approved look.
- [ ] `tests/` -- update the pinned values; the nav plaque is covered by the cream-contrast test; a test that `blomsterlinje.png` is 592px wide, and that the sign corners are transparent along their two outer edges.
- [ ] Docs in the Code Map -- the docs agree with the code; MT-143 is recorded and MT-144 added.

**Acceptance Criteria:**
- Given a phone, when the front page renders, then «Svar» in the nav is as wide as before, with smaller undistorted leaves and the same moulded edge.
- Given the footer, when it renders, then each corner shows one edge and 36px leaves, and the sign is darker than in round three.
- Given Mona, Sigmund and Arild at 320, 360 and 390px, short and tall, when the hero renders, then the corners are larger and no corner pixel with alpha above 2 lies over text.
- Given «Alt om helgen», when it renders, then the flowers are whole and white, with no hollow petals or white halo, and the line is cream.
- Given `uv run pytest`, ruff and djlint, when run, then all pass.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest` -- all pass.
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- clean.
- `uvx --with pillow==13.0.0 python -I tools/prepare_images.py` twice -- `git status` is clean after the second run.

**Manual checks:**
- Screenshots at 390 × 844 (nav, the bottom sheet, the footer, «Alt om helgen», the hero) compared with `.working/runde-fire/`; show them to Rikke.
