"""Compose the CTA mountain band from mockup crops: left peak (ASC-004-01) + mountain strip (ASC-002 B)."""
import sys
from PIL import Image, ImageFilter
mock, out = sys.argv[1], sys.argv[2]
W, H = 1920, 300
J1 = Image.open(f"{mock}/ASC-004-01_Experienced_Jumpers_Approved.png").convert("RGB")
B = Image.open(f"{mock}/ASC-002-02_Experience_Alternative_B.png").convert("RGB")
# sky: vertical gradient sampled from the mockup band's sky
top, mid = (18, 52, 96), (58, 104, 160)
base = Image.new("RGB", (W, H))
px = base.load()
for y in range(H):
    t = y / (H - 1)
    c = tuple(int(top[i] + (mid[i] - top[i]) * min(1, t * 1.4)) for i in range(3))
    for x in range(W):
        px[x, y] = c
# distant range across the full width (mockup B bottom strip, text-free)
strip = B.crop((0, 930, 1536, 1024)).resize((W, int(94 * W / 1536)), Image.LANCZOS)
mask = Image.new("L", strip.size, 255)
mp = mask.load()
fade = 40
for y in range(fade):
    for x in range(strip.size[0]):
        mp[x, y] = int(255 * y / fade)
base.paste(strip, (0, H - strip.size[1]), mask)
# hero peak on the left, faded into the sky on its right and top edges
peak = J1.crop((0, 872, 352, 1024))
peak = peak.resize((int(peak.size[0] * H / peak.size[1]), H), Image.LANCZOS)
pm = Image.new("L", peak.size, 255)
pp = pm.load()
pw = peak.size[0]
for x in range(pw):
    a = 255 if x < pw - 220 else int(255 * (pw - x) / 220)
    for y in range(H):
        pp[x, y] = a
base.paste(peak, (0, 0), pm)
# mirrored warm glow peak on the far right
right = J1.crop((1180, 960, 1536, 1024)).resize((int(356 * 1.6), int(64 * 1.6)), Image.LANCZOS)
rm = Image.new("L", right.size, 255)
rp = rm.load()
for x in range(right.size[0]):
    for y in range(right.size[1]):
        a = min(1, x / 160) * min(1, y / 30)
        rp[x, y] = int(255 * a)
base.paste(right, (W - right.size[0], H - right.size[1]), rm)
base = base.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
base.save(out, quality=82, optimize=True, progressive=True)
print(base.size)
