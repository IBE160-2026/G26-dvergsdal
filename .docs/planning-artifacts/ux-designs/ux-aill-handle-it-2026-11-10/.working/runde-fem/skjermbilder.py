"""Round five screenshots (spec-runde-fem-innhold.md): the programme with the
«komme tidligere» sheet closed and open, Praktisk (Vielsen, Hardingasete) and
«Alt om helgen», at 390 x 844, 320 x 568 and 180 x 320; the summary's focus
ring and forced colours at 390. Prints the document width, the summary height
and whether a tap opens and closes the sheet.

Start the local server first, on port 8765, after seeding the test data:

    uv run manage.py seed_testdata
    uv run manage.py runserver 8765 --noreload

Then: uvx --with playwright python -I skjermbilder.py <folder>
"""
import sys
from playwright.sync_api import sync_playwright
BASE = "http://127.0.0.1:8765/test-mona0000000000000/"
OUT = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for w, h in ((390, 844), (320, 568), (180, 320)):
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(BASE + "program/", wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        width = pg.evaluate("document.documentElement.scrollWidth")
        d = pg.locator("details.early-sheet")
        box = pg.locator("details.early-sheet > summary").bounding_box()
        top = pg.evaluate("document.querySelector('.voluntary-line').getBoundingClientRect().top + scrollY - 10")
        pg.screenshot(path=f"{OUT}/program-lukket-{w}.png", clip={"x": 0, "y": top, "width": w, "height": 520}, full_page=True)
        pg.locator("details.early-sheet > summary").click()
        opened = d.evaluate("e => e.open")
        width_open = pg.evaluate("document.documentElement.scrollWidth")
        pg.screenshot(path=f"{OUT}/program-apent-{w}.png", clip={"x": 0, "y": top, "width": w, "height": 640}, full_page=True)
        pg.locator("details.early-sheet > summary").click()
        closed = not d.evaluate("e => e.open")
        print(w, h, "docwidth", width, width_open, "summary h", round(box["height"], 1), "opened", opened, "closed again", closed)
        if w == 390:
            pg.screenshot(path=f"{OUT}/program-fredag-{w}.png", full_page=True)
        pg.goto(BASE + "praktisk/", wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        print("praktisk docwidth", pg.evaluate("document.documentElement.scrollWidth"))
        for sec in ("vielsen", "stedet"):
            pg.locator(f"#{sec}").screenshot(path=f"{OUT}/praktisk-{sec}-{w}.png")
        pg.goto(BASE, wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        print("forside docwidth", pg.evaluate("document.documentElement.scrollWidth"))
        pg.locator("section.details").screenshot(path=f"{OUT}/alt-om-helgen-{w}.png")
        pg.close()
    # focus ring on the summary
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.goto(BASE + "program/", wait_until="networkidle")
    for _ in range(40):
        pg.keyboard.press("Tab")
        if pg.evaluate("document.activeElement.tagName") == "SUMMARY":
            break
    print("focused summary", pg.evaluate("document.activeElement.tagName"))
    r = pg.locator("details.early-sheet").bounding_box()
    clip = {"x": 0, "y": r["y"] - 20, "width": 390, "height": r["height"] + 40}
    pg.screenshot(path=f"{OUT}/program-fokus-390.png", clip=clip)
    pg.keyboard.press("Enter")
    print("open by Enter", pg.evaluate("document.querySelector('details.early-sheet').open"))
    pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, forced_colors="active", color_scheme="dark")
    pg.goto(BASE + "program/", wait_until="networkidle")
    pg.locator("details.early-sheet").screenshot(path=f"{OUT}/program-tvungne-390.png")
    pg.close()
    b.close()
