---
title: 'The envelope opening, a green envelope in the link preview, and the deeper green palette'
type: 'feature'
created: '2026-12-07'
status: 'ready'
route: 'full'
review_loop_iteration: 0
context:
  - '.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-58-brudeslorhjorner.html'
  - '.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-14-gyllen.html'
  - '.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/DESIGN.md'
  - '.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/EXPERIENCE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Rikke (2026-12-07, verbatim): «Når jeg sender lenken til invitasjonen ønsker jeg at bilde ikke skal være området i akvarell de ser på SMS før de trykker, men en grønn konvolutt. […] Ønsker at vi også nå lager animasjonen hvor konvolutten åpner seg og at invitasjonen kommer ut. Når en gjest trykker på konvolutten skal bilde 15 […] fylle skjermen med konvolutten liggende oppå i midten. […] Det skal over stå "Du er invitert", og under stå "Trykk på konvolutten for å åpne invitasjonen". Så skal Konvolutten åpne seg og invitasjonen skal komme ut av konvolutten og ta over skjermen og se slik ut som den gjør nå.»

This is the envelope reveal that the PRD (3.3), EXPERIENCE.md (G13, *Envelope reveal [If time]*) and DESIGN.md (*Envelope reveal [If time]*) already planned, now moved into scope and reshaped by Rikke: the guest starts it with a tap, instead of it playing on its own. While refining the envelope over 14 prototype rounds, Rikke also chose a new page green, a warmer sheet, calmer textures, more space in the nav bar, a new seal and a new hero watercolour.

**Approach:** Build what Rikke approved in the final prototype, [konvolutt-14-gyllen.html](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-14-gyllen.html) (served from the repo root, e.g. `python -m http.server`, because it loads `/static/…`). The prototype's markup, CSS and script are the reference. They are not production code: they must be split into a template component, `site.css` and a `static/js` file, and they must meet the rules below.

### Decisions Rikke made (2026-12-07, in order)

1. **Cover screen** before the invitation: picture 15 (`15-Bakgrunn.jpg`) fills the screen (`cover`), with a dark scrim so the cream words read (Rikke: the white text was hard to read). «Du er invitert!» above (with the exclamation mark, Rikke's change), in Imperial Script, 3.75rem. «Trykk på konvolutten for å åpne invitasjonen» below, EB Garamond 1.375rem, weight 500, not italic.
2. **The envelope** is drawn in code (SVG) after Rikke's reference picture 16 (`16-Konvolutt.jpg`, a product photo used only as a reference, not on the site): rounded flap, side flaps and bottom flap in their own shades, paper texture, **straight soft edges** (Rikke twice found the wavy edge «hakkete»; the wave was removed). Same colour as the new page green (decision 6). Size `min(84vw, 380px)`, ratio 750 : 510.
3. **The seal rides with the flap** (Rikke: «ikke bare fordufter, men blir med flappen»). It turns with the flap and disappears behind it, as on a real envelope. The sheet's own seal fades in only as the sheet becomes the invitation, so two seals are never seen at once.
4. **The sheet never jumps over the envelope** (Rikke). It rises a little out of the pocket, then stays still while the envelope **falls in one continuous movement down and out of the screen** (Rikke rejected a stop and a second fall; the open flap must leave the screen too, or the end stutters). Only then does the sheet move into place as the hero.
5. **Timing**, after «går litt for fort»: tap → flap opens 0–1.4 s · sheet rises 1.3–2.5 s · envelope falls 2.6–4.8 s · sheet becomes the hero and the cover fades 4.9–6.3 s. A second tap during the animation jumps straight to the invitation.
6. **Page green `#2F3D27`** («A», a deep green, less blue than `#2E3C29`, not yellow), replacing `#5A6C48`. Rikke went through olive (too olive), forest, bottle and bark greens before choosing it.
7. **Page texture**: the envelope's paper texture, calm (few light specks, almost no cloudy blotches), with fibres **both across and down** (Rikke). The nav bar gets the same texture, so bar and page match.
8. **Sheet cream `#EDE2CC`** («A litt varmere», replacing `#EBE4D5`), with a calmer sheet texture (weaker grain and fibre: values in the prototype's `<style>`).
9. **Nav words** 20px apart instead of 12px (Rikke: «litt mer luft»). Checked to fit on one line at 360 px.
10. **New seal**: `Varm gyllen bronseforsegling med R&V.png` (matte warm bronze, after 14 seal trials made from the prompt Claude wrote). It replaces `segl.png` everywhere: envelope, hero, favicon and home-screen icon. DESIGN.md's «no gold, no metallic» is relaxed for this one image, by Rikke's choice.
11. **New hero watercolour**: `Akvarell av klokkehus og trehus.png`, replacing egne-bilder 04 as `illustrasjon.jpg`.
12. **Link preview** (`og:image`): a green envelope instead of the watercolour (Rikke's first request). Render the closed envelope with the seal from the same SVG at 1000 × 525. The background is not settled: show Rikke a rendered choice before committing it (memory: show, don't explain).

### Rules that still hold

- First visit only (stored on the phone); skipped entirely under `prefers-reduced-motion: reduce`, without JavaScript, or without storage. Then the page opens straight to the invitation, as today.
- The invitation stays in the page underneath for screen readers. The envelope is a `<button>` with the name «Åpne invitasjonen»; keyboard works (Enter/Space); focus and scroll end at the top of the invitation.
- No flash of the invitation before the cover on a first visit, and no cover flash on later visits.
- The front page so far has no JavaScript (Story 1.5, oversikt.md «Det virker uten JavaScript»). The envelope is the exception: progressive enhancement only; without scripts nothing changes. Write this down as a decision in the architecture docs.
- Contrast: re-check every token pair in DESIGN.md › Contrast against `#2F3D27` and `#EDE2CC` (e.g. `green-dark` buttons and the «Svar» button on the new green).
- Front-page image budget (NFR-7, ≤ 300 KB): picture 15 is loaded only for the cover, on first visit; count it, and size it with `tools/prepare_images.py`.

</frozen-after-approval>

## Split on 2026-12-08

Rikke split this spec in three. Part A, the new look from round two, is built in [spec-runde-to-nytt-utseende.md](spec-runde-to-nytt-utseende.md). Part B, the envelope reveal, and part C, the envelope as the link preview, are in [deferred-work.md](deferred-work.md) and get their own specs. The decisions below stay the record for all three.

## Round two: what Rikke changed later on 2026-12-07

After the spec above was approved, Rikke went through 44 more prototype rounds the same evening (`konvolutt-15` to `konvolutt-58-*.html`) and changed the page around the envelope. She renegotiated the intent herself, so the decisions below **replace** the ones they name. The reference for the page is now [konvolutt-58-brudeslorhjorner.html](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/konvolutt-58-brudeslorhjorner.html). The envelope, its animation and the cover screen are still as in `konvolutt-14-gyllen.html` and decisions 1–5 and 12.

Rikke closed the round with «da er jeg omsider fornøyd» / «da er jeg fornøyd. klar til å avslutte denne chatten og begynne byggingen i en ny».

| # | Decision | Replaces | How Rikke got there |
|---|---|---|---|
| R1 | **Page green `#5D6A54`** with the calm fibre texture (fill `#5D6A54` in the tile). | 6 | Between two trials: `#5E6A51` was «litt for gul», `#5C6A57` «bitte litt for blå». She rejected smooth deep greens, spring pastels («for barnslige … et klassisk bryllup»), olive («for mose og gult»), white, ivory and other light backgrounds, two of her own long watercolours as page background, and swapping the colours (green sheets on cream). |
| R2 | **The envelope keeps its deep green** (`#2F3D27` and its shades), so it is darker than the page. | part of 2 | The envelope was approved before R1 and was not changed. |
| R3 | **Nav bar flat**, no texture, `#56634D` (the measured average of the textured page, so bar and page match). | 7 (nav part) | «menylinje har glatt bakgrunn i samme farge». A wooden nav bar was tried and rejected. |
| R4 | **«Svar» button on a wooden plank**: egne bilder 22, colour-matched to the oak frame in R8 (same mean and spread per channel; Rikke: «samme farge og tone som rammene … kjøligere»). Cream text with a soft shadow, no border; fallback colour `#57402F`. | DESIGN.md nav «Svar» | Pink was rejected («ikke rosa knapp»). Check the contrast of cream on the darkest wood. |
| R5 | **Sheet cream `#F3EBDB`** («hakket hvitere»). | 8 (colour only; the calmer texture stays) | |
| R6 | **No seal on the invitation sheet.** The seal appears only on the envelope. | 10 (hero part) | |
| R7 | **Hero sheet:** watercolour 18 at the top (decision 11 stands); **two swelled rules** instead of the gypsophila in the middle (84 × 4 px, 1.6 px thick in the middle, 0.4 px at the ends, ink colour): one under «inviterer dere til sitt bryllup», one above «Svar sendt …»; more room at the top of the sheet; **egne bilder 19 (gypsophila branches) in the top-left and bottom-right corners**, half the sheet wide and reaching a little over the edge onto the green. | 11 kept; DESIGN.md hero flowers | Rejected: five other rule shapes, apple-blossom corners, a cooler watercolour, the same without sky, a fjord crop and the line drawing 05. Corner flowers must lie in the corner, not slant into the text. |
| R8 | **Photo frames:** egne bilder 21 (oak with carved leaves) replaces the lace frame 11, in «Alt om helgen» and on the info pages. The photo window is 6.5 % in from each side. | DESIGN.md lace-frame | Tried: a cream frame, a darker ornate frame. |
| R9 | **Dividers around «Alt om helgen»:** egne bilder 20 (thin line with a small gypsophila bouquet) replaces the lilies 09/10. On green the line is drawn light, because the olive line disappears there. | DESIGN.md garlands | Tried: apple-blossom arcs and two gypsophila rows. |
| R10 | **RSVP sheet:** the gypsophila from egne bilder 07 stays (180 px). | — | Tried: lilies 08, an apple-blossom branch, a gypsophila row. |
| R11 | **Sheets have no frame.** | — | A dark wooden frame around both sheets was tried and dropped. |

**Bug found in the prototype and fixed:** `.envelope svg { width: 100%; height: 100% }` also stretched the hero rule inside the card copy, so it grew to 262 px during the opening. Fixed with `.envelope .hero__rule { width: 84px; height: 4px; }`; the build must keep that rule (or scope the envelope selector to its own SVGs).

**For the build:** update DESIGN.md (colours, nav «Svar», hero, garlands, lace frame → wood frame, the «no gold, no metallic» note now also covers the wood), the contrast table for `#5D6A54`, `#56634D` and `#F3EBDB`, and the image pipeline for 19–22. The prototype cutouts show the method: [cutout-hjorner-brudeslor.py](../planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/.working/cutout-hjorner-brudeslor.py) for 19 (petal mask plus soft shadows, petals lightened), white-to-transparent with a light line for 20, and plain transparent PNGs for 21 and 22 (22 recoloured to match 21).

## Plan

1. **Images** — numbered sources 15–22 are in `egne-bilder/` and described in `egne-bilder.md` (Rikke's trial PNGs stay out of git). Extend `tools/prepare_images.py`: new seal → `segl.png`, `favicon-32.png`, `apple-touch-icon.png` (cut out like `.working/cutout-segl-2.py`), new `illustrasjon.jpg`, the cover background, and the envelope preview. Update `static/img/README.md` and `tests/test_images.py`.
2. **Palette and page** — `--color-page-green`, `--color-panel-cream`, page/sheet textures, the flat nav, the nav gap, the wooden «Svar», the hero (rules, corners, no seal), the wood frames and the new dividers in `site.css` and the templates (round two, R1–R11); update the design-system tests that pin them.
3. **Envelope** — template component (cover + SVG envelope), CSS, `static/js/envelope.js`; include only on the front page.
4. **Link preview** — new `og:image` and `og:image:alt`; update `test_guest_privacy.py`.
5. **Docs** — DESIGN.md (colour table, contrast table, Envelope reveal component, seal and illustration rows, «no gold» exception), EXPERIENCE.md (G13 and Envelope reveal acceptance, the «only thing that moves» rule), PRD addendum and section 3.3, epics, architecture (the JavaScript exception), README if commands change, change log.
6. **Tests and checks** — automated tests for what can be tested (markup, first-visit flag, reduced motion branch, no-JS fallback); a manual test (MT-) for the animation on a real phone; Impeccable `audit` on the result.

## Verification

- `uv run pytest`, ruff and djlint clean.
- Manual: first visit on a phone (cover → tap → animation → hero), second visit straight to the invitation, reduced motion, no JavaScript, keyboard only, 360 × 560 and 320 × 568, and the link pasted into SMS/Messenger shows the envelope.
