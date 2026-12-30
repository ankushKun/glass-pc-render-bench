# Glass PC render bench

Three demanding scenes, five renderers: [Bloodshot](https://github.com/anomalyco/bloodshot) 0.1.1 and dev, [Blender](https://www.blender.org) Cycles, [three-gpu-pathtracer](https://github.com/gkjohnson/three-gpu-pathtracer), and plain [three.js](https://threejs.org).

![A rubber duck, a liquid-cooled PC and a ram in sunglasses](results/images/cover-three.jpg)

| Scene | What it stresses | Watch |
|---|---|---|
| **Glass PC** | 1.48 million triangles, 28 area lights, coolant inside glass, woven cables, spinning fans | [race](results/videos/race-pc.mp4) |
| **Memory leak** | Simulated water, a new surface of 310,000 to 396,000 triangles in every picture, inside a glass tank with rubber ducks | [race](results/videos/race-leak.mp4) |
| **More RAM** | Simulated wool (74,942 strands, 749,420 segments) and a simulated scarf in the wind of a fan | [race](results/videos/race-ram.mp4) |

Each clip is 96 pictures at 24 a second, with motion blur and depth of field. Every renderer loads the same scene files. In the race videos, all five draw at the speed they were measured at, sped up.

## Results

![The winner depends on the scene](results/images/chart-scenes.png)

Apple M3 Pro (14 graphics cores, 18 GB), macOS 27.2.1, 29 and 30 December 2026. Bloodshot dev is commit `95dba65`.

| Seconds | Bloodshot 0.1.1 | Bloodshot dev | Blender 5.3 | three.js path traced | three.js fast |
|---|---|---|---|---|---|
| **Glass PC**, whole clip to MP4 | **288** | 355 | 379 | 860 | 56 |
| One picture at 1920x1080 | **11.5** | 14.2 | 14.1 | 27.0 | 1.3 |
| **Memory leak**, whole clip to MP4 | 270 | 308 | **240** | 690 | 29 |
| One picture at 1920x1080 | 10.3 | 11.9 | **7.8** | 18.2 | 0.7 |
| **More RAM**, whole clip to MP4 | 1,944 | 2,097 | **299** | 2,294 | 73 |
| One picture at 1920x1080 | 70.1 | 75.3 | **11.5** | 82.7 | 1.0 |

| Samples per pixel, and the error they reach (RMS, 0-255) | Bloodshot 0.1.1 | Bloodshot dev | Blender 5.3 | three.js path traced | three.js fast |
|---|---|---|---|---|---|
| Glass PC | 32, 4.43 | 32, 4.45 | 44, 4.49 | 64, 4.51 | 64, 9.91 |
| Memory leak | 29, 3.12 | 29, 3.05 | 35, 3.12 | 56, 3.85 | 64, 2.26 |
| More RAM | 31, 2.81 | 33, 2.80 | 28, 2.83 | 104, 2.97 | 64, 2.72 |

| Extra graphics memory | Bloodshot 0.1.1 | Bloodshot dev | Blender 5.3 | three.js path traced | three.js fast |
|---|---|---|---|---|---|
| Glass PC, 1920x1080 | 5.5 GB | 5.2 GB | 12.7 GB | 6.1 GB | 2.4 GB |
| Memory leak, 1920x1080, one picture | 4.3 GB | 4.3 GB | 12.4 GB | 5.6 GB | 1.7 GB |
| Memory leak, whole clip at 960x540 | 11.5 GB | 11.3 GB | 9.5 GB | 6.4 GB | 1.2 GB |
| More RAM, 1920x1080 | 5.6 GB | 7.0 GB | 11.8 GB | 5.7 GB | 1.9 GB |

The path tracers are matched to the same error, so their times can be compared. The one exception is the three.js path tracer on the water, which stayed noisier than the rest. **three.js fast can't be compared that way:** it is normal rasterised three.js averaged over many passes. Its low error only says that it agrees with itself. Its glass and water are approximations, and its water nearly disappears.

### The same picture in five renderers

![The water scene in five strips](results/images/strips-leak.jpg)
![The wool scene in five strips](results/images/strips-ram.jpg)
![The PC in five strips](results/images/strips-pc.jpg)

Differences to Blender, five times brighter, from the clean references: [PC close-up](results/images/delta-pc-62.png), [PC wide](results/images/delta-pc-0.png), [water](results/images/delta-leak.png), [wool](results/images/delta-ram.png).

## What we learned

- **Glass and many lights:** Bloodshot 0.1.1 is the fastest path tracer here, 24% less time than Blender.
- **Water:** Blender wins by 11%. Bloodshot also needs the most memory for the clip, because the film loads the water for all 96 pictures at the start.
- **Wool:** Blender needs 299 seconds, Bloodshot more than half an hour. One sample of wool gets more expensive the more samples you ask for: 0.31 seconds at 8 samples, 2.7 at 256.
- **Bloodshot dev is slower than 0.1.1** in all three scenes, by 8 to 23%.
- **A similar growth in the PC scene is already fixed.** [#813](https://github.com/anomalyco/bloodshot/pull/813) landed 46 minutes after the report. With `c5612c0`, a 768-sample picture takes 73 seconds instead of 111.
- **Part of that is gone again.** `5c37f59`, 17 commits later on the same morning, needs 85 seconds for that picture. At 32 samples it traces about 30% slower than 0.1.1, up from 22%. The wool is unchanged.
- **The three.js path tracer** gets glass and water right in a browser. It has no hair, so the wool becomes 4.5 million triangles, and it still finishes close to Bloodshot.

![Wool gets slower with every sample](results/images/chart-wool.png)

## How it was measured

- **Same quality first, then speed.** Each engine rendered two or three frames at a few sample counts and once very clean (768 samples for the PC, 512 for the water, 256 for the wool). The error against its own clean picture gave the sample count for the timed runs.
- **One job at a time**, measured from launch to exit, with a pause in between. The 1920x1080 stills ran in three rounds with a changing order. Each clip ran once per engine.
- **Same noise filter:** Open Image Denoise on the graphics chip, with prefiltered albedo and normal guides.
- **Same colour:** AgX with medium-high contrast. Up to 16 bounces, 180 degree shutter.
- **Memory** is the peak of the graphics driver's "in use system memory" above its idle level.
- **The simulations are not part of the timing.** Water is Blender's own liquid simulation at 128 cells, made once. Wool and scarf are simulated in `scene/ram.py`. All renderers draw the same result.

### Limits

- One machine. Normal desktop apps were open, so the graphics chip was sometimes up to a third busy before a run started.
- **Hair is not the same everywhere.** Bloodshot grows 14 strands from each simulated lock with its own hair primitive and shading. Blender gets the same number of strands as curves with its hair shading. Both three.js renderers get three-sided tubes with a normal surface.
- three-gpu-pathtracer has no motion blur, so each picture is the average of four or eight moments. Its WebGPU version is marked as not yet stable.
- **The three.js pictures and clips of the ram here still show the scarf with its pattern upside down,** so its stripes sit in the wrong places and light up in the delta pictures. That was a mistake in my loader (`render/common.js`), fixed on 30 December 2026. With the fix, the clean picture 94 of the path tracer is 10.0 RMS from Blender instead of 20.7. The clips were not timed again.
- Bloodshot's area lights are solid panels, Cycles' are not. In the PC scene, two of them show up as dark strips in the glass. In the other two scenes all lamps stand in front, where nobody sees their backs.
- Bloodshot 0.1.1 writes 8-bit pictures here, because 16-bit output didn't work with a lens. Dev writes 16-bit.
- The browser was Chromium 158. `setup.sh` installs the version that the pinned `playwright-core` asks for, so three.js pictures can differ slightly.

## Run it

You need an Apple Silicon Mac with Xcode command line tools, Blender 5.3, Node 22 or later, [uv](https://docs.astral.sh/uv/) and ffmpeg.

```sh
./setup.sh                                          # about 2 minutes: engines, PC scene, films
scene/more.sh                                       # about 15 minutes: water and wool, 1.6 GB
python3 render/bench.py plans/1-quality.json        # about 25 minutes: PC, samples against error
python3 render/bench.py plans/2-matched.json        # about 50 minutes: PC, 1920x1080 stills and clips
python3 render/bench.py plans/3-leak-quality.json   # about 10 minutes
python3 render/bench.py plans/5-leak-matched.json   # about 30 minutes
python3 render/bench.py plans/4-ram-quality.json    # about an hour, almost all of it Bloodshot's clean wool
python3 render/bench.py plans/6-ram-matched.json    # about 2 hours
```

Then `score.py` and `final.py` sum up the PC, `scenes.py report leak` and `scenes.py report ram` the others, and `race.py` draws the race videos. Run them with `uv run --no-project --with numpy,pillow,scikit-image python render/...`.

Bloodshot's setup installs Open Image Denoise in `~/.local/opt`. To use another copy, set `BLOODSHOT_SKIP_OIDN=1` and point `OIDN_LIB` at its `libOpenImageDenoise.dylib`. `BLENDER` sets another path to Blender. Finished runs are skipped, so a stopped plan can be started again. The liquid simulation may come out slightly different on another machine, so the measured water is in the [release](../../releases).

## Experiments

These back the [Bloodshot feedback issue](https://github.com/anomalyco/bloodshot/issues/801). Run them with `experiments/run.sh NAME`.

| Name | What it shows |
|---|---|
| `commits` | Trace time of five commits between 0.1.1 and dev |
| `samples` | What one sample costs as the number of samples grows, on the PC |
| `tree` | The light tree on and off |
| `lamps` | One-sided lamps showing up as dark panels in glass |
| `faint` | White paint turning black with an emission of 0.0005 |
| `held` | Flicker with a held camera |
| `wool` | Hair shading, moving hair, and what one sample of wool costs as their number grows |
| `flat` | The same without Bloodshot's flat sample loop |
| `coat` | White panels with and without a clear coat |

The measured numbers are in [timings.json](results/experiments/timings.json) and [timings-2.json](results/experiments/timings-2.json). The issue also uses a fourth scene, a bedroom, for its 6-lamp and screen text tests. That scene is not in this repo.

## What is where

| | |
|---|---|
| `scene/` | `build.py` (PC), `leak.py` (water), `ram.py` (wool and cloth), their textures, and `kit.py`, which they share |
| `render/bench.blood` | The Bloodshot film for all scenes. `mkblood.py` copies it into both engine folders |
| `render/` | One loader per renderer, `bench.py` (runs and measures), and the scripts for quality, summaries, deltas and race videos |
| `plans/` | The exact runs, with sample counts and options |
| `results/results.jsonl` | Every measured run. `leak-` and `ram-` are the water and the wool, the rest is the PC |
| `results/runs/` | The stills: `ref-*` clean references, `q-*` quality steps, `hd-*` 1920x1080 |
| `results/videos/` | All clips and the races |
| [Releases](../../releases) | Every frame of all fifteen clips, the repeat rounds, the experiment frames, and the built scenes |

A scene folder holds `parts.glb` (shapes), raw float tables for objects, moving parts, materials, lamps and the camera, PNG textures, and in `anim/` a new mesh or a new set of hair locks for every picture. `scene/kit.py` describes the files.

## License

[MIT](LICENSE), for the code, the scenes and the renders.

## Credits

`render/agx.glsl` and the AgX code in `render/post.py` follow Bloodshot's colour grading, so three.js pictures get the same look. Bloodshot is Copyright (c) 2026 Anomaly, under the [MIT License](THIRD-PARTY-LICENSE).
