---
title: 'Envelope adjustments after Rikke''s phone test: one green, a slower flap, no white ring, no jump at the end'
type: 'bugfix'
created: '2026-12-11'
status: 'done'
route: 'oneshot'
baseline_commit: '17fbff8'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke tested the envelope (MT-153) on her phone on 2026-12-11, verbatim: «klaffen åoner seg og og kortet kommer ut og blir invitasjon. Men fargene på konvolutten er veldig ulike. Liker fargen på klaffen best. Klaffen åpner seg også for fort. Og når invitasjonen er åpnet er det en hvit markeirng rundt arket (blir borte når jeg trykker et annet sted på siden). Det er også en sånn hvit markeirng rundt konvolutten. Også hopper animasjonen litt. Eks så hopper arket på plass på slutten.»

**Approach:**
1. The outside of the envelope (the side flaps and the bottom flap) gets the flap's green `#2F3D27`. The folds still show as thin lines. The inside (the back and the flap's inside) stays a little darker, as on a real envelope.
2. The flap opens in 2.2 s instead of 1.4 s, and the later phases move by 0.7–0.8 s. This replaces decision 5's timing, by Rikke's choice.
3. There is no white ring on the invitation sheet after the opening. The sheet gets focus from the script so the next Tab starts there, but it is not something to press. There is also no ring on the envelope once it has been tapped. Keyboard focus on the envelope still shows the ring.
4. No jump at the end: the moving copy fades out over the real sheet, instead of being swapped for it in one frame.

</frozen-after-approval>

## Implementation Notes
- `envelope.html`: the side flaps and the bottom flap get `#2F3D27`, with thin fold lines on the side flaps. The inside (`#232E1D` back, `#2A3723` flap inside) is unchanged.
- `site.css`: the flap transition is 2.2 s (the z-index switches at 1.1 s). `envelope.js`: `RISE_AT` 2000, `FALL_AT` 3300, `SETTLE_AT` 5600, plus a 0.3 s fade of the copy over the shown hero.
- **The ring, decided by Claude:** `test_outline_is_never_removed` (UX-DR15, NFR-5) forbids `outline: none`, so the ring is not removed. After a tap, the envelope calls `blur()`, and `finish()` puts focus on the hero only when the opening or the skip came from the keyboard (a click with `detail` 0, or Enter, Space or Esc). Keyboard users keep the ring; a finger never sees one.
- **The jump:** measured in Edge, the copy's box matched the hero's exactly at the end (98 / 16 / 358 × 537.6 px). The jump on the phone is likely a rendering difference between the scaled copy and the real sheet. The crossfade hides any such difference. Not checked on Safari: MT-154.
- **Verified:** `uv run pytest` gave 2410 passed and 4 skipped. ruff and djlint are clean. `konvolutt-sjekk.py` (MT-152) passes every check with the new times and no focus after a tap.
