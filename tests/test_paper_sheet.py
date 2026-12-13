"""The paper sheets' torn edge drawn once (spec-hastighet-runde-3.md, AD-22).

Safari, and every browser on an iPhone, ran the edge filter again for each new
piece of the page while the guest scrolled, so long pages came in blank and
then jumped into place (Rikke, 2026-12-12). paper-sheet.js draws each sheet
once into a picture; the live filter stays the fallback. The look is checked
by eye and by screenshots (the spec's Verification); these tests hold the
pieces that keep it the same.
"""

import re
from pathlib import Path

from tests.test_design_system import _css, _declarations

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPT = (BASE_DIR / "static" / "js" / "paper-sheet.js").read_text(encoding="utf-8")
TAG = '<script src="/static/js/paper-sheet.js" defer></script>'


def test_guest_pages_with_sheets_load_the_script(client, seeded):
    """Every guest page that shows a paper sheet loads the script, deferred, so
    it never holds up the first paint."""
    code = "test-mona0000000000000"
    for path in ("", "program/", "praktisk/", "historie/", "personvern/", "svar/"):
        response = client.get(f"/{code}/{path}", follow=True)
        html = response.content.decode()
        assert re.search(r'class="[^"]*\bpaper-sheet\b', html), path
        assert html.count(TAG) == 1, path


def test_admin_pages_leave_it_out():
    """The admin pages have no paper sheets (UX-DR34), so no script either
    (test_admin_routing.py checks the admin home's exact scripts)."""
    frame = (BASE_DIR / "dashboard" / "templates" / "dashboard" / "admin_base.html").read_text(
        encoding="utf-8"
    )
    assert "{% block paper_script %}\n{% endblock paper_script %}" in frame


def test_the_live_filter_stays_the_fallback():
    """Without what it needs (or in forced colours, which drop the edge), the
    script does nothing, and a failed drawing changes nothing."""
    for needed in ("window.ResizeObserver", "URL.createObjectURL", "(forced-colors: active)"):
        assert needed in SCRIPT, needed
    assert "picture.onerror = function () {" in SCRIPT
    assert "canvas = null; // a browser that will not draw it keeps the live filter" in SCRIPT


def test_the_filter_gives_only_the_outline_and_shadow():
    """Safari turns the sheet yellow when the textures go through the filter
    (2026-12-11), and a picture of the paper inside the SVG cost a PNG and its
    decoding, about 1 s a band on a slow phone (2026-12-13): the filter works on
    a plain white sheet, and the paper is cut to its outline on the canvas. A
    picture scaled by a fraction of a pixel smooths the grain by half
    (2026-12-12)."""
    assert '<rect filter="url(#edge-b3)"' in SCRIPT
    assert 'shape("shadow")' in SCRIPT
    assert 'shape("sheet")' in SCRIPT
    assert 'cut.globalCompositeOperation = "destination-in";' in SCRIPT
    assert "toDataURL" not in SCRIPT
    assert "Math.ceil(length * ratio - 0.001)" in SCRIPT
    assert 'rendering: ratio < screen ? "auto" : "pixelated"' in SCRIPT
    assert 'context.globalCompositeOperation = "overlay";' in SCRIPT


def test_a_tall_sheet_is_drawn_in_bands():
    """A 3,100px sheet is 15 million pixels at 3x: drawn in bands, one at a
    time, each with the filter's reach around it so the bands meet with no
    seam, and the noise tiles drawn once."""
    assert "var BAND_PIXELS = 500000;" in SCRIPT
    assert "var REACH = 32;" in SCRIPT
    assert 'region.setAttribute("filterUnits", "userSpaceOnUse");' in SCRIPT
    assert "putImageData" in SCRIPT
    assert "rows = Math.max(ratio, rows - (rows % ratio));" in SCRIPT


def test_a_sheet_never_shows_a_stretched_picture():
    """A sheet that changes size goes back to the live filter at once and gets
    a new picture when it has stopped changing; the envelope's copies are left
    to envelope.js."""
    assert "new ResizeObserver(measured)" in SCRIPT
    assert "hide(sheet); // never a stretched picture" in SCRIPT
    assert "if (sizes.get(sheet) === key) {" in SCRIPT
    # An outdated drawing stops, and a picture no sheet uses is freed.
    assert "if (failed || !job.wanted()) {" in SCRIPT
    assert "free(before); // and an unfinished drawing for it stops" in SCRIPT
    assert "URL.revokeObjectURL(url);" in SCRIPT
    assert 'return width + "x" + height + "@" + (window.devicePixelRatio || 1);' in SCRIPT
    assert 'forced.addEventListener("change", function () {' in SCRIPT
    assert '!sheet.closest("[data-envelope], .envelope-flying")' in SCRIPT
    assert 'window.addEventListener("load", start);' in SCRIPT
    assert "return; // not shown (a closed dialog): measured again when it opens" in SCRIPT


def test_only_webkit_draws_the_page_sheets():
    """Chrome, Edge and Firefox draw the live filter smoothly, and drawing every
    sheet cost them 30 to 50 s of stalls at a phone's speed (2026-12-13); the
    envelope's card may still use the drawing in every browser."""
    assert 'var webkit = /Apple/.test(navigator.vendor || "");' in SCRIPT
    assert "if (!webkit) {" in SCRIPT
    assert SCRIPT.index("window.paperSheet = {") < SCRIPT.index("if (!webkit) {")


def test_nothing_is_drawn_while_the_flap_opens():
    """One drawing at a time, and none starts while envelope.js holds it."""
    assert "holdFor: function (ms) {" in SCRIPT
    assert "var wait = heldUntil - Date.now();" in SCRIPT


def test_the_picture_covers_the_filter_region_pixel_for_pixel():
    """The picture's box comes from the script, in whole screen pixels, and
    replaces the filter; `pixelated` keeps the grain sharp at 1:1."""
    layer = _declarations(_css(), ".is-baked::before")
    for declaration in (
        "left: calc(-1 * var(--sheet-baked-left, 0px));",
        "top: calc(-1 * var(--sheet-baked-top, 0px));",
        "width: var(--sheet-baked-width, 100%);",
        "height: var(--sheet-baked-height, 100%);",
        "background-image: var(--sheet-baked, none);",
        "background-position: var(--sheet-baked-position, 0 0);",
        "background-size: var(--sheet-baked-size, 100% 100%);",
        "image-rendering: var(--sheet-baked-rendering, auto);",
        "filter: none;",
    ):
        assert declaration in layer, declaration
    assert "overflow-x: clip;" in _declarations(_css(), ".column:has(.is-baked)")
    names = set(re.findall(r'"(--sheet-baked[-a-z]*)"', SCRIPT))
    assert names == {
        "--sheet-baked",
        "--sheet-baked-position",
        "--sheet-baked-size",
        "--sheet-baked-left",
        "--sheet-baked-top",
        "--sheet-baked-width",
        "--sheet-baked-height",
        "--sheet-baked-rendering",
    }
