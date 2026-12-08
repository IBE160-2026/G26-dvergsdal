# Cuts egne bilder 19 (19-CornerFlowers.jpg, saved from Rikke's trial
# «Luftige brudeslørsgrener på krempapir.png», removed 2026-12-08) into the two hero
# corners, hjorne-oppe-13.png and hjorne-nede-13.png. Run from .working/. Writes check
# images to Claude's scratchpad. The approved pair was copied to mockups/hjorne-oppe.png
# and mockups/hjorne-nede.png, which tools/prepare_images.py reads (spec-runde-to-nytt-utseende.md).
import glob, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
im = Image.open(glob.glob('../../../ux/egne-bilder/19-CornerFlowers.jpg')[0]).convert('RGB')
a = np.array(im).astype(float)
bg = np.array([249.0, 244.0, 241.0])
diff = np.abs(a - bg).max(2)
lum = a.mean(2)
chroma = a.max(2) - a.min(2)
# Bright petal cores: whiter/cooler than the warm paper.
bright = ((a[..., 2] - bg[2]) > 4) | (lum > 249)
bright = nd.binary_opening(bright, iterations=1)
# Petal shading = changed pixels close to a bright core; stems/buds = clearly green.
near = nd.binary_dilation(bright, iterations=3)
green = (a[..., 1] - a[..., 2] > 18) & (diff > 12)
solid = (near & (diff > 4)) | bright | green
solid = nd.binary_closing(solid, iterations=2)
holes = nd.binary_fill_holes(solid) & ~solid
lab, n = nd.label(holes)
sizes = nd.sum(holes, lab, range(1, n + 1))
solid = solid | np.isin(lab, 1 + np.where(sizes < 120)[0])
solid = nd.binary_opening(solid, iterations=1)
sa = np.array(Image.fromarray((solid * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))) / 255.0
# Soft shadows elsewhere: translucent black.
shade = np.clip((bg.mean() - lum) / bg.mean(), 0, 1)
shade = np.clip((shade - 0.02) * 1.6, 0, 0.45)
col = a.copy()
# Lift the petals: brighter, whiter flowers (Rikke: «enda synligere, lysere»).
pet = solid & ~green
col[pet] = 255 - (255 - col[pet]) * 0.55
alpha = np.maximum(sa, shade * (1 - sa))
col = np.where(sa[..., None] >= shade[..., None], col, 0)
out = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype('uint8')
o = Image.fromarray(out, 'RGBA')
H, W = alpha.shape
yy, xx = np.mgrid[0:H, 0:W]
top = yy < 620 - 330 * xx / 1535
for name, mask in (('hjorne-oppe-13.png', top), ('hjorne-nede-13.png', ~top)):
    arr = np.array(o).copy(); arr[..., 3] = (arr[..., 3] * mask).astype('uint8'); arr[..., 3][arr[..., 3] < 6] = 0
    p = Image.fromarray(arr, 'RGBA'); p = p.crop(p.getbbox()); p.thumbnail((480, 480), Image.LANCZOS); p.save(name); print(name, p.size)
    for c, n in (((237, 226, 204), 'krem'), ((40, 54, 34), 'gronn')):
        Image.alpha_composite(Image.new('RGBA', p.size, c + (255,)), p).save(f'C:/Users/valde/AppData/Local/Temp/claude/s/392848523213/scratchpad/sjekk13-{name[7:11]}-{n}.png')
