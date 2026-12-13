---
title: Papirkanten som bilder
status: done
created: 2026-12-13
---

# Papirkanten som bilder (AD-22, versjon 2)

## Intent

Rikke after the phone test of PR #155, verbatim: «vår historie er fortsatt veldig treg. Tar lang tid fra jeg trykker på fanen til den dukker opp. bildet laster sent og når jeg blar får jeg kun den grønne bakgrunnen før arket nedover hopper på plass».

- **Why the bake was not enough:** Safari (every iPhone browser) runs the edge filter `edge-b3` over every newly shown piece of a sheet. The bake in `paper-sheet.js` replaced the filter only after the page had loaded, and Safari had already run it over the whole sheet before the first paint.
- **Decision:** the torn outline and the shadow become two pictures of the same filter, made once by a script. The browser then only lays pictures, with no filter and no script.
- **Approval:** Claude showed Rikke a side-by-side picture (today vs pictures, the programme page and «Vår historie»). She answered: «supert».

## Boundaries

- The filter in `paper-filters.html` stays. It is the source of the pictures and the fallback for browsers without `mask-border` (Firefox).
- Forced colours keep the flat sheet. The admin pages have no paper sheets.
- No change to the colours, the grain, the fibre or the sheet sizes.

## Code Map

- `tools/paper_edge.py`: runs `edge-b3` in a browser on a white sheet of 392 × 104 CSS px. The two noises are made periodic (`stitchTiles` + `feTile`) every 360 px across and 72 px down. It saves:
  - `static/img/papirkant.png`: the outline, at 3 px per CSS px, slice 72 = 24 px;
  - `static/img/papirskygge.png`: the shadow, at 2 px, slice 72 = 36 px, with the middle emptied.

  It also checks that the repeats meet without a step and that nothing touches the picture's edge.
- `static/css/site.css`:
  - Under `@supports (-webkit-mask-box-image: none) or (mask-border: none)`, `.paper-sheet::before` reaches 8 px out and is masked by the outline (`round`), and `.paper-sheet::after` gets the shadow as a `border-image` 20 px out (ink only).
  - Forced colours switch both off.
  - `.is-baked` and `.column:has(.is-baked)` are gone.
- `static/css/guest-dialog.css`: in a dialog, which scrolls at its own edge, the layer stays inside and only the mask reaches out (`mask-border-outset: 8px`). Without this, the dialog got 8 px of scroll.
- `static/js/paper-sheet.js`, `tests/test_paper_sheet.py` and the `paper_script` blocks are removed.
- `static/js/envelope.js`: the card and the flying copy are plain copies of the hero sheet. `startBaking`, `useBaked`, `holdFor` and `FLAP_MS` are removed.
- **Tests:** script lists back to before PR #154. New tests cover the edge rules, the dialog rule, forced colours, and the pictures' size against the tool's constants. Both pictures are in the front page's image budget.
- **Docs:** AD-22 rewritten, plus notes on AD-1, AD-21 and the capability map, `DESIGN.md`, `static/img/README.md`, and MT-156 (MT-155 replaced).

## Design Notes

- **Repeat lengths:**
  - **Across, 360 px:** sheets are 343–448 px wide, so `round` scales the repeat by at most about 0.86–1.16.
  - **Down, 72 px:** with one long repeat (first try: 360 px), the side of the 64 px sheet «For de som ønsker å komme tidligere» was squeezed into a jagged comb. 72 px keeps it close to today's edge.
  - **Trade-off:** the side of a tall sheet repeats every 72 px. In the comparison it reads as torn, but more even than the unique filter.
- **No step between repeats:** periodic noise is the only change to the filter. The tool measured a step of 0/255 (outline) and 1/255 (shadow).
- **Size:** 5 KB + 4 KB. The front page's images come to about 413 of 450 KB.

## Verification

- **Speed,** Safari's engine (Playwright WebKit, software-only, 390 × 844 at 3x), «Vår historie»:

  | | Today (filter) | Pictures |
  |---|---|---|
  | First paint | about 30 s | about 3 s |
  | Scroll step | 15–30 s | 0.1–1 s |

  - **Edge:** 0.3–0.7 s first paint, 30–60 ms per scroll step.
  - **What is left in the test browser:** split between the sheet's grain, the green paper tile and the mask, about 0.4 s each. The grain and the tile are SVG noise as before. They are not measured on a real iPhone.
- **Look,** compared against the live filter in Edge and WebKit:
  - same outline, shadow, grain and colour;
  - the short sheet without a comb;
  - «Vår historie» with no seams.
- **Other checks:**
  - Firefox 162 keeps the filter (`url("#edge-b3")`).
  - Forced colours: no mask, no shadow.
  - `scrollWidth` equals the viewport at 390, 260 and 180 px.
  - The envelope opens without errors in Edge and WebKit.
  - The dialog is not scrollable (before the fix: 8 px).
- **Checks:** 2426 tests and ruff, djlint and migrations green.

## Review Triage Log

- **Own review of the diff:**
  - **Dialogs scrolled 8 px:** fixed with `mask-border-outset`.
  - **A CSS comment line was too long:** reflowed.
- **Accepted:** the regular repeat on tall sheets' sides (see Design Notes). It goes to Rikke's phone test, MT-156.
