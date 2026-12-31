"""Phase 0c measurement 3 (J-4905): vector recall latency, array file vs inline SQLite blobs, against the 250 ms budget.
Read-only on COPIES. No core import.  prep | worker | run.
 prep   : writes hot-sample array + id lists next to the cold array (from phase0c_m2 output).
 worker : one process; MODE DATASET WORKLOAD PHASE (see below), prints one JSON line.
 run    : drives workers, writes docs/lab/J-4905_data/m3_latency.json
MODE: inline (sqlite blobs) | mmap (np.memmap array file) | fromfile (np.fromfile each query)
DATASET: cold (all cold=1 rows, 89k) | hot (10,000 random cold=0 rows)
WORKLOAD: scan (dot product against every vector, top 10) | cand (200 candidate rows fetched by id/row, top 10)
PHASE: warm (one process, many queries, 3 untimed) | cold (fresh process, the first query only, timed inside the process)"""
import json, os, sqlite3, subprocess, sys, time
T0 = time.perf_counter()
import numpy as np
T_IMPORT = time.perf_counter() - T0
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join("docs", "lab", "J-4905_data")
DB = os.path.join(D, "work", "nascence.db")
COLD = os.path.join(D, "cold_out", "arr_text_meaning__emb384_v1.f32")
HOT = os.path.join(D, "hot_sample.f32")
META = os.path.join(D, "m3_meta.json")
DIM, K = 384, 10

def prep():
    c = sqlite3.connect(DB)
    cold_ids = [r[0] for r in c.execute("select fragment_id from memory_fragments where cold=1 order by timestamp, fragment_id")]
    rng = np.random.default_rng(20261130)
    hot = [r for r in c.execute("select fragment_id, rowid, embedding from memory_fragments where cold=0")]
    pick = sorted(rng.choice(len(hot), 10000, replace=False))
    hot = [hot[i] for i in pick]
    arr = np.stack([np.frombuffer(h[2], dtype=np.float32) for h in hot])
    arr.tofile(HOT)
    norms = np.linalg.norm(np.fromfile(COLD, dtype=np.float32).reshape(-1, DIM)[:5000], axis=1)
    json.dump({"cold_ids": cold_ids, "hot_ids": [h[0] for h in hot], "hot_rowids": [h[1] for h in hot],
               "norm_mean": float(norms.mean()), "norm_min": float(norms.min()), "norm_max": float(norms.max())}, open(META, "w"))
    print("prep ok", len(cold_ids), len(hot), "norm mean/min/max", norms.mean(), norms.min(), norms.max())

def topk(vecs, q):
    s = vecs @ q
    i = np.argpartition(-s, K)[:K]
    return i[np.argsort(-s[i])]

class Src:
    def __init__(self, mode, ds, work):
        self.mode, self.ds, self.work = mode, ds, work
        self.meta = json.load(open(META))
        self.ids = self.meta["cold_ids"] if ds == "cold" else self.meta["hot_ids"]
        self.n = len(self.ids)
        self.path = COLD if ds == "cold" else HOT
        if mode == "inline":
            self.c = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
            if ds == "hot":
                self.c.execute("create temp table hs(rid integer primary key)")
                self.c.executemany("insert into hs values (?)", [(r,) for r in self.meta["hot_rowids"]])
        elif mode == "mmap":
            self.mm = np.memmap(self.path, dtype=np.float32, mode="r", shape=(self.n, DIM))
    def scan_matrix(self):
        if self.mode == "inline":
            sql = ("select embedding from memory_fragments where cold=1" if self.ds == "cold" else
                   "select embedding from memory_fragments m join hs on m.rowid=hs.rid")
            return np.frombuffer(b"".join(r[0] for r in self.c.execute(sql)), dtype=np.float32).reshape(-1, DIM)
        if self.mode == "mmap": return self.mm
        return np.fromfile(self.path, dtype=np.float32).reshape(-1, DIM)
    def cand_matrix(self, rows):
        if self.mode == "inline":
            return np.stack([np.frombuffer(self.c.execute("select embedding from memory_fragments where fragment_id=?", (self.ids[r],)).fetchone()[0], dtype=np.float32) for r in rows])
        if self.mode == "mmap": return np.asarray(self.mm[rows])
        out = np.empty((len(rows), DIM), dtype=np.float32)
        with open(self.path, "rb") as f:
            for j, r in enumerate(rows):
                f.seek(int(r) * DIM * 4); out[j] = np.frombuffer(f.read(DIM * 4), dtype=np.float32)
        return out

def one(src, workload, rng):
    q = rng.standard_normal(DIM).astype(np.float32); q /= np.linalg.norm(q)
    if workload == "scan":
        topk(src.scan_matrix(), q)
    else:
        rows = np.sort(rng.choice(src.n, 200, replace=False)); topk(src.cand_matrix(rows), q)

def worker(mode, ds, workload, phase, nq=0):
    t = time.perf_counter()
    src = Src(mode, ds, workload)
    rng = np.random.default_rng(7)
    if phase == "cold":
        one(src, workload, rng)
        print(json.dumps({"inproc_ms": (time.perf_counter() - t) * 1000, "import_numpy_ms": T_IMPORT * 1000}))
        return
    for _ in range(3): one(src, workload, rng)
    ms = []
    for _ in range(nq):
        t = time.perf_counter(); one(src, workload, rng); ms.append((time.perf_counter() - t) * 1000)
    print(json.dumps({"ms": ms}))

def pct(v):
    v = sorted(v); n = len(v)
    f = lambda p: round(v[min(n - 1, int(p * n))], 2)
    return {"n": n, "p50": f(.50), "p95": f(.95), "p99": f(.99), "max": round(v[-1], 2)}

def run():
    py = sys.executable
    res = {"python": sys.version.split()[0], "numpy": np.__version__}
    # interpreter start, counted separately
    st = []
    for _ in range(15):
        t = time.perf_counter(); subprocess.run([py, "-c", "pass"], check=True); st.append((time.perf_counter() - t) * 1000)
    st2 = []
    for _ in range(15):
        t = time.perf_counter(); subprocess.run([py, "-c", "import numpy, sqlite3, json"], check=True); st2.append((time.perf_counter() - t) * 1000)
    res["interpreter_start_ms"] = pct(st); res["interpreter_plus_imports_ms"] = pct(st2)
    res["results"] = {}
    for ds in ("cold", "hot"):
        for wl in ("scan", "cand"):
            for mode in ("inline", "mmap", "fromfile"):
                key = "%s|%s|%s" % (ds, wl, mode)
                nq = 40 if (mode == "inline" and wl == "scan" and ds == "cold") else 150
                w = json.loads(subprocess.run([py, __file__, "worker", mode, ds, wl, "warm", str(nq)], capture_output=True, text=True, check=True).stdout)
                ent = {"warm_ms": pct(w["ms"])}
                cold = []
                for _ in range(12):
                    t = time.perf_counter()
                    o = json.loads(subprocess.run([py, __file__, "worker", mode, ds, wl, "cold"], capture_output=True, text=True, check=True).stdout)
                    wall = (time.perf_counter() - t) * 1000
                    cold.append(o["inproc_ms"])
                ent["coldproc_inproc_ms"] = pct(cold)   # after imports; load + first query
                ent["coldproc_total_est_p50_ms"] = round(ent["coldproc_inproc_ms"]["p50"] + res["interpreter_plus_imports_ms"]["p50"], 1)
                res["results"][key] = ent
                print(key, ent["warm_ms"]["p50"], ent["warm_ms"]["p99"], ent["coldproc_inproc_ms"]["p50"], flush=True)
    json.dump(res, open(os.path.join(D, "m3_latency.json"), "w"), indent=1)

if __name__ == "__main__":
    a = sys.argv[1]
    if a == "prep": prep()
    elif a == "worker": worker(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]) if len(sys.argv) > 6 else 0)
    else: run()
