"""Cut Rikke's seal trials of 2026-12-07 out of their black backgrounds.

Usage: python -I cutout-segl-2.py <egne-bilder-dir> <out-dir>
Rikke's trial PNGs are not in git (only the chosen one, as egne-bilder
17-Stamp.jpg); the cut-outs this wrote are kept here for the prototypes.
Same method as cutout-segl-brudeslor.py: the body is everything not connected
to the black corner, with a feathered one-pixel edge; the page adds its shadow.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, out = Path(sys.argv[1]), Path(sys.argv[2])
TRIALS = {
    "bronse": "Bronseforsegling med R&V-monogram.png",
    "salvie": "Elegant R&V-voksel i salviegrønt.png",
    "elfenben": "Elfenbensfarget vokssegl med R&V.png",
    "mosegronn": "Grønt vokssegl med R&V-monogram.png",
    "mose-2": "Elegant mosegrønt vokssegl med R&V.png",
    "skog": "Elegant skoggrønn voksforsegling med monogrammet R&V.png",
    "monogram": "Elegant vokssegl med R&V-monogram.png",
    # One picture holds three seals side by side with labels under them:
    # each is cut from its third, above the labels.
    "trio-mose": ("Elegante R&V-vokssigill i grønne og bronse toner.png", (0, 0, 512, 720)),
    "trio-skog": ("Elegante R&V-vokssigill i grønne og bronse toner.png", (512, 0, 1024, 720)),
    "trio-bronse": ("Elegante R&V-vokssigill i grønne og bronse toner.png", (1024, 0, 1536, 720)),
    # Three seals side by side, no labels; cut between the black gaps.
    "tre-mose": ("Tre vokssegl med R&V-monogram.png", (0, 0, 747, 724)),
    "tre-skog": ("Tre vokssegl med R&V-monogram.png", (747, 0, 1426, 724)),
    "tre-bronse": ("Tre vokssegl med R&V-monogram.png", (1426, 0, 2172, 724)),
    "bronsepreget": "Bronsepreget vokssegl med R&V-monogram.png",
    "antikk": "Antikk bronseforsegling med R&V.png",
    "bronse-ny": "Bronseforsegling med R&V-monogram ny.png",
    "antikk-2": "Antikk bronseforsegling med R&V monogram.png",
    "gyllen": "Varm gyllen bronseforsegling med R&V.png",
}
for name, file in TRIALS.items():
    file, box = file if isinstance(file, tuple) else (file, None)
    picture = Image.open(src / file).convert("RGB")
    a = np.asarray(picture.crop(box) if box else picture).astype(float)
    body = Image.fromarray(((a.max(-1) > 20) * 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(body, (0, 0), 128)
    m = np.asarray(body) != 128
    m_img = Image.fromarray((m * 255).astype(np.uint8))
    m_img = m_img.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.3))
    alpha = np.asarray(m_img) / 255.0
    ys, xs = np.where(alpha > 0.02)
    pad = 4
    y0, y1 = max(0, ys.min() - pad), ys.max() + pad
    x0, x1 = max(0, xs.min() - pad), xs.max() + pad
    rgba = np.dstack([a, alpha * 255])[y0:y1, x0:x1]
    im = Image.fromarray(rgba.astype(np.uint8), "RGBA").convert("RGBa")
    im = im.resize((200, round(im.height * 200 / im.width)), Image.LANCZOS).convert("RGBA")
    path = out / f"segl-{name}.png"
    im.save(path, optimize=True)
    print(path.name, im.size)
