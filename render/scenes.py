"""The other scenes. scenes.py match KEY JOB FRAMES   finds the sample counts for the same error and writes plans/KEY-matched.json
scenes.py report KEY [out|results]   speed, noise, look and memory of a finished scene, into KEY.json; encodes the clips"""

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim

W = Path(__file__).resolve().parent.parent
E = ("blender", "stable", "dev", "path", "fast")
PRE = ["BLOODSHOT_DENOISE_AUX=prefilter"]


def load(root):
    return {r["name"]: r for r in map(json.loads, (root / "results.jsonl").read_text().splitlines())}


def pic(p):
    return np.asarray(Image.open(p).convert("RGB"), np.float32)


def rms(a, b):
    return float(np.sqrt(((a - b) ** 2).mean()))


def match(key, job, frames):
    root = W / "out"
    rows, F = load(root), frames.split(",")
    err = {}
    for e in E:
        ref = [pic(root / f"runs/{key}-ref-{e}/f{f}.png") for f in F]
        err[e] = {}
        for n, r in rows.items():
            if n.startswith(f"{key}-q-{e}-"):
                err[e][r["spp"]] = float(
                    np.mean([rms(pic(root / f"runs/{n}/f{f}.png"), q) for f, q in zip(F, ref)])
                )
    # the target is what the noisiest of the four path tracers reaches with its largest count, or 32 samples of the median
    goal = float(np.median([max(err[e].items())[1] for e in E[:4]]))
    spp = {}
    for e in E[:4]:
        (a, x), (b, y) = sorted(err[e].items())[0], sorted(err[e].items())[-1]
        k = math.log(y / x) / math.log(b / a)
        spp[e] = max(4, round(b * (goal / y) ** (1 / k)))
        print(
            f"{e:8s}",
            {s: round(v, 2) for s, v in sorted(err[e].items())},
            "->",
            spp[e],
            "samples for",
            round(goal, 2),
        )
    spp["fast"], spp["path"] = 64, max(8, round(spp["path"] / 4) * 4)
    print("fast    ", {s: round(v, 2) for s, v in sorted(err["fast"].items())})
    o = lambda e: PRE if e in ("stable", "dev") else ["k=4"] if e == "path" else []
    J = []
    for r, order in enumerate((E, E[::-1], ("dev", "fast", "blender", "path", "stable"))):
        J += [
            dict(name=f"{key}-hd-{e}-{r}", job=job, engine=e, size="1920x1080", spp=spp[e], at=F[0], opt=o(e))
            for e in order
        ]
    J += [
        dict(
            name=f"{key}-clip-{e}",
            job=job,
            engine=e,
            size="960x540",
            spp=spp[e],
            at="0-96",
            opt=o(e),
            limit=7000,
        )
        for e in ("fast", "blender", "stable", "dev", "path")
    ]
    (W / f"plans/{key}-matched.json").write_text(json.dumps(J, indent=1))


def report(key, root):
    rows, out = load(root), {}
    F = rows[f"{key}-ref-blender"]["at"].split(",")
    for e in E:
        c, ref = rows[f"{key}-clip-{e}"], [pic(root / f"runs/{key}-ref-{e}/f{f}.png") for f in F]
        name = (lambda f: f"f_{int(f):04d}.png") if e == "blender" else (lambda f: f"f{f}.png")
        d = root / f"runs/{key}-clip-{e}"
        look = [pic(root / f"runs/{key}-ref-blender/f{f}.png") for f in F]
        hd = [rows[f"{key}-hd-{e}-{k}"] for k in range(3)]
        x = dict(
            samples=c["spp"],
            clip=c["wall"],
            hd=[round(float(np.mean(h["frames"])), 2) for h in hd],
            hd_wall=[h["wall"] for h in hd],
            hd_memory=max(h["gpu_mem"] for h in hd),
            clip_memory=c["gpu_mem"],
            ram=c["rss"],
            cpu=c["cpu"],
            gpu=c["gpu"],
        )
        if d.exists():
            t = time.time()
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-framerate",
                    "24",
                    "-start_number",
                    "0",
                    "-i",
                    str(d / ("f_%04d.png" if e == "blender" else "f%d.png")),
                    "-c:v",
                    "libx264",
                    "-crf",
                    "14",
                    "-pix_fmt",
                    "yuv420p",
                    str(root / f"{key}-{e}.mp4"),
                ],
                check=True,
            )
            x["total"] = round(c["wall"] + time.time() - t, 1)
            q = [pic(d / name(f)) for f in F]
            x["error"] = round(float(np.mean([rms(a, b) for a, b in zip(q, ref)])), 2)
            x["ssim"] = round(
                float(np.mean([ssim(a, b, channel_axis=2, data_range=255) for a, b in zip(q, ref)])), 4
            )
            x["pictures"] = len(list(d.glob("*.png")))
        x["from_blender"] = round(float(np.mean([rms(a, b) for a, b in zip(ref, look)])), 1)
        x["quality"] = {
            r["spp"]: dict(
                seconds=round(float(np.mean(r["frames"][-1:] if e == "blender" else r["frames"])), 2),
                error=round(
                    float(np.mean([rms(pic(root / f"runs/{n}/f{f}.png"), b) for f, b in zip(F, ref)])), 2
                ),
            )
            for n, r in rows.items()
            if n.startswith(f"{key}-q-{e}-")
        }
        out[e] = x
        print(e, x)
    (root / f"{key}.json").write_text(json.dumps(out, indent=1))


if sys.argv[1] == "match":
    match(*sys.argv[2:5])
else:
    report(sys.argv[2], W / (sys.argv[3] if len(sys.argv) > 3 else "out"))
