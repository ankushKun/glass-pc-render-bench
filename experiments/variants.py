"""Changed copies of the scenes for the experiments.
variants.py   job/ -> job-few-lamps, job-tank, job-faint, job-held, job-nocoat; job-ram/ -> job-ram-still, if there is one"""

import json
import shutil
import struct
from pathlib import Path

W = Path(__file__).resolve().parent.parent
LAMP, MAT, CAM, SPIN = 11 * 4, 17 * 4, 10 * 4, 16 * 4


def copy(name):
    d = W / name
    shutil.copytree(W / "job", d, dirs_exist_ok=True)
    return d


def rows(file, size):
    b = (W / "job" / file).read_bytes()
    return [b[i : i + size] for i in range(0, len(b), size)]


def beside_tank(r):
    x, y, *_ = struct.unpack("<11f", r)
    return abs(abs(x - 1.52) - 0.36) < 0.01 and abs(y - 3.05) < 0.01


lamps = rows("light.bin", LAMP)
# only the photographer's lamps in front of the case
(copy("job-few-lamps") / "light.bin").write_bytes(
    b"".join(r for r in lamps if struct.unpack("<11f", r)[2] > 2.5)
)
# without the two lamps beside the coolant tank
(copy("job-tank") / "light.bin").write_bytes(b"".join(r for r in lamps if not beside_tank(r)))

# white paint with an emission of 0.0005
i = json.loads((W / "job/scene.json").read_text())["materials"].index("white")
m = bytearray((W / "job/mat.bin").read_bytes())
m[i * MAT + 20 : i * MAT + 32] = struct.pack("<3f", 0.0005, 0.0005, 0.0005)
(copy("job-faint") / "mat.bin").write_bytes(m)

# camera and fans held still, to see flicker
held = copy("job-held")
cam = rows("cam.bin", CAM)
(held / "cam.bin").write_bytes(cam[62] * len(cam))
s = bytearray((W / "job/spin.bin").read_bytes())
for k in range(len(s) // SPIN):
    s[k * SPIN + 56 : k * SPIN + 60] = struct.pack("<f", 0.0)
(held / "spin.bin").write_bytes(s)

# every material without its clear coat
m = bytearray((W / "job/mat.bin").read_bytes())
for k in range(len(m) // MAT):
    m[k * MAT + 48 : k * MAT + 52] = struct.pack("<f", 0.0)
(copy("job-nocoat") / "mat.bin").write_bytes(m)

# picture 34 of the ram, with wool that stands still while the shutter is open
if (W / "job-ram/anim/wool_0034.bin").exists():
    s = W / "job-ram-still"
    (s / "anim").mkdir(parents=True, exist_ok=True)
    for f in [*(W / "job-ram").glob("*.*")]:
        shutil.copy(f, s / f.name)
    for f in ("scarf_0034", "scarf_uv", "wool_strands"):
        shutil.copy(W / f"job-ram/anim/{f}.bin", s / "anim")
    b = bytearray((W / "job-ram/anim/wool_0034.bin").read_bytes())
    for k in range(8, len(b), 80):  # a knot is ten numbers for the open shutter and ten for the closed one
        b[k + 40 : k + 80] = b[k : k + 40]
    (s / "anim/wool_0034.bin").write_bytes(b)
print("done")
