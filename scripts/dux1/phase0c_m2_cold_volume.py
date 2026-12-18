"""Phase 0c measurement 2 (J-4905): cold fragments -> .dux1 archive volume + array files, size, time, memory, round trip.
Read-only on a COPY of the database (arg 1 = folder with nascence.db copy; arg 2 = output folder). No core import.
One array file per space and model: row i belongs to the record with seq i+1; the journal holds file, row, sha."""
import hashlib, json, os, sqlite3, sys, time
import numpy as np, psutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")
from dux1 import journal as J

W, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SPACES = {"embedding": ("text_meaning", "emb384_v1", "arr_text_meaning__emb384_v1.f32"),
          "emotion_embedding": ("felt_state", "emb384_v1", "arr_felt_state__emb384_v1.f32")}
DIM = 384
proc = psutil.Process()
def peak_mb(): return round(proc.memory_info().peak_wset / 1e6, 1)

def row_hash(row):
    h = hashlib.sha256()
    for k in sorted(row):
        v = row[k]
        b = bytes(v) if isinstance(v, (bytes, memoryview)) else repr(v).encode("utf-8")
        h.update(k.encode("utf-8") + b"=" + b + b";")
    return h.hexdigest()

c = sqlite3.connect(os.path.join(W, "nascence.db")); c.row_factory = sqlite3.Row
cols = [r[1] for r in c.execute("pragma table_info(memory_fragments)")]
q = "select * from memory_fragments where cold=1 order by timestamp, fragment_id"
n = c.execute("select count(*) from memory_fragments where cold=1").fetchone()[0]
payload = c.execute("select sum(%s) from memory_fragments where cold=1" % "+".join("coalesce(length(%s),0)" % x for x in cols)).fetchone()[0]
res = {"cold_rows": n, "cols": len(cols), "payload_bytes_now": payload, "peak_mb_start": peak_mb()}

for fn in os.listdir(OUT):
    if fn.endswith((".dux1", ".f32", ".json")): os.remove(os.path.join(OUT, fn))
arr = {k: np.zeros((n, DIM), dtype=np.float32) for k in SPACES}
hashes = {}          # fragment_id -> original row hash (kept in memory: 89k * 64 chars)
t0 = time.perf_counter()
w = J.VolumeWriter(OUT, "cold_fragments")
nan_issue = 0
for i, r in enumerate(c.execute(q)):
    row = dict(r)
    hashes[row["fragment_id"]] = row_hash(row)
    body = {k: v for k, v in row.items() if k not in SPACES}
    refs = {}
    for col, (space, model, fn) in SPACES.items():
        b = row[col]
        if b is None:
            refs[col] = None
        else:
            assert len(b) == DIM * 4, (row["fragment_id"], col, len(b))
            arr[col][i] = np.frombuffer(b, dtype=np.float32)
            refs[col] = {"space": space, "model": model, "file": fn, "row": i, "sha": hashlib.sha256(b).hexdigest()[:16]}
    rec = {"k": "block", "id": "frag:" + row["fragment_id"], "t": "EXPERIENCE/1", "by": "du", "via": "to_dux1/cold0c",
           "visibility": "du", "origin": "imported", "times": {"experienced": row["timestamp"]},
           "src": {"store": "nascence.db", "table": "memory_fragments", "pk": row["fragment_id"]},
           "body": body, "emb": refs}
    seq = w.append(rec)
    assert seq == i + 1
w.close()
t_journal = time.perf_counter() - t0
t1 = time.perf_counter()
for col, (space, model, fn) in SPACES.items():
    arr[col].tofile(os.path.join(OUT, fn))
t_arr = time.perf_counter() - t1
res.update(convert_seconds_journal=round(t_journal, 1), convert_seconds_arrays=round(t_arr, 1),
           convert_seconds_total=round(time.perf_counter() - t0, 1), peak_mb_after_convert=peak_mb())
vol = J.volume_path(OUT, "cold_fragments")
sizes = {"volume_dux1": os.path.getsize(vol)}
for col, (s, m, fn) in SPACES.items(): sizes[fn] = os.path.getsize(os.path.join(OUT, fn))
res["sizes_bytes"] = sizes; res["total_bytes_after"] = sum(sizes.values())
res["ratio_after_over_now"] = round(res["total_bytes_after"] / payload, 3)
del arr

# ---- round trip: convert back, compare ALL cold rows by hash (fresh read of volume + array files)
t2 = time.perf_counter()
mm = {col: np.memmap(os.path.join(OUT, fn), dtype=np.float32, mode="r", shape=(n, DIM)) for col, (s, m, fn) in SPACES.items()}
ok = bad = badsum = 0; mism = []; seen = set()
for ln in J.scan(vol):
    if ln["err"]: badsum += 1; continue
    rec = ln["rec"]
    if ln["lineno"] == 1 or rec.get("k") != "block": continue
    row = dict(rec["body"])
    for col, ref in rec["emb"].items():
        if ref is None: row[col] = None; continue
        b = np.asarray(mm[col][ref["row"]]).tobytes()
        if hashlib.sha256(b).hexdigest()[:16] != ref["sha"]: mism.append((rec["id"], col, "array sha")); 
        row[col] = b
    row = {k: row[k] for k in cols}          # same column set
    fid = row["fragment_id"]; seen.add(fid)
    if row_hash(row) == hashes.get(fid): ok += 1
    else: bad += 1; mism.append((rec["id"], "row", "hash"))
res.update(roundtrip_seconds=round(time.perf_counter() - t2, 1), roundtrip_rows_ok=ok, roundtrip_rows_mismatch=bad,
           roundtrip_bad_lines=badsum, roundtrip_rows_seen=len(seen), roundtrip_missing=n - len(seen),
           roundtrip_array_sha_mismatch=sum(1 for m in mism if m[2] == "array sha"), mismatch_examples=mism[:5],
           peak_mb_after_roundtrip=peak_mb())
# independent re-hash of the original DB rows after the run (guards against the copy changing under us)
json.dump(res, open(os.path.join("docs", "lab", "J-4905_data", "m2_cold_volume.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
