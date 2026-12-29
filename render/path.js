// three-gpu-pathtracer (WebGPU). A picture is the mean of K moments of the open shutter, each with spp / K samples
import * as THREE from "three/webgpu";
import { WebGPUPathTracer } from "three-gpu-pathtracer/webgpu";
import { PhysicalCamera } from "/npm/three-gpu-pathtracer/src/objects/PhysicalCamera.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { load, shapes } from "/common.js";
import { MeshBVH, SAH } from "three-mesh-bvh";
import { AuxDebugMaterial } from "/npm/three-gpu-pathtracer/src/webgpu/materials/debug/AuxDebugMaterial.js";
const q = new URLSearchParams(location.search),
  W = +q.get("w"),
  H = +q.get("h"),
  SPP = +q.get("s"),
  K = Math.min(+(q.get("k") ?? 8), SPP),
  T0 = performance.now();
const renderer = new THREE.WebGPURenderer({
  antialias: false,
  requiredLimits: { maxStorageBufferBindingSize: 2147483644, maxBufferSize: 2147483644 },
});
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.NoToneMapping;
await renderer.init();
const J = await load(THREE, GLTFLoader),
  scene = new THREE.Scene(),
  e = J.info.env,
  env = new THREE.DataTexture(
    new Float32Array([...Array(8)].flatMap(() => [...e, 1])),
    4,
    2,
    THREE.RGBAFormat,
    THREE.FloatType,
  );
env.mapping = THREE.EquirectangularReflectionMapping;
env.colorSpace = THREE.LinearSRGBColorSpace;
env.minFilter = env.magFilter = THREE.LinearFilter;
env.needsUpdate = true;
scene.environment = env;
scene.background = env;
const add = (part, mat, M) => {
  const m = new THREE.Mesh(J.geo[part], J.materials[mat]);
  m.matrixAutoUpdate = false;
  m.matrix.copy(M);
  scene.add(m);
  return m;
};
for (const m of J.materials) if (m.transmission) m.side = THREE.DoubleSide;
for (const t of J.things) add(t.part, t.mat, t.M);
const rot = J.turning.map((t) => add(t.part, t.mat, t.M)),
  mov = J.moving.map((t) => add(t.part, t.mat, new THREE.Matrix4())),
  live = new Map();
// shapes that change: a new surface gets a new search tree, a bent one keeps its tree and only refits it
async function reshape(f, u, fresh) {
  if (!J.info.anim) return;
  if (fresh) {
    reshape.now = await shapes(J.info, f);
    for (const a of reshape.now) {
      let o = live.get(a.name);
      if (!o) {
        o = new THREE.Mesh(new THREE.BufferGeometry(), J.materials[a.mat]);
        o.matrixAutoUpdate = false;
        scene.add(o);
        live.set(a.name, o);
      }
      if (!a.fixed || !o.geometry.boundsTree) {
        const g = new THREE.BufferGeometry();
        g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(a.P.length), 3));
        g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(a.N), 3));
        g.setAttribute("uv", new THREE.BufferAttribute(a.uv ?? new Float32Array((a.P.length / 3) * 2), 2));
        g.setIndex(new THREE.BufferAttribute(new Uint32Array(a.I), 1));
        o.geometry.dispose();
        o.geometry = g;
      } else o.geometry.attributes.normal.array.set(a.N);
    }
  }
  for (const a of reshape.now) {
    const g = live.get(a.name).geometry,
      p = g.attributes.position.array;
    for (let i = 0; i < p.length; i++) p[i] = a.P[i] + a.step[i] * u * 2;
    g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true;
    if (g.boundsTree) g.boundsTree.refit();
    else g.boundsTree = new MeshBVH(g, { strategy: SAH, targetLeafSize: 5 });
  }
}
await reshape(0, 0, true);
for (const l of J.lights) {
  const g = 1 / (Math.PI * l.w * l.h),
    L = new THREE.RectAreaLight(new THREE.Color(l.flux[0] * g, l.flux[1] * g, l.flux[2] * g), 1, l.w, l.h);
  L.matrixAutoUpdate = false;
  L.matrix.makeBasis(l.x.clone().negate(), l.y, l.n.clone().negate()).setPosition(l.at);
  scene.add(L);
}
const cam = new PhysicalCamera(50, W / H, 0.01, 100);
cam.matrixAutoUpdate = false;
scene.add(cam);
const pose = (f, u) => {
  const c = J.camera(f, u);
  cam.matrix.makeBasis(c.x, c.y, c.z).setPosition(c.e);
  cam.fov = c.fov;
  cam.updateProjectionMatrix();
  cam.bokehSize = c.lens * 2000;
  cam.focusDistance = c.focus;
  J.turning.forEach((t, i) => rot[i].matrix.copy(J.turned(t, f + u)));
  mov.forEach((o, i) => o.matrix.copy(J.moved(i, f, u)));
  scene.updateMatrixWorld(true);
};
pose(0, 0);
const pt = new WebGPUPathTracer(renderer);
pt.synchronizeRenderSize = false;
pt.setSize(W, H);
pt.maxBounces = J.info.bounces;
pt.dynamicLowRes = false;
pt.minSamples = 0;
pt.renderDelay = 0;
pt.fadeDuration = 0;
pt.renderToCanvas = false;
pt.adaptiveFrameBudget = false;
pt.frameBudget = +(q.get("budget") ?? W * H);
pt.stableNoise = false;
pt.maxSamples = Math.ceil(SPP / K);
pt.filterGlossyFactor = 0;
pt.clampIndirect = 10;
const t1 = performance.now();
await pt.setScene(scene, cam);
const build = (performance.now() - t1) / 1000,
  tick = () =>
    new Promise((r) => {
      const c = new MessageChannel();
      c.port1.onmessage = r;
      c.port2.postMessage(0);
    });
const out = new THREE.RenderTarget(W, H, {
  type: THREE.FloatType,
  format: THREE.RGBAFormat,
  depthBuffer: false,
});
out.texture.colorSpace = THREE.LinearSRGBColorSpace;
const aux = q.get("aux") !== "0",
  auxQuad = new THREE.QuadMesh(new AuxDebugMaterial());
if (aux) pt._pathTracer.setAccumulateAux(true);
const settle = async () => {
  let n = 0;
  for (;;) {
    pt.renderSample();
    n++;
    if (n % 2 === 0) {
      await renderer.backend.device.queue.onSubmittedWorkDone();
      if (pt.compiling) {
        await new Promise((r) => setTimeout(r, 5));
        continue;
      }
      const c = await pt.getSampleCountsAsync();
      if (c.min >= pt.maxSamples || c.finished >= 1 || c.avg >= pt.maxSamples) return n;
    } else await tick();
  }
};
const grab = async (buffer) => {
  const old = renderer.getRenderTarget();
  renderer.setRenderTarget(out);
  if (buffer) {
    auxQuad.material.texture = pt._pathTracer.auxTarget;
    auxQuad.material.showNormal = buffer === "normal";
    auxQuad.render(renderer);
  } else pt.renderTo(out, { output: "accumulated" });
  renderer.setRenderTarget(old);
  return renderer.readRenderTargetPixelsAsync(out, 0, 0, W, H);
};
window.run = async (list) => {
  const T = [];
  for (const f of list) {
    const t = performance.now(),
      sum = [0, 1, 2].map(() => new Float32Array(W * H * 3));
    let n = 0;
    for (let k = 0; k < K; k++) {
      pose(f, ((k + 0.5) / K) * 0.5);
      if (J.info.anim) {
        await reshape(f, ((k + 0.5) / K) * 0.5, k === 0);
        await pt.setScene(scene, cam);
      } else {
        pt.updateCamera();
        pt.updateTransforms();
      }
      n += await settle();
      for (const [i, b] of (aux ? [null, "albedo", "normal"] : [null]).entries()) {
        const a = await grab(b),
          s = sum[i];
        for (let p = 0, j = 0; j < s.length; p += 4, j += 3) {
          s[j] += a[p] / K;
          s[j + 1] += a[p + 1] / K;
          s[j + 2] += a[p + 2] / K;
        }
      }
    }
    const s = (performance.now() - t) / 1000;
    await fetch(`/raw/${f}`, { method: "POST", body: new Blob(sum) });
    T.push([f, s, n]);
  }
  return T;
};
window.ready = { load: J.seconds, build, total: (performance.now() - T0) / 1000, frames: J.info.frames };
