---
title: 'Speed round 2: lighter fonts'
type: 'feature'
created: '2026-12-11'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke, 2026-12-11, verbatim: «Når du er ferdig jobb med hastigheten av siden. Den er treg og bruker lang tid på å laste. Jeg blir borte i 8 timer. Så Du har god tid til å gjøre en god og grundig jobb». It builds on [spec-hastighet-2026-12-06.md](spec-hastighet-2026-12-06.md), which already added the long cache, a kept database connection and font preloads. Measured on the demo (Edge, 390 px at 3×, «Fast 4G» 9 Mbit/s with 60 ms latency, CPU 4×, no cache):
- The front page is 811 KB in 26 files, and the three fonts are 273 KB of that: EB Garamond roman 111 KB, italic 127 KB, Imperial Script 35 KB.
- The RSVP page is 262 KB, of which the roman font is 111 KB.
- Every guest opens their link for the first time, with an empty cache, usually on a phone.

**Approach:** The fonts are cut again from the same pinned sources, with the same character range. Only the OpenType features the site uses are kept, plus the browser defaults: pyftsubset's default set with `lnum`, `tnum`, `onum`, `pnum`, `smcp` and `c2sc`. All swashes, stylistic sets and other alternates go. Imperial Script, which is only used at display sizes, also drops its hinting. File names stay the same, so templates, CSS and the manifest cache are unchanged. Rikke is away and asked Claude to decide («Du har god tid til å gjøre en god og grundig jobb»). No page may look different.

## Boundaries & Constraints

**Always:**
- Same sources (google/fonts `7af0d90…`, same SHA-256), same `UNICODES` range, WOFF2, same file names.
- The pages must render pixel-identical before and after, checked by a screenshot diff.
- `static/fonts/README.md` gives the exact commands and new checksums.

**Never:**
- No change to the look.
- No new runtime dependency.
- No font from another host (AD-15).

</frozen-after-approval>

## Implementation Notes

**Measured and rejected** (2026-12-11, before this change):
- **WebP for the images:** converting today's JPEG and PNG files gives 693 → 699 KB in total. They are already sized and compressed, and the PNGs are palette-quantised. No gain.
- **The paper effects (edge filter, SVG textures):** with a warm cache at CPU 4×, LCP was 0.32–0.39 s with or without them. Not the bottleneck.
- **The server:** warm, the guest pages take 7–21 ms and make 4–9 queries locally. The cold start, about 1 s Django import plus Neon waking up, remains the known limit Rikke accepted on 2026-12-06. Pinging was chosen away then.
- **Moving the envelope's gate script before the stylesheet:** the body cannot paint before the CSS anyway, so there is no gain.
- **Narrower weight axis or no hinting for EB Garamond:** under 2 KB each. Not worth a change to the body font's hinting on Windows.

**Font sizes** (fonttools 4.68.0, brotli 1.2.1):
- roman 113,820 → 63,600 bytes
- italic 129,464 → 68,528 bytes
- On the front page, 243 KB → 132 KB for the two body fonts. Every other page saves about 50 KB.

**Imperial Script is unchanged** (a deviation from the approach). Without hinting it was 22.7 KB, but the names' anti-aliasing changed: at most a few levels at the glyph edges, seen on 10 of 42 screenshots. The intent requires pixel-identical pages. With hinting and the narrower features it was 35.3 KB against 35.6 KB, no real gain. So the committed file stays, and the README's command for it keeps `--layout-features='*'`. Rebuilt with that command it is byte-identical.

**Pixel check:**
- **Pages:** 21 pages at 390 px (2×) and 1280 px (1×), in Edge. They cover all guest pages for three households, the RSVP steps, the paid and sent pages, the style sample, the private invitation, privacy, and six admin pages (tables with `tnum`, small caps).
- **Raw result:** before against after differed only inside photos and watercolours. Image decoding varies between runs: two runs of the same version also differed there.
- **Text-only result:** with images and background images hidden, all 42 screenshots were identical.
- **WebKit, 15 pages:** the remaining differences were the same size as the run-to-run noise of the unchanged version (at most 9/255). The final run had no difference on guest pages.

**Reproducible:** the three README commands rebuild all three files byte-identically (SHA-256 checked).

**Files:**
- `static/fonts/eb-garamond-roman.woff2`, `static/fonts/eb-garamond-italic.woff2`
- `static/fonts/README.md`: commands, sizes and checksums, plus a note that a new OpenType feature needs a new cut
- `tests/test_design_system.py`:
  - `test_font_files_stay_light`, a size budget per font (NFR-7)
  - `test_body_fonts_keep_the_features_the_css_uses`, which reads the GSUB/GPOS feature tags
- `pyproject.toml`, `uv.lock`: `fonttools[woff]` as a dev dependency, for that test. Not a runtime dependency.
- `tools/text_pixel_check.py`: the pixel check as a script (`shoot` before and after, then `compare`). Rerun after the review on 36 Edge screenshots: 0 differences. One earlier run showed a single coloured speck on a torn edge on *praktisk*. A third run did not repeat it, so it was drawing noise, not text.
- `static/css/site.css`: a comment by the base type rules saying that a new `font-variant-*` needs a new font cut.
- `ARCHITECTURE-SPINE.md` AD-15 Assets: a dated note.

**Units:** the frozen Problem uses KB rounded from bytes (111 KB = 113,820 B). The README now gives bytes.

## Review Triage Log

Blind hunter, 2026-12-11 (floor N = 4, 11 findings).

| Finding | Verdict | Evidence / route |
|---|---|---|
| `tests/test_design_system.py` fails `ruff format --check` | medium | Real: wrong blank lines around the new test. Patched with `ruff format`. The full run then also stopped on `ruff check` SIM300 in the new feature test, which was rewritten as a set difference. |
| No test that the needed OpenType features survive a new cut | medium | Real: a smaller font without `smcp`/`tnum` would pass the budget. Patched: `fonttools[woff]` as a dev dependency, and a test that reads the feature tags. |
| README says `onum`/`pnum` are in use | low | Real: the body sets `lining-nums`. Patched: the README says they are kept as a margin. |
| The new test does not cite its requirement | low | Patched: NFR-7 in the docstring. |
| No measured "after" result | medium | Real. The demo serves `main` only, so it is measured after the merge and recorded in a follow-up section below. |
| The pixel check cannot be repeated | medium | Real (criterion 3). Patched: `tools/text_pixel_check.py`. |
| The frontmatter status is stale | low | Patched at finalize: `done`. |
| Mixed units (KB/KiB, 126 vs 127) | low | Patched: the README gives bytes. The frozen Problem is left as written, with a note on units in the Implementation Notes. |
| Unquoted `$FT` with `[woff]` can glob | low | Real in zsh. Patched: the full quoted command on each line. |
| The architecture document was not updated | low | Patched: dated note in AD-15 Assets. |
| The rule for new features lives only in the font README | low | Patched: a comment by the base type rules in `site.css`. |

## Measured after the merge (2026-12-12)

- **Page weight on the demo** (same setup as the Problem, no cache):
  - front page 811 → 702 KB
  - RSVP page 262 → 213 KB
  - The fonts went from 273 KB to 164 KB.
- **«Fast 4G»** (9 Mbit/s): LCP was 1.5–2.2 s, the same as before within the noise. At that speed 111 KB is only about 0.1 s.
- **«Slow 4G»** (1.6 Mbit/s, 150 ms latency, CPU 4×): measured locally, same server, three runs each after a warm-up run, old fonts against new.

| Page | LCP before → after (median) | Load before → after |
|---|---|---|
| Front page, first visit (envelope) | 3.31 s → 2.60 s | 5.12 s → 4.64 s |
| RSVP page | 2.51 s → 2.33 s | 2.45 s → 2.28 s |

On slow 4G the front page now shows its content within NFR-7's 3 s. The cold start (about 2 s after a few idle minutes) comes on top, and is still the known limit.

## Phone check · 2026-12-14

After the optimization was deployed, Rikke checked the site on her phone and confirmed that it feels faster: «hastigheten er bedre ja». This is a subjective user check and is separate from the measured 2.60 s slow-4G LCP above. The roughly 2-second cold start after a pause remains the known hosting limitation.
