"""A glass PC. blender -b --factory-startup -P scene/build.py -- OUT"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403

mat("black", (0.018, 0.019, 0.021), 0.42, coat=0.25)
mat("matte", (0.022, 0.023, 0.026), 0.62)
mat("steel", (0.56, 0.57, 0.58), 0.28, 1)
mat("alu", (0.78, 0.79, 0.80), 0.22, 1)
mat("fin", (0.72, 0.73, 0.75), 0.30, 1)
mat("gold", (0.94, 0.66, 0.26), 0.24, 1)
mat("copper", (0.93, 0.48, 0.30), 0.20, 1)
mat("dark_metal", (0.10, 0.105, 0.115), 0.34, 1)
mat("chip", (0.014, 0.014, 0.016), 0.36)
mat("ceramic", (0.40, 0.29, 0.20), 0.45)
mat("tin", (0.70, 0.70, 0.70), 0.35, 1)
mat("white", (0.72, 0.73, 0.74), 0.38, coat=0.5)
mat("blade", (0.30, 0.31, 0.33), 0.30, coat=0.4)
mat("rubber", (0.012, 0.012, 0.013), 0.8)
mat("choke", (0.075, 0.078, 0.085), 0.5, 0.6)
mat("sleeve_o", (0.86, 0.20, 0.035), 0.55)
mat("sleeve_w", (0.60, 0.60, 0.60), 0.6)
mat("sleeve_k", (0.022, 0.023, 0.026), 0.55)
mat("glass", (1, 1, 1), 0, ior=1.5)
mat("coolant", (1, 1, 1), 0, ior=1.33, sig=(0.4, 6.5, 22))
mat("coolant_big", (1, 1, 1), 0, ior=1.33, sig=(0.12, 1.5, 6.0))
mat("acrylic", (1, 1, 1), 0, ior=1.49, sig=(0.10, 0.03, 0.02))
mat("pcb", (1, 1, 1), 1, 1, tex="pcb", mr="pcb_mr", nrm="pcb_n")
mat("lcd", (0.004, 0.004, 0.005), 0.2, e=(3.2, 3.2, 3.2), etex="lcd")
mat("label", (1, 1, 1), 0.35, tex="label")
mat("glow_o", (0, 0, 0), 1, e=tuple(AMB * 7))
mat("glow_core", (0, 0, 0), 1, e=tuple(AMB * 16))
mat("glow_t", (0, 0, 0), 1, e=tuple(TEAL * 3))
mat("glow_w", (0, 0, 0), 1, e=(1.7, 1.6, 1.45))
# ---- case: tray, rear wall, perforated shroud, rails, an open glass door
put(B(5.2, 4.9, 0.04, 0.01), "matte", T(0.4, 2.2, -0.14))
put(B(0.05, 4.9, 2.3, 0.01), "black", T(-1.86, 2.2, 0.98))
put(B(5.2, 0.05, 2.3, 0.01), "black", T(0.4, 4.62, 0.98))
put(B(4.6, 0.9, 0.05, 0.02), "black", T(0.35, 0.26, 2.02))
put(B(5.2, 0.06, 2.5, 0.01), "black", T(0.4, -0.25, 1.0))
put(B(0.12, 4.9, 0.12, 0.03), "black", T(-1.82, 2.2, 2.12))
put(B(0.12, 4.9, 0.12, 0.03), "black", T(2.82, 2.2, 2.12))
put(B(5.2, 0.12, 0.12, 0.03), "black", T(0.4, 4.62, 2.12))
hexo = ringy("hexring", 0.047, 0.036, 0.02, 6)
hx = [(-1.75 + i * 0.083 + (j % 2) * 0.0415, j * 0.072 + 0.02) for i in range(55) for j in range(27)]
[put(hexo, "black", T(x, 0.70, z)) for x, z in hx]
put(B(4.6, 0.012, 2.0, 0), "rubber", T(0.4, 0.62, 1.0))
put(B(2.2, 4.4, 0.045, 0.012), "glass", T(-2.25, 2.3, 2.9) @ Rot("y", -62))
put(B(24, 0.1, 24, 0), "black", T(0, -0.36, 4))
# ---- board
board = reg(
    "board",
    [(-1.22, 0, 0), (1.22, 0, 0), (1.22, 3.05, 0), (-1.22, 3.05, 0)],
    [(0, 1, 2, 3)],
    [(0, 0), (1, 0), (1, 1), (0, 1)],
    0,
)
BO = T(0, 0.95, 0)
put(board, "pcb", BO)
put(B(2.44, 3.05, 0.016, 0.002), "chip", BO @ T(0, 1.525, -0.0095))
keep = []


def block(x0, y0, x1, y1):
    keep.append((x0, y0, x1, y1))


free = lambda x, y, g=0.03: all(not (a - g < x < c + g and b - g < y < d + g) for a, b, c, d in keep)
block(-0.62, 2.58, 0.32, 3.55)
block(0.56, 2.33, 1.02, 3.83)  # cooler, memory
nut = lathe(
    "screw",
    [(0, 0.020), (0.018, 0.020), (0.018, 0.034), (0.030, 0.034), (0.036, 0.028), (0.036, 0), (0, 0)][::-1],
    24,
)
fwd = Rot("x", 90)
for x in (-1.15, 0, 1.15):
    for y in (1.02, 2.45, 3.92):
        put(nut, "steel", T(x, y, 0.002) @ fwd)
        block(x - 0.05, y - 0.05, x + 0.05, y + 0.05)
cap = lathe(
    "cap",
    [
        (0, 0),
        (0.040, 0),
        (0.040, 0.012),
        (0.037, 0.018),
        (0.040, 0.024),
        (0.040, 0.102),
        (0.036, 0.110),
        (0.030, 0.108),
        (0, 0.106),
    ],
    32,
)
ch = B(0.105, 0.105, 0.07, 0.012)
for i in range(11):
    put(ch, "choke", T(-0.72, 2.55 + i * 0.118, 0.036))
    put(cap, "alu", T(-0.60 - 0.0, 2.55 + i * 0.118, 0) @ fwd) if False else None
    put(cap, "alu", T(-0.835, 2.57 + i * 0.112, 0) @ fwd)
for i in range(8):
    put(ch, "choke", T(-0.52 + i * 0.118, 3.72, 0.036))
    put(cap, "alu", T(-0.50 + i * 0.112, 3.615, 0) @ fwd)
block(-0.9, 2.48, -0.65, 3.9)
block(-0.62, 3.56, 0.5, 3.8)
vf = B(0.30, 1.36, 0.008, 0.002, 1)
for i in range(26):
    put(vf, "dark_metal", T(-1.04, 3.12, 0.06 + i * 0.0165))
    put(B(1.0, 0.13, 0.008, 0.002, 1), "dark_metal", T(-0.08, 3.885, 0.06 + i * 0.0165)) if i < 20 else None
put(B(0.26, 1.36, 0.05, 0.008), "dark_metal", T(-1.04, 3.12, 0.035))
block(-1.22, 2.4, -0.88, 3.85)
block(-0.6, 3.8, 0.45, 3.98)
pin = B(0.010, 0.010, 0.11, 0.003, 1)
for bx, by, nx, ny in (
    (1.10, 2.55, 2, 12),
    (-0.9, 1.0, 9, 2),
    (-0.3, 1.0, 9, 2),
    (0.3, 1.0, 5, 2),
    (0.75, 1.0, 10, 2),
    (1.12, 3.35, 2, 4),
):
    put(
        B(nx * 0.0254 + 0.02, ny * 0.0254 + 0.02, 0.05, 0.004),
        "black",
        T(bx + (nx - 1) * 0.0127, by + (ny - 1) * 0.0127, 0.025),
    )
    [put(pin, "gold", T(bx + i * 0.0254, by + j * 0.0254, 0.07)) for i in range(nx) for j in range(ny)]
    block(bx - 0.03, by - 0.03, bx + nx * 0.0254 + 0.02, by + ny * 0.0254 + 0.02)
for k, y in enumerate((2.26, 1.36)):
    put(B(1.70, 0.075, 0.11, 0.01), "white" if k == 0 else "black", T(-0.22, y, 0.055))
    [
        put(B(0.004, 0.05, 0.012, 0), "gold", T(-1.02 + i * 0.0098, y + s * 0.012, 0.108))
        for i in range(164)
        for s in (-0.8, 0.8)
    ]
    block(-1.1, y - 0.06, 0.66, y + 0.06)
for x, y, w, h in (
    (0.80, 1.55, 0.34, 0.34),
    (0.35, 1.75, 0.16, 0.16),
    (-0.55, 1.72, 0.14, 0.2),
    (1.02, 2.15, 0.12, 0.12),
    (-1.0, 1.7, 0.13, 0.13),
    (0.1, 2.42, 0.1, 0.06),
    (-0.35, 2.42, 0.1, 0.06),
    (0.5, 1.12, 0.12, 0.09),
):
    put(B(w, h, 0.035, 0.004), "chip", T(x, y, 0.02))
    block(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    n = int(w / 0.016)
    lg = B(0.006, 0.022, 0.006, 0)
    for i in range(n):
        [put(lg, "tin", T(x - w / 2 + (i + 0.5) * w / n, y + s * (h / 2 + 0.008), 0.005)) for s in (-1, 1)]
        [
            put(
                B(0.022, 0.006, 0.006, 0),
                "tin",
                T(x + s * (w / 2 + 0.008), y - h / 2 + (i + 0.5) * h / n, 0.005),
            )
            for s in (-1, 1)
        ] if w == h else None
sb, se, rb = (
    B(0.022, 0.012, 0.010, 0.002, 1),
    B(0.006, 0.013, 0.011, 0.002, 1),
    B(0.022, 0.012, 0.006, 0.001, 1),
)
n = 0
while n < 1500:
    cx, cy = random.uniform(-1.18, 1.18), random.uniform(0.98, 3.96)
    v = random.random() < 0.5
    row = random.choice((1, 1, 2, 3, 5, 8))
    for i in range(row):
        x, y = (cx + i * 0.022, cy) if v else (cx, cy + i * 0.022)
        if abs(x) > 1.19 or y > 3.97 or not free(x, y):
            continue
        M = T(x, y, 0.006) @ Rot("z", 90 if v else 0)
        c = random.random() < 0.6
        put(sb if c else rb, "ceramic" if c else "chip", M)
        put(se, "tin", M @ T(-0.009, 0, 0))
        put(se, "tin", M @ T(0.009, 0, 0))
        n += 1
# ---- memory
quadl = reg(
    "labelq",
    [(0, 0, 0), (0, 0, 0.30), (0, 1.1, 0.30), (0, 1.1, 0)],
    [(0, 1, 2, 3)],
    [(0, 1), (0, 0), (1, 0), (1, 1)],
    0,
)
for i in range(4):
    x = 0.64 + i * 0.098
    put(B(0.050, 1.42, 0.06, 0.006), "black", T(x, 3.08, 0.03))
    put(B(0.012, 1.34, 0.34, 0.002), "chip", T(x, 3.08, 0.20))
    [put(B(0.012, 1.34, 0.40, 0.008), "dark_metal", T(x + s * 0.017, 3.08, 0.27)) for s in (-1, 1)]
    put(quadl, "label", T(x - 0.0245, 2.53, 0.10))
    put(B(0.034, 1.30, 0.05, 0.015, 4), "glow_t" if i % 2 else "glow_w", T(x, 3.08, 0.485))
    [put(B(0.055, 0.07, 0.12, 0.01), "white", T(x, 3.08 + s * 0.745, 0.06)) for s in (-1, 1)]
    for s in (-0.33, 0.33):
        area((x, 3.08 + s, 0.53), (x, 3.08 + s, 2), 0.05, 0.62, (TEAL if i % 2 else WHITE) * 0.30)
# ---- cooler with a display
C = T(-0.15, 3.06, 0)
put(B(0.88, 0.88, 0.16, 0.03, 3), "alu", C @ T(0, 0, 0.10))
[put(B(0.008, 0.60, 0.07, 0), "copper", C @ T(-0.30 + i * 0.0125, 0, 0.215)) for i in range(49)]
put(B(0.86, 0.86, 0.10, 0.02, 3), "acrylic", C @ T(0, 0, 0.305))
[put(nut, "steel", C @ T(sx * 0.37, sy * 0.37, 0.355) @ fwd) for sx in (-1, 1) for sy in (-1, 1)]
put(
    lathe(
        "head",
        [
            (0, 0),
            (0.345, 0),
            (0.355, 0.01),
            (0.355, 0.20),
            (0.340, 0.225),
            (0.318, 0.225),
            (0.310, 0.215),
            (0, 0.215),
        ],
        128,
    ),
    "dark_metal",
    C @ T(0, 0, 0.36) @ fwd,
)
n = 128
put(
    reg(
        "disc",
        [(0, 0, 0)] + [(math.cos(tau * k / n), math.sin(tau * k / n), 0) for k in range(n)],
        [(0, k + 1, (k + 1) % n + 1) for k in range(n)],
        [(0.5, 0.5)]
        + [(0.5 + 0.48 * math.cos(tau * k / n), 0.5 + 0.48 * math.sin(tau * k / n)) for k in range(n)],
        0,
    ),
    "lcd",
    C @ T(0, 0, 0.580) @ S(0.305),
)
put(
    lathe("lens", [(0, 0), (0.300, 0), (0.308, 0.006), (0.308, 0.022), (0.296, 0.034), (0, 0.036)], 128),
    "glass",
    C @ T(0, 0, 0.584) @ fwd,
)
put(ringy("led_ring", 0.368, 0.357, 0.02), "glow_o", C @ T(0, 0, 0.40) @ fwd)
area((-0.15, 2.66, 0.47), (-0.15, 1.9, 0.3), 0.5, 0.05, AMB * 0.5)
area((-0.15, 3.46, 0.47), (-0.15, 4.2, 0.3), 0.5, 0.05, AMB * 0.5)
fit = lathe(
    "fitting",
    [
        (0.055, 0),
        (0.115, 0),
        (0.122, 0.006),
        (0.122, 0.085),
        (0.115, 0.092),
        (0.102, 0.096),
        (0.102, 0.118),
        (0.108, 0.122),
        (0.108, 0.150),
        (0.098, 0.158),
        (0.078, 0.158),
    ],
    192,
    teeth=48,
    deep=0.045,
    smooth=28,
)
base = lathe("collar", [(0, 0), (0.13, 0), (0.13, 0.02), (0.12, 0.028), (0, 0.028)], 48)
# ---- graphics card, fans towards the viewer
G = T(0.30, 1.52, 1.02)
cell = frame("gpu_cell", 0.925, 1.18, 0.14, 0.435)
for i in range(3):
    put(cell, "white", G @ T(-0.925 + i * 0.925, 0, 0.28))
put(B(2.86, 0.05, 0.52, 0.02), "white", G @ T(0, 0.60, 0.02))
put(B(2.86, 0.05, 0.52, 0.02), "white", G @ T(0, -0.60, 0.02))
put(B(2.80, 1.16, 0.022, 0.008), "dark_metal", G @ T(0, 0, -0.28))
put(B(2.78, 1.12, 0.012, 0.001), "chip", G @ T(0, 0, -0.24))
gf = B(0.0045, 1.10, 0.34, 0)
for i in range(190):
    put(gf, "fin", G @ T(-1.37 + i * 0.0145, 0, -0.02))
put(
    merged(
        "pipes",
        [
            sweep(
                path(
                    [(-1.36, y, z), (1.38, y, z)]
                    if j % 2
                    else [(-1.30, y, z), (1.0, y, z), (1.42, y * 0.6, z)],
                    0.12,
                    0.05,
                ),
                0.032,
                16,
            )
            for j, (y, z) in enumerate(
                [(-0.42, 0), (-0.25, -0.08), (-0.08, 0), (0.09, -0.08), (0.26, 0), (0.43, -0.08)]
            )
        ],
    ),
    "copper",
    G,
)
put(B(2.5, 0.022, 0.05, 0.008), "glow_o", G @ T(0, 0.632, 0.10))
[area((0.30 + s, 2.17, 1.12), (0.30 + s, 3, 1.05), 0.78, 0.06, AMB * 0.75) for s in (-0.8, 0, 0.8)]
put(B(0.12, 1.3, 0.60, 0.02), "steel", G @ T(-1.50, 0.0, 0))


def rotor(name, r0, r1, blades, chord, pitch, thick, nr=16, nc=12):
    V, F = [], []
    for b in range(blades):
        for side in (0, 1):
            for i in range(nr + 1):
                q = i / nr
                r = r0 + (r1 - r0) * q
                sweepa = 0.55 * q**1.6
                w = chord * (1 - 0.12 * q)
                for j in range(nc + 1):
                    s = j / nc - 0.5
                    a = tau * b / blades + sweepa + s * w
                    z = (
                        -math.sin(math.radians(pitch * (1 - 0.35 * q))) * s * w * r * 1.25
                        + 0.05 * (4 * s * s - 1) * -0.5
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
        ] + [
            (g(0, i, j), g(0, i, j + 1), g(0, i + 1, j + 1), g(0, i + 1, j))
            for i in range(nr)
            for j in range(nc)
        ]
        ed = (
            [(0, j) for j in range(nc)]
            + [(i, nc) for i in range(nr)]
            + [(nr, j) for j in range(nc, 0, -1)]
            + [(i, 0) for i in range(nr, 0, -1)]
        )
        F += [
            (g(0, *ed[k]), g(1, *ed[k]), g(1, *ed[(k + 1) % len(ed)]), g(0, *ed[(k + 1) % len(ed)]))
            for k in range(len(ed))
        ]
    return reg(name, V, F, smooth=50)


gr = rotor("gpu_rotor", 0.125, 0.425, 11, 0.44, 38, 0.006)
hub = lathe(
    "hub",
    [(0, -0.05), (0.128, -0.05), (0.134, -0.04), (0.134, 0.045), (0.120, 0.060), (0.05, 0.066), (0, 0.066)],
    64,
)
SP = math.radians(47)
for i in range(3):
    M = G @ T(-0.925 + i * 0.925, 0, 0.27)
    put(ringy("gpu_led", 0.452, 0.438, 0.012), "glow_o", M @ T(0, 0, 0.078) @ Rot("x", 90))
    SPIN.append((PART[gr], MAT["blade"]["id"], M, SP * (1 if i != 1 else -1), i * 0.7))
    SPIN.append((PART[hub], MAT["black"]["id"], M @ fwd if False else M @ Rot("x", 90), 0, 0))
    put(
        lathe("hubcap", [(0, 0), (0.088, 0), (0.088, 0.006), (0.082, 0.010), (0, 0.010)], 64),
        "alu",
        M @ T(0, 0, 0.064) @ fwd,
    )
# ---- radiator on the right with three big lit fans, one more at the back
fr = frame("fan_frame", 1.18, 1.18, 0.25, 0.565)
big = rotor("fan_rotor", 0.19, 0.550, 9, 0.56, 42, 0.008, 22, 16)
bhub = lathe(
    "bhub",
    [(0, -0.09), (0.19, -0.09), (0.198, -0.08), (0.198, 0.07), (0.18, 0.088), (0.06, 0.094), (0, 0.094)],
    96,
)
ring = ringy("fan_led", 0.592, 0.570, 0.02)


def fan(M, c, sp, ph):
    put(fr, "black", M)
    SPIN.append((PART[big], MAT["blade"]["id"], M @ T(0, 0, 0.02), sp, ph))
    put(bhub, "black", M @ Rot("x", 90))
    put(ring, "glow_o" if c is AMB else "glow_t", M @ T(0, 0, 0.118) @ Rot("x", 90))
    [
        put(B(0.40, 0.03, 0.04, 0.008), "black", M @ Rot("z", a + 45) @ T(0.38, 0, -0.09))
        for a in (0, 90, 180, 270)
    ]
    [put(nut, "steel", M @ T(sx * 0.525, sy * 0.525, 0.124) @ fwd) for sx in (-1, 1) for sy in (-1, 1)]
    for a in (45, 225):
        q = M @ Rot("z", a) @ T(0.50, 0, 0.15)
        p = q[:3, 3]
        to = (M @ T(0, 0, 1.2))[:3, 3]
        area(p, to, 0.30, 0.30, c * 0.95)


inw = Rot("y", -90)
for i in range(3):
    fan(T(2.22, 1.32 + i * 1.2, 0.82) @ inw, AMB if i != 1 else TEAL, math.radians(48), i * 0.9)
fan(T(-1.70, 3.35, 0.80) @ Rot("y", 90), TEAL, math.radians(-48), 0.3)
zz = [(i * 0.0125, 0.046 * (1 if i % 2 else -1)) for i in range(94)]
V = [(x - 0.58, y, z) for x, y in zz for z in (-0.13, 0.13)]
fs = reg("radfin", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(93)], smooth=0)
for i in range(36):
    M = T(2.52, 0.76 + i * 0.1, 0.82) @ inw
    put(fs, "fin", M)
    put(B(1.18, 0.010, 0.26, 0.003, 1), "dark_metal", M @ T(0, 0.05, 0))
put(B(0.30, 3.75, 0.06, 0.02), "black", T(2.52, 2.52, 1.45))
put(B(0.30, 3.75, 0.06, 0.02), "black", T(2.52, 2.52, 0.19))
put(B(0.30, 0.16, 1.3, 0.03), "black", T(2.52, 4.42, 0.82))
# ---- reservoir: glass wall, coolant, a glowing spiral in it
R0 = T(1.52, 2.42, 0.86)
put(shell("res_glass", 0.30, 0.262, 1.42, 160), "glass", R0)
put(
    lathe(
        "res_liquid",
        [(0, 0.012), (0.250, 0.012), (0.258, 0.02), (0.258, 1.20), (0.252, 1.206), (0, 1.20)],
        160,
    ),
    "coolant_big",
    R0,
)
a = np.linspace(0, tau * 6.5, 420)
put(
    reg(
        "spiral",
        *sweep(np.stack([0.125 * np.cos(a), 0.08 + a / a[-1] * 1.02, 0.125 * np.sin(a)], 1), 0.013, 12),
        smooth=60,
    ),
    "glow_core",
    R0,
)
rc = lathe(
    "res_cap",
    [(0, 0), (0.335, 0), (0.345, 0.01), (0.345, 0.15), (0.33, 0.17), (0, 0.17)],
    240,
    teeth=60,
    deep=0.022,
    smooth=28,
)
put(rc, "dark_metal", R0 @ T(0, 1.40, 0))
put(rc, "dark_metal", R0 @ T(0, -0.15, 0))
[
    put(
        lathe("post", [(0, 0), (0.016, 0), (0.016, 1.42), (0, 1.42)], 20),
        "alu",
        R0 @ T(0.325 * math.cos(q), 0, 0.325 * math.sin(q)),
    )
    for q in (0.9, 2.47, 4.04, 5.61)
]
for q, dx in ((180, -1), (0, 1)):
    area((1.52 + dx * 0.36, 3.05, 0.95), (1.52 + dx * 2, 3.0, 1.0), 0.22, 1.0, AMB * 0.9)
# ---- hard tubes with coolant
tubes = [
    [(-0.36, 3.25, 0.34), (-0.36, 3.25, 0.98), (-0.36, 4.28, 0.98), (2.25, 4.28, 0.98)],
    [
        (0.10, 2.84, 0.34),
        (0.10, 2.84, 1.02),
        (0.10, 2.36, 1.02),
        (1.10, 2.36, 1.02),
        (1.10, 2.36, 0.86),
        (1.30, 2.36, 0.86),
    ],
    [(1.52, 2.30, 0.86), (1.52, 2.30, 0.42), (1.94, 2.30, 0.42), (1.94, 0.86, 0.42), (2.4, 0.86, 0.42)],
]
tubes[0] = [(-0.38, 3.36, 0.34), (-0.38, 3.36, 0.80), (-0.38, 4.25, 0.80), (2.3, 4.25, 0.80)]
tubes[1] = [(0.12, 2.76, 0.34), (0.12, 2.76, 0.90), (0.12, 2.33, 0.90), (1.25, 2.33, 0.90)]
P3 = [path(t, 0.17, 0.018) for t in tubes]
put(merged("tube_glass", [sweep(p, 0.074, 40, 0.054) for p in P3], smooth=60), "glass")
put(merged("tube_liquid", [sweep(p, 0.0515, 32) for p in P3], smooth=60), "coolant")
for x, y in ((-0.38, 3.36), (0.12, 2.76)):
    put(base, "alu", T(x, y, 0.35) @ fwd)
    put(fit, "alu", T(x, y, 0.37) @ fwd)
put(fit, "alu", T(2.12, 4.25, 0.80) @ Rot("z", 90))
put(fit, "alu", T(1.26, 2.33, 0.90) @ Rot("z", 90) @ T(0, -0.02, 0))


# ---- sleeved cables: 24 to the board, 16 to the card
def bundle(n, cols, start, end, bend, pitch=0.046):
    out = [[], []]
    for i in range(n):
        a, b = i % cols, i // cols
        s = np.array(start(a, b))
        e = np.array(end(a, b))
        m = [np.array(q) for q in bend(a, b)]
        P = np.array([s, *m, e])
        t = np.linspace(0, 1, 90)
        K = len(P) - 1
        C = sum(math.comb(K, k) * (1 - t)[:, None] ** (K - k) * t[:, None] ** k * P[k] for k in range(K + 1))
        L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
        m2 = np.linspace(0, 1, max(40, int(L / 0.0105)))
        C = np.stack([np.interp(m2, t, C[:, j]) for j in range(3)], 1)
        out[(a + b) % 2].append((C, 0.0205))
    return out


A = bundle(
    24,
    12,
    lambda a, b: (1.12 + b * 0.046, 2.86 - a * 0.046 + 0.25, 0.10),
    lambda a, b: (1.75 + b * 0.05, 2.9 - a * 0.046, -0.10),
    lambda a, b: [
        (1.13 + b * 0.046, 2.86 - a * 0.046 + 0.25, 0.52 + b * 0.05),
        (1.55 + b * 0.05, 2.95 - a * 0.046, 0.46 + b * 0.05),
        (1.74 + b * 0.05, 2.92 - a * 0.046, 0.2),
    ],
)
E8 = bundle(
    16,
    8,
    lambda a, b: (0.45 + a * 0.046, 2.13, 0.86 + b * 0.046),
    lambda a, b: (1.36 + a * 0.046, 0.72, 0.30 + b * 0.046),
    lambda a, b: [
        (0.45 + a * 0.046, 2.62 + b * 0.05, 0.84 + b * 0.046),
        (1.15 + a * 0.046, 2.75, 0.62 + b * 0.05),
        (1.42 + a * 0.046, 2.1, 0.34 + b * 0.05),
        (1.36 + a * 0.046, 1.3, 0.3 + b * 0.046),
    ],
)
for nm, g, m1, m2 in (("a", A, "sleeve_o", "sleeve_k"), ("e", E8, "sleeve_o", "sleeve_w")):
    for k, m in ((0, m1), (1, m2)):
        put(merged(f"braid_{nm}{k}", [braid(C, r) for C, r in g[k]], smooth=60), m)
        put(merged(f"wire_{nm}{k}", [sweep(C[::3], r * 0.97, 10) for C, r in g[k]], smooth=60), "rubber")
put(B(0.40, 0.10, 0.13, 0.01), "black", T(0.61, 2.17, 0.885))
put(B(0.12, 0.60, 0.14, 0.01), "black", T(1.143, 2.853, 0.10))
# ---- lamps of the photographer
area((1.1, 5.7, 5.6), (0.3, 2.1, 0.4), 2.8, 1.6, WHITE * 150)
area((0.6, 0.9, 5.4), (0.3, 1.6, 1.0), 2.4, 0.5, np.array((0.75, 0.85, 1.0)) * 16)
area((5.2, 3.6, 3.6), (0.6, 2.4, 0.6), 0.7, 2.8, np.array((0.55, 0.75, 1.0)) * 45)
area((-4.6, 1.6, 3.2), (0.2, 2.0, 0.6), 0.5, 2.6, np.array((1.0, 0.62, 0.38)) * 9)
area((0.4, 4.5, 1.3), (0.4, 1.5, 0.3), 3.0, 0.10, WHITE * 9)
# ---- camera: low over the card, up past the reservoir, into the display
N = 96
key = [
    (0, (2.55, 1.75, 5.30), (0.36, 2.42, 0.5), -3.0, 33, 9, 0),
    (30, (1.75, 1.75, 3.90), (0.46, 2.30, 0.7), -1.0, 33, 7, 0),
    (62, (1.15, 2.72, 2.95), (0.60, 2.86, 0.6), 2.0, 36, 6.3, 0),
    (95, (0.36, 2.90, 1.95), (-0.02, 3.02, 0.52), 0.5, 44, 3.2, 0),
    (125, (0.02, 2.96, 1.50), (-0.13, 3.05, 0.55), 0, 50, 2.8, 0),
]
foc = [
    (0, (0.30, 1.55, 1.28)),
    (30, (0.40, 1.75, 1.25)),
    (62, (1.10, 2.75, 1.00)),
    (95, (-0.15, 3.0, 0.6)),
    (125, (-0.15, 3.0, 0.6)),
]


def pch(ks, f):  # smooth through all keys
    t = np.array([k[0] for k in ks], float)
    Y = np.array([np.r_[k[1]].astype(float) for k in ks])
    i = min(max(int(np.searchsorted(t, f, "right")) - 1, 0), len(t) - 2)
    d = [
        (Y[min(j + 1, len(t) - 1)] - Y[max(j - 1, 0)]) / (t[min(j + 1, len(t) - 1)] - t[max(j - 1, 0)])
        for j in range(len(t))
    ]
    h = t[i + 1] - t[i]
    u = (f - t[i]) / h
    return (
        (2 * u**3 - 3 * u * u + 1) * Y[i]
        + (u**3 - 2 * u * u + u) * h * d[i]
        + (3 * u * u - 2 * u**3) * Y[i + 1]
        + (u**3 - u * u) * h * d[i + 1]
    )


cam = []
for f in range(N + 1):
    e, a = pch([(k[0], k[1]) for k in key], f), pch([(k[0], k[2]) for k in key], f)
    ro, le, st = pch([(k[0], k[3:6]) for k in key], f)
    q = pch(foc, f)
    w = (a - e) / np.linalg.norm(a - e)
    hand = np.array([math.sin(f * 0.11 + k) * 0.006 + math.sin(f * 0.23 + 2 * k) * 0.003 for k in range(3)])
    cam.append(
        [*(e + hand), *a, ro, math.degrees(2 * math.atan(12 / le)), le * 0.01 / (2 * st), float((q - e) @ w)]
    )
# ---- write
write(cam, ["pcb", "pcb_mr", "pcb_n", "lcd", "label"])
