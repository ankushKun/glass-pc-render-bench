"""score.py [out|results]   Quality of the finished runs. Noise: distance to the engine's own very clean picture. Look: distance of the clean pictures to Blender's"""

import json, sys, numpy as np
from pathlib import Path
from PIL import Image
from skimage.metrics import structural_similarity as ssim

W = Path(__file__).resolve().parent.parent / (sys.argv[1] if len(sys.argv) > 1 else "out")
R = W / "runs"
rows = {r["name"]: r for r in map(json.loads, (W / "results.jsonl").read_text().splitlines())}
F = (0, 62, 92)


def pic(n, f):
    p = [R / n / f"f{f}.png"]
    return np.asarray(Image.open(p[0]).convert("RGB"), np.float32) / 255


def cmp(a, b):
    d = a - b
    return (
        float(np.sqrt((d**2).mean())) * 255,
        float(ssim(a, b, channel_axis=2, data_range=1)),
        float(np.percentile(np.abs(d).max(-1), 99)) * 255,
    )


res = {}
for n, r in rows.items():
    if not n.startswith("q-") or f"ref-{r['engine']}" not in rows:
        continue
    m = np.array([cmp(pic(n, f), pic(f"ref-{r['engine']}", f)) for f in F])
    res[n] = m.mean(0).tolist()
    s = r["frames"]
    print(
        f"{n:22s} {np.mean(s if r['engine'] != 'blender' else s[1:]):6.2f} s a picture | rms error {m[:, 0].mean():5.2f}  ({' '.join(f'{x:.2f}' for x in m[:, 0])})  similarity {m[:, 1].mean():.4f}  worst 1% {m[:, 2].mean():5.1f}"
    )
if "ref-blender" in rows:
    for e in ("stable", "dev", "path", "fast"):
        if f"ref-{e}" in rows:
            m = np.array([cmp(pic(f"ref-{e}", f), pic("ref-blender", f)) for f in F])
            res["look-" + e] = m.mean(0).tolist()
            print(
                f"look {e:8s} against Blender: rms {m[:, 0].mean():5.2f} ({' '.join(f'{x:.1f}' for x in m[:, 0])}) similarity {m[:, 1].mean():.4f}"
            )
(W / "scores.json").write_text(json.dumps(res, indent=1))
