"""raw float pictures (colour, albedo, normal) -> the same noise filter as the others (OIDN on the graphics chip) -> AgX -> PNG. Reads frame numbers from stdin"""

import sys, os, time, ctypes as C, numpy as np
from pathlib import Path
from PIL import Image

O, W, H, how = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
OIDN = os.environ.get("OIDN_LIB") or os.path.expanduser("~/.local/opt/oidn/lib/libOpenImageDenoise.dylib")
L = C.CDLL(OIDN)
P, S = C.c_void_p, C.c_size_t
for n, r, a in (
    ("oidnNewDevice", P, [C.c_int]),
    ("oidnCommitDevice", None, [P]),
    ("oidnNewBuffer", P, [P, S]),
    ("oidnGetBufferData", P, [P]),
    ("oidnNewFilter", P, [P, C.c_char_p]),
    ("oidnSetFilterImage", None, [P, C.c_char_p, P, C.c_int, S, S, S, S, S]),
    ("oidnSetFilterBool", None, [P, C.c_char_p, C.c_bool]),
    ("oidnCommitFilter", None, [P]),
    ("oidnExecuteFilter", None, [P]),
    ("oidnGetDeviceError", C.c_int, [P, C.POINTER(C.c_char_p)]),
):
    f = getattr(L, n)
    f.restype, f.argtypes = r, a
dev = L.oidnNewDevice(5)
L.oidnCommitDevice(dev)
B = {k: L.oidnNewBuffer(dev, W * H * 12) for k in ("color", "albedo", "normal", "output")}
A = {
    k: np.ctypeslib.as_array(C.cast(L.oidnGetBufferData(b), C.POINTER(C.c_float)), (H, W, 3))
    for k, b in B.items()
}


def flt(ins, out, **k):
    f = L.oidnNewFilter(dev, b"RT")
    [L.oidnSetFilterImage(f, n.encode(), B[b], 3, W, H, 0, 0, 0) for n, b in ins.items()]
    L.oidnSetFilterImage(f, b"output", B[out], 3, W, H, 0, 0, 0)
    [L.oidnSetFilterBool(f, n.encode(), v) for n, v in k.items()]
    L.oidnCommitFilter(f)
    return f


F = [
    flt({"albedo": "albedo"}, "albedo"),
    flt({"normal": "normal"}, "normal"),
    flt({"color": "color", "albedo": "albedo", "normal": "normal"}, "output", hdr=True, cleanAux=True),
]


def hue(c):
    a, b = c.max(-1), c.min(-1)
    d = np.where(a - b > 0, a - b, 1)
    r, g, u = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(a == r, (g - u) / d, np.where(a == g, (u - r) / d + 2, (r - g) / d + 4)) / 6
    return np.where(a - b > 0, h % 1, 0)


MA = np.array(
    (
        (0.544812996, 0.373796137, 0.081390866),
        (0.140415538, 0.754143246, 0.105441215),
        (0.088811903, 0.178885106, 0.732302991),
    ),
    "f4",
)
MB = np.array(
    (
        (1.964894029, -0.856007909, -0.108886120),
        (-0.299309079, 1.326391892, -0.027082813),
        (-0.164356444, -0.238207402, 1.402563846),
    ),
    "f4",
)


def curve(x):
    s = np.where(x < 0.606060606, -0.565675607, 0.715198286)
    t = np.maximum(2.4 * (x - 0.606060606) / s, 0)
    return s * (t / (1 + t * np.sqrt(t)) ** (2 / 3)) + 0.489437090


def agx(x, sl=1.12):
    c = np.maximum(x, 0) @ MA.T
    ph = hue(c)
    l = (np.log2(np.maximum(c, 1e-10)) + 12.47393119) / 16.5
    l = np.clip((l - 10 / 16.5) * sl + 10 / 16.5, -10, 10)
    y = np.maximum(curve(l), 0) ** 2.4
    mx, mn = y.max(-1), y.min(-1)
    d = mx - mn
    q = hue(y)
    dh = q - ph
    q = np.where(dh > 0.5, q - 1, np.where(dh < -0.5, q + 1, q))
    h = ((ph + 0.4 * (q - ph)) % 1 * 6)[..., None]
    y = (
        np.where(
            (d > 1e-12)[..., None],
            mn[..., None] + np.clip(np.abs((h + np.array((0, 4, 2), "f4")) % 6 - 3) - 1, 0, 1) * d[..., None],
            y,
        )
        @ MB.T
    )
    m = y.min(-1)
    w = np.array((0.21035114, 0.64979777, 0.13985109), "f4")
    k = lambda v: np.where(v > 0, np.clip(np.maximum(v, 1e-30) ** 0.08, 0, 1), 0)
    Y = y @ w
    Y2 = 2 * Y - m
    Y2 = Y2 + (Y - Y2) * k(Y)
    o = y - m[..., None]
    n = o @ w
    n2 = 2 * n
    n2 = n2 + (n - n2) * k(n)
    return np.clip(
        np.where((m < 0)[..., None], o * np.where(n2 > Y2, Y2 / np.maximum(n2, 1e-12), 1)[..., None], y), 0, 1
    )


for line in sys.stdin:
    n = line.strip()
    t = time.time()
    r = np.fromfile(O / f"f{n}.raw", "<f4").reshape(-1, H, W, 3)
    x = r[0]
    if how == "oidn":
        A["color"][:] = r[0]
        A["albedo"][:] = r[1]
        A["normal"][:] = r[2]
        [L.oidnExecuteFilter(f) for f in F]
        e = C.c_char_p()
        L.oidnGetDeviceError(dev, C.byref(e)) and print("OIDN", e.value, file=sys.stderr)
        x = A["output"].copy()
    t2 = time.time()
    y = agx(x)
    Image.fromarray(
        (
            np.where(y > 0.0031308, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - 0.055, y * 12.92) * 255 + 0.5
        ).astype(np.uint8)
    ).save(O / f"f{n}.png", compress_level=1)
    (O / f"f{n}.raw").unlink()
    print("POST", n, "filter", round(t2 - t, 3), "picture", round(time.time() - t2, 3), flush=True)
