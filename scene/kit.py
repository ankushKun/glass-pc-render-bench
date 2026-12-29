"""Shapes, materials and the writer that every scene shares. Y is up, 1 unit = 10 cm.

A scene folder holds: parts.glb (shapes), inst.bin (part, material, 3 axes, origin), spin.bin (the same plus radians a
picture and start angle, turning about its own z), mat.bin, light.bin, cam.bin, and for scenes with simulations
move.bin (parts with a place of their own in every picture) and anim/ (a new mesh or hair for every picture)."""

import bpy, bmesh, sys, math, random, json
import numpy as np
from pathlib import Path
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1])
random.seed(5)
rng = np.random.default_rng(5)
D = bpy.data
sc = bpy.context.scene
for o in list(D.objects):
    D.objects.remove(o)
PART, MAT, INST, SPIN, LIGHT = {}, {}, [], [], []
tris = {}
pi, tau = math.pi, math.tau


def T(x=0, y=0, z=0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def S(x, y=None, z=None):
    return np.diag([x, x if y is None else y, x if z is None else z, 1.0])


def Rot(ax, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]
    m[i, i] = c
    m[i, j] = -s
    m[j, i] = s
    m[j, j] = c
    return m


def reg(name, V, F, uv=None, smooth=40):
    if name in PART:
        return name
    me = D.meshes.new(name)
    V = np.asarray(V, float)
    me.from_pydata([(x, -z, y) for x, y, z in V.tolist()], [], [list(f) for f in F])
    me.update()
    L = me.uv_layers.new(name="UVMap")
    if uv is not None:
        idx = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", idx)
        L.data.foreach_set("uv", np.asarray(uv, float)[idx].ravel())
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = D.objects.new(name, me)
    sc.collection.objects.link(o)
    PART[name] = len(PART)
    tris[name] = sum(len(p.vertices) - 2 for p in me.polygons)
    return name


def B(w, h, d, b=0.006, seg=2):
    n = f"box_{w:g}_{h:g}_{d:g}_{b:g}"
    if n in PART:
        return n
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * h, v.co.z * d))
    if b:
        bmesh.ops.bevel(
            bm,
            geom=bm.edges[:],
            offset=min(b, w / 2.5, h / 2.5, d / 2.5),
            segments=seg,
            affect="EDGES",
            profile=0.6,
        )
    bm.normal_update()
    V = [tuple(v.co) for v in bm.verts]
    [setattr(v, "index", i) for i, v in enumerate(bm.verts)]
    F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return reg(n, V, F, smooth=45)


def lathe(name, prof, n=48, teeth=0, deep=0.05, smooth=35):
    """prof: (radius, y), from below upwards; closed at both ends when the radius is 0"""
    if name in PART:
        return name
    V, F = [], []
    R = len(prof)
    for r, y in prof:
        for k in range(n):
            q = r * (1 - deep * (teeth and (k * teeth // n * 2 != k * teeth * 2 // n)))
            V.append((q * math.cos(tau * k / n), y, -q * math.sin(tau * k / n)))
    for i in range(R - 1):
        for k in range(n):
            j = (k + 1) % n
            F.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    if prof[0][0] > 0:
        F.append(tuple(range(n))[::-1])
    if prof[-1][0] > 0:
        F.append(tuple((R - 1) * n + k for k in range(n)))
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    [bm.faces.new([vs[i] for i in f]) for f in F]
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    V = [tuple(v.co) for v in bm.verts]
    F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return reg(name, V, F, smooth=smooth)


def ringy(name, ro, ri, h, n=128):  # flat open ring
    V, F = [], []
    for q, y in ((ri, 0), (ro, 0), (ro, h), (ri, h)):
        V += [(q * math.cos(tau * k / n), y, -q * math.sin(tau * k / n)) for k in range(n)]
    for i in range(4):
        for k in range(n):
            j = (k + 1) % n
            a, c = i * n, (i + 1) % 4 * n
            F.append((a + k, a + j, c + j, c + k))
    return reg(name, V, F, smooth=40)


def shell(name, ro, ri, h, n=96, b=0.01):  # a glass cylinder with a wall: one closed surface
    P = [(ri, b), (ri + b, 0), (ro - b, 0), (ro, b), (ro, h - b), (ro - b, h), (ri + b, h), (ri, h - b)]
    V, F = [], []
    for r, y in P:
        V += [(r * math.cos(tau * k / n), y, -r * math.sin(tau * k / n)) for k in range(n)]
    for i in range(8):
        for k in range(n):
            j = (k + 1) % n
            a, c = i * n, (i + 1) % 8 * n
            F.append((a + k, a + j, c + j, c + k))
    return reg(name, V, F, smooth=50)


def frame(name, w, h, d, r, n=96):  # a plate with a round hole, facing z
    if name in PART:
        return name
    V, F = [], []
    sq = []
    for k in range(n):
        a = tau * k / n
        c, s = math.cos(a), math.sin(a)
        t = min(w / 2 / max(abs(c), 1e-9), h / 2 / max(abs(s), 1e-9))
        sq.append((c * t, s * t))
    ci = [(math.cos(tau * k / n), math.sin(tau * k / n)) for k in range(n)]
    e = 0.014
    for ring in ([(x, y, 0) for x, y in sq], [(x * (1 - e), y * (1 - e), e) for x, y in sq], None):
        if ring:
            V += ring
    V = (
        [(x, y, -d / 2 + e) for x, y in sq]
        + [(x, y, d / 2 - e) for x, y in sq]
        + [(x * (1 - e / w * 2), y * (1 - e / h * 2), d / 2) for x, y in sq]
        + [((r + e) * x, (r + e) * y, d / 2) for x, y in ci]
        + [(r * x, r * y, d / 2 - e) for x, y in ci]
        + [(r * x, r * y, -d / 2 + e) for x, y in ci]
        + [((r + e) * x, (r + e) * y, -d / 2) for x, y in ci]
        + [(x * (1 - e / w * 2), y * (1 - e / h * 2), -d / 2) for x, y in sq]
    )
    for i in range(8):
        for k in range(n):
            j = (k + 1) % n
            a, c = i * n, (i + 1) % 8 * n
            F.append((a + k, a + j, c + j, c + k))
    return reg(name, V, F, smooth=30)


def path(pts, r=0.18, step=0.03):  # polyline with rounded corners, evenly walked
    P = [np.array(p, float) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        q = min(r, np.linalg.norm(a - b) * 0.49, np.linalg.norm(c - b) * 0.49)
        s, e = b + u * q, b + v * q
        out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, 14)]
    out.append(P[-1])
    out = np.array(out)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    n = max(4, int(L[-1] / step))
    s = np.linspace(0, L[-1], n)
    return np.stack([np.interp(s, L, out[:, i]) for i in range(3)], 1)


def frames(P):
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    u = np.cross(t[0], (0.3, 0.9, 0.2))
    u /= np.linalg.norm(u)
    U = []
    for q in t:
        u = u - q * (u @ q)
        u /= np.linalg.norm(u)
        U.append(u)
    U = np.array(U)
    return U, np.cross(t, U)


def sweep(P, r, n=20, r2=None):  # tube, closed; with r2 a pipe with a wall
    U, W = frames(P)
    a = np.arange(n) * tau / n
    ring = lambda rr: (
        P[:, None] + rr * (U[:, None] * np.cos(a)[None, :, None] + W[:, None] * np.sin(a)[None, :, None])
    )
    N = len(P)
    q = lambda o, i, k: o + i * n + k % n
    V = ring(r).reshape(-1, 3)
    F = [
        (q(0, i, k), q(0, i, k + 1), q(0, i + 1, k + 1), q(0, i + 1, k))
        for i in range(N - 1)
        for k in range(n)
    ]
    M = N * n
    if r2:
        V = np.r_[V, ring(r2).reshape(-1, 3)]
        F += [
            (q(M, i, k), q(M, i + 1, k), q(M, i + 1, k + 1), q(M, i, k + 1))
            for i in range(N - 1)
            for k in range(n)
        ]
        F += [(q(0, 0, k), q(M, 0, k), q(M, 0, k + 1), q(0, 0, k + 1)) for k in range(n)] + [
            (q(0, N - 1, k), q(0, N - 1, k + 1), q(M, N - 1, k + 1), q(M, N - 1, k)) for k in range(n)
        ]
    else:
        F += [tuple(range(n))[::-1], tuple(q(0, N - 1, k) for k in range(n))]
    return V, F


def braid(
    P, R, K=16, turns=9.0
):  # woven sleeve: K flat strands, half each way, going over and under each other
    U, W = frames(P)
    N = len(P)
    s = np.arange(N) / N
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    V, F = [], []
    o = 0
    for k in range(K):
        d = 1 if k % 2 else -1
        a = tau * (k // 2) / (K / 2) + d * tau * turns * L / 4 * s
        ov = 0.055 * R * np.cos(a * K / 2 * d + (0 if d > 0 else pi))
        C = np.cos(a)[:, None] * U + np.sin(a)[:, None] * W
        side = np.gradient(P + C * R, axis=0)
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        side = np.cross(side, C)
        w = R * 0.30
        rr = (R + ov)[:, None]
        V += [
            (P + C * (rr - 0.03 * R) - side * w),
            (P + C * (rr + 0.07 * R) - side * w * 0.5),
            (P + C * (rr + 0.07 * R) + side * w * 0.5),
            (P + C * (rr - 0.03 * R) + side * w),
        ]
        F += [
            (o + c * N + i, o + (c + 1) % 4 * N + i, o + (c + 1) % 4 * N + i + 1, o + c * N + i + 1)
            for c in range(4)
            for i in range(N - 1)
        ]
        o += 4 * N
    return np.concatenate(V), F


def merged(name, meshes, **k):
    V, F, o = [], [], 0
    for v, f in meshes:
        V.append(np.asarray(v))
        F += [tuple(i + o for i in q) for q in f]
        o += len(v)
    return reg(name, np.concatenate(V), F, **k)


def mat(
    n,
    a=(0.5, 0.5, 0.5),
    r=0.5,
    m=0,
    e=(0, 0, 0),
    ior=0,
    sig=(0, 0, 0),
    coat=0,
    tex=None,
    mr=None,
    nrm=None,
    etex=None,
):
    MAT[n] = dict(
        id=len(MAT), a=a, r=r, m=m, e=e, ior=ior, sig=sig, coat=coat, tex=tex, mr=mr, nrm=nrm, etex=etex
    )


def put(part, m, M=None):
    INST.append((PART[part], MAT[m]["id"], np.eye(4) if M is None else M))
    return part


def area(at, to, w, h, flux):
    LIGHT.append((*at, *to, w, h, *flux))


AMB, TEAL, WHITE = np.array((1.0, 0.30, 0.055)), np.array((0.05, 0.42, 1.0)), np.array((1.0, 0.94, 0.86))


def write(cam, TEX, env=(0.012, 0.014, 0.020), **more):
    """cam: one row a picture and one more, for the last shutter"""
    OUT.mkdir(exist_ok=True, parents=True)
    w = lambda n, a: np.array(a, "<f4").tofile(OUT / n)
    col = lambda M: [*M[:3, 0], *M[:3, 1], *M[:3, 2], *M[:3, 3]]
    tx = lambda n: TEX.index(n) if n else -1
    INST.sort(key=lambda q: (q[0], q[1]))
    w("inst.bin", [[p, m, *col(M)] for p, m, M in INST])
    w("spin.bin", [[p, m, *col(M), sp, ph] for p, m, M, sp, ph in SPIN])
    w("light.bin", LIGHT)
    w("cam.bin", cam)
    w(
        "mat.bin",
        [
            [
                *m["a"],
                m["r"],
                m["m"],
                *m["e"],
                m["ior"],
                *m["sig"],
                m["coat"],
                tx(m["tex"]),
                tx(m["mr"]),
                tx(m["nrm"]),
                tx(m["etex"]),
            ]
            for m in MAT.values()
        ],
    )
    names = list(PART)
    total = sum(tris[names[p]] for p, *_ in INST) + sum(tris[names[s[0]]] for s in SPIN)
    info = dict(
        frames=len(cam) - 1,
        fps=24,
        parts=names,
        materials=list(MAT),
        textures=TEX,
        instances=len(INST),
        spinning=len(SPIN),
        lights=len(LIGHT),
        unique_triangles=sum(tris.values()),
        triangles=total,
        env=list(env),
        bounces=16,
        exposure=1.0,
        **more,
    )
    (OUT / "scene.json").write_text(json.dumps(info, indent=1))
    print("SCENE", {k: v for k, v in info.items() if not isinstance(v, list)}, len(PART), "parts")
    bpy.ops.export_scene.gltf(
        filepath=str(OUT / "parts.glb"),
        export_yup=True,
        export_apply=False,
        export_materials="NONE",
        export_animations=False,
        export_cameras=False,
        export_lights=False,
    )
    print("GLB", (OUT / "parts.glb").stat().st_size // 1000000, "MB")


def blob(name, balls, voxel=0.02, smooth_steps=6, smooth=60):
    """Ellipsoids (centre, radii, turn matrix or None) melted into one closed skin"""
    bm = bmesh.new()
    for c, r, turn in balls:
        M = T(*c) @ (np.eye(4) if turn is None else turn) @ S(*r)
        start = len(bm.verts)
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        bm.verts.ensure_lookup_table()
        for v in bm.verts[start:]:
            v.co = Vector((M @ np.array((*v.co, 1.0)))[:3])
    me = D.meshes.new("blob")
    bm.to_mesh(me)
    bm.free()
    o = D.objects.new("blob", me)
    sc.collection.objects.link(o)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    m = o.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = 0.6, smooth_steps
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V, F = [tuple(v.co) for v in e.vertices], [tuple(p.vertices) for p in e.polygons]
    D.objects.remove(o)
    return reg(name, V, F, smooth=smooth) if name else (np.array(V), F)


def ball(name, r=1.0, n=4):
    if name in PART:
        return name
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=n, radius=r)
    V, F = [tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return reg(name, V, F, smooth=180)


def bucket(name, w, h, d, t, floor):
    """An open glass box with walls: one closed surface, standing on y = 0"""
    bm = bmesh.new()
    lo = lambda a, b, y: [bm.verts.new((x, y, z)) for x, z in ((-a, -b), (a, -b), (a, b), (-a, b))]
    A, C, E, G = (
        lo(w / 2, d / 2, 0),
        lo(w / 2, d / 2, h),
        lo(w / 2 - t, d / 2 - t, h),
        lo(w / 2 - t, d / 2 - t, floor),
    )
    for p, q in ((A, C), (C, E), (E, G)):
        for i in range(4):
            bm.faces.new((p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]))
    bm.faces.new(A)
    bm.faces.new(G)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.008, segments=2, affect="EDGES", profile=0.6)
    bm.verts.index_update()
    V, F = [tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return reg(name, V, F, smooth=45)


def quad(name, w, h, uv=((0, 0), (1, 0), (1, 1), (0, 1))):  # faces z
    return reg(
        name,
        [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)],
        [(0, 1, 2, 3)],
        uv,
        0,
    )


def along(keys, f):  # a smooth curve through keys (picture, values...)
    t = np.array([k[0] for k in keys], float)
    Y = np.array([np.ravel(k[1]).astype(float) for k in keys])
    n = len(t)
    i = min(max(int(np.searchsorted(t, f, "right")) - 1, 0), n - 2)
    a = lambda j: (max(j - 1, 0), min(j + 1, n - 1))
    d = [(Y[a(j)[1]] - Y[a(j)[0]]) / (t[a(j)[1]] - t[a(j)[0]]) for j in range(n)]
    h = t[i + 1] - t[i]
    u = (f - t[i]) / h
    return (
        (2 * u**3 - 3 * u * u + 1) * Y[i]
        + (u**3 - 2 * u * u + u) * h * d[i]
        + (3 * u * u - 2 * u**3) * Y[i + 1]
        + (u**3 - u * u) * h * d[i + 1]
    )


def camera(keys, focus, N, shake=1.0):
    """keys: (picture, eye, target, (roll, lens in mm for a 24 mm high sensor, f-stop)). Rows for write()"""
    out = []
    for f in range(N + 1):
        e, a = along([(k[0], k[1]) for k in keys], f), along([(k[0], k[2]) for k in keys], f)
        ro, le, st = along([(k[0], k[3]) for k in keys], f)
        q = along(focus, f)
        w = (a - e) / np.linalg.norm(a - e)
        hand = shake * np.array(
            [math.sin(f * 0.11 + k) * 0.006 + math.sin(f * 0.23 + 2 * k) * 0.003 for k in range(3)]
        )
        out.append(
            [
                *(e + hand),
                *a,
                ro,
                math.degrees(2 * math.atan(12 / le)),
                le * 0.01 / (2 * st),
                float((q - e) @ w),
            ]
        )
    return out


def write_moves(rows):
    """move.bin: for every picture the same parts in the same order: part, material, place when the shutter opens and closes"""
    c = lambda M: [*M[:3, 0], *M[:3, 1], *M[:3, 2], *M[:3, 3]]
    np.array([[PART[p], MAT[m]["id"], *c(A), *c(Z)] for r in rows for p, m, A, Z in r], "<f4").tofile(
        OUT / "move.bin"
    )
    return len(rows[0])


def write_mesh(name, f, P, N, I, step):
    """anim/NAME_0000.bin: counts, then positions, normals, the way travelled until the shutter closes, and triangles"""
    (OUT / "anim").mkdir(exist_ok=True, parents=True)
    with open(OUT / "anim" / f"{name}_{f:04d}.bin", "wb") as h:
        np.array([len(P), len(I) * 3], "<u4").tofile(h)
        for a in (P, N, step):
            np.asarray(a, "<f4").tofile(h)
        np.asarray(I, "<u4").tofile(h)
