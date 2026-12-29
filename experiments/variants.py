"""Changed copies of the scene for the experiments. variants.py   job/ -> job-few-lamps, job-tank, job-faint, job-held"""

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
print("job-few-lamps, job-tank, job-faint, job-held")
