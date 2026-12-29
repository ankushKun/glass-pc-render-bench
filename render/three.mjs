// node render/three.mjs fast|path JOB OUT 1920x1080 SAMPLES 0,30 | 0-96 [k=8: moments per picture (path)] [env=.6 (fast)]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { promisify } from "node:util";
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
const T0 = Date.now();
const here = path.dirname(new URL(import.meta.url).pathname),
  N = path.resolve(here, ".."),
  { chromium } = createRequire(N + "/x.js")("playwright-core"),
  [kind, job, out, size, spp, which, ...extra] = process.argv.slice(2),
  [W, H] = size.split("x").map(Number),
  deflate = promisify(zlib.deflate);
fs.mkdirSync(out, { recursive: true });
const u32 = (n) => {
    const b = Buffer.alloc(4);
    b.writeUInt32BE(n >>> 0);
    return b;
  },
  chunk = (t, d) => {
    const b = Buffer.concat([Buffer.from(t), d]);
    return Buffer.concat([u32(d.length), b, u32(zlib.crc32(b))]);
  },
  waits = [];
async function png(q, file) {
  const raw = Buffer.alloc((W * 3 + 1) * H);
  for (let y = 0; y < H; y++) {
    let o = y * (W * 3 + 1),
      i = (H - 1 - y) * W * 4,
      r = 0,
      g = 0,
      b = 0;
    raw[o++] = 1;
    for (let x = 0; x < W; x++, i += 4) {
      raw[o++] = q[i] - r;
      raw[o++] = q[i + 1] - g;
      raw[o++] = q[i + 2] - b;
      r = q[i];
      g = q[i + 1];
      b = q[i + 2];
    }
  }
  fs.writeFileSync(
    file,
    Buffer.concat([
      Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
      chunk("IHDR", Buffer.concat([u32(W), u32(H), Buffer.from([8, 2, 0, 0, 0])])),
      chunk("IDAT", await deflate(raw, { level: 1 })),
      chunk("IEND", Buffer.alloc(0)),
    ]),
  );
}
const TYPE = { ".js": "text/javascript", ".json": "application/json", ".png": "image/png" },
  page = `<!doctype html><script type="importmap">{"imports":{"three":"/npm/three/build/three.module.js","three/webgpu":"/npm/three/build/three.webgpu.js","three/tsl":"/npm/three/build/three.tsl.js","three/addons/":"/npm/three/examples/jsm/","three/examples/jsm/":"/npm/three/examples/jsm/","three-gpu-pathtracer/webgpu":"/npm/three-gpu-pathtracer/src/webgpu/index.js","three-mesh-bvh":"/npm/three-mesh-bvh/src/index.js","three-mesh-bvh/webgpu":"/npm/three-mesh-bvh/src/webgpu/index.js","three-mesh-bvh/":"/npm/three-mesh-bvh/"}}</script><script type="module" src="/${kind}.js"></script>`;
const server = http
  .createServer(async (q, s) => {
    const u = new URL(q.url, "http://x").pathname;
    if (q.method === "POST") {
      const c = [];
      for await (const d of q) c.push(d);
      s.end("ok");
      const b = Buffer.concat(c),
        f = u.split("/")[2];
      if (u.startsWith("/raw/")) fs.writeFileSync(`${out}/f${f}.raw`, b);
      else waits.push(png(b, `${out}/f${f}.png`));
      if (u.startsWith("/raw/")) waits.push(finish(f));
      return;
    }
    if (u === "/") {
      s.setHeader("Content-Type", "text/html");
      return s.end(page);
    }
    const f = u.startsWith("/npm/")
      ? path.join(N, "node_modules", u.slice(5))
      : u.startsWith("/job/")
        ? path.join(job, u.slice(5))
        : path.join(here, u);
    if (!fs.existsSync(f)) {
      console.log("404", u);
      s.statusCode = 404;
      return s.end();
    }
    s.setHeader("Content-Type", TYPE[path.extname(f)] ?? "application/octet-stream");
    fs.createReadStream(f).pipe(s);
  })
  .listen(0, "127.0.0.1");
await new Promise((r) => server.once("listening", r));
let post = null;
const done = new Map();
function finish(f) {
  if (!post) {
    post = spawn(
      "uv",
      [
        "run",
        "-q",
        "--no-project",
        "--with",
        "numpy,pillow",
        "python",
        here + "/post.py",
        out,
        String(W),
        String(H),
        extra.includes("raw=1") ? "raw" : "oidn",
      ],
      { stdio: ["pipe", "pipe", "inherit"] },
    );
    let b = "";
    post.stdout.on("data", (d) => {
      b += d;
      for (let i; (i = b.indexOf("\n")) >= 0; b = b.slice(i + 1)) {
        const l = b.slice(0, i);
        console.log(l);
        done.get(l.split(" ")[1])?.();
      }
    });
  }
  post.stdin.write(f + "\n");
  return new Promise((r) => done.set(String(f), r));
}
const browser = await chromium.launch({
    args: [
      "--enable-unsafe-webgpu",
      "--use-angle=metal",
      "--ignore-gpu-blocklist",
      "--disable-gpu-vsync",
      "--force-color-profile=srgb",
      "--disable-gpu-watchdog",
      "--js-flags=--max-old-space-size=8192",
    ],
  }),
  p = await browser.newPage();
p.setDefaultTimeout(0);
p.on("console", (m) => console.log("page:", m.text().slice(0, 600)));
p.on("pageerror", (e) => console.log("ERROR", String(e.stack ?? e).slice(0, 900)));
await p.goto(`http://127.0.0.1:${server.address().port}/?w=${W}&h=${H}&s=${spp}&${extra.join("&")}`);
await p.waitForFunction(() => window.ready, null, { timeout: 120000 }).catch(() => {});
const ready = await p.evaluate(() => window.ready);
if (!ready) {
  console.log("did not start");
  process.exit(1);
}
console.log("READY", JSON.stringify(ready), "since launch", (Date.now() - T0) / 1000);
const list = which.includes("-")
  ? ((a) => [...Array(a[1] - a[0]).keys()].map((i) => i + a[0]))(which.split("-").map(Number))
  : which.split(",").map(Number);
for (let i = 0; i < list.length; i += 8)
  for (const [f, s, n] of await p.evaluate((l) => window.run(l), list.slice(i, i + 8)))
    console.log("FRAME", f, s.toFixed(3), n ?? "");
await Promise.all(waits);
post?.stdin.end();
await browser.close();
server.close();
console.log("TIME total", (Date.now() - T0) / 1000);
process.exit(0);
