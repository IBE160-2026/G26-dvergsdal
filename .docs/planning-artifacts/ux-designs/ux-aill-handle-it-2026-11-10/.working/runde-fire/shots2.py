import re
from playwright.sync_api import sync_playwright
U = "https://g26-dvergsdal-demo.vercel.app/test-mona0000000000000/"
P = "C:/Users/valde/AppData/Local/Temp/claude/s/949136667297/scratchpad/proto/"
S = "C:/Rikke IBE160/AI'll handle it/static/img/"
def serve(route):
    m = re.search(r"/(treskilt[-a-z]*)(?:\.[0-9a-f]{12})?\.(png|jpg)", route.request.url)
    name, ext = m.group(1), m.group(2)
    path = (P if name.count("-") == 2 else S) + f"{name}.{ext}"
    route.fulfill(path=path, content_type="image/" + ("png" if ext == "png" else "jpeg"))
def btn(n, foot):
    c = "/static/img/treskilt-"
    return (".nav-bar__svar,.rsvp .button:not(.button--secondary){border:3px solid transparent!important;"
            "border-image:url(/static/img/treskilt-kant.png) 14 / 3px stretch!important;padding-inline:14px!important;"
            f"background:url({c}oppe-venstre.png) left top/{n}px no-repeat,url({c}oppe-hoyre.png) right top/{n}px no-repeat,"
            f"url({c}nede-venstre.png) left bottom/{n}px no-repeat,url({c}nede-hoyre.png) right bottom/{n}px no-repeat,"
            "#57402F url(/static/img/treskilt.jpg) center/cover no-repeat!important}"
            f".footer-band{{background-size:{foot}px,{foot}px,{foot}px,{foot}px,cover!important}}")
V = {"A": None, "B": btn(24, 48), "C": btn(18, 36)}
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for k, css in V.items():
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
        if css: pg.route(re.compile(r".*/static/img/treskilt.*"), serve)
        pg.goto(U, wait_until="networkidle")
        if css: pg.add_style_tag(content=css); pg.wait_for_timeout(800)
        pg.locator(".nav-bar").screenshot(path=P + f"{k}-nav.png")
        pg.locator(".rsvp .button").first.screenshot(path=P + f"{k}-btn.png")
        pg.locator(".footer-band").screenshot(path=P + f"{k}-foot.png")
        pg.close()
    b.close()
