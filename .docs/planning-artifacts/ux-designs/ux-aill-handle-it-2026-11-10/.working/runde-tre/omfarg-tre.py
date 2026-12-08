import sys, numpy as np
from PIL import Image
E = "C:/Rikke IBE160/AI'll handle it/.docs/planning-artifacts/ux/egne-bilder/"
M = "C:/Rikke IBE160/AI'll handle it/.docs/planning-artifacts/ux-designs/ux-aill-handle-it-2026-11-10/mockups/"
frame = np.array(Image.open(M + "ramme-eik.png").convert("RGBA")).astype(float)
fw = frame[frame[:, :, 3] > 250][:, :3]
plank22 = np.array(Image.open(M + "treplate.png").convert("RGBA")).astype(float)
pw = plank22[plank22[:, :, 3] > 250][:, :3]
print("frame mean", fw.mean(0).round(), "std", fw.std(0).round())
print("nav plank mean", pw.mean(0).round(), "std", pw.std(0).round())

def transfer(rgb, mask):
    out = rgb.copy()
    src = rgb[mask]
    for c in range(3):
        s = src[:, c]
        out[:, :, c] = (rgb[:, :, c] - s.mean()) / s.std() * fw[:, c].std() + fw[:, c].mean()
    return np.clip(out, 0, 255)

# button: walnut plaque, real alpha
a = np.array(Image.open(E + "Mørk valnøttplakett med bladutskjæringer.png").convert("RGBA")).astype(float)
ys, xs = np.where(a[:, :, 3] > 128)
a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
rgb = transfer(a[:, :, :3], a[:, :, 3] > 250)
Image.fromarray(np.dstack([rgb, a[:, :, 3]]).astype("uint8"), "RGBA").save("tre/knapp.png")
print("knapp", a.shape)

# footer: detailed plaque, crop to the board
b = np.array(Image.open(E + "Detaljert utskåret treplakett med bladmotiver.png").convert("RGB")).astype(float)
b = b[29:840, 23:1750]
rgb = transfer(b, np.ones(b.shape[:2], bool))
Image.fromarray(rgb.astype("uint8"), "RGB").save("tre/bunn.png")
print("bunn", b.shape)
for n in ["knapp", "bunn"]:
    x = np.array(Image.open(f"tre/{n}.png").convert("RGB")).astype(float)
    print(n, "mean", x.reshape(-1, 3).mean(0).round())
