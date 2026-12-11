"""Prepare Rikke's images for the site (Story 1.4b, UX-DR4, NFR-7).

Reads the approved sources in `.docs/planning-artifacts/` and writes every image
the guest pages use to `static/img/`. Nothing is drawn here: the gypsophila, the
corner flowers, the flower line, the oak and lace frames, the seal and the
programme icons are Rikke's cutouts from the UX work (DESIGN.md > Shapes), the
walnut plaque and the carved sign are her own images, and the illustration and
photos are her own files and the venue's photos (permission: EXPERIENCE.md >
Inspiration & Anti-patterns). The wood is cut and recoloured here, never painted.

The look from round two (spec-runde-to-nytt-utseende.md, 2026-12-08) replaced
the seal on the hero, the lily garlands and the lace frame with the corner
flowers (egne bilder 19), the flower line (20), the oak frame (21) and the
plank behind the nav «Svar» (22, gone again in round three), and watercolour
04 with 18 in the hero.

Round three (spec-runde-tre-justeringer.md, 2026-12-08) brought the lace frame
(11) back on the info pages, put the walnut plaque (23) behind the nav «Svar»
and the front page's primary button in place of the plank, and made the
footer band a carved sign (24). Both wood sources are recoloured here to the
oak frame's colour and tone, and their lightest grain is capped so cream text
keeps 4.5:1 on every pixel.

Round four (spec-runde-fire-justeringer.md, 2026-12-08) gave the nav «Svar» a
taller plaque, so its leaves come out smaller at the same height; took the
moulding off the sign's corners, so the sign's own edge is the only edge, and
darkened the sign a little; and made the flower line from Rikke's transparent
flower line (25) instead of the cutout of 20, whose white flowers on white came
out hollow.

Round five (spec-runde-fem-innhold.md, 2026-12-09) made the flower line from
Rikke's all-white flower line (26) instead of 25. It is white as she drew it,
so the cream recolouring of 25's straight line went.

It also writes the link-preview image `forhandsvisning.jpg` (Story 1.4c, FR-4,
AD-15): a centre crop of watercolour 04 at 1000 x 525 (1.91:1, at least
600 x 315 so Messenger shows the large card). Every guest link shows this one
image, so it names nobody and carries no seal, initials, date or place. No page
loads it; only apps that build a link preview fetch it. Part C of the envelope
spec replaces it.

Part B of the envelope spec (spec-konvolutt-apning.md, 2026-12-11) brought the
bronze seal (egne bilder 17): it is cut out of its black background here, the
same way as `.working/cutout-segl-2.py` cut Rikke's trials, and becomes the
seal on the envelope flap, the tab icon and the home-screen icon in place of
the green seal from 06. It also writes the cover's background from watercolour
15, which the page fetches only when the envelope is shown, on a first visit.

Rules (spec 1.4b, NFR-7: front page usable in under 3 seconds on 4G):
- every file is at most twice its largest display width, and never upscaled;
- photos and the illustration become progressive, optimised JPEG without
  metadata; cutouts and icons become palette PNG (256 colours, alpha kept);
- no WebP or AVIF, so old iPads show every image.

Run from the repository root; the output is the same every time, so a second
run leaves `git status` clean:

    uvx --with pillow==13.0.0 python -I tools/prepare_images.py

Pillow is only needed for this script, never by the app, so it is not a
project dependency. `static/img/README.md` lists each file with its source.
"""

from functools import cache
from math import hypot
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parent.parent
PLANNING = ROOT / ".docs" / "planning-artifacts"
MOCKUPS = PLANNING / "ux-designs" / "ux-aill-handle-it-2026-11-10" / "mockups"
OWN_IMAGES = PLANNING / "ux" / "egne-bilder"
VENUE = PLANNING / "ux" / "stedet"
OUT = ROOT / "static" / "img"

PAGE_GREEN = (0x5D, 0x6A, 0x54)  # DESIGN.md colors.page-green, behind the apple-touch icon
JPEG_QUALITY = 76
FAVICON_SIZE = 32
TOUCH_ICON_SIZE = 180
TOUCH_ICON_SEAL = 148  # the seal's box inside the touch icon, so iOS's rounded corners miss it

# The bronze seal (egne bilder 17, part B): a matte bronze seal on black. The
# body is every pixel not joined to the black corner (any channel above
# SEAL_BLACK counts as seal), shrunk 2px at the edge by a SEAL_SHRINK x SEAL_SHRINK
# minimum filter and feathered with a SEAL_FEATHER blur, then cut to its box
# plus SEAL_PAD (cutout-segl-2.py). On the envelope it is 19 % of an envelope
# at most 380px wide, about 72px, so 148px.
# The green seal from 06 had to be twice as bright to show in a tab; the bronze
# one is light enough as it is.
SEAL = ("segl.png", OWN_IMAGES / "17-Stamp.jpg", 148)
SEAL_BLACK = 20
SEAL_SHRINK = 5
SEAL_FEATHER = 1.3
SEAL_PAD = 4
# The cover behind the envelope (egne bilder 15, decision 1): laid with
# `background-size: cover` on a phone screen under a dark scrim, about 560 CSS
# px wide on a 390 x 844 phone. The watercolour's fine detail is costly as JPEG:
# at the usual quality 76 even 540px passes 100 KB, so the cover is saved at 540px
# and quality 60, where the scrim hides the loss (80 KB).
COVER = ("konvolutt-bakgrunn.jpg", OWN_IMAGES / "15-Bakgrunn.jpg", 540)
COVER_QUALITY = 60

# (target, source, file width): file width is twice the display width (DESIGN.md
# components), or the source width when the source is smaller.
CUTOUTS = [
    ("brudeslor.png", MOCKUPS / "brudeslor.png", 448),  # gypsophila, 180px in the RSVP sheet
    # Corner flowers (egne bilder 19): 46 % / 57 % of the hero sheet, about 255px
    # at most, so the 448px files are about 1.75 times the shown width.
    ("hjorne-oppe.png", MOCKUPS / "hjorne-oppe.png", 448),
    ("hjorne-nede.png", MOCKUPS / "hjorne-nede.png", 448),
    ("ramme-eik.png", MOCKUPS / "ramme-eik.png", 440),  # oak frame (21), 136px on the front page
    ("blonde.png", MOCKUPS / "blonde.png", 320),  # lace frame (11), 220px on the info pages
]

# Wood (round three). The oak frame sets the colour: each wood source is moved,
# channel by channel, to the mean and spread of the frame's opaque pixels
# (DESIGN.md > Colors, «no gold»). Then every pixel lighter than this relative
# luminance is scaled down to it, so cream text keeps 4.5:1 on all of the wood
# (DESIGN.md > Contrast pairs); the rest of the grain is untouched.
WOOD_REFERENCE = MOCKUPS / "ramme-eik.png"
WOOD_MAX_LUMINANCE = 0.13
CREAM = (0xF5, 0xEE, 0xDF)  # DESIGN.md colors.cream-on-green, the text on the wood
# The walnut plaque (egne bilder 23), laid as a border-image behind the nav
# «Svar» and the front page's primary button: only its two leaf ends are
# sliced (44px of the 480px file each, in site.css), so they keep their shape
# while the middle stretches. The button is at most about 400px wide.
BUTTON = ("treknapp.png", OWN_IMAGES / "23-WoodButton.png", 480)
# The nav «Svar» (round four): the same plaque with its middle band of rows
# (37-45 of the 82) stretched by 14 rows, 480 x 96. At the same button height
# the leaf ends, drawn 15px wide, come out smaller (Rikke: «ble bra!»).
NAV_BUTTON = ("treknapp-nav.png", (37, 46), 14)
# The carved sign (egne bilder 24) behind the footer band. Its board, without
# the transparent margin, is x 23-1749 and y 29-839 of the source.
SIGN_SOURCE = OWN_IMAGES / "24-WoodSign.png"
SIGN_BOARD = (23, 29, 1750, 840)
# The grain: the board without its moulded edge and carved leaves, laid once
# with `background-size: cover` on a sign at most 640px wide. JPEG, since a
# palette PNG of grain would pass 100 KB; JPEG rings up to about 0.04 above the
# cap at the grain's light lines, so the grain gets a lower cap of its own.
SIGN_GRAIN = ("treskilt.jpg", (270, 60), 1040)
GRAIN_MAX_LUMINANCE = 0.105
# The moulded edge, 28px deep in the source, as a border-image 7px wide: the
# four corners and the four edges, the edges shortened (they stretch anyway)
# around a transparent middle.
SIGN_EDGE = ("treskilt-kant.png", 28, 14, (200, 100))
# The four carved-leaf corners, 250px of the board at 128px, 36px on the page
# since round four (64px before), fading into the grain from 65 % of the way
# out from the corner. The outer 17px along the corner's two outer sides, where
# the board's moulding lies, fade out over 5px, so each corner carries only the
# carved leaves and the sign's own 7px edge is the only edge (round four).
SIGN_CORNER_SIZE = (250, 128)
SIGN_CORNER_FADE = 0.35
SIGN_CORNER_MOULDING = (17, 5)
# The sign's grain, edge and corners darkened alike, as if under a 13 % layer
# of this dark brown (round four, Rikke: «fargen er fin»). check_cream_contrast
# below is what guarantees cream keeps 4.5:1 on every saved file.
SIGN_SHADE = ((22, 13, 6), 0.13)
SIGN_CORNERS = {
    "treskilt-oppe-venstre.png": (0, 0),
    "treskilt-oppe-hoyre.png": (1, 0),
    "treskilt-nede-venstre.png": (0, 1),
    "treskilt-nede-hoyre.png": (1, 1),
}
# The flower line (egne bilder 26, Rikke's all-white transparent PNG, round
# five): the faint haze around it is dropped, then it is cut to its opaque box,
# 592 x 77 for 296px on the page. 26's haze reaches alpha 8 (about 3 %, unseen
# on the green), not 2 as in 25: with 2, specks of alpha 3 widened the box and
# its outer rows came out empty after scaling. Its colours are kept: it is
# white as drawn.
FLOWER_LINE = ("blomsterlinje.png", OWN_IMAGES / "26-FlowerLineWhite.png", 592)
FLOWER_LINE_HAZE = 8
ICON_NAMES = [
    "fjelltur",
    "hytte",
    "rebus",
    "middag",
    "stamp",
    "frokost",
    "yoga",
    "bil",
    "ringer",
    "lunsj",
    "fest",
    "avreise",
]
ICON_WIDTH = 112  # programme icons, 56px
PHOTOS = [
    ("illustrasjon.jpg", OWN_IMAGES / "18-Illustration.jpg", 524),  # hero watercolour, 262px
    ("oss-strand.jpg", MOCKUPS / "us1-utsnitt.jpg", 400),  # the couple, front-page topic row
    ("oss-utsikt.jpg", OWN_IMAGES / "13-Us2.jpg", 440),  # the couple, Vår historie, 220px
    ("sted-middag.jpg", VENUE / "01-Venue.jpg", 440),  # Programmet topic row and sheet
    ("sted-tunet.jpg", VENUE / "03-Venue.jpg", 440),  # Praktisk topic row, Hardingasete sheet
    ("sted-kirka.jpg", VENUE / "18-Kirka.jpg", 440),  # Vielsen sheet
    ("sted-omradet.jpg", VENUE / "12-Area.jpg", 440),  # Området rundt sheet
]
# Link preview (og:image, Story 1.4c, FR-4): watercolour 04, centre-cropped, until
# part C of the envelope spec gives the preview its own image.
PREVIEW = ("forhandsvisning.jpg", OWN_IMAGES / "04-Illustration.jpg", (1000, 525))


def scaled(image: Image.Image, width: int) -> Image.Image:
    """`image` at `width` pixels wide (LANCZOS), never wider than the source.

    Transparent images are scaled with premultiplied alpha, so the colour of
    fully transparent pixels never bleeds into the edges.
    """
    width = min(width, image.width)
    if width == image.width:
        return image
    height = round(image.height * width / image.width)
    if image.mode == "RGBA":
        premultiplied = image.convert("RGBa").resize((width, height), Image.Resampling.LANCZOS)
        return premultiplied.convert("RGBA")
    return image.resize((width, height), Image.Resampling.LANCZOS)


def save_png(image: Image.Image, name: str) -> None:
    """A 256-colour palette PNG that keeps the alpha channel."""
    palette = image.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    palette.save(OUT / name, optimize=True)


def save_jpeg(image: Image.Image, name: str, quality: int = JPEG_QUALITY) -> None:
    """A progressive, optimised JPEG with no EXIF or other metadata."""
    image.save(OUT / name, quality=quality, optimize=True, progressive=True)


def open_rgba(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def fit_square(image: Image.Image, size: int) -> Image.Image:
    """`image` scaled to fit inside a `size` x `size` square, keeping its shape,
    so a replacement seal of any shape can never overflow the icon."""
    premultiplied = ImageOps.contain(image.convert("RGBa"), (size, size), Image.Resampling.LANCZOS)
    return premultiplied.convert("RGBA")


def centred(image: Image.Image, size: int, background: tuple[int, ...]) -> Image.Image:
    """`image` centred on a square canvas of `size` pixels."""
    canvas = Image.new("RGBA", (size, size), background)
    canvas.alpha_composite(image, ((size - image.width) // 2, (size - image.height) // 2))
    return canvas


@cache
def _linear(channel: int) -> float:
    """An sRGB channel (0-255) as linear light (WCAG 2.x relative luminance)."""
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def _srgb(linear: float) -> int:
    """Linear light back to an sRGB channel (0-255)."""
    value = linear * 12.92 if linear <= 0.0031308 else 1.055 * linear ** (1 / 2.4) - 0.055
    return round(min(max(value, 0.0), 1.0) * 255)


def darken_highlights(image: Image.Image, max_luminance: float) -> Image.Image:
    """`image` with every pixel lighter than `max_luminance` scaled down to it, in
    linear light so its hue stays; darker pixels and the alpha channel are kept."""
    pixels = []
    for red, green, blue, alpha in image.get_flattened_data():
        luminance = 0.2126 * _linear(red) + 0.7152 * _linear(green) + 0.0722 * _linear(blue)
        if luminance > max_luminance:
            scale = max_luminance / luminance
            red, green, blue = (_srgb(_linear(c) * scale) for c in (red, green, blue))
        pixels.append((red, green, blue, alpha))
    darkened = Image.new("RGBA", image.size)
    darkened.putdata(pixels)
    return darkened


def luminance(red: int, green: int, blue: int) -> float:
    """WCAG 2.x relative luminance of an sRGB colour."""
    return 0.2126 * _linear(red) + 0.7152 * _linear(green) + 0.0722 * _linear(blue)


def capped(image: Image.Image, max_luminance: float = WOOD_MAX_LUMINANCE) -> Image.Image:
    """Wood with its lightest grain capped at `max_luminance`, in the mode it came in."""
    return darken_highlights(image.convert("RGBA"), max_luminance).convert(image.mode)


def opaque(image: Image.Image, threshold: int = 250) -> Image.Image:
    """A mask of the pixels of `image` whose alpha is above `threshold`."""
    return image.getchannel("A").point(lambda alpha: 255 if alpha > threshold else 0)


def channel_stats(image: Image.Image, mask: Image.Image | None = None) -> list[tuple[float, float]]:
    """The mean and standard deviation of each RGB channel (under `mask`, if given)."""
    stat = ImageStat.Stat(image.convert("RGB"), mask)
    return list(zip(stat.mean, stat.stddev, strict=True))


def recoloured(
    image: Image.Image, source: list[tuple[float, float]], target: list[tuple[float, float]]
) -> Image.Image:
    """`image` with each RGB channel moved from the `source` mean and spread to the
    `target` ones (a per-channel colour transfer); the alpha channel is kept."""
    bands = list(image.split())
    for index, ((mean, spread), (new_mean, new_spread)) in enumerate(
        zip(source, target, strict=True)
    ):
        scale = new_spread / spread
        bands[index] = bands[index].point(
            lambda value, m=mean, s=scale, n=new_mean: round(min(max((value - m) * s + n, 0), 255))
        )
    return Image.merge(image.mode, bands)


def shaded(image: Image.Image) -> Image.Image:
    """`image` under SIGN_SHADE's thin dark layer; the alpha channel is kept."""
    (red, green, blue), share = SIGN_SHADE
    bands = list(image.split())
    for index, colour in enumerate((red, green, blue)):
        bands[index] = bands[index].point(
            lambda value, c=colour: round(value * (1 - share) + c * share)
        )
    return Image.merge(image.mode, bands)


def taller(image: Image.Image, rows: tuple[int, int], extra: int) -> Image.Image:
    """`image` with the band of `rows` (start, end) stretched by `extra` rows; the
    rows above and below it are kept as they are."""
    start, end = rows
    width, height = image.size
    band = image.crop((0, start, width, end)).convert("RGBa")
    band = band.resize((width, end - start + extra), Image.Resampling.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (width, height + extra))
    out.paste(image.crop((0, 0, width, start)), (0, 0))
    out.paste(band, (0, start))
    out.paste(image.crop((0, end, width, height)), (0, end + extra))
    return out


def sign_edge(wood: Image.Image) -> Image.Image:
    """The sign's moulded edge for `border-image`: the four corners and the four
    edges of `wood`, SIGN_EDGE's depth deep, around a transparent middle."""
    _name, depth, out, (length_x, length_y) = SIGN_EDGE
    width, height = wood.size
    edge = Image.new("RGBA", (2 * out + length_x, 2 * out + length_y), (0, 0, 0, 0))
    pieces = [
        ((0, 0, depth, depth), (out, out), (0, 0)),
        ((width - depth, 0, width, depth), (out, out), (out + length_x, 0)),
        ((0, height - depth, depth, height), (out, out), (0, out + length_y)),
        (
            (width - depth, height - depth, width, height),
            (out, out),
            (out + length_x, out + length_y),
        ),
        ((depth, 0, width - depth, depth), (length_x, out), (out, 0)),
        ((depth, height - depth, width - depth, height), (length_x, out), (out, out + length_y)),
        ((0, depth, depth, height - depth), (out, length_y), (0, out)),
        ((width - depth, depth, width, height - depth), (out, length_y), (out + length_x, out)),
    ]
    for box, size, position in pieces:
        piece = wood.crop(box).resize(size, Image.Resampling.LANCZOS)
        edge.paste(piece.convert("RGBA"), position)
    return shaded(capped(edge))


def sign_corner(wood: Image.Image, right: int, bottom: int) -> Image.Image:
    """One carved-leaf corner of `wood`, solid at the corner and fading out
    towards the grain (SIGN_CORNER_FADE), with no moulding along its two outer
    sides (SIGN_CORNER_MOULDING)."""
    size, out = SIGN_CORNER_SIZE
    moulding, ramp = SIGN_CORNER_MOULDING
    left = wood.width - size if right else 0
    top = wood.height - size if bottom else 0
    corner = wood.crop((left, top, left + size, top + size))
    corner = shaded(capped(corner.resize((out, out), Image.Resampling.LANCZOS).convert("RGBA")))
    corner_x, corner_y = (out - 1) * right, (out - 1) * bottom

    def opacity(x: int, y: int) -> float:
        fade = (1 - hypot(x - corner_x, y - corner_y) / out) / SIGN_CORNER_FADE
        inside = (min(abs(x - corner_x), abs(y - corner_y)) - moulding) / ramp
        return min(max(fade, 0), 1) * min(max(inside, 0), 1)

    alpha = Image.new("L", (out, out))
    alpha.putdata([round(opacity(x, y) * 255) for y in range(out) for x in range(out)])
    corner.putalpha(alpha)
    return corner


def check_cream_contrast(name: str) -> None:
    """Stop if a saved wood file has a pixel cream would not reach 4.5:1 on (a JPEG
    may ring above the cap, and a palette may shift a colour)."""
    limit = (luminance(*CREAM) + 0.05) / 4.5 - 0.05
    with Image.open(OUT / name) as saved:
        pixels = saved.convert("RGBA").get_flattened_data()
        lightest = max(luminance(*pixel[:3]) for pixel in pixels if pixel[3])
    if lightest > limit:
        raise SystemExit(f"{name}: lightest pixel {lightest:.4f}, cream needs at most {limit:.4f}")


def prepare_wood() -> None:
    """The walnut button plaque and the footer sign, in the oak frame's colour."""
    frame = open_rgba(WOOD_REFERENCE)
    oak = channel_stats(frame, opaque(frame))

    name, source, width = BUTTON
    plaque = open_rgba(source)
    plaque = plaque.crop(opaque(plaque, 128).getbbox())
    stats = channel_stats(plaque, opaque(plaque))
    plaque = capped(recoloured(scaled(plaque, width), stats, oak))
    save_png(plaque, name)
    nav_name, rows, extra = NAV_BUTTON
    save_png(capped(taller(plaque, rows, extra)), nav_name)

    board = Image.open(SIGN_SOURCE).convert("RGB").crop(SIGN_BOARD)
    wood = recoloured(board, channel_stats(board), oak)

    name, (margin_x, margin_y), width = SIGN_GRAIN
    grain = wood.crop((margin_x, margin_y, wood.width - margin_x, wood.height - margin_y))
    save_jpeg(shaded(capped(scaled(grain, width), GRAIN_MAX_LUMINANCE)), name)
    save_png(sign_edge(wood), SIGN_EDGE[0])
    for name, (right, bottom) in SIGN_CORNERS.items():
        save_png(sign_corner(wood, right, bottom), name)
    for name in (BUTTON[0], NAV_BUTTON[0], SIGN_GRAIN[0], SIGN_EDGE[0], *SIGN_CORNERS):
        check_cream_contrast(name)


def cut_out_seal(path: Path) -> Image.Image:
    """The seal in `path` cut out of its black background, with a feathered edge
    (SEAL_BLACK, SEAL_SHRINK, SEAL_FEATHER, SEAL_PAD)."""
    picture = Image.open(path).convert("RGB")
    red, green, blue = picture.split()
    lightest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    body = lightest.point(lambda value: 255 if value > SEAL_BLACK else 0)
    ImageDraw.floodfill(body, (0, 0), 128)
    mask = body.point(lambda value: 0 if value == 128 else 255)
    mask = mask.filter(ImageFilter.MinFilter(SEAL_SHRINK))
    mask = mask.filter(ImageFilter.GaussianBlur(SEAL_FEATHER))
    box = mask.point(lambda value: 255 if value > 5 else 0).getbbox()
    if box is None:
        raise SystemExit(f"{path.name}: no seal found on the black background")
    left, top, right, bottom = box
    box = (
        max(0, left - SEAL_PAD),
        max(0, top - SEAL_PAD),
        min(picture.width, right + SEAL_PAD),
        min(picture.height, bottom + SEAL_PAD),
    )
    seal = picture.convert("RGBA")
    seal.putalpha(mask)
    return seal.crop(box)


def prepare_flower_line() -> None:
    """The flower line from Rikke's transparent PNG, without its faint haze."""
    name, source, width = FLOWER_LINE
    line = open_rgba(source)
    line.putalpha(line.getchannel("A").point(lambda a: 0 if a <= FLOWER_LINE_HAZE else a))
    box = line.getchannel("A").getbbox()
    if box is None:
        raise SystemExit(f"{source.name}: nothing drawn above alpha {FLOWER_LINE_HAZE}")
    save_png(scaled(line.crop(box), width), name)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ikoner").mkdir(exist_ok=True)

    for name, source, width in CUTOUTS:
        save_png(scaled(open_rgba(source), width), name)

    prepare_wood()
    prepare_flower_line()

    for number, icon in enumerate(ICON_NAMES, start=1):
        name = f"ikon-{number:02d}-{icon}.png"
        save_png(scaled(open_rgba(MOCKUPS / "ikoner" / name), ICON_WIDTH), f"ikoner/{name}")

    # The bronze seal (DESIGN.md > Wax seal) on the envelope flap, and the tab
    # and home-screen icons from it: the favicon transparent at 32px, the
    # apple-touch icon on page-green, since iOS paints transparency black.
    name, source, width = SEAL
    seal = cut_out_seal(source)
    save_png(scaled(seal, width), name)
    favicon = centred(fit_square(seal, FAVICON_SIZE), FAVICON_SIZE, (0, 0, 0, 0))
    save_png(favicon, "favicon-32.png")
    touch = centred(fit_square(seal, TOUCH_ICON_SEAL), TOUCH_ICON_SIZE, (*PAGE_GREEN, 255))
    save_png(touch.convert("RGB"), "apple-touch-icon.png")  # opaque: no alpha in the palette

    for name, source, width in PHOTOS:
        photo = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
        save_jpeg(scaled(photo, width), name)

    name, source, width = COVER
    cover = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    save_jpeg(scaled(cover, width), name, COVER_QUALITY)

    name, source, size = PREVIEW
    illustration = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    if illustration.width < size[0] or illustration.height < size[1]:
        # ImageOps.fit would quietly upscale a smaller replacement (never upscale).
        raise SystemExit(f"{source.name} is {illustration.size}; the preview needs {size}")
    save_jpeg(ImageOps.fit(illustration, size, Image.Resampling.LANCZOS), name)


if __name__ == "__main__":
    main()
