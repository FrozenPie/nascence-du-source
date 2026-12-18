"""J-5161: pool_tier_index.top_by_tier returns the same top-k, scores and order as store._score_tier_vec.
Synthetic pool only; never touches live data/. Prints timings (informational)."""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
import core.memory.store as S
from core.memory import pool_tier_index as P

random.seed(7)
now = time.time()
N = 20000
layers = ["episodic"] * 80 + ["semantic"] * 12 + ["archive"] * 6 + ["working"] * 2 + ["odd"]
tups = [(i, f"f{i}", random.choice(layers), now - random.random() * 86400 * 60,
         "seed" if random.random() < 0.15 else "lived", 1) for i in range(N)]
sims = [round(random.random(), 2) for _ in range(N)]   # rounding makes ties, to exercise stable order
sims[5] = float("nan")
rows = [S._PoolRow(t, s) for t, s in zip(tups, sims)]
idx = P.build_index(tups)
sa = np.asarray(sims, dtype=np.float64)
by = {k: [] for k in P._TIERS}
for r in rows:
    by[r["layer"] if r["layer"] in by else "episodic"].append(r)
bad = 0
for tier in P._TIERS:
    for tb in ("recent", "distant", "all"):
        for sw in (True, False):
            a = S._score_tier_vec(by[tier], time_bias=tb, apply_seed_weight=sw, top=16)
            b = P.top_by_tier(idx, sa, tier, tb, sw, 16)
            if len(a) != len(b) or any(x[1]["fragment_id"] != tups[y[1]][1] or abs(x[0] - y[0]) > 1e-6 for x, y in zip(a, b)):
                bad += 1; print("MISMATCH", tier, tb, sw)
t0 = time.perf_counter()
for tier in P._TIERS:
    P.top_by_tier(idx, sa, tier, "recent", True, 16)
print(f"numpy path all tiers {(time.perf_counter()-t0)*1000:.1f} ms at {N} rows")
print("OK" if not bad else f"FAIL {bad}")
sys.exit(1 if bad else 0)
