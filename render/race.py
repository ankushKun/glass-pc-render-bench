"""The clips drawn at the speed they were really made, sped up. race.py KEY|pc OUT.mp4 [TIMES FASTER] [NOTE for three.js fast]

A finished clip plays once at normal speed, stops on its last picture, turns dim and grey, and shows its time."""

import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

KEY = sys.argv[1]
S = Path(__file__).resolve().parent.parent / "out"
P = "" if KEY == "pc" else KEY + "-"
X, FPS, W, H = int(sys.argv[3]) if len(sys.argv) > 3 else 40, 30, 1920, 1080
CW, CH, G, TOP = 616, 346, 18, 138
A = "/System/Library/Fonts/SFNS.ttf"


def font(z, w="Semibold"):
    f = ImageFont.truetype(A, z)
    f.set_variation_by_name(w)
    return f


R = {r["name"]: r for r in map(json.loads, (S / "results.jsonl").read_text().splitlines())}
T = json.loads((S / ("final.json" if KEY == "pc" else KEY + ".json")).read_text())
O = [
    ("stable", "Bloodshot 0.1.1", (75, 155, 242)),
    ("dev", "Bloodshot dev", (75, 155, 242)),
    ("blender", "Blender 5.3", (231, 102, 36)),
    ("path", "three.js path traced", (0, 168, 136)),
    ("fast", "three.js fast" + (f" ({sys.argv[4]})" if len(sys.argv) > 4 else ""), (152, 135, 239)),
]


def times(e):
    r = R[f"{P}clip-{e}"]
    if e == "fast":
        return [2 + (i + 1) * (r["wall"] - 2.3) / 96 for i in range(96)]
    t = r["wall"] - sum(r["frames"])
    out = []
    for f in r["frames"]:
        t += f
        out.append(t)
    return out


TM = {e: times(e) for e, *_ in O}
END = {e: T[e]["total"] for e, *_ in O}
PLAY, FADE, HOLD = 96 / 24, 0.5, 3.5
LEN = int((0.5 + max(END.values()) / X + PLAY + FADE + HOLD) * FPS)
PIC, DIM = {}, {}


def load():
    for e, *_ in O:
        PIC[e] = [
            Image.open(S / f"runs/{P}clip-{e}" / (f"f_{i:04d}.png" if e == "blender" else f"f{i}.png"))
            .convert("RGB")
            .resize((CW, CH), Image.LANCZOS)
            for i in range(96)
        ]
        DIM[e] = ImageEnhance.Brightness(ImageEnhance.Color(PIC[e][-1]).enhance(0.15)).enhance(0.35)


def spoken(s):
    m, s = divmod(round(s), 60)
    return " ".join(([f"{m} min"] if m else []) + ([f"{s} s"] if s else []))


def draw(n):
    if not PIC:
        load()
    t = min(max(0, n / FPS - 0.5) * X, max(END.values()))
    I = Image.new("RGB", (W, H), (17, 20, 22))
    d = ImageDraw.Draw(I)
    d.text((G + 4, 30), "Same scene, five renderers, real speed", font=font(46), fill=(240, 244, 246))
    d.text(
        (G + 4, 88),
        f"96 pictures each on an M3 Pro, sped up {X} times",
        font=font(25, "Regular"),
        fill=(155, 166, 171),
    )
    for i, (e, name, c) in enumerate(O):
        x, y = G + i % 3 * (CW + G), TOP + i // 3 * (CH + 108)
        done = sum(q <= t for q in TM[e])
        fin = t >= END[e]
        if fin:
            age = n / FPS - 0.5 - END[e] / X
            a = min(max(0, (age - PLAY) / FADE), 1)
            I.paste(Image.blend(PIC[e][min(int(age * 24), 95)], DIM[e], a), (x, y))
            if a:
                layer = Image.new("L", (CW, CH), 0)
                ImageDraw.Draw(layer).text(
                    (CW / 2, CH * 0.84),
                    spoken(END[e]),
                    font=font(76, "Bold"),
                    fill=round(255 * a),
                    anchor="mm",
                )
                I.paste((240, 244, 246), (x, y), layer)
        elif done:
            I.paste(PIC[e][done - 1], (x, y))
        else:
            d.rectangle((x, y, x + CW, y + CH), fill=(28, 32, 35))
        d.rectangle((x, y + CH, x + CW, y + CH + 8), fill=(42, 48, 52))
        d.rectangle((x, y + CH, x + CW * done / 96, y + CH + 8), fill=c)
        d.text((x, y + CH + 22), name, font=font(28), fill=(240, 244, 246))
        s = f"{END[e]:.0f} s" if fin else f"{done} / 96"
        f = font(32 if fin else 26, "Bold" if fin else "Regular")
        d.text(
            (x + CW - d.textlength(s, font=f), y + CH + (18 if fin else 23)),
            s,
            font=f,
            fill=c if fin else (155, 166, 171),
        )
    x, y = G + 2 * (CW + G), TOP + CH + 108
    f = font(120, "Bold")
    s = f"{int(t // 60)}:{int(t % 60):02d}"
    d.text((x + (CW - d.textlength(s, font=f)) / 2, y + 70), s, font=f, fill=(240, 244, 246))
    f = font(27, "Regular")
    s = "minutes on the clock"
    d.text((x + (CW - d.textlength(s, font=f)) / 2, y + 218), s, font=f, fill=(155, 166, 171))
    return I.tobytes()


if __name__ == "__main__":
    out = sys.argv[2]
    p = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-crf",
            "19",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            out,
        ],
        stdin=subprocess.PIPE,
    )
    with ProcessPoolExecutor(6) as ex:
        for b in ex.map(draw, range(LEN), chunksize=8):
            p.stdin.write(b)
    p.stdin.close()
    p.wait()
    print(LEN / FPS, "s")
