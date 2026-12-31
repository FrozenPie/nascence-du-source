import os, sys, json, subprocess, time, re
HERE = os.path.dirname(os.path.abspath(__file__))
WT, LIST, OUT, BUDGET = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
REAL = len(sys.argv) > 5 and sys.argv[5] == "real"
tests = [l.strip() for l in open(LIST) if l.strip()]
done = set()
if os.path.exists(OUT):
    done = {json.loads(l)["test"] for l in open(OUT, encoding="utf-8") if l.strip()}
T0 = time.time()
with open(OUT, "a", encoding="utf-8") as f:
    for name in tests:
        if name in done: continue
        if time.time() - T0 > BUDGET:
            print("BUDGET reached"); break
        tag = name.replace("/", "__")
        log = os.path.join(HERE, "logs", tag + ".hook"); err = os.path.join(HERE, "logs", tag + ".err"); out = os.path.join(HERE, "logs", tag + ".out")
        for p in (log, err, out):
            if os.path.exists(p): os.remove(p)
        env = dict(os.environ)
        env["PYTHONPATH"] = os.path.join(HERE, "hook"); env["J6587_LOG"] = log
        env["LAB_SESSION"] = "J-6587"; env["CUDA_VISIBLE_DEVICES"] = ""; env["PYTHONIOENCODING"] = "utf-8"
        env.pop("NASCENCE_TEST_FENCE", None)
        env.pop("NASCENCE_ROOT", None)
        if not REAL:
            env["J6587_SEED"] = os.path.join(HERE, "J-6587_seed.db"); env["J6587_LABROOT"] = "" if (len(sys.argv) > 5 and sys.argv[5] == "seedonly") else os.path.join(WT, "data", "_lab")
        src = open(os.path.join(WT, name), encoding="utf-8", errors="replace").read()
        pyt = name.startswith("tests/") and ("def test_" in src) and ("__main__" not in src)
        cmd = [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", name] if pyt else [sys.executable, name]
        t0 = time.time()
        with open(out, "wb") as fo, open(err, "wb") as fe:
            p = subprocess.Popen(cmd, cwd=WT, env=env, stdout=fo, stderr=fe, stdin=subprocess.DEVNULL)
            try: rc = p.wait(timeout=120)
            except subprocess.TimeoutExpired:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                rc = "TIMEOUT"
        e = open(err, encoding="utf-8", errors="replace").read()
        fence = sorted(set(l.strip() for l in e.splitlines() if l.startswith("[test_fence]")))
        ev = sorted(set(open(log, encoding="utf-8", errors="replace").read().splitlines())) if os.path.exists(log) else []
        tail = [l for l in e.splitlines() if l.strip()][-1:] 
        f.write(json.dumps({"test": name, "rc": rc, "secs": round(time.time() - t0, 1), "pytest": pyt,
                            "fence": fence, "hook": ev, "err_tail": tail}) + "\n"); f.flush()
print("done")
