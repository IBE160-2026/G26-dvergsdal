---
title: 'Speed round 3: paper sheets drawn once in Safari'
type: 'bugfix'
created: '2026-12-13'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: ['spec-hastighet-runde-2.md', 'spec-konvolutt-justering.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke, 2026-12-12, after speed round 2, verbatim: «Mye bedre, men den klarer fortsatt ikke å laste siden før jeg blar (eks, inne i program siden). Så må vente også hopper denpå plass». Measured in WebKit, the engine of Safari and of every iPhone browser (390 px, programme page, 12 scroll steps of 250 px): each step took 5–18 s with the paper sheets' torn edge (filter `#edge-b3` on `.paper-sheet::before`) and about 0.1 s without it. WebKit runs the filter again for every new piece of the page it shows. Edge scrolls the same page in 33 ms a step, with or without the edge.

**Approach:** Draw each sheet once into a picture with the same filter (the way the envelope's card was already drawn, envelope.js, 2026-12-11) and show the picture instead of the live filter. Do it only where it helps, in WebKit; other browsers keep the live filter. Rikke is away and asked Claude to decide. No page may look different.

## Boundaries & Constraints

**Always:**
- Same filter, same textures, same colours: the picture must match the live sheet, checked by screenshot diffs and by the grain's spread.
- If anything fails, the live filter stays.
- Guest pages still work fully without JavaScript (AD-1).

**Never:**
- No change to the look.
- No sideways scroll and no longer page.
- No script on the admin pages.

</frozen-after-approval>

## Implementation Notes

- **New `static/js/paper-sheet.js`, on every guest page through `wedding/base.html`** (`paper_script` block, empty in `admin_base.html`). After `load` it watches each `.paper-sheet` with a ResizeObserver and draws it 300 ms after its size settles. A sheet that changes size goes back to the live filter at once, so a picture is never stretched. Sheets of the same size share one picture.
- **Two steps, as in the envelope** (Safari turns the sheet yellow in one step). The paper (cream, fibre and grain blended with `overlay`) is drawn with a 2D canvas from the two noise tiles. Each tile is drawn once and copied out as plain pixels: drawn inside a bigger SVG, WebKit made the noise again for every tile. The torn edge is drawn by putting that paper as a PNG into an SVG with the filter.
- **Bands.** A tall sheet is drawn in bands of about 500,000 screen pixels, one at a time. Each band is drawn with 32 px of paper around it (the filter's reach), and the filter region is set in the page's own units, so the noise is the same and the bands meet with no seam. In one piece, the 3,100 px sheet on «Vår historie» held WebKit's page still for 30 s at 3x, and the test browser reloaded it.
- **Pixel for pixel.** One canvas pixel per screen pixel (up to 3x), every edge on a whole pixel, `image-rendering: pixelated`. The first version scaled the picture by a fraction of a pixel and lost half the grain: blue channel spread 3.6 → 1.7. A JPEG step lost it too. Now the spread is 3.6 in both.
- **The box.** The picture reaches at most 32 px out from the sheet (the filter region is 10 % / 15 %, but nothing shows beyond about 22 px). Otherwise the 3,100 px sheet made the page 144 px longer. A column holding a drawn sheet clips sideways (`.column:has(.is-baked) { overflow-x: clip }`). On a phone that is the screen's edge; on a wide screen it is the 16 px gutter.
- **WebKit only** (`navigator.vendor` is Apple; no feature can detect the engine). With a phone's speed in Edge (CPU 6x, 3x), drawing every sheet cost 30–50 s of one-second stalls on the long pages, where the live filter scrolled smoothly. `paperSheet.bake` still works in every browser, so the envelope's card is drawn as before.
- **envelope.js** now uses `paperSheet.bake`, `paperSheet.show` and `paperSheet.holdFor(FLAP_MS)`, so its own copy of the drawing code is gone. Nothing is drawn while the flap opens.

### Measured

| | Before | After |
|---|---|---|
| WebKit, programme page, 12 scroll steps | 84–100 s | 0.4 s (30–50 ms a step) |
| WebKit, «Vår historie», 12 steps | blank in the test browser | 0.4 s |
| WebKit, practical page, 12 steps | — | 0.5 s |
| Edge, programme page, 12 steps | 0.38 s | 0.38 s (unchanged, live filter) |

- **Time to draw (WebKit test browser, 2x):** programme page 14 s, «Vår historie» 32 s, practical page 11 s. The test browser draws everything in software, and its canvas readback has a fixed 15 s timeout (exactly 15,000 ms even on a page without the edge), so a real iPhone should be much quicker. Until a sheet is drawn, it shows the live filter, as before.
- **Screenshot diffs, drawn vs live** (Edge forced to draw, 3x; WebKit 2x): mean difference 1–3 of 255. Only along the torn edge does it reach >15, on 0.2–0.8 % of the pixels: the edge lands up to half a screen pixel off. Grain spread and mean colour match (WebKit's mean is 1 of 255 darker, the same as its SVG blending gives without the filter). The page sizes are the same.
- **Envelope** (Edge and WebKit, 2x): the card flies as a picture, the cover goes, the hero is visible, no errors.

**Follow-up for Rikke (MT-155):** on the phone, scroll the programme page and «Vår historie» right after opening them, and again after half a minute. The sheets should no longer come in blank or jump.

## Review Triage Log

A blind review subagent read the code diff without the spec (2026-12-13).

| Finding | Severity | Outcome |
|---|---|---|
| Outdated drawings were never stopped, and pictures were never freed: a sheet that keeps changing size queued one full drawing per size | high–med | Patched: each drawing asks `job.wanted()` before every band, a size no sheet has any more stops, and its blob URLs are revoked. |
| The envelope's card got `pixelated` while it is scaled during the flight | med | Patched: envelope.js shows its copies with `rendering: "auto"`. |
| Possible one-pixel seams between bands at 3x (fractional layer positions) | med | Patched: bands are a whole number of page pixels high when the ratio is whole. Checked: no seam rows in Edge 3x or WebKit 2x. |
| A failure left a cache entry stuck and drew the remaining bands for nothing | low | Patched: a failure stops the drawing, frees what was made and clears the entry, so a new size tries again. |
| The cache key ignored the screen's pixel density | low | Patched: the key has `devicePixelRatio`. |
| Forced colours switched on after load left an empty box | low | Patched: the sheets go back to the live (then flat) sheet. |
| `.column:has(.is-baked)` clips anything meant to stand out of the column; Safari 15.4–15.x has `:has` but not `overflow: clip` | low | Accepted: nothing in these columns stands out sideways, and those Safari versions are from 2022. |
| One test could never fail (`"paper-sheet" in html` matched the script tag) | low | Patched: it looks for the class. |

## Verification

- `uv run pytest -q -p no:cacheprovider`, `ruff check`, `ruff format --check`, `djlint --check .`, `makemigrations --check`.
- `tests/test_paper_sheet.py`: script on every guest page with sheets and not on admin pages; fallback; two steps, PNG, whole pixels, bands, WebKit only, no stretched picture; the CSS box and clip.

## After Rikke's phone test (2026-12-13)

Rikke, verbatim: «vår historie siden er velig treg på å laste».
- **Not the network:** the page is 471 KB.
- **The cost:** it was drawing the one tall sheet (358 × 3,025 px, about 15 million screen pixels at 3x). In Edge at CPU 6x it took 95 long tasks, 35.5 s in total, and was ready after 43 s:
  - turning each band's paper into a PNG: 10.6 s;
  - the SVG with that PNG inside being decoded and filtered: 19 s.
- **The filter itself was cheap.** A canvas filter would skip both steps, but WebKit 27.2 has none (`"filter" in context` is false).

**Change:** the filter now works on a plain white sheet in the SVG, which holds no picture.
- It is drawn twice per band, with only the shadow and with only the sheet left in `feMerge`. This gives the shadow and the torn outline.
- The paper canvas is cut to that outline (`destination-in`) and laid on the shadow, as the filter's own `feMerge` lays them.
- The outline and shadow are the filter's own. The grain inside is no longer nudged by the edge's ±4 px wave. It is the same noise, unmoved, and the spread and mean match.

| «Vår historie», Edge CPU 6x, 3x | Before | After |
|---|---|---|
| Long tasks | 95, 35.5 s in all, longest 0.67 s | 26, 7.7 s in all, longest 0.92 s |
| Sheet ready | 43 s | 16 s |

- **Look, drawn vs live:**
  - programme page grain spread: Edge 3x 3.59 vs 3.62, WebKit 2x 3.57 vs 3.58;
  - WebKit's mean is now exact (it was 1 of 255 darker);
  - edge within half a page pixel;
  - no seam rows (Edge 3x, WebKit 2x).
- **Envelope:** works in Edge and WebKit.
- **WebKit test browser:** still about 30 s for the tall sheet. There the deferred filter work lands in the compose step, about 0.4 s a band, plus its own fixed stalls. A real iPhone is much faster, but that is not measured here.
