"""Phase 0c guard: record size+mtime+sha256 of the live files (read-only). Usage: phase0c_guard.py LABEL"""
import hashlib, json, os, sys, time
FILES = ["data/memory/nascence.db", "data/memory/nascence.db-wal", "data/memory/nascence.db-shm", "data/moments.jsonl"]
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
with open("docs/lab/J-4905_data/guard_%s.json" % sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
print({k: (v["size"], v["sha256"][:12]) if isinstance(v, dict) else v for k, v in out.items()})
