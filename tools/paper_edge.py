"""Draw the paper sheet's torn edge and shadow as two pictures (AD-22).

The edge is the SVG filter edge-b3 in
wedding/templates/wedding/components/paper-filters.html. A browser running it
on every sheet was too slow on iPhones (Rikke, 2026-12-13: «vår historie er
fortsatt veldig treg»), so this script runs the same filter once, in a browser,
on a plain white sheet, and saves what it gives:

- static/img/papirkant.png: the torn outline, a mask (only its alpha counts),
  for `mask-border` on `.paper-sheet::before`;
- static/img/papirskygge.png: the shadow, for `border-image` on
  `.paper-sheet::after`.

Both are nine-slice pictures: four corners, and between them a stretch of edge
that the browser repeats along a sheet of any length, scaled a little so a
whole number of repeats fits (`round`). The stretch is ACROSS CSS px long on
the top and bottom, about one sheet's width, and DOWN px on the sides, short
enough that the side of a 64 px sheet is not squeezed into a comb. For the
repeats to meet without a step, the filter's two noises are made periodic with
exactly those lengths (`stitchTiles` and `feTile`). That is the only change to
the filter: frequencies, octaves, seeds, the blur, the threshold and the shadow
are its own.

Run from the repo root (it needs Playwright's Chromium or Microsoft Edge):

    uvx --with playwright==1.66.0 --with pillow==13.0.0 python -I tools/paper_edge.py
"""

import io
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FILTERS = ROOT / "wedding" / "templates" / "wedding" / "components" / "paper-filters.html"
IMG = ROOT / "static" / "img"

ACROSS = 360  # CSS px of top and bottom edge between corners; sheets are 343-448 px wide
DOWN = 72  # CSS px of side edge between corners; sheets are 64-2965 px tall
INSIDE = 16  # CSS px of a corner inside the sheet, past where the wave reaches
MASK_OUT = 8  # CSS px of the outline outside the sheet (inset: -8px)
SHADOW_OUT = 20  # CSS px of the shadow outside the sheet (border-image-outset)
MASK_SCALE = 3  # picture px per CSS px: the fine fibre of the outline stays sharp
SHADOW_SCALE = 2  # the shadow is a soft blur

WIDTH = ACROSS + 2 * INSIDE  # the white sheet the filter runs on
HEIGHT = DOWN + 2 * INSIDE
MARGIN = 40  # CSS px around the square, more than the filter reaches


def periodic_filter(part: str) -> str:
    """edge-b3 with only `part` ("sheet" or "shadow") left in its feMerge, and
    both noises repeating every ACROSS by DOWN px from the sheet's first inside
    corner."""
    source = FILTERS.read_text(encoding="utf-8")
    svg = re.search(r"<filter .*?</filter>", source, re.S)
    if not svg:
        sys.exit(f"no <filter> in {FILTERS}")
    text = svg.group(0)
    text = re.sub(
        r'id="edge-b3"[^>]*>',
        f'id="{part}" filterUnits="userSpaceOnUse" '
        f'x="-{MARGIN}" y="-{MARGIN}" width="{WIDTH + 2 * MARGIN}" '
        f'height="{HEIGHT + 2 * MARGIN}" color-interpolation-filters="sRGB">',
        text,
    )
    noises = re.findall(r"<feTurbulence [^>]*/>", text)
    if len(noises) != 2:
        sys.exit("edge-b3 should have two feTurbulence noises")
    for noise in noises:
        name = re.search(r'result="([^"]+)"', noise).group(1)
        tile = noise.replace(f'result="{name}"', f'result="{name}-tile"').replace(
            "<feTurbulence ",
            f'<feTurbulence x="{INSIDE}" y="{INSIDE}" '
            f'width="{ACROSS}" height="{DOWN}" stitchTiles="stitch" ',
        )
        text = text.replace(noise, f'{tile}<feTile in="{name}-tile" result="{name}" />')
    merge = re.search(r"<feMerge>.*?</feMerge>", text, re.S)
    if not merge or f'in="{part}"' not in merge.group(0):
        sys.exit(f"edge-b3 should merge a result called {part!r}")
    return text.replace(merge.group(0), f'<feMerge><feMergeNode in="{part}" /></feMerge>')


def render(part: str, scale: int) -> Image.Image:
    """The filter's `part` on a white WIDTH by HEIGHT px sheet, with MARGIN px
    around it."""
    page = f"""<!DOCTYPE html><html><body style="margin:0">
<svg width="0" height="0" style="position:absolute">{periodic_filter(part)}</svg>
<div style="position:absolute;left:{MARGIN}px;top:{MARGIN}px;width:{WIDTH}px;
height:{HEIGHT}px;background:#fff;filter:url(#{part})"></div></body></html>"""
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(channel="msedge")
        except Exception:
            browser = playwright.chromium.launch()
        tab = browser.new_page(
            viewport={"width": WIDTH + 2 * MARGIN, "height": HEIGHT + 2 * MARGIN},
            device_scale_factor=scale,
        )
        tab.set_content(page)
        tab.wait_for_timeout(300)
        picture = Image.open(io.BytesIO(tab.screenshot(omit_background=True)))
        browser.close()
    return picture.convert("RGBA")


def crop(picture: Image.Image, out: int, scale: int) -> Image.Image:
    """The sheet and `out` CSS px around it."""
    start = (MARGIN - out) * scale
    return picture.crop(
        (start, start, (MARGIN + WIDTH + out) * scale, (MARGIN + HEIGHT + out) * scale)
    )


def seam(picture: Image.Image, slice_px: int) -> int:
    """The largest alpha step where one repeat of the edge meets the next: the
    last column of the stretch against the one before its first, along the top
    and bottom, and the same for rows along the sides."""
    alpha = picture.getchannel("A").load()
    width, height = picture.size
    worst = 0
    for y in [*range(slice_px), *range(height - slice_px, height)]:
        worst = max(worst, abs(alpha[width - slice_px - 1, y] - alpha[slice_px - 1, y]))
    for x in [*range(slice_px), *range(width - slice_px, width)]:
        worst = max(worst, abs(alpha[x, height - slice_px - 1] - alpha[x, slice_px - 1]))
    return worst


def touches_border(picture: Image.Image) -> bool:
    """Whether any pixel on the picture's outermost rows and columns shows."""
    alpha = picture.getchannel("A")
    right, bottom = picture.width - 1, picture.height - 1
    return any(
        alpha.crop(box).getextrema()[1]
        for box in (
            (0, 0, right + 1, 1),
            (0, bottom, right + 1, bottom + 1),
            (0, 0, 1, bottom + 1),
            (right, 0, right + 1, bottom + 1),
        )
    )


def main() -> None:
    mask = crop(render("sheet", MASK_SCALE), MASK_OUT, MASK_SCALE)
    # Only the alpha counts in a mask, so the colour is plain black.
    outline = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    outline.putalpha(mask.getchannel("A"))
    shadow = crop(render("shadow", SHADOW_SCALE), SHADOW_OUT, SHADOW_SCALE)
    # Only the frame is used (border-image has no `fill`): the middle is
    # emptied, which keeps the file small.
    inner = (SHADOW_OUT + INSIDE) * SHADOW_SCALE
    shadow.paste((0, 0, 0, 0), (inner, inner, shadow.width - inner, shadow.height - inner))

    for name, picture, slice_px in (
        ("papirkant.png", outline, (MASK_OUT + INSIDE) * MASK_SCALE),
        ("papirskygge.png", shadow, (SHADOW_OUT + INSIDE) * SHADOW_SCALE),
    ):
        step = seam(picture, slice_px)
        print(f"{name}: {picture.size}, slice {slice_px}, step at a repeat {step}/255")
        if step > 24:
            sys.exit(f"{name} does not repeat smoothly")
        if touches_border(picture):
            sys.exit(f"{name} reaches the picture's edge: the filter is cut off")
        # 256 colours with transparency, like the other cutouts.
        picture.quantize(256, method=Image.Quantize.FASTOCTREE).save(IMG / name, optimize=True)
        print(name, (IMG / name).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
