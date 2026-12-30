// loads the neutral scene folder for both three.js renderers
export async function load(THREE, GLTFLoader) {
  const get = async (n) => (await fetch(`/job/${n}`)).arrayBuffer(),
    floats = async (n) => new Float32Array(await get(n)),
    t0 = performance.now();
  const [info, inst, spin, light, cam, mat, order] = await Promise.all([
    fetch("/job/scene.json").then((r) => r.json()),
    ...["inst.bin", "spin.bin", "light.bin", "cam.bin", "mat.bin", "order.bin"].map(floats),
  ]);
  const [gltf, ...maps] = await Promise.all([
    new GLTFLoader().loadAsync("/job/parts.glb"),
    ...info.textures.map(async (n) => {
      const t = new THREE.Texture(
        await createImageBitmap(await (await fetch(`/job/${n}.png`)).blob(), {
          colorSpaceConversion: "none",
          premultiplyAlpha: "none",
        }),
      );
      t.flipY = false;
      t.anisotropy = 16;
      if (/^knit/.test(n)) t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter;
      t.colorSpace = /_mr|_n$/.test(n) ? THREE.NoColorSpace : THREE.SRGBColorSpace;
      t.needsUpdate = true;
      return t;
    }),
  ]);
  const geo = {};
  info.parts.forEach((p, i) => {
    geo[p] = gltf.scene.children[order[i]].geometry;
  });
  const V = (a, o) => new THREE.Vector3(a[o], a[o + 1], a[o + 2]);
  const m44 = (a, o) =>
    new THREE.Matrix4().set(
      a[o],
      a[o + 3],
      a[o + 6],
      a[o + 9],
      a[o + 1],
      a[o + 4],
      a[o + 7],
      a[o + 10],
      a[o + 2],
      a[o + 5],
      a[o + 8],
      a[o + 11],
      0,
      0,
      0,
      1,
    );
  const materials = info.materials.map((name, i) => {
    const r = mat.subarray(i * 17, i * 17 + 17),
      m = new THREE.MeshPhysicalMaterial({
        name,
        color: new THREE.Color(r[0], r[1], r[2]),
        roughness: r[3],
        metalness: r[4],
        emissive: new THREE.Color(r[5], r[6], r[7]),
        clearcoat: r[12],
        clearcoatRoughness: 0.1,
        ior: 1.5,
      });
    if (r[13] >= 0) m.map = maps[r[13]];
    if (r[14] >= 0) m.roughnessMap = m.metalnessMap = maps[r[14]];
    if (r[15] >= 0) m.normalMap = maps[r[15]];
    if (r[16] >= 0) m.emissiveMap = maps[r[16]];
    if (r[8] > 1) {
      m.transmission = 1;
      m.ior = r[8];
      m.roughness = 0;
      m.thickness = 1;
      m.attenuationDistance = 1;
      m.attenuationColor = new THREE.Color(Math.exp(-r[9]), Math.exp(-r[10]), Math.exp(-r[11]));
      m.userData.sigma = [r[9], r[10], r[11]];
    }
    return m;
  });
  const nm = info.moving ?? 0,
    mv = nm ? await floats("move.bin") : null,
    moving = [...Array(nm).keys()].map((i) => ({ part: info.parts[mv[i * 26]], mat: mv[i * 26 + 1] }));
  /** where moving part i is at frame f + u; the shutter is open for half a picture */
  const moved = (i, f, u) => {
    const o = (f * nm + i) * 26 + 2,
      k = u * 2,
      a = new Float32Array(12);
    for (let j = 0; j < 12; j++) a[j] = mv[o + j] * (1 - k) + mv[o + 12 + j] * k;
    return m44(a, 0);
  };
  const things = [],
    turning = [],
    lights = [],
    cams = [];
  for (let i = 0; i < inst.length; i += 14)
    things.push({ part: info.parts[inst[i]], mat: inst[i + 1], M: m44(inst, i + 2) });
  for (let i = 0; i < spin.length; i += 16)
    turning.push({
      part: info.parts[spin[i]],
      mat: spin[i + 1],
      M: m44(spin, i + 2),
      speed: spin[i + 14],
      phase: spin[i + 15],
    });
  for (let i = 0; i < light.length; i += 11) {
    const at = V(light, i),
      to = V(light, i + 3),
      n = to.clone().sub(at).normalize(),
      pole = Math.abs(n.y) > 0.9 ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(0, 1, 0),
      x = pole.cross(n).normalize(),
      y = n.clone().cross(x);
    lights.push({
      at,
      n,
      x,
      y,
      w: light[i + 6],
      h: light[i + 7],
      flux: [light[i + 8], light[i + 9], light[i + 10]],
    });
  }
  /** camera at frame f + u: eye, right, up, back, fov (degrees), lens radius, focus */
  const camera = (f, u) => {
    const a = cam.subarray(f * 10, f * 10 + 20),
      q = [...Array(10).keys()].map((i) => a[i] * (1 - u) + a[i + 10] * u),
      e = V(q, 0),
      z = e.clone().sub(V(q, 3)).normalize(),
      x0 = new THREE.Vector3(0, 1, 0).cross(z).normalize(),
      y0 = z.clone().cross(x0),
      r = (q[6] * Math.PI) / 180;
    return {
      e,
      x: x0.clone().multiplyScalar(Math.cos(r)).addScaledVector(y0, Math.sin(r)),
      y: y0.clone().multiplyScalar(Math.cos(r)).addScaledVector(x0, -Math.sin(r)),
      z,
      fov: q[7],
      lens: q[8],
      focus: q[9],
    };
  };
  const turned = (t, f) => t.M.clone().multiply(new THREE.Matrix4().makeRotationZ(t.phase + t.speed * f));
  return {
    info,
    geo,
    materials,
    things,
    turning,
    lights,
    camera,
    turned,
    moving,
    moved,
    seconds: (performance.now() - t0) / 1000,
  };
}
/** A strand is a guide lock with an offset that turns along it. Both ends of the shutter, as thin three sided tubes. */
function tubes(tape, G, K, strands, radius) {
  const n = strands.length / 5,
    P = new Float32Array(n * K * 9),
    Q = new Float32Array(n * K * 9),
    N = new Float32Array(n * K * 9),
    I = new Uint32Array(n * (K - 1) * 18),
    c = new Float32Array(K * 3);
  for (let s = 0, w = 0, t = 0; s < n; s++) {
    const g = strands[s * 5],
      r = strands[s * 5 + 1],
      a0 = strands[s * 5 + 2],
      tw = strands[s * 5 + 3],
      len = strands[s * 5 + 4],
      base = s * K * 3;
    for (let pose = 0; pose < 2; pose++) {
      const out = pose ? Q : P;
      for (let k = 0; k < K; k++) {
        const kk = k * len,
          i = Math.min(Math.floor(kk), K - 2),
          m = kk - i,
          o = (g * K + i) * 20 + pose * 10,
          v = k / (K - 1),
          ca = Math.cos(a0 + tw * v) * r,
          sa = Math.sin(a0 + tw * v) * r;
        for (let d = 0; d < 3; d++) {
          const A = tape[o + d] + tape[o + 4 + d] * ca + tape[o + 7 + d] * sa,
            B = tape[o + 20 + d] + tape[o + 24 + d] * ca + tape[o + 27 + d] * sa;
          c[k * 3 + d] = A + (B - A) * m;
        }
      }
      for (let k = 0; k < K; k++) {
        const a = Math.max(k - 1, 0) * 3,
          b = Math.min(k + 1, K - 1) * 3;
        let tx = c[b] - c[a],
          ty = c[b + 1] - c[a + 1],
          tz = c[b + 2] - c[a + 2];
        const l = Math.hypot(tx, ty, tz) || 1;
        tx /= l;
        ty /= l;
        tz /= l;
        let ux = Math.abs(ty) > 0.9 ? 0 : -tz,
          uy = Math.abs(ty) > 0.9 ? tz : 0,
          uz = Math.abs(ty) > 0.9 ? -ty : tx;
        const ul = Math.hypot(ux, uy, uz) || 1;
        ux /= ul;
        uy /= ul;
        uz /= ul;
        const wx = ty * uz - tz * uy,
          wy = tz * ux - tx * uz,
          wz = tx * uy - ty * ux,
          rad = radius * (k === K - 1 ? 0.35 : 1);
        for (let q = 0; q < 3; q++) {
          const co = [1, -0.5, -0.5][q],
            si = [0, 0.8660254, -0.8660254][q],
            j = (base + k * 3 + q) * 3,
            nx = ux * co + wx * si,
            ny = uy * co + wy * si,
            nz = uz * co + wz * si;
          out[j] = c[k * 3] + nx * rad;
          out[j + 1] = c[k * 3 + 1] + ny * rad;
          out[j + 2] = c[k * 3 + 2] + nz * rad;
          if (!pose) {
            N[j] = nx;
            N[j + 1] = ny;
            N[j + 2] = nz;
          }
        }
      }
    }
    for (let k = 0; k < K - 1; k++)
      for (let q = 0; q < 3; q++) {
        const a = base + k * 3 + q,
          b = base + k * 3 + ((q + 1) % 3);
        I[t++] = a;
        I[t++] = b;
        I[t++] = b + 3;
        I[t++] = a;
        I[t++] = b + 3;
        I[t++] = a + 3;
      }
  }
  for (let i = 0; i < Q.length; i++) Q[i] -= P[i];
  return { P, N, step: Q, I };
}
/** Everything that has a new shape in picture f: { name, mat, P, N, step, I, uv } */
export async function shapes(info, f) {
  const get = async (n) => (await fetch(`/job/anim/${n}.bin`)).arrayBuffer(),
    id = String(f).padStart(4, "0");
  return Promise.all(
    (info.anim ?? []).map(async (a) => {
      const b = await get(`${a.name}_${id}`),
        [n, m] = new Uint32Array(b, 0, 2),
        mat = info.materials.indexOf(a.material);
      if (a.kind === "hair") {
        shapes.strands ??= {};
        const s = (shapes.strands[a.name] ??= new Float32Array(await get(`${a.name}_strands`)));
        return { name: a.name, mat, fixed: true, ...tubes(new Float32Array(b, 8), n, m, s, a.radius) };
      }
      const F = (o, k) => new Float32Array(b, 8 + o * 4, k);
      return {
        name: a.name,
        mat,
        fixed: !!a.fixed,
        P: F(0, n * 3),
        N: F(n * 3, n * 3),
        step: F(n * 6, n * 3),
        I: new Uint32Array(b, 8 + n * 36, m),
        // the files count v from the bottom, and the pictures are loaded with v from the top, as glTF wants it
        uv: a.uv ? new Float32Array(await get(`${a.name}_uv`)).map((v, i) => (i % 2 ? 1 - v : v)) : new Float32Array(n * 2),
      };
    }),
  );
}
export const vdc = (i, base) => {
  let r = 0,
    f = 1;
  while (i > 0) {
    f /= base;
    r += f * (i % base);
    i = Math.floor(i / base);
  }
  return r;
};
