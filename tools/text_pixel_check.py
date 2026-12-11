"""Screenshot every page with its photos hidden, and compare two such runs.

Made for speed round 2 (.docs/implementation-artifacts/spec-hastighet-runde-2.md),
to show that new font files draw the text exactly as before. Photos and
background images are hidden, because the browser decodes them a little
differently from run to run, so only text, rules and shapes are compared.

Needs the test data and a running server (uv run manage.py seed_testdata, then
uv run manage.py runserver 8771). Playwright is not a project dependency, so
the script runs through uvx:

    uvx --with playwright python -I tools/text_pixel_check.py shoot before
    (change the fonts)
    uvx --with playwright python -I tools/text_pixel_check.py shoot after
    uvx --with pillow python -I tools/text_pixel_check.py compare before after

`shoot` takes Edge (`--browser webkit` for Safari's engine) at 390 px (2x)
and 1280 px (1x). `compare` lists every page that differs and by how much
(the largest difference in any channel, 0-255), and exits 1 if any page does.
"""

import argparse
import sys
from pathlib import Path

BASE = "http://127.0.0.1:8771/"
GUEST_PAGES = [
    "stil/",
    "",
    "personvern/",
    "test-mona0000000000000/",
    "test-sigmund0000000000/",
    "test-arild000000000000/",
    "test-sigmund0000000000/program/",
    "test-sigmund0000000000/praktisk/",
    "test-sigmund0000000000/historie/",
    "test-sigmund0000000000/svar/",
    "test-arild000000000000/svar/betal/",
    "test-mona0000000000000/svar/",
    "test-sigmund0000000000/svar/sendt/",
]
ADMIN_PAGES = [
    "admin/",
    "admin/gjester/",
    "admin/betalinger/",
    "admin/allergier/",
    "admin/innstillinger/",
]
# Still frames, no photos: the envelope is marked as opened, and nothing moves.
HIDE = (
    "img{visibility:hidden!important}"
    "*,*::before,*::after{background-image:none!important;animation:none!important;"
    "transition:none!important;caret-color:transparent!important}"
)


def take(page, folder: Path, tag: str, path: str) -> None:
    """One full-page screenshot of `path`, still and without photos."""
    page.goto(BASE + path, wait_until="networkidle")
    page.add_style_tag(content=HIDE)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(400)
    name = path.replace("/", "_") or "root"
    page.screenshot(path=str(folder / f"{tag}-{name}.png"), full_page=True)


def shoot(folder: Path, browser_name: str) -> None:
    from playwright.sync_api import sync_playwright

    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        if browser_name == "webkit":
            browser = playwright.webkit.launch()
        else:
            browser = playwright.chromium.launch(channel="msedge")
        for width, scale, tag in [(390, 2, "m"), (1280, 1, "d")]:
            context = browser.new_context(
                viewport={"width": width, "height": 900}, device_scale_factor=scale
            )
            context.add_init_script("try{localStorage.setItem('konvolutt-apnet','1')}catch(e){}")
            page = context.new_page()
            for path in GUEST_PAGES:
                take(page, folder, tag, path)
            page.goto(BASE + "admin/logg-inn/")
            page.fill("input[name=username]", "testpar")
            page.fill("input[name=password]", "bryllup-test-2028")
            page.click("button[type=submit]")
            page.wait_for_load_state("networkidle")
            for path in ADMIN_PAGES:
                take(page, folder, tag, path)
            context.close()
        browser.close()


def compare(first: Path, second: Path) -> int:
    from PIL import Image, ImageChops

    names = sorted(path.name for path in first.glob("*.png"))
    differing = 0
    for name in names:
        one = Image.open(first / name).convert("RGB")
        other = Image.open(second / name).convert("RGB")
        if one.size != other.size:
            print(f"{name}: size {one.size} against {other.size}")
            differing += 1
            continue
        difference = ImageChops.difference(one, other)
        if difference.getbbox():
            largest = max(high for _low, high in difference.getextrema())
            print(f"{name}: differs in {difference.getbbox()}, largest {largest}/255")
            differing += 1
    print(f"{len(names)} pages, {differing} differ")
    return 1 if differing else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    shoot_parser = commands.add_parser("shoot")
    shoot_parser.add_argument("folder", type=Path)
    shoot_parser.add_argument("--browser", choices=["edge", "webkit"], default="edge")
    compare_parser = commands.add_parser("compare")
    compare_parser.add_argument("first", type=Path)
    compare_parser.add_argument("second", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "shoot":
        shoot(arguments.folder, arguments.browser)
        return 0
    return compare(arguments.first, arguments.second)


if __name__ == "__main__":
    sys.exit(main())
