"""J-6368: run the private-speech function gauge offline over stored thoughts. Regex only, no model call.

    python scripts/run_J6368_speech_function.py <copy of monologue_log.jsonl> <sample dir>
Writes docs/lab/J-6368_data/daily_mix.jsonl (last 30 days of the log) and, in the sample dir, sample.txt (30 thoughts,
stratified by predicted class, shuffled, no labels) and key.json. The gauge flag is not touched.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import speech_function_gauge as g  # noqa: E402

SEED = 6368
# per predicted class; a short class gives its places to 'none'
QUOTA = {"probe": 6, "regulate": 6, "rehearse": 6, "narrate": 5, "orient": 3, "self_distance": 3, "none": 1}


def main():
    log, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = g.read_rows(log)
    since = rows[-1][0] - 30 * 86400
    days = g.compute_rows(log, embed=None, since_ts=since)
    data = ROOT / "docs" / "lab" / "J-6368_data"
    data.mkdir(parents=True, exist_ok=True)
    with open(data / "daily_mix.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for d in days:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    total = {c: sum(d["counts"][c] for d in days) for c in g.CLASSES}
    n = sum(total.values())
    print(f"days {len(days)}, thoughts {n}")
    print(" ".join(f"{c}={100 * total[c] / n:.2f}%({total[c]})" for c in g.CLASSES))
    for d in days:
        print(d["day"], d["n"], " ".join(f"{c[:5]} {100 * d['shares'][c]:.1f}" for c in g.CLASSES))
    pools = {}
    for ts, th in rows:
        if ts >= since:
            pools.setdefault(g.classify(th, None)["label"], []).append(th)
    rng = random.Random(SEED)
    picked = []
    for c, q in QUOTA.items():
        if c != "none":
            picked += [(c, t) for t in rng.sample(pools.get(c, []), min(q, len(pools.get(c, []))))]
    picked += [("none", t) for t in rng.sample(pools["none"], 30 - len(picked))]
    rng.shuffle(picked)
    with open(out / "sample.txt", "w", encoding="utf-8") as f:
        for i, (_, t) in enumerate(picked):
            f.write(f"--- {i}\n{t}\n")
    (out / "key.json").write_text(json.dumps([c for c, _ in picked]), encoding="utf-8")


if __name__ == "__main__":
    main()
