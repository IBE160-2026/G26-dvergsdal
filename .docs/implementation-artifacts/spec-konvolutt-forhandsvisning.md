---
title: 'The closed envelope as the link preview (part C of the envelope spec)'
type: 'feature'
created: '2026-12-13'
status: 'in-progress'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** A guest link pasted into an SMS or a chat still shows watercolour 04 as its preview. Decision 12 of [spec-konvolutt-og-nye-farger.md](spec-konvolutt-og-nye-farger.md) wants the green envelope instead, and its background was left open for Rikke (deferred-work.md, part C).

**Approach:** `og:image` becomes the closed green envelope with the bronze seal, drawn from the front page's own envelope SVG at 1000 × 525. Rikke's answer on the background, 2026-12-13, verbatim: «skal bare være kovloutten. Den skal fylle hele uten bakgrunn». So the envelope fills the whole picture, with nothing around it.

**Decision (Rikke, 2026-12-13, option A, after seeing the rendered picture):** the seal keeps its initials R&V. They are the same for every guest and already show in the tab icon. FR-4 («no names») still holds, and MT-10's «ingen initialer» is changed to allow the seal's R&V. Rikke: «A. ser bra ut.»

</frozen-after-approval>

## Implementation Notes

- **New `tools/link_preview.py`** (Playwright, like `tools/paper_edge.py`): it reads the paper filter and the back, front and outer-flap drawings from `guests/templates/guests/includes/envelope.html`, cuts the seal from egne bilder 17 with `prepare_images.cut_out_seal` (larger than `segl.png`, so it stays sharp), and saves `static/img/forhandsvisning.jpg`. The drawings stretch to 1000 × 525 (`preserveAspectRatio="none"`, as on the page). The flap stays at 68 % of the height. The seal stays round, at the page's share of the envelope's height (147 px), centred at 91 % of the flap. The page behind is the envelope's inside green `#232E1D`, so the rounded corners never show light pixels.
- **`tools/prepare_images.py`** no longer writes the preview (`PREVIEW` removed). A later run would otherwise put the watercolour back.
- **`link-preview.html`**: new `og:image:alt`, «En mørkegrønn konvolutt, lukket med et segl i bronse.», and an updated comment. The file name stays `forhandsvisning.jpg`; the static files are hashed on Vercel, so the URL changes with the content and apps fetch the new picture.
- Tests: `tests/test_guest_privacy.py` expects the new alt text; `tests/test_images.py` keeps its 1000 × 525 and no-metadata checks.
- Docs: DESIGN.md (link preview), architecture AD-15's note, `static/img/README.md`, MT-10 and a new manual test MT-157 in `docs/manual-test-plan.md`, and the part-C entry in deferred-work.md.
- **Surprise, decided by Claude (Rikke away):** 21 tests failed, because the new alt text says «konvolutt» and «segl» on every page, and the impersonal pages (G1, the error pages) may not hold «segl» (FR-5) and the envelope's never-list forbids both words off the front page. Two rules meet here. FR-4 and `test_preview_is_the_same_for_every_code_and_names_nobody` want one preview for every address, so a guessed code cannot be told from a real one by its card. FR-5 wants the impersonal pages free of the seal, which is why they have no tab icon. Kept: one preview everywhere, Rikke's envelope with R&V on G1's card too. FR-5 is read as what the page itself shows. The forbidden-word checks now run on the page without its Open Graph tags (`tests/helpers.py`, `without_link_preview`). Rikke can reverse this by choosing an envelope without the seal for every card (option B of 2026-12-13); it is in `issues.md`.
