"""J-5193 guard: same logic as j5183_guard, output to docs/lab/J-5193_data, plus data/world_substrate.json. Usage: j5193_guard.py LABEL"""
import hashlib, json, os, sys, time
FILES = ["docs/lab/dux1_phase0/volumes/memory.dux1", "docs/lab/dux1_phase0/volumes/world.dux1", "docs/lab/dux1_phase0/volumes/projection.sqlite", "data/memory/nascence.db", "data/memory/nascence.db-wal", "data/memory/nascence.db-shm", "data/moments.jsonl", "data/world_substrate.json"]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 24)
            if not b: break
            h.update(b)
    return h.hexdigest()
out = {"label": sys.argv[1], "at": time.strftime("%Y-%m-%d %H:%M:%S")}
for p in FILES:
    if os.path.exists(p):
        s = os.stat(p); out[p] = {"size": s.st_size, "mtime_ns": s.st_mtime_ns, "sha256": sha(p)}
    else:
        out[p] = None
with open("docs/lab/J-5193_data/guard_j5193_%s.json" % sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
print({k: (v["size"], v["sha256"][:12]) if isinstance(v, dict) else v for k, v in out.items()})
