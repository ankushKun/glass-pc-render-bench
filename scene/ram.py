"""More RAM: a ram with simulated wool and scarf on a memory stick, in the wind of a PC fan.
blender -b --factory-startup -P scene/ram.py -- OUT [LOCKS] [STRANDS a lock]"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403

A = sys.argv[sys.argv.index("--") + 1 :]
LOCKS, EACH, N, WARM, K = int(A[1]) if len(A) > 1 else 5200, int(A[2]) if len(A) > 2 else 14, 96, 48, 11
rng = np.random.default_rng(11)

mat("floor", (0.020, 0.018, 0.026), 0.24, coat=0.5)
mat("sky", (0, 0, 0), 1, e=(0.62, 0.62, 0.62), etex="sky_ram")
mat("skin", (0.40, 0.27, 0.20), 0.7)
mat("face", (0.050, 0.042, 0.040), 0.42)
mat("hoof", (0.012, 0.011, 0.011), 0.28, coat=0.6)
mat("horn", (0.44, 0.29, 0.15), 0.36, coat=0.4)
mat("lens", (0.004, 0.004, 0.005), 0.05, coat=1)
mat("wire", (0.94, 0.66, 0.26), 0.16, 1)
mat("wool", (0.93, 0.88, 0.78), 0.42)
mat("scarf", (1, 1, 1), 0.85, tex="knit", nrm="knit_n")
mat("pcb", (0.010, 0.030, 0.085), 0.34, coat=0.4)
mat("chip", (0.016, 0.016, 0.018), 0.34)
mat("gold", (0.94, 0.66, 0.26), 0.20, 1)
mat("tin", (0.70, 0.70, 0.70), 0.35, 1)
mat("sticker", (1, 1, 1), 0.38, tex="stick_ram")
mat("black", (0.018, 0.019, 0.021), 0.42, coat=0.25)
mat("steel", (0.60, 0.61, 0.62), 0.18, 1)
mat("blade", (0.42, 0.43, 0.46), 0.30, coat=0.4)
mat("glow_a", (0, 0, 0), 1, e=tuple(AMB * 6))
mat("glow_b", (0, 0, 0), 1, e=(0.9, 0.25, 4.2))

put(B(26, 0.1, 18, 0), "floor", T(0, -0.05, 0))
put(quad("backdrop", 30, 11), "sky", T(0, 3.6, -5.2))

# ---- the memory stick lies flat, chips up, and is the stage
SW, SD = 4.9, 1.42
ST = T(0.05, 0, 0.05) @ Rot("y", 9)
put(B(SW, 0.07, SD, 0.012), "pcb", ST @ T(0, 0.075, 0))
for i in range(8):
    x = (i - 3.5) * 0.56 + (0.07 if i > 3 else -0.07)
    put(B(0.43, 0.075, 0.60, 0.010), "chip", ST @ T(x, 0.147, -0.22))
    for k in range(13):
        for s in (-1, 1):
            put(
                B(0.017, 0.022, 0.050, 0.002, 1), "tin", ST @ T(x + (k - 6) * 0.031, 0.121, -0.22 + s * 0.318)
            )
for i in range(118):
    x = (i - 58.5) * 0.0400
    if abs(x - 0.30) > 0.055:
        put(B(0.029, 0.005, 0.17, 0), "gold", ST @ T(x, 0.1115, SD / 2 - 0.095))
put(quad("sticker", 2.0, 0.40), "sticker", ST @ T(-0.98, 0.1125, 0.36) @ Rot("x", -90))
TOP = 0.185  # the chips' tops carry the hooves

# ---- the ram looks to +x and a little to the camera
R = T(0.10, TOP, -0.17) @ Rot("y", -30)
body = [
    ((0, 0.93, 0), (0.62, 0.43, 0.41), None),
    ((0.32, 1.00, 0), (0.36, 0.42, 0.37), None),
    ((-0.38, 0.95, 0), (0.33, 0.40, 0.37), None),
    ((0.62, 1.24, 0), (0.24, 0.30, 0.23), Rot("z", -35)),
    ((-0.70, 1.02, 0), (0.12, 0.10, 0.10), None),
]
skin = blob("skin", body, 0.03, 6)
put(skin, "skin", R)
HEAD = R @ T(0.90, 1.44, 0) @ Rot("y", -16) @ Rot("z", -4)
put(
    blob(
        "face",
        [
            ((0.0, 0.03, 0), (0.185, 0.185, 0.155), None),
            ((0.17, -0.08, 0), (0.185, 0.115, 0.105), Rot("z", -26)),
            ((0.29, -0.15, 0), (0.085, 0.078, 0.085), None),
            ((0.27, -0.205, 0), (0.07, 0.035, 0.06), None),
        ],
        0.014,
        5,
    ),
    "face",
    HEAD,
)
for s in (-1, 1):
    put(
        blob(
            "ear",
            [((0, 0, 0.11), (0.052, 0.022, 0.13), None), ((0, 0, 0.0), (0.03, 0.03, 0.05), None)],
            0.012,
            4,
        ),
        "face",
        HEAD @ T(-0.05, 0.03, s * 0.13) @ Rot("y", 0 if s > 0 else 180) @ Rot("x", 24),
    )
    put(ball("ball"), "face", HEAD @ T(0.345, -0.135, s * 0.035) @ S(0.018, 0.014, 0.012))
# sunglasses
for s in (-1, 1):
    F = HEAD @ T(0.150, 0.070, s * 0.104) @ Rot("y", 90 - s * 24) @ Rot("x", 12) @ S(1.24)
    put(
        lathe(
            "lens",
            [(0, -0.010), (0.080, -0.010), (0.087, -0.004), (0.087, 0.004), (0.078, 0.012), (0, 0.020)],
            64,
        ),
        "lens",
        F @ Rot("x", 90) @ S(1.08, 1, 0.92),
    )
    put(
        ringy("rim", 0.0935, 0.0850, 0.014, 64), "wire", F @ T(0, 0, -0.006) @ Rot("x", 90) @ S(1.08, 1, 0.92)
    )
    a, b = (
        (HEAD @ np.array((0.10, 0.095, s * 0.205, 1)))[:3],
        (HEAD @ np.array((-0.12, 0.09, s * 0.185, 1)))[:3],
    )
    put(
        reg(f"temple{s}", *sweep(path([a, (a + b) / 2 + 1e-4, b], 0.02, 0.02), 0.0065, 10), smooth=60), "wire"
    )
a, m, b = (
    (HEAD @ np.array((*q, 1)))[:3] for q in ((0.212, 0.090, -0.022), (0.226, 0.104, 0), (0.212, 0.090, 0.022))
)
put(reg("bridge", *sweep(path([a, m, b], 0.03, 0.008), 0.0075, 12), smooth=60), "wire")
# spiral horns with growth rings
for s in (-1, 1):
    n, q = 260, np.linspace(0, 1, 260)
    th = 0.35 + q * tau * 1.28
    rad = 0.215 * (1 - 0.50 * q)
    P = np.stack(
        [-0.07 - np.sin(th) * rad * 1.0 + 0.0, 0.05 + np.cos(th) * rad, s * (0.085 + 0.235 * q**0.9)], 1
    )
    U, Wn = frames(P)
    th2 = np.arange(28) * tau / 28
    w = 0.074 * (1 - q) ** 0.62 * (1 + 0.075 * np.abs(np.sin(q * 62)) ** 0.7) + 0.004
    V = (
        P[:, None]
        + w[:, None, None]
        * (U[:, None] * np.cos(th2)[None, :, None] * 1.15 + Wn[:, None] * np.sin(th2)[None, :, None] * 0.88)
    ).reshape(-1, 3)
    Fc = [
        (i * 28 + k, i * 28 + (k + 1) % 28, (i + 1) * 28 + (k + 1) % 28, (i + 1) * 28 + k)
        for i in range(n - 1)
        for k in range(28)
    ] + [tuple(range(28))[::-1], tuple((n - 1) * 28 + k for k in range(28))]
    put(reg(f"horn{s}", V, Fc, smooth=60), "horn", HEAD)
# legs
leg = lathe(
    "leg",
    [
        (0, 0.05),
        (0.066, 0.05),
        (0.058, 0.13),
        (0.050, 0.26),
        (0.060, 0.36),
        (0.088, 0.52),
        (0.13, 0.72),
        (0, 0.76),
    ],
    40,
)
hoof = lathe("hoof", [(0, 0), (0.090, 0), (0.092, 0.012), (0.070, 0.095), (0.060, 0.10), (0, 0.10)], 40)
for x, z, t in ((0.36, 0.19, 5), (0.30, -0.19, -7), (-0.42, 0.19, -4), (-0.36, -0.19, 6)):
    put(leg, "face", R @ T(x, 0, z) @ Rot("z", t * 0.6))
    put(hoof, "hoof", R @ T(x, 0, z))

# ---- the fan stands on the left and blows to the right
FAN = T(-2.55, 1.32, 0.10) @ Rot("y", 76)
SZ = 2.05
fr, big = frame("fan_frame", 1.18, 1.18, 0.25, 0.565), None


def rotor(name, r0, r1, blades, chord, pitch, thick, nr=22, nc=16):
    V, F = [], []
    for b in range(blades):
        for side in (0, 1):
            for i in range(nr + 1):
                q = i / nr
                r = r0 + (r1 - r0) * q
                bend, w = 0.55 * q**1.6, chord * (1 - 0.12 * q)
                for j in range(nc + 1):
                    s = j / nc - 0.5
                    a = tau * b / blades + bend + s * w
                    z = -math.sin(math.radians(pitch * (1 - 0.35 * q))) * s * w * r * 1.25 - 0.025 * (
                        4 * s * s - 1
                    )
                    t = thick * (1 - (2 * s) ** 4) * (1 - 0.5 * q) + 0.0012
                    V.append((r * math.cos(a), r * math.sin(a), z + (t if side else -t)))
        n = (nr + 1) * (nc + 1)
        o = b * 2 * n
        g = lambda s, i, j: o + s * n + i * (nc + 1) + j
        F += [
            (g(1, i, j), g(1, i + 1, j), g(1, i + 1, j + 1), g(1, i, j + 1))
            for i in range(nr)
            for j in range(nc)
        ]
        F += [
            (g(0, i, j), g(0, i, j + 1), g(0, i + 1, j + 1), g(0, i + 1, j))
            for i in range(nr)
            for j in range(nc)
        ]
        e = (
            [(0, j) for j in range(nc)]
            + [(i, nc) for i in range(nr)]
            + [(nr, j) for j in range(nc, 0, -1)]
            + [(i, 0) for i in range(nr, 0, -1)]
        )
        F += [
            (g(0, *e[k]), g(1, *e[k]), g(1, *e[(k + 1) % len(e)]), g(0, *e[(k + 1) % len(e)]))
            for k in range(len(e))
        ]
    return reg(name, V, F, smooth=50)


put(fr, "black", FAN @ S(SZ))
SPIN.append(
    (
        PART[rotor("fan_rotor", 0.19, 0.55, 9, 0.56, 42, 0.008)],
        MAT["blade"]["id"],
        FAN @ S(SZ) @ T(0, 0, 0.02),
        math.radians(48),
        0.4,
    )
)
put(
    lathe(
        "bhub",
        [(0, -0.09), (0.19, -0.09), (0.198, -0.08), (0.198, 0.07), (0.18, 0.088), (0.06, 0.094), (0, 0.094)],
        96,
    ),
    "black",
    FAN @ S(SZ) @ Rot("x", 90),
)
put(ringy("fan_led", 0.592, 0.568, 0.02), "glow_b", FAN @ S(SZ) @ T(0, 0, 0.118) @ Rot("x", 90))
for a in (45, 135, 225, 315):
    put(B(0.40, 0.03, 0.04, 0.008), "black", FAN @ S(SZ) @ Rot("z", a) @ T(0.38, 0, -0.09))
    put(ball("ball"), "steel", FAN @ S(SZ) @ Rot("z", a) @ T(0.742, 0, 0.122) @ S(0.026, 0.026, 0.012))
for z in (-0.75, 0.75):
    put(B(0.5, 0.16, 0.22, 0.03), "black", T(-2.55, 0.08, 0.10) @ Rot("y", 76 - 90) @ T(0, 0, z))

# ---- light. All lamps stand in front, so that no renderer sees their backs
area((1.6, 5.4, 5.2), (0.1, 1.1, 0), 2.6, 1.8, WHITE * 150)
area((-4.4, 2.0, 5.4), (0, 1.1, 0), 0.9, 2.8, np.array((0.50, 0.30, 1.0)) * 62)
area((5.2, 2.6, 4.2), (0.4, 1.2, 0), 0.8, 2.8, np.array((1.0, 0.45, 0.16)) * 78)
area((0.6, 0.55, 5.6), (0.3, 1.0, 0), 2.4, 0.5, WHITE * 9)

keys = [
    (0, (-1.15, 1.00, 4.35), (-0.30, 1.02, 0), (2.5, 31, 6.3)),
    (34, (0.55, 1.35, 3.95), (0.08, 1.12, 0), (0.5, 33, 5.6)),
    (68, (1.95, 1.62, 3.05), (0.52, 1.36, 0.15), (-1.5, 38, 4.5)),
    (95, (2.32, 1.62, 2.15), (0.84, 1.56, 0.36), (-1.0, 44, 3.4)),
    (125, (2.3, 1.62, 1.9), (0.87, 1.56, 0.37), (0, 45, 3.4)),
]
eye_at = (HEAD @ np.array((0.13, 0.05, 0.10, 1)))[:3]
cam = camera(
    keys,
    [(0, (-0.1, 1.2, 0.35)), (34, (0.25, 1.25, 0.35)), (68, eye_at), (95, eye_at), (125, eye_at)],
    N,
    0.8,
)

# ---- wind: it comes in gusts that travel away from the fan
t0 = time.time()
DIRW = np.array((1.0, 0.10, 0.10))
DIRW /= np.linalg.norm(DIRW)


def wind(X, t):
    s = X @ DIRW
    g = (
        0.62
        + 0.38 * np.sin(5.2 * t - 2.6 * s) * np.sin(1.9 * t + 0.7)
        + 0.16 * np.sin(13.0 * t - 5.1 * s + X[:, 1] * 3)
    )
    v = DIRW[None] * g[:, None]
    v[:, 1] += 0.24 * np.sin(8.1 * t - 3.0 * s + X[:, 2] * 4)
    v[:, 2] += 0.24 * np.sin(6.7 * t - 2.2 * s + X[:, 1] * 5)
    return v * np.clip(1.25 - 0.22 * (X[:, :1] + 2.4), 0.35, 1.2)


# the skin, as triangles in the world, to grow on and to stay out of
sk = blob(None, body, 0.03, 6)
SV = (np.c_[sk[0], np.ones(len(sk[0]))] @ R.T)[:, :3]
ST_ = np.array(
    [t for f in sk[1] for t in ((f[0], f[1], f[2]),) + (((f[0], f[2], f[3]),) if len(f) == 4 else ())]
)
a, b, c = (SV[ST_[:, k]] for k in range(3))
nn = np.cross(b - a, c - a)
ar = np.linalg.norm(nn, axis=1)
nn /= ar[:, None]
vn = np.zeros_like(SV)
for k in range(3):
    np.add.at(vn, ST_[:, k], nn * ar[:, None])
vn /= np.linalg.norm(vn, axis=1, keepdims=True)
neck = (R @ np.array((0.80, 1.40, 0, 1)))[:3]
# even roots: many candidates, thinned by farthest first on a grid
m = LOCKS * 6
pick = rng.choice(len(ar), m, p=ar / ar.sum())
u, v = rng.random((2, m))
u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
root = a[pick] * (1 - u - v)[:, None] + b[pick] * u[:, None] + c[pick] * v[:, None]
nrm = vn[ST_[pick, 0]] * (1 - u - v)[:, None] + vn[ST_[pick, 1]] * u[:, None] + vn[ST_[pick, 2]] * v[:, None]
from mathutils.kdtree import KDTree  # noqa: E402

roots = KDTree(m)
for i in range(m):
    roots.insert(root[i], i)
roots.balance()
lo_, hi_ = 0.005, 0.2
for _ in range(14):
    gap = (lo_ + hi_) / 2
    alive, keep = np.ones(m, bool), []
    for i in range(m):
        if alive[i]:
            keep.append(i)
            alive[[k for _, k, _ in roots.find_range(root[i], gap)]] = False
    lo_, hi_ = (gap, hi_) if len(keep) > LOCKS else (lo_, gap)
keep = np.array(keep)
root, nrm = root[keep], nrm[keep] / np.linalg.norm(nrm[keep], axis=1, keepdims=True)
# a topknot between the horns
top = (
    HEAD
    @ np.array(
        [
            (x, 0.17 + 0.02 * math.cos(z * 20), z, 1)
            for x, z in rng.uniform((-0.15, -0.075), (0.07, 0.075), (LOCKS // 34, 2))
        ]
    ).T
)
root = np.r_[root, top.T[:, :3]]
nrm = np.r_[
    nrm,
    np.tile((HEAD @ np.array((0.15, 1, 0, 0)))[:3], (top.shape[1], 1))
    + rng.normal(0, 0.25, (top.shape[1], 3)),
]
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
G = len(root)

# every lock at rest: out of the skin, hanging a little, wound into a curl
q = np.linspace(0, 1, K)
size = rng.uniform(0.85, 1.2, G) * np.where(np.arange(G) >= len(keep), 0.75, 1.0)
length = 0.235 * size
sag = np.array((0, -1.0, 0))
d0 = nrm + 0.42 * sag + rng.normal(0, 0.14, (G, 3))
d0 /= np.linalg.norm(d0, axis=1, keepdims=True)
e1 = np.cross(d0, rng.normal(size=(G, 3)))
e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
e2 = np.cross(d0, e1)
turns, phase = rng.uniform(1.1, 1.8, G) * rng.choice((-1, 1), G), rng.uniform(0, tau, G)
curl = 0.034 * size[:, None] * np.minimum(1, q[None] * 3.2)
ang = phase[:, None] + tau * turns[:, None] * q[None]
rest = (
    root[:, None]
    + d0[:, None] * (length[:, None] * q[None])[..., None]
    + e1[:, None] * (np.cos(ang) * curl)[..., None]
    + e2[:, None] * (np.sin(ang) * curl)[..., None]
)
rest += (root - rest[:, 0])[:, None]
seg = np.linalg.norm(np.diff(rest, axis=1), axis=2)
bone = np.linalg.norm(rest[:, 2:] - rest[:, :-2], axis=2)
# the nearest skin point for every cell of a grid, to look up instead of searching
CELL = 0.03
GLO = SV.min(0) - 0.3
GN = np.ceil((SV.max(0) + 0.3 - GLO) / CELL).astype(int)
cells = (
    np.stack(np.meshgrid(*[np.arange(n) for n in GN], indexing="ij"), -1).reshape(-1, 3) + 0.5
) * CELL + GLO
near = np.concatenate(
    [
        np.argmin(((c * c).sum(1)[:, None] - 2 * c @ SV.T) + (SV * SV).sum(1)[None], 1)
        for c in np.array_split(cells, 200)
    ]
)


def outside(X, gap):  # push points out along the skin's normal
    g = np.floor((X - GLO) / CELL).astype(int)
    inside = ((g >= 0) & (g < GN)).all(1)
    g = np.clip(g, 0, GN - 1)
    i = near[(g[:, 0] * GN[1] + g[:, 1]) * GN[2] + g[:, 2]]
    d = np.where(inside, np.linalg.norm(X - SV[i], axis=1), 9.0)
    h = np.einsum("ij,ij->i", X - SV[i], vn[i])
    bad = (h < gap) & (d < 0.25)
    X[bad] += vn[i[bad]] * (gap - h[bad])[:, None]
    return X


def step_hair(X, V, t, dt):  # position based: wind, weight, a pull back to the curl, then fixed lengths
    w = wind(X.reshape(-1, 3), t).reshape(X.shape) * 5.2
    V = V + dt * (
        (w - V) * 5.5 * (0.25 + q[None, :, None])
        + np.array((0, -2.2, 0))
        + (rest - X) * (150 * (1 - 0.62 * q))[None, :, None]
    )
    V *= math.exp(-2.4 * dt)
    Y = X + V * dt
    Y[:, 0] = root
    for _ in range(5):
        for j in range(K - 1):
            e = Y[:, j + 1] - Y[:, j]
            l = np.linalg.norm(e, axis=1)
            k = (e * ((l - seg[:, j]) / np.maximum(l, 1e-9))[:, None]) * (1.0 if j == 0 else 0.5)
            Y[:, j + 1] -= k
            if j:
                Y[:, j] += k
        for j in range(K - 2):
            e = Y[:, j + 2] - Y[:, j]
            l = np.linalg.norm(e, axis=1)
            k = 0.32 * e * ((l - bone[:, j]) / np.maximum(l, 1e-9))[:, None]
            Y[:, j + 2] -= k
            if j:
                Y[:, j] += k
        Y[:, 0] = root
    Y[:, 2:] = outside(Y[:, 2:].reshape(-1, 3).copy(), 0.012).reshape(G, K - 2, 3)
    return Y, (Y - X) / dt


# ---- scarf: a ring round the neck and a long tail, a grid of points with springs
NU, NV = 150, 13
ax = (R @ np.array((math.cos(math.radians(52)), math.sin(math.radians(52)), 0, 0)))[:3]
C0 = (R @ np.array((0.655, 1.27, 0, 1)))[:3]
s1 = np.cross(ax, (0, 1, 0))
s1 /= np.linalg.norm(s1)
s2 = np.cross(s1, ax)
W_, L_ = 0.27, 2.75
ring = 88  # so many rows go round the neck
SC = np.zeros((NU, NV, 3))
for i in range(NU):
    for j in range(NV):
        across = (j / (NV - 1) - 0.5) * W_
        th = -0.6 + min(i, ring) / ring * tau * 1.12
        rr = 0.395 + 0.03 * i / NU
        SC[i, j] = C0 + ax * (across * 0.75 + 0.05 * i / ring) + (s1 * math.cos(th) + s2 * math.sin(th)) * rr
        if i > ring:
            SC[i, j] = (
                SC[ring, j]
                + DIRW * (i - ring) * L_ * 0.6 / (NU - ring)
                + np.array((0, -0.12 * (i - ring) / (NU - ring), 0.02))
            )
hold = np.zeros((NU, NV), bool)
hold[:ring] = True
du, dv = L_ * 0.6 / (NU - ring), W_ / (NV - 1)
SR = SC.copy()


def step_cloth(X, V, t, dt):
    gu, gv = np.gradient(X, axis=0), np.gradient(X, axis=1)
    n = np.cross(gu, gv)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    w = wind(X.reshape(-1, 3), t).reshape(X.shape) * 11.0
    rel = w - V
    V = V + dt * (n * np.sum(rel * n, 2, keepdims=True) * 9.0 + rel * 1.7 + np.array((0, -4.2, 0)))
    V *= math.exp(-0.5 * dt)
    Y = X + V * dt
    inv = np.where(hold, 0.0, 1.0)[..., None]
    Y = np.where(hold[..., None], SR + 0.010 * np.sin(9 * t + SR[..., :1] * 7) * n, Y)
    for _ in range(26):
        for axis, off, d, stiff in (
            (0, 1, du, 1.0),
            (1, 1, dv, 1.0),
            (0, 2, 2 * du, 0.30),
            (1, 2, 2 * dv, 0.45),
        ):
            for odd in range(2 * off):
                sl = lambda s: tuple(slice(s, None) if a == axis else slice(None) for a in (0, 1))
                a, b = Y[sl(0)], Y[sl(off)]
                m = min(a.shape[axis], b.shape[axis])
                ix = np.arange(odd, m, 2 * off)
                p, q_ = np.take(a, ix, axis), np.take(b, ix, axis)
                ip, iq = np.take(inv[sl(0)], ix, axis), np.take(inv[sl(off)], ix, axis)
                e = q_ - p
                l = np.linalg.norm(e, axis=2, keepdims=True)
                tot = np.maximum(ip + iq, 1e-9)
                k = stiff * e * (l - d) / np.maximum(l, 1e-9) / tot * ((ip + iq) > 0)
                if axis == 0:
                    Y[ix] += k * ip
                    Y[ix + off] -= k * iq
                else:
                    Y[:, ix] += k * ip
                    Y[:, ix + off] -= k * iq
        if _ % 6 == 5:
            free = ~hold
            Y[free] = outside(Y[free].copy(), 0.20)
    return Y, (Y - X) / dt


def cloth_mesh(X):  # two sides and a rim, so that it is a closed thing with a thickness
    n = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    return np.r_[(X + n * 0.014).reshape(-1, 3), (X - n * 0.014).reshape(-1, 3)], np.r_[
        n.reshape(-1, 3), -n.reshape(-1, 3)
    ]


ii = lambda i, j, s: s * NU * NV + i * NV + j
CI = [
    t
    for i in range(NU - 1)
    for j in range(NV - 1)
    for t in (
        (ii(i, j, 0), ii(i + 1, j, 0), ii(i + 1, j + 1, 0)),
        (ii(i, j, 0), ii(i + 1, j + 1, 0), ii(i, j + 1, 0)),
        (ii(i, j, 1), ii(i + 1, j + 1, 1), ii(i + 1, j, 1)),
        (ii(i, j, 1), ii(i, j + 1, 1), ii(i + 1, j + 1, 1)),
    )
]
for j in (0, NV - 1):
    CI += [
        t
        for i in range(NU - 1)
        for t in (
            (ii(i, j, 0), ii(i, j, 1), ii(i + 1, j, 1)),
            (ii(i, j, 0), ii(i + 1, j, 1), ii(i + 1, j, 0)),
        )
    ]
for i in (0, NU - 1):
    CI += [
        t
        for j in range(NV - 1)
        for t in (
            (ii(i, j, 0), ii(i, j + 1, 1), ii(i, j, 1)),
            (ii(i, j, 0), ii(i, j + 1, 0), ii(i, j + 1, 1)),
        )
    ]
uv = np.array([(j / (NV - 1) * 0.9, i * 0.052) for i in range(NU) for j in range(NV)] * 2, "<f4")


def knots(X):  # centre, place along the lock, and the two radii of its round cross section
    t = np.gradient(X, axis=1)
    t /= np.maximum(np.linalg.norm(t, axis=2, keepdims=True), 1e-9)
    n = e1[:, None] - t * np.sum(e1[:, None] * t, 2, keepdims=True)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    b = np.cross(t, n)
    r = (0.0235 * size[:, None] * (0.72 + 0.42 * np.sin(np.pi * np.minimum(q * 1.15, 1)) - 0.30 * q**3))[
        ..., None
    ]
    return np.concatenate((X, np.broadcast_to(q[None, :, None], (G, K, 1)), n * r, b * r), 2)


(OUT / "anim").mkdir(exist_ok=True, parents=True)
uv.tofile(OUT / "anim/scarf_uv.bin")
s = np.zeros((G * EACH, 5), "<f4")
s[:, 0] = np.repeat(np.arange(G), EACH)
s[:, 1] = np.sqrt(rng.random(len(s)))
s[:, 2], s[:, 3], s[:, 4] = (
    rng.uniform(0, tau, len(s)),
    rng.uniform(-2.2, 2.2, len(s)),
    rng.uniform(0.88, 1, len(s)),
)
s.tofile(OUT / "anim/wool_strands.bin")
RAD = 0.0021
SUB = 8  # steps a picture: an even number, so that the shutter closes on one
X, V, Y, Q = rest.copy(), np.zeros_like(rest), SC.copy(), np.zeros_like(SC)
dt, far = 1 / 24 / SUB, 0
for f in range(-WARM, N):
    for k in range(SUB):
        if f >= 0 and k == 0:
            open_, copen = knots(X), cloth_mesh(Y)
        if f >= 0 and k == SUB // 2:
            with open(OUT / "anim" / f"wool_{f:04d}.bin", "wb") as h:
                np.array([G, K], "<u4").tofile(h)
                np.stack((open_, knots(X)), 2).astype("<f4").tofile(h)
            write_mesh("scarf", f, copen[0], copen[1], CI, cloth_mesh(Y)[0] - copen[0])
        t = (f + WARM) / 24 + k * dt
        X, V = step_hair(X, V, t, dt)
        Y, Q = step_cloth(Y, Q, t, dt)
    far = max(far, float(np.abs(X - rest).max()))
print(
    "SIM",
    G,
    "locks,",
    len(s),
    "strands,",
    len(s) * (K - 1),
    "segments; furthest from rest",
    round(far, 3),
    "tail tip",
    Y[-1, 6].round(2),
    round(time.time() - t0, 1),
    "s",
)
if not (np.isfinite(X).all() and np.isfinite(Y).all()):
    raise SystemExit("the simulation blew up")
write(
    cam,
    ["knit", "knit_n", "stick_ram", "sky_ram"],
    env=(0.030, 0.026, 0.045),
    anim=[
        dict(name="scarf", material="scarf", kind="mesh", fixed=True, uv=True),
        dict(name="wool", material="wool", kind="hair", fixed=True, strands=EACH, radius=RAD),
    ],
    title="More RAM",
    probe=[1.6, 1.7, 2.0],
    wool_segments=len(s) * (K - 1),
)
