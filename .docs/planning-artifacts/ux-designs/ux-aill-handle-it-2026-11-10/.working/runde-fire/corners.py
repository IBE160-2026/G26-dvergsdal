from PIL import Image
S = "C:/Rikke IBE160/AI'll handle it/static/img/"
M, R = 17, 5
for name, fx, fy in [("oppe-venstre",0,0),("oppe-hoyre",1,0),("nede-venstre",0,1),("nede-hoyre",1,1)]:
    im = Image.open(S + f"treskilt-{name}.png").convert("RGBA")
    w, h = im.size; a = im.getchannel("A"); ap = a.load()
    for y in range(h):
        for x in range(w):
            dx = (w - 1 - x) if fx else x
            dy = (h - 1 - y) if fy else y
            k = min(1.0, max(0.0, (min(dx, dy) - M) / R))
            ap[x, y] = int(ap[x, y] * k)
    im.putalpha(a); im.save(f"proto/treskilt-{name}.png")
