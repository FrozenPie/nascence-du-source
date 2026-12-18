"""J-5177 step 2: gzip data/moments.jsonl up to its last newline into a NEW backup; verify by decompress + sha256 vs live range.
Read-only on the live file. Usage: j5177_backup.py OUT.gz"""
import gzip, hashlib, json, os, sys, time
SRC = "data/moments.jsonl"; OUT = sys.argv[1]
assert not os.path.exists(OUT), "refusing to overwrite"
L = os.path.getsize(SRC)
with open(SRC, "rb") as f:
    f.seek(max(0, L - (1 << 22))); tail = f.read(L - max(0, L - (1 << 22)))
N = L - len(tail) + tail.rindex(b"\n") + 1          # bytes up to and including the last newline
h1 = hashlib.sha256(); tmp = OUT + ".tmp"
with open(SRC, "rb") as f, open(tmp, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", compresslevel=6, mtime=0) as gz:
    left = N
    while left:
        b = f.read(min(1 << 24, left)); assert b; left -= len(b); h1.update(b); gz.write(b)
os.replace(tmp, OUT)
h2 = hashlib.sha256(); n2 = 0
with gzip.open(OUT, "rb") as g:
    while True:
        b = g.read(1 << 24)
        if not b: break
        h2.update(b); n2 += len(b)
h3 = hashlib.sha256()
with open(SRC, "rb") as f:
    left = N
    while left:
        b = f.read(min(1 << 24, left)); left -= len(b); h3.update(b)
res = {"live_size_at_start": L, "range_bytes": N, "sha256_range_written": h1.hexdigest(), "sha256_decompressed": h2.hexdigest(),
       "sha256_live_range_reread": h3.hexdigest(), "decompressed_bytes": n2, "gz_bytes": os.path.getsize(OUT),
       "verified": n2 == N and h1.hexdigest() == h2.hexdigest() == h3.hexdigest(), "live_size_now": os.path.getsize(SRC)}
json.dump(res, open("docs/lab/J-5177_data/backup_verify.json", "w"), indent=1); print(res)
