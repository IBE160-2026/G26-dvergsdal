import sys
from collections import deque
from PIL import Image, ImageFilter
src = Image.open(sys.argv[1]).convert("RGB")
W, H = src.size
px = src.load()
T = 250
white = bytearray(1 if min(px[x, y]) >= T else 0 for y in range(H) for x in range(W))
for A in (150, 600):
    bg = bytearray(W * H); seen = bytearray(W * H)
    for s in range(W * H):
        if not white[s] or seen[s]: continue
        comp = [s]; seen[s] = 1; q = deque([s]); border = False
        while q:
            i = q.popleft(); x, y = i % W, i // W
            if x in (0, W-1) or y in (0, H-1): border = True
            for j in (i+1 if x < W-1 else -1, i-1 if x > 0 else -1, i+W if y < H-1 else -1, i-W if y > 0 else -1):
                if j >= 0 and white[j] and not seen[j]:
                    seen[j] = 1; q.append(j); comp.append(j)
        if border or len(comp) > A:
            for i in comp: bg[i] = 1
    a = Image.frombytes("L", (W, H), bytes(0 if b else 255 for b in bg))
    a = a.filter(ImageFilter.GaussianBlur(0.8))
    out = src.copy(); out.putalpha(a); out = out.crop(a.getbbox())
    out.save(f"line2-A{A}.png")
    g = Image.new("RGBA", out.size, (93,106,84,255)); g.alpha_composite(out)
    cx = g.width // 2
    g.crop((cx-260, 0, cx+260, g.height)).save(f"line2-A{A}-green.png")
    print(A, out.size)
