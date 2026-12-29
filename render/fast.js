// plain three.js (WebGL): its own physical materials, transmission and shadow maps. A picture is the mean of S passes; every pass has its own
// moment, place on the lens, place in the pixel and five lamp points. Light between things comes from a cube picture taken in the middle of the case
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { load, shapes, vdc } from "/common.js";
const q = new URLSearchParams(location.search),
  W = +q.get("w"),
  H = +q.get("h"),
  S = +q.get("s"),
  NL = 5,
  SM = 1024,
  T0 = performance.now(),
  C = THREE.ShaderChunk;
C.lights_pars_begin = C.lights_pars_begin.replace(
  /float getSpotAttenuation\([^)]*\)\s*\{[^}]*\}/,
  "float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) { return max( angleCosine, 0. ); }",
);
if (!C.lights_pars_begin.includes("max( angleCosine, 0. )")) throw new Error("spot patch");
const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: "high-performance" });
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.NoToneMapping;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.autoClear = true;
const gl = renderer.getContext();
gl.getExtension("EXT_color_buffer_float");
gl.getExtension("EXT_float_blend");
const J = await load(THREE, GLTFLoader),
  scene = new THREE.Scene();
scene.background = new THREE.Color(...J.info.env);
for (const m of J.materials) {
  if (m.name === "glass") {
    m.transmission = 0;
    m.transparent = true;
    m.opacity = 0.06;
    m.color.set(0, 0, 0);
    m.roughness = 0.03;
    m.depthWrite = false;
    m.side = THREE.DoubleSide;
    m.blending = THREE.CustomBlending;
    m.blendSrc = THREE.OneFactor;
    m.blendDst = THREE.OneMinusSrcAlphaFactor;
  } else if (m.transmission) {
    m.thickness = { coolant_big: 0.42, water: 0.5 }[m.name] ?? 0.1;
    m.roughness = 0.02;
  }
}
const group = new Map();
for (const t of J.things) {
  const k = `${t.part}|${t.mat}`;
  if (!group.has(k)) group.set(k, []);
  group.get(k).push(t.M);
}
for (const [k, L] of group) {
  const [p, m] = k.split("|"),
    o = new THREE.InstancedMesh(J.geo[p], J.materials[m], L.length);
  L.forEach((M, i) => o.setMatrixAt(i, M));
  o.computeBoundingSphere();
  const M = J.materials[m];
  o.castShadow =
    !M.transmission &&
    M.name !== "glass" &&
    !(M.emissive.r + M.emissive.g + M.emissive.b > 0 && !M.emissiveMap);
  o.receiveShadow = true;
  scene.add(o);
}
const rot = J.turning.map((t) => {
  const o = new THREE.Mesh(J.geo[t.part], J.materials[t.mat]);
  o.matrixAutoUpdate = false;
  o.castShadow = o.receiveShadow = true;
  scene.add(o);
  return o;
});
const mov = J.moving.map((t) => {
  const o = new THREE.Mesh(J.geo[t.part], J.materials[t.mat]);
  o.matrixAutoUpdate = false;
  o.castShadow = o.receiveShadow = true;
  scene.add(o);
  return o;
});
// shapes that change are uploaded once a picture; their way through the open shutter is a morph
const live = new Map();
async function reshape(f) {
  for (const a of await shapes(J.info, f)) {
    let o = live.get(a.name);
    if (!o) {
      o = new THREE.Mesh(new THREE.BufferGeometry(), J.materials[a.mat]);
      o.castShadow = !J.materials[a.mat].transmission;
      o.receiveShadow = true;
      o.frustumCulled = false;
      scene.add(o);
      live.set(a.name, o);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(a.P, 3));
    g.setAttribute("normal", new THREE.BufferAttribute(a.N, 3));
    if (a.uv) g.setAttribute("uv", new THREE.BufferAttribute(a.uv, 2));
    g.setIndex(new THREE.BufferAttribute(a.I, 1));
    g.morphAttributes.position = [new THREE.BufferAttribute(a.step, 3)];
    g.morphTargetsRelative = true;
    o.geometry.dispose();
    o.geometry = g;
    o.updateMorphTargets();
  }
}
const place = (f, u) => {
  J.turning.forEach((t, i) => rot[i].matrix.copy(J.turned(t, f + u)));
  mov.forEach((o, i) => o.matrix.copy(J.moved(i, f, u)));
  for (const o of live.values()) o.morphTargetInfluences[0] = u * 2;
};
await reshape(0);
const spots = [...Array(NL)].map(() => {
  const l = new THREE.SpotLight(0xffffff, 1, 0, (68 * Math.PI) / 180, 0, 2);
  l.castShadow = true;
  l.shadow.mapSize.set(SM, SM);
  l.shadow.camera.near = 0.02;
  l.shadow.camera.far = 14;
  l.shadow.bias = -0.0004;
  l.shadow.normalBias = 0.006;
  scene.add(l, l.target);
  return l;
});
// lamp points: a lamp gets as many as its light deserves, at least a few; together they add up to its full light
const plan = (S, c) => {
  const n = S * NL,
    w = J.lights.map((l) =>
      Math.sqrt((l.flux[0] + l.flux[1] + l.flux[2]) / (0.6 + l.at.distanceToSquared(c))),
    ),
    sum = w.reduce((a, b) => a + b),
    k = w.map((x) => Math.max(Math.min(3, Math.floor(n / w.length)), Math.floor((x / sum) * n * 0.8)));
  let r = n - k.reduce((a, b) => a + b);
  const by = w.map((x, i) => [x, i]).sort((a, b) => b[0] - a[0]);
  for (let i = 0; r > 0; i = (i + 1) % by.length, r--) k[by[i][1]]++;
  while (r < 0) {
    const i = k.indexOf(Math.max(...k));
    k[i]--;
    r++;
  }
  const all = [];
  k.forEach((m, i) => {
    for (let j = 0; j < m; j++) all.push({ i, j, m, at: (j + 0.5) / m });
  });
  all.sort((a, b) => a.at - b.at || a.i - b.i);
  return all;
};
const lamps = (all, S, s) => {
  for (let k = 0; k < NL; k++) {
    const a = all[s + k * S] ?? all[(s + k * S) % all.length],
      l = J.lights[a.i],
      o = spots[k],
      g = S / a.m / Math.PI;
    o.position
      .copy(l.at)
      .addScaledVector(l.x, ((a.j + 0.5) / a.m - 0.5) * l.w)
      .addScaledVector(l.y, (vdc(a.j + 1, 2) - 0.5) * l.h);
    o.target.position.copy(o.position).add(l.n);
    o.color.setRGB(l.flux[0] * g, l.flux[1] * g, l.flux[2] * g);
    o.shadow.camera.up.set(0, Math.abs(l.n.y) > 0.9 ? 0 : 1, Math.abs(l.n.y) > 0.9 ? 1 : 0);
  }
};
const t1 = performance.now(),
  PR = 8,
  probes = [],
  cube = new THREE.WebGLCubeRenderTarget(512, { type: THREE.HalfFloatType }),
  cc = new THREE.CubeCamera(0.05, 40, cube),
  pm = new THREE.PMREMGenerator(renderer);
cc.position.set(...(J.info.probe ?? [0.45, 2.75, 1.45]));
scene.add(cc);
place(0, 0);
const pa = plan(PR, J.info.probe ? cc.position : new THREE.Vector3(0.4, 2.5, 0.6));
scene.updateMatrixWorld(true);
for (let b = 0; b < 2; b++) {
  const next = [];
  for (let s = 0; s < PR; s++) {
    lamps(pa, PR, s);
    if (b) scene.environment = probes[s];
    cc.update(renderer, scene);
    next.push(pm.fromCubemap(cube.texture).texture);
  }
  probes.splice(0, PR, ...next);
}
scene.environmentIntensity = +(q.get("env") ?? 0.6);
const probeTime = (performance.now() - t1) / 1000;
const target = (type, extra = {}) =>
    new THREE.WebGLRenderTarget(W, H, {
      type,
      format: THREE.RGBAFormat,
      depthBuffer: false,
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      ...extra,
    }),
  pass = target(THREE.HalfFloatType, { depthBuffer: true }),
  sum = target(THREE.FloatType),
  out = target(THREE.UnsignedByteType);
const AGX = await (await fetch("/agx.glsl")).text(),
  FS =
    "in vec3 position; in vec2 uv; out vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0., 1.); }",
  full = (f, u, x = {}) =>
    new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3,
      vertexShader: FS,
      fragmentShader: `precision highp float; in vec2 v; out vec4 c; ${f}`,
      uniforms: u,
      depthTest: false,
      depthWrite: false,
      ...x,
    });
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)),
  qs = new THREE.Scene(),
  qc = new THREE.Camera();
quad.frustumCulled = false;
qs.add(quad);
const draw = (m, to) => {
  quad.material = m;
  renderer.autoClear = false;
  renderer.setRenderTarget(to);
  renderer.render(qs, qc);
  renderer.autoClear = true;
};
const ADD = full(
  "uniform sampler2D t; uniform float k; void main() { c = vec4(min(texture(t, v).rgb, vec3(60)) * k, k); }",
  { t: { value: pass.texture }, k: { value: 1 / S } },
  { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true },
);
const LAST = full(
  `uniform sampler2D t; ${AGX} void main() { vec3 o = agx(texture(t, v).rgb, 1.12); c = vec4(mix(o * 12.92, 1.055 * pow(max(o, vec3(1e-6)), vec3(1. / 2.4)) - .055, step(.0031308, o)), 1.); }`,
  { t: { value: sum.texture } },
);
const cam = new THREE.PerspectiveCamera();
cam.matrixAutoUpdate = false;
const n = 0.05,
  far = 60;
function shoot(f, u, r, th, jx, jy) {
  const c = J.camera(f, u),
    lx = r * c.lens * Math.cos(th),
    ly = r * c.lens * Math.sin(th),
    k = Math.tan((c.fov * Math.PI) / 360) * n,
    a = (k * W) / H,
    sx = (-lx * n) / c.focus + (jx * 2 * a) / W,
    sy = (-ly * n) / c.focus + (jy * 2 * k) / H;
  cam.matrix.makeBasis(c.x, c.y, c.z).setPosition(c.e.addScaledVector(c.x, lx).addScaledVector(c.y, ly));
  cam.projectionMatrix.makePerspective(-a + sx, a + sx, k + sy, -k + sy, n, far);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  cam.near = n;
  cam.far = far;
  cam.updateMatrixWorld(true);
  return c;
}
function picture(f) {
  const c = J.camera(f, 0),
    all = plan(S, c.e.clone().addScaledVector(c.z, -c.focus));
  renderer.setRenderTarget(sum);
  renderer.setClearColor(0, 0);
  renderer.clear();
  for (let s = 0; s < S; s++) {
    const u = vdc(s, 2) + 0.5 / S;
    place(f, u * 0.5);
    lamps(all, S, s);
    scene.environment = probes[s % PR];
    shoot(f, u * 0.5, Math.sqrt((s + 0.5) / S), s * 2.39996323, vdc(s + 1, 3) - 0.5, vdc(s + 1, 5) - 0.5);
    renderer.setRenderTarget(pass);
    renderer.render(scene, cam);
    draw(ADD, sum);
  }
  draw(LAST, out);
}
window.run = async (list) => {
  const t = performance.now(),
    T = [],
    w = [];
  for (const f of list) {
    const t2 = performance.now();
    await reshape(f);
    picture(f);
    const b = new Uint8Array(W * H * 4),
      p = renderer.readRenderTargetPixelsAsync(out, 0, 0, W, H, b).then(() => {
        T.push([f, (performance.now() - t2) / 1000]);
        return fetch(`/frame/${f}`, { method: "POST", body: b });
      });
    w.push(p);
    if (w.length > 1) await w.shift();
  }
  await Promise.all(w);
  return Object.assign(T, {});
};
picture(0);
{
  const b = new Uint8Array(4);
  renderer.readRenderTargetPixels(out, 0, 0, 1, 1, b);
}
window.ready = {
  load: J.seconds,
  build: probeTime,
  total: (performance.now() - T0) / 1000,
  frames: J.info.frames,
  gl: gl.getError(),
  tris: renderer.info.render.triangles,
};
