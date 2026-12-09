import re
from playwright.sync_api import sync_playwright
U = "https://g26-dvergsdal-demo.vercel.app/test-mona0000000000000/"
P = "C:/Users/valde/AppData/Local/Temp/claude/s/949136667297/scratchpad/proto/"
CSS = ".nav-bar__svar{border-width:0 15px!important;padding-inline:15px!important;border-image:url(/static/img/treknapp-nav.png) 0 44 fill / 0 15px stretch!important}"
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for k, s in {"A": None, "H": CSS}.items():
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
        if s: pg.route(re.compile(r".*/static/img/treknapp-nav.png"), lambda r: r.fulfill(path=P + "treknapp-nav.png", content_type="image/png"))
        pg.goto(U, wait_until="networkidle")
        if s: pg.add_style_tag(content=s); pg.wait_for_timeout(800)
        pg.locator(".nav-bar").screenshot(path=P + f"{k}-nav.png")
        pg.close()
    b.close()
