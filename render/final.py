"""final.py [out]   Encodes the clips and sums up time, quality, memory and repeatability"""

import json, subprocess, sys, time, numpy as np
from pathlib import Path
from PIL import Image
from skimage.metrics import structural_similarity as ssim

W = Path(__file__).resolve().parent.parent / (sys.argv[1] if len(sys.argv) > 1 else "out")
R = W / "runs"
rows = {r["name"]: r for r in map(json.loads, (W / "results.jsonl").read_text().splitlines())}
g = lambda p: np.asarray(Image.open(p).convert("RGB"), np.float32)
out = {}
for e in ("blender", "stable", "dev", "path", "fast"):
    d = R / f"clip-{e}"
    r = rows[f"clip-{e}"]
    pat = "f_%04d.png" if e == "blender" else "f%d.png"
    fp = lambda i: d / (pat % i)
    n = sum(fp(i).exists() for i in range(96))
    t = time.time()
    mp4 = W / f"{e}.mp4"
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
            str(d / pat),
            "-c:v",
            "libx264",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            str(mp4),
        ],
        check=True,
    )
    enc = time.time() - t
    ref = [g(R / f"ref-{e}/f{f}.png") for f in (0, 62, 92)]
    c = [g(fp(f)) for f in (0, 62, 92)]
    err = [float(np.sqrt(((a - b) ** 2).mean())) for a, b in zip(c, ref)]
    s = [float(ssim(a, b, channel_axis=2, data_range=255)) for a, b in zip(c, ref)]
    rep = [
        np.abs(g(R / f"hd-{e}-0/f{f}.png") - g(R / f"hd-{e}-{k}/f{f}.png")).max()
        for f in (0, 62, 92)
        for k in (1, 2)
    ]
    fr = r["frames"][1:]
    hd = [rows[f"hd-{e}-{k}"] for k in range(3)]
    per = [float(np.mean(h["frames"])) for h in hd]
    out[e] = dict(
        clip_wall=r["wall"],
        enc=round(enc, 2),
        total=round(r["wall"] + enc, 1),
        per=round(float(np.mean(fr)), 3),
        p95=round(float(np.percentile(fr, 95)), 2),
        pictures=n,
        err=round(float(np.mean(err)), 2),
        sim=round(float(np.mean(s)), 4),
        hd=[round(p, 2) for p in per],
        hd_wall=[h["wall"] for h in hd],
        gpu=r["gpu"],
        mem=r["gpu_mem"],
        hdmem=max(h["gpu_mem"] for h in hd),
        rss=r["rss"],
        cpu=r["cpu"],
        repeat_max_diff=float(max(rep)),
        mb=round(mp4.stat().st_size / 1e6, 1),
    )
    print(e, out[e])
(W / "final.json").write_text(json.dumps(out, indent=1))
