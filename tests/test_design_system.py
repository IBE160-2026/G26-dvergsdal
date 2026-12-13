"""The invitation's colours, type, buttons and notices (Story 1.4a), the paper
sheet, page texture and column (Story 1.4b), the guest pages' nav bar, hero,
narrow widths and forced colours (Story 1.5), the jump links, info sheet
and story sheet of the info pages (Story 1.6), and the programme's voluntary
line, timeline, icons and «Godt å vite» (Story 1.7).

The stylesheet is read as text and compared with the DESIGN.md frontmatter, so
a token changed in one place and not the other fails here (UX-DR1). The
templates are rendered for every row of the story's I/O matrix: the notice
include (UX-DR17) and the local style sample `/stil/`. What only a browser can
show (forced colours, reduced motion, the fonts themselves) is MT-2 to MT-4 in
docs/manual-test-plan.md.
"""

import re
import struct
from html.parser import HTMLParser
from pathlib import Path

import pytest
from django.template.loader import render_to_string
from django.test import RequestFactory

from guests.views import COLOUR_TOKENS

BASE_DIR = Path(__file__).resolve().parent.parent
DESIGN_MD = (
    BASE_DIR
    / ".docs"
    / "planning-artifacts"
    / "ux-designs"
    / "ux-aill-handle-it-2026-11-10"
    / "DESIGN.md"
)
STATIC_DIR = BASE_DIR / "static"
SITE_CSS = STATIC_DIR / "css" / "site.css"
CSS_FILES = sorted((STATIC_DIR / "css").glob("*.css"))
FONT_FILES = ("imperial-script-400.woff2", "eb-garamond-roman.woff2", "eb-garamond-italic.woff2")
PAPER_FILTERS = BASE_DIR / "wedding" / "templates" / "wedding" / "components" / "paper-filters.html"
REDUCED_MOTION_QUERY = "@media (prefers-reduced-motion: no-preference)"
FORCED_COLORS_QUERY = "@media (forced-colors: active)"
SMALL_PHONE_QUERY = "@media (max-width: 21.2487em)"
NARROW_QUERY = "@media (max-width: 16.2487em)"
STACK_QUERY = "@media (max-width: 18.7487em)"
STICKY_QUERY = "@media (min-height: 400px) and (min-width: 20em)"
JUMP_STACK_QUERY = "@media (max-width: 22.49em)"
TIMELINE_QUERY = "@media (max-width: 16.2487em)"
NAMES_QUERY = "@container (max-width: 13.7em)"
DATA_URI = r'url\("(data:[^"]*)"\)'
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
TEXTURES = ("grain-sheet", "fibre-sheet")

# A path that only the icon of that variant has (DESIGN.md, Notice: check,
# circle with «!», triangle with «!», «i»).
ICON_MARKS = {
    "success": "M7 12.4l3.3 3.3L17.2 8.8",
    "warning": "M12 6.4v7.2",
    "error": "M12 2.6L22.4 20.8H1.6z",
    "info": "M12 10.6v7",
}
PREFIXES = {"error": "Feil:", "warning": "Obs:"}


# Helpers: DESIGN.md frontmatter and the stylesheet as text


def _design_frontmatter() -> dict[str, dict]:
    """Parse the parts of the DESIGN.md frontmatter the stylesheet must mirror.

    The frontmatter is plain two-level YAML (`section:` / `  key: value` /
    `    key: value`), so a line reader is enough and no YAML library is needed.
    """
    text = DESIGN_MD.read_text(encoding="utf-8")
    front = text.split("\n---\n", 1)[0].removeprefix("---\n")
    sections: dict[str, dict] = {}
    section: dict = {}
    group: dict = {}
    for line in front.splitlines():
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        key, _, value = line.strip().partition(":")
        key = key.strip("'\"")
        value = value.strip().strip("'\"")
        if indent == 0:
            section = sections.setdefault(key, {})
        elif indent == 2 and value:
            section[key] = value
        elif indent == 2:
            group = section.setdefault(key, {})
        else:
            group[key] = value
    return sections


DESIGN = _design_frontmatter()


def _css(path: Path = SITE_CSS) -> str:
    """The stylesheet without comments, so comments can mention what rules forbid."""
    return re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)


def _block(css: str, opening: str) -> str:
    """The text inside the braces that follow `opening` (for example a media query)."""
    start = css.index(opening)
    depth = 0
    for index in range(css.index("{", start), len(css)):
        if css[index] == "{":
            depth += 1
        elif css[index] == "}":
            depth -= 1
            if depth == 0:
                return css[css.index("{", start) + 1 : index]
    raise AssertionError(f"unbalanced braces after {opening}")


def _without_block(css: str, opening: str) -> str:
    """The stylesheet with the block after `opening` cut out."""
    inner = _block(css, opening)
    return css.replace(inner, "")


def _custom_properties(css: str) -> dict[str, str]:
    """Every custom property declared in `:root`, name without the leading `--`."""
    root = _block(css, ":root {")
    return {
        name: value.strip() for name, value in re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+);", root)
    }


def _rules(css: str) -> list[tuple[str, str]]:
    """Every innermost rule as (selector, declarations); media queries are flattened."""
    return [
        (selector.strip(), body)
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css)
        if not selector.strip().startswith("@")
    ]


def _declarations(css: str, selector: str) -> str:
    """All declarations of the rules whose selector is exactly `selector`."""
    return "\n".join(body for rule, body in _rules(css) if rule == selector)


def _selector_parts(selector: str) -> list[str]:
    """The comma-separated parts of a selector, ignoring commas inside `:where(...)`,
    each with its whitespace collapsed."""
    parts, depth, current = [], 0, ""
    for char in selector:
        depth += {"(": 1, ")": -1}.get(char, 0)
        if char == "," and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return [" ".join(part.split()) for part in parts]


def _bodies(css: str, part: str) -> str:
    """All declarations of the rules that have `part` as one of their selector parts."""
    return "\n".join(body for rule, body in _rules(css) if part in _selector_parts(rule))


ROOT = _custom_properties(_css())


# Tokens (UX-DR1)


@pytest.mark.parametrize("name", sorted(DESIGN["colors"]))
def test_every_colour_token_has_the_design_value(name):
    """UX-DR1: `--color-<name>` exists with exactly the DESIGN.md value."""
    assert ROOT.get(f"color-{name}") == DESIGN["colors"][name]


@pytest.mark.parametrize("name", sorted(DESIGN["spacing"]))
def test_every_spacing_token_has_the_design_value(name):
    """UX-DR1: `--space-<name>` exists with exactly the DESIGN.md value."""
    assert ROOT.get(f"space-{name}") == DESIGN["spacing"][name]


@pytest.mark.parametrize("name", sorted(DESIGN["rounded"]))
def test_every_radius_token_has_the_design_value(name):
    """UX-DR1: `--radius-<name>` exists with exactly the DESIGN.md value."""
    assert ROOT.get(f"radius-{name}") == DESIGN["rounded"][name]


def test_frontmatter_parser_found_every_token():
    """UX-DR1: a sanity check on the line reader, so the token tests cannot shrink
    silently if it drops keys (counts as in DESIGN.md on 2026-11-18; round two
    added nav-green and wood on 2026-12-08)."""
    assert len(DESIGN["colors"]) == 19
    assert len(DESIGN["spacing"]) == 24
    assert len(DESIGN["rounded"]) == 4
    assert len(DESIGN["typography"]) == 21


@pytest.mark.parametrize(
    ("prefix", "section"), [("color-", "colors"), ("space-", "spacing"), ("radius-", "rounded")]
)
def test_every_css_token_comes_from_design(prefix, section):
    """UX-DR1: no colour, spacing or radius token in the stylesheet that DESIGN.md lacks."""
    names = [name.removeprefix(prefix) for name in ROOT if name.startswith(prefix)]
    assert names
    assert [name for name in names if name not in DESIGN[section]] == []


@pytest.mark.parametrize("role", sorted(DESIGN["typography"]))
def test_every_type_role_is_in_rem_with_the_design_values(role):
    """UX-DR2, NFR-5: DESIGN.md's px sizes become rem (px / 16), with the same
    line height, letter spacing and any weight other than 400."""
    token = DESIGN["typography"][role]
    pixels = int(token["fontSize"].removesuffix("px"))
    assert ROOT.get(f"font-size-{role}") == f"{pixels / 16:g}rem"
    assert ROOT.get(f"line-height-{role}") == token["lineHeight"]
    assert ROOT.get(f"letter-spacing-{role}") == token.get("letterSpacing")
    weight = token["fontWeight"]
    assert ROOT.get(f"font-weight-{role}") == (None if weight == "400" else weight)


def test_font_families_match_design():
    """UX-DR2: every type role uses one of the two self-hosted families."""
    families = {token["fontFamily"] for token in DESIGN["typography"].values()}
    assert families == {"Imperial Script", "EB Garamond"}
    assert ROOT["font-script"].startswith('"Imperial Script"')
    assert ROOT["font-serif"].startswith('"EB Garamond"')


def test_light_only_and_body_text():
    """UX-DR1, UX-DR2: light only; guest body text 20px (1.25rem) with lining figures."""
    css = _css()
    assert "color-scheme: light only;" in _block(css, ":root {")
    body = _declarations(css, "body")
    assert "font-size: var(--font-size-body);" in body
    assert ROOT["font-size-body"] == "1.25rem"
    assert "font-variant-numeric: lining-nums;" in body


# Rules that hold for every stylesheet


@pytest.mark.parametrize("path", CSS_FILES, ids=lambda path: path.name)
def test_every_font_size_is_in_rem(path):
    """NFR-5, UX-DR2: no px font sizes, so the phone's text-size setting scales all text."""
    css = _css(path)
    sizes = re.findall(r"(?<![-\w])font-size\s*:\s*([^;]+);", css)
    if path == SITE_CSS:
        assert sizes
    for size in sizes:
        variable = re.fullmatch(r"var\(--(font-size-[a-z-]+)\)", size.strip())
        value = ROOT.get(variable.group(1), "") if variable else size.strip()
        assert re.fullmatch(r"\d+(\.\d+)?rem", value), size
    shorthands = re.findall(r"(?<![-\w])font\s*:\s*([^;]+);", css)
    assert all(value.strip() == "inherit" for value in shorthands)


@pytest.mark.parametrize("path", CSS_FILES, ids=lambda path: path.name)
def test_outline_is_never_removed(path):
    """UX-DR15, NFR-5: no `outline: none` or a zero-width outline (`0`, `0px`, `0rem` ...)."""
    css = _css(path)
    zero = r"(none|0(\.0+)?[a-z%]*)(?=[\s;!}]|$)"
    assert not re.search(rf"outline(-style)?\s*:\s*{zero}", css)
    assert not re.search(rf"outline-width\s*:\s*{zero}", css)


@pytest.mark.parametrize("path", CSS_FILES, ids=lambda path: path.name)
def test_nothing_moves_by_itself(path):
    """UX-DR54: one thing moves by itself, the front page's scroll hint, and one
    moves when the guest taps it, the envelope on a first visit. Rikke chose
    video E on 2026-12-06: a slow bob that goes on until the guest scrolls, when
    the hint fades out between 40px and 160px (the «hide» of WCAG 2.2.2). The
    fade is scroll-driven, so it needs no script. Without it the arrow bobs
    twice (under 5s) and stops. The bob is on the arrow and the fade on the
    link, so neither replaces the other. The envelope's transitions, named here
    one by one, follow decision 5 of spec-konvolutt-og-nye-farger.md (the card's
    flight into the hero's place is envelope.js's own animation). All of it
    runs only under `prefers-reduced-motion: no-preference`."""
    css = _css(path)
    assert re.findall(r"@keyframes\s+([\w-]+)", css) == (
        ["scroll-hint-bob", "scroll-hint-fade"] if path.name == "site.css" else []
    )
    outside = _without_block(css, REDUCED_MOTION_QUERY) if REDUCED_MOTION_QUERY in css else css
    assert not re.search(r"(?<![-\w])(animation|transition)[\w-]*\s*:", outside)
    if path.name == "site.css":
        motion = _block(css, REDUCED_MOTION_QUERY)
        assert re.findall(r"^\s*(animation[\w-]*\s*:[^;{]*;)", motion, re.MULTILINE) == [
            "animation: scroll-hint-bob 2s ease-in-out 0.6s 2;",
            "animation-iteration-count: infinite;",
            "animation: scroll-hint-fade linear both;",
            "animation-timeline: scroll(root);",
            "animation-range: 40px 160px;",
            "animation: none;",
        ]
        assert "scroll-hint-bob" in _declarations(motion, ".scroll-hint__arrow")
        fade = _block(motion, "@supports (animation-timeline: scroll())")
        assert _declarations(fade, ".scroll-hint__arrow").split() == [
            "animation-iteration-count:",
            "infinite;",
        ]
        assert "animation-timeline: scroll(root);" in _declarations(fade, ".scroll-hint")
        assert _declarations(fade, ".scroll-hint:focus-visible").split() == ["animation:", "none;"]
        transitions = [
            (" ".join(rule.split()), value.strip())
            for rule, body in _rules(motion)
            for value in re.findall(r"(?<![-\w])transition\s*:([^;]+);", body)
        ]
        assert transitions == [
            (".envelope", "transform 0.3s ease"),
            (".envelope-cover__fade", "opacity 0.8s ease"),
            (".envelope__flap", "transform 2.2s cubic-bezier(0.45, 0, 0.3, 1), z-index 0s 1.1s"),
            (".is-rising .envelope__card", "transform 1.2s cubic-bezier(0.45, 0, 0.3, 1)"),
            (
                ".is-falling .envelope, .is-falling .envelope__card",
                "transform 2.2s cubic-bezier(0.55, 0, 0.85, 0.5)",
            ),
            (".is-settling", "opacity 1.4s ease"),
        ]
        assert "transform: translateY(-3px);" in _declarations(
            motion, ".envelope-cover:not(.is-opening) .envelope:hover"
        )


@pytest.mark.parametrize("path", CSS_FILES, ids=lambda path: path.name)
def test_every_url_points_to_a_local_file(path):
    """AD-15, UX-DR2, UX-DR3: nothing is loaded from another site. Every `url()`
    file exists, and every `url(#id)` names a filter in the paper-filters include.
    A whole data-URI is skipped (the texture SVGs hold their own `url(%23t)`),
    after checking that its only `://` is the SVG namespace."""
    css = _css(path)
    assert "@import" not in css
    for data_uri in re.findall(DATA_URI, css):
        assert "://" not in data_uri.replace(SVG_NAMESPACE, ""), data_uri
    filters = PAPER_FILTERS.read_text(encoding="utf-8")
    for url in re.findall(r"url\(\s*[\"']?([^\"')]+)[\"']?\s*\)", re.sub(DATA_URI, "", css)):
        assert "://" not in url
        assert not url.startswith("//")
        if url.startswith("#"):
            assert f'id="{url[1:]}"' in filters, url
            continue
        assert (path.parent / url).resolve().is_file(), url


def test_smooth_scroll_only_without_reduced_motion():
    """UX-DR54: smooth scrolling is set only under `prefers-reduced-motion: no-preference`."""
    css = _css()
    assert "scroll-behavior: smooth;" in _block(css, REDUCED_MOTION_QUERY)
    assert "scroll-behavior" not in _without_block(css, REDUCED_MOTION_QUERY)


# Fonts (UX-DR2)


@pytest.mark.parametrize("name", FONT_FILES)
def test_font_files_exist_and_are_woff2(name):
    """UX-DR2: self-hosted WOFF2 files (the signature `wOF2`)."""
    font = STATIC_DIR / "fonts" / name
    assert font.read_bytes()[:4] == b"wOF2"
    assert f'url("../fonts/{name}") format("woff2")' in _css()


# Speed round 2 (spec-hastighet-runde-2.md): the body fonts keep only the
# OpenType features the site uses, which halved them. A font cut again with
# every feature would pass 100 KB and fail here.
FONT_BUDGET = {
    "eb-garamond-roman.woff2": 70_000,
    "eb-garamond-italic.woff2": 75_000,
    "imperial-script-400.woff2": 40_000,
}


@pytest.mark.parametrize("name", FONT_FILES)
def test_font_files_stay_light(name):
    """NFR-7 (pages load in under 3 s on 4G): every guest opens the site with an
    empty cache, usually on a phone."""
    assert (STATIC_DIR / "fonts" / name).stat().st_size <= FONT_BUDGET[name]


# The OpenType features site.css asks for: `lining-nums` and `tabular-nums`
# (lnum, tnum) and `all-small-caps` (smcp, c2sc), plus kerning and ligatures,
# which browsers apply by default. A font cut again without one of them would
# be smaller and pass the budget, and the browser would fall back to plain
# glyphs without a word.
NEEDED_FEATURES = {"lnum", "tnum", "smcp", "c2sc", "liga", "kern"}


@pytest.mark.parametrize("name", ["eb-garamond-roman.woff2", "eb-garamond-italic.woff2"])
def test_body_fonts_keep_the_features_the_css_uses(name):
    """UX-DR2, spec-hastighet-runde-2.md: the cut keeps every feature in use."""
    from fontTools.ttLib import TTFont

    font = TTFont(STATIC_DIR / "fonts" / name)
    tags = {
        record.FeatureTag
        for table in ("GSUB", "GPOS")
        for record in font[table].table.FeatureList.FeatureRecord
    }
    assert NEEDED_FEATURES - tags == set()


def test_font_licences_are_committed_beside_the_fonts():
    """UX-DR2: both families are SIL OFL, and the licence travels with the files."""
    for licence in ("imperial-script-OFL.txt", "eb-garamond-OFL.txt"):
        text = (STATIC_DIR / "fonts" / licence).read_text(encoding="utf-8")
        assert "SIL Open Font License, Version 1.1" in text


# Focus ring, buttons and forced colours (UX-DR15, UX-DR53)


def test_focus_ring_on_focus_and_press_in_the_surface_colour():
    """UX-DR15: 3px at 3px offset on `:focus-visible` and `:active`, coloured by surface.
    Date and time fields also ring on `:focus-within`, so the ring stays inside a date field
    when Tab moves between its parts (DW-94)."""
    rules = _rules(_css())
    focus_rules = [
        (_selector_parts(selector), body)
        for selector, body in rules
        if ":focus-visible" in _selector_parts(selector)
    ]
    assert [parts for parts, _body in focus_rules] == [
        [
            ":focus-visible",
            ":where(input:is("
            '[type="date"], [type="time"], [type="datetime-local"], [type="month"], [type="week"]'
            ")):focus-within",
            ":where(a, button:not(.envelope), input, select, textarea, summary):active",
        ]
    ]
    focus = [body for _parts, body in focus_rules]
    assert "outline: var(--space-focus-width) solid var(--focus-color);" in focus[0]
    assert "outline-offset: var(--space-focus-offset);" in focus[0]
    assert ROOT["focus-color"] == "var(--color-focus-on-green)"
    surface = _bodies(_css(), ".surface-cream")
    assert "--focus-color: var(--color-focus-on-panel);" in surface


def test_press_never_rings_the_whole_page():
    """UX-DR15: browsers mark every ancestor of a pressed element `:active`, so the
    press ring is limited to interactive elements; no bare `:active` selector."""
    allowed = re.compile(
        r'(\.button(--[a-z-]+|\[aria-disabled="true"\])?|a|'
        r":where\(a, button(:not\(\.envelope\))?, input, select, textarea, summary\)):active"
    )
    actives = [
        part
        for selector, _body in _rules(_css())
        for part in _selector_parts(selector)
        if ":active" in part
    ]
    assert actives
    assert [part for part in actives if not allowed.fullmatch(part)] == []


def test_primary_button():
    """UX-DR15, DESIGN.md button-primary: cream on dark green, transparent border, 52px."""
    css = _css()
    body = _bodies(css, ".button")
    assert "background-color: var(--color-green-dark);" in body
    assert "color: var(--color-cream-on-green);" in body
    assert "border: var(--button-border-width) solid transparent;" in body
    assert "min-height: var(--space-button-height);" in body
    assert "background-color: var(--color-green-dark-hover);" in _bodies(css, ".button:hover")


@pytest.mark.parametrize(
    ("variant", "colour"), [("secondary", "green-dark"), ("destructive", "error")]
)
def test_outlined_buttons_on_cream(variant, colour):
    """UX-DR15, DESIGN.md button-secondary / button-destructive: outline in the
    text colour on cream, 44px, and a 3px outline on hover and press."""
    css = _css()
    body = _bodies(css, f".button--{variant}")
    assert f"color: var(--color-{colour});" in body
    assert "border-color: currentColor;" in body
    assert "background-color: var(--color-panel-cream);" in body
    assert "min-height: var(--space-target-min);" in body
    for state in ("hover", "active"):
        assert "--button-border-width: 3px;" in _bodies(css, f".button--{variant}:{state}")


def test_outlined_button_on_green():
    """UX-DR15, DESIGN.md button-on-green: transparent with cream text, 44px, 3px on press."""
    css = _css()
    body = _bodies(css, ".button--on-green")
    assert "background-color: transparent;" in body
    assert "color: var(--color-cream-on-green);" in body
    assert "border-color: currentColor;" in body
    assert "min-height: var(--space-target-min);" in body
    for state in ("hover", "active"):
        assert "--button-border-width: 3px;" in _bodies(css, f".button--on-green:{state}")


@pytest.mark.parametrize("surface", [".surface-cream", ".paper-sheet"])
def test_outlined_button_on_cream_is_drawn_in_ink(surface):
    """DESIGN.md, Outlined button on green: on a cream sheet the same shape is ink."""
    assert "color: var(--color-ink);" in _bodies(_css(), f"{surface} .button--on-green")


def _rules_with_parts(css: str, parts: set[str]) -> list[str]:
    """The declarations of every rule whose selector list holds all of `parts`."""
    return [body for rule, body in _rules(css) if parts <= set(_selector_parts(rule))]


@pytest.mark.parametrize(
    ("declaration", "selector"),
    [
        ("color: var(--color-ink);", ".surface-cream"),
        ("--focus-color: var(--color-focus-on-panel);", ".surface-cream"),
        ("color: var(--color-ink);", ".surface-cream .button--on-green"),
    ],
)
def test_paper_sheet_shares_the_cream_surface_rules(declaration, selector):
    """UX-DR3, spec 1.4b: the sheet joins `.surface-cream`'s selector lists for ink
    text, the dark green focus ring and the ink outlined button, so the two
    surfaces cannot drift apart; nothing is copied into a rule of its own."""
    css = _css()
    sheet = selector.replace(".surface-cream", ".paper-sheet")
    assert any(declaration in body for body in _rules_with_parts(css, {selector, sheet}))
    assert declaration not in _declarations(css, sheet)


def test_paper_sheet_draws_everything_on_a_layer_behind_the_content():
    """UX-DR3, DESIGN.md components.paper-sheet: cream, 5px corners, the sheet
    texture and the edge-b3 filter sit on `::before` behind the content; the
    sheet itself is never filtered, so text and focus rings stay sharp. The only
    other filters are the photo and lace frames' drop shadows (DESIGN.md >
    Elevation & Depth), which hold no text, the wood plaque's drop shadow,
    whose hover lightens the wood and its cream word together (round three),
    and the envelope's shadow, on its back only (spec-konvolutt-apning.md).
    Where the browser has mask-border, pictures of the filter take its place
    (AD-22); see the test below."""
    css = _css()
    sheet = _declarations(css, ".paper-sheet")
    assert "position: relative;" in sheet
    assert "isolation: isolate;" in sheet
    layer = _declarations(css, ".paper-sheet::before")
    for declaration in (
        'content: "";',
        "inset: 0;",
        "z-index: -1;",
        "background-color: var(--color-panel-cream);",
        "border-radius: var(--radius-sheet);",
        "background-image: var(--grain-sheet), var(--fibre-sheet);",
        "background-blend-mode: overlay, overlay;",
        "filter: url(#edge-b3);",
    ):
        assert declaration in layer, declaration
    filter_declaration = re.compile(r"(?<![-\w])filter:\s*([^;]+);")
    filtered = {}
    plain = _without_block(_without_block(css, FORCED_COLORS_QUERY), PAPER_EDGE_QUERY)
    for rule, body in _rules(plain):
        if "filter:" not in body:
            continue
        match = filter_declaration.search(body)
        assert match, f"{rule} has a *-filter but no filter: {body}"
        filtered[rule] = match.group(1)
    wood = ".nav-bar__svar,\n.rsvp .button:not(.button--secondary),\n.form-sheet .button--wood"
    assert filtered == {
        ".paper-sheet::before": "url(#edge-b3)",
        wood: "drop-shadow(0 2px 3px rgba(10, 14, 6, 0.35))",
        wood.replace(",", ":hover,") + ":hover": (
            "drop-shadow(0 2px 3px rgba(10, 14, 6, 0.35)) brightness(1.12)"
        ),
        ".photo-frame__frame": "drop-shadow(0 2px 3px rgba(10, 14, 6, 0.4))",
        ".lace-frame__lace": "drop-shadow(0 1px 1.5px rgba(10, 14, 6, 0.35))",
        ".envelope__back": "drop-shadow(0 12px 20px rgb(20 26 12 / 50%))",
    }


PAPER_EDGE_QUERY = "@supports (-webkit-mask-box-image: none) or (mask-border: none) {"


def test_paper_sheet_edge_and_shadow_are_pictures_of_the_filter():
    """AD-22 (Rikke, 2026-12-13: «vår historie er fortsatt veldig treg»): where
    the browser has mask-border, the outline (papirkant.png, made from edge-b3 by
    tools/paper_edge.py) masks the sheet's layer, which reaches 8px out for it,
    and the shadow (papirskygge.png) is the border-image of `::after` behind it,
    as ink only; no filter runs. A browser without mask-border keeps the filter."""
    edge = _block(_css(), PAPER_EDGE_QUERY)
    layer = _declarations(edge, ".paper-sheet::before")
    for declaration in (
        "inset: -8px;",
        "border-radius: 0;",
        "filter: none;",
        '-webkit-mask-box-image: url("../img/papirkant.png") 72 fill / 24px round;',
        'mask-border: url("../img/papirkant.png") 72 fill / 24px round;',
    ):
        assert declaration in layer, declaration
    shadow = _declarations(edge, ".paper-sheet::after")
    for declaration in (
        'content: "";',
        "inset: 0;",
        "z-index: -2;",
        'border-image: url("../img/papirskygge.png") 72 / 36px / 20px round;',
    ):
        assert declaration in shadow, declaration
    # A dialog scrolls at its own edge: its layer stays inside, only the mask reaches out.
    dialog_css = (STATIC_DIR / "css" / "guest-dialog.css").read_text(encoding="utf-8")
    dialog = _declarations(_block(dialog_css, PAPER_EDGE_QUERY), "dialog.guest-dialog::before")
    for declaration in ("inset: 0;", "mask-border-outset: 8px;"):
        assert declaration in dialog, declaration
    forced = _block(_css(), FORCED_COLORS_QUERY)
    assert "mask-border: none;" in _declarations(forced, ".paper-sheet::before")
    assert "content: none;" in _declarations(forced, ".paper-sheet::after")


def test_paper_edge_pictures_match_their_slices():
    """The nine-slice numbers above fit the pictures tools/paper_edge.py makes:
    the outline at 3 px per CSS px (8 out and 16 in, 24px = 72), the shadow at
    2 (20 out and 16 in, 36px = 72), each around 360px of repeating edge across
    and 72px down (so a 64px sheet's side is not squeezed, 2026-12-13)."""
    tool = (BASE_DIR / "tools" / "paper_edge.py").read_text(encoding="utf-8")
    for constant in (
        "ACROSS = 360",
        "DOWN = 72",
        "INSIDE = 16",
        "MASK_OUT = 8",
        "SHADOW_OUT = 20",
        "MASK_SCALE = 3",
        "SHADOW_SCALE = 2",
    ):
        assert constant in tool, constant
    for name, corner, scale in (("papirkant.png", 24, 3), ("papirskygge.png", 36, 2)):
        header = (STATIC_DIR / "img" / name).read_bytes()[16:24]
        size = ((360 + 2 * corner) * scale, (72 + 2 * corner) * scale)
        assert struct.unpack(">II", header) == size, name


def test_page_has_the_green_paper_tile():
    """UX-DR3, DESIGN.md components.page (round two, R1): the page-green paper
    tile over flat page-green, drawn as it is, with no blend mode."""
    body = _declarations(_css(), "body")
    assert "background-color: var(--color-page-green);" in body
    assert "background-image: var(--paper-green);" in body
    assert "background-blend-mode" not in body


def test_the_page_tile_is_filled_with_the_page_green_token():
    """Round two, R1: the tile has page-green baked in as its fill, so the fill
    and the token cannot drift apart; its noise is added as grey * k3 + k4 with
    k4 = -k3 / 2, so mid-grey noise adds nothing; and it is an inline SVG without
    `;`, like the sheet textures."""
    value = ROOT["paper-green"]
    assert value.startswith('url("data:image/svg+xml,<svg ')
    assert ";" not in value
    fill = re.search(r"<rect [^>]*fill='%23([0-9A-Fa-f]{6})'", value).group(1)
    assert f"#{fill}".upper() == DESIGN["colors"]["page-green"].upper()
    assert f"#{fill}".upper() == ROOT["color-page-green"].upper()
    last = re.findall(r"<feComposite in='SourceGraphic'[^>]*/>", value)
    assert len(last) == 1
    k3 = float(re.search(r"k3='([-\d.]+)'", last[0]).group(1))
    k4 = float(re.search(r"k4='([-\d.]+)'", last[0]).group(1))
    assert k4 == pytest.approx(-k3 / 2)
    assert "grain-green" not in _css()


@pytest.mark.parametrize("name", TEXTURES)
def test_texture_keeps_the_average_colour(name):
    """UX-DR3, DESIGN.md > Paper texture: each texture is an inline SVG data-URI
    without `;utf8` (the parser splits on `;`) whose colour matrix maps the noise
    around mid-grey (offset + slope / 2 = 0.5 per channel), so `overlay` leaves
    the average colour and the measured contrast unchanged."""
    value = ROOT[name]
    assert value.startswith('url("data:image/svg+xml,<svg ')
    assert ";" not in value
    matrix = [float(number) for number in re.search(r"values='([^']+)'", value).group(1).split()]
    for row in range(3):
        coefficients = matrix[row * 5 : row * 5 + 5]
        assert sum(coefficients[:4]) / 2 + coefficients[4] == pytest.approx(0.5), (name, row)


def test_forced_colours_keep_outlines_rules_and_focus():
    """UX-DR53: under forced colours the buttons keep an outline, cream surfaces an
    edge and the focus ring a system colour; the notice rule is `currentColor`."""
    css = _css()
    forced = _block(css, FORCED_COLORS_QUERY)
    assert "border-color: ButtonText;" in forced
    assert "--focus-color: CanvasText;" in forced
    assert "border: 1px solid CanvasText;" in forced
    assert "border-left: 4px solid currentColor;" in _declarations(css, ".notice")


def test_forced_colours_give_the_sheet_a_border_and_drop_the_texture():
    """UX-DR53, DESIGN.md > Elevation & Depth: the sheet becomes a flat panel with a
    1px CanvasText border and its focus ring a system colour; the page and the
    sheet layer lose texture and filter."""
    forced = _block(_css(), FORCED_COLORS_QUERY)
    assert "border: 1px solid CanvasText;" in _bodies(forced, ".paper-sheet")
    assert "--focus-color: CanvasText;" in _bodies(forced, ".paper-sheet")
    for selector in ("body", ".paper-sheet::before"):
        assert "background-image: none;" in _bodies(forced, selector), selector
    assert "filter: none;" in _bodies(forced, ".paper-sheet::before")


def test_early_sheet_summary_is_a_large_still_target_with_a_chevron():
    """Round five, DESIGN.md early-sheet: the «komme tidligere» summary is at
    least 48px tall with the browser marker hidden, its chevron is two borders
    in currentColor that only turns when the sheet is open (no transition or
    animation), and under forced colours the chevron is CanvasText."""
    css = _css()
    outside = _without_block(css, FORCED_COLORS_QUERY)
    summary = _bodies(outside, ".early-sheet > summary")
    assert "min-height: 48px;" in summary
    assert "list-style: none;" in summary
    assert "font-style: italic;" in summary
    assert "display: none;" in _bodies(outside, ".early-sheet > summary::-webkit-details-marker")
    chevron = _bodies(outside, ".early-sheet > summary::after")
    assert "border-right: 2px solid currentColor;" in chevron
    assert "rotate(45deg)" in chevron
    assert "rotate(-135deg)" in _bodies(outside, ".early-sheet[open] > summary::after")
    early = "".join(
        body
        for rule, body in _rules(css)
        if any("early-sheet" in part for part in _selector_parts(rule))
    )
    assert "transition" not in early
    assert "animation" not in early
    forced = _block(css, FORCED_COLORS_QUERY)
    assert "border-color: CanvasText;" in _bodies(forced, ".early-sheet > summary::after")


def test_column_gutters_narrow_with_the_tokens():
    """UX-DR30, NFR-5, DESIGN.md > Grid and gutters: one centred column of at most
    content-max with the gutter; 16.25 to 21.25em (260 to 340px at the default text
    size) uses the small-phone gutter, and below 16.25em the narrow gutter, for the
    column and the G1 sheet's padding."""
    css = _css()
    column = _declarations(css, ".column")
    assert "max-width: var(--space-content-max);" in column
    assert "margin-inline: auto;" in column
    assert "padding-inline: var(--space-gutter);" in column
    small = _block(css, SMALL_PHONE_QUERY)
    assert "padding-inline: var(--space-gutter-small-phone);" in _bodies(small, ".column")
    narrow = _block(css, NARROW_QUERY)
    assert "padding-inline: var(--space-gutter-narrow);" in _bodies(narrow, ".column")
    sheet = _bodies(narrow, ".private-invitation__sheet")
    assert "padding-inline: var(--space-gutter-narrow);" in sheet


# The guest pages of Story 1.5: nav bar, hero, narrow widths, forced colours


def test_sticky_nav_and_scroll_padding_only_on_tall_and_wide_enough_screens():
    """UX-DR6, NFR-5, EXPERIENCE.md > Accessibility Floor: the nav bar sticks and
    `html` gets the scroll padding (bar height + scroll gap) only inside the
    400px-tall, 20em-wide query (em, so a larger default text size that wraps
    the rem-sized nav words also unsticks the bar); nowhere else, and no
    scroll-margin on #svar, which would add up with the padding. The one
    scroll margin is on the status block's heading `#status` (Story 2.8): it
    equals the sheet's top padding, so the sheet's edge shows below the bar. The
    stylesheet is read without its comments, so a comment may mention these words."""
    css = _css()
    status_margin = "#status {\n  scroll-margin-top: 26px;\n}"
    assert css.count(status_margin) == 1
    assert "padding: 26px 22px 24px;" in _bodies(css, ".rsvp")
    css = css.replace(status_margin, "")
    assert "/*" not in css
    sticky = _block(css, STICKY_QUERY)
    assert "position: sticky;" in _bodies(sticky, ".nav-bar")
    assert "top: 0;" in _bodies(sticky, ".nav-bar")
    padding = "scroll-padding-top: calc(var(--space-nav-height) + var(--space-scroll-gap));"
    assert padding in _bodies(sticky, "html")
    outside = _without_block(css, STICKY_QUERY)
    for forbidden in ("sticky", "scroll-padding", "scroll-margin"):
        assert forbidden not in outside, forbidden
    assert "scroll-margin" not in sticky


def test_cream_hairlines_share_one_property_equal_to_the_token():
    """UX-DR1, DESIGN.md nav-bar, details-section, info-page-title: the see-through
    cream hairlines all use `--rgb-cream-on-green`, which is cream-on-green as an
    RGB triplet; the triplet is written nowhere else."""
    css = _css()
    hex_value = ROOT["color-cream-on-green"].removeprefix("#")
    triplet = ", ".join(str(int(hex_value[i : i + 2], 16)) for i in (0, 2, 4))
    assert ROOT["rgb-cream-on-green"] == triplet
    assert css.count(triplet) == 1
    rule = "border-bottom: 1px solid rgba(var(--rgb-cream-on-green), 0.5);"
    for selector in (".details__heading", ".info-page__title"):
        assert rule in _declarations(css, selector), selector


def test_nav_bar_values_follow_design():
    """UX-DR6, UX-DR11, DESIGN.md components.nav-bar, nav-words, nav-svar: flat
    nav-green, 64px, padding 8/12/8/16, the cream hairline, above the content;
    words 20px apart and at least 44px tall; «Svar» on the walnut plaque
    (round three, see the next test), at least 44px tall; the current page's
    word underlined 2px (round two, R3, decision 9)."""
    css = _css()
    bar = _declarations(css, ".nav-bar")
    for declaration in (
        "background-color: var(--color-nav-green);",
        "box-shadow: 0 1px 0 rgba(var(--rgb-cream-on-green), 0.22);",
        "z-index: 3;",
    ):
        assert declaration in bar, declaration
    assert "background-image" not in bar
    inner = _declarations(css, ".nav-bar__inner")
    assert "min-height: var(--space-nav-height);" in inner
    assert "padding: 8px 12px 8px 16px;" in inner
    words = _declarations(css, ".nav-bar__words")
    assert DESIGN["components"]["nav-words"]["gap"].startswith("20px")
    assert "gap: 0 20px;" in words
    assert "font-size: var(--font-size-nav-words);" in words
    assert "min-height: var(--space-target-min);" in _declarations(css, ".nav-bar__words a")
    current = _declarations(css, '.nav-bar__words a[aria-current="page"]')
    assert "text-decoration-thickness: 2px;" in current
    svar = _declarations(css, ".nav-bar__svar")
    for declaration in (
        "min-height: var(--space-target-min);",
        "padding: 0 15px;",
        "font-size: var(--font-size-nav-button);",
    ):
        assert declaration in svar, declaration
    narrower = _block(css, "@media (max-width: 23.9987em)")
    assert "padding: 0 7px;" in _bodies(narrower, ".nav-bar__svar")
    assert "treplate" not in css


def test_wood_plaque_on_the_nav_svar_and_the_bottom_sheet_primary_button():
    """Round three, DESIGN.md nav-svar and wood-button: the walnut plaque is a
    border-image with only its leaf ends sliced (44px of the file, 18px on the
    page), cream text with a soft shadow, no border colour, the wood colour under
    the middle as a fallback; the secondary button keeps its own look; forced
    colours drop the image for a ButtonText border. Round five 2a: the form
    steps' forward button («Fortsett», «Se over svarene») is wood too. Round
    four: the nav «Svar» has its own taller plaque with 15px ends, and its
    padding keeps it as wide as before (15 + 15, 15 + 7 and 15 + 3px a side for
    18 + 12, 18 + 4 and 18 + 0)."""
    css = _css()
    nav = _declarations(css, ".nav-bar__svar")
    assert "border-width: 0 15px;" in nav
    assert 'border-image: url("../img/treknapp-nav.png") 0 44 fill / 0 15px stretch;' in nav
    assert "padding: 0 15px;" in nav
    narrower = _bodies(_block(css, "@media (max-width: 23.9987em)"), ".nav-bar__svar")
    assert "padding: 0 7px;" in narrower
    assert "padding: 0 3px;" in _bodies(_block(css, SMALL_PHONE_QUERY), ".nav-bar__svar")
    # Round five 2a: the form steps' «Fortsett» and «Se over svarene» too, scoped
    # to the form sheet, so `.button` itself stays dark green.
    for selector in (
        ".nav-bar__svar",
        ".rsvp .button:not(.button--secondary)",
        ".form-sheet .button--wood",
    ):
        wood = _bodies(css, selector)
        for declaration in (
            "border: solid transparent;",
            "border-width: 0 18px;",
            'border-image: url("../img/treknapp.png") 0 44 fill / 0 18px stretch;',
            "background: var(--color-wood) padding-box;",
            "color: var(--color-cream-on-green);",
            "text-shadow: 0 1px 2px rgba(0, 0, 0, 0.6);",
        ):
            assert declaration in wood, (selector, declaration)
        forced = _bodies(_block(css, FORCED_COLORS_QUERY), selector)
        assert "border: 1px solid ButtonText;" in forced, selector
        assert "border-image: none;" in forced, selector
    assert "treknapp" not in _bodies(css, ".button")
    assert "treknapp" not in _bodies(css, ".button--secondary")
    assert "background-color: var(--color-green-dark);" in _bodies(css, ".button")


def test_footer_band_is_a_carved_wood_sign():
    """Round three, DESIGN.md footer-band: one grain surface laid once with
    `cover` (never repeated), the moulded edge as a 7px border-image, the four
    carved-leaf corners at 36px (64px until round four, when their own moulding
    went); from 48em a centred sign at most 640px wide with a soft shadow; forced
    colours drop the wood for a CanvasText border."""
    css = _css()
    footer = _declarations(css, ".footer-band")
    for declaration in (
        "border: 7px solid transparent;",
        'border-image: url("../img/treskilt-kant.png") 14 / 7px stretch;',
        'url("../img/treskilt-oppe-venstre.png") left top / 36px no-repeat,',
        'url("../img/treskilt-oppe-hoyre.png") right top / 36px no-repeat,',
        'url("../img/treskilt-nede-venstre.png") left bottom / 36px no-repeat,',
        'url("../img/treskilt-nede-hoyre.png") right bottom / 36px no-repeat,',
        'var(--color-wood) url("../img/treskilt.jpg") center / cover no-repeat;',
        "color: var(--color-cream-on-green);",
        "text-shadow: 0 1px 2px rgba(0, 0, 0, 0.6);",
    ):
        assert declaration in footer, declaration
    assert "repeat-x" not in footer
    assert "repeat-y" not in footer
    wide = _block(css, "@media (min-width: 48em) {\n  .footer-band")
    for declaration in ("max-width: 640px;", "margin: 0 auto 40px;"):
        assert declaration in _bodies(wide, ".footer-band"), declaration
    forced = _bodies(_block(css, FORCED_COLORS_QUERY), ".footer-band")
    for declaration in (
        "border: 1px solid CanvasText;",
        "border-image: none;",
        "background-image: none;",
    ):
        assert declaration in forced, declaration


def test_small_phones_get_the_tighter_nav_and_hero_padding():
    """UX-DR30, DESIGN.md > First-screen budget: below 340px the bar's padding,
    word gap and «Svar» shrink so it stays one line at 320px, and the hero takes
    the small-phone padding; below 260px the hero and RSVP sheets take the narrow
    gutter, and below 300px a topic row stacks."""
    css = _css()
    small = _block(css, SMALL_PHONE_QUERY)
    assert "padding: 8px 10px 8px 12px;" in _bodies(small, ".nav-bar__inner")
    assert "gap: 0 8px;" in _bodies(small, ".nav-bar__words")
    assert "gap: 4px;" in _bodies(small, ".nav-bar__inner")
    assert "padding: 0 3px;" in _bodies(small, ".nav-bar__svar")
    hero_small = "padding-inline: var(--space-hero-padding-inline-small-phone);"
    assert hero_small in _bodies(small, ".hero")
    narrow = _block(css, NARROW_QUERY)
    for sheet in (".hero", ".rsvp"):
        assert "padding-inline: var(--space-gutter-narrow);" in _bodies(narrow, sheet), sheet
    assert "flex-direction: column;" in _bodies(_block(css, STACK_QUERY), ".topic-row")
    # The narrow query comes last, so it wins over the small-phone hero padding.
    assert css.index(NARROW_QUERY) > css.index(SMALL_PHONE_QUERY)


def test_names_stack_by_container_query_and_never_shrink():
    """UX-DR7, DESIGN.md > Typography (names wrap, never shrink): the hero is an
    inline-size container, and where it is narrower than 13.7em (274px at 20px)
    the three name spans become blocks; the query sets no font size."""
    css = _css()
    assert "container-type: inline-size;" in _declarations(css, ".hero")
    stacked = _block(css, NAMES_QUERY)
    assert "display: block;" in _bodies(stacked, ".hero__names > span")
    assert "font-size" not in stacked
    assert "font" not in _declarations(css, ".hero__names > span")
    assert "nowrap" not in _bodies(css, ".hero__names")


def test_forced_colours_drop_the_illustration_blend_and_edge_the_nav():
    """UX-DR53, EXPERIENCE.md > Accessibility Floor: under forced colours the
    illustration is not blended, and the nav bar keeps a visible lower edge."""
    css = _css()
    assert "mix-blend-mode: darken;" in _declarations(css, ".hero__illustration")
    forced = _block(css, FORCED_COLORS_QUERY)
    assert "mix-blend-mode: normal;" in _bodies(forced, ".hero__illustration")
    assert "border-bottom: 1px solid CanvasText;" in _bodies(forced, ".nav-bar")


def test_rsvp_jump_target_draws_no_ring_but_keeps_its_outline_rule():
    """NFR-5, Story 1.5: #svar takes focus only from a link (tabindex -1), so its
    ring is transparent rather than removed (never `outline: none`)."""
    assert "outline-color: transparent;" in _declarations(_css(), "#svar:focus")


# The info pages' content of Story 1.6: jump links, info sheet, story sheet


def test_jump_links_are_small_caps_44px_and_not_underlined():
    """UX-DR12, NFR-5, DESIGN.md components.jump-links, typography.jump-links:
    centred lists without bullets 10px under the title; each link at least
    44px tall, in small capitals with the jump-links type tokens and no
    underline; the dot is padded 5px on each side and the nav has no inline
    margin, so the widest line fits at 360px with the self-hosted font."""
    css = _css()
    assert "margin: 10px 0 0;" in _declarations(css, ".jump-links")
    lists = _declarations(css, ".jump-links ul")
    for declaration in (
        "display: flex;",
        "flex-wrap: wrap;",
        "justify-content: center;",
        "list-style: none;",
        "padding: 0;",
    ):
        assert declaration in lists, declaration
    link = _declarations(css, ".jump-links a")
    for declaration in (
        "min-height: var(--space-target-min);",
        "font-size: var(--font-size-jump-links);",
        "line-height: var(--line-height-jump-links);",
        "letter-spacing: var(--letter-spacing-jump-links);",
        "font-variant-caps: all-small-caps;",
        "text-decoration: none;",
    ):
        assert declaration in link, declaration
    assert ROOT["letter-spacing-jump-links"] == DESIGN["typography"]["jump-links"]["letterSpacing"]
    assert "padding: 0 5px;" in _declarations(css, ".jump-links__dot")
    item = _declarations(css, ".jump-links li")
    assert "display: flex;" in item
    assert "content:" not in item


def test_jump_links_stack_without_dots_where_the_widest_line_stops_fitting():
    """UX-DR12, UX-DR30, NFR-5, Story 1.6: below 22.5em (360px at the default
    text size; the widest line needs about 352px with the gutters) each jump
    link takes its own line and the dots are hidden, so a dot never starts a
    line; the query is in em so it follows a larger text size, and nothing
    else sets the jump links' direction or hides the dots. Below 260px the
    info and story sheets take the narrow gutter as their inline padding."""
    css = _css()
    stack = _block(css, JUMP_STACK_QUERY)
    assert "flex-direction: column;" in _bodies(stack, ".jump-links ul")
    assert "display: none;" in _bodies(stack, ".jump-links__dot")
    outside = _without_block(css, JUMP_STACK_QUERY)
    assert "display: none" not in _bodies(outside, ".jump-links__dot")
    assert "flex-direction" not in _bodies(outside, ".jump-links ul")
    narrow = _block(css, NARROW_QUERY)
    for sheet in (".info-sheet", ".story-sheet"):
        assert "padding-inline: var(--space-gutter-narrow);" in _bodies(narrow, sheet), sheet


def test_the_place_line_tightens_where_it_stops_fitting_a_small_phone():
    """MT-11 (Rikke's decisions 2026-12-05): «Hardingasete · Hardanger» keeps
    the design's 0.08em from 22.5em up and takes 0.05em below, so it stays on
    one line on a 320px phone; nothing else changes its spacing."""
    assert ROOT["letter-spacing-place-line"] == "0.08em"
    stack = _block(_css(), JUMP_STACK_QUERY)
    assert "letter-spacing: 0.05em;" in _bodies(stack, ".hero__place")
    outside = _without_block(_css(), JUMP_STACK_QUERY)
    assert "letter-spacing: var(--letter-spacing-place-line);" in _bodies(outside, ".hero__place")


def test_the_search_button_sits_beside_the_field_on_a_pc():
    """DW-102 (Rikke's decisions 2026-12-05): from 60em the guest search puts
    «Søk» beside the field at its natural width; below, the button keeps the
    full width every form button has on a phone."""
    css = _css()
    query = css.rindex("@media (min-width: 60em)", 0, css.index(".settings-form--search"))
    wide = _block(css[query:], "@media (min-width: 60em) {")
    assert "grid-template-columns: minmax(0, 1fr) auto;" in _bodies(wide, ".settings-form--search")
    assert "width: auto;" in _bodies(wide, ".settings-form--search .button")
    template = Path("dashboard/templates/dashboard/guest_search.html").read_text(encoding="utf-8")
    assert 'class="settings-form settings-form--search"' in template


def test_info_sheet_jump_target_draws_no_ring_but_keeps_its_outline_rule():
    """NFR-5, UX-DR12: an info sheet takes focus only from its jump link
    (tabindex -1), so like #svar its ring is transparent rather than removed."""
    assert "outline-color: transparent;" in _declarations(_css(), ".info-sheet:focus")


def test_info_sheet_values_follow_design():
    """UX-DR12, DESIGN.md components.info-sheet: 20px apart, padded 22/22/12;
    the italic heading has the ink hairline of DESIGN.md (ink at 35 %), 8px
    below the text; labels in the label weight; lists keep their bullets."""
    css = _css()
    sheet = _declarations(css, ".info-sheet")
    info = DESIGN["components"]["info-sheet"]
    assert f"margin-top: {info['gap']};" in sheet
    assert f"padding: {info['padding']};" in sheet
    heading = _declarations(css, ".info-sheet h2")
    assert "font-style: italic;" in heading
    assert "padding-bottom: 8px;" in heading
    assert "border-bottom: 1px solid rgba(var(--rgb-ink), 0.35);" in heading
    assert "1px rgba(59,55,47,.35)" in info["headingRule"]
    ink = ROOT["color-ink"].removeprefix("#")
    triplet = ", ".join(str(int(ink[i : i + 2], 16)) for i in (0, 2, 4))
    assert ROOT["rgb-ink"] == triplet
    assert _css().count(triplet) == 1
    assert "font-weight: var(--font-weight-label);" in _declarations(css, ".info-sheet strong")
    assert "padding-left: 22px;" in _declarations(css, ".info-sheet ul")


def test_lace_frame_is_220px_on_the_info_and_story_sheets():
    """UX-DR9, DESIGN.md lace-frame (back in round three): 220px, centred, 6px
    above and 14px below on an info sheet, 4px and 16px on the story sheet; the
    photo fills the lace's window as before round two (d9e035a); the church
    photo is shifted right as in the approved mockup."""
    css = _css()
    assert DESIGN["components"]["lace-frame"]["width"].startswith("220px")
    frame = _declarations(css, ".lace-frame")
    for declaration in ("width: 220px;", "margin: 6px auto 14px;", "aspect-ratio: 932 / 901;"):
        assert declaration in frame, declaration
    photo = _declarations(css, ".lace-frame__photo")
    for declaration in ("top: 5.3%;", "left: 5.2%;", "width: 89.6%;", "height: 89.4%;"):
        assert declaration in photo, declaration
    assert "margin: 4px auto 16px;" in _declarations(css, ".story-sheet .lace-frame")
    assert "object-position: 76% 50%;" in _declarations(css, ".lace-frame__photo--kirka")
    assert "photo-frame--info" not in css


def test_photo_frame_window_is_6_5_percent_in():
    """Round two, R8, DESIGN.md components.photo-frame: the oak frame is square,
    and the photo fills the window 6.5 % in from each side, under the frame."""
    css = _css()
    assert DESIGN["components"]["photo-frame"]["aspectRatio"] == "1"
    assert "aspect-ratio: 1;" in _declarations(css, ".photo-frame")
    photo = _declarations(css, ".photo-frame__photo")
    for declaration in ("top: 6.5%;", "left: 6.5%;", "width: 87%;", "height: 87%;"):
        assert declaration in photo, declaration


def test_hero_corners_lie_behind_the_text_and_grow_on_tall_screens():
    """Round two, R7, DESIGN.md components.hero-corner and Design Notes: the
    corner branches are absolutely placed a little past the sheet's edge, behind
    the text (z-index -1, never above it), 46 % of the sheet on short screens so
    they stay clear of the deadline line, and 57 % from 43.75em tall (larger in
    rounds three and four, measured clear of the text in MT-142 and MT-144: the
    largest size clear of «Se svaret» for an answered household, both corners
    alike by Rikke's choice);
    the front page clips them at the screen edge so nothing scrolls sideways."""
    css = _css()
    corner = _declarations(css, ".hero__corner")
    assert "position: absolute;" in corner
    assert "z-index: -1;" in corner
    assert "width: 46%;" in corner
    tall = _block(css, "@media (min-height: 43.75em)")
    assert "width: 57%;" in _bodies(tall, ".hero__corner")
    assert "top: -18px;" in _declarations(css, ".hero__corner--top")
    assert "left: -12px;" in _declarations(css, ".hero__corner--top")
    assert "bottom: -18px;" in _declarations(css, ".hero__corner--bottom")
    assert "right: -12px;" in _declarations(css, ".hero__corner--bottom")
    assert "overflow-x: clip;" in _declarations(css, ".front-page")
    assert ".hero__seal" not in css


def test_story_sheet_values_follow_design():
    """UX-DR14, DESIGN.md components.story-sheet: padded 22/22/18, 20px below
    the title; chapter lines italic in body size, 18px above and 4px below;
    the closing line italic and centred; the signature centred in the
    signature tokens."""
    css = _css()
    story = DESIGN["components"]["story-sheet"]
    sheet = _declarations(css, ".story-sheet")
    assert f"padding: {story['padding']};" in sheet
    assert "margin-top: 20px;" in sheet
    chapter = _declarations(css, ".story-sheet h2")
    for declaration in (
        "margin: 18px 0 4px;",
        "font-size: var(--font-size-body);",
        "line-height: var(--line-height-body);",
        "font-style: italic;",
    ):
        assert declaration in chapter, declaration
    assert "margin-top: 2px;" in _declarations(css, ".story-sheet h2:first-of-type")
    closing = _declarations(css, ".story-sheet .story-sheet__closing")
    for declaration in ("margin: 18px 4px 0;", "font-style: italic;", "text-align: center;"):
        assert declaration in closing, declaration
    signature = _declarations(css, ".story-sheet .story-sheet__signature")
    for declaration in (
        "margin: 18px 0 2px;",
        "font-family: var(--font-script);",
        "font-size: var(--font-size-signature);",
        "line-height: var(--line-height-signature);",
        "text-align: center;",
    ):
        assert declaration in signature, declaration


# The programme of Story 1.7: voluntary line, timeline, icons, «Godt å vite»


def test_voluntary_line_and_date_line_follow_design():
    """UX-DR13, DESIGN.md components.voluntary-line: italic, centred, 6px 10px 0
    under the jump links, with the mockup's line height; the day sheet's date
    line italic, 4px up into the heading's space and 6px above the timeline,
    named with `.programme-day` so it outranks the info sheet's paragraphs."""
    css = _css()
    voluntary = _declarations(css, ".voluntary-line")
    margin = DESIGN["components"]["voluntary-line"]["margin"].split(",")[0]
    for declaration in (
        f"margin: {margin};",
        "font-style: italic;",
        "line-height: 1.35;",
        "text-align: center;",
    ):
        assert declaration in voluntary, declaration
    assert "italic, centred" in DESIGN["components"]["voluntary-line"]["typography"]
    date = _declarations(css, ".programme-day .programme-day__date")
    assert "margin: -4px 0 6px;" in date
    assert "font-style: italic;" in date


def test_programme_timeline_values_follow_design():
    """UX-DR13, DESIGN.md components.programme-timeline: a list without bullets
    with a 1px ink line at 45 % down the middle; events half the width,
    alternating right-aligned left of the line and left-aligned right of it,
    18px from it, each 36px up into the one before; a 6px ink dot on the line,
    level with the time; the time in the small size with lining, tabular
    figures and 0.04em spacing; the name italic at line height 1.25."""
    css = _css()
    timeline = DESIGN["components"]["programme-timeline"]
    assert timeline["line"].startswith("1px rgba(59,55,47,.45), centred")
    assert "18px from the line" in timeline["layout"]
    assert "36px" in timeline["layout"]
    assert timeline["dot"].startswith("6px circle in {colors.ink}")
    expected = {
        ".programme-day .programme-timeline": (
            "position: relative;",
            "margin: 8px 0 6px;",
            "padding: 0;",
            "list-style: none;",
        ),
        ".programme-day .programme-timeline::before": (
            'content: "";',
            "position: absolute;",
            "top: 6px;",
            "bottom: 6px;",
            "left: 50%;",
            "width: 1px;",
            "background: rgba(var(--rgb-ink), 0.45);",
        ),
        ".programme-day .programme-timeline li": (
            "position: relative;",
            "width: 50%;",
            "padding: 0 18px 0 0;",
            "text-align: right;",
        ),
        ".programme-day .programme-timeline li:nth-child(even)": (
            "margin-left: 50%;",
            "padding: 0 0 0 18px;",
            "text-align: left;",
        ),
        ".programme-day .programme-timeline li + li": ("margin-top: -36px;",),
        ".programme-day .programme-timeline li::after": (
            'content: "";',
            "position: absolute;",
            "top: calc(60px + 0.65 * var(--font-size-small) - 3px);",
            "right: -3px;",
            "width: 6px;",
            "height: 6px;",
            "border-radius: 50%;",
            "background: var(--color-ink);",
        ),
        ".programme-day .programme-timeline li:nth-child(even)::after": (
            "right: auto;",
            "left: -3px;",
        ),
        ".programme-day .programme-timeline__time": (
            "display: block;",
            "font-size: var(--font-size-small);",
            "line-height: 1.3;",
            "letter-spacing: 0.04em;",
            "font-variant-numeric: lining-nums tabular-nums;",
        ),
        ".programme-day .programme-timeline__name": (
            "display: block;",
            "font-style: italic;",
            "line-height: 1.25;",
        ),
    }
    outside = _without_block(_without_block(css, TIMELINE_QUERY), FORCED_COLORS_QUERY)
    for selector, declarations in expected.items():
        body = _declarations(outside, selector)
        for declaration in declarations:
            assert declaration in body, (selector, declaration)
    assert "0.04em" in timeline["time"]
    assert "line height 1.25" in timeline["name"]


def test_programme_icon_is_56px_above_the_time_on_the_line_side():
    """UX-DR13, DESIGN.md components.programme-icon: 56px, a block above the
    time with 4px below, on the line side, aligned with the text (right on the
    left-hand events, left on the right-hand ones), as in the approved mockup."""
    css = _css()
    assert DESIGN["components"]["programme-icon"]["size"] == "56px"
    icon = _declarations(css, ".programme-day .programme-timeline__icon")
    for declaration in ("display: block;", "width: 56px;", "height: 56px;"):
        assert declaration in icon, declaration
    assert "margin: 0 0 4px auto;" in icon
    even = ".programme-day .programme-timeline li:nth-child(even) .programme-timeline__icon"
    assert "margin: 0 auto 4px 0;" in _declarations(css, even)


def test_good_to_know_values_follow_design():
    """UX-DR13, DESIGN.md components.good-to-know: a 1px ink rule at 25 % above,
    14px above the rule and 10px below; the heading italic in body size; a
    bulleted list. Named with `.programme-day`, so it outranks the info
    sheet's lists."""
    css = _css()
    assert DESIGN["components"]["good-to-know"]["rule"].startswith(
        "1px rgba(59,55,47,.25) above, 14px above the rule, 10px below"
    )
    box = _declarations(css, ".programme-day .good-to-know")
    for declaration in (
        "margin: 14px 0 0;",
        "padding-top: 10px;",
        "border-top: 1px solid rgba(var(--rgb-ink), 0.25);",
    ):
        assert declaration in box, declaration
    heading = _declarations(css, ".programme-day .good-to-know h3")
    for declaration in (
        "margin: 0 0 4px;",
        "font-size: var(--font-size-body);",
        "line-height: var(--line-height-body);",
        "font-style: italic;",
    ):
        assert declaration in heading, declaration
    items = _declarations(css, ".programme-day .good-to-know ul")
    assert "margin: 0;" in items
    assert "padding-left: 20px;" in items
    assert "list-style" not in items
    assert "margin: 0 0 4px;" in _declarations(css, ".programme-day .good-to-know li")


def test_programme_timeline_turns_one_sided_below_260px():
    """UX-DR13, UX-DR30, NFR-5, DESIGN.md > Narrow widths: below 16.25em (260px
    at the default text size; in em so it follows a larger text size, like the
    jump links) the line moves to the left edge; every event, odd and even,
    sits right of it at full width, left-aligned, without the overlap, its icon
    on the left and its dot on the line. Since DW-29 the narrow gutters use the
    same em query, so the two share one block."""
    css = _css()
    narrow = _block(css, TIMELINE_QUERY)
    assert NARROW_QUERY == TIMELINE_QUERY
    assert css.count(TIMELINE_QUERY) == 1
    assert "left: 3px;" in _bodies(narrow, ".programme-day .programme-timeline::before")
    for item in (
        ".programme-day .programme-timeline li",
        ".programme-day .programme-timeline li:nth-child(even)",
    ):
        body = _bodies(narrow, item)
        for declaration in (
            "width: auto;",
            "margin-left: 0;",
            "padding: 0 0 0 18px;",
            "text-align: left;",
        ):
            assert declaration in body, (item, declaration)
    overlap = _bodies(narrow, ".programme-day .programme-timeline li + li")
    assert "margin-top: var(--space-3);" in overlap
    for icon in (
        ".programme-day .programme-timeline__icon",
        ".programme-day .programme-timeline li:nth-child(even) .programme-timeline__icon",
    ):
        assert "margin: 0 auto 4px 0;" in _bodies(narrow, icon), icon
    for dot in (
        ".programme-day .programme-timeline li::after",
        ".programme-day .programme-timeline li:nth-child(even)::after",
    ):
        body = _bodies(narrow, dot)
        assert "left: 0;" in body, dot
        assert "right: auto;" in body, dot


def test_forced_colours_draw_the_timeline_line_and_dots_in_canvas_text():
    """UX-DR53: the timeline's line and dots are shapes, so under forced colours
    they opt out of the system's repainting and are drawn in CanvasText."""
    css = _css()
    forced = _block(css, FORCED_COLORS_QUERY)
    for selector in (
        ".programme-day .programme-timeline::before",
        ".programme-day .programme-timeline li::after",
    ):
        body = _bodies(forced, selector)
        assert "forced-color-adjust: none;" in body, selector
        assert "background: CanvasText;" in body, selector


def test_imperial_script_only_for_the_names_and_the_signature():
    """UX-DR2, DESIGN.md > Typography: `var(--font-script)` is used by the hero
    names, the signature on Vår historie and «Du er invitert!» over the envelope
    (decision 1 of spec-konvolutt-og-nye-farger.md), nowhere else."""
    users = {rule for rule, body in _rules(_css()) if "var(--font-script)" in body}
    assert users == {
        ".display-names",
        ".story-sheet .story-sheet__signature",
        ".envelope-cover__title",
    }


def test_visually_hidden_utility_exists():
    """NFR-5: `.visually-hidden` keeps text for screen readers (the «Les mer»
    names) off the screen without `display: none`."""
    body = _declarations(_css(), ".visually-hidden")
    for declaration in (
        "position: absolute;",
        "width: 1px;",
        "height: 1px;",
        "overflow: hidden;",
        "clip-path: inset(50%);",
    ):
        assert declaration in body, declaration
    assert "display: none" not in body


# Base template


def test_base_template_declares_language_colour_scheme_and_local_css(
    assert_loads_only_own_host,
):
    """UX-DR1, NFR-5, AD-15: `lang="nb"`, light only, and the stylesheet from our own
    server; the only absolute address is our own host (the og:image, Story 1.4c)."""
    html = render_to_string("wedding/base.html", request=RequestFactory().get("/"))
    assert '<html lang="nb">' in html
    assert '<meta name="color-scheme" content="light only">' in html
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html
    assert '<link rel="stylesheet" href="/static/css/site.css">' in html
    assert_loads_only_own_host(html)


def test_base_template_holds_the_edge_filter_once_and_hidden():
    """UX-DR3: the edge-b3 filter is an inline SVG at the start of `<body>`, hidden
    from screen readers and zero-size by class, without xmlns (no `://` above)."""
    html = render_to_string("wedding/base.html")
    body = html[html.index("<body") :]
    assert body.count('<filter id="edge-b3"') == 1
    svg = re.search(r"<svg[^>]*>", body).group(0)
    assert 'class="paper-filters"' in svg
    assert 'aria-hidden="true"' in svg
    assert 'focusable="false"' in svg
    assert "xmlns" not in svg
    assert "display: none" not in _declarations(_css(), ".paper-filters")


# The notice include (UX-DR17): every row of the I/O matrix


class _NoticeParser(HTMLParser):
    """Collects the notice's root attributes, its icon's attributes and its text."""

    def __init__(self):
        super().__init__()
        self.root: dict[str, str | None] | None = None
        self.icon: dict[str, str | None] | None = None
        self.paths: list[str] = []
        self.text_parts: list[str] = []
        self._in_text = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "div" and self.root is None:
            self.root = attributes
        elif tag == "svg":
            self.icon = attributes
        elif tag == "path":
            self.paths.append(attributes.get("d") or "")
        elif tag == "p":
            self._in_text = True

    def handle_endtag(self, tag):
        if tag == "p":
            self._in_text = False

    def handle_data(self, data):
        if self._in_text:
            self.text_parts.append(data)

    @property
    def text(self) -> str:
        return " ".join("".join(self.text_parts).split())


def _notice(variant: str, text: str = "Prøv igjen.", **context) -> _NoticeParser:
    html = render_to_string(
        "wedding/components/notice.html", {"variant": variant, "text": text, **context}
    )
    parser = _NoticeParser()
    parser.feed(html)
    return parser


@pytest.mark.parametrize("variant", ["success", "warning", "error", "info"])
def test_notice_at_load_is_not_a_live_region(variant):
    """UX-DR17: a notice present at page load has no `role` and no `aria-live`."""
    notice = _notice(variant)
    assert notice.root is not None
    assert "role" not in notice.root
    assert "aria-live" not in notice.root
    assert notice.root["class"] == f"notice notice--{variant}"


def test_error_notice_has_triangle_icon_and_prefix():
    """UX-DR17: error = triangle «!» icon, 4px rule (class) and «Feil:» first."""
    notice = _notice("error", "Velg «Kommer» eller «Kommer ikke» for bestemor.")
    assert ICON_MARKS["error"] in notice.paths
    assert notice.text == "Feil: Velg «Kommer» eller «Kommer ikke» for bestemor."


@pytest.mark.parametrize("variant", ["success", "warning", "error", "info"])
def test_each_variant_has_its_own_hidden_icon(variant):
    """UX-DR17: a 22px SVG icon per variant, hidden from screen readers; its shape is
    the variant's own, so state never depends on colour (WCAG 1.4.1)."""
    notice = _notice(variant)
    assert notice.icon is not None
    assert notice.icon["aria-hidden"] == "true"
    assert notice.icon["focusable"] == "false"
    marks = {name for name, mark in ICON_MARKS.items() if mark in notice.paths}
    assert marks == {variant}


@pytest.mark.parametrize(
    ("variant", "expected"),
    [
        ("error", "Feil: Prøv igjen."),
        ("warning", "Obs: Prøv igjen."),
        ("success", "Prøv igjen."),
        ("info", "Prøv igjen."),
    ],
)
def test_only_error_and_warning_get_a_prefix(variant, expected):
    """UX-DR17: «Feil:» and «Obs:» only; info and success have no prefix."""
    assert _notice(variant).text == expected


@pytest.mark.parametrize(
    ("variant", "role"),
    [("error", "alert"), ("warning", "status"), ("success", "status"), ("info", "status")],
)
def test_notice_added_later_is_a_live_region(variant, role):
    """UX-DR17: `live=True` makes a live region: errors assertive, the others polite."""
    assert _notice(variant, live=True).root["role"] == role


def test_unknown_variant_renders_as_info():
    """UX-DR17: an unknown variant falls back to info, with no prefix."""
    notice = _notice("oops")
    assert notice.root["class"] == "notice notice--info"
    assert ICON_MARKS["info"] in notice.paths
    assert notice.text == "Prøv igjen."
    assert "role" not in notice.root


def test_notice_text_is_escaped():
    """NFR-4: text passed to the notice is escaped, never rendered as HTML."""
    html = render_to_string(
        "wedding/components/notice.html", {"variant": "info", "text": "<b>Hei</b>"}
    )
    assert "&lt;b&gt;Hei&lt;/b&gt;" in html


# The style sample /stil/ (Rikke's decision, 2026-11-18)


def test_style_sample_shows_every_button_and_notice_locally(client, assert_loads_only_own_host):
    """UX-DR1, UX-DR15, UX-DR17, UX-DR54: `/stil/` renders on the base template with
    the four buttons, the four notices and a jump link for the motion check (MT-3)."""
    response = client.get("/stil/")
    assert response.status_code == 200
    page = response.content.decode()
    link = '<link rel="stylesheet" href="/static/css/style-sample.css">'
    assert link in page
    assert page.index(link) < page.index("</head>")
    assert "wedding/base.html" in [template.name for template in response.templates]
    html = response.content.decode()
    for button in (
        'class="button"',
        "button--secondary",
        "button--destructive",
        "button--on-green",
    ):
        assert button in html
    for variant in ("success", "warning", "error", "info"):
        assert f"notice notice--{variant}" in html
    assert "Obs: Svaret er ikke sendt ennå." in " ".join(html.split())
    assert 'href="#varsler"' in html
    assert 'id="varsler"' in html
    assert_loads_only_own_host(html)


def test_style_sample_swatches_follow_design():
    """UX-DR1: the swatch list is DESIGN.md's colour keys in frontmatter order, and
    every swatch has a chip rule painted with its own token."""
    assert list(COLOUR_TOKENS) == list(DESIGN["colors"])
    sample_css = _css(STATIC_DIR / "css" / "style-sample.css")
    for token in COLOUR_TOKENS:
        body = _bodies(sample_css, f".sample__chip--{token}")
        assert f"background-color: var(--color-{token});" in body, token


def test_style_sample_shows_a_paper_sheet(client):
    """UX-DR3, spec 1.4b: `/stil/` has a `.paper-sheet` sample with a link and the
    outlined button, so ink text and the focus ring can be compared with
    `.surface-cream` in a browser (CSS rules: the sharing test above)."""
    html = client.get("/stil/").content.decode()
    sample = html[html.index('class="paper-sheet') :]
    sample = sample[: sample.index("</section>")]
    assert "<a href=" in sample
    assert "button--on-green" in sample


def test_style_sample_does_not_exist_in_production(client, production_urls):
    """Rikke's decision, 2026-11-18: with `APP_ENV=production` the URLconf has no
    `/stil/`; the path is then read as a link code and shows G1 with 404 (FR-5)."""
    response = client.get("/stil/")
    assert "style_sample" not in [pattern.name for pattern in production_urls]
    assert response.status_code == 404
    page = response.content.decode()
    assert "Dette er en privat invitasjon" in page
    assert "Stilprøve" not in page
    assert "guests/private_invitation.html" in [template.name for template in response.templates]


# Pretest polish, part 1 (DW-93, DW-97, DW-99, DW-100)


def test_a_long_word_breaks_inside_a_button():
    """NFR-5, DW-93: at 180 CSS px «Oppdater betalingsopplysningene» stays inside its
    button; `anywhere` (unlike the body's `break-word`) lowers the minimum width."""
    assert "overflow-wrap: anywhere;" in _declarations(_css(), ".button")


def test_body_text_avoids_one_word_last_lines():
    """DW-99: `text-wrap: pretty` on running text; headings keep `balance`."""
    for part in ("p", "li", "dt", "dd"):
        assert "text-wrap: pretty;" in _bodies(_css(), part), part


def test_the_admin_nav_follows_the_wide_list_pages():
    """DW-97: at ≥ 60em the nav and the read-only line start where the 72rem
    Gjester/Betalinger page starts."""
    wide = _block(_css(), "@media (min-width: 60em)")
    rule = ".admin-page:has(.admin-main--wide-list) :is(.admin-nav__inner, .admin-readonly)"
    assert "max-width: 72rem;" in _declarations(wide, rule)
    assert "max-width: 72rem;" in _declarations(wide, ".admin-main--wide-list")


def test_style_sample_shows_the_form_admin_and_dialog_components(client):
    """DW-100: `/stil/` also shows the text field (with and without an error), the
    choice control, the admin panel with both status tags and the two dialogs."""
    html = client.get("/stil/").content.decode()
    for marker in (
        'class="text-field__input"',
        'class="text-field text-field--error"',
        'class="field-error"',
        'class="choice"',
        'type="radio"',
        'type="checkbox"',
        'class="admin-panel',
        'class="status-tag"',
        "status-tag status-tag--error",
        'class="admin-panel settings-confirm sample__dialog"',
        'class="guest-dialog paper-sheet sample__dialog"',
        "/static/css/guest-dialog.css",
    ):
        assert marker in html, marker


# Pretest polish, part 2 (DW-27, DW-81)


def test_programme_icons_stand_on_a_white_circle_in_forced_colours():
    """DW-27, DESIGN.md programme-icon (Rikke, 2026-11-21): on a dark contrast theme
    the dark icons keep a white circle behind them."""
    forced = _block(_css(), "@media (forced-colors: active)")
    body = _declarations(forced, ".programme-day .programme-timeline__icon")
    for declaration in (
        "forced-color-adjust: none;",
        "padding: var(--space-1);",
        "border-radius: 50%;",
        "background-color: #fff;",
    ):
        assert declaration in body, declaration


def test_the_household_row_a_link_lands_on_is_marked():
    """DW-81: `:target` on the phone list and `.is-target` on the PC table get the
    same bar and surface; forced colours get an outline instead of the shadow."""
    css = _css()
    assert "background-color: var(--color-field-surface);" in _bodies(css, ".guest-list li:target")
    assert "background-color: var(--color-field-surface);" in _bodies(
        css, ".admin-desktop-table tr.is-target > *"
    )
    bar = "box-shadow: inset 4px 0 0 var(--color-green-dark);"
    assert bar in _bodies(css, ".admin-desktop-table tr.is-target > :first-child")
    forced = _block(css, "@media (forced-colors: active)")
    assert "outline: 2px solid Highlight;" in _bodies(forced, ".guest-list li:target")
    assert "outline: 2px solid Highlight;" in _bodies(forced, ".admin-desktop-table tr.is-target")


def test_admin_notices_on_the_page_stand_on_cream():
    """DESIGN.md Notice («on cream»): a notice placed straight in the admin main column
    gets the panel cream behind it, so the state colour keeps its contrast."""
    body = _declarations(_css(), ".admin-main > .notice")
    assert "background-color: var(--color-panel-cream);" in body
    assert "--focus-color" not in body  # the ring stands on the green


def test_rsvp_form_spacing_uses_the_tokens():
    """DW-34: the RSVP form's 4px spacing is `--space-1`, not a raw value."""
    css = _css()
    assert "margin-top: var(--space-1);" in _declarations(css, ".respondent")
    assert "padding: var(--space-1) 0;" in _declarations(css, ".choice")
    assert "margin-bottom: var(--space-1);" in _declarations(css, ".text-field__label")


def test_a_long_greeting_stays_on_one_line_on_a_small_phone():
    """Family user test 2026-12-06, review: «Kjære Arild, Marie, Filippa og Leone»
    needs 277px of the 276px hero box at 320px, so below 21.25em the greeting gets
    slightly tighter letter spacing and the hero still ends above the fold (MT-11)."""
    small = _block(_css(), SMALL_PHONE_QUERY)
    assert "letter-spacing: -0.01em;" in _declarations(small, ".hero__greeting")
