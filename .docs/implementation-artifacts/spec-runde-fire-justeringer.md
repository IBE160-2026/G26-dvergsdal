---
title: 'Round four: smaller leaves on the wood, a darker footer sign without double corners, larger hero corners, a clean flower line'
type: 'feature'
created: '2026-12-08'
status: 'in-review'
baseline_commit: 'fb9b96038795b0330ad6dd7e265fe1e190e4f353'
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
- **Hero corners** are 46 % / 57 %, both corners, still covering no text. Rikke first chose 46 % / 62 % (the «Litt større» option in `hjorneblomster.jpg`, measured only for Mona). At 62 % the bottom corner lay under «Se svaret» for households that have answered. Shown Sigmund's hero with 62 % top / 57 % bottom against 57 % for both, she chose equal corners («Y», 2026-12-08).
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
- [x] `tools/prepare_images.py` -- nav plaque, masked 128px corners, darkened sign files, flower line from 25 with a cream line; run it twice -- every file from one reproducible source.
- [x] `static/css/site.css` -- the nav «Svar» ends and padding, the 36px corners, the hero corners at 46 % / 57 % -- the approved look.
- [x] `tests/` -- update the pinned values; the nav plaque is covered by the cream-contrast test; a test that `blomsterlinje.png` is 592px wide, and that the sign corners are transparent along their two outer edges.
- [x] Docs in the Code Map -- the docs agree with the code; MT-143 is recorded and MT-144 added.

**Acceptance Criteria:**
- Given a phone, when the front page renders, then «Svar» in the nav is as wide as before, with smaller undistorted leaves and the same moulded edge.
- Given the footer, when it renders, then each corner shows one edge and 36px leaves, and the sign is darker than in round three.
- Given Mona, Sigmund and Arild at 320, 360 and 390px, short and tall, when the hero renders, then the corners are larger and no corner pixel with alpha above 2 lies over text.
- Given «Alt om helgen», when it renders, then the flowers are whole and white, with no hollow petals or white halo, and the line is cream.
- Given `uv run pytest`, ruff and djlint, when run, then all pass.

## Implementation Notes

- **The hero corners are 57 % on tall screens, not 62 %.** The prototype (`hjorner.py`) measured only Mona, who has not answered. For Sigmund and Arild, who have, the deadline line is «Svar sendt … · Se svaret», longer to the right, and at 62 % the bottom corner's petals lie under it with alpha 252 at 390 × 844, 360 × 740 and 320 × 700 (60 %: 252; 58 %: 6; 57 %: 1). «Still covering no text» and the acceptance criterion win. The first build kept 62 % for the top corner and gave the bottom one its own 57 % rule; Rikke saw Sigmund's hero both ways and chose equal corners (2026-12-08), so both are 57 % from 43.75em tall and 46 % below, which is clear for all three households.
- **Nav plaque.** `taller()` stretches rows 37–45 of the finished `treknapp.png` (after recolour and cap) to 23 rows with LANCZOS on premultiplied alpha, and the result is capped again (LANCZOS can overshoot). The slice stays 44px of the file; with ends of 15px the padding is 15 / 7 / 3px, so «Svar» is 66.8, 74.8 and 90.8px at 320, 360 and 390, as in round three. Cream on its lightest pixel 5.09:1 (hover 4.93:1), the same as the bottom sheet's plaque.
- **Corners.** The moulding mask is computed with the fade in floating point, `fade × clamp((distance from the nearer outer side − 17) / 5)`, before rounding, rather than on the saved 8-bit alpha as `corners.py` did; the difference is at most one step of alpha. The files stay 128px (over twice the 36px they are shown at; about 5 KB each, noted in `static/img/README.md`).
- **Darkening.** `shaded()` mixes 13 % of `rgb(22,13,6)` into the RGB of the grain (after its cap, before JPEG), the edge and the corners; alpha is kept. Cream on the grain's lightest decoded pixel went from 4.65:1 to 5.50:1, edge and corners from 5.07:1 to at least 5.94:1.
- **Flower line.** Pixels with alpha 1–2 (a faint haze over the whole canvas, 57 702 pixels) are dropped before cutting to the opaque box (2035 × 270 of the 2172 × 724 source). The straight line's rows come from the outer tenth on each side (alpha above 32), widened by 3 rows of its soft glow; every column with alpha above 32 outside those rows is the bouquet. Columns outside the bouquet are recoloured to `#E7E0CC`. The file is 592 × 79, so the template's `height` went from 38 to 40.
- **Front page images 406 KB** of the 450 KB budget (the nav plaque adds 11 KB).
- **Screenshots and measurements**: `.working/runde-fire/resultat-390.jpg` and `maal-runde-fire.py`; results in MT-144.

## Spec Change Log

## Review Triage Log

Three reviewers (blind hunter, edge-case hunter, verification gap) on the diff fb9b960..HEAD, 2026-12-08. Patches fixed in 4466a16.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | No test checks that `treknapp-nav.png` is taller than `treknapp.png`, which the smaller leaves depend on | medium | patch | A no-op `taller()` would bring back the large leaves with every test green; the test now pins 82 and 96 rows. |
| 2 | No test checks the flower line's cream recolouring | medium | patch | Tests read only alpha; new test: the outer columns are cream and the middle is not. |
| 3 | Nothing pins the sign's darkening | medium | patch | Round three's files (5.07:1) passed the 4.5 floor; new floor of 5.9:1 on the edge and the corners. The JPEG grain stays covered only by the script (existing deferred item from round three). |
| 4 | `prepare_flower_line()` raised a bare ValueError on a changed source | low | patch | Now a clear SystemExit. |
| 5 | Stale size text (README, `CUTOUTS`, `TARGETS`: «half the sheet, 224px»); epics said the edges are unchanged; the DESIGN Wood button row; the `SIGN_SHADE` comment; entry 25 in egne-bilder | low | patch | Docs now agree with 46 % / 57 %, the darkened edge and the nav plaque. |
| 6 | MT-144 mixed the Playwright run with the phone test and gave no verdict on the flower line, sign or footer | low | patch | Verdicts added; MT-145 is the phone test, not run yet. |
| 7 | `maal-runde-fire.py` had no usage line and crashed without an argument | low | patch | Docstring with usage and a clear message. |
| 8 | Corners not measured with the deadline passed, at 180 × 320 or 1280 × 800 | medium | patch, then defer | Measured: everything is clear except Mona with the deadline passed at 1280 × 800 (alpha 252 under «Ring oss»). It is the same with round three's 40 % / 56 % (also 252), so it is not caused by this change. Deferred. |
| 9 | Mona's hero ends at 578.6px with the deadline passed at 320 × 568 and 360 × 560 | medium | defer | The same before round three (753c51f); the longer deadline-passed line causes it, not the corners. Deferred. |
| 10 | The nav leaves are stretched about 1.34× vertically, against «undistorted» | false | reject | The same geometry as `svar-blader.jpg`, which Rikke approved («ble bra!»). |
| 11 | `taller()` stretches rows that may hold leaves | false | reject | Rows 37–45 lie between the top and bottom leaves (leaves at about 5–35 and 47–77). |
| 12 | The nav plaque's top and bottom moulding is about 14 % thinner | low | reject | Part of the approved sample; the edge keeps its shape. |
| 13 | The olive straight line under the bouquet is not recoloured | low | reject | Hidden among the stems and flowers in the rendered page; checked in the screenshots. |
| 14 | Test helpers: duplicated chunk loop, filter byte above 4, non-square corner | low | reject | Correct for the committed files; hardening adds code without a real case. |
| 15 | No test ties the flower line's `height` attribute to the file | low | reject | `height: auto` in CSS, so no distortion; a layout-shift test would be speculative. |
| 16 | Hard-coded rows (37, 46) and a horizontal line assumed in the script | low | reject | Only a new source would break them, and the files are checked visually when Rikke replaces an image. |
| 17 | Spec Change Log empty; reproducibility not shown | — | reject | The fix would edit this spec; the implementer reported a byte-identical second run, re-run below. |

## Verification

**Commands:**
- `uv run pytest` -- all pass.
- `uv run ruff check`, `uv run ruff format --check`, `uv run djlint --check .` -- clean.
- `uvx --with pillow==13.0.0 python -I tools/prepare_images.py` twice -- `git status` is clean after the second run.

**Manual checks:**
- Screenshots at 390 × 844 (nav, the bottom sheet, the footer, «Alt om helgen», the hero) compared with `.working/runde-fire/`; show them to Rikke.
