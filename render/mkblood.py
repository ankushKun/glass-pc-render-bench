"""Puts render/bench.blood into an engine folder. mkblood.py ENGINE JOB [pass]

ENGINE is a folder in engines/. The film is written for dev; other engines get 8-bit pictures, because
0.1.1 can't write 16-bit ones with a lens or a grade. Also writes JOB/order.bin: where each part is in parts.glb.
pass: area lights through push_area_light with cast_shadow false (experiment 4); needs a dev engine"""

import json
import struct
import sys
from pathlib import Path

import numpy as np

engine, job = sys.argv[1], Path(sys.argv[2])
W = Path(__file__).resolve().parent.parent
glb = (job / "parts.glb").read_bytes()
g = json.loads(glb[20 : 20 + struct.unpack("<I", glb[12:16])[0]])
names = [g["nodes"][i]["name"] for i in g["scenes"][0]["nodes"]]
info = json.loads((job / "scene.json").read_text())
np.array([names.index(p) for p in info["parts"]], "<f4").tofile(job / "order.bin")

film = (W / "render/bench.blood").read_text()


def change(old, new):
    global film
    assert film.count(old) == 1, old
    film = film.replace(old, new)


if engine != "dev":
    change("deep: true, ", "")
if "pass" in sys.argv[3:]:
    a = film.index("        let x = pole.cross(d).unit()")
    b = film.index("    }\n}\n", a)
    film = (
        film[:a]
        + """        s.push_area_light(r.card, bloodshot.AreaLight {
            position: p, target: p.add(d), up: pole, width: r.lamp[q + 6], height: r.lamp[q + 7]
            flux: v(r.lamp[q + 8], r.lamp[q + 9], r.lamp[q + 10]), one_sided: true, cast_shadow: false
        })
"""
        + film[b:]
    )
(W / "engines" / engine / "src/examples/flagship/bench.blood").write_text(film)
