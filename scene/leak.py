"""Memory leak: a memory stick pours water into a tank of rubber ducks.
blender -b --factory-startup -P scene/leak.py -- OUT [RESOLUTION] [FIRST-LAST picture to write]"""

import shutil
import sys
import time

import openvdb

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403

A = sys.argv[sys.argv.index("--") + 1 :]
RES, N, WARM = int(A[1]) if len(A) > 1 else 176, 96, 34
FILL, TW, TD, TH, WALL, FLOOR = 0.80, 3.30, 1.80, 1.75, 0.045, 0.06

mat("table", (0.030, 0.034, 0.040), 0.22, coat=0.6)
mat("sky", (0, 0, 0), 1, e=(1.15, 1.15, 1.15), etex="sky_leak")
mat("glass", (1, 1, 1), 0, ior=1.5)
mat("water", (1, 1, 1), 0, ior=1.33, sig=(0.34, 0.075, 0.045))
mat("duck", (0.93, 0.58, 0.02), 0.30, coat=0.5)
mat("beak", (0.90, 0.16, 0.012), 0.32, coat=0.5)
mat("eye", (0.006, 0.006, 0.007), 0.08, coat=1)
mat("glint", (0.9, 0.9, 0.9), 0.2)
mat("pcb", (0.012, 0.070, 0.036), 0.34, coat=0.4)
mat("chip", (0.016, 0.016, 0.018), 0.34)
mat("gold", (0.94, 0.66, 0.26), 0.20, 1)
mat("steel", (0.60, 0.61, 0.62), 0.16, 1)
mat("tin", (0.70, 0.70, 0.70), 0.35, 1)
mat("note", (1, 1, 1), 0.75, tex="note")
mat("sticker", (1, 1, 1), 0.38, tex="stick_leak")
mat("tape", (0.55, 0.72, 0.76), 0.35)

put(B(16, 0.1, 12, 0), "table", T(0, -0.05, 0))
put(quad("backdrop", 26, 9), "sky", T(-1.0, 2.9, -4.6))
put(bucket("tank", TW, TH, TD, WALL, FLOOR), "glass", T(0, 0.002, 0))
# the note, stuck on the outside with a strip of tape
NOTE = T(1.12, 1.22, TD / 2 + 0.012) @ Rot("z", -5)
put(quad("note", 0.62, 0.62), "note", NOTE)
put(B(0.30, 0.09, 0.004, 0.0005, 1), "tape", NOTE @ T(0, 0.31, 0.004) @ Rot("z", 3))

# ---- the memory stick, held by two rods
DY, SW, SH = 2.92, 2.66, 0.62
M0 = T(0, DY, 0) @ Rot("z", -3.5)
put(B(SW, SH, 0.028, 0.004), "pcb", M0)
chip, lead = B(0.235, 0.27, 0.030, 0.004), B(0.010, 0.020, 0.012, 0.001, 1)
for i in range(8):
    x = (i - 3.5) * 0.312 + (0.05 if i > 3 else -0.05)
    for s in (1, -1):
        C = M0 @ T(x, 0.045, s * 0.030)
        put(chip, "chip", C)
        if s > 0:
            for k in range(10):
                for e in (-1, 1):
                    put(lead, "tin", C @ T((k - 4.5) * 0.022, e * 0.142, -0.010))
for i in range(116):
    x = (i - 57.5) * 0.0216
    if abs(x - 0.16) > 0.03:
        for s in (1, -1):
            put(B(0.0155, 0.085, 0.003, 0), "gold", M0 @ T(x, -SH / 2 + 0.046, s * 0.0150))
put(quad("sticker", 1.36, 0.27, ((0, 0), (1, 0), (1, 1), (0, 1))), "sticker", M0 @ T(-0.52, 0.05, 0.0475))
rod = lathe("rod", [(0, 0), (0.030, 0), (0.030, 3.0), (0, 3.0)], 40)
grip = lathe(
    "grip",
    [(0, 0), (0.060, 0), (0.066, 0.006), (0.066, 0.15), (0.058, 0.16), (0, 0.16)],
    96,
    teeth=32,
    deep=0.05,
)
for x in (-1.02, 1.02):
    put(rod, "steel", M0 @ T(x, SH / 2 + 0.05, 0))
    put(grip, "steel", M0 @ T(x, SH / 2 - 0.02, 0))
    [put(B(0.17, 0.20, 0.022, 0.006), "steel", M0 @ T(x, SH / 2 - 0.05, s * 0.055)) for s in (-1, 1)]

# ---- ducks
duck = blob(
    "duck",
    [
        ((0, 0.02, 0), (0.30, 0.205, 0.235), None),
        ((-0.05, -0.05, 0), (0.24, 0.17, 0.21), None),
        ((0.17, 0.10, 0), (0.15, 0.17, 0.16), None),
        ((-0.27, 0.13, 0), (0.10, 0.075, 0.10), Rot("z", -38)),
        ((-0.33, 0.19, 0), (0.055, 0.035, 0.06), Rot("z", -45)),
        ((0.21, 0.325, 0), (0.165, 0.16, 0.155), None),
        ((-0.03, 0.07, 0.195), (0.17, 0.095, 0.06), Rot("z", -12)),
        ((-0.03, 0.07, -0.195), (0.17, 0.095, 0.06), Rot("z", -12)),
    ],
    0.012,
    5,
)
beak = blob(
    "beak",
    [
        ((0.375, 0.315, 0), (0.085, 0.022, 0.085), Rot("z", 10)),
        ((0.365, 0.285, 0), (0.070, 0.018, 0.070), Rot("z", -8)),
        ((0.33, 0.30, 0), (0.05, 0.035, 0.06), None),
    ],
    0.008,
    3,
)
eye = ball("eye", 1, 4)
EYES = [T(0.325, 0.378, s * 0.092) @ S(0.030, 0.036, 0.024) for s in (-1, 1)]
GLINT = [T(0.350, 0.392, s * 0.102) @ S(0.0085) for s in (-1, 1)]
#        x, z, facing, size, beat, upside down
DUCKS = [
    (-0.98, 0.18, -28, 1.0, 0.0, 0),
    (0.98, -0.12, 205, 0.92, 1.7, 0),
    (0.10, 0.50, -75, 0.62, 3.1, 0),
    (-0.42, -0.52, 60, 0.70, 4.4, 0),
    (1.22, 0.52, -50, 0.50, 2.3, 1),
]


LEVEL, RISE = 0.690, 0.0074  # the mean water line, measured on the finished simulation


def duck_at(i, f):
    x, z, turn, size, b, flip = DUCKS[i]
    t = (f + WARM) / 24
    grow = min(1, (f + WARM) / 30)
    w = 2.1 / math.sqrt(size)
    y = max(FLOOR + 0.74, LEVEL + RISE * (f + WARM)) + 0.045 * grow * math.sin(w * 2.2 * t + b) * size**0.3
    out = 0.05 * grow * t * (1 if x > 0 else -1) * (0.35 if abs(x) > 0.9 else 1)
    tilt = 9 * grow * math.sin(w * 2.0 * t + b + 1.1)
    roll = 8 * grow * math.sin(w * 1.7 * t + 2 * b)
    x, z = max(-1.24, min(1.24, x + out)), z + 0.03 * math.sin(t * 1.3 + b)
    return (
        T(x, y + (0.03 if not flip else 0.02) * size, z)
        @ Rot("y", turn + 10 * math.sin(t * 0.8 + b))
        @ Rot("z", tilt)
        @ Rot("x", roll + (180 if flip else 0))
        @ S(size)
    )


moves = []
for f in range(N):
    r = []
    for i in range(len(DUCKS)):
        a, z = duck_at(i, f), duck_at(i, f + 0.5)
        r += (
            [(duck, "duck", a, z), (beak, "beak", a, z)]
            + [(eye, "eye", a @ q, z @ q) for q in EYES]
            + [(eye, "glint", a @ q, z @ q) for q in GLINT]
        )
    moves.append(r)

# ---- light
W2, WARMTH = np.array((1.0, 0.97, 0.92)), np.array((1.0, 0.72, 0.45))
area((-1.4, 5.8, 4.6), (0, 1.0, 0), 2.6, 1.6, W2 * 130)
area((6.0, 3.0, 4.2), (0, 1.0, 0), 1.1, 2.8, WARMTH * 100)
area((-6.2, 2.6, 3.8), (0, 1.1, 0), 1.1, 2.8, np.array((0.45, 0.75, 1.0)) * 95)
keys = [
    (0, (1.35, 3.50, 3.60), (0.05, 2.66, 0), (3.0, 34, 6.3)),
    (34, (1.75, 2.45, 4.25), (0.02, 1.85, 0), (1.0, 34, 6.3)),
    (66, (0.55, 1.75, 3.80), (-0.15, 1.36, 0), (-1.5, 37, 5.6)),
    (95, (-0.55, 1.66, 2.75), (-0.66, 1.46, 0.05), (0, 41, 4.0)),
    (125, (-0.85, 1.7, 2.3), (-0.76, 1.55, 0.05), (0, 42, 4.0)),
]
cam = camera(
    keys,
    [
        (0, (0.0, 2.85, 0.05)),
        (34, (0.05, 2.0, 0.1)),
        (66, (-0.3, 1.35, 0.45)),
        (95, (-0.82, 1.5, 0.30)),
        (125, (-0.82, 1.6, 0.30)),
    ],
    N,
)
extra = write_moves(moves)
write(
    cam,
    ["note", "stick_leak", "sky_leak"],
    env=(0.05, 0.06, 0.075),
    moving=extra,
    anim=[dict(name="water", material="water", kind="mesh")],
    title="Memory leak",
)

# ---- water: Blender's own liquid simulation, only the finished surface is kept
t0 = time.time()
up = lambda x, y, z: (x, -z, y)
sc.gravity = (0, 0, -9.81 * 4.2)
sc.render.fps = 24
IN = (TW / 2 - WALL - 0.006, TD / 2 - WALL - 0.006)
TOP = DY - SH / 2 + 0.02


def cube(name, at, size, turn=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=up(*at))
    o = bpy.context.object
    o.name, o.scale = name, (size[0], size[2], size[1])
    return o


def fluid(o, kind):
    m = o.modifiers.new("Fluid", "FLUID")
    m.fluid_type = kind
    return m


dom = cube("domain", (0, (FLOOR + 0.006 + TOP) / 2, 0), (2 * IN[0], TOP - FLOOR - 0.006, 2 * IN[1]))
d = fluid(dom, "DOMAIN").domain_settings
d.domain_type, d.resolution_max, d.use_adaptive_timesteps = "LIQUID", RES, True
d.cfl_condition, d.timesteps_max, d.timesteps_min = 3, 6, 2
cache = OUT / "fluid-cache"
shutil.rmtree(cache, ignore_errors=True)
d.cache_directory, d.cache_type, d.cache_frame_start, d.cache_frame_end = str(cache), "ALL", 1, WARM + N
d.use_mesh, d.mesh_scale, d.use_speed_vectors, d.mesh_particle_radius = True, 2, True, 1.6
d.mesh_smoothen_pos, d.mesh_smoothen_neg, d.particle_radius = 2, 1, 1.2
d.use_diffusion, d.surface_tension = True, 0.02
pool = cube("pool", (0, FLOOR + FILL / 2 - 0.05, 0), (2 * IN[0] + 0.4, FILL + 0.1, 2 * IN[1] + 0.4))
fluid(pool, "FLOW").flow_settings.flow_type = "LIQUID"
pool.modifiers[-1].flow_settings.flow_behavior = "GEOMETRY"
for i, (x, w) in enumerate(((-0.95, 0.045), (-0.46, 0.15), (0.02, 0.05), (0.44, 0.20), (0.96, 0.045))):
    q = (M0 @ np.array((x, -SH / 2 - 0.045, 0, 1)))[:3]
    o = cube(f"leak{i}", q, (w, 0.05, 0.05))
    s = fluid(o, "FLOW").flow_settings
    s.flow_type, s.flow_behavior, s.use_initial_velocity, s.velocity_coord = (
        "LIQUID",
        "INFLOW",
        True,
        (0.15 * (i % 2 * 2 - 1), 0.25 * ((i % 3) - 1), -1.6),
    )
V, F = blob(
    None,
    [
        ((0, 0.02, 0), (0.30, 0.205, 0.235), None),
        ((0.17, 0.10, 0), (0.15, 0.17, 0.16), None),
        ((-0.27, 0.13, 0), (0.10, 0.075, 0.10), None),
        ((0.21, 0.325, 0), (0.165, 0.16, 0.155), None),
    ],
    0.05,
    2,
)
C3 = np.array(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1.0)))
from mathutils import Matrix  # noqa: E402

for i in range(len(DUCKS)):
    me = D.meshes.new("hull")
    me.from_pydata([up(*v) for v in V], [], F)
    o = D.objects.new(f"hull{i}", me)
    sc.collection.objects.link(o)
    e = fluid(o, "EFFECTOR").effector_settings
    e.effector_type = "COLLISION"
    o.rotation_mode = "QUATERNION"
    for f in range(1, WARM + N + 2):
        o.matrix_world = Matrix((C3 @ duck_at(i, f - WARM - 1) @ C3.T).tolist())
        [o.keyframe_insert(p, frame=f) for p in ("location", "rotation_quaternion", "scale")]
sc.frame_start, sc.frame_end = 1, WARM + N
bpy.context.view_layer.objects.active = dom
for o in sc.objects:
    o.select_set(o is dom)
print("BAKE", bpy.ops.fluid.bake_all(), round(time.time() - t0, 1), "s", flush=True)
count, level = [], []


def speeds(frame, P, dx, low):
    """The mesh comes without speeds, so read them from the simulation's own grid. Mantaflow counts in cells, 2.5 to the second"""
    g = openvdb.read(str(cache / f"data/fluid_data_{frame:04d}.vdb"), "velocity")
    a, b = g.evalActiveVoxelBoundingBox()
    A = np.zeros([q - p + 1 for p, q in zip(a, b)] + [3], np.float32)
    g.copyToArray(A, ijk=a)
    has = (np.abs(A).sum(-1) > 0).astype(np.float32)
    q = (P - low) / dx - 0.5 - np.array(a)
    i0 = np.floor(q).astype(int)
    w = q - i0
    out, tot = np.zeros((len(P), 3), np.float32), np.zeros((len(P), 1), np.float32)
    for c in np.ndindex(2, 2, 2):
        i = np.clip(i0 + c, 0, np.array(A.shape[:3]) - 1)
        k = np.prod(np.where(np.array(c) == 1, w, 1 - w), 1) * has[i[:, 0], i[:, 1], i[:, 2]]
        out += A[i[:, 0], i[:, 1], i[:, 2]] * k[:, None]
        tot += k[:, None]
    return out / np.maximum(tot, 1e-3) * dx * 2.5


DX = max(2 * IN[0], TOP - FLOOR - 0.006, 2 * IN[1]) / RES
LOW = np.array(dom.matrix_world)[:3, 3] - np.array(dom.dimensions) / 2
for f in range(N):
    sc.frame_set(f + WARM + 1)
    me = dom.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    n = len(me.vertices)
    g = lambda src, key, k, t: (lambda a: (src.foreach_get(key, a), a)[1])(np.empty(len(src) * k, t)).reshape(
        -1, k
    )
    L = np.array(dom.matrix_world)
    P = g(me.vertices, "co", 3, np.float32) @ L[:3, :3].T + L[:3, 3]
    Nn = g(me.vertices, "normal", 3, np.float32) @ np.linalg.inv(L[:3, :3])
    Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)
    vel = speeds(f + WARM + 1, P, DX, LOW)
    I = g(me.loop_triangles, "vertices", 3, np.int32)
    y = lambda a: np.stack((a[:, 0], a[:, 2], -a[:, 1]), 1)
    if f == 40:
        jet = (P[:, 2] > 1.6) & (P[:, 2] < 1.8)
        print(
            "CHECK jet speed",
            np.round(np.median(vel[jet], 0), 2) if jet.any() else "no jet",
            "free fall would be",
            round(-math.sqrt(1.6**2 + 2 * 9.81 * 4.2 * (TOP - 1.7)), 2),
            "extent",
            P.min(0).round(2),
            P.max(0).round(2),
        )
    write_mesh("water", f, y(P), y(Nn), I, y(vel) * (0.5 / 24))
    count.append(len(I))
    a, b, e = (P[I[:, k]].astype(np.float64) for k in range(3))
    level.append(
        float(np.einsum("ij,ij->i", a, np.cross(b, e)).sum() / 6 / (4 * IN[0] * IN[1])) + FLOOR + 0.006
    )
shutil.rmtree(cache, ignore_errors=True)
k = np.polyfit(np.arange(N) + WARM, level, 1)
print(
    "LEVEL",
    np.round(level[:: N // 4], 3),
    "line:",
    round(k[1], 4),
    "+",
    round(k[0], 6),
    "a picture, now",
    LEVEL,
    RISE,
)
print("WATER", N, "meshes,", min(count), "to", max(count), "triangles", round(time.time() - t0, 1), "s")
