"""Rikke's images in static/img/ (Story 1.4b, UX-DR4, NFR-7, NFR-5).

`tools/prepare_images.py` writes the files; these tests check what it wrote
without Pillow (not a project dependency): the format from the first bytes,
the width from the file header, no metadata in the JPEGs, transparency kept in
the cutouts, the size budget, the README listing every file, `alt` on every
`<img>` in every template, and the favicon links in base.html.
"""

import re
import struct
import zlib
from pathlib import Path

import pytest
from django.template.loader import render_to_string

from tests.helpers import FRONT_PAGE, FRONT_PAGE_CSS

BASE_DIR = Path(__file__).resolve().parent.parent
IMG_DIR = BASE_DIR / "static" / "img"
README = IMG_DIR / "README.md"
TEMPLATE_DIRS = (BASE_DIR / "wedding" / "templates", BASE_DIR / "guests" / "templates")

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
START_OF_FRAME = (0xC0, 0xC1, 0xC2)
PROGRESSIVE = 0xC2
SOS = 0xDA
APP1 = 0xE1

ICONS = [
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

# File name -> planned width in pixels (spec 1.4b, Code Map): twice the display
# width, or the source width when the source is smaller.
TARGETS = {
    # The bronze seal (egne bilder 17, spec-konvolutt-apning.md): the tab and
    # home-screen icons, and the seal on the envelope flap, about 72px.
    "favicon-32.png": 32,
    "apple-touch-icon.png": 180,
    "segl.png": 148,
    # The envelope cover's background (egne bilder 15), under a dark scrim.
    "konvolutt-bakgrunn.jpg": 540,
    "brudeslor.png": 448,
    # Corner branches, 46 % / 57 % of the hero sheet (about 255px at most), so
    # the 448px files are about 1.75 times the shown width.
    "hjorne-oppe.png": 448,
    "hjorne-nede.png": 448,
    "blomsterlinje.png": 592,  # flower line (egne bilder 26 since round five), 296px
    "ramme-eik.png": 440,  # oak frame, 136px on the front page
    "blonde.png": 320,  # lace frame, 220px on the info sheets (the source is 320)
    "treknapp.png": 480,  # the walnut plaque behind the bottom sheet's primary button
    "treknapp-nav.png": 480,  # the same plaque, taller, behind the nav «Svar» (round four)
    "treskilt.jpg": 1040,  # the footer sign's grain, at most 640px wide
    "treskilt-kant.png": 228,  # the sign's moulded edge, a 7px border-image
    # The sign's carved-leaf corners, 36px since round four; kept at 128px, the
    # size the fade and the moulding mask are drawn at.
    "treskilt-oppe-venstre.png": 128,
    "treskilt-oppe-hoyre.png": 128,
    "treskilt-nede-venstre.png": 128,
    "treskilt-nede-hoyre.png": 128,
    "illustrasjon.jpg": 524,
    "oss-strand.jpg": 400,
    "oss-utsikt.jpg": 440,
    "sted-middag.jpg": 440,
    "sted-tunet.jpg": 440,
    "sted-kirka.jpg": 440,
    "sted-omradet.jpg": 440,
    "forhandsvisning.jpg": 1000,  # link preview (Story 1.4c, FR-4), never loaded by a page
    # The paper sheet's torn outline and shadow, nine-slice pictures of the
    # edge-b3 filter (tools/paper_edge.py, AD-22): 3 and 2 px per CSS px.
    "papirkant.png": 1224,
    "papirskygge.png": 864,
} | {f"ikoner/ikon-{number:02d}-{name}.png": 112 for number, name in enumerate(ICONS, start=1)}

FILE_BUDGET = 100 * 1024
# Raised from 300 KB in round three so the footer sign stays sharp on a PC (Rikke,
# 2026-12-08); the sign sits at the bottom of the page, so NFR-7 still holds.
FRONT_PAGE_BUDGET = 450 * 1024


def _jpeg_segments(data: bytes) -> list[tuple[int, bytes]]:
    """Every JPEG marker segment up to and including SOS, as (marker, payload).

    Fails with an assertion, not a struct or index error, on a malformed file."""
    segments = []
    index = 2
    while index + 4 <= len(data):
        assert data[index] == 0xFF, f"no JPEG marker at byte {index}"
        marker = data[index + 1]
        length = struct.unpack(">H", data[index + 2 : index + 4])[0]
        assert length >= 2, f"bad segment length at byte {index}"
        assert index + 2 + length <= len(data), f"segment at byte {index} runs past the end"
        segments.append((marker, data[index + 4 : index + 2 + length]))
        if marker == SOS:
            return segments
        index += 2 + length
    raise AssertionError("no start-of-scan marker")


def _jpeg_frame_payload(data: bytes) -> tuple[int, bytes]:
    """The start-of-frame marker (0xC0, 0xC1 or 0xC2) and its payload."""
    for marker, payload in _jpeg_segments(data):
        if marker in START_OF_FRAME:
            assert len(payload) >= 5, "short frame header"
            return marker, payload
    raise AssertionError("no JPEG frame header")


def _jpeg_frame(data: bytes) -> tuple[int, int]:
    """The start-of-frame marker (0xC0, 0xC1 or 0xC2) and the image width."""
    marker, payload = _jpeg_frame_payload(data)
    return marker, struct.unpack(">H", payload[3:5])[0]


def _png_chunks(data: bytes) -> dict[bytes, bytes]:
    """Every PNG chunk by type (the last one wins; only single chunks are read)."""
    chunks = {}
    index = len(PNG_MAGIC)
    while index + 8 <= len(data):
        length = struct.unpack(">I", data[index : index + 4])[0]
        kind = data[index + 4 : index + 8]
        assert index + 12 + length <= len(data), f"chunk {kind!r} runs past the end"
        chunks[kind] = data[index + 8 : index + 8 + length]
        index += 12 + length
    return chunks


@pytest.mark.parametrize(("name", "width"), TARGETS.items())
def test_every_planned_image_exists_with_its_format_and_width(name, width):
    """UX-DR4, NFR-7: PNG for cutouts and icons, progressive JPEG for photos and the
    illustration (no WebP or AVIF, so old iPads show them), at the planned width."""
    data = (IMG_DIR / name).read_bytes()
    if name.endswith(".png"):
        assert data.startswith(PNG_MAGIC)
        assert data[25] == 3, "PNG should be palette-quantised (colour type 3)"
        assert struct.unpack(">I", data[16:20])[0] == width
    else:
        assert data.startswith(JPEG_MAGIC)
        assert _jpeg_frame(data) == (PROGRESSIVE, width)


def test_link_preview_image_is_1000_by_525():
    """FR-4, Story 1.4c: the og:image is 1.91:1 and at least 600 x 315, so Messenger
    shows the large card; `og:image:width` and `og:image:height` say the same."""
    _marker, payload = _jpeg_frame_payload((IMG_DIR / "forhandsvisning.jpg").read_bytes())
    assert struct.unpack(">H", payload[1:3])[0] == 525
    assert struct.unpack(">H", payload[3:5])[0] == 1000


@pytest.mark.parametrize("name", [name for name in TARGETS if name.endswith(".jpg")])
def test_jpegs_carry_no_metadata(name):
    """NFR-3: no APP1 segment (EXIF or XMP) in any JPEG, so photos of the couple and
    the venue carry no camera data, place or time."""
    markers = [marker for marker, _payload in _jpeg_segments((IMG_DIR / name).read_bytes())]
    assert APP1 not in markers


@pytest.mark.parametrize(
    "name", [name for name in TARGETS if name.endswith(".png") and name != "apple-touch-icon.png"]
)
def test_cutouts_keep_their_transparency(name):
    """UX-DR4: quantising kept the alpha channel: the palette PNG has a tRNS chunk."""
    assert b"tRNS" in _png_chunks((IMG_DIR / name).read_bytes())


def _luminance(rgb: tuple[float, ...]) -> float:
    """WCAG relative luminance of an sRGB colour given as 0-255 channels."""
    linear = [
        c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


# The wood the cream text stands on (round three). The grain, treskilt.jpg, is
# JPEG, which these tests cannot decode without Pillow; prepare_images.py
# decodes it after saving and stops if any pixel is too light for cream.
WOOD_PNGS = [name for name in FRONT_PAGE_CSS if name.startswith("tre") and name.endswith(".png")]


@pytest.mark.parametrize("name", WOOD_PNGS)
def test_cream_reads_on_every_colour_of_the_wood(name):
    """Round three, DESIGN.md > Contrast pairs: the nav «Svar», the primary button
    and the footer text are cream (#F5EEDF) on the wood, so every visible palette
    entry of each wood file, laid over the fallback wood (#57402F) as the
    stylesheet does, gives cream at least 4.5:1. Fails if prepare_images.py stops
    capping the wood's lightest grain."""
    chunks = _png_chunks((IMG_DIR / name).read_bytes())
    palette, alpha = chunks[b"PLTE"], chunks.get(b"tRNS", b"")
    cream, wood = _luminance((0xF5, 0xEE, 0xDF)), (0x57, 0x40, 0x2F)
    for entry in range(len(palette) // 3):
        a = alpha[entry] if entry < len(alpha) else 255
        if a == 0:
            continue
        rgb = palette[3 * entry : 3 * entry + 3]
        shown = tuple((c * a + w * (255 - a)) / 255 for c, w in zip(rgb, wood, strict=True))
        assert (cream + 0.05) / (_luminance(shown) + 0.05) >= 4.5, (entry, shown)


def _png_rgba_rows(name: str) -> list[list[tuple[int, int, int, int]]]:
    """Every pixel of an 8-bit palette PNG as (r, g, b, a), row by row: the IDAT
    data inflated and unfiltered (PNG filters 0-4), each index looked up in
    PLTE and tRNS."""
    data = (IMG_DIR / name).read_bytes()
    width, height = struct.unpack(">II", data[16:24])
    assert data[24] == 8, "8-bit"
    assert data[25] == 3, "palette"
    assert data[28] == 0, "not interlaced"
    idat, palette, alpha, index = b"", b"", b"", len(PNG_MAGIC)
    while index + 8 <= len(data):
        length = struct.unpack(">I", data[index : index + 4])[0]
        kind, payload = data[index + 4 : index + 8], data[index + 8 : index + 8 + length]
        idat += payload if kind == b"IDAT" else b""
        alpha = payload if kind == b"tRNS" else alpha
        palette = payload if kind == b"PLTE" else palette
        index += 12 + length
    raw, rows, previous = zlib.decompress(idat), [], [0] * width
    for y in range(height):
        kind, line = raw[y * (width + 1)], list(raw[y * (width + 1) + 1 : (y + 1) * (width + 1)])
        for x in range(width):
            left = line[x - 1] if x else 0
            up, up_left = previous[x], previous[x - 1] if x else 0
            if kind == 1:
                line[x] = (line[x] + left) & 0xFF
            elif kind == 2:
                line[x] = (line[x] + up) & 0xFF
            elif kind == 3:
                line[x] = (line[x] + (left + up) // 2) & 0xFF
            elif kind == 4:
                guess = left + up - up_left
                near = min((abs(guess - left), 0, left), (abs(guess - up), 1, up))
                near = min(near, (abs(guess - up_left), 2, up_left))
                line[x] = (line[x] + near[2]) & 0xFF
        rows.append(
            [(*palette[3 * i : 3 * i + 3], alpha[i] if i < len(alpha) else 255) for i in line]
        )
        previous = line
    return rows


def _png_alpha_rows(name: str) -> list[list[int]]:
    """The alpha of every pixel of an 8-bit palette PNG, row by row."""
    return [[pixel[3] for pixel in row] for row in _png_rgba_rows(name)]


SIGN_CORNERS = {
    "treskilt-oppe-venstre.png": (0, 0),
    "treskilt-oppe-hoyre.png": (1, 0),
    "treskilt-nede-venstre.png": (0, 1),
    "treskilt-nede-hoyre.png": (1, 1),
}


@pytest.mark.parametrize(("name", "corner"), SIGN_CORNERS.items())
def test_sign_corners_carry_no_moulding_of_their_own(name, corner):
    """Round four, DESIGN.md footer-band: each carved-leaf corner is transparent
    along its two outer sides, where the board's moulding lay (the outer 17px of
    the 128px file), so the sign's own 7px edge is the only edge; the leaves
    inside are still there."""
    rows = _png_alpha_rows(name)
    size = len(rows)
    right, bottom = corner
    outer_x = range(size - 17, size) if right else range(17)
    outer_y = range(size - 17, size) if bottom else range(17)
    assert all(rows[y][x] == 0 for y in range(size) for x in outer_x)
    assert all(rows[y][x] == 0 for y in outer_y for x in range(size))
    inner = rows[size - 30 if bottom else 29][size - 30 if right else 29]
    assert inner > 128, inner


def test_flower_line_is_cut_from_rikkes_transparent_line():
    """Round four and five, DESIGN.md flower-line: the flower line is made from
    egne bilder 26, cut to its opaque box (the first and last columns and rows hold
    something drawn) and 592px wide, twice the 296px it is shown at."""
    rows = _png_alpha_rows("blomsterlinje.png")
    assert len(rows[0]) == 592
    assert any(rows[0])
    assert any(rows[-1])
    assert any(row[0] for row in rows)
    assert any(row[-1] for row in rows)


def test_nav_plaque_is_taller_than_the_button_plaque():
    """Round four, DESIGN.md nav-svar: the nav «Svar» plaque is 96px tall (the
    button plaque's 82 with 14 middle rows added), so its leaf ends come out
    smaller at the same button height."""
    for name, height in (("treknapp.png", 82), ("treknapp-nav.png", 96)):
        assert struct.unpack(">I", (IMG_DIR / name).read_bytes()[20:24])[0] == height, name


def test_flower_line_is_white():
    """Round five, DESIGN.md flower-line: the flower line is white as Rikke drew
    it (egne bilder 26), flowers, stems and line, with no recolouring. The clearly
    drawn pixels are grey-white with no tint (the cream of round four had a
    spread of 27 between its channels), and nearly all of them are near-white;
    only the soft grey shading inside the flowers is darker."""
    rows = _png_rgba_rows("blomsterlinje.png")
    drawn = [pixel for row in rows for pixel in row if pixel[3] > 128]
    assert drawn
    assert all(max(pixel[:3]) - min(pixel[:3]) <= 12 for pixel in drawn)
    near_white = [pixel for pixel in drawn if min(pixel[:3]) >= 200]
    assert len(near_white) >= 0.9 * len(drawn), (len(near_white), len(drawn))
    assert sum(sum(pixel[:3]) / 3 for pixel in drawn) / len(drawn) >= 230


SHADED_SIGN_PNGS = ["treskilt-kant.png", *SIGN_CORNERS]


@pytest.mark.parametrize("name", SHADED_SIGN_PNGS)
def test_sign_edge_and_corners_are_darkened(name):
    """Round four, DESIGN.md > Contrast pairs: the sign's edge and corners are
    darkened as under a 13 % layer of rgb(22,13,6), so cream on every visible
    palette colour is at least 5.9:1 (5.94:1 measured; 5.07:1 in round three)."""
    chunks = _png_chunks((IMG_DIR / name).read_bytes())
    palette, alpha = chunks[b"PLTE"], chunks.get(b"tRNS", b"")
    cream = _luminance((0xF5, 0xEE, 0xDF))
    for entry in range(len(palette) // 3):
        if entry < len(alpha) and alpha[entry] == 0:
            continue
        rgb = tuple(palette[3 * entry : 3 * entry + 3])
        assert (cream + 0.05) / (_luminance(rgb) + 0.05) >= 5.9, (entry, rgb)


def test_apple_touch_icon_is_opaque():
    """UX-DR4: iOS paints transparency black, so the touch icon has none."""
    alpha = _png_chunks((IMG_DIR / "apple-touch-icon.png").read_bytes()).get(b"tRNS", b"")
    assert set(alpha) <= {255}


def test_static_img_holds_only_the_planned_files():
    """UX-DR4, spec 1.4b: nothing else in static/img/ (no WebP, no leftovers), and no
    images or Python files anywhere else in static/."""
    files = {path.relative_to(IMG_DIR).as_posix() for path in IMG_DIR.rglob("*") if path.is_file()}
    assert files == {*TARGETS, "README.md"}
    static = BASE_DIR / "static"
    strays = [
        path
        for path in static.rglob("*")
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".py"}
        and IMG_DIR not in path.parents
    ]
    assert strays == []


@pytest.mark.parametrize("name", TARGETS)
def test_every_image_is_within_the_file_budget(name):
    """NFR-7: every image file is at most 100 KB."""
    assert (IMG_DIR / name).stat().st_size <= FILE_BUDGET


def test_front_page_images_are_within_their_budget():
    """NFR-7: the front page's images, the stylesheet's wood included, are at most
    450 KB together (the fonts add about 280 KB more on 4G; round three raised it
    from 300 KB for the footer sign, which is loaded last, at the bottom).

    The envelope cover's background (picture 15) and the seal are not counted:
    the stylesheet fetches them only while the cover shows, on a first visit,
    and the cover needs nothing else, so a first visit can still be opened
    long before the page below it has loaded (spec-konvolutt-apning.md). Each
    is still within the 100 KB per file."""
    assert FRONT_PAGE_BUDGET == 450 * 1024
    names = FRONT_PAGE + FRONT_PAGE_CSS
    assert not {"konvolutt-bakgrunn.jpg", "segl.png"} & set(names)
    assert sum((IMG_DIR / name).stat().st_size for name in names) <= FRONT_PAGE_BUDGET


def test_readme_lists_every_image_and_the_command():
    """UX-DR4: static/img/README.md names every file and how to make them again."""
    text = README.read_text(encoding="utf-8")
    for name in TARGETS:
        assert f"`{name}`" in text, name
    assert "uvx --with pillow==13.0.0 python -I tools/prepare_images.py" in text
    assert (
        "uvx --with playwright==1.66.0 --with pillow==13.0.0 python -I tools/paper_edge.py" in text
    )


def _templates() -> list[Path]:
    return sorted(path for folder in TEMPLATE_DIRS for path in folder.rglob("*.html"))


@pytest.mark.parametrize("path", _templates(), ids=lambda path: path.name)
def test_every_img_has_alt(path):
    """NFR-5: every `<img>` in every template has an `alt` attribute (empty when
    the picture is decoration)."""
    for tag in re.findall(r"<img\b[^>]*>", path.read_text(encoding="utf-8")):
        assert re.search(r"\salt=\"[^\"]*\"", tag), tag


def test_base_template_links_the_favicons():
    """UX-DR4: the tab icon from the seal, 32px PNG and the 180px apple-touch icon,
    inside `{% block icons %}` so G1 can leave them out."""
    html = render_to_string("wedding/base.html")
    assert re.search(
        r'<link rel="icon"\s+type="image/png"\s+sizes="32x32"\s+'
        r'href="/static/img/favicon-32.png">',
        html,
    )
    assert '<link rel="apple-touch-icon" href="/static/img/apple-touch-icon.png">' in html
    source = (BASE_DIR / "wedding" / "templates" / "wedding" / "base.html").read_text(
        encoding="utf-8"
    )
    block = source[source.index("{% block icons %}") : source.index("{% endblock icons %}")]
    assert "favicon-32.png" in block
    assert "apple-touch-icon.png" in block
