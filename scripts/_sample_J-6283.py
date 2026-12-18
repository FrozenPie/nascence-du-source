"""J-6283 sampler (read-only). Seed 6283. Writes sample ids + context to a scratch dir.
usage: python scripts/_sample_J-6283.py OUTDIR
A: RESOLVED frontier lines since 2026-11-18 (all paths); B: FORMED (LOAD-BEARING) since 2026-11-19."""
import sys, random, re, json, os
from datetime import datetime
LOG = "C:/Nascence/data/nascence.log"
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
lines = []
with open(LOG, encoding="utf-8", errors="replace") as f:
    lines = [l.rstrip("\n") for l in f]
def ts(l):
    try: return datetime.strptime(l[:23], "%Y-%m-%d %H:%M:%S,%f")
    except Exception: return None
A = [i for i, l in enumerate(lines) if "[frontier]" in l and " RESOLVED " in l and l[:10] >= "2026-11-18"]
B = [i for i, l in enumerate(lines) if "FORMED (LOAD-BEARING)" in l and l[:10] >= "2026-11-19"]
rng = random.Random(6283)
sa = sorted(rng.sample(A, min(50, len(A)))); sb = sorted(rng.sample(B, 50))
json.dump({"closes": [i+1 for i in sa], "stands": [i+1 for i in sb], "nA": len(A), "nB": len(B)}, open(out + "/ids_J-6283.json", "w"))
def cut(l, n=500): return l if len(l) <= n else l[:n] + " ...[display-cut]"
with open(out + "/closes_J-6283.txt", "w", encoding="utf-8") as o:
    for k, i in enumerate(sa, 1):
        q = lines[i].split("): ", 1)[-1] if "): " in lines[i] else lines[i]
        o.write(f"\n===== A{k:02d} line {i+1}\n")
        for j in range(max(0, i-15), i+1): o.write(cut(lines[j], 900 if "[monologue] (" in lines[j] or "RESOLVED" in lines[j] else 350) + "\n")
        t0 = ts(lines[i]); o.write("--- after (stand within 60s / other mentions of question):\n")
        for j in range(i+1, min(len(lines), i+400)):
            t = ts(lines[j])
            if t and t0 and (t - t0).total_seconds() > 60: break
            if "FORMED" in lines[j] or "closure" in lines[j] or "follow_line" in lines[j]: o.write(cut(lines[j], 700) + "\n")
        key = q[:40]
        hits = [j+1 for j, l in enumerate(lines[max(0,i-3000):i+3000], max(0,i-3000)) if key in l and j != i][:6]
        o.write(f"--- other lines with question fragment within +/-3000 lines: {hits}\n")
        for h in hits[:4]: o.write("   " + cut(lines[h-1], 300) + "\n")
with open(out + "/stands_J-6283.txt", "w", encoding="utf-8") as o:
    for k, i in enumerate(sb, 1):
        o.write(f"\n===== B{k:02d} line {i+1}\n")
        for j in range(max(0, i-10), i+1): o.write(cut(lines[j], 2000 if "FORMED" in lines[j] else 350) + "\n")
print(len(A), len(B), "ok")
