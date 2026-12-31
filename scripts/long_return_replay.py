"""J-6618: replay the stored idle thoughts through the long-return shadow trigger, offline.

Read-only: the memory DB is opened mode=ro, no model or embedding call is made (stored embeddings only), and the only
file written is --out. Each stored inner_thought from --since on is treated as the new thought, with the 3000 rows
stored before it as the pool, and decided by core.long_return_shadow.long_return_hits (the live hook's own function).

  python scripts/long_return_replay.py --db C:/Nascence/data/memory/nascence.db \
      --since-log C:/Nascence/data/stale_patch_cue_shadow.jsonl --out <scratch>/J-6618_replay.json
"""
from __future__ import annotations

import argparse
import bisect
import json
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402

import numpy as np  # noqa: E402
from core import long_return_shadow as lrs, stale_patch_cue as spc  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--since", type=float, default=None, help="epoch seconds of the first thought replayed")
    ap.add_argument("--since-log", default=None, help="take --since from the first repeat_record row of this log")
    a = ap.parse_args()
    since = a.since
    if since is None and a.since_log:
        with open(a.since_log, encoding="utf-8") as f:
            for line in f:
                if '"repeat_record"' in line:
                    since = float(json.loads(line)["ts"])
                    break
    since = since or 0.0
    conn = sqlite3.connect(Path(a.db).resolve().as_uri() + "?mode=ro", uri=True, timeout=10.0)
    conn.execute("PRAGMA query_only=ON")
    db = conn.execute("SELECT fragment_id, timestamp, embedding FROM memory_fragments WHERE origin='inner_thought' "
                      "AND embedding IS NOT NULL ORDER BY timestamp ASC").fetchall()
    ids = [d[0] for d in db]
    ts = np.asarray([float(d[1]) for d in db], dtype=np.float64)
    mat = np.stack([np.frombuffer(d[2], dtype=np.float32) for d in db]).astype(np.float32)
    mat /= np.linalg.norm(mat, axis=1, keepdims=True)
    start = bisect.bisect_left(ts, since)
    n = rows = rendered = 0
    ages = {name: 0 for name, _ in lrs.AGE_BUCKETS}
    per_day: dict = {}
    out_rows = []
    for i in range(start, len(ts)):
        n += 1
        lo = max(0, i - spc.REPEAT_POOL_ROWS)
        sims = mat[lo:i] @ mat[i]
        hits, near, n_over = lrs.long_return_hits(ts[lo:i], sims, float(ts[i]), spc.REPEAT_SIM)
        if not hits or near:
            continue
        rows += 1
        cands = [{"id": ids[lo + j], "ts": float(ts[lo + j]), "cos": float(sims[j])} for j in hits]
        quotes, skipped = lrs.build_quotes(conn, cands, float(ts[i]))
        rendered += bool(quotes)
        age = float(ts[i]) - cands[0]["ts"]
        ages[lrs.age_bucket(age)] += 1
        day = int(ts[i] // 86400)
        per_day[day] = per_day.get(day, 0) + 1
        out_rows.append({"thought_id": ids[i], "ts": float(ts[i]), "matched_id": cands[0]["id"], "matched_age_s": round(age, 1),
                         "matched_cos": round(cands[0]["cos"], 4), "n_hour_old": len(hits), "n_candidates": n_over,
                         "would_render": bool(quotes), "skipped": [s["why"] for s in skipped]})
    conn.close()
    days = sorted(per_day.values())
    summary = {"thoughts_replayed": n, "rows": rows, "share": round(rows / n, 4) if n else None, "would_render": rendered,
               "ages_of_nearest_hour_old_match": ages, "days_with_a_row": len(days),
               "rows_per_day_median": days[len(days) // 2] if days else 0, "since": since, "core": str(Path(core.__file__).parent)}
    Path(a.out).write_text(json.dumps({"summary": summary, "rows": out_rows}, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
