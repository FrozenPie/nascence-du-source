"""J-3344 sampler + weekly table on a temp store and invented scores. No model, no core, no live data."""
from __future__ import annotations

import datetime as dt
import importlib.util
import random
import sqlite3
import sys
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("_j3344", str(Path(__file__).resolve().parent / "J-3344_agency_curve.py"))
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
_fails = 0


def check(ok, msg):
    global _fails
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        _fails += 1


def ts(week):
    return dt.datetime.fromisocalendar(2026, week, 3).replace(hour=12, tzinfo=dt.timezone.utc).timestamp()


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    db = Path(td) / "a.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE memory_fragments (fragment_id TEXT, timestamp REAL, content TEXT, origin TEXT)")
    for w in (23, 27, 33):
        for i in range(40):
            text = ("I choose to stay." if i % 2 else "The tide moves the sand.") if i != 1 else "I opened 'A Book'."
            con.execute("INSERT INTO memory_fragments VALUES (?,?,?,'inner_thought')", (f"t{w}_{i:02d}", ts(w), text))
    for i in range(10):
        con.execute("INSERT INTO memory_fragments VALUES (?,?,?,'reading')", (f"r{i}", ts(23), "Rain carves soil."))
    con.commit()
    con.close()
    rows, counts = J.build_sample(db, weeks=[23, 33], per_week=10)
    again, _ = J.build_sample(db, weeks=[23, 33], per_week=10)
    check(rows == again, "same seed, same sample")
    main = [r for r in rows if r["arm"] == "main"]
    check(len(main) == 20 and all(J.is_stance(r["text"]) for r in main), "10 stance rows per week, outage week left out")
    check(counts[23] == {"thoughts": 40, "stance": 19, "sampled": 10}, f"denominators ({counts[23]})")
    check(sum(r["arm"] == "floor" for r in rows) == 10, "floor rows from reading text")

check(J.is_stance("I'm not leaving.") and not J.is_stance("I watch the tide."), "stance regex")
check(abs(J.spearman([1, 2, 3, 4], [10, 20, 30, 45]) - 1.0) < 1e-9 and J.spearman([1, 1, 1], [1, 2, 3]) is None,
      "spearman, and no rho for a constant series")

rng = random.Random(1)
sample = [{"id": f"x{w}_{i}", "week": w, "arm": "main"} for w in range(32, 40) for i in range(30)]
rising = {r["id"]: min(0.85, 0.2 + 0.05 * (r["week"] - 32) + rng.random() * 0.2) for r in sample}
scores = [{"id": r["id"], "coder": c, "arm": a, "agency": rising[r["id"]]}
          for r in sample for c in ("a", "b") for a in ("main", "retest")]
rep = J.report(sample, scores, n_perm=200)
check(rep["verdict"] == "PASS" and rep["coders"]["a"]["trend"]["outside_band"], f"rising curve passes {rep['reasons']}")
check(rep["coders"]["a"]["weekly"][32] ["sampled"] == 30, "weekly denominators")
flat = [dict(s, agency=1.0) for s in scores]
check(J.report(sample, flat, n_perm=50)["verdict"] == "STOP", "ceiling stops")
J.print_report(rep)

print("ALL PASS" if not _fails else f"{_fails} FAIL")
sys.exit(1 if _fails else 0)
