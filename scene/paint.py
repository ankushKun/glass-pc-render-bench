"""Textures: circuit board (colour, metal+roughness, normal), pump display, memory label. uv run --no-project --with pillow,numpy python paint.py OUT"""

import sys, random, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

O = sys.argv[1]
F = "/System/Library/Fonts/Supplemental/"
f = lambda n, s: ImageFont.truetype(F + n, s)
random.seed(11)
W, H = 4096, 4096
col = Image.new("RGB", (W, H), (9, 13, 20))
ht = Image.new("L", (W, H), 90)
mr = Image.new("RGB", (W, H), (0, 105, 0))
dc, dh, dm = map(ImageDraw.Draw, (col, ht, mr))
for bus in range(150):  # bundles of parallel tracks with 45 degree corners
    n = random.choice((3, 4, 6, 8, 12))
    x, y = random.randrange(0, W, 16), random.randrange(0, H, 16)
    d = random.randrange(8)
    pts = [(x, y)]
    for _ in range(random.randint(2, 5)):
        L = random.randrange(120, 900, 20)
        a = d * math.pi / 4
        x += L * math.cos(a)
        y += L * math.sin(a)
        pts.append((x, y))
        d = (d + random.choice((-1, 1))) % 8
    for k in range(n):
        a = random.random() < 0
        q = [(px + k * 13, py + (k * 13 if d % 2 else k * 6)) for px, py in pts]
        dc.line(q, fill=(17, 27, 40), width=6, joint="curve")
        dh.line(q, fill=135, width=6, joint="curve")
        for e in (q[0], q[-1]):
            dc.ellipse((e[0] - 8, e[1] - 8, e[0] + 8, e[1] + 8), fill=(196, 146, 62))
            dm.ellipse((e[0] - 8, e[1] - 8, e[0] + 8, e[1] + 8), fill=(0, 70, 255))
            dh.ellipse((e[0] - 8, e[1] - 8, e[0] + 8, e[1] + 8), fill=170)
            dc.ellipse((e[0] - 3, e[1] - 3, e[0] + 3, e[1] + 3), fill=(4, 4, 4))
for i in range(420):  # part names and outlines
    x, y = random.randrange(W), random.randrange(H)
    t = random.choice("RCLUQD") + str(random.randrange(10, 999))
    dc.text((x, y), t, font=f("Arial.ttf", 22), fill=(176, 182, 186))
    w, h = random.choice(((44, 24), (60, 30), (90, 60)))
    dc.rectangle((x - 4, y + 28, x + w, y + 28 + h), outline=(150, 156, 160), width=3)
dc.text((300, 3700), "NIGHT FURY Z990", font=f("Arial Black.ttf", 130), fill=(205, 210, 212))
dc.text((304, 3860), "SLOP FREE SINCE 2026", font=f("Arial Bold.ttf", 54), fill=(150, 156, 160))
col.save(O + "/pcb.png")
mr.save(O + "/pcb_mr.png")
h = np.asarray(ht.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
gx, gy = np.gradient(h, axis=1) * 9, np.gradient(h, axis=0) * 9
n = np.dstack((-gx, gy, np.ones_like(h)))
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(O + "/pcb_n.png")
S = 1024
im = Image.new("RGB", (S, S), (3, 5, 9))
d = ImageDraw.Draw(im)
for i in range(120):
    a = math.radians(135 + i * 2.25)
    k = i / 119
    on = k < 0.62
    c = (255, int(70 + 130 * k), int(20 + 20 * k)) if on else (38, 46, 60)
    d.line([(512 + r * math.cos(a), 512 + r * math.sin(a)) for r in (405, 462)], fill=c, width=9)
fl = lambda s, c, oy=0: d.polygon(
    [
        (512 + x * s, 330 + oy + y * s)
        for x, y in (
            (0, -1.5),
            (0.35, -0.85),
            (0.75, -0.35),
            (0.82, 0.25),
            (0.5, 0.8),
            (0, 1.0),
            (-0.5, 0.8),
            (-0.82, 0.25),
            (-0.7, -0.2),
            (-0.42, -0.05),
            (-0.32, -0.75),
        )
    ],
    fill=c,
)
fl(98, (255, 84, 22))
fl(58, (255, 176, 48), 26)
fl(28, (255, 240, 190), 48)
d.text((520, 590), "38°", font=f("Arial Black.ttf", 250), fill=(245, 248, 250), anchor="mm")
d.text((512, 770), "SPITTING FIRE", font=f("Arial Bold.ttf", 58), fill=(150, 162, 178), anchor="mm")
im.save(O + "/lcd.png")
im = Image.new("RGB", (1024, 256), (20, 21, 24))
d = ImageDraw.Draw(im)
d.text((40, 60), "FIRESPITTER", font=f("Arial Black.ttf", 104), fill=(226, 228, 230))
d.text((44, 186), "DDR5-8400   2 x 48 GB", font=f("Arial.ttf", 38), fill=(150, 154, 160))
d.rectangle((900, 40, 984, 216), fill=(228, 78, 28))
im.save(O + "/label.png")
