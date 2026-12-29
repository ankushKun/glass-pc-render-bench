"""bench.py PLAN.json   runs jobs one after another, each measured from launch to exit; results.jsonl keeps what is done"""

import json, os, re, subprocess, sys, time, threading, hashlib
from pathlib import Path

W = Path(__file__).resolve().parent.parent
R = W / "out/runs"
R.mkdir(exist_ok=True, parents=True)
LOG = W / "out/results.jsonl"
done = {json.loads(l)["name"] for l in LOG.read_text().splitlines()} if LOG.exists() else set()
OIDN = os.environ.get("OIDN_LIB") or os.path.expanduser("~/.local/opt/oidn/lib/libOpenImageDenoise.dylib")
BLENDER = os.environ.get("BLENDER") or "/Applications/Blender.app/Contents/MacOS/Blender"


def gpu():
    t = subprocess.run(
        ["ioreg", "-r", "-d", "1", "-w", "0", "-c", "IOAccelerator"], capture_output=True, text=True
    ).stdout
    g = lambda k: int((re.search(rf'"{k}"=(\d+)', t) or [0, 0])[1])
    return g("Device Utilization %"), g("In use system memory") / 1e9


def tree(root):
    P = {}
    [
        P.setdefault(int(a), (int(b), int(c)))
        for a, b, c in (
            l.split()
            for l in subprocess.run(
                ["ps", "-axo", "pid=,ppid=,rss="], capture_output=True, text=True
            ).stdout.splitlines()
        )
    ]
    S = {root}
    n = 0
    while len(S) != n:
        n = len(S)
        S |= {p for p, (q, _) in P.items() if q in S}
    return sum(P[p][1] for p in S if p in P) / 1e6


def command(j, out):
    e, s, a, x = j["engine"], j["size"], j["at"], j.get("opt", [])
    env, job = dict(os.environ), str(W / j.get("job", "job"))
    if e == "blender":
        return (
            [
                BLENDER,
                "-b",
                "--factory-startup",
                "-P",
                str(W / "render/blend.py"),
                "--",
                job,
                str(out),
                f"size={s}",
                f"spp={j['spp']}",
                f"{'range' if '-' in a else 'at'}={a}",
                *x,
            ],
            env,
            W,
        )
    if e in ("fast", "path"):
        return (
            ["node", str(W / "render/three.mjs"), e, job, str(out), s, str(j["spp"]), a, *x],
            env,
            W,
        )
    env.update(
        BENCH_JOB=job,
        BENCH_AT="" if "-" in a else f",{a},",
        BLOODSHOT_DENOISE="oidn",
        BLOODSHOT_OIDN_LIB=OIDN,
        BLOODSHOT_GPU_INFO="1",
        BLOODSHOT_SPP=str(j["spp"]),
        **dict(q.split("=", 1) for q in x if "=" in q),
    )
    fr = range(*map(int, a.split("-"))) if "-" in a else map(int, a.split(","))
    return (
        [
            "./target/bench",
            "--stills",
            str(out),
            "--at",
            ",".join(f"f{f}" for f in fr),
            "--size",
            s,
            "--scale",
            "1",
            "--no-verify",
        ],
        env,
        W / "engines" / e,
    )


for j in json.loads(Path(sys.argv[1]).read_text()):
    if j["name"] in done:
        continue
    out = R / j["name"]
    out.mkdir(exist_ok=True)
    [f.unlink() for f in out.glob("*.png")]
    time.sleep(3)
    base = [gpu() for _ in range(3)]
    b_use, b_mem = sum(b[0] for b in base) / 3, min(b[1] for b in base)
    cmd, env, cwd = command(j, out)
    S = []
    stop = False
    t0 = time.time()
    lf = open(out / "log.txt", "w")
    p = subprocess.Popen(cmd, env=env, cwd=cwd, stdout=lf, stderr=subprocess.STDOUT)

    def watch():
        while not stop:
            S.append((*gpu(), tree(p.pid)))
            time.sleep(0.4)

    th = threading.Thread(target=watch)
    th.start()
    limit = threading.Timer(j.get("limit", 1500), p.kill)
    limit.start()
    _, st, ru = os.wait4(p.pid, 0)
    wall = time.time() - t0
    stop = True
    limit.cancel()
    th.join()
    p.returncode = os.waitstatus_to_exitcode(st)
    lf.close()
    t = (out / "log.txt").read_text()
    if j["engine"] in ("stable", "dev"):
        tr = [float(x) / 1000 for x in re.findall(r"trace_ms=([\d.]+)", t)]
        de = [float(x) / 1000 for x in re.findall(r"oidn_exec_ms=([\d.]+)", t)]
        fr = [round(a + b, 3) for a, b in zip(tr, de)]
    else:
        fr = [float(x) for x in re.findall(r"^FRAME \d+ ([\d.]+)", t, re.M)]
    r = dict(
        j,
        exit=p.returncode,
        wall=round(wall, 2),
        frames=fr,
        cpu=round(ru.ru_utime + ru.ru_stime, 1),
        gpu=round(sum(s[0] for s in S) / len(S), 1),
        gpu_mem=round(max(s[1] for s in S) - b_mem, 2),
        rss=round(max(s[2] for s in S), 2),
        idle_gpu=round(b_use, 1),
        pictures=len(list(out.glob("*.png"))),
        sha={f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:12] for f in sorted(out.glob("*.png"))[:3]},
    )
    open(LOG, "a").write(json.dumps(r) + "\n")
    print(
        j["name"],
        "exit",
        r["exit"],
        "wall",
        r["wall"],
        "s | pictures",
        fr[:4],
        "| gpu",
        r["gpu"],
        "% mem",
        r["gpu_mem"],
        "GB rss",
        r["rss"],
        "cpu",
        r["cpu"],
        "s idle",
        r["idle_gpu"],
        flush=True,
    )
print("DONE", flush=True)
