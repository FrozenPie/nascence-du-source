"""J-5198 (D-1023 conditions): hot-file shrink and restore-from-cold-volume, on COPIES only.
Usage: python j5198_hot_shrink.py SRC_DIR WORK_DIR   (SRC_DIR holds nascence.db[-wal,-shm] copy; nothing under data/ is touched)
Steps: checkpoint+VACUUM baseline -> build cold volume (phase0c_m2 logic, unchanged script, run as a subprocess) ->
variant A delete cold rows / variant B blank cold payload -> VACUUM -> size -> restore from the volume alone -> table hash
compare with the baseline. Writes WORK_DIR/result.json. No core import."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from dux1 import journal as J

SRC, WORK = sys.argv[1], sys.argv[2]
os.makedirs(WORK, exist_ok=True)
R = {}
DIM = 384
SPACES = {"embedding": "arr_text_meaning__emb384_v1.f32", "emotion_embedding": "arr_felt_state__emb384_v1.f32"}

def row_hash(row):
    h = hashlib.sha256()
    for k in sorted(row):
        v = row[k]
        b = bytes(v) if isinstance(v, (bytes, memoryview)) else repr(v).encode("utf-8")
        h.update(k.encode("utf-8") + b"=" + b + b";")
    return h.hexdigest()

def table_hash(path):
    c = sqlite3.connect(path); c.row_factory = sqlite3.Row
    h = hashlib.sha256(); n = 0
    for r in c.execute("select * from memory_fragments order by fragment_id"):
        h.update(row_hash(dict(r)).encode()); n += 1
    c.close()
    return n, h.hexdigest()

def vacuum(path):
    c = sqlite3.connect(path); t = time.perf_counter()
    c.execute("vacuum"); c.close()
    return round(time.perf_counter() - t, 1)

def timed(label, fn):
    t = time.perf_counter(); out = fn(); R[label + "_s"] = round(time.perf_counter() - t, 1); return out

# 0. baseline: checkpoint the WAL into a base copy, then VACUUM so freelist pages do not flatter the shrink
base = os.path.join(WORK, "base"); os.makedirs(base, exist_ok=True)
for fn in ("nascence.db", "nascence.db-wal", "nascence.db-shm"):
    p = os.path.join(SRC, fn)
    if os.path.exists(p): shutil.copy2(p, os.path.join(base, fn))
dbp = os.path.join(base, "nascence.db")
c = sqlite3.connect(dbp); c.execute("pragma wal_checkpoint(truncate)"); c.close()
R["raw_after_checkpoint_bytes"] = os.path.getsize(dbp)
R["baseline_vacuum_s"] = vacuum(dbp)
R["baseline_bytes"] = os.path.getsize(dbp)
c = sqlite3.connect(dbp)
R["cold_rows"] = c.execute("select count(*) from memory_fragments where cold=1").fetchone()[0]
R["all_rows"] = c.execute("select count(*) from memory_fragments").fetchone()[0]
R["integrity_baseline"] = c.execute("pragma quick_check").fetchone()[0]
R["tables_bytes"] = None
try:
    R["tables_bytes"] = c.execute("select name,sum(pgsize) from dbstat group by 1 order by 2 desc limit 8").fetchall()
except Exception as e:
    R["dbstat"] = "unavailable: %r" % (e,)
c.close()
R["baseline_hash"] = timed("hash_baseline", lambda: table_hash(dbp))

# 1. cold volume from the baseline (unchanged phase0c_m2 script; cwd in the work dir so its result file lands here)
vol = os.path.join(WORK, "volume"); cwd = os.path.join(WORK, "cwd")
os.makedirs(os.path.join(cwd, "docs", "lab", "J-4905_data"), exist_ok=True)
t = time.perf_counter()
p = subprocess.run([sys.executable, os.path.join(HERE, "phase0c_m2_cold_volume.py"), base, vol], cwd=cwd, capture_output=True, text=True)
R["volume_build_s"] = round(time.perf_counter() - t, 1)
if p.returncode:
    R["volume_error"] = p.stderr[-800:]; json.dump(R, open(os.path.join(WORK, "result.json"), "w"), indent=1, default=str); sys.exit(1)
m2 = json.load(open(os.path.join(cwd, "docs", "lab", "J-4905_data", "m2_cold_volume.json")))
R["volume_total_bytes"] = m2["total_bytes_after"]; R["volume_roundtrip_ok"] = m2["roundtrip_rows_ok"]; R["volume_roundtrip_bad"] = m2["roundtrip_rows_mismatch"]
volpath = J.volume_path(vol, "cold_fragments")
cols = [r[1] for r in sqlite3.connect(dbp).execute("pragma table_info(memory_fragments)")]

def restore(path):
    """Apply every cold record of the volume (plus its array rows) to the table at `path`: INSERT OR REPLACE."""
    n = sum(1 for _ in range(1))
    mm = {col: np.memmap(os.path.join(vol, fn), dtype=np.float32, mode="r", shape=(R["cold_rows"], DIM)) for col, fn in SPACES.items()}
    c = sqlite3.connect(path); c.execute("begin")
    n = bad = 0
    sql = "insert or replace into memory_fragments (%s) values (%s)" % (",".join(cols), ",".join("?" * len(cols)))
    for ln in J.scan(volpath):
        if ln["err"]: bad += 1; continue
        rec = ln["rec"]
        if ln["lineno"] == 1 or rec.get("k") != "block": continue
        row = dict(rec["body"])
        for col, ref in rec["emb"].items():
            row[col] = None if ref is None else np.asarray(mm[col][ref["row"]]).tobytes()
        c.execute(sql, [row[k] for k in cols]); n += 1
    c.commit(); c.close()
    return n, bad

def variant(name, shrink_sql):
    d = os.path.join(WORK, name); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "nascence.db")
    shutil.copy2(dbp, path)
    c = sqlite3.connect(path)
    t = time.perf_counter()
    for s in shrink_sql: c.execute(s)
    c.commit(); c.close()
    R[name + "_update_s"] = round(time.perf_counter() - t, 1)
    R[name + "_vacuum_s"] = vacuum(path)
    R[name + "_bytes"] = os.path.getsize(path)
    R[name + "_shrink_bytes"] = R["baseline_bytes"] - R[name + "_bytes"]
    R[name + "_shrink_pct"] = round(100.0 * R[name + "_shrink_bytes"] / R["baseline_bytes"], 1)
    c = sqlite3.connect(path); R[name + "_rows_left"] = c.execute("select count(*) from memory_fragments").fetchone()[0]; c.close()
    t = time.perf_counter()
    n, bad = restore(path)
    R[name + "_restore_s"] = round(time.perf_counter() - t, 1)
    R[name + "_restored_rows"] = n; R[name + "_restore_bad_lines"] = bad
    c = sqlite3.connect(path); c.execute("pragma wal_checkpoint(truncate)"); R[name + "_quick_check"] = c.execute("pragma quick_check").fetchone()[0]; c.close()
    hh = table_hash(path)
    R[name + "_hash_equal_baseline"] = (hh == tuple(R["baseline_hash"]))
    R[name + "_hash"] = hh
    R[name + "_bytes_after_restore"] = os.path.getsize(path)

# A: remove the cold rows.
variant("A_delete", ["delete from memory_fragments where cold=1"])
# B: heavy payload columns only (NOT NULL columns get their schema default, so no constraint is bent)
variant("B_blank", ["update memory_fragments set content='', keywords='', derived_from='[]', embedding=NULL, emotion_embedding=NULL, felt=NULL where cold=1"])
json.dump(R, open(os.path.join(WORK, "result.json"), "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in R.items() if not k.endswith("_hash") and k != "baseline_hash"}, indent=1, default=str))
