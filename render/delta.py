"""Amplified difference to Blender, from the clean references. delta.py [out|results] [FRAME] [GAIN] [OUT.png] [leak|ram]"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = Path(__file__).resolve().parent.parent
root = W / (sys.argv[1] if len(sys.argv) > 1 else "out")
frame, gain = sys.argv[2] if len(sys.argv) > 2 else "62", int(sys.argv[3]) if len(sys.argv) > 3 else 5
K = sys.argv[5] + "-" if len(sys.argv) > 5 else ""
out = Path(sys.argv[4]) if len(sys.argv) > 4 else root / f"delta-f{frame}.png"
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 24)


def pic(name):
    return np.asarray(Image.open(root / name / f"f{frame}.png").convert("RGB"), np.float32)


ref = pic(f"runs/{K}ref-blender")
cells = [("Blender Cycles, the reference", ref)]
for name, folder in (
    ("Bloodshot 0.1.1", "ref-stable"),
    ("Bloodshot dev", "ref-dev"),
    ("three.js path traced", "ref-path"),
    ("three.js fast", "ref-fast"),
):
    d = np.abs(pic(f"runs/{K}{folder}") - ref)
    cells.append((f"{name}   |delta| x{gain}   RMS {np.sqrt((d**2).mean()):.1f}", np.clip(d * gain, 0, 255)))
a, b = root / "experiments/tank-dev", root / "experiments/tank-blender"
if not K and (a / f"f{frame}.png").exists():
    d = np.abs(pic(a) - pic(b))
    cells.append(
        (
            f"Bloodshot dev, two lamps removed   x{gain}   RMS {np.sqrt((d**2).mean()):.1f}",
            np.clip(d * gain, 0, 255),
        )
    )
else:
    d = np.abs(pic(f"runs/{K}ref-dev") - pic(f"runs/{K}ref-stable"))
    cells.append(
        (f"Bloodshot dev to 0.1.1   x{gain}   RMS {np.sqrt((d**2).mean()):.1f}", np.clip(d * gain, 0, 255))
    )
h, w = ref.shape[:2]
sheet = Image.new("RGB", (w * 2 + 6, h * 3 + 12))
for i, (label, p) in enumerate(cells):
    im = Image.fromarray(p.astype(np.uint8))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, 38 + dr.textlength(label, font=F), 54), fill=(0, 0, 0), outline=(120, 120, 120))
    dr.text((26, 20), label, font=F, fill="white")
    sheet.paste(im, (i % 2 * (w + 6), i // 2 * (h + 6)))
sheet.save(out)
print(out, [c[0] for c in cells[1:]])
