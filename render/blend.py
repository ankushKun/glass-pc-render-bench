"""Blender Cycles. blender -b --factory-startup -P blend.py -- JOB OUT size=1920x1080 spp=64 at=0,45,90 | range=0-96 [mp4=file] [adaptive=0] [denoise=1] [exr=1]"""

import time

T0 = time.time()
import bpy, sys, json, math
import numpy as np
from pathlib import Path
from mathutils import Matrix

A = sys.argv[sys.argv.index("--") + 1 :]
J, OUT = Path(A[0]), Path(A[1])
opt = dict(a.split("=", 1) for a in A[2:])
OUT.mkdir(parents=True, exist_ok=True)
info = json.loads((J / "scene.json").read_text())
D = bpy.data
s = bpy.context.scene
for o in list(D.objects):
    D.objects.remove(o)
rd = lambda n, k: np.fromfile(J / n, "<f4").reshape(-1, k)
C = np.array(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1.0)))
Ci = C.T
m44 = lambda q: np.array(
    ((q[0], q[3], q[6], q[9]), (q[1], q[4], q[7], q[10]), (q[2], q[5], q[8], q[11]), (0, 0, 0, 1.0))
)
up = lambda M: Matrix((C @ M @ Ci).tolist())
bpy.ops.import_scene.gltf(filepath=str(J / "parts.glb"))
mesh = {o.name: o.data for o in D.objects}
[D.objects.remove(o) for o in list(D.objects)]
T1 = time.time()
img = [D.images.load(str(J / f"{t}.png")) for t in info["textures"]]
mats = []
for name, r in zip(info["materials"], rd("mat.bin", 17)):
    m = D.materials.new(name)
    m.use_nodes = True
    t, l = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == "BSDF_PRINCIPLED")
    i = b.inputs
    r = [float(x) for x in r]
    mats.append(m)
    i["Base Color"].default_value = (*r[0:3], 1)
    i["Roughness"].default_value = r[3]
    i["Metallic"].default_value = r[4]
    i["Coat Weight"].default_value = r[12]
    i["Coat Roughness"].default_value = 0.1
    i["IOR"].default_value = 1.5

    def tex(k, srgb):
        n = t.new("ShaderNodeTexImage")
        n.image = img[int(r[k])]
        n.image.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
        return n.outputs[0]

    if r[5] + r[6] + r[7] > 0:
        k = max(r[5:8])
        i["Emission Color"].default_value = (*[x / k for x in r[5:8]], 1)
        i["Emission Strength"].default_value = k
        if r[16] >= 0:
            l.new(tex(16, True), i["Emission Color"])
    if r[8] > 1:
        i["Transmission Weight"].default_value = 1
        i["IOR"].default_value = r[8]
        i["Roughness"].default_value = 0
        k = max(r[9:12])
        if k > 0:
            v = t.new("ShaderNodeVolumeAbsorption")
            v.inputs["Density"].default_value = k
            v.inputs["Color"].default_value = (*[1 - x / k for x in r[9:12]], 1)
            l.new(v.outputs[0], next(n for n in t if n.type == "OUTPUT_MATERIAL").inputs["Volume"])
    if r[13] >= 0:
        l.new(tex(13, True), i["Base Color"])
    if r[14] >= 0:
        q = t.new("ShaderNodeSeparateColor")
        l.new(tex(14, False), q.inputs[0])
        l.new(q.outputs[1], i["Roughness"])
        l.new(q.outputs[2], i["Metallic"])
    if r[15] >= 0:
        q = t.new("ShaderNodeNormalMap")
        l.new(tex(15, False), q.inputs["Color"])
        l.new(q.outputs[0], i["Normal"])
data = {}
link = s.collection.objects.link


def thing(p, m):
    if (p, m) not in data:
        me = mesh[info["parts"][p]].copy()
        me.materials.clear()
        me.materials.append(mats[m])
        data[p, m] = me
    o = D.objects.new("i", data[p, m])
    link(o)
    return o


for q in rd("inst.bin", 14):
    thing(int(q[0]), int(q[1])).matrix_world = up(m44(q[2:]))
N = info["frames"]


def linear(o):
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"


for q in rd("spin.bin", 16):
    e = D.objects.new("e", None)
    link(e)
    e.matrix_world = up(m44(q[2:]))
    o = thing(int(q[0]), int(q[1]))
    o.parent = e
    for f in (0, N + 1):
        o.rotation_euler[1] = -float(q[15] + q[14] * f)
        o.keyframe_insert("rotation_euler", index=1, frame=f)
    linear(o)
for q in rd("light.bin", 11):
    at, to, w, h, fx = q[:3], q[3:6], float(q[6]), float(q[7]), q[8:]
    f = (to - at) / np.linalg.norm(to - at)
    pole = np.array((0, 0, 1.0) if abs(f[1]) > 0.9 else (0, 1.0, 0))
    x = np.cross(pole, f)
    x /= np.linalg.norm(x)
    y = np.cross(f, x)
    k = float(max(fx))
    li = D.lights.new("l", "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y = w, h
    li.energy = k
    li.color = [float(c) / k for c in fx]
    o = D.objects.new("l", li)
    link(o)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = -x, y, -f, at
    o.matrix_world = Matrix((C @ M).tolist())
w = D.worlds.new("w")
s.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (*info["env"], 1)
bg.inputs[1].default_value = 1
cam = D.objects.new("cam", D.cameras.new("cam"))
link(cam)
s.camera = cam
cam.rotation_mode = "QUATERNION"
cd = cam.data
cd.sensor_fit = "VERTICAL"
cd.sensor_height = 24
cd.dof.use_dof = True
cd.clip_start = 0.01
prev = None
for f, q in enumerate(rd("cam.bin", 10)):
    at, to = q[:3], q[3:6]
    z = (at - to) / np.linalg.norm(at - to)
    x = np.cross((0, 1.0, 0), z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    a = math.radians(q[6])
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (
        x * math.cos(a) + y * math.sin(a),
        y * math.cos(a) - x * math.sin(a),
        z,
        at,
    )
    lo, ro, _ = Matrix((C @ M).tolist()).decompose()
    ro = -ro if prev and prev.dot(ro) < 0 else ro
    prev = ro
    cam.location, cam.rotation_quaternion = lo, ro
    cd.lens = 12 / math.tan(math.radians(q[7]) / 2)
    cd.dof.focus_distance = float(q[9])
    cd.dof.aperture_fstop = cd.lens * 0.001 / (2 * float(q[8]))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cd.keyframe_insert("lens", frame=f)
    cd.dof.keyframe_insert("focus_distance", frame=f)
    cd.dof.keyframe_insert("aperture_fstop", frame=f)
linear(cam)
linear(cd)
r = s.render
r.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "METAL"
pr.get_devices()
[setattr(d, "use", d.type == "METAL") for d in pr.devices]
pr.metalrt = opt.get("metalrt", "ON")
c = s.cycles
c.device = "GPU"
c.samples = int(opt.get("spp", 64))
c.use_adaptive_sampling = opt.get("adaptive", "0") != "0"
c.use_denoising = opt.get("denoise", "1") == "1"
c.denoiser = "OPENIMAGEDENOISE"
c.denoising_use_gpu = True
c.denoising_prefilter = opt.get("prefilter", "ACCURATE")
c.seed = int(opt.get("seed", 0))
c.use_animated_seed = opt.get("animseed", "0") == "1"
c.adaptive_threshold = float(opt.get("adaptive", 0) or 0.01) or 0.01
n = info["bounces"]
c.max_bounces = c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = n
c.transparent_max_bounces = 8
c.sample_clamp_indirect = 10
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.motion_blur_position = "START"
c.use_light_tree = True
r.use_persistent_data = True
W, H = map(int, opt.get("size", "1920x1080").split("x"))
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = W, H, 100, info["fps"]
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
r.image_settings.file_format = "PNG"
r.image_settings.compression = 15
s.frame_start, s.frame_end = 0, N - 1
T2 = time.time()
print("TIME import", round(T1 - T0, 2), "scene", round(T2 - T1, 2), flush=True)
if "range" in opt:
    a, b = map(int, opt["range"].split("-"))
    s.frame_start, s.frame_end = a, b - 1
    last = [time.time()]
    bpy.app.handlers.render_write.append(
        lambda *_: (
            print("FRAME", s.frame_current, round(time.time() - last[0], 3), flush=True),
            last.__setitem__(0, time.time()),
        )
    )
    r.filepath = str(OUT / "f_####.png")
    bpy.ops.render.render(animation=True)
else:
    for f in map(int, opt["at"].split(",")):
        s.frame_set(f)
        r.filepath = str(OUT / f"f{f}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(time.time() - t, 3), flush=True)
print("TIME total", round(time.time() - T0, 2), flush=True)
