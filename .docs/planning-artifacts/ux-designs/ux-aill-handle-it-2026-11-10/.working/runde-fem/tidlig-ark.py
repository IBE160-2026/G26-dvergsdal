"""Prototype for round five: the «komme tidligere» sheet above the programme.

Usage: uvx --with playwright python tidlig-ark.py <out-dir>
Injects two versions of a closed and an open sheet into the demo's programme
page at 390 x 844 and saves one screenshot per state.
"""
import sys
from playwright.sync_api import sync_playwright

U = "https://g26-dvergsdal-demo.vercel.app/test-mona0000000000000/program/"
OUT = sys.argv[1]
TEXT = (
    "<p>Torsdag 25. mai er en nasjonal helligdag. Vi vet at noen derfor tar seg fri fra jobb "
    "26. mai og ønsker å komme tidligere til Hardanger. <strong>Dette er ikke noe vi forventer.</strong></p>"
    "<p>For de som ønsker dette, kan vi hjelpe med å finne overnatting torsdag til fredag. "
    "Formiddagen fredag 26. mai tenker vi å gå en fjelltur, og alle som vil, er hjertelig velkommen til å bli med!</p>"
)
CSS = """
.early{margin-top:20px;padding:0 22px}
.early>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;min-height:48px;padding:10px 0;font-style:italic;font-size:1.125rem}
.early>summary::-webkit-details-marker{display:none}
.early[open]>summary{border-bottom:1px solid rgba(59,55,47,.35);margin-bottom:10px}
.early p{margin:0 0 10px}
.early--A>summary{justify-content:space-between}
.early--A>summary::after{content:"";width:9px;height:9px;flex:none;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-3px) rotate(45deg);margin-right:4px}
.early--A[open]>summary::after{transform:translateY(2px) rotate(-135deg)}
.early--B>summary{justify-content:center}
.early--B>summary::after{content:"▾";font-style:normal}
.early--B[open]>summary::after{content:"▴"}
"""
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for v in "AB":
        for state in ("lukket", "apent"):
            pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg.goto(U, wait_until="networkidle")
            pg.add_style_tag(content=CSS)
            pg.evaluate("""([v, open, text]) => {
              const d = document.createElement('details');
              d.className = 'paper-sheet surface-cream early early--' + v;
              if (open) d.open = true;
              d.innerHTML = '<summary>For de som ønsker å komme tidligere</summary>' + text;
              const first = document.querySelector('.programme-day');
              first.parentNode.insertBefore(d, first);
            }""", [v, state == "apent", TEXT])
            pg.wait_for_timeout(500)
            top = pg.evaluate("document.querySelector('.voluntary-line').getBoundingClientRect().top + scrollY - 20")
            pg.screenshot(path=f"{OUT}/{v}-{state}.png", clip={"x": 0, "y": top, "width": 390, "height": 520})
            pg.close()
    b.close()
