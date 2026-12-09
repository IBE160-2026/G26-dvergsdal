"""Round four measurements (MT-144): the front page of Mona, Sigmund and Arild
at several sizes, and screenshots at 390 x 844.

Start the local server first, on port 8765, after seeding the test data:

    uv run manage.py seed_testdata
    uv run manage.py runserver 8765 --noreload

Then, from the repository root:

    uvx --with playwright python -I <this file> <folder for the screenshots>/

It prints, per household and size, the document width, the nav height, the
width of «Svar», where the hero ends, the top corner's width and the highest
alpha of each hero corner over text (top, bottom). Uses Edge (channel msedge).
"""

import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765"
if len(sys.argv) != 2:
    raise SystemExit(
        "usage: maal-runde-fire.py <folder for the screenshots>/ (server on port 8765)"
    )
OUT = sys.argv[1]
PEOPLE = {
    "mona": "/test-mona0000000000000/",
    "sigmund": "/test-sigmund0000000000/",
    "arild": "/test-arild000000000000/",
}
SIZES = [(320, 568), (360, 560), (390, 844), (360, 740), (320, 700), (180, 320), (1280, 800)]
JS = """() => { const hero=document.querySelector('.hero'); const texts=[]; const w=document.createTreeWalker(hero,NodeFilter.SHOW_TEXT);
 while(w.nextNode()){const n=w.currentNode; if(!n.textContent.trim())continue; const r=document.createRange(); r.selectNodeContents(n); for(const rc of r.getClientRects()) texts.push(rc);}
 return [...document.querySelectorAll('.hero__corner')].map(c=>{const cr=c.getBoundingClientRect(); const cv=document.createElement('canvas'); cv.width=c.naturalWidth; cv.height=c.naturalHeight;
 const ctx=cv.getContext('2d'); ctx.drawImage(c,0,0); const sx=c.naturalWidth/cr.width, sy=c.naturalHeight/cr.height; let m=0;
 for(const t of texts){const x0=Math.max(cr.left,t.left),x1=Math.min(cr.right,t.right),y0=Math.max(cr.top,t.top),y1=Math.min(cr.bottom,t.bottom); if(x1<=x0||y1<=y0)continue;
 const d=ctx.getImageData(Math.floor((x0-cr.left)*sx),Math.floor((y0-cr.top)*sy),Math.max(1,Math.ceil((x1-x0)*sx)),Math.max(1,Math.ceil((y1-y0)*sy))).data; for(let i=3;i<d.length;i+=4)m=Math.max(m,d[i]);}
 return m;}); }"""
MEASURE = """() => ({doc: document.documentElement.scrollWidth, nav: document.querySelector('.nav-bar').getBoundingClientRect().height,
 svar: document.querySelector('.nav-bar__svar').getBoundingClientRect().width,
 heroEnd: document.querySelector('.hero').getBoundingClientRect().bottom + scrollY,
 corner: document.querySelector('.hero__corner').getBoundingClientRect().width})"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for who, path in PEOPLE.items():
        for vw, vh in SIZES:
            page = browser.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=2)
            page.goto(BASE + path, wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            for c in page.locator(".hero__corner").all():
                c.evaluate("e => e.decode()")
            m = page.evaluate(MEASURE)
            print(
                who,
                vw,
                vh,
                {k: round(v, 1) for k, v in m.items()},
                "alpha over text:",
                page.evaluate(JS),
            )
            page.close()
    page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
    page.goto(BASE + PEOPLE["mona"], wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.locator(".nav-bar").screenshot(path=OUT + "nav.png")
    hero = page.locator(".hero").bounding_box()
    page.screenshot(
        path=OUT + "hero.png",
        clip={"x": 0, "y": 0, "width": 390, "height": hero["y"] + hero["height"] + 12},
    )
    page.locator(".details").screenshot(path=OUT + "details.png")
    button = page.locator(".rsvp .button").first
    button.scroll_into_view_if_needed()
    box = button.bounding_box()
    page.screenshot(
        path=OUT + "button.png",
        clip={"x": 0, "y": box["y"] - 16, "width": 390, "height": box["height"] + 32},
    )
    page.locator(".footer-band").screenshot(path=OUT + "footer.png")
    page.close()
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, device_scale_factor=2, forced_colors="active"
    )
    page.goto(BASE + PEOPLE["sigmund"], wait_until="networkidle")
    page.locator(".nav-bar").screenshot(path=OUT + "forced-nav.png")
    page.locator(".footer-band").screenshot(path=OUT + "forced-footer.png")
    page.close()
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto(BASE + PEOPLE["mona"], wait_until="networkidle")
    page.locator(".footer-band").screenshot(path=OUT + "footer-1280.png")
    page.close()
    browser.close()
