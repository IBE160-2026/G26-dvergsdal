"""The envelope cover on the guest front page (spec-konvolutt-apning.md, AD-21).

What the server and the static files decide, row by row of the spec's I/O
matrix: the cover and its two lines are in the front page, first in the
body, hidden by default (so the no-JavaScript row is the page as before); the
envelope is a button named «Åpne invitasjonen»; the gate shows the cover only
on a first visit with storage, motion allowed and no forced colours, and
envelope.js stores the same flag; the cover's background and the seal are
fetched only while it shows; the envelope keeps its deep green and the seal
rides on the flap, not on the invitation; and no other page carries any of it.
How it moves in a real browser (the timing, the second tap, the keyboard,
reduced motion) is the Playwright check in
`.working/konvolutt-apning/` (MT-152) and Rikke's phone test (MT-153) in
docs/manual-test-plan.md.
"""

import re
from pathlib import Path

import pytest

from tests.test_design_system import REDUCED_MOTION_QUERY, _block, _css, _declarations, _rules

BASE_DIR = Path(__file__).resolve().parent.parent
JS_DIR = BASE_DIR / "static" / "js"
GATE = (JS_DIR / "envelope-gate.js").read_text(encoding="utf-8")
OPENING = (JS_DIR / "envelope.js").read_text(encoding="utf-8")

SIGMUND = "test-sigmund0000000000"
FLAG = '"konvolutt-apnet"'

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]


def _page(client, path: str, status: int = 200) -> str:
    response = client.get(path)
    assert response.status_code == status
    return response.content.decode()


def _cover(html: str) -> str:
    start = html.index('<div class="envelope-cover" data-envelope>')
    return html[start : html.index("<nav", start)]


# The markup


def test_cover_comes_first_in_the_body_with_its_two_lines(client, seeded):
    """Decision 1, the first-visit row: «Du er invitert!» above the envelope and
    the hint below it, in a cover that comes before the nav bar, so it is in the
    first paint and the first thing Tab reaches."""
    html = _page(client, f"/{SIGMUND}/")
    body = html[html.index("<body") :]
    assert body.index('class="envelope-cover"') < body.index("<nav") < body.index("<main")
    cover = _cover(html)
    texts = re.findall(r"<p class=\"envelope-cover__(\w+)[^\"]*\">([^<]*)</p>", cover)
    assert texts == [
        ("title", "Du er invitert!"),
        ("hint", "Trykk på konvolutten for å åpne invitasjonen"),
    ]
    assert cover.index("envelope-cover__title") < cover.index("<button")
    assert cover.index("</button>") < cover.index("envelope-cover__hint")


def test_envelope_is_one_named_button_with_nothing_else_to_focus(client, seeded):
    """The keyboard row: the envelope is a real `<button type="button">` named
    «Åpne invitasjonen» (so Enter and Space work), and the cover holds no other
    link, button or field; its drawings are hidden from screen readers."""
    cover = _cover(_page(client, f"/{SIGMUND}/"))
    assert re.findall(r"<button\b[^>]*>", cover) == [
        '<button class="envelope" type="button" aria-label="Åpne invitasjonen">'
    ]
    assert not re.search(r"<(a|input|select|textarea)\b|tabindex", cover)
    for svg in re.findall(r"<svg\b[^>]*>", cover):
        assert 'aria-hidden="true"' in svg, svg
    assert '<span class="envelope__card" aria-hidden="true">' in cover


def test_envelope_keeps_its_deep_green_and_the_seal_rides_the_flap(client, seeded):
    """R2, decision 3, R6: the flap is #2F3D27, the seal sits on the flap's
    outside face, and the hero sheet has no seal."""
    html = _page(client, f"/{SIGMUND}/")
    cover = _cover(html)
    flap = cover[cover.index('<span class="envelope__flap">') : cover.index("</button>")]
    outside = flap[: flap.index("envelope__face--inside")]
    assert 'fill="#2F3D27"' in outside
    assert '<span class="envelope__seal"></span>' in outside
    hero = html[html.index('class="paper-sheet hero"') : html.index('class="lead-in"')]
    assert "seal" not in hero
    assert "segl" not in hero


def test_scripts_only_on_the_front_page_and_the_gate_blocks(client, seeded):
    """AD-21: the gate runs in `head` without `defer`, so it decides before the
    first paint; the opening is deferred. Both come after the stylesheet."""
    html = _page(client, f"/{SIGMUND}/")
    head = html[: html.index("</head>")]
    gate = head.index('<script src="/static/js/envelope-gate.js"></script>')
    opening = head.index('<script src="/static/js/envelope.js" defer></script>')
    assert head.index('rel="stylesheet"') < gate < opening


@pytest.mark.parametrize(
    ("path", "status"),
    [
        (f"/{SIGMUND}/program/", 200),
        (f"/{SIGMUND}/praktisk/", 200),
        (f"/{SIGMUND}/historie/", 200),
        (f"/{SIGMUND}/personvern/", 200),
        (f"/{SIGMUND}/svar/", 200),
        ("/test-ukjent00000000000/", 404),
        ("/", 200),
    ],
)
def test_no_envelope_anywhere_else(client, seeded, path, status):
    """The never-list: the envelope is only on the guest front page; no other
    page, the impersonal G1 included, carries its markup, scripts or seal."""
    html = _page(client, path, status)
    for word in ("envelope", "konvolutt", "segl"):
        assert word not in html, word


# The stylesheet: hidden by default, fetched only when shown


def test_cover_is_hidden_unless_the_gate_shows_it():
    """No-JavaScript and later-visit rows: the cover is `display: none` and is
    shown only under `.has-envelope`; its background and the seal are the only
    images it loads, both under that class or inside the cover, so neither is
    fetched on a page without it. The page cannot scroll while it shows."""
    css = _css()
    assert _declarations(css, ".envelope-cover").split() == ["display:", "none;"]
    shown = _declarations(css, ".has-envelope .envelope-cover")
    assert "display: grid;" in shown
    assert 'url("../img/konvolutt-bakgrunn.jpg")' in shown
    assert "overflow: hidden;" in _declarations(css, ".has-envelope")
    assert 'url("../img/segl.png")' in _declarations(css, ".envelope__seal")
    for image in ("konvolutt-bakgrunn.jpg", "segl.png"):
        assert css.count(image) == 1, image


def test_envelope_drawings_fill_their_box_but_the_card_copy_does_not():
    """The prototype's bug (spec-konvolutt-og-nye-farger.md): `.envelope svg`
    also stretched the hero's 84 x 4 rule in the card copy to 262px. Only the
    envelope's own drawings (`.envelope__art`) fill their box."""
    css = _css()
    assert "height: 100%;" in _declarations(css, ".envelope__art")
    assert not re.search(r"\.envelope\s+svg\b", css)


def test_every_envelope_transition_waits_for_motion_to_be_allowed():
    """UX-DR54, decision 5: the envelope's transitions are all inside the
    reduced-motion block (test_design_system.py lists them); outside it the
    open states only set where things end up."""
    motion = _block(_css(), REDUCED_MOTION_QUERY)
    assert "2.2s" in _declarations(motion, ".envelope__flap")
    assert "1.2s" in _declarations(motion, ".is-rising .envelope__card")
    falling = [
        body
        for rule, body in _rules(motion)
        if " ".join(rule.split()) == ".is-falling .envelope, .is-falling .envelope__card"
    ]
    assert len(falling) == 1
    assert "2.2s" in falling[0]
    assert "opacity 1.4s ease;" in _declarations(motion, ".is-settling")
    css = _css()
    assert "rotateX(180deg)" in _declarations(css, ".is-opening .envelope__flap")


# The scripts


def test_gate_skips_the_cover_where_the_spec_says():
    """Reduced-motion, storage-blocked and later-visit rows: the gate shows the
    cover only with motion allowed, without forced colours, with element
    animation and without the flag, and a throwing `localStorage` is caught.
    The class it sets is the one the stylesheet shows the cover under."""
    assert 'matchMedia("(prefers-reduced-motion: no-preference)")' in GATE
    assert 'matchMedia("(forced-colors: active)")' in GATE
    assert f"localStorage.getItem({FLAG})" in GATE
    assert re.search(r"try\s*\{.*localStorage.*\}\s*catch", GATE, re.DOTALL)
    assert 'localStorage.setItem("konvolutt-probe"' in GATE
    assert 'window.location.hash !== ""' in GATE
    assert 'classList.add("has-envelope")' in GATE
    assert ".has-envelope .envelope-cover" in _css()


def test_gate_takes_the_cover_away_if_the_opening_never_loads():
    """If envelope.js fails to download, nothing could open the cover; the gate
    removes it at `DOMContentLoaded` (after deferred scripts) unless
    envelope.js has marked it ready."""
    assert '[data-envelope="ready"]' in GATE
    assert 'addEventListener("DOMContentLoaded"' in GATE
    assert 'cover.setAttribute("data-envelope", "ready")' in OPENING


def test_opening_stores_the_same_flag_with_the_spec_timing():
    """First-visit row and decision 5: envelope.js stores the gate's flag (inside
    a try, for blocked storage), starts the rise at 1.3 s, the fall at 2.6 s and
    the settle at 4.9 s for 1.4 s, so it ends at 6.3 s; a second tap or key
    jumps to the end, and focus ends on the hero sheet."""
    assert f"localStorage.setItem({FLAG}" in OPENING
    assert re.search(r"try\s*\{\s*window\.localStorage\.setItem", OPENING)
    for constant, value in (
        ("RISE_AT", 2000),
        ("FALL_AT", 3300),
        ("SETTLE_AT", 5600),
        ("SETTLE_MS", 1400),
    ):
        assert f"var {constant} = {value};" in OPENING, constant
    assert 'document.addEventListener("click", skip, true);' in OPENING
    assert "hero.focus({ preventScroll: true });" in OPENING


def test_moving_copies_use_the_sheet_drawn_once():
    """Smoothness (Rikke, 2026-12-11): the torn edge is drawn once into a picture
    before the tap, the moving copies show it, and the live filter stays as the
    fallback; the envelope has no phone tap box."""
    assert "function bake(" in OPENING
    assert 'classList.add("is-baked")' in OPENING
    assert "startBaking();" in OPENING
    css = _css()
    assert "inset: -10% -10% -15%;" in _declarations(css, ".is-baked::before")
    assert "-webkit-tap-highlight-color: transparent;" in _declarations(css, ".envelope")


def test_envelope_has_no_press_ring_but_keeps_its_focus_ring():
    """Rikke saw a white line when she tapped the envelope (2026-12-11): the tap
    opens it, so the press ring skips it; the keyboard ring stays."""
    css = _css()
    assert ":where(a, button:not(.envelope), input, select, textarea, summary):active" in css
    assert "outline-offset: 8px;" in _declarations(css, ".envelope:focus-visible")


def test_the_sheet_is_baked_in_two_steps():
    """Safari blends the textures wrongly under the edge filter and the sheet
    turned yellow (Rikke, 2026-12-11): the paper is drawn first, then the edge."""
    assert "function paint(" in OPENING
    assert '<image filter="url(#edge-b3)"' in OPENING
    assert 'plain.toDataURL("image/jpeg", 0.92)' in OPENING


def test_the_tap_only_starts_the_flap():
    """Rikke, 2026-12-11: «den hopper åpen». The card is made before the tap and
    stays hidden until the envelope opens, and drawing the sheet's picture waits
    until the flap is open if the guest taps first."""
    assert "window.setTimeout(prepare, 200);" in OPENING
    assert "openedAt + FLAP_MS" in OPENING
    assert "var FLAP_MS = 2200;" in OPENING
    css = _css()
    assert "transition: transform 2.2s" in css
    assert "visibility: hidden;" in _declarations(
        css, ".envelope-cover:not(.is-opening) .envelope__card"
    )
