"""Textures for the water and the wool scene. uv run --no-project --with pillow,numpy python scene/paint_more.py OUT"""

import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

O = sys.argv[1]
F = "/System/Library/Fonts/Supplemental/"
font = lambda n, s: ImageFont.truetype(F + n, s)

im = Image.new("RGB", (768, 768), (255, 226, 92))
d = ImageDraw.Draw(im)
hand = font("Bradley Hand Bold.ttf", 118)
for i, t in enumerate(("TODO:", "fix memory", "leak")):
    d.text((60, 90 + i * 150), t, font=hand, fill=(28, 34, 70))
d.line((62, 232, 370, 226), fill=(28, 34, 70), width=7)
d.text((62, 600), "(since 2019)", font=font("Bradley Hand Bold.ttf", 82), fill=(168, 44, 34))
im.save(O + "/note.png")


def stick(name, title, line, accent):  # the sticker on a memory module
    im = Image.new("RGB", (2048, 512), (236, 238, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 2048, 92), fill=accent)
    d.text((44, 12), "SLOP FREE MEMORY CO.", font=font("Arial Black.ttf", 48), fill="white")
    d.text((40, 104), title, font=font("Arial Black.ttf", 196), fill=(16, 18, 22))
    d.text((46, 386), line, font=font("Arial Bold.ttf", 60), fill=(80, 86, 94))
    for i in range(46):
        x = 1640 + i * 8
        if (i * 7919) % 5 > 1:
            d.rectangle((x, 380, x + 4, 474), fill=(16, 18, 22))
    im.save(f"{O}/{name}.png")


stick("stick_leak", "64 GB (47 GB)", "DDR5-LEAK   0 bytes freed   do not immerse", (214, 60, 34))
stick("stick_ram", "512 GB OF RAM", "1 x RAM   dual horn   wool cooled", (26, 104, 214))

y, x = np.mgrid[0:512, 0:1024].astype(np.float32)
x, y = x / 1023, y / 511


def glow(name, spots, base):
    c = np.zeros((512, 1024, 3), np.float32) + np.array(base, np.float32)
    for cx, cy, rx, ry, col in spots:
        c += np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))[..., None] * np.array(col, np.float32)
    c = np.clip(c, 0, 1)
    Image.fromarray(
        (np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)
    ).save(f"{O}/{name}.png")


glow(
    "sky_leak",
    [
        (0.55, 0.5, 0.13, 0.42, (0.36, 0.80, 0.86)),
        (0.42, 0.62, 0.22, 0.35, (0.03, 0.22, 0.34)),
        (0.75, 0.35, 0.10, 0.4, (0.65, 0.16, 0.28)),
        (0.28, 0.4, 0.10, 0.4, (0.10, 0.12, 0.5)),
    ],
    (0.006, 0.016, 0.03),
)
glow(
    "sky_ram",
    [
        (0.47, 0.66, 0.16, 0.30, (0.95, 0.24, 0.04)),
        (0.36, 0.45, 0.2, 0.5, (0.16, 0.03, 0.30)),
        (0.66, 0.4, 0.14, 0.5, (0.03, 0.08, 0.36)),
    ],
    (0.010, 0.006, 0.026),
)

n = np.random.default_rng(3).random((512, 512)).astype(np.float32)  # knitted scarf: rows of small v shapes
yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
u = xx / 32 % 1
v = (yy / 24 + np.abs(u - 0.5) * 1.5) % 1
h = np.sin(np.pi * v) ** 0.6 * np.sin(np.pi * (u * 2 % 1)) ** 0.5
stripe = ((yy // 64).astype(int) % 2)[..., None]
col = (
    np.where(stripe, np.array((0.95, 0.42, 0.10)), np.array((0.93, 0.90, 0.84)))
    * (0.45 + 0.55 * h[..., None])
    * (0.92 + 0.08 * n[..., None])
)
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(O + "/knit.png")
gx, gy = np.gradient(h, axis=1) * 6, np.gradient(h, axis=0) * 6
k = np.dstack((-gx, gy, np.ones_like(h)))
k /= np.linalg.norm(k, axis=2, keepdims=True)
Image.fromarray(((k * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(O + "/knit_n.png")
