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
    seconds: (performance.now() - t0) / 1000,
  };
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
