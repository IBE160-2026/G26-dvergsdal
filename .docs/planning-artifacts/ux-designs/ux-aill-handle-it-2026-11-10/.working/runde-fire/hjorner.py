from playwright.sync_api import sync_playwright
U = "https://g26-dvergsdal-demo.vercel.app/test-mona0000000000000/"
P = "C:/Users/valde/AppData/Local/Temp/claude/s/949136667297/scratchpad/proto/"
JS = """() => { const hero=document.querySelector('.hero'); const texts=[]; const w=document.createTreeWalker(hero,NodeFilter.SHOW_TEXT);
 while(w.nextNode()){const n=w.currentNode; if(!n.textContent.trim())continue; const r=document.createRange(); r.selectNodeContents(n); for(const rc of r.getClientRects()) texts.push(rc);}
 return [...document.querySelectorAll('.hero__corner')].map(c=>{const cr=c.getBoundingClientRect(); const cv=document.createElement('canvas'); cv.width=c.naturalWidth; cv.height=c.naturalHeight;
 const ctx=cv.getContext('2d'); ctx.drawImage(c,0,0); const sx=c.naturalWidth/cr.width, sy=c.naturalHeight/cr.height; let m=0;
 for(const t of texts){const x0=Math.max(cr.left,t.left),x1=Math.min(cr.right,t.right),y0=Math.max(cr.top,t.top),y1=Math.min(cr.bottom,t.bottom); if(x1<=x0||y1<=y0)continue;
 const d=ctx.getImageData(Math.floor((x0-cr.left)*sx),Math.floor((y0-cr.top)*sy),Math.max(1,Math.ceil((x1-x0)*sx)),Math.max(1,Math.ceil((y1-y0)*sy))).data; for(let i=3;i<d.length;i+=4)m=Math.max(m,d[i]);}
 return m;}); }"""
V = {"Na": (40, 56), "I": (46, 62), "J": (52, 68)}
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for k, (s, t) in V.items():
        for vw, vh in [(390, 844), (360, 560), (320, 568), (360, 740)]:
            pg = b.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=2)
            pg.goto(U, wait_until="networkidle")
            pg.add_style_tag(content=f".hero__corner{{width:{s}%!important}}@media (min-height:43.75em){{.hero__corner{{width:{t}%!important}}}}")
            pg.wait_for_timeout(400)
            for c in pg.locator(".hero__corner").all(): c.evaluate("e=>e.decode()")
            print(k, vw, vh, "maks dekning over tekst (alfa):", pg.evaluate(JS))
            if (vw, vh) == (390, 844):
                bb = pg.locator(".hero").bounding_box()
                pg.screenshot(path=P + f"hero-{k}.png", clip={"x": 0, "y": 0, "width": 390, "height": bb["y"] + bb["height"] + 12})
            pg.close()
    b.close()
