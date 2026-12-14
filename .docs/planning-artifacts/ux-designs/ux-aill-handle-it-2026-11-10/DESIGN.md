---
name: "AI'll handle it"
description: "Rikke & Valdemar's wedding invitation as a website: warm white paper sheets with soft hand-made edges on a fibre-textured green page, gypsophila branches in the invitation's corners, a white flower line around «Alt om helgen», pictures in carved oak frames on the front page and cream lace frames on the info pages, walnut-plaque buttons, a carved wood sign as the footer, a script name line and printed-invitation body text. Light only."
status: final
created: 2026-11-10
updated: 2026-12-09
colors:
  page-green: '#5D6A54'
  nav-green: '#56634D'
  wood: '#57402F'
  green-dark: '#344628'
  green-dark-hover: '#2C3A20'
  seal: '#344628'
  panel-cream: '#F3EBDB'
  ink: '#3B372F'
  ink-muted: '#5E594F'
  cream-on-green: '#F5EEDF'
  field-surface: '#F7F2E7'
  field-border: '#5E594F'
  divider: '#C8BFAE'
  focus-on-panel: '#344628'
  focus-on-green: '#F5EEDF'
  error: '#7C3B1D'
  success: '#3D5A2A'
  warning: '#765012'
  scrim: '#141A0C'
typography:
  display-names:
    fontFamily: 'Imperial Script'
    fontSize: 48px
    fontWeight: '400'
    lineHeight: '1.15'
  signature:
    fontFamily: 'Imperial Script'
    fontSize: 40px
    fontWeight: '400'
    lineHeight: '1.1'
  heading-page:
    fontFamily: 'EB Garamond'
    fontSize: 32px
    fontWeight: '400'
    lineHeight: '1.2'
  heading-section:
    fontFamily: 'EB Garamond'
    fontSize: 32px
    fontWeight: '400'
    lineHeight: '1.2'
  topic-title:
    fontFamily: 'EB Garamond'
    fontSize: 21px
    fontWeight: '400'
    lineHeight: '1.2'
  button-small:
    fontFamily: 'EB Garamond'
    fontSize: 19px
    fontWeight: '400'
    lineHeight: '1.1'
  heading-card:
    fontFamily: 'EB Garamond'
    fontSize: 26px
    fontWeight: '400'
    lineHeight: '1.3'
  date-line:
    fontFamily: 'EB Garamond'
    fontSize: 23px
    fontWeight: '400'
    lineHeight: '1.3'
    letterSpacing: '0.14em'
  place-line:
    fontFamily: 'EB Garamond'
    fontSize: 20px
    fontWeight: '400'
    lineHeight: '1.3'
    letterSpacing: '0.08em'
  lead-in:
    fontFamily: 'EB Garamond'
    fontSize: 24px
    fontWeight: '400'
    lineHeight: '1.4'
  invites:
    fontFamily: 'EB Garamond'
    fontSize: 20px
    fontWeight: '400'
    lineHeight: '1.3'
  button:
    fontFamily: 'EB Garamond'
    fontSize: 21px
    fontWeight: '400'
    lineHeight: '1.3'
  body:
    fontFamily: 'EB Garamond'
    fontSize: 20px
    fontWeight: '400'
    lineHeight: '1.5'
  label:
    fontFamily: 'EB Garamond'
    fontSize: 20px
    fontWeight: '600'
    lineHeight: '1.4'
  jump-links:
    fontFamily: 'EB Garamond'
    fontSize: 19px
    fontWeight: '400'
    lineHeight: '1.2'
    letterSpacing: '0.08em'
  nav-button:
    fontFamily: 'EB Garamond'
    fontSize: 19px
    fontWeight: '400'
    lineHeight: '1'
  nav-words:
    fontFamily: 'EB Garamond'
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.2'
    letterSpacing: '0.02em'
  small:
    fontFamily: 'EB Garamond'
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.45'
  admin-heading:
    fontFamily: 'EB Garamond'
    fontSize: 22px
    fontWeight: '600'
    lineHeight: '1.25'
  admin-title:
    fontFamily: 'EB Garamond'
    fontSize: 28px
    fontWeight: '400'
    lineHeight: '1.2'
  admin-body:
    fontFamily: 'EB Garamond'
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.4'
rounded:
  sm: 3px
  md: 4px
  sheet: 5px
  full: 9999px
spacing:
  '1': 4px
  '2': 8px
  '3': 12px
  '4': 16px
  '5': 20px
  '6': 24px
  '7': 32px
  gutter: 16px
  gutter-narrow: 8px
  gutter-small-phone: 12px
  hero-padding-inline-small-phone: 10px
  page-padding-top: 34px
  hero-padding-top: 26px
  hero-padding-bottom: 22px
  hero-padding-inline: 20px
  admin-panel-padding: 12px
  admin-gap: 8px
  content-max: 480px
  target-min: 44px
  button-height: 52px
  nav-height: 64px
  scroll-gap: 12px
  focus-width: 3px
  focus-offset: 3px
components:
  page:
    background: '{colors.page-green}'
    texture: 'the page-green paper tile (--paper-green, round two R1): fine grain, fibre across and down, a faint cloud; page-green baked in as its fill, no blend mode'
    paddingTop: '{spacing.page-padding-top}'
  nav-bar:
    background: '{colors.nav-green}'
    texture: 'none (flat, the measured average of the textured page, so cream text keeps 5.53:1)'
    height: '{spacing.nav-height}'
    padding: '8px 12px 8px 16px'
    hairline: 'box-shadow 0 1px 0 rgba(245,238,223,.22), takes no height; 1px CanvasText border under forced colors'
    position: 'sticky top 0, only when the viewport is >= 400px tall and >= 20em (320px at the default text size) wide'
  nav-words:
    foreground: '{colors.cream-on-green}'
    typography: '{typography.nav-words}'
    gap: '20px; 8px below 21.25em'
    underline: 'none; current page 2px, offset 4px'
    minHeight: '{spacing.target-min}'
  nav-svar:
    background: '{components.wood-button}'
    foreground: '{colors.cream-on-green}'
    minHeight: '{spacing.target-min}'
    image: 'treknapp-nav.png: the wood-button plaque with its middle rows (37-45) stretched by 14 rows, 480 x 96, ends 15px on the page (border-image 0 44 fill / 0 15px stretch), so the leaves are smaller at the same height (round four)'
    padding: '0 15px inside the 15px leaf ends; 0 7px below 24em; 0 3px below 21.25em (and a 4px gap to the words): the same width as with the 18px ends and 0 12px / 0 4px / 0 of round three'
    typography: '{typography.nav-button}'
  wood-button:
    image: 'treknapp.png (egne bilder 23, walnut plaque, recoloured to the oak frame, lightest grain capped at luminance 0.13)'
    slice: 'border-image 0 44 fill / 0 18px stretch: only the two carved-leaf ends, 44px of the 480px file, 18px on the page; the middle stretches'
    fallback: '{colors.wood} under the middle (background-clip padding-box)'
    foreground: '{colors.cream-on-green}'
    textShadow: '0 1px 2px rgba(0,0,0,.6)'
    shadow: 'filter drop-shadow(0 2px 3px rgba(10,14,6,.35))'
    hover: 'the same drop shadow plus brightness(1.12)'
    border: 'none; 1px ButtonText (2px on the primary button) under forced colors, image dropped'
    use: 'the nav «Svar», the primary button in the front page bottom sheet («Svar på invitasjonen», «Se eller endre svar», «Se hele svaret») and, since round five 2a, the form steps'' forward button («Fortsett», «Se over svarene»); not the secondary buttons, «Send svaret» or the dialogs'' buttons'
  paper-sheet:
    background: '{colors.panel-cream}'
    texture: 'grain-sheet + fibre-sheet (the calmer pair of 2026-12-07), overlay'
    radius: '{rounded.sheet}'
    edge: 'filter edge-b3: soft wave, fine fibre, same colour as the sheet, no rim'
    shadow: 'part of edge-b3: blur 3.2px, offset 0 2.5px, #141A0C at 42 %'
    layer: 'colour, texture, edge and shadow on ::before behind the content'
    fallback: 'flat {colors.panel-cream} with {rounded.sheet} under forced-colors or without filter support'
  panel:
    sheet: '{components.paper-sheet}'
    foreground: '{colors.ink}'
    padding: '24px 22px 14px'
  hero-panel:
    sheet: '{components.paper-sheet}'
    foreground: '{colors.ink}'
    padding: '{spacing.hero-padding-top} + 12px, {spacing.hero-padding-inline}, {spacing.hero-padding-bottom} + 26px; from 43.75em tall + 40px at the top and + 44px at the bottom'
  rsvp-panel:
    sheet: '{components.paper-sheet}'
    foreground: '{colors.ink}'
    padding: '26px 22px 24px'
    jumpTarget: 'cleared by html scroll-padding-top (nav-height + scroll-gap); no scroll-margin'
  wax-seal:
    image: 'mockups/segl.png (Rikke, image tool; cut out to transparent PNG)'
    use: 'source of the tab and home-screen icons only; not on the page since round two (R6)'
  hero-illustration:
    image: 'ux/egne-bilder/18-Illustration.jpg (watercolour of the bell house and main house, Rikke, image tool)'
    width: 262px
    height: auto
    marginTop: '-12px (its top is empty sky)'
    blend: 'mix-blend-mode: darken; normal under forced-colors'
  hero-rule:
    shape: 'swelled rule, 84 x 4, 1.6px thick in the middle and 0.4px at the ends (inline SVG)'
    colour: 'currentColor ({colors.ink} on the sheet)'
    placement: 'under the invites line and above the deadline line, in every state'
    margin: '8px auto; 14px auto 16px from 43.75em tall'
  hero-corner:
    image: 'mockups/hjorne-oppe.png and mockups/hjorne-nede.png (egne bilder 19, gypsophila branches, petals lightened)'
    width: '57% of the hero sheet from 43.75em tall, both corners (the largest size clear of «Svar sendt … · Se svaret»); 46% below, so they never meet the text (50% / 34% until round three, 56% / 40% until round four)'
    position: 'top -18px left -12px; bottom -18px right -12px'
    layer: 'z-index -1: above the sheet layer, behind the text'
  flower-divider:
    image: 'mockups/brudeslor.png (gypsophila, Rikke, image tool; cut out to transparent PNG)'
    width: '180px in the RSVP sheet and on the no-valid-link and error pages'
    blend: 'none (white petals must stay white)'
  flower-line:
    image: 'ux/egne-bilder/26-FlowerLineWhite.png (Rikke, transparent PNG: a thin line with a small gypsophila bouquet, all white), its faint haze (alpha up to 8) dropped and cut to its opaque box, colours kept (round five; 25 with a cream line in round four, 20 before that)'
    width: 296px
    spacing: '8px below the top line; 14px above the bottom line'
    blend: 'none'
  details-section:
    background: 'none: directly on the textured {colors.page-green}, no sheet'
    foreground: '{colors.cream-on-green}'
    heading: '{typography.heading-section}, italic, centred'
    headingRule: '1px rgba(245,238,223,.5) under the heading, 12px below the text, 6px inset'
    padding: '0 2px 4px'
  topic-row:
    layout: 'picture left, text right, top-aligned, gap 14px'
    padding: '20px 0 6px'
    title: '{typography.topic-title}'
    text: '{typography.body}, italic'
  photo-frame:
    image: 'mockups/ramme-eik.png (egne bilder 21: dark oak with carved leaves)'
    width: 136px
    aspectRatio: '1'
    photoWindow: 'top and left 6.5%, width and height 87%; photo object-fit cover, under the frame'
    shadow: 'drop-shadow 0 2px 3px rgba(10,14,6,.4)'
    use: 'front page only (the topic rows); the info pages use {components.lace-frame}'
  lace-frame:
    image: 'mockups/blonde.png (egne bilder 11: cream lace)'
    width: '220px, centred at the top of the sheet body, 6px above and 14px below (4px / 16px on the story sheet)'
    aspectRatio: '932 / 901'
    photoWindow: 'top 5.3%, left 5.2%, width 89.6%, height 89.4%; photo object-fit cover, under the lace'
    shadow: 'drop-shadow 0 1px 1.5px rgba(10,14,6,.35)'
    use: 'the info pages («Praktisk», «Vår historie»), back in round three'
  programme-timeline:
    line: '1px rgba(59,55,47,.45), centred, along the whole list, 6px in from its top and bottom'
    dot: '6px circle in {colors.ink} on the line, level with the time'
    layout: 'events alternate right-aligned left of the line and left-aligned right of it, 18px from the line; each event overlaps the one before by 36px in height'
    time: '{typography.small}, lining and tabular figures, letter spacing 0.04em'
    name: '{typography.body}, italic, line height 1.25'
  programme-icon:
    image: 'mockups/ikoner/ikon-01-fjelltur.png … ikon-12-avreise.png (Rikke, image tool; cut out and recoloured to {colors.ink})'
    size: 56px
    position: 'above the time, on the line side, aligned with the text, 4px below'
    forced-colors: 'on a white circle (forced-color-adjust: none, 4px padding) so the dark PNG stays visible on a dark contrast theme (Rikke, 2026-11-21)'
  good-to-know:
    rule: '1px rgba(59,55,47,.25) above, 14px above the rule, 10px below'
    heading: '{typography.body}, italic («Godt å vite»)'
    list: 'bulleted, {typography.body}'
  story-sheet:
    sheet: '{components.paper-sheet}'
    foreground: '{colors.ink}'
    padding: '22px 22px 18px'
    photo: '{components.lace-frame}, centred under the heading'
    chapterLine: '{typography.body}, italic, 18px above, 4px below'
    closing: '{typography.body}, italic, centred, 18px above'
    signature: '{typography.signature}, centred'
  voluntary-line:
    foreground: '{colors.cream-on-green}'
    typography: '{typography.body}, italic, centred'
    margin: '6px 10px 0, under the jump links'
  early-sheet:
    sheet: '{components.paper-sheet}'
    foreground: '{colors.ink}'
    element: 'details, closed by default; no script'
    margin: '20px above, between the voluntary line and Friday'
    padding: '8px 22px, so the focus ring of the summary lies on the sheet, not on the green (the narrow gutter below 16.25em)'
    summary: '{typography.small}, italic; min height 48px, padding 10px 0; the browser marker hidden'
    chevron: 'thin, 9px, two 2px borders in currentColor, on the right; still, points down closed and up open (no transition); CanvasText under forced colors'
    open: '1px rgba(59,55,47,.35) hairline under the summary, 10px below it, then {typography.body} paragraphs 10px apart; strong at 600'
  info-page-title:
    foreground: '{colors.cream-on-green}'
    typography: '{typography.heading-page}, italic, centred'
    rule: '1px rgba(245,238,223,.5) under the title, 12px below the text, 6px inset'
  back-link:
    foreground: '{colors.cream-on-green}'
    typography: '{typography.body}'
    underline: '1px, offset 4px'
    minHeight: '{spacing.target-min}'
  jump-links:
    foreground: '{colors.cream-on-green}'
    typography: '{typography.jump-links}, small capitals'
    layout: 'centred lines of two or three words, middle dot between words (decorative), no underline'
    rowHeight: '{spacing.target-min}'
  info-sheet:
    sheet: '{components.paper-sheet}'
    foreground: '{colors.ink}'
    padding: '22px 22px 12px'
    gap: 20px
    heading: '{typography.heading-card}, italic, left'
    headingRule: '1px rgba(59,55,47,.35) under the heading, 8px below the text'
    jumpTarget: 'cleared by html scroll-padding-top (nav-height + scroll-gap); no scroll-margin'
  button-on-green:
    background: 'transparent'
    foreground: '{colors.cream-on-green}'
    border: '1.5px solid {colors.cream-on-green}'
    radius: '{rounded.md}'
    minHeight: '{spacing.target-min}'
    padding: '0 14px'
    typography: '{typography.button-small}'
  button-primary:
    background: '{colors.green-dark}'
    foreground: '{colors.cream-on-green}'
    hover: '{colors.green-dark-hover}'
    border: '2px solid transparent'
    radius: '{rounded.md}'
    minHeight: '{spacing.button-height}'
    typography: '{typography.button}'
  button-secondary:
    background: '{colors.panel-cream}'
    foreground: '{colors.green-dark}'
    border: '1.5px solid {colors.green-dark}'
    hover: 'border 3px'
    radius: '{rounded.md}'
    minHeight: '{spacing.target-min}'
  button-destructive:
    background: '{colors.panel-cream}'
    foreground: '{colors.error}'
    border: '1.5px solid {colors.error}'
    hover: 'border 3px'
    radius: '{rounded.md}'
    minHeight: '{spacing.target-min}'
  focus-ring:
    width: '{spacing.focus-width}'
    offset: '{spacing.focus-offset}'
    onPanel: '{colors.focus-on-panel}'
    onGreen: '{colors.focus-on-green}'
  link-more:
    foreground: 'inherit'
    underline: '1px, offset 4px; 2px on hover/pressed'
    minHeight: '{spacing.target-min}'
  lead-in:
    foreground: '{colors.cream-on-green}'
    typography: '{typography.lead-in}'
    padding: '26px 10px 22px'
  footer-band:
    background: 'treskilt.jpg (egne bilder 24, the board without edge or leaves, recoloured to the oak frame, lightest grain capped at luminance 0.105), once, cover, never repeated, over {colors.wood}'
    edge: 'treskilt-kant.png as border-image 14 / 7px stretch'
    corners: 'treskilt-oppe-venstre/-oppe-hoyre/-nede-venstre/-nede-hoyre.png, 36px, fading into the grain, no moulding of their own (64px with their own moulding until round four)'
    shade: 'grain, edge and corners darkened alike, as under a 13 % layer of rgb(22,13,6) (round four)'
    foreground: '{colors.cream-on-green}'
    textShadow: '0 1px 2px rgba(0,0,0,.6)'
    padding: '22px 16px 26px'
    width: 'full width on a phone; from 48em a centred sign, max 640px, margin 0 auto 40px, no radius (it would not clip the border-image edge), box-shadow 0 3px 8px rgba(10,14,6,.45)'
    forced-colors: '1px CanvasText border, no image'
  field:
    background: '{colors.field-surface}'
    foreground: '{colors.ink}'
    border: '2px solid {colors.field-border}'
    borderError: '3px solid {colors.error}'
    radius: '{rounded.sm}'
    minHeight: '{spacing.target-min}'
  choice-control:
    box: 26px
    border: '2px solid {colors.ink}'
    selected: '{colors.green-dark}'
    radiusCheckbox: '{rounded.md}'
    radiusRadio: '{rounded.full}'
    rowMinHeight: '{spacing.target-min}'
  notice:
    border: '4px left, currentColor'
    icon: 22px
    padding: '{spacing.2} {spacing.3}'
    radius: '{rounded.sm}'
  status-tag:
    typography: '{typography.admin-body}'
    border: '1.5px solid currentColor'
    radius: '{rounded.sm}'
  admin-panel:
    background: '{colors.panel-cream}'
    foreground: '{colors.ink}'
    padding: '{spacing.admin-panel-padding}'
    gap: '{spacing.admin-gap}'
    radius: '{rounded.sm}'
    edge: 'straight, sheet paper texture, no edge filter'
  attention-panel:
    background: '{colors.panel-cream}'
    foreground: '{colors.ink}'
    borderTop: '5px solid {colors.green-dark}'
    padding: '{spacing.admin-panel-padding}'
    radius: '{rounded.sm}'
  answer-progress:
    typography: '{typography.label}'
    barHeight: 12px
    barTrack: '{colors.cream-on-green}'
    barFill: '{colors.green-dark}'
    barBorder: '1px solid {colors.ink-muted}'
    radius: '{rounded.sm}'
  dialog:
    background: '{colors.panel-cream}'
    scrim: '{colors.scrim}'
    radius: '{rounded.sm}'
  info-dialog:
    sheet: '{components.paper-sheet}, as the other guest dialogs (guest-dialog), up to 34rem wide'
    head: 'the heading ({typography.heading-card}, italic) left and «Lukk», a 44 x 44 × in {colors.ink}, right; they stay while the body scrolls'
    body: 'scrolls on its own, takes focus; the pages'' parts without sheets of their own, 20px apart, each with its hairline heading'
    use: 'the RSVP form''s programme, Hardingasete and privacy pop-ups (round five 2a)'
---

# AI'll handle it — Design Spine

> Visual identity for the guest invitation and the couple's admin area. Behaviour, states and flows live in [EXPERIENCE.md](EXPERIENCE.md). Decisions are logged in [.memlog.md](.memlog.md); requirements in the [PRD](../../prds/prd-aill-handle-it-2026-11-07/prd.md) and its [addendum](../../prds/prd-aill-handle-it-2026-11-07/addendum.md). Renders are linked in the sections they illustrate. **DESIGN.md and EXPERIENCE.md (the spines) win on any conflict with a render (a mockup file).**

## Brand & Style

The site **is** the invitation. A guest opening their link should think what Rikke and Valdemar said in the brain dump: *"wow, what a lovely invitation, and so easy to get an overview"* and *"wow, so cosy! I want to be part of this."* The posture is a printed wedding card from a timber farmhouse in Hardanger: classic, clean, slightly old-fashioned, warm. Nature and elegance with historic wooden-building character, never luxury.

The visual language follows from that:

- **An envelope-coloured page with paper sheets on it.** A green page with a calm paper fibre, and warm white sheets with soft, hand-made edges and a soft shadow carrying the content (direction B *Konvolutten*, about half green, half cream). The sheets look like the main sheet in [inspiration 01](../../ux/inspirasjon/01-Vibe.jpg), in the sheet's own colour (memlog, *Sheet edge refined*). *(Changed 2026-12-08: the green `#5D6A54` with fibre across and down, and the «hakket hvitere» sheet `#F3EBDB`, from round two of the envelope prototypes ([konvolutt-58-brudeslorhjorner.html](.working/konvolutt-58-brudeslorhjorner.html), [decisions R1–R11](../../../implementation-artifacts/spec-konvolutt-og-nye-farger.md#round-two-what-rikke-changed-later-on-2026-12-07)); built in the [spec](../../../implementation-artifacts/spec-runde-to-nytt-utseende.md).)*
- **Solemn, not cabin-cosy.** Rikke found the earlier version gave a "hytte" feeling and wanted it more festive (memlog 100). The top sheet is therefore laid out like a formal printed invitation: the farmyard watercolour, the names, "inviterer dere til sitt bryllup", a swelled rule, then date and place in letter-spaced small capitals, with gypsophila branches in two corners. *(Changed 2026-12-08, round two: no seal on the sheet, and the rule replaces the gypsophila divider.)*
- **A hand-pressed wax seal** in dark green with *R & V*, made by Rikke in an image tool ([06-Stamp.jpg](../../ux/egne-bilder/06-Stamp.jpg)); the browser-tab and home-screen icon. *(Changed 2026-12-08, round two R6: it no longer lies over the top edge of the invitation; the seal belongs on the envelope, which part B of the envelope spec builds with Rikke's new bronze seal, 17-Stamp.jpg.)* *(Changed 2026-12-11, part B, [spec](../../../implementation-artifacts/spec-konvolutt-apning.md): the bronze seal [17-Stamp.jpg](../../ux/egne-bilder/17-Stamp.jpg), matte warm bronze with *R&V*, replaces the green seal on the envelope flap and in the browser-tab and home-screen icons.)*
- **Flowers from the wedding, in fixed places.** Gypsophila (*brudeslør*) branches made by Rikke ([19-CornerFlowers.jpg](../../ux/egne-bilder/19-CornerFlowers.jpg)) in the top-left and bottom-right corners of the invitation; the small gypsophila divider ([07-Flowers.jpg](../../ux/egne-bilder/07-Flowers.jpg)) in the RSVP sheet; and a thin light line with a small gypsophila bouquet ([20-FlowerLine.jpg](../../ux/egne-bilder/20-FlowerLine.jpg)) above and below «Alt om helgen». Never spread over the page, not like [inspiration 05](../../ux/inspirasjon/05-Vibe.jpg). *(Changed 2026-12-08, round two R7, R9, R10: the corners and the flower line replace the hero divider and the lily garlands 09/10.)*
- **«The finer details», as in [inspiration 09](../../ux/inspirasjon/09-Example.jpg).** Below the invitation, the topics stand directly on the green page with a picture on the left in a dark oak frame with carved leaves ([21-PhotoFrame.png](../../ux/egne-bilder/21-PhotoFrame.png)) and the text beside it. Rikke found plain cards «for enkelt og trist» (memlog, 2026-11-14). *(Changed 2026-12-08, round two R8: the oak frame replaces the cream lace frame 11, here and on the info pages. Round three, the same day: the info pages have the lace frame again; Rikke: «la oss gå tilbake til 11.Frame og si oss fornøyde med det».)*
- **One script moment.** The couple's first names in a formal copperplate-style script (as in [inspiration 09](../../ux/inspirasjon/09-Example.jpg)); everything else in a book serif that reads like a printed invitation.
- **One illustration.** A soft sage watercolour of Hardingasete in the top sheet, shown whole.
- **Real paper, not a hint of it.** Visible paper texture on page and sheets, tuned so it never changes the colours and never costs text contrast.

What it is not: gold, diamonds, metallic, glitter, neon, blinking or animated noise, clutter, luxury-brand gloss, draping, heart-shaped or lace letters, bluish "sage" greens, flowers spread over the page, sprigs or lace drawn in code. *(Added 2026-12-08, round two R4 and R8: the oak photo frames, the walnut-plaque buttons and the carved footer sign (round three) are matte, dark, carved natural wood, the timber of the farmhouse, so they are not the gold or metallic this line rules out; they carry no gloss, gilt or shine. Rikke's bronze seal for the envelope (part B) is the one relaxation of «no gold, no metallic», by her choice, 2026-12-07.)* The guest list spans everyone from teenagers to bestefar Sigmund (78), so restraint and legibility outrank decoration everywhere.

**Light only.** There is no dark mode; the invitation looks the same at all times (memlog, decision D). Pages declare `color-scheme: light only` so browser auto-dark modes (Samsung Internet, Chrome) leave them alone.

## Colors

The palette was chosen over six render rounds from colours sampled in the couple's own inspiration images, then tuned by their perception (memlog, *Page green FINAL*). Final pick: page **G4a**, panel **K1 havre**, text **T2**. The five candidate greens side by side: [mockups/color-themes-5.html](mockups/color-themes-5.html) (G4a is the chosen one; the render predates the final fonts and illustration).

| Token | Hex | Role | Never |
|---|---|---|---|
| `page-green` | `#5D6A54` | The page behind everything, as the fill of the paper tile; flat in the admin area. A muted grey-green (R1 of round two, 2026-12-07: `#5E6A51` was «litt for gul», `#5C6A57` «bitte litt for blå»; it replaced G4a `#5A6C48`). | Text on cream; button fill. |
| `nav-green` | `#56634D` | The flat sticky nav bar: the measured average of the textured page, so bar and page match (R3). | Anything but the nav bar. |
| `wood` | `#57402F` | The flat colour behind the walnut plaque on the nav «Svar», the bottom sheet's primary button and the form steps' forward button, and behind the footer sign's grain, shown until they load or if they fail (R4, round three): the old plank's average, close to the new wood's (`#553D30` and `#5A4132`). | Text; any other surface. |
| `green-dark` | `#344628` | Primary button fill (except the front page's bottom-sheet button, wood since round three), focus ring on panels, A2 attention-panel top rule and answer-progress bar fill. *(The nav «Svar» was green-dark until 2026-12-08, then the wooden plank, and since round three the walnut plaque; the footer band was green-dark until round three, now the wood sign.)* | A page background (round 6 dark page rejected). |
| `green-dark-hover` | `#2C3A20` | Primary button hover/pressed, except the front page's bottom-sheet button (wood since round three: `brightness(1.12)` on hover, the focus ring on press); 10.49:1 with cream text. Too close to `green-dark` (1.18:1) to be the only tap feedback — see Focus ring. | Anything but the pressed button. |
| `seal` | `#344628` | The colour the seal image was made to match; used only if the seal has to be drawn without the image (e.g. a simplified favicon). Same value as `green-dark`. | — |
| `panel-cream` | `#F3EBDB` | All content panels: a warm white, «hakket hvitere» than the earlier havre `#EBE4D5` (R5 of round two, 2026-12-07). | Large areas without texture. |
| `ink` | `#3B372F` | All text inside panels, including the names and form hints (T2 warm grey, chosen over dark green and walnut). | Text on green. |
| `ink-muted` | `#5E594F` | Only text nobody needs to act on: timestamps, "Ikke oppgitt", example-number notes. | Hints, body copy, progress line, anything the guest must read to act. |
| `cream-on-green` | `#F5EEDF` | Text, links and focus ring on `page-green`, `nav-green`, `green-dark` and the wood (the walnut plaque and the footer sign); the details section's text, heading rule and outlined buttons; also the empty track of the A2 answer-progress bar. | Panel background. |
| `field-surface` | `#F7F2E7` | Inside text fields, so fields read as "write here" on the panel. | Panels. |
| `field-border` | `#5E594F` | Text-field and select outline. | Decorative rules. |
| `divider` | `#C8BFAE` | 1px hairlines between admin rows and check-answer rows; never carries meaning on its own **[ASSUMPTION — no render defined a hairline]**. | Field outlines, focus. |
| `focus-on-panel` | `#344628` | Focus ring painted on cream. | — |
| `focus-on-green` | `#F5EEDF` | Focus ring painted on green and in the footer band. | — |
| `error` | `#7C3B1D` | Errors, tier-3 destructive actions, "Stemmer ikke". Sampled from the rust wax seal in inspiration 01. | Decoration; the only signal of an error. |
| `success` | `#3D5A2A` | "Svaret er sendt", saved confirmations, "Betalt", A2 «Ingenting trenger oppfølging nå». Picked by Claude for the renders; not chosen by the couple. | Primary buttons. |
| `warning` | `#765012` | "Ikke sendt ennå", unsent-draft notice, allergy-without-consent, conflict, unpaid. Picked by Claude for the renders; not chosen by the couple. | Errors. |
| `scrim` | `#141A0C` | The dimmed backdrop behind dialogs, at 60 % opacity (the near-black green of the sheet shadow; approved in the admin and privacy renders, 2026-11-15). | — |

**Dark wood** from the brief: walnut text (text candidate T3) was rejected, so dark wood is never a text colour. Since round two it is in Rikke's oak photo frames, and since round three in the walnut-plaque buttons and the footer sign, all images; `wood` is only their fallback colour.

`error`, `success` and `warning` differ from each other by only 1.08–1.17:1 in luminance; they read as one dark brown to many older or colour-blind eyes. State is therefore always carried by **icon shape and words**, never colour (see Components › Notice, Status tag).

### Contrast pairs (WCAG 2.x, all text ≥ 4.5:1 — NFR-5)

*(Re-measured 2026-12-08 for round two: `page-green` `#5D6A54`, `nav-green` `#56634D`, `panel-cream` `#F3EBDB` and the wooden plank. Flat pairs by the WCAG formula; the textures and the plank from the built page and image, see Elevation & Depth. The «Svar» button's cream border is gone with the green-dark button, so its 4.95:1 row is replaced by the plank against `nav-green` row. Re-measured again for round three: the walnut plaque and the footer sign replace the plank, from the files `tools/prepare_images.py` writes. Round four: the nav's taller plaque and the darkened sign, from the files.)*

| Pair | Ratio | Use |
|---|---|---|
| `ink` on `panel-cream` | 9.99:1 | All panel text |
| `ink` on `field-surface` | 10.61:1 | Typed text |
| `ink-muted` on `panel-cream` / `field-surface` | 5.87 / 6.23:1 | Meta only |
| `green-dark` on `panel-cream` | 8.63:1 | Secondary button text, focus ring on cream |
| `cream-on-green` on `nav-green` (flat) | **5.53:1** | Nav words in the flat nav bar (18px) |
| `cream-on-green` on `page-green` (flat) | **4.97:1** | The flat admin page (18px admin text) and the fallback when the page texture does not load — the lowest small-text pair |
| `cream-on-green` on the green paper texture | **5.13:1** at the single lightest pixel (5.26:1 averaged over 3 × 3 px) | Cream text on the textured page: the lead-in, the details heading, topic titles and text, the outlined buttons, and on info pages the title, the back link and the jump links. The rule of 19px or more on the texture stands. Measured in Edge (see Elevation & Depth) |
| `cream-on-green` on the walnut plaque | **5.09:1** at the single lightest pixel (8.67:1 on average) | The nav «Svar», the bottom sheet's primary button and (round five 2a) the form steps' «Fortsett» and «Se over svarene», the same `treknapp.png`: the plaque's lightest grain is capped at luminance 0.13 in `tools/prepare_images.py`, so every palette colour of `treknapp.png` and `treknapp-nav.png`, laid over `wood`, passes (tested; the nav's taller plaque also 5.09:1); the soft text shadow adds to it |
| `cream-on-green` on `wood` | 8.34:1 | The wood buttons and the footer before their images load |
| `cream-on-green` on the hovered plaque | **4.93:1** at the single lightest pixel | Hover brightens the wood and the word together (`brightness(1.12)`); measured from `treknapp.png`'s palette laid over `wood`, both colours brightened by 1.12 |
| `cream-on-green` on the footer sign | **5.50:1** at the single lightest pixel of the grain (8.93:1 on average); 5.94:1 or more on the edge and the corners | Round four darkened the sign (4.65:1 and 5.07:1 in round three). The footer text and links. The grain is JPEG, which rings about 0.04 above a cap at the light lines, so it is capped lower (0.105); the script decodes the saved JPEG and stops if any pixel would give cream less than 4.5:1. The corners fade into the grain, so they are never lighter than the lighter of the two |
| The wood buttons against `nav-green` | 1.51:1 on average (`wood` against `nav-green` also 1.51:1) | Not a boundary that has to pass: the button is identified by its label «Svar» and the shadow under the wood, and has no border by Rikke's choice (round two, R4; round three). WCAG 1.4.11 asks for 3:1 only where a visual boundary is what identifies a control, so no boundary is needed. Under forced colours the button gets a 1px `ButtonText` border |
| `cream-on-green` on `green-dark` | 8.86:1 | Buttons (the footer until round three) |
| `cream-on-green` on `green-dark-hover` | 10.49:1 | Pressed button |
| `error` on `panel-cream` / `field-surface` | 7.09 / 7.52:1 | Error text, destructive button |
| `success` on `panel-cream` | 6.58:1 | Success notice |
| `warning` on `panel-cream` | 6.05:1 | Warning notice |
| `field-border` vs `panel-cream` | 5.87:1 | Non-text, ≥ 3:1 required |
| `panel-cream` vs `page-green` | 4.85:1 | Panel edge against page (non-text) |

**Rule:** contrast on a textured surface is checked against the texture **averaged over an area no wider than a letter stroke** (3 × 3 px for 20px EB Garamond), never against the overall average (memlog, *Contrast method refined*). On the sheets, the single darkest pixel still passes for every pair.

The PRD addendum asks to check "sage green on soft white": `page-green` is never text on cream. The only green-on-cream pair is `green-dark` on `panel-cream`, at 8.63:1.

## Typography

Two self-hosted families, both SIL Open Font License, served from our own server as WOFF2 with Latin subsets including æ, ø, å, **keeping the `lnum` and `tnum` features** (PRD 3.2: guest pages load nothing from other companies). The Google Fonts links in the renders are a planning-mock exception only. Specimens: [mockups/typography-1.html](mockups/typography-1.html) (candidates S1–S6 and B1–B4; the chosen S4 + B1 at 20px are shown together in [mockups/paper-ceremony-5.html](mockups/paper-ceremony-5.html)).

- **Imperial Script** — the couple's first names only (*Rikke & Valdemar*, no surnames). Its upstrokes are hair-thin, so it is **display only**: the names at `{typography.display-names}` and the same names as a signature at the end of *Vår historie* (`{typography.signature}`, 40px) are the only Imperial Script on the site. *(Changed 2026-12-11: «Du er invitert!» over the envelope, 60px, is the third, by Rikke's decision 1; see Envelope reveal.)* Never for headings, labels, buttons or the admin area. The *R & V* on the seal is part of Rikke's seal image, not live text. Fallback: Georgia italic **[ASSUMPTION]**.
  - **Names wrap, never shrink.** At 48px one line needs about 274px (the 262px measured at 46px, scaled); the hero's content box is 288px on a 360px phone, so they fit on one line there. When they do not fit, the names stack on three centred lines — *Rikke* / *&* / *Valdemar* — as in inspiration 09. No shrink-to-fit, no `cqi` units, no JS fitting, no `nowrap`. *Valdemar* alone is about 142px, which fits every layout width down to 180 CSS px once the narrow-width gutters apply (Layout & Spacing). Re-measure in the build.
- **EB Garamond** — everything else. Its short x-height (0.41) is why guest body text is **20px**, above the NFR-5 floor of 18px (memlog, *Body font*). Regular and italic; weight 600 for labels and emphasis **[ASSUMPTION — the render used bold; 600 is the nearest weight to load]**. Fallback: Georgia.

Type tokens are written in px for readability; build them in `rem` (px ÷ 16) so the phone's text-size setting scales them. Running text uses `overflow-wrap: break-word` and `hyphens: auto` with `lang="nb"` so long compounds ("Allergiopplysningene") never force sideways scroll; the script names are never hyphenated. *(Added 2026-12-04 in the pretest polish, DW-93 and DW-99: running text (`p`, `li`, `dt`, `dd`) also has `text-wrap: pretty` so a paragraph does not end on one word; headings keep `balance`. Buttons use `overflow-wrap: anywhere`, so a long word such as «betalingsopplysningene» breaks inside the button at 200 % zoom instead of running out of it. No size, colour or spacing changes.)*

| Role | Token | Where |
|---|---|---|
| Names | `display-names` | Hero sheet only; `h1` of the front page |
| Signature | `signature` | «Rikke & Valdemar» at the end of *Vår historie*, centred; the only other Imperial Script |
| Page title | `heading-page` | Info pages (*italic*, centred, cream on green with a cream hairline under it, like the details heading), form step question (`h1`), check page heading, receipt heading «Svaret er sendt» (32px, as rendered in the key-screen mockups) |
| Section heading | `heading-section`, *italic* | «Alt om helgen» (`h2`), on green with a cream hairline under it (Rikke: «klassisk inntrykk») |
| Topic title | `topic-title` | Programmet · Praktisk informasjon · Vår historie (`h3`); 21px so «Praktisk informasjon» fits one line beside the frame (166.9px in a 174px column; 22px needed 174.9px) |
| Topic text | `body`, *italic* | One line under each topic title, e.g. «Fra vi møttes til i dag.»; italic so it reads lighter than the title (EB Garamond has no weight below 400) |
| Card heading | `heading-card` | RSVP sheet and other panel headings (`h2`); on info pages *italic* with a thin ink hairline under it (Vielsen, Husregler …) |
| Jump links | `jump-links`, small capitals | «Hopp til» on info pages: short words such as *Vielsen · Hardingasete*, cream on green |
| Invites line | `invites`, *italic* | «inviterer dere til sitt bryllup» (du/dere rule, EXPERIENCE › Voice and Tone) |
| Date | `date-line`, small capitals | «Lørdag 27. mai 2028» in the hero |
| Place | `place-line`, small capitals | «Hardingasete · Hardanger» in the hero |
| Household line | `invites`, *italic*, names italic too | «Kjære Sigmund og bestemor» above the names in the hero *(changed 2026-12-06, Rikke, family user test 2026-12-06: it was «for **Sigmund og bestemor**» under the place line)* |
| Lead-in | `lead-in`, *italic* | One line on green between the hero and «Alt om helgen» |
| Small button on green | `button-small` | «Les mer» under each topic |
| Nav words | `nav-words` | Sticky nav bar, 18px, slight letter spacing; only on the flat nav bar (Elevation & Depth) |
| Nav "Svar" | `nav-button` | The button in the nav bar |
| Buttons | `button` | All other guest buttons |
| Body | `body` | All guest running text, form hints (*italic*), progress line |
| Labels | `label` | Form labels and legends |
| Small | `small` | Text nobody acts on: timestamps, "Ikke oppgitt", footer meta, and the programme times (semibold lining figures, approved by Rikke). The 18px floor; nothing on guest pages is smaller |
| Admin | `admin-title`, `admin-heading`, `admin-body` | Admin working screens, denser, 18px body (approved in the admin renders); page titles 28px; the A2 answer-progress line («Svart: 28 av 30 husstander») uses `label` (20px, 600) |

**Figures:** amounts, dates, times, phone and account numbers use lining figures (`font-variant-numeric: lining-nums`), tables also tabular (`tabular-nums`); EB Garamond defaults to old-style figures, which older eyes misread. Thousands use a non-breaking space ("1 450 kr") so screen readers read one number.

**Small capitals in three places only:** the date and the place in the hero, and the jump links on info pages. All use `font-variant-caps: all-small-caps`. The hero lines use `{typography.date-line.letterSpacing}`, as on a printed invitation (memlog, *Front page approved*); the jump links use `{typography.jump-links.letterSpacing}` (Rikke's pick of three, 2026-11-15). The text stays in normal case in the HTML, so screen readers do not spell it out. No all-caps anywhere, and no small capitals for headings: small-caps «ALT OM HELGEN» was tried and Rikke wanted it «mer i stil med resten av nettsiden» (memlog, 2026-11-15); the section heading is italic instead.

## Layout & Spacing

### Grid and gutters

Phone first (NFR-6). One centred column, maximum `{spacing.content-max}`; a PC shows the same phone column on the green page **[ASSUMPTION — 480px max]**. Side gutter `{spacing.gutter}`. No horizontal scroll at 320px or at 200 % zoom (NFR-5). On a phone, 200 % zoom means a layout width of about **180 CSS px**. Below 260px layout width, the gutter and the hero's inline padding drop to `{spacing.gutter-narrow}`. Between 260px and 340px (the smallest phones, 320px wide) the gutter is `{spacing.gutter-small-phone}` and the hero's inline padding `{spacing.hero-padding-inline-small-phone}`, so the names and the place stay on one line and the whole hero fits the first screen (Rikke chose this, 2026-11-15, [.working/small-phone-1.html](.working/small-phone-1.html)).

### Front page

Front-page order. The whole front page is approved in [mockups/front-page-3.html](mockups/front-page-3.html) (memlog, 2026-11-15), built on the first screen approved in [mockups/paper-ceremony-5.html](mockups/paper-ceremony-5.html) (memlog, *Front page approved*, 2026-11-11). Both supersede [mockups/front-page-2.html](mockups/front-page-2.html) (PRD FR-7, FR-8):

1. **Nav bar**, sticky (see EXPERIENCE › Accessibility Floor for when it stops sticking): nav words left, «Svar» on the walnut plaque right, `{spacing.nav-height}` tall, flat `nav-green`.
2. **Hero sheet**, `{spacing.page-padding-top}` below the nav bar: the watercolour (egne-bilder 18), whole → «Kjære Sigmund og bestemor» → names → «inviterer dere til sitt bryllup» → swelled rule → date and place in small capitals → swelled rule → deadline line *«**Svar** innen 4. januar 2028»*, where "Svar" is a link; gypsophila branches in the top-left and bottom-right corners. The short deadline here has no weekday or time; the full deadline sits above the RSVP button (FR-41 asks for it next to the button). No button and no child-free line in the hero. *(Changed 2026-12-08, round two R6, R7: no seal, watercolour 18 instead of 04, the two rules instead of the gypsophila divider, and the corner branches; built in [spec-runde-to-nytt-utseende.md](../../../implementation-artifacts/spec-runde-to-nytt-utseende.md).)*
3. Lead-in line on green.
4. **«Alt om helgen»**, directly on the green: flower line (top) → italic heading with a cream hairline → three topic rows, each a picture in the oak frame on the left and title, one italic line and «Les mer» on the right: *Programmet* (01-Venue), *Praktisk informasjon* (03-Venue, shifted down so the buildings show), *Vår historie* (the couple: [egne-bilder/12-Us1.jpg](../../ux/egne-bilder/12-Us1.jpg), cropped to [mockups/us1-utsnitt.jpg](mockups/us1-utsnitt.jpg); «Fra vi møttes til i dag.»; called *Om oss* until 2026-11-15) → flower line (bottom). Gifts would be a fourth row, only if built. *(Changed 2026-12-08, round two R8, R9: flower line 20 instead of the lily garlands, oak frame 21 instead of the lace frame.)*
5. **RSVP sheet** (jump target of both "Svar" links), 20px below the flower line: heading "Svar på invitasjonen", a small gypsophila (180px), «Barnefritt bryllup», the full deadline «Svar innen tirsdag 4. januar 2028 kl. 23:59», the primary button.
6. Footer band: the carved wood sign, full width on a phone, a centred 640px sign on a PC (round three).

**Answered state** (decided 2026-11-15, [mockups/answered-1.html](mockups/answered-1.html)): the page is the same, except that the hero's deadline line becomes «Svar sendt 12. oktober · **Se svaret**», and the RSVP sheet is replaced, in the same place, by the status block (the target of the nav "Svar" and of «Se svaret»). The second swelled rule stands above the deadline line in every state («Svar innen», «Svar sendt», «Svarfristen gikk ut»), so the hero looks the same before and after an answer (2026-12-08; the prototype showed only the answered state).

### First-screen budget

**First-screen budget** (measured 2026-11-14 in headless Chrome at 360px wide, fonts and images loaded; the fold is 560px, what a browser or Messenger shows on a 360 × 640 phone):

| Element | Top–bottom (px) |
|---|---|
| Nav bar · nav "Svar" | 0–64 · 10–54 |
| Seal | 74–150 |
| Hero sheet | 110–**552** |
| Illustration · names (one line) | 124–267 · 271–327 |
| Divider · date · place | 357–407 · 407–437 · 437–463 |
| «for …» · deadline line | 469–499 · 503–**530** |

The whole hero sheet fits above the fold with 8px to spare, so these values are a budget, not a starting point: any added line or larger seal pushes the sheet's end off the first screen. At 320px (re-measured 2026-11-15 with «Vår historie» as the third nav word) the nav bar stays on one line (64px) only with tighter spacing below 340px layout width: nav words 8px apart, bar padding 8px 10px 8px 12px, the "Svar" button padding 0 12px and minimum width 56px (still ≥ 44px tall); with the normal spacing, «Vår historie» wraps and the bar grows to 104px. At 320px the small-phone gutter and hero padding keep the names and the place on one line, and the deadline line ends at 530px, above the 568px fold. With the normal 16px gutter and 20px padding it ended at 611px, below the fold (Open Question 2, resolved). «Praktisk informasjon» wraps to two lines beside its frame there, which is fine. Check widths for every build: 360 × 560, 320 × 568, 180 × 320.

*(**[forslag]** Changed 2026-11-20 in Story 1.5: in the build, with the self-hosted EB Garamond, the place line «Hardingasete · Hardanger» in small capitals at 0.14em is about 307px wide and wraps to two lines in the 288px (360) and 276px (320) content box, which the mockup's no-break spaces hid. With the spacing above, the hero ended at 578px at both 360 × 560 and 320 × 568, below the fold, so the hero's vertical spacing was tightened by 30px to end at about 548px: `page-padding-top` 46 → 42px (the seal's top stays 6px below the nav bar), `hero-padding-top` 26 → 22px, `hero-padding-bottom` 22 → 16px, the illustration's gap below 4 → 0px, the invites line and the divider 2 → 0px, the household line 6 → 2px and the deadline line 4 → 0px. The names, the type sizes and the place line's letter spacing are unchanged. The table above is the 2026-11-14 measurement; MT-11 re-measures the build. Not yet seen by Rikke: it goes to her for approval, as every deviation from the approved design does.)*

*(Changed 2026-11-21, Rikke decided: she compared screenshots of the build at 360 × 560 (A: the 30px tightening above, place on two lines; B: the place line at 0.08em letter spacing on one line, with the approved spacing back) and chose B. The place line's `letterSpacing` is now 0.08em, and the 2026-11-14 spacing returns: `page-padding-top` 46px, `hero-padding-top` 26px, `hero-padding-bottom` 22px, 4px below the illustration, 2px below the invites line and the divider, 6px above the household line and 4px above the deadline line. Measured with these values in the 1.7 build: the place line is one line (26px) and the hero ends at 550px, above the 560px fold. The date line keeps 0.14em. Not built yet: see `deferred-work.md`.)*

*(Changed 2026-12-06, Rikke, family user test 2026-12-06: «Kjære <household>» replaces the «for <household>» line and sits above the names with 2px below it. On a screen at least 43.75em tall (700px at the default text size) the hero gets about 64px more air: 14px more padding at the top, 12px more at the bottom, 14px below the illustration, 10px above and 12px below the divider and 14px above the deadline line. Below that height the budget above is unchanged. Measured in Edge: the hero ends at 544px at 360 × 560 and 320 × 568, and at 608px at 390 × 844.)*

*(Changed 2026-12-08, round two ([spec-runde-to-nytt-utseende.md](../../../implementation-artifacts/spec-runde-to-nytt-utseende.md)): the seal is gone, so `page-padding-top` is 34px instead of 46px, and the room it gave goes into the sheet. The hero has 12px more at the top and 26px more at the bottom (`hero-padding-top` + 12px, `hero-padding-bottom` + 26px), and a swelled rule with 8px above and below replaces the gypsophila divider, with a second one above the deadline line, 0px above that line. The corner branches are 34 % of the sheet wide on these short screens, so they stay clear of the deadline line; Rikke: they «must lie in the corner», so they are made smaller rather than moved. From 43.75em tall the prototype's spacing applies: 40px more at the top, 44px more at the bottom, 14px / 16px around each rule, and corners half the sheet wide. Measured in Edge: the hero ends at 552px at 360 × 560 and 320 × 568 (also with the four-name greeting), and at 636px at 390 × 844 and 360 × 740. No sideways scroll at 320, 360 or 390px.)*

Hero spacing: padding `{spacing.hero-padding-top}` / `{spacing.hero-padding-inline}` / `{spacing.hero-padding-bottom}` (plus the round-two additions in the note above); no seal since round two (it was centred with its top 36px above the sheet's top edge); illustration pulled up 12px (its top is empty sky) with 4px below; the invites line directly below the names; the swelled rules 8px above and below (14px / 16px on tall screens), where the divider had 2px below it; 6px above the household line, 4px above the deadline line *(since 2026-12-06 there is no household line there: «Kjære <household>» sits above the names with 2px below it; on screens at least 43.75em tall the extra air in the note above applies, and below 21.25em the greeting has −0.01em letter spacing so a four-name household stays on one line. The scroll hint sits 6px under the sheet with a −16px bottom margin, so the lead-in keeps its place. The extra values (10px, 14px) are off the 4-based scale on purpose: they are the values Rikke saw and approved in the screenshot)* (restored 2026-11-21, see the notes above). Topic rows: 20px above, 6px below, 14px between frame and text; the «Les mer» target supplies the bottom space. Scale is 4-based: `{spacing.1}`–`{spacing.7}`. Text in the hero and RSVP sheet is centred, the details heading too; topic text is left-aligned beside its picture; form steps, check page, receipt and admin are left-aligned (as rendered in the key-screen mockups below).

Sections are separated by green showing between the sheets and by the flower lines around «Alt om helgen». This answers inspiration 08's "not one long page on one identical background".

### Info pages

**Info pages** (G3). *Praktisk informasjon* is approved in [mockups/info-praktisk.html](mockups/info-praktisk.html) (memlog, 2026-11-15; rounds in `.working/info-praktisk-1.html` to `-6.html`). Order, under the nav bar with «Praktisk» as the current page:

1. «← Tilbake til invitasjonen», cream link on green, 10px below the nav bar.
2. Page title, `heading-page` *italic*, centred, with a cream hairline under it. No line of text under the title (Rikke removed it as «overflødig»).
3. **Jump links**, small capitals in three centred lines, 10px below the hairline (about 132px in all with 44px lines).
4. **One paper sheet per part**, 20px apart, left-aligned: italic heading with an ink hairline, then the text; a photo in the cream lace frame (220px) heads the sheets that have one *(the oak frame for part of 2026-12-08, round two R8; back to the lace frame in round three, Rikke's choice after trying a plain photo, a cream paper edge and two gypsophila wreaths)*. *Praktisk informasjon*: **Vielsen** (18-Kirka) → **Hardingasete og hyttene** (03-Venue) → **Hvordan komme seg dit** (address, route, bus, parking, «Åpne veibeskrivelse i kart») → **Husregler** → **Antrekk** → **Ta med** → **Området rundt** (12-Area). *(Changed 2026-11-20 in Story 1.6: the map button waits for Story 7.4, when the real address exists, and for a decision on the map service (AD-15, privacy page); until then «Hvordan komme seg dit» has no button.)*
5. «Tilbake til invitasjonen» as an outlined button on green, centred, 14px below the last sheet.
6. Footer band.

At 360px the page is about 3 530px (six screens) with placeholder text; the jump links are why that is acceptable.

*Programmet* is approved in [mockups/info-program.html](mockups/info-program.html) (memlog, 2026-11-15; rounds in `.working/info-program-1.html` to `-6.html`). Same frame, with «Program» as the current nav word:

1. Back link, then the title «Programmet» with its hairline.
2. Jump links *Fredag · Lørdag · Søndag* on one line, then the voluntary line on green: «Alt i programmet er frivillig. Bli med på det dere har lyst til.» *(Changed 2026-11-20 in Story 1.7: the build reuses Praktisk's jump-link markup as one list, so the three links share one line at 360px; below 22.5em they stack one per line without dots, like every jump-link list (EXPERIENCE › Jump links, Narrow widths below). Under forced colours the timeline's line and dots are drawn in CanvasText, since the system would otherwise paint them in the Canvas colour and hide them. The timeline turns one-sided below 16.25em (260px at the default text size), in em like the jump links, so it follows a larger default text size; with a px breakpoint, «Middag» and «Badstue, stamp og mingling» broke mid-word at 260px with a 20px default text size. The frontmatter wording for `programme-timeline.line` and `programme-icon.position` was corrected to match the approved mockup: the line runs along the whole list, and the icon sits on the line side, aligned with the text.)*
3. **One paper sheet per day**: the day as the italic heading, an italic date line («27. mai · bryllupsdagen»), the **programme timeline**, then **«Godt å vite»**.
4. The timeline, like «Order of events» in [inspiration 09](../../ux/inspirasjon/09-Example.jpg): a thin centre line, a small dot per event, events alternating sides and overlapping in height, each with Rikke's icon (56px) above the time (18px) and a short italic name. Only time and name sit in the timeline; what costs money, what to bring and who covers what go in «Godt å vite» (Rikke: the first three layouts were not «like estetisk fine» as 09).
5. Bottom back button and footer.

At 360px the page is about 2 930px with placeholder times.

*(Changed 2026-12-09, round five ([spec](../../../implementation-artifacts/spec-runde-fem-innhold.md)): Rikke's times replace the placeholders, the hike and the rebus left Friday, and between the voluntary line and Friday sits the **«komme tidligere» sheet** (`early-sheet`), Rikke's choice A in [.working/runde-fem/tidlig-ark.jpg](.working/runde-fem/tidlig-ark.jpg) over a centred summary with a small triangle (B).)*

*Vår historie* (called *Om oss* until Rikke renamed it on 2026-11-15) is approved in [mockups/info-om-oss.html](mockups/info-om-oss.html) (memlog, 2026-11-15; rounds in `.working/info-om-oss-1.html` and `-2.html`). Same frame, with «Vår historie» as the page title and current nav word, and no jump links. **One story sheet** without its own heading (the page title already says «Vår historie»): the couple's view photo ([egne-bilder/13-Us2.jpg](../../ux/egne-bilder/13-Us2.jpg)) in the oak frame, then the couple's own text ([ux/innhold/Vår historie.docx](../../ux/innhold/V%C3%A5r%20historie.docx)) in chapters, each opened by an italic line with time and place (*Sensommeren 2021 · Trondheim* … *Våren 2027 · Oslo*), then the last sentence as an italic centred closing line and «Rikke & Valdemar» as a signature. One photo only: the beach photo stays on the invitation (Rikke). At 360px the page is about 3 780px; it is read by choice, so no jump links.

### Form, check page and receipt

**Form step, check page and receipt** (one paper sheet per screen on the green page, with the same soft edge and texture as the front page; no nav bar, footer band kept). Rendered at 360px, redrawn in the paper-sheet style on 2026-11-15 (same content as the 2026-11-11 renders; Rikke approved), in [mockups/key-form-steps.html](mockups/key-form-steps.html) (steps 1, 3 and 5, an error state and the draft offer), [mockups/key-check-page.html](mockups/key-check-page.html) and [mockups/key-receipt.html](mockups/key-receipt.html) (receipt and payment details; the answered front page is in [mockups/answered-1.html](mockups/answered-1.html)):

- **Form step:** step question (`h1`) → progress line → respondent line (**on every step**) → one fieldset per person or question → running total (paid steps only) → **"Fortsett" (primary) above "Tilbake" (secondary), both full width, 12px apart, 24px below the content** **[forslag — button order]**. *(Changed 2026-12-09, round five 2a, Rikke: «Fortsett» is the walnut plaque (Wood button), and on the last step before the check page it reads «Se over svarene». Step 2 has a secondary «Se programmet» instead of the list of days, step 3 a secondary «Praktisk informasjon om Hardingasete» instead of «Les mer om hyttene» and no pay note (the free note stays when the room is free, FR-32), and step 5's consent text is three sentences with a secondary «Les mer om personvern» under it; each opens an Info pop-up (Components). [spec](../../../implementation-artifacts/spec-runde-fem-skjema-tekst.md))* *(Added 2026-11-23 in Story 2.2: step 2 has, under the respondent line, the three days as a plain list in body text, each «**Fredag 26. mai**: what happens», then the «Ja»/«Nei» group, named by the `h1`. After «Nei» the same sheet shows the heading «Velg dagene for hver person» in the label style and one fieldset per coming person with a checkbox per day. Layout and texts avgjort av Claude 2026-11-23: de følger FR-14 og FR-70 og formstegmønsteret i DESIGN.md, og ingenting i PRD eller DESIGN taler imot.)* *(Added 2026-11-23 in Story 2.3: steps 3 and 4 show, under the respondent line, why and what guests pay in body text (step 3: the lead about the whole-weekend cabin, «Hytte hele helgen: **1 500 kr** per person», left out at price 0, then the pay note; step 4: the pay note and the hint), one fieldset per person, then the running total. Avgjort av Claude 2026-11-23: følger FR-16/FR-32 og formstegmønsteret.)*
- **Check page:** warning notice «Obs: Svaret er ikke sendt ennå.» first, then the `h1` «Se over svaret før du sender» **[forslag]**, the check-answers list, the running total, "Send svaret" above "Tilbake".
- **Receipt:** success notice holding the `h1` «Svaret er sendt» and the sent-by line, Rikke's message, the summary, the total, "Betal nå" above "Betal senere", and the closing line directly below them.

### No valid link and privacy page

**No valid link (G1) and Personvern (G12)**, approved in [mockups/privacy-1.html](mockups/privacy-1.html) (Rikke, 2026-11-15). G1: the textured green page with one centred paper sheet 120px from the top: `heading-card` *italic* «Dette er en privat invitasjon», the small gypsophila (180px), one line of body text. No nav bar, footer band or seal. Under the sheet, a plain cream «Personvern» link (FR-66). *(Changed 2026-11-21 in Story 1.8: the error pages reuse G1's sheet, heading and gypsophila, and never show names, date, place, seal or nav bar. 404 «Vi finner ikke denne siden» («Lenken kan ha en skrivefeil. Invitasjonen ligger der den var.»), 500 «Noe gikk galt hos oss» («Prøv igjen om litt.»), CSRF failure «Skjemaet ble ikke sendt» («Det skjer når siden har stått åpen lenge, eller når nettleseren ikke tar imot informasjonskapsler. Gå tilbake og prøv igjen.») and 400 «Siden kunne ikke vises» («Prøv å åpne lenken på nytt.»). When the address starts with a valid link, the 404, 500 and CSRF pages add the outlined back button on green, «Tilbake til invitasjonen», under the sheet (as at the bottom of an info page), and the footer band with the couple's phones; the 500 and CSRF pages then end with «Går det fortsatt ikke, send oss en melding.» Without a valid link, and always on the 400 page, they end with «Går det fortsatt ikke, ta kontakt med brudeparet direkte.» and show neither button nor footer; a 404 without a valid link is G1 itself. The wording has no mockup; it was Claude's proposal and was approved as built (godkjent av Rikke 2026-11-23).)* G12: the info-page frame (Layout › info pages) with the title «Personvern», jump links and one sheet per part; the last sheet lists each household member with a secondary button «Trekk samtykket for <name>». The withdrawal dialog is a paper sheet over the 60 % scrim with an *italic* heading, «Avbryt» (secondary, focused) and the primary «Slett allergiopplysningene». The button is primary, not Destructive, on purpose: it is the guest's only confirmation, as in Rikke's approved render. Destructive buttons are only for the couple's tier-3 actions.

### Narrow widths

**Narrow widths (200 % zoom, 180 CSS px).** Every image (illustration, flower lines, gypsophila, photo frames) has `max-width: 100%` and keeps its aspect ratio; the hero's corner branches are a share of the sheet's width, and the front page's column clips what reaches past its edge, so they never cause sideways scroll. Below about 300px layout width a topic row stacks: the framed picture (up to 136px) above the text. Below about 260px the programme timeline becomes one-sided: the line moves to the left edge and every event sits to its right, left-aligned, without the overlap. Measure these breakpoints in the build (review A2-01, A2-02). *(Changed 2026-11-20 in Story 1.6: below 22.5em (360px at the default text size) each jump link takes its own line and the middle dots, which are `aria-hidden` spans since some screen readers read CSS `content` aloud, are hidden, so a dot never starts a line. Measured in Edge with the self-hosted EB Garamond, the widest line «Komme dit · Husregler · Antrekk» was about 328px with the mockup's 4px inline margin on the nav and 7px dot padding, more than the 320px it had at 360px, so «· Antrekk» wrapped onto a fourth line starting with a dot. The build drops the nav's inline margin and pads the dots 5px, so the line is about 320px of the 328px content box at 360px and the three approved lines hold; it needs about 352px with the 16px gutters, rounded up to 22.5em for a margin, in em so it follows a larger text size. The info and story sheets take `{spacing.gutter-narrow}` as their inline padding below 260px. Jump targets are cleared by the `html` scroll padding alone, with no `scroll-margin`.)* *(Rule added 2026-11-21 after the Epic 1 retrospective: every layout breakpoint is written in em (1em = 16px at the default text size), never in px, so it follows a phone set to a larger default text size. Stories 1.5, 1.6 and 1.7 each found a px breakpoint that broke at 20px default text. Measure each breakpoint in the build at the default size and at 20px.)* *(Changed 2026-12-04 in the pretest polish, DW-29: the last three px breakpoints are now em: 21.2487em, 18.7487em and 16.2487em, the same 340, 300 and 260px at 16px text. The narrow gutters and the one-sided timeline share the 16.2487em query. Measured in Edge at 16px and 20px default text: at 16px nothing moves. At 20px a 360px phone takes the small-phone gutter and stacks the topic rows, as a 288px phone does at 16px. No sideways scrolling.)* *(Changed 2026-12-05, MT-11: after the 2026-11-21 spacing (DW-26) the place line wrapped again at 320 × 568 (it needs about 279px at 0.08em, and the box has 276px), so the hero ended at 578px. Rikke left the choice to Claude, who picked tighter letter spacing for the place line below 22.5em: 0.05em instead of 0.08em, still small capitals at 20px. At 360px and wider it is unchanged. MT-11 measured the hero ending at 552px at both 360 × 560 and 320 × 568.)*

### Admin screens

**Admin:** same tokens, denser. The admin page is the **flat** `page-green` (no texture), because admin text on the green is 18px and cream text under 19px may only stand on flat green (review A2-04). Panels use `{spacing.admin-panel-padding}` and `{spacing.admin-gap}`; lists and tables rather than cards; quick tasks (find guest, copy link, see if answered) fit one phone screen (FR-48). When density and targets collide, **44px targets win**; lists scroll. *(Added 2026-12-04 in the pretest polish, DW-81: the household row a link lands on in Gjester is marked with a 4px `green-dark` bar on the left over `field-surface`, and with a `Highlight` outline in forced colours. On a PC a small script finds the table row. Links that are not «back», such as «Legg til husstand» and «Allergilisten», use their own `admin-link` class with the same 44px target. A notice placed straight on the admin page stands on `panel-cream`, like every notice.)*

**Admin home (A2)**, as approved in [mockups/admin-rework-1.html](mockups/admin-rework-1.html) (memlog, *Admin rework approved*; PRD FR-54, FR-56, FR-57). The earlier grouping in `.working/key-admin-overview.html` (summary first, «Dager, senger og mat» in one panel, attention list last) is **superseded** and stays in `.working/` only; the helper view is rendered in [mockups/helper-view-1.html](mockups/helper-view-1.html). Order on the page, under the Admin nav:

1. **Attention panel** «Trenger oppfølging (n)» — first, without scrolling. Shows as many items as fit while the answer-progress line below still sits on the first screen (two items at 360 × 560 in the render), then «Vis alle n». Empty: the panel heading becomes the check icon + «Ingenting trenger oppfølging nå», with «Vis håndterte» below.
2. **Svar panel** — the answer-progress line «Svart: X av Y husstander», a progress bar under it, the Kommer / Kommer ikke / Ikke svart ennå rows, and «Se hva alle har svart» (to A4, FR-57).
3. **Count links (2026-11-26, Story 3.3):** a count above 0 is a link in the row's `dd`: the global underline stays (not colour alone), the target is `inline-flex` and at least 44px tall, the focus ring is the panel's; a 0 is plain text. A3 (`/admin/tall/<slug>/`) reuses the row look: a straight cream `admin-panel` with divider-separated rows (name in 600, household in `ink-muted`) under the title and a «Tilbake til Oversikt» link on the green.
4. **Summary panels**, one small panel per group, in this order: *Når kommer de?* · *Overnatting* · *Mat* · *Allergier (med samtykke)* · *Fjelltur fredag* · *Betaling (husstander som kommer)*. Contents: EXPERIENCE › Component Patterns › Admin summary panel.

**Gjester (A4) and the household page (A6)**, approved in [mockups/admin-guests-1.html](mockups/admin-guests-1.html) (Rikke, 2026-11-15; the full overview and the guest list are one page). *Gjester*: the page title in `admin-title` on the green, the count «30 husstander · 70 gjester», a panel with the search field and «Legg til husstand», then the household list (Overview table). *Household page*: a back link «Alle gjester», the household name as title, then four admin panels: *Svar* · *Betaling* · *Lenker* · *Husstanden*. «Fjern husstanden» is a Destructive button 28px below the last safe button. The tier-3 dialog lies over a 60 % scrim: heading in 600 weight, the consequence sentence, the typed-confirmation field, «Avbryt» first and «Fjern husstanden» apart below. *(Changed 2026-12-05, DW-102, Claude's choice delegated by Rikke: from 60em the search panel's «Søk» button sits beside the field at its natural width, level with the field's bottom edge, instead of filling the 72rem panel; below 60em it stays full width under the field like every form button on a phone.)*

**Betalinger (A9)**, approved in [mockups/admin-payments-1.html](mockups/admin-payments-1.html) (Rikke, 2026-11-15). Same frame as *Gjester*. *List*: title and «25 husstander som kommer», a «Til sammen» panel of summary rows (label left, amount right), then the household list with status tags stacked under the name. *Household payment page*: back link «Alle betalinger», then panels *Status* · *Registrert* (one row per entry: date, «Mottatt 600 kr», secondary «Angre») · *Registrer betaling* (two radio choices, the amount field with the hint «Dagens dato settes selv.», and the one primary button «Registrer») · *Betalingsmelding*. The tier-2 dialog has «Avbryt» (secondary, focused) above the primary «Registrer 300 kr». After saving, an admin panel with the check icon, «Registrert: mottatt 300 kr.» and «Angre» stands first under the title.

## Elevation & Depth

**Paper sheets on an envelope.** Every guest content panel is a cream sheet lying on the green page, as the main sheet in [inspiration 01](../../ux/inspirasjon/01-Vibe.jpg): a soft, slightly wavy, hand-made edge with fine fibre, in **the sheet's own colour** (no lighter rim, no inner ridge, nothing chalk-white), and a soft shadow underneath. Chosen over three rounds of edge renders (memlog, *Sheet edge* and *Sheet edge refined*; edge B3). Still **no folds, no backing sheet, no layered or offset sheets** (memlog override dropping the layered-sheet card style). Reference: [mockups/paper-ceremony-5.html](mockups/paper-ceremony-5.html), filter `edge-b3`. *(Added 2026-12-13, [spec-hastighet-runde-3.md](../../../implementation-artifacts/spec-hastighet-runde-3.md): in Safari and on iPhones each sheet was shown as a picture of the same filter, drawn once.)* *(Changed the same evening, [spec-papirkant-bilder.md](../../../implementation-artifacts/spec-papirkant-bilder.md), AD-22: the edge and shadow are two pictures of the filter in the stylesheet, for every browser with `mask-border`. The edge repeats every 360px across and 72px down instead of being unique all the way round; Rikke approved it from a side-by-side picture: «supert».)* **Admin panels keep straight edges** with the same cream paper texture and no edge filter: admin is a working tool, denser, and the attention panel's green top rule needs a straight edge (Rikke chose A in [.working/admin-edge-1.html](.working/admin-edge-1.html), 2026-11-15).

How the sheet is built, so the edge never touches the text:

- Colour, texture, edge and shadow sit on a layer **behind** the content (`::before`); only that layer is filtered. Text, links and focus rings stay sharp, and their contrast is unchanged.
- The edge is an SVG filter (displacement for the wave, fine noise for the fibre, blur 3.2px offset 2.5px at 42 % `#141A0C` for the shadow). If it is slow on old phones, the build may swap it for a pre-rendered edge image with the same look (memlog, *Technical defaults while folding in*).
- Where filters are unsupported, the sheet falls back to flat `panel-cream` with `{rounded.sheet}` corners. Under forced colours (Windows high-contrast mode) the cream becomes `Canvas` like the page, so sheets, admin panels and dialogs get a 1px `CanvasText` border there. The edge and shadow are decoration; the flat sheet is a complete design.

Depth appears in exactly six places:

- **The sheets**, as above.
- **The photo frames**: `drop-shadow(0 2px 3px rgba(10,14,6,.4))`, so the oak frame lifts off the green; the lace frame on the info pages `drop-shadow(0 1px 1.5px rgba(10,14,6,.35))`.
- **The wood buttons**: `drop-shadow(0 2px 3px rgba(10,14,6,.35))` under the walnut plaque (a filter, so it follows the plaque's shape) and a soft text shadow `0 1px 2px rgba(0,0,0,.6)` under the cream word. *(Until 2026-12-08 this place was the seal's drop shadow; then the plank's box shadow, until round three.)*
- **The footer sign** from 48em: `box-shadow 0 3px 8px rgba(10,14,6,.45)` on the centred sign, and the same text shadow under its cream text.
- **The sticky nav bar**: a 1px hairline of `cream-on-green` at 22 % along its bottom edge, so content visibly slides under it.
- **Dialogs**: a cream sheet over `{colors.scrim}` at 60 %; on guest pages the sheet has the paper edge, in admin the straight edge.

**Paper texture.** Page and sheets carry a fine paper texture: tiling SVG noise (inline data-URIs, no network). The sheets' grain and fibre are blended with `overlay` around mid-grey, so the **average colour is unchanged**; since 2026-12-07 they are the calmer pair from the envelope prototypes (weaker grain and fibre, decision 8). The page is, since round two (R1, 2026-12-08, [spec-runde-to-nytt-utseende.md](../../../implementation-artifacts/spec-runde-to-nytt-utseende.md)), one tile with `page-green` baked in as its fill (`--paper-green`): fine grain, fibre both across and down, and a faint cloud, added as grey noise × 0.11 − 0.055 and drawn with no blend mode. It replaces the calm `--grain-green` of [mockups/paper-ceremony-5.html](mockups/paper-ceremony-5.html). Its measured average is `#56634D`, a little darker than its fill, which is why the flat nav bar uses that colour (`nav-green`). Contrast is checked against the worst case on each surface (memlog, *Technical default, measured*): the lightest pixel or 3 × 3 px average on the green, and the darkest single pixel on the sheet:

- **Green:** measured 2026-12-08 in Edge at device pixel ratio 1 on the built page: the single lightest pixel gives **5.13:1** with cream, 5.26:1 averaged over 3 × 3 px, so every pixel passes. The rule stays as it was: cream text of **19px or more** on the textured green (the lead-in, the whole «Alt om helgen» section, and the title, back link and jump links of the info pages); the 18px nav words stand on the **flat** `nav-green` bar (5.53:1). *(Before round two the green texture's worst 3 × 3 px average was 4.50:1 and its lightest pixel `#6D8358` 3.61:1; memlog, *Contrast method refined*.)*
- **Sheet:** measured the same way, the darkest pixel is `#EEE3CD`. Worst cases: `ink` 9.31:1, `ink-muted` 5.47:1, `warning` 5.64:1, `success` 6.13:1, `error` 6.60:1, `green-dark` 8.04:1. All pass. *(Before round two: `#DBCFB4`, with `ink-muted` at 4.51:1.)*
- Re-measure on a screenshot of the built page if the texture changes. The texture is decoration: if it fails to load, the flat token colours are the design.

## Shapes

Guest sheets have a soft, hand-made edge (Elevation & Depth) over `{rounded.sheet}` (5px) corners, which is also their flat fallback. Inside the sheets everything is crisp: `{rounded.sm}` (3px) for fields, notices and tags; `{rounded.md}` (4px) for buttons and checkboxes; `{rounded.full}` only for radio buttons. No pills, no circles for surfaces, no arched or scalloped tops, no torn or ripped look (the edge is soft, not jagged).

The organic shapes come from Rikke's own images, not from code:

- The **seal**: an uneven, hand-pressed wax disc with *R & V*, glossy dark green ([06-Stamp.jpg](../../ux/egne-bilder/06-Stamp.jpg), cut out to [mockups/segl.png](mockups/segl.png)). Since round two only the source of the tab and home-screen icons.
- The **gypsophila divider**: two crossing sprigs with green stems and white flowers ([07-Flowers.jpg](../../ux/egne-bilder/07-Flowers.jpg), cut out to [mockups/brudeslor.png](mockups/brudeslor.png)).
- The **corner branches**: airy gypsophila branches, petals lightened so they show on the green ([19-CornerFlowers.jpg](../../ux/egne-bilder/19-CornerFlowers.jpg), cut into [mockups/hjorne-oppe.png](mockups/hjorne-oppe.png) and [mockups/hjorne-nede.png](mockups/hjorne-nede.png)).
- The **flower line**: a thin line with a small gypsophila bouquet, all white since round five (Rikke's [26-FlowerLineWhite.png](../../ux/egne-bilder/26-FlowerLineWhite.png), cut in `tools/prepare_images.py` with its colours kept; in round four her transparent [25-FlowerLine.png](../../ux/egne-bilder/25-FlowerLine.png) with the olive line recoloured cream, since it disappeared on the green; before that [20-FlowerLine.jpg](../../ux/egne-bilder/20-FlowerLine.jpg), cut out to [mockups/blomsterlinje.png](mockups/blomsterlinje.png), whose white petals on white came out hollow).
- The **photo frame**: a square frame of dark oak with carved leaves in the corners ([21-PhotoFrame.png](../../ux/egne-bilder/21-PhotoFrame.png), as [mockups/ramme-eik.png](mockups/ramme-eik.png)). Pictures inside it are square-cut, never oval and never faded into the green (rejected in rounds 1–2).
- The **lace frame** on the info pages: Rikke's thin lace ([11-Frame.jpg](../../ux/egne-bilder/11-Frame.jpg)), in cream, as [mockups/blonde.png](mockups/blonde.png) (round three).
- The **walnut plaque** behind the nav «Svar» and the bottom sheet's primary button ([23-WoodButton.png](../../ux/egne-bilder/23-WoodButton.png)), and the **carved sign** behind the footer ([24-WoodSign.png](../../ux/egne-bilder/24-WoodSign.png)), both recoloured to the oak frame's colour and tone (same mean and spread per channel; Rikke: «samme farge og tone som rammene … kjøligere»). Rikke: they should look as good as the footer sign. *(Round three, 2026-12-08: they replace the plank [22-WoodPlank.png](../../ux/egne-bilder/22-WoodPlank.png), which is no longer used.)*

*(Changed 2026-12-08, round two: the corner branches, the flower line, the oak frame and the plank replace the lily garlands ([09](../../ux/egne-bilder/09-FlowersTop.jpg), [10](../../ux/egne-bilder/10-FlowersBottom.jpg)) and the cream lace frame ([11](../../ux/egne-bilder/11-Frame.jpg)) on the site, and the seal left the hero. Their old cutouts stay in `mockups/` as the record of the earlier design. Round three (2026-12-08) brought the lace frame back on the info pages.)*

The seal and gypsophila are cut out with [.working/cutout-segl-brudeslor.py](.working/cutout-segl-brudeslor.py), the old lilies and lace frame with [.working/cutout-liljer-blonde.py](.working/cutout-liljer-blonde.py), the corner branches with [.working/cutout-hjorner-brudeslor.py](.working/cutout-hjorner-brudeslor.py) (petal mask plus soft shadows, petals lightened), and the twelve programme icons with [.working/cutout-ikoner.py](.working/cutout-ikoner.py) (one shared scale so every line weighs the same) (usage in each file). The old flower line (20) was made white-to-transparent with a light line; since round four the flower line (25) and the frame are Rikke's transparent PNGs. `tools/prepare_images.py` scales them for the site, and cuts and recolours the walnut plaque and the sign itself (round three: the plaque cropped to its board; the sign's grain without edge or leaves, its edge, and its four corners with a soft fade; round four: the nav's taller plaque, the corners without their moulding and the sign darkened), capping their lightest grain (Contrast pairs). The front page's images, the wood the stylesheet loads included, stay within 450 KB together and each file within 100 KB (NFR-7, tested). The budget was 300 KB until round three, when Rikke chose 450 KB so the footer sign stays sharp on a PC (2026-12-08); the sign sits at the bottom of the page, so the first screen is no slower. If Rikke replaces an image, run the script again rather than editing the PNGs. Code-drawn sprigs, seals and lace were tried and rejected ("så jalla ut", memlog 101–105; code lace L1/L2, memlog 2026-11-15).

## Components

Frontmatter key in brackets where one exists.

| Component | Visual spec |
|---|---|
| **Page** [`page`] | The `{colors.page-green}` paper tile, fibre across and down *(round two R1, 2026-12-08)*. Never plain white anywhere. |
| **Paper sheet** [`paper-sheet`] | The surface of every guest content panel: cream, textured, soft hand-made edge in its own colour, soft shadow, all on a layer behind the content. Flat `{rounded.sheet}` fallback (Elevation & Depth). |
| **Nav bar** [`nav-bar`, `nav-words`] | Full-width strip, **flat** `{colors.nav-green}` (no texture; the measured average of the textured page, so bar and page match), 64px, a faint cream hairline below. Nav words left (Program · Praktisk · Vår historie), `{typography.nav-words}` in `{colors.cream-on-green}`, **not underlined**, 20px apart (8px below 340px layout width, so the bar stays one line at 320px), each ≥ 44 × 44px; no separator characters; may wrap to two lines; no hamburger. Current page: 2px underline, offset 4px (approved in the info-page renders). Sticky only on a screen at least 400px tall and 20em wide; the hairline is a box shadow, so it adds no height. *(Changed 2026-11-20 in Story 1.5: the width condition was added, in em so it follows the phone's text size, because a bar whose words wrap to several lines would cover what a link jumps to; jump targets are cleared by `scroll-padding-top` on `html` alone, since a `scroll-margin-top` on the RSVP and info sheets as well would double the gap.)* *(Changed 2026-12-08, round two R3 and decision 9: flat `nav-green` instead of `page-green` («menylinje har glatt bakgrunn i samme farge»; a wooden bar was tried and rejected), and 20px between the words instead of 12px («litt mer luft»), measured to fit one line at 360px.)* |
| **Nav "Svar" button** [`nav-svar`] | Right end of the nav bar: a **wood button** (below), ≥ 44px tall, padding 0 15px inside the leaf ends (0 7px below 24em, so the three words 20px apart and «Svar» fit one line at 360px; 0 3px below 21.25em, with 4px between the words and the button, for 320px). Since round four it has its own, taller plaque (`treknapp-nav.png`: the middle rows stretched, ends drawn 15px wide), so at the same height and width its leaves are a little smaller (Rikke: «ble bra!»). Under forced colours the image goes and a 1px `ButtonText` border shows the button. *(Changed 2026-12-08, round two R4: it was `green-dark` with a 1px cream border. Pink was rejected («ikke rosa knapp»); the wood takes the frames' «samme farge og tone … kjøligere». Round three: the walnut plaque instead of the plank. Round four, 2026-12-08: smaller leaves at the same size; the edge is unchanged.)* |
| **Wood button** [`wood-button`] | Rikke's **walnut plaque** (egne bilder 23, recoloured to the oak frames) as a `border-image` with only the two carved-leaf ends sliced (44px of the 480px file, 18px on the page, the leaves at the scale Rikke approved in the prototype), so the leaves never stretch and only the middle does. Cream text with a soft shadow, **no border**, a drop shadow under the wood, `{colors.wood}` under the middle as a fallback. Hover lightens the wood and the word (`brightness(1.12)`). Used for the primary button in the front page's bottom sheet («Svar på invitasjonen», «Se eller endre svar», «Se hele svaret») and, since round four as its own taller copy `treknapp-nav.png` with 15px ends (smaller leaves at the same size), for the nav «Svar»; since round five 2a also for the form steps' forward button, «Fortsett» and «Se over svarene» (Rikke, 2026-12-09: «Ønsker også at denne knappen, sammen med "Fortsett"-knappene skal ha treverk slik som knappen for å åpne svarskjemaet har»), scoped to the form sheet (`.form-sheet .button--wood`). The secondary buttons, «Send svaret» on the check page and the dialogs' buttons keep their own look. Under forced colours the image goes and a `ButtonText` border shows the button. *(Round three, 2026-12-08: Rikke wanted more wood, the buttons as good as the footer sign.)* |
| **Hero sheet** [`hero-panel`] | Centred, in this order: illustration, «Kjære <household>» in the invites style, names, invites line, swelled rule, date and place in small capitals, swelled rule, short deadline line with the "Svar" link; gypsophila branches in the top-left and bottom-right corners *(greeting moved above the names 2026-12-06, Rikke, family user test 2026-12-06)*. No frame around the sheet. Rendered in [mockups/paper-ceremony-5.html](mockups/paper-ceremony-5.html); the round-two look in [.working/konvolutt-58-brudeslorhjorner.html](.working/konvolutt-58-brudeslorhjorner.html). *(Changed 2026-12-08, round two R6, R7, R11: no seal, two rules instead of the gypsophila divider, the corner branches, more room at the top; rejected on the way: five other rule shapes, apple-blossom corners, a cooler watercolour, the same without sky, a fjord crop, the line drawing 05 and a dark wooden frame around the sheets. [spec](../../../implementation-artifacts/spec-runde-to-nytt-utseende.md))* |
| **Swelled rule** [`hero-rule`] | An 84 × 4 inline SVG, 1.6px thick in the middle and 0.4px at the ends, filled with the text colour (`ink` on the sheet). One under the invites line and one above the deadline line, in all three deadline states. Decorative (`aria-hidden`). A short rule drawn in code, like the scroll hint's chevron: Rikke approved it in the prototype. |
| **Corner branches** [`hero-corner`] | Rikke's gypsophila branches, top-left and bottom-right of the hero sheet, reaching 18px past the top or bottom edge and 12px past the side onto the green; 57 % of the sheet wide on a screen at least 43.75em tall (from 58 % the bottom one's petals reach under «Svar sendt … · Se svaret» for a household that has answered, a longer line than the «Svar innen …» Rikke saw in the prototype; she chose equal corners at 57 % over 62 % at the top and 57 % at the bottom, 2026-12-08), 46 % below that, so they never meet the deadline line *(50 % and 34 % until round three and 56 % and 40 % until round four, each time when Rikke wanted them slightly larger; measured clear of the text at 320, 360 and 390px, short and tall, MT-142 and MT-144)*. Behind the text (they lie in the corner, never slanting into the text: Rikke). Decorative (`alt=""`). The front page's column clips what reaches past the screen edge. |
| **Scroll hint** | *(Added 2026-12-06, Rikke, family user test 2026-12-06: the testers did not see that the invitation goes on below the sheet.)* A cream down-arrow (`cream-on-green`), centred 6px under the hero sheet: a 44 × 44 link to «Alt om helgen» with the hidden text «Bla ned til resten av invitasjonen». It bobs 12px down and back, 2s per bob, from 0.6s after load, and keeps bobbing until the guest scrolls. Between 40px and 160px of scrolling the hint fades out (a CSS scroll-driven animation, `animation-timeline: scroll(root)`, so the page still has no script). That is the «hide» of WCAG 2.2.2, and on that basis Rikke accepted more than 5 seconds of motion. The fade starts at 40px so that on the smallest phones (360 × 560, 320 × 568), where the hint sits just below the fold, it is fully seen before it fades. Back at the top it shows and bobs again. A focused hint is never faded; its arrow keeps bobbing. A browser without scroll-driven animations (older Safari, Firefox) cannot hide it, so there the arrow bobs twice (under 5s) and stands still. Under reduced motion it neither moves nor fades. The chevron is drawn in code, an exception to the rule against icons drawn in code, approved by Rikke. *(History: Rikke turned down a static text line with an arrow and a static arrow (screenshots), and from two videos chose the bobbing arrow alone, first built as three 8px bobs of 1.4s after 1.2s, about 4s. After deploy she wrote «pilen beveger seg ikke på mobil, og på pc gjør den bare tre raske bevegelser så gir seg» and chose video E, the slow bob until scrolling. [spec](../../../implementation-artifacts/spec-pil-til-man-blar.md))* |
| **Wax seal** [`wax-seal`] | Rikke's seal image, the source of the favicon (32px) and the home-screen icon (180px, on `page-green`). *(Changed 2026-12-06, Rikke, family user test 2026-12-06: the 32px tab icon is twice as bright as the seal, since the dark green was hard to see in a tab.)* *(Changed 2026-12-08, round two R6: the seal is no longer on the hero sheet; it was 74px wide with its top 36px above the sheet's top edge. Part B of the envelope spec puts the new bronze seal on the envelope and in the icons.)* *(Changed 2026-12-11, part B, [spec](../../../implementation-artifacts/spec-konvolutt-apning.md): the seal is now Rikke's bronze seal, egne bilder 17, cut out of its black background by `tools/prepare_images.py`. It sits on the envelope flap (19 % of the envelope, about 72px) and is the source of both icons. The tab icon is no longer brightened: the bronze shows in a tab as it is.)* |
| **Hero illustration** [`hero-illustration`] | [Rikke's watercolour 18](../../ux/egne-bilder/18-Illustration.jpg) (the bell house and main house among pines, a light watercolour fading into white), **shown whole** at 262px wide, pulled up 12px (its top is empty sky), `mix-blend-mode: darken` so its paper melts into the cream (`normal` under forced colours). Final file has no signature or text and ships with the app. *(Changed 2026-12-08: watercolour 18 replaces [04](../../ux/egne-bilder/04-Illustration.jpg), chosen 2026-12-07 among four new watercolours (decision 11). The link preview stayed on 04 until part C, 2026-12-13, when it became the closed envelope filling the whole picture, with no background: [spec-konvolutt-forhandsvisning.md](../../../implementation-artifacts/spec-konvolutt-forhandsvisning.md).)* Alternatives I5–I8: [mockups/illustration-3.html](mockups/illustration-3.html) (I7 chosen). The 150px cropped band in front-page-2.html is superseded (Rikke: "kuttet for mye"). |
| **Flower divider** [`flower-divider`] | Rikke's gypsophila image, 180px above the child-free line in the RSVP sheet and the status block, and on the no-valid-link and error pages. Decorative (`alt=""`), no blend mode. *(It was also 224px in the hero until 2026-12-08, when the swelled rules took its place; round two R10 kept it on the RSVP sheet after lilies 08, an apple-blossom branch and a gypsophila row were tried.)* |
| **Flower line** [`flower-line`] | Rikke's thin line with a small gypsophila bouquet, all white, 296px wide: above the details heading and below the last topic row (the same image twice). Decorative (`alt=""`). With the gypsophila in the hero corners and the RSVP sheet, the only flowers on the page. *(Changed 2026-12-08, round two R9: it replaces the lily garlands 09/10; apple-blossom arcs and two gypsophila rows were tried. Round four, 2026-12-08: made from Rikke's transparent [25-FlowerLine.png](../../ux/egne-bilder/25-FlowerLine.png) instead of 20, whose white flowers on white came out hollow when cut out; the straight line is recoloured to the old light cream. Round five, 2026-12-09: made from Rikke's all-white [26-FlowerLineWhite.png](../../ux/egne-bilder/26-FlowerLineWhite.png), flowers, stems and line, with no recolouring.)* |
| **Lead-in** [`lead-in`] | One italic line on the textured green, 24px, e.g. «Vi gleder oss til å feire med dere». |
| **Details section** [`details-section`] | «Alt om helgen» directly on the textured green, no sheet: top flower line, `heading-section` *italic* centred with a 1px cream hairline under it, the topic rows, bottom flower line. Rendered in [mockups/front-page-3.html](mockups/front-page-3.html); the rounds that led here are in `.working/finer-details-1.html` to `-10.html`. |
| **Topic row** [`topic-row`] | Picture in the oak frame left (136px), text right: `topic-title`, one line of `body` *italic*, then «Les mer» as an outlined button on green. Only «Les mer»; directions and other links live inside the topic's page. Pictures can carry information: `alt` describes them when they do, and is empty when the title says it all **[ASSUMPTION]**. |
| **Photo frame** [`photo-frame`] | Rikke's oak frame with carved leaves over a square-cut photo that fills its window, 6.5 % in from each side, soft drop shadow; 136px in the front page's topic rows (the info pages use the lace frame, below). Decorative (`alt=""` on the frame). Never oval, never a soft fade, never a stamp or double-line frame (rejected as «for harde»). *(Changed 2026-12-08, round two R8: it was the cream lace frame (egne bilder 11) and the `lace-frame` classes; a cream frame and a darker ornate frame were tried.)* |
| **Lace frame** [`lace-frame`] | Rikke's cream lace (egne bilder 11) over a square-cut photo that fills its window, 220px, centred at the top of an info sheet, soft drop shadow; the geometry from before round two (commit d9e035a). Decorative (`alt=""` on the lace). *(Back on «Praktisk» and «Vår historie» in round three, 2026-12-08: Rikke liked neither a plain photo with rounded corners and a shadow nor a cream paper edge, tried two gypsophila wreaths, then chose: «la oss gå tilbake til 11.Frame og si oss fornøyde med det».)* |
| **Info page title** [`info-page-title`] | `heading-page` *italic*, centred, cream on green, 1px cream hairline under it; the page's `h1`. |
| **Back link** [`back-link`] | «← Tilbake til invitasjonen» at the top of every info page: cream, 20px, underlined, ≥ 44px. At the bottom the same words are an outlined button on green (FR-11). |
| **Jump links** [`jump-links`] | A `nav` labelled «Hopp til» under the info page title: short words in small capitals, 19px, centred in balanced lines (two or three words each), a decorative middle dot between words on the same line, no underline (they read like the nav words), each ≥ 44px tall (`{spacing.target-min}`; raised from 40px after review A2-05). Each balanced line is its own list. Rendered in [mockups/info-praktisk.html](mockups/info-praktisk.html). A large list with underlined words (round 2) was «rotete og stort»; closed sheets that open (round 3) were «ikke så fint og koselig». |
| **Info sheet** [`info-sheet`] | One paper sheet per part of an info page: `heading-card` *italic* with a 1px ink hairline under it, then `body` text; facts lead with a 600-weight label («**Adresse:** …»); lists keep their bullets; links are underlined; one outlined dark-green button where a part needs an action («Åpne veibeskrivelse i kart»). An optional photo in the oak frame, 220px, centred at the top of the body. Sheets are 20px apart. |
| **Programme timeline** [`programme-timeline`] | One ordered list per day: a thin centre line, a 6px ink dot per event, events alternating left (right-aligned) and right (left-aligned), each overlapping the one before by 36px so the timeline stays compact. Each event: icon, time (`small`, lining figures), short name (`body` *italic*). Rendered in [mockups/info-program.html](mockups/info-program.html). |
| **Programme icon** [`programme-icon`] | Rikke's line drawings ([egne-bilder/14-Icons.jpg](../../ux/egne-bilder/14-Icons.jpg)), cut out to one PNG each and recoloured to `ink`, 56px, above the time. Decorative (`alt=""`): time and name carry the meaning. The same icon may repeat (breakfast on Saturday and Sunday). Under forced colours each icon sits on a white circle, because the dark PNG almost disappears on a dark contrast theme's black sheet *(Rikke chose this on 2026-11-21 from screenshots with and without the circle; built 2026-12-04 in the pretest polish, DW-27: `forced-color-adjust: none`, white background, 50% radius, 4px padding inside the 56px)*. |
| **«Godt å vite»** [`good-to-know`] | At the foot of each day sheet, after a faint hairline: italic «Godt å vite», then a bulleted list of what costs money («**Frokosten betales selv:** [x] kr.»), what to bring and who covers what. |
| **Story sheet** [`story-sheet`] | *Vår historie*: one paper sheet without its own heading (the page title says it), a photo in the lace frame (220px), chapters each opened by an italic time · place line, an italic centred closing sentence, and the names as a signature in Imperial Script 40px. Rendered in [mockups/info-om-oss.html](mockups/info-om-oss.html). |
| **Voluntary line** [`voluntary-line`] | One italic cream line under the jump links on Programmet: «Alt i programmet er frivillig. Bli med på det dere har lyst til.» |
| **«Komme tidligere» sheet** [`early-sheet`] | A small paper sheet between the voluntary line and Friday on Programmet: a `<details>` whose `summary` reads *«For dem som ønsker å komme tidligere»* in italic (`small`), with a thin still chevron on the right that points up when open. Closed by default. Open, a hairline under the summary, then Rikke's two paragraphs about Thursday 25 May and the Friday hike, with «**Dette er ikke noe vi forventer.**» in bold. The summary is at least 48px tall with the focus ring; no script, no animation. *(Added 2026-12-09, round five: Rikke chose A, the chevron on the right, in [.working/runde-fem/tidlig-ark.jpg](.working/runde-fem/tidlig-ark.jpg). Wording corrected at Rikke's request, 2026-12-14.)* |
| **Outlined button on green** [`button-on-green`] | Transparent, 1.5px `cream-on-green` border and text, 4px radius, ≥ 44px tall, `button-small` 19px. Hover/pressed: border 3px; focus ring `focus-on-green`. On a cream sheet the same shape is drawn in `ink` («Åpne veibeskrivelse i kart»). |
| **RSVP sheet** [`rsvp-panel`] | Paper sheet after «Alt om helgen»: `heading-card` "Svar på invitasjonen", small gypsophila divider, «Barnefritt bryllup» (Rikke removed the rest of the proposed line), the full deadline «Svar innen tirsdag 4. januar 2028 kl. 23:59», primary button. When an unsent draft exists, a warning notice sits above the button. |
| **Primary button** [`button-primary`] | Full panel width, 52px, cream text on dark green, 2px transparent border (visible outline in forced colours). Only on paper sheets and admin panels — the nav "Svar" is the one exception. **One distinct primary action per screen; repeats of the same action are allowed** (nav "Svar" and RSVP button). Busy: keeps its colours, label becomes "Sender …". |
| **Secondary button** [`button-secondary`] | Outlined dark green on cream; border 3px on hover/pressed. For "Tilbake", "Betal senere", "Avbryt", "Nei, begynn på nytt". In form steps, check page and receipt it sits **below** the primary button, same full width **[forslag]**. |
| **Destructive button** [`button-destructive`] | Muted rust outline on cream, placed apart (tier 3 only); border 3px on hover/pressed. Filled rust is not used **[ASSUMPTION — "muted rust" read as outline]**. |
| **Focus ring** [`focus-ring`] | 3px outline at 3px offset on `:focus-visible` and on `:active` (tap feedback). Colour by the surface the ring is **painted on**: `focus-on-panel` on cream, `focus-on-green` on green or the footer. Never `outline: none`. *(Added 2026-12-04 in the pretest polish, DW-94: date and time fields also ring on `:focus-within`, because when Tab moves into the day, month and year of a date field, Edge matches neither `:focus-visible` nor `:focus` on the field. Browsers already show `:focus-visible` on every focused text field, so nothing else changes.)* |
| **Text link / "Les mer"** [`link-more`] | Inherits text colour, always underlined (1px, 4px offset; 2px on hover/pressed), target ≥ 44px. Never colour alone. |
| **Footer band** [`footer-band`] | Rikke's **carved wood sign** (egne bilder 24, recoloured to the oak frames) in three layers: one whole grain surface without leaves, laid once with `cover` and never repeated; the sign's moulded edge as a 7px `border-image`; the four carved-leaf corners at 36px, fading into the grain, with no moulding of their own, so each corner shows one edge. The grain, edge and corners are darkened alike, as under a 13 % layer of `rgb(22,13,6)` (Rikke: the sign drew too much attention; «fargen er fin»). Full width on a phone; from 48em a centred sign, at most 640px, with a soft shadow and the green around it (Rikke: full width «ble litt dårlig» on a PC). Cream text with a soft shadow, 20px: "Spørsmål? Send oss en melding:", then **each phone number on its own ≥ 44px row** ("Rikke 900 00 000", "Valdemar 900 00 001"), then "Personvern" as an underlined cream link. «Spør oss» was removed (Rikke, 2026-11-15; PRD FR-43 to FR-45). Under forced colours the wood goes and a 1px `CanvasText` border remains. *(Full-bleed `green-dark` until round three, 2026-12-08. Round four, 2026-12-08: 64px corners carried a piece of the board's moulding inside the sign's edge, so each corner showed a double edge; flat edges were tried and rejected («vi gjør ikke endring på kantene»).)* |
| **Text field** [`field`] | Field surface, 2px border, label above in `{typography.label}`, hint below in `{typography.body}` *italic* `{colors.ink}`. Error: 3px `{colors.error}` border and the error line (icon + text) between label and field. Variants: multi-line (≥ 4 lines, e.g. notes), search (A6), typed confirmation (tier 3). *(Added 2026-11-23 in Story 2.4: built as `.text-field` for the allergy note: a `textarea` with 4 rows and `maxlength="200"`, 20px body text, at least 44px tall, the hint referenced with `aria-describedby`.)* |
| **Choice control** [`choice-control`] | 26px box, 2px ink border; checkbox `{rounded.md}`, radio `{rounded.full}`; selected mark in `{colors.green-dark}` drawn so it survives forced colours (native input with `accent-color`, or a `currentColor` mark — never a background fill alone). Whole row ≥ 44px is the target. *(Added 2026-11-23 in Story 2.2: the day checkboxes on step 2 use the same native 26px control with `accent-color` and the same ≥ 44px row.)* Group error (a fieldset of choices): **no border on the group**; one error line under the legend, before the first choice: 22px triangle icon + «Feil: …» in `{colors.error}` (e.g. «Feil: Velg «Kommer» eller «Kommer ikke» for bestemor.» **[forslag]**), as in [mockups/key-form-steps.html](mockups/key-form-steps.html). |
| **Notice** [`notice`] | 4px left rule, 22px icon and text in the state colour on cream. Icon shapes differ: success = check, warning = circle with "!", error = triangle with "!", info (`ink`) = "i". Error and warning also start with a word ("Feil:", "Obs:" — proposal). Variants: success, warning, error, info; last-updated header (info). *(2026-11-27, Story 4.2: an optional list under the text (`.notice__list`, one line per item, spacing in `em`) and an optional closing paragraph, used by the conflict notice; both are inside one text column beside the icon, and neither makes the notice live.)* |
| **Error summary** | Error notice at the top of the step panel with a heading and linked list of errors. |
| **Status block** | Paper sheet shown once answered, in the RSVP sheet's place and centred like it: `heading-card` «Svaret er sendt», the small gypsophila, «Barnefritt bryllup» (kept, Rikke 2026-11-15), then «Sendt av Sigmund tirsdag 12. oktober 2027 kl. 14:31.», «Totalt for husstanden: 3 900 kr», «Meldt betalt: 3 900 kr, 12. oktober.», «Dere kan endre svaret fram til tirsdag 4. januar 2028 kl. 23:59.», and the primary button "Se eller endre svar" **[forslag — wording except the button]**. Rendered in [mockups/answered-1.html](mockups/answered-1.html) (approved placement, 2026-11-15; it replaces the second phone of the first receipt render, removed when the receipt was redrawn on 2026-11-15). *(Added 2026-11-26, Story 2.8: until Story 4.1 the block's only button is the secondary «Slik betaler du», shown only when something is owed; since 2026-11-27 (Story 4.1) the window line and the primary «Se eller endre svar» come before the deadline, 12px under the total, with 16px above each button; `#status` sits on the heading and has `scroll-margin-top: 26px` (= the sheet's top padding), so the sheet's edge shows under the sticky nav after a jump.)* |
| **Draft offer** | Paper sheet at the top of the form: heading «Vil du fortsette der du slapp?», one line saying when the answer was started, primary "Ja, fortsett", secondary "Nei, begynn på nytt". Rendered in [mockups/key-form-steps.html](mockups/key-form-steps.html). *(2026-11-26, Story 2.9: both buttons are in one POST form, full width, the secondary below the primary, like «Fortsett» and «Tilbake» on a form step.)* |
| **Progress line** | "Steg 3 av 6: Overnatting" in `{typography.body}`, directly under the step question; no graphic stepper **[ASSUMPTION]**. |
| **Respondent line** | "Jeg er **Sigmund** · Bytt" ("Bytt" is a button styled as an underlined link, ≥ 44px), directly under the progress line **on every form step**, so the guest always sees who is answering; switching opens a radio list of household members in the panel **[ASSUMPTION]**. *(Changed 2026-11-21 in Story 2.1: «Bytt» is a `<details>`/`<summary>`, so it works without JavaScript; the summary gives the button role and the expanded state, and its accessible name is «Bytt hvem som svarer». The panel holds the fieldset «Hvem svarer?» with one radio per member, the current respondent chosen, and a secondary «Velg» button (godkjent av Rikke 2026-11-23), which keeps the answers already chosen on the step.)* |
| **Running total** | Right-aligned "Totalt for husstanden: 1 450 kr", lining figures, `divider` hairline above, at the foot of each paid step. *(Added 2026-11-23 in Story 2.3: the visible `.form-total` is in the page at load and is not a live region (UX-DR17); an empty visually hidden `role="status"` beside it gets the new text when the script updates the total. The amount uses no-break spaces, so «1 500 kr» never breaks.)* |
| **Read-more disclosure** | Underlined "Les mer om …" with a small chevron; expands in place with a left rule in `{colors.divider}`. |
| **Consent block** | Section at the end of the allergies step, after a `divider`: purpose and recipients text (`body`), how to withdraw, then the Ja/Nei choice under its legend, then — when answering for others — the "Jeg bekrefter …" checkbox. No special colour; nothing pre-selected. *(Changed 2026-11-23 in Story 2.4: the text stands once, after the lead and before the people's fieldsets; each person's fieldset ends with a nested Ja/Nei fieldset «Får vi lagre opplysningene om <name>?» and, for others than the respondent, the confirmation checkbox, per the epics AC.)* |
| **Check-answers list** | Under the `h1` «Se over svaret før du sender» (decided in Story 2.5): one block per part (Hvem kommer · Dager · Overnatting · Måltider · Allergier og matbehov · Fjelltur fredag) with the part name and its "Endre" link on one line, then one line per person ("Sigmund: kommer"); `divider` between parts; "Ikke oppgitt" in `ink-muted`. Rendered in [mockups/key-check-page.html](mockups/key-check-page.html). *(Changed 2026-11-23 in Story 2.5: no prices per line, unlike the mockup: `wedding/rules/money.py` says no view or template adds prices itself, so only the household total from `household_total` stands under the list (AD-12). Blocks only for the steps that apply; the heading and «Endre» wrap under each other when there is no room; the FR-28 warning notice sits inside the allergy block; «Send svaret» above «Tilbake».)* |
| **Receipt panel** | Paper sheet. Success notice at top carrying the `h1` «Svaret er sendt» and «Sendt av Sigmund tirsdag 12. oktober 2027 kl. 14:31.» **[forslag]**; Rikke's message in `{typography.body}`; summary «Dette har dere svart» **[forslag]** and the running total; then "Betal nå" / "Betal senere" with the closing line «Du kan nå trygt lukke invitasjonen.» directly below them. Rendered in [mockups/key-receipt.html](mockups/key-receipt.html). |
| **Payment details** | Paper sheet «Slik betaler du» **[forslag]** listing amount, Vipps number, account number and payment message as selectable `body` text, each with a secondary "Kopier" button and «Kopiert» beside the last-used one; "Jeg har betalt" below **[ASSUMPTION]**. Rendered in [mockups/key-receipt.html](mockups/key-receipt.html). |
| **Envelope reveal** [`envelope`] | *(Changed again 2026-12-11, rounds 2–3 of [spec-konvolutt-justering.md](../../../implementation-artifacts/spec-konvolutt-justering.md), Rikke: «er forskjell er fint, bare ikke like mye»: the side flaps and bottom flap are `#34442B`, `#283421` and `#2B3824` (round 4: «litt mer forskjell»), with no light gradient. The moving card keeps its torn edge all the way: it shows the sheet drawn once as a picture. The phone's tap box and the press ring are off on the envelope; the tap opens it. The keyboard focus ring stays.)* *(Changed 2026-12-11 after Rikke's phone test (MT-153), [spec](../../../implementation-artifacts/spec-konvolutt-justering.md): the outside of the envelope is all the flap's green `#2F3D27` with thin fold lines (she found the shades «veldig ulike»); the flap opens in 2.2 s and the phases follow at 2.0, 3.3 and 5.6 s, about 7.3 s in all; the moving card fades over the real sheet at the end instead of being swapped, so it does not jump; after a tap focus is left alone, so no ring shows on the envelope or the sheet, and only a keyboard opening puts focus, with its ring, on the sheet.)* *(Built 2026-12-11, part B of the envelope spec, [spec](../../../implementation-artifacts/spec-konvolutt-apning.md), from the approved prototype [.working/konvolutt-14-gyllen.html](.working/konvolutt-14-gyllen.html); it replaces the «[If time]» row, which had the envelope in `page-green`, playing by itself, with a «Hopp over» button.)* Only on the guest front page, on the first visit on a device. A cover fills the screen: watercolour 15 ([15-Bakgrunn.jpg](../../ux/egne-bilder/15-Bakgrunn.jpg)) with `cover`, under a dark scrim of `scrim` (38 %, and 45 % more in two soft ellipses behind the words), so the cream words read. «Du er invitert!» above, Imperial Script 3.75rem (60px; with the names and the signature, the third use of the script face), and «Trykk på konvolutten for å åpne invitasjonen» below, EB Garamond 1.375rem (22px), weight 500, not italic, both `cream-on-green` with a soft dark text shadow (measured 2026-12-11, MT-152: with the shadow at least 4.25:1 behind the title's letters and 5.97:1 behind the hint's; without it the hint's lightest spot is 3.3:1, so the shadow is part of the contrast, see `deferred-work.md`). The envelope is drawn in SVG after Rikke's reference picture 16 (not on the site): back `#232E1D`, flap `#2F3D27` (inside `#2A3723`), side flaps `#36462D` and `#26311F`, bottom flap `#2A3723`, with the envelope's own paper texture, straight soft edges and rounded tips, `min(84vw, 380px)` wide at 750 : 510. It stays this deep green, darker than the page (R2). The bronze seal sits on the flap's tip and turns with the flap (decision 3). A tap opens it into a copy of the hero sheet, which becomes the hero (decisions 4 and 5; the motion is in EXPERIENCE.md › Envelope reveal). It is a button, «Åpne invitasjonen», with the cream 3px focus ring 8px out. No heart shape, no lace, no folds, no seal on the sheet (R6), no «Hopp over». |
| **Admin nav** | Reuses Nav words on the green page (Oversikt · Gjester · Betalinger · Innstillinger · Logg ut), **not sticky**, no "Svar" button; approved in the admin renders. *(Added 2026-11-26 in Story 3.1: «Logg ut» is a button in a POST form, drawn as a nav word; an item whose page is not built yet is plain text, not a link, until its story, so there is no dead link. The nav is left out of the login page and of an error page for a visitor who is not logged in.)* |
| **Admin panel** [`admin-panel`] | Every admin content block: `panel-cream` with the sheet paper texture, **straight edges** (no edge filter), `{rounded.sm}`, `admin-panel-padding`, `admin-gap` between panels, `admin-heading` for its `h2`. Admin page titles («Gjester», a household name) are `admin-title` (28px) in cream on the flat green. Saved confirmations («Registrert: mottatt 300 kr.» + «Angre», «Lagret.») are an admin panel with the check icon in `success`, first under the title. *(Added 2026-11-26 in Story 3.1: the login form and the error pages sit in one admin panel; the primary «Logg inn» button and the secondary «Til oversikten» / «Til innlogging» are full width inside it. The couple's error pages (403, 404, 500, CSRF failure under `/admin/`) are an `admin-title` `h1` and one admin panel with a short text and the way back, texts in EXPERIENCE › Microcopy.)* |
| **Helper read-only line** | *(Built 2026-11-26 in Story 3.2: shown on the working pages, not on the login page or the error pages.)* Under the admin nav, for helpers only: «Du kan se alt, men ikke endre noe.» in `cream-on-green`, 20px, with a 4px cream rule on the left; not a panel and no icon. Rendered in [mockups/helper-view-1.html](mockups/helper-view-1.html). |
| **Attention panel** [`attention-panel`] | A2's first panel: cream, `admin-panel-padding`, a 5px `{colors.green-dark}` rule along the top edge so it reads as "start here" (decoration; the heading carries the meaning) **[forslag]**. `admin-heading` «Trenger oppfølging (7)», then attention items with `divider` between, then «Vis alle 7» as an underlined link (≥ 44px) after a `divider`. Rendered in [mockups/admin-rework-1.html](mockups/admin-rework-1.html). |
| **Attention empty state** | The attention panel without the top rule: its heading becomes a 26px check icon + «Ingenting trenger oppfølging nå» in `{colors.success}` (icon and words, never colour alone), then «Vis håndterte». Rendered in [mockups/admin-rework-1.html](mockups/admin-rework-1.html) (second phone). |
| **Attention item** | Admin row: reason in 600 weight («Betalingen stemmer ikke», «Har ikke svart ennå»), household and detail in `admin-body`, one secondary action ("Merk som håndtert"); mismatches also carry the "Stemmer ikke" status tag (error icon + word). |
| **Answer progress** [`answer-progress`] | Top of A2's Svar panel: «Svart: 28 av 30 husstander» in `label` (20px, 600, lining figures), then a 12px bar (track `cream-on-green`, fill `green-dark`, 1px `ink-muted` border). **The text carries the number; the bar is decoration** (`aria-hidden`, fill drawn as `CanvasText` under forced colours). |
| **Admin summary panel** | One small cream panel per group (`admin-heading` + rows). Each row: `{typography.admin-body}` label left, count right as a link (0 is plain text); ≥ 44px tall; `divider` between rows. Lead rows in 600 weight; breakdown rows indented 18px with a dotted `divider`; a secondary row («Senger totalt») in `ink-muted`; an optional italic `ink-muted` note under the rows («Én person kan ha flere allergier.»). Contents per panel: EXPERIENCE › Component Patterns. |
| **Admin summary row** | Inside a summary panel: label and count; the Svar rows show two counts («58 personer · 25 husstander»), the hike row two linked figures («5 kommer, 2 kanskje»), "kanskje" never added to "kommer". |
| **Overview table** | A4: one admin panel listing the households, `divider` between rows. Each row: the household name as a 600-weight link (≥ 44px), the status tag on its own line, then one `admin-body` line (who comes, total, payment). On PC the rows may become a table (`admin-body`, 600-weight header row). Unanswered households sort first and carry the "Ikke svart" tag. Rendered in [mockups/admin-guests-1.html](mockups/admin-guests-1.html). *(2026-11-27, Story 3.4: built as `.guest-list`; the household name is not a link yet and the tag sits beside it, since the page is A6-less until Story 6.3; the rows wrap at any width.)* *(2026-11-29, Story 8.5: Gjester and Betalinger use semantic tables and a maximum content width of 72rem at 60em and above. This gives the columns enough room to read side by side. Below that breakpoint the existing stacked rows apply.)* |
| **Undo (in place)** | After a tier-1 action the row is replaced in place by "Merket som håndtert." and an "Angre" link-button. No fixed bar, no toast (kept after the key-screen render). |
| **Status tag** [`status-tag`] | Outlined label in the state colour, icon as in Notice. *(2026-11-27, Story 3.4: built as `.status-tag` for «Ikke svart» on Gjester: outlined, 1px border in the text colour, the warning icon and the word, `inline-flex`, and `CanvasText` in forced-colours mode.)* Mapping **[forslag]**: "Betalt" → success · "Ikke betalt", "Delbetalt, 300 kr mangler", "Skal ha tilbake 200 kr", "Ikke svart" → warning · "Stemmer ikke" → error · "Ingenting å betale", "Endret" → ink (info). |
| **Dialog** [`dialog`] | Consequence sentence, then actions; on narrow screens buttons stack full-width, safe action first. |
| **Info pop-up** [`info-dialog`] | *(Added 2026-12-09, round five 2a; Rikke: «pop up vindu som kan krysses ut igjen».)* A guest dialog (paper sheet over the 60 % scrim) that shows a page's text without leaving the form: «Programmet» on step 2, «Praktisk informasjon» (the «Hardingasete og hyttene» part) on step 3, «Personvern» on step 5. The heading and «Lukk», an × at least 44 × 44 in `ink` (a `ButtonText` border under forced colours), stay at the top; the body below scrolls on its own. The title (`h2`, 2rem) is larger than the parts' headings. Inside, the page's own parts follow without sheets of their own, their headings one level down (`h3` in the card size with its italic heading and ink hairline, `h4` such as «Godt å vite» in the body size), 20px apart; outside links in them open in a new tab; the «komme tidligere» sheet is its `<details>` with a hairline under it. No actions besides «Lukk», so no stacked buttons. «Lukk» floats right of the heading, so a heading word with no room beside it goes below it; below 16.25em (200 % zoom) the pop-up takes the narrow 8px gutter and padding and its title the body size, the parts' headings the small size. |

## Do's and Don'ts

| Do | Don't |
|---|---|
| Cream paper sheets on the green page: textured, soft hand-made edge in the sheet's own colour, soft shadow | Folds, backing or offset sheets, a light or chalk-white rim, jagged torn edges |
| Primary buttons on paper sheets and admin panels; the nav "Svar" and the front page's bottom-sheet button are the walnut plaque | A dark green button on the green page |
| The nav bar is the only thing that sticks | Other sticky or fixed bars, on guest or admin pages |
| Imperial Script for the names only: 48px in the hero (stacking when needed), 40px as the signature on *Vår historie*, and «Du er invitert!» over the envelope (since 2026-12-11) | Script for headings, labels, buttons or admin; shrinking the names to fit |
| Small capitals for the date and place in the hero and the jump links on info pages | All-caps; small-caps headings |
| EB Garamond 20px for guest body text, hints in `ink` | Guest text under 18px; hints in `ink-muted` |
| Warm olive greens (hue ~85–100°) | Bluish sage greens (round 1), neon or saturated greens |
| Cream `#F5EEDF` text of 19px or more on the textured green; the 18px nav words only on the flat nav bar | Cream text under 19px on the textured green |
| State colour plus icon shape plus words | Red/green/brown alone to mean anything (WCAG 1.4.1) |
| One illustration (egne-bilder 18, whole) in the hero, the gypsophila branches in its corners and the small gypsophila in the RSVP sheet, the flower line around «Alt om helgen», oak frames around its pictures, lace frames around the info-page photos, the walnut-plaque buttons and the carved footer sign, line icons in the programme timeline — all from Rikke's images | Icons outside the programme timeline, sprigs, leaves, ornaments sprinkled through the page; flowers, seals, lace or icons drawn in code (Claude's SVG trial icons were set aside: Rikke made her own, memlog 2026-11-15); a frame around the sheets |
| Square pictures in the oak frame beside their text on the front page, or in the lace frame at the top of their info sheet | Oval pictures, soft fades into the green, stamp or double-line frames, pictures on a sheet of their own |
| Venue photos as information: in the topic frames and on info pages, shown as taken, without a colour filter (Rikke, 2026-11-15, [.working/photo-style-1.html](.working/photo-style-1.html)) | Venue photos as style or background texture |
| Same tokens in admin, denser, no decoration, 44px targets | Seal, illustration or script on admin working screens |
| A plain paper sheet in the envelope reveal | A heart-shaped or lace letter |
| Restraint | Gold, metallic, diamonds, glitter, bling, neon, blinking, draping, clutter, luxury-brand feel, Italian or olive-plant motifs |
