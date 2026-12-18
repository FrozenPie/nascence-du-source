"""R2 sampling (pre-registered, docs/lab/geometry_retests_2026-12-02/PREREGISTRATION.md).
Read-only on data/. Writes the window key and blind reader batches to the lab folder. No scores computed here."""
import json, random, sqlite3, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "memory" / "nascence.db"
OUT = ROOT / "docs" / "lab" / "geometry_retests_2026-12-02"
SEED, WIN, MAX_GAP, N_STRATA, PER_STRATUM, N_BATCH = 42, 10, 1800.0, 30, 10, 6

conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
rows = conn.execute("SELECT fragment_id, timestamp FROM memory_fragments INDEXED BY idx_origin "
                    "WHERE origin='inner_thought'").fetchall()
rows.sort(key=lambda r: r[1])
blocks = []
for i in range(0, len(rows) - WIN + 1, WIN):
    b = rows[i:i + WIN]
    if all(b[k + 1][1] - b[k][1] <= MAX_GAP for k in range(WIN - 1)):
        blocks.append(b)
rng = random.Random(SEED)
per = len(blocks) / N_STRATA
chosen = []
for s in range(N_STRATA):
    seg = blocks[int(round(s * per)):int(round((s + 1) * per))]
    for b in rng.sample(seg, PER_STRATUM):
        chosen.append((s, b))
codes = rng.sample(range(100000, 999999), len(chosen))
windows = []
for (s, b), code in zip(chosen, codes):
    texts = []
    for fid, _ in b:
        texts.append(conn.execute("SELECT content FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()[0])
    windows.append({"id": f"w{code}", "stratum": s, "ts_first": b[0][1], "ts_last": b[-1][1],
                    "fragment_ids": [fid for fid, _ in b], "thoughts": texts})
conn.close()
windows.sort(key=lambda w: w["ts_first"])
with open(OUT / "R2_windows_key.jsonl", "w", encoding="utf-8") as f:
    for w in windows:
        f.write(json.dumps(w, ensure_ascii=False) + "\n")
blind = windows[:]
rng.shuffle(blind)
size = len(blind) // N_BATCH
for k in range(N_BATCH):
    part = blind[k * size:(k + 1) * size] if k < N_BATCH - 1 else blind[k * size:]
    with open(OUT / f"R2_blind_batch_{k + 1:02d}.jsonl", "w", encoding="utf-8") as f:
        for w in part:
            f.write(json.dumps({"id": w["id"], "thoughts": w["thoughts"]}, ensure_ascii=False) + "\n")
chars = sum(len(t) for w in windows for t in w["thoughts"])
print(f"thoughts={len(rows)} blocks_kept={len(blocks)} windows={len(windows)} chars={chars} "
      f"first={windows[0]['ts_first']:.0f} last={windows[-1]['ts_last']:.0f}")
