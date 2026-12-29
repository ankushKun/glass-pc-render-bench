"""Writes the Bloodshot film for one engine folder. mkblood.py ENGINE JOB [pass]
ENGINE is a folder in engines/. Also writes JOB/order.bin: where each part is in parts.glb.
pass: area lights through push_area_light with cast_shadow false (experiment 4); needs a dev engine"""

import sys, json, struct, numpy as np
from pathlib import Path

v, J = sys.argv[1], Path(sys.argv[2])
b = open(J / "parts.glb", "rb").read()
g = json.loads(b[20 : 20 + struct.unpack("<I", b[12:16])[0]])
names = [g["nodes"][i]["name"] for i in g["scenes"][0]["nodes"]]
info = json.loads((J / "scene.json").read_text())
np.array([names.index(p) for p in info["parts"]], "<f4").tofile(J / "order.bin")
e = info["env"]
dev = v == "dev"  # 0.1.1 can't write 16-bit pictures with a lens or a grade
lamps_pass = "pass" in sys.argv[3:]
root = Path(__file__).resolve().parent.parent / "engines" / v / "src/examples/flagship/bench.blood"
SOLID = """        let x = pole.cross(d).unit()
        let w = r.lamp[q + 6]
        let h = r.lamp[q + 7]
        let g = 1.0 / (std.f32.PI * w * h)
        s.studio_light_onesided(r.card, p, x.mul(w), d.cross(x).mul(h), v(r.lamp[q + 8] * g, r.lamp[q + 9] * g, r.lamp[q + 10] * g))
"""
PASS = """        s.push_area_light(r.card, bloodshot.AreaLight {
            position: p, target: p.add(d), up: pole, width: r.lamp[q + 6], height: r.lamp[q + 7]
            flux: v(r.lamp[q + 8], r.lamp[q + 9], r.lamp[q + 10]), one_sided: true, cast_shadow: false
        })
"""
root.write_text(
    """/// One neutral scene folder ($BENCH_JOB), played by Bloodshot.
namespace bloodshot.bench

priv fn v(x: f32, y: f32, z: f32) -> bloodshot.V3 { bloodshot.v3(x, y, z) }

pub struct Rig {
    priv parts: Vec<bloodshot.GlbInstance3D>
    priv card: bloodshot.MeshId
    priv order: Vec<f32>
    priv inst: Vec<f32>
    priv spin: Vec<f32>
    priv lamp: Vec<f32>
    priv cam: Vec<f32>
    priv mats: Vec<bloodshot.Material3D>
}

priv fn pose(a: Vec<f32>, o: u64) -> bloodshot.Transform3D {
    bloodshot.Transform3D { x: v(a[o], a[o + 1], a[o + 2]), y: v(a[o + 3], a[o + 4], a[o + 5]), z: v(a[o + 6], a[o + 7], a[o + 8]), origin: v(a[o + 9], a[o + 10], a[o + 11]) }
}

priv fn turned(m: bloodshot.Transform3D, a: f32) -> bloodshot.Transform3D {
    let c = std.f32.cos(a)
    let s = std.f32.sin(a)
    bloodshot.Transform3D { x: m.x.mul(c).add(m.y.mul(s)), y: m.y.mul(c).add(m.x.mul(0.0 - s)), z: m.z, origin: m.origin }
}

priv fn at(r: Rig, i: u64, k: f32, n: u64) -> f32 { r.cam[i * 10 + n] * (1.0 - k) + r.cam[i * 10 + 10 + n] * k }

priv fn camera(r: Rig, i: u64, k: f32) -> bloodshot.Camera3D {
    bloodshot.Camera3D {
        eye: v(at(r, i, k, 0), at(r, i, k, 1), at(r, i, k, 2)), target: v(at(r, i, k, 3), at(r, i, k, 4), at(r, i, k, 5)), fov_y_deg: at(r, i, k, 7)
        focus_distance: at(r, i, k, 9), lens_radius: at(r, i, k, 8), roll_deg: 0.0 - at(r, i, k, 6)
    }
}

priv fn expose(r: Rig, mut s: bloodshot.Scene3D, frame: f32) {
    let last = r.cam.len() / 10 - 2
    let j = (frame + 0.001).to_u64()
    let i = if j > last { last } else { j }
    let f = i.to_f32()
    s.begin_shutter(camera(r, i, 0.0), camera(r, i, 0.5), bloodshot.Trace3D {
        spp: 32u32, bounces: BOUNCESu32, denoise_passes: 0u32, exposure: 1.0, environment: v(ENV), zenith: v(ENV)
    })
    for k in 0..(r.inst.len() / 14) {
        let q = k * 14
        s.instance(r.parts[r.order[r.inst[q].to_u64()].to_u64()].part.mesh, pose(r.inst, q + 2), r.mats[r.inst[q + 1].to_u64()])
    }
    for k in 0..(r.spin.len() / 16) {
        let q = k * 16
        let base = pose(r.spin, q + 2)
        let a = r.spin[q + 15] + r.spin[q + 14] * f
        s.moving_instance(r.parts[r.order[r.spin[q].to_u64()].to_u64()].part.mesh, turned(base, a), turned(base, a + r.spin[q + 14] * 0.5), r.mats[r.spin[q + 1].to_u64()])
    }
    for k in 0..(r.lamp.len() / 11) {
        let q = k * 11
        let p = v(r.lamp[q], r.lamp[q + 1], r.lamp[q + 2])
        let d = v(r.lamp[q + 3], r.lamp[q + 4], r.lamp[q + 5]).sub(p).unit()
        let pole = if std.f32.abs(d.y) > 0.9 { v(0.0, 0.0, 1.0) } else { v(0.0, 1.0, 0.0) }
LAMP    }
}

impl bloodshot.Painter for Rig {
    fn draw(r: Rig, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        v.stack("bench", ui.Box { w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut _v =>
            expose(r, mut stage.scene3d, bloodshot.secs(sample.t_ns) * 24.0)
            stage.set_cinema_grade(bloodshot.gpu.CinemaGrade { agx_ocio: true, log_contrast: 1.12 })
        }
    }
}

priv fn read(path: str) -> Vec<u8> needs { std.sys.Fs } fails { bloodshot.Error } {
    try { std.sys.Fs.read(path)? } catch {
        std.sys.IoError { .. } => fail bloodshot.err(bloodshot.ErrorKind.Io, "cannot read '$path'")
    }
}

priv fn floats(b: Vec<u8>) -> Vec<f32> {
    let out: Vec<f32> = []
    for i in 0..(b.len() / 4) {
        let o = i * 4
        out.push(std.f32.from_bits(b[o].to_u32() | (b[o + 1].to_u32() << 8u32) | (b[o + 2].to_u32() << 16u32) | (b[o + 3].to_u32() << 24u32)))
    }
    out
}

priv fn pick(maps: Vec<bloodshot.Map3D>, i: f32) -> bloodshot.Map3D { if i >= 0.0 { maps[i.to_u64()] } else { bloodshot.Map3D {} } }

priv fn film(job: str) -> bloodshot.Scene<Rig> needs { std.sys.Fs } fails { bloodshot.Error } {
    let g = bloodshot.Geometry3D {}
    let glb = read("$job/parts.glb")?
    let parts = g.glb_scene(glb.view_of())?
    let maps: Vec<bloodshot.Map3D> = []
    for name in [TEXTURES] {
        let png = read("$job/$name.png")?
        maps.push(g.encoded_image(png.view_of())?)
    }
    let m = floats(read("$job/mat.bin")?)
    let mats: Vec<bloodshot.Material3D> = []
    for i in 0..(m.len() / 17) {
        let q = i * 17
        mats.push(bloodshot.Material3D {
            albedo: v(m[q], m[q + 1], m[q + 2]), roughness: m[q + 3], metallic: m[q + 4], emission: v(m[q + 5], m[q + 6], m[q + 7])
            ior: m[q + 8], sigma_a: v(m[q + 9], m[q + 10], m[q + 11]), clearcoat: m[q + 12], coat_roughness: 0.1
            albedo_map: pick(maps, m[q + 13]), metallic_roughness_map: pick(maps, m[q + 14]), normal_map: pick(maps, m[q + 15]), emissive_map: pick(maps, m[q + 16])
        })
    }
    let card = g.add(bloodshot.Mesh3D.panel())
    let cam = floats(read("$job/cam.bin")?)
    let length = (cam.len() / 10 - 1) * 1000000000u64 / 24u64 + 1u64
    let seq = bloodshot.Seq.new()
    let _ = seq.beat("Bench")
    seq.seek(length)
    bloodshot.Scene<Rig> {
        title: "Bench", duration_ns: length, geometry: move g
        rig: Rig {
            parts: move parts, card, order: floats(read("$job/order.bin")?), inst: floats(read("$job/inst.bin")?), spin: floats(read("$job/spin.bin")?)
            lamp: floats(read("$job/light.bin")?), cam: move cam, mats: move mats
        }
        spec: bloodshot.CanvasSpec {
            width_px: bloodshot.EvenPx(1920u32), height_px: bloodshot.EvenPx(1080u32), fps: bloodshot.Fps(24u32), scale: bloodshot.BackingScale.OneX
            DEEP..bloodshot.CanvasSpec.hd1080p60()
        }
        tl: seq.compile_timeline()?, audio: []
    }
}

pub fn main() -> u8 {
    provide { bloodshot.FilmHost } {
        let job = std.sys.Env.var("BENCH_JOB") ?? "job"
        try { bloodshot.run_cli(film(job)?) } catch {
            e => { std.sys.Stdio.eprintln("Bench: ${e.detail}"); 1u8 }
        }
    }
}
""".replace("LAMP", PASS if lamps_pass else SOLID)
    .replace("DEEP", "deep: true, " if dev else "")
    .replace("BOUNCES", str(info["bounces"]))
    .replace("ENV)", ", ".join(map(str, e)) + ")")
    .replace("TEXTURES", ", ".join(f'"{t}"' for t in info["textures"]))
)
