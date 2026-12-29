# Glass PC render bench

One demanding scene, five renderers: [Bloodshot](https://github.com/anomalyco/bloodshot) 0.1.1 and dev, [Blender](https://www.blender.org) Cycles, [three-gpu-pathtracer](https://github.com/gkjohnson/three-gpu-pathtracer), and plain [three.js](https://threejs.org).

![The same frame in four path tracers](results/images/1-all-renderers.png)

The scene is a camera flight through a glass-cased, water-cooled PC. It has 7,553 objects, 1.48 million triangles, 28 area lights, coolant inside glass, woven cables, spinning fans with motion blur, and shallow focus. Every renderer loads the same scene files.

[Watch all five side by side](results/videos/comparison.mp4)

## Results

Apple M3 Pro (14 graphics cores, 18 GB), macOS 27.2.1, 29 December 2026.

| | Bloodshot 0.1.1 | Bloodshot dev | Blender 5.3 | three.js path traced | three.js fast |
|---|---|---|---|---|---|
| **Whole clip**, 96 pictures at 960x540, launch to MP4 | **288 s** | 355 s | 379 s | 860 s | 56 s |
| **One picture** at 1920x1080, middle of 3 rounds | **11.5 s** | 14.2 s | 14.1 s | 27.0 s | 1.3 s |
| Samples per pixel | 32 | 32 | 44 | 64 | 64 |
| Error against its own clean picture (RMS, 0-255) | 4.43 | 4.45 | 4.49 | 4.51 | 9.91 |
| Flicker with a held camera (mean, 0-255) | 3.3 | 3.2 | 3.1 | 3.8 | 0 |
| Extra graphics memory at 1920x1080 | 5.5 GB | 5.2 GB | 12.7 GB | 6.1 GB | 2.4 GB |
| Processor time for the clip | 7 s | 8 s | 56 s | 413 s | 33 s |
| Largest pixel change between repeat runs | 0 | 0 | 1 | 43 | 1 |

The four path tracers are matched to the same error, so their times can be compared directly. **three.js fast can't be compared that way:** it is normal rasterised three.js averaged over many passes, and its glass, coolant and reflections are only approximations.

![Glass up close](results/images/glass-close-up.png)

The dark strip in Bloodshot's glass comes from two lamps beside the tank. Bloodshot treats area lights as solid panels, and Cycles doesn't. Without those two lamps the difference nearly disappears; see `lamps` under [Experiments](#experiments).

## How it was measured

- **Same quality first, then speed.** Each engine rendered three frames (0, 62, 92) at 8, 32 and 128 samples and once at 768 (512 for three.js fast) as its own clean reference. The error of the first three against that reference gave the sample count for the timed runs.
- **One job at a time**, measured from launch to exit, with a pause in between. The 1920x1080 stills ran in three rounds with a changing order. The clip ran once per engine.
- **Same noise filter:** Open Image Denoise on the graphics chip, with prefiltered albedo and normal guides.
- **Same colour:** AgX with medium-high contrast. Up to 16 bounces, 180 degree shutter.
- **Memory** is the peak of the graphics driver's "in use system memory" above its idle level.

### Limits

- One machine and one scene. In a simpler room, Bloodshot's lead over Blender was larger.
- Normal desktop apps were open, so the graphics chip was sometimes up to a third busy before a run started.
- three-gpu-pathtracer has no motion blur, so each picture is the average of eight moments. Its WebGPU version is marked as not yet stable.
- Bloodshot 0.1.1 writes 8-bit pictures here, because 16-bit output didn't work with a lens. Dev writes 16-bit.
- The browser was Chromium 158. `setup.sh` installs the version that the pinned `playwright-core` asks for, so three.js pictures can differ slightly.

## Run it

You need an Apple Silicon Mac with Xcode command line tools, Blender 5.3, Node 22 or later, [uv](https://docs.astral.sh/uv/) and ffmpeg.

```sh
./setup.sh                                      # about 2 minutes: engines, scene, films
python3 render/bench.py plans/1-quality.json    # about 25 minutes: samples against error, clean references
python3 render/bench.py plans/2-matched.json    # about 50 minutes: 1920x1080 stills and the clips
uv run --no-project --with numpy,pillow,scikit-image python render/score.py
uv run --no-project --with numpy,pillow,scikit-image python render/final.py
```

Bloodshot's setup installs Open Image Denoise in `~/.local/opt`. To use another copy, set `BLOODSHOT_SKIP_OIDN=1` and point `OIDN_LIB` at its `libOpenImageDenoise.dylib`. `BLENDER` sets another path to Blender. Finished runs are skipped, so a stopped plan can be started again.

## Experiments

These back the [Bloodshot feedback issue](https://github.com/anomalyco/bloodshot/issues/801). Run them with `experiments/run.sh NAME`.

| Name | What it shows |
|---|---|
| `commits` | Trace time of five commits between 0.1.1 and dev |
| `samples` | What one sample costs as the number of samples grows |
| `tree` | The light tree on and off |
| `lamps` | One-sided lamps showing up as dark panels in glass |
| `faint` | White paint turning black with an emission of 0.0005 |
| `held` | Flicker with a held camera |

The measured numbers are in [results/experiments/timings.json](results/experiments/timings.json). The issue also uses a second scene, a bedroom, for its 6-lamp and screen text tests. That scene is not in this repo.

## What is where

| | |
|---|---|
| `scene/` | `build.py` models everything in Blender, `paint.py` draws the textures. Together they write `job/`, the neutral scene folder |
| `render/bench.blood` | The Bloodshot film. `mkblood.py` copies it into both engine folders |
| `render/` | One loader per renderer, `bench.py` (runs and measures), `score.py` and `final.py` (quality and summary) |
| `plans/` | The exact runs, with sample counts and options |
| `results/results.jsonl` | Every measured run |
| `results/runs/` | The stills: `ref-*` clean references, `q-*` quality steps, `hd-*` 1920x1080 |
| `results/videos/` | The five clips and the comparison |
| [Releases](../../releases) | Every frame of the five clips, the repeat rounds, the experiment frames, and the built scene |

The scene folder holds `parts.glb` (shapes), raw float tables for objects, spinning parts, materials, lamps and the camera, and PNG textures. The columns are described at the top of `scene/build.py` and in `render/blend.py`.

## License

[MIT](LICENSE), for the code, the scene and the renders.

## Credits

`render/agx.glsl` and the AgX code in `render/post.py` follow Bloodshot's colour grading, so three.js pictures get the same look. Bloodshot is Copyright (c) 2026 Anomaly, under the [MIT License](THIRD-PARTY-LICENSE).
