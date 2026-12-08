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
c = "/static/img/treskilt-"
def layers(n, dark=0):
    d = f"linear-gradient(rgba(22,13,6,{dark}),rgba(22,13,6,{dark})) 0 0/100% 100% no-repeat," if dark else ""
    return (d + f"url({c}oppe-venstre.png) left top/{n}px no-repeat,url({c}oppe-hoyre.png) right top/{n}px no-repeat,"
            f"url({c}nede-venstre.png) left bottom/{n}px no-repeat,url({c}nede-hoyre.png) right bottom/{n}px no-repeat,"
            "#57402F url(/static/img/treskilt.jpg) center/cover no-repeat")
def css(edge):
    return (".nav-bar__svar,.rsvp .button:not(.button--secondary){border:0!important;border-image:none!important;"
            f"background:{layers(24)}!important;box-shadow:{edge}!important}}"
            f".nav-bar__svar{{padding-inline:30px!important;background:{layers(20)}!important}}"
            f".footer-band{{border:0!important;border-image:none!important;padding:29px 23px 33px!important;background:{layers(36, .13)}!important;box-shadow:{edge}!important}}")
F = "inset 0 0 0 1px rgba(20,12,6,.7)"
G = "inset 0 0 0 1px rgba(20,12,6,.7), inset 2px 2px 0 rgba(255,236,205,.16), inset -2px -2px 0 rgba(0,0,0,.32)"
V = {"A": None, "F": css(F), "G": css(G)}
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for k, s in V.items():
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
        if s: pg.route(re.compile(r".*/static/img/treskilt.*"), serve)
        pg.goto(U, wait_until="networkidle")
        if s: pg.add_style_tag(content=s); pg.wait_for_timeout(800)
        pg.locator(".nav-bar").screenshot(path=P + f"{k}-nav.png")
        el = pg.locator(".rsvp .button").first; el.scroll_into_view_if_needed(); bb = el.bounding_box()
        pg.screenshot(path=P + f"{k}-btn.png", clip={"x": 0, "y": bb["y"] - 16, "width": 390, "height": bb["height"] + 32})
        pg.locator(".footer-band").screenshot(path=P + f"{k}-foot.png")
        pg.close()
    b.close()
