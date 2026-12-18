"""J-5235 (F-6120): read-only look at data/retrieve_latency_probe.jsonl.

Question: does the delta_rows_ms tail (>= 50 ms) go with WAL size, with lock waits, or with the other
pure-Python phases in the same call? Prints summaries only. Reads the probe file; writes nothing.
Run: python docs/lab/J-5235_probe_rows_read.py
"""
import json
import statistics as st
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
P = Path(__file__).resolve().parents[2] / "data" / "retrieve_latency_probe.jsonl"


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * p))] if xs else float("nan")


def corr(a, b):
    if len(a) < 3:
        return float("nan")
    ma, mb = st.fmean(a), st.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a) ** 0.5
    db = sum((y - mb) ** 2 for y in b) ** 0.5
    return num / (da * db) if da and db else float("nan")


def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    for k, i in enumerate(order):
        r[i] = k
    return r


rows = []
for line in P.open(encoding="utf-8"):
    try:
        r = json.loads(line)
    except Exception:
        continue
    if r.get("path") == "fast+delta" and "delta_rows_ms" in r and not r.get("pool_rebuilt"):
        rows.append(r)
print(f"fast+delta non-rebuilt rows with delta_rows_ms: {len(rows)}")
print(f"span: {rows[0]['timestamp']:.0f} .. {rows[-1]['timestamp']:.0f}")

dr = [r["delta_rows_ms"] for r in rows]
n = [r.get("delta_rows_n", 0) for r in rows]
per_row_us = [1000.0 * d / max(1, k) for d, k in zip(dr, n)]
print(f"delta_rows_ms  med {st.median(dr):.1f}  p75 {pct(dr,.75):.1f}  p90 {pct(dr,.9):.1f}  p95 {pct(dr,.95):.1f}  max {max(dr):.1f}")
print(f"us per row     med {st.median(per_row_us):.3f}  p90 {pct(per_row_us,.9):.3f}  max {max(per_row_us):.3f}")
hi = [r for r in rows if r["delta_rows_ms"] >= 50]
lo = [r for r in rows if r["delta_rows_ms"] < 50]
print(f"hi (>=50 ms): {len(hi)} ({100*len(hi)/len(rows):.1f}%)   lo: {len(lo)}")

print("\n-- Spearman rank correlation of delta_rows_ms with each other field (all rows) --")
keys = ["wal_bytes", "delta_slots_ms", "delta_matmul_ms", "delta_kwfb_ms", "elapsed_ms_score", "member_select_ms",
        "emb_fetch_ms", "connect_ms", "pool_lock_wait_ms", "emb_lock_wait_ms", "pool_changed", "delta_rows_n"]
rdr = rank(dr)
for k in keys:
    v = [float(r.get(k, 0) or 0) for r in rows]
    print(f"  {k:20s} rho {corr(rdr, rank(v)):+.3f}   hi med {st.median([float(r.get(k,0) or 0) for r in hi]) if hi else float('nan'):12.3f}"
          f"   lo med {st.median([float(r.get(k,0) or 0) for r in lo]):12.3f}")

print("\n-- delta_rows_ms by WAL size bucket --")
buckets = [(0, 1e6), (1e6, 1e7), (1e7, 1e8), (1e8, 4e8), (4e8, 7e8), (7e8, 1e12)]
for a, b in buckets:
    g = [r["delta_rows_ms"] for r in rows if a <= r.get("wal_bytes", 0) < b]
    if g:
        print(f"  wal [{a/1e6:7.0f}, {b/1e6:9.0f}) MB  n {len(g):4d}  med {st.median(g):6.1f}  p90 {pct(g,.9):6.1f}"
              f"  share>=50 {100*sum(1 for x in g if x>=50)/len(g):5.1f}%")

print("\n-- same, pool size held near-constant (delta_rows_n within 2% of the overall median) --")
mn = st.median(n)
sub = [r for r in rows if abs(r.get("delta_rows_n", 0) - mn) <= 0.02 * mn]
print(f"  rows in band: {len(sub)}")
for a, b in buckets:
    g = [r["delta_rows_ms"] for r in sub if a <= r.get("wal_bytes", 0) < b]
    if g:
        print(f"  wal [{a/1e6:7.0f}, {b/1e6:9.0f}) MB  n {len(g):4d}  med {st.median(g):6.1f}  share>=50 {100*sum(1 for x in g if x>=50)/len(g):5.1f}%")

print("\n-- lock waits in the hi group --")
for k in ("pool_lock_wait_ms", "emb_lock_wait_ms"):
    v = [float(r.get(k, 0) or 0) for r in hi]
    if v:
        print(f"  {k}: med {st.median(v):.4f}  p95 {pct(v,.95):.3f}  max {max(v):.3f}  rows>1ms {sum(1 for x in v if x>1)}")

print("\n-- do the pure-Python phases slow down together? ratio to own median, hi vs lo group --")
for k in ("delta_slots_ms", "delta_matmul_ms", "elapsed_ms_score"):
    m = st.median([float(r.get(k, 0) or 0) for r in rows]) or 1.0
    h = st.median([float(r.get(k, 0) or 0) / m for r in hi]) if hi else float("nan")
    l = st.median([float(r.get(k, 0) or 0) / m for r in lo])
    print(f"  {k:18s} hi {h:.2f}x   lo {l:.2f}x")

print("\n-- time clustering: share of hi rows whose previous probe row is also hi --")
flags = [r["delta_rows_ms"] >= 50 for r in rows]
prev_hi = sum(1 for i in range(1, len(flags)) if flags[i] and flags[i - 1])
print(f"  P(hi | prev hi) = {prev_hi / max(1, sum(flags[:-1])):.2f}   base rate {sum(flags)/len(flags):.2f}")
gaps_hi = [rows[i]["timestamp"] - rows[i - 1]["timestamp"] for i in range(1, len(rows)) if flags[i]]
gaps_lo = [rows[i]["timestamp"] - rows[i - 1]["timestamp"] for i in range(1, len(rows)) if not flags[i]]
print(f"  seconds since previous probe row: hi med {st.median(gaps_hi):.0f}   lo med {st.median(gaps_lo):.0f}")
