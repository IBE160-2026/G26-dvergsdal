"""Draw the link-preview image: the closed envelope (part C of the envelope spec).

The link preview (`og:image`, Story 1.4c, FR-4, AD-15) is the green envelope
with the bronze seal, closed, filling the whole 1000 x 525 picture with no
background around it (Rikke, 2026-12-13: «skal bare være kovloutten. Den skal
fylle hele uten bakgrunn»). It is drawn from the guest page's own envelope, so
the two never drift apart: the paper filter and the three drawings (the
inside, the front and the closed flap) are read from
guests/templates/guests/includes/envelope.html, and the seal is cut from Rikke's
picture 17 by tools/prepare_images.py's own `cut_out_seal`, larger than the
page's segl.png, so it stays sharp at this size. The drawings stretch to the
picture (`preserveAspectRatio="none"`, as on the page); the seal stays round,
on the flap's tip, at the page's share of the envelope's height.

Every address shows this one picture, so it names nobody and carries no date
or place. The seal's R&V is the same for every guest; Rikke chose to keep it
(option A, 2026-12-13). No page loads it; only apps that build a link preview
fetch it.

Run from the repo root (it needs Playwright's Chromium or Microsoft Edge):

    uvx --with playwright==1.66.0 --with pillow==13.0.0 python -I tools/link_preview.py
"""

import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))  # -I leaves the script's folder off the path

from prepare_images import JPEG_QUALITY, OWN_IMAGES, cut_out_seal  # noqa: E402

INSIDE_GREEN = "#232E1D"  # the back of the envelope (envelope.html)
ENVELOPE = ROOT / "guests" / "templates" / "guests" / "includes" / "envelope.html"
OUT = ROOT / "static" / "img" / "forhandsvisning.jpg"
WIDTH, HEIGHT = 1000, 525  # 1.91:1, at least 600 x 315, so Messenger shows the large card

# Copied by hand from site.css > Envelope (keep them in step): the page's
# envelope is 750 x 510; its flap is 68 % of the height and the seal 19 % of
# the width, centred at 91 % of the flap. Here
# the width grows more than the height, so the seal keeps its share of the
# height instead, and stays round.
FLAP_SHARE = 0.68
SEAL_SIZE = 2 * round(0.19 * 750 / 510 * HEIGHT / 2)  # even, so it sits on whole pixels
SEAL_TOP = round(0.91 * FLAP_SHARE * HEIGHT) - SEAL_SIZE // 2
SEAL_LEFT = (WIDTH - SEAL_SIZE) // 2


def envelope_parts() -> tuple[str, str, str, str]:
    """The filter `<svg>`, and the back, front and outer flap drawings, from the page."""
    source = ENVELOPE.read_text(encoding="utf-8")
    drawings = re.findall(r'<svg class="envelope__art".*?</svg>', source, re.S)
    filters = re.search(r'<svg class="paper-filters".*?</svg>', source, re.S)
    if filters is None or len(drawings) != 4:
        raise SystemExit(f"{ENVELOPE.name} no longer has the filters and four drawings")
    back, front, flap, _flap_inside = drawings
    return filters.group(0), back, front, flap


def seal_data_url() -> str:
    seal = cut_out_seal(OWN_IMAGES / "17-Stamp.jpg")
    if seal.height < SEAL_SIZE:
        raise SystemExit(f"the seal is {seal.size}; it would be upscaled to {SEAL_SIZE}px")
    buffer = io.BytesIO()
    seal.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def page() -> str:
    filters, back, front, flap = envelope_parts()
    return f"""<!DOCTYPE html>
<html><head><style>
  /* The envelope's own inside green, so its rounded corners never show a
   * light background: the picture is envelope to the edge. */
  html, body {{
    margin: 0; width: {WIDTH}px; height: {HEIGHT}px; overflow: hidden; background: {INSIDE_GREEN};
  }}
  .part {{ position: absolute; left: 0; top: 0; width: {WIDTH}px; }}
  .part svg {{ display: block; width: 100%; height: 100%; }}
  .paper-filters {{ position: absolute; width: 0; height: 0; }}
  .full {{ height: {HEIGHT}px; }}
  .flap {{ height: {round(FLAP_SHARE * HEIGHT)}px; }}
  .seal {{
    position: absolute; left: {SEAL_LEFT}px; top: {SEAL_TOP}px;
    width: {SEAL_SIZE}px; height: {SEAL_SIZE}px;
    background: url("{seal_data_url()}") center / contain no-repeat;
  }}
</style></head><body>
  {filters}
  <div class="part full">{back}</div>
  <div class="part full">{front}</div>
  <div class="part flap">{flap}</div>
  <div class="seal"></div>
</body></html>"""


def main() -> None:
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
            print("Drawing with Playwright's Chromium")
        except PlaywrightError:  # no bundled Chromium: use the installed Edge
            browser = playwright.chromium.launch(channel="msedge")
            print("Drawing with Microsoft Edge")
        tab = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        tab.set_content(page())
        png = tab.screenshot(type="png")
        browser.close()
    picture = Image.open(io.BytesIO(png)).convert("RGB")
    picture.save(OUT, quality=JPEG_QUALITY, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
