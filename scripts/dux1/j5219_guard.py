"""J-5219 guard: size, mtime_ns and sha256 of the live files and lab inputs that must not change (J-5209 pattern + the DB copy and the old frozen questions).
Usage: python j5211_guard.py LABEL DB_COPY_FILE"""
import hashlib, json, os, sys, time
FILES = ["data/memory/nascence.db", "data/memory/nascence.db-wal", "data/memory/nascence.db-shm", "data/moments.jsonl",
         "data/world_substrate.json", "data/dream_log.jsonl", "data/co_recall_ledger.jsonl",
         "docs/lab/J-5178_data/questions_frozen.json", "docs/lab/dux1_phase0/volumes/memory.dux1",
         "docs/lab/dux1_phase0/volumes/world.dux1", "docs/lab/dux1_phase0/volumes/projection.sqlite"]
ROOT = os.environ.get("DUX1_REPO") or "."   # live files are read from the main tree; the guard file lands in cwd


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 24)
            if not b:
                break
            h.update(b)
    return h.hexdigest()
out = {"label": sys.argv[1], "at": time.strftime("%Y-%m-%d %H:%M:%S")}
for p in FILES + [sys.argv[2]]:
    full = p if os.path.isabs(p) else os.path.join(ROOT, p)
    key = "db_copy" if p == sys.argv[2] else p
    if os.path.exists(full):
        s = os.stat(full); out[key] = {"size": s.st_size, "mtime_ns": s.st_mtime_ns, "sha256": sha(full)}
    else:
        out[key] = None
with open("docs/lab/J-5219_data/guard_%s.json" % sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
print({os.path.basename(k): (v["size"], v["sha256"][:12]) if isinstance(v, dict) else v for k, v in out.items()})
