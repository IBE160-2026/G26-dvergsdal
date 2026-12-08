import base64, io, numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

def lin(c):
    c = c / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(l):
    return np.clip(np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055), 0, 1) * 255
def cap(rgb, maxL=0.13):
    L = lin(rgb)
    Y = (L * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
    s = np.where(Y > maxL, maxL / np.maximum(Y, 1e-6), 1)
    return srgb(L * s)
def url(im, fmt="PNG", q=82):
    b = io.BytesIO(); im.save(b, fmt, quality=q); return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()

# ---- footer pieces from bunn.png (1727 x 811)
bunn = np.array(Image.open("tre/bunn.png").convert("RGB")).astype(float)
bunn = cap(bunn)
H, W, _ = bunn.shape
grain = Image.fromarray(bunn[60:H-60, 270:W-270].astype("uint8"))      # no leaves, no bevel
bevel = Image.fromarray(bunn.astype("uint8")).resize((W // 2, H // 2))  # for border-image, slice the edge only
C = 250
corners = []
for name, (y, x) in {"tl": (0, 0), "tr": (0, W - C), "bl": (H - C, 0), "br": (H - C, W - C)}.items():
    crop = bunn[y:y + C, x:x + C]
    yy, xx = np.mgrid[0:C, 0:C].astype(float)
    cy = 0 if name[0] == "t" else C - 1; cx = 0 if name[1] == "l" else C - 1
    d = np.hypot(yy - cy, xx - cx) / C
    alpha = np.clip((1.0 - d) / 0.35, 0, 1) * 255      # solid near the corner, soft fade out
    im = Image.fromarray(np.dstack([crop, alpha]).astype("uint8"), "RGBA").resize((C // 2, C // 2))
    corners.append((name, im))
# ---- button from knapp.png (2172 x 373, alpha)
k = np.array(Image.open("tre/knapp.png").convert("RGBA")).astype(float)
k[:, :, :3] = cap(k[:, :, :3])
knapp = Image.fromarray(k.astype("uint8"), "RGBA").resize((1086, 187))
for n, im in [("grain", grain), ("bevel", bevel), ("knapp", knapp)] + corners:
    im.save(f"tre/{n}.png")

cu = {n: url(im) for n, im in corners}
css = f"""
main a.button:not(.button--secondary):not(.button--on-green), .nav-bar__svar {{
  background: none !important; border: solid transparent !important; border-width: 0 26px !important;
  border-image: url({url(knapp)}) 0 140 fill / 0 26px stretch !important;
  padding: 0 !important; color:#F5EEDF !important; text-shadow: 0 1px 2px rgba(0,0,0,.6);
  filter: drop-shadow(0 2px 3px rgba(10,14,6,.35)); }}
.footer-band {{
  border: solid transparent; border-width: 7px;
  border-image: url({url(bevel)}) 14 / 7px stretch;
  background:
    url({cu['tl']}) left top / 64px 64px no-repeat,
    url({cu['tr']}) right top / 64px 64px no-repeat,
    url({cu['bl']}) left bottom / 64px 64px no-repeat,
    url({cu['br']}) right bottom / 64px 64px no-repeat,
    #57402F url({url(grain.convert('RGB'), 'JPEG', 88)}) center / cover no-repeat !important; }}
@media (min-width: 48em) {{ .footer-band {{ max-width: 640px; margin: 0 auto 40px; border-radius: 4px; box-shadow: 0 3px 8px rgba(10,14,6,.45); }} }}
"""
B = "https://g26-dvergsdal-demo.vercel.app"
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for w, h, name in [(390, 844, "tre-390"), (1280, 800, "tre-1280")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(B + "/test-mona0000000000000/"); pg.wait_for_load_state("networkidle")
        pg.add_style_tag(content=css); pg.wait_for_timeout(400)
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); pg.wait_for_timeout(200); pg.screenshot(path=f"./{name}-v3.png"); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(200); pg.screenshot(path=f"./{name}-v3-topp.png", clip={"x":0,"y":0,"width":w,"height":80})
        pg.screenshot(path=f"./{name}-v3.png")
    b.close()
print("ok")
