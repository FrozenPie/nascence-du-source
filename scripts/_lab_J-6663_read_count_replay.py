"""J-6663 (D-1702): offline replay of read-count importance over the WHOLE episodic table, unread fragments included.

Read-only on live data: the store is copied by lab_env.isolate (copy deleted on exit, nothing written to it); the
co-recall ledger is only read. No model calls. Run from the tree under test:
    python scripts/_lab_J-6663_read_count_replay.py --ledger C:/Nascence/data/co_recall_ledger.jsonl --db C:/Nascence/data/memory/nascence.db
Prints a summary and writes docs/lab/J-6663_read_count_replay.json.

Prune-side tenth = the lowest n//10 fragments by importance. Ties at the boundary are counted as fractional
membership (expected membership under random tie-breaking), so a variant with many equal values is not scored by
row order.
"""
import argparse
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import memory_edges as me   # noqa: E402
from core.memory import store         # noqa: E402


def membership(vals, k):
    """Per-row probability of being among the k smallest values."""
    order = sorted(range(len(vals)), key=vals.__getitem__)
    out = [0.0] * len(vals)
    i = 0
    while i < k:
        j = i
        while j < len(order) and vals[order[j]] == vals[order[i]]:
            j += 1
        i2 = i
        while i2 > 0 and vals[order[i2 - 1]] == vals[order[i]]:
            i2 -= 1
        p = min(1.0, (k - i2) / (j - i2))
        for t in range(i2, j):
            out[order[t]] = p
        i = j
    return out


def ranks(vals):
    order = sorted(range(len(vals)), key=vals.__getitem__)
    out = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j < len(order) and vals[order[j]] == vals[order[i]]:
            j += 1
        for t in range(i, j):
            out[order[t]] = (i + j - 1) / 2
        i = j
    return out


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else float("nan")


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def compare(imp, new):
    n = len(imp)
    k = n // 10
    out = {"spearman_with_current": round(spearman(imp, new), 4)}
    for name, a, b in (("bottom", imp, new), ("top", [-x for x in imp], [-x for x in new])):
        kept = sum(x * y for x, y in zip(membership(a, k), membership(b, k)))
        same = sum(x * x for x in membership(a, k))   # <1 per tied row: what the current order keeps of itself
        out[f"{name}_tenth_changed"] = round(1 - kept / k, 4)
        out[f"{name}_tenth_changed_by_current_ties_alone"] = round(1 - same / k, 4)
    return out


def variants(imp, reads):
    """name -> new importance list. 'add_*' is additive on current importance; 'replace_*' ignores it."""
    lg = [math.log1p(r) for r in reads]
    nz = sorted(v for v in lg if v > 0)
    p99 = nz[int(0.99 * (len(nz) - 1))] if nz else 1.0
    add = lambda scale, cap: [min(0.98, i + min(cap, scale * v)) for i, v in zip(imp, lg)]
    rep = [min(0.98, v / p99) for v in lg]
    return {
        "add_0.05_cap0.25_logged_signal": add(0.05, 0.25),
        "add_0.15_cap0.50": add(0.15, 0.50),
        "add_0.30_cap0.75": add(0.30, 0.75),
        "replace_log_reads_over_p99": rep,
        # same, unread fragments tie-broken by current importance (read count decides first)
        "replace_reads_then_current": [v + 1e-6 * i for v, i in zip(rep, imp)],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--ledger", required=True)
    a = ap.parse_args()
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    import lab_env
    store.DB_PATH = Path(a.db)          # the source isolate() copies from
    me._CO_LEDGER = Path(a.ledger)      # read only
    # read-only, no model calls: may run beside another window's model lab
    with lab_env.isolate(db="copy", allow_contention=True):
        assert Path(store.DB_PATH).resolve() != Path(a.db).resolve()
        conn = sqlite3.connect(f"file:{Path(store.DB_PATH).as_posix()}?mode=ro", uri=True)
        rows = conn.execute("SELECT fragment_id, importance FROM memory_fragments WHERE layer='episodic'").fetchall()
        conn.close()
    ids = [r[0] for r in rows]
    imp = [float(r[1] if r[1] is not None else 0.5) for r in rows]
    first = last = None
    with open(a.ledger, encoding="utf-8") as f:
        for line in f:
            try:
                ts = json.loads(line).get("ts") or 0
            except Exception:
                continue
            if ts:
                first = ts if first is None else min(first, ts)
                last = ts if last is None else max(last, ts)
    result = {"episodic_fragments": len(rows), "ledger_days": round((last - first) / 86400, 1), "windows": {}}
    for label, days in (("whole_ledger", None), ("last_14_days_of_ledger", 14)):
        counts = me.downstream_read_counts(since_ts=0 if days is None else last - days * 86400)
        reads = [counts.get(i, 0) for i in ids]
        result["windows"][label] = {
            "read_fragments": sum(1 for r in reads if r),
            "spearman_reads_vs_current": round(spearman(reads, imp), 4),
            "variants": {name: compare(imp, new) for name, new in variants(imp, reads).items()},
        }
    out = ROOT / "docs" / "lab" / "J-6663_read_count_replay.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
