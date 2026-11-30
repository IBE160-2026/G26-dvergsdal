"""Every CSS variable the stylesheets use is defined somewhere (Story 4.5 follow-up).

A `var(--x)` with no definition makes the whole declaration invalid at computed
time, so `background: var(--color-cream)` left the settings confirmation dialog
transparent: dark text on the dark backdrop, unreadable on an iPhone. No browser
test noticed, because the page still loaded and the text was in the DOM.
"""

import re
from pathlib import Path

CSS_DIR = Path(__file__).resolve().parent.parent / "static" / "css"


def read_css() -> str:
    text = "\n".join(path.read_text(encoding="utf-8") for path in sorted(CSS_DIR.glob("*.css")))
    return re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)


def test_every_css_variable_in_use_is_defined():
    css = read_css()
    defined = set(re.findall(r"(--[\w-]+)\s*:", css))
    # A use with a fallback, `var(--x, value)`, is safe without a definition.
    used = set(re.findall(r"var\((--[\w-]+)\s*\)", css))
    assert sorted(used - defined) == []
