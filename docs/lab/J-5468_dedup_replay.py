"""J-5468: replay of the consolidation dedup gate at lower cosine lines, from stored embeddings only.

Read-only (sqlite mode=ro), no model, no writes. Greedy in mint order from 2026-11-08 (gate live): a fragment that a
lower line would have blocked is not held for the later ones. Labels are Claude's own unblinded reading of each pair
(E = same claim reworded, D = distinct claim). Blocked sentences themselves are not stored, so they are not replayed.
"""
import datetime as dt
import sqlite3
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
DB = "file:C:/Nascence/data/memory/nascence.db?mode=ro"
START = dt.datetime(2026, 11, 8).timestamp()
END = dt.datetime(2026, 12, 8, 19, 0).timestamp()
ECHO = ("36d2e14a 23d130aa cb138e59 6e7b8c1a b555f0d8 f1d78578 eda726fa 5603a1a2 1a296d60 9f9d601b "
        "f6d6bbb6 ec06eaef 1ebe9fdc 58dbc865 ff1fb89d c35dc1cc 94745739").split()
DISTINCT = "801357fb b2220069 af24ae4f f3896443 4457d144 ad50f43d 7953c59b f6ebe905 7ab87b9d".split()

con = sqlite3.connect(DB, uri=True)
rows = con.execute("SELECT fragment_id, timestamp, embedding FROM memory_fragments "
                   "WHERE origin='consolidation' AND timestamp<? ORDER BY timestamp", (END,)).fetchall()
rows = [r for r in rows if r[2] and len(r[2]) == 1536]
mat = np.stack([np.frombuffer(r[2], dtype=np.float32) for r in rows])
sims = mat @ mat.T
print("held rows", len(rows), "minted in window", sum(r[1] >= START for r in rows))
for line in (0.80, 0.82, 0.85):
    held, blocked = [], []
    for i, r in enumerate(rows):
        if r[1] >= START and held and sims[i, held].max() >= line:
            blocked.append(r[0][:8])
        else:
            held.append(i)
    e, d = sum(b in ECHO for b in blocked), sum(b in DISTINCT for b in blocked)
    print(f"line {line:.2f}: extra blocked {len(blocked)} echo {e} distinct {d} unlabelled {len(blocked) - e - d}")
for fid in ("12721e1b", "f7d66e7c", "a8613d8a"):
    i = next(i for i, r in enumerate(rows) if r[0].startswith(fid))
    print("family", fid, dt.datetime.fromtimestamp(rows[i][1]).date(), "nearest earlier",
          round(float(sims[i, :i].max()), 3))
