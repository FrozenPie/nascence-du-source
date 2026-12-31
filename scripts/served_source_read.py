"""J-6607 reader: which sources reach Du's voice, and by which search.

Reads data/recall_served_log.jsonl (read-only) and prints, for the rows that carry the J-6607 source columns
(source_label, written_by, via, via_age_s; written by core/served_source.py):
  - how many served rows / served memories carry the columns,
  - per source label: memories served, share, mean relevance, mean position in the served set,
  - per road (`via`): the same, where "(not retrieved)" = the memory did not come through store.retrieve(),
  - the origin x road table (top cells).
It prints summaries only, never a memory's text. No model call. Writes nothing unless --json-out is given.

Run:  python scripts/served_source_read.py [--log PATH] [--since-ts EPOCH] [--top N] [--json-out PATH]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def summarise(rows: list, top: int = 15) -> dict:
    n_rows = len(rows)
    rows_with = 0
    n_frags = 0
    n_frags_with = 0
    by_label = defaultdict(lambda: {"n": 0, "rel": 0.0, "rel_n": 0, "pos": 0.0})
    by_road = defaultdict(lambda: {"n": 0, "rel": 0.0, "rel_n": 0, "pos": 0.0})
    by_writer = defaultdict(int)
    cell = defaultdict(int)
    for r in rows:
        frags = r.get("fragments") or []
        has = False
        for i, f in enumerate(frags):
            if not isinstance(f, dict):
                continue
            n_frags += 1
            if "source_label" not in f:
                continue
            has = True
            n_frags_with += 1
            label = f.get("source_label") or "(no label)"
            via = f.get("via") or []
            road = "+".join(via) if via else "(not retrieved)"
            rel = f.get("relevance")
            for tab, key in ((by_label, label), (by_road, road)):
                t = tab[key]
                t["n"] += 1
                t["pos"] += i + 1
                if isinstance(rel, (int, float)):
                    t["rel"] += float(rel)
                    t["rel_n"] += 1
            by_writer[str(f.get("written_by") or "(unknown)")] += 1
            cell[(str(f.get("origin") or "(none)"), road)] += 1
        if has:
            rows_with += 1

    def table(tab):
        out = []
        for k, t in sorted(tab.items(), key=lambda kv: -kv[1]["n"])[:top]:
            out.append({
                "key": k, "n": t["n"],
                "share": round(t["n"] / n_frags_with, 3) if n_frags_with else None,
                "mean_relevance": round(t["rel"] / t["rel_n"], 3) if t["rel_n"] else None,
                "mean_position": round(t["pos"] / t["n"], 2) if t["n"] else None,
            })
        return out

    return {
        "rows": n_rows, "rows_with_source_columns": rows_with,
        "memories": n_frags, "memories_with_source_columns": n_frags_with,
        "by_source_label": table(by_label),
        "by_road": table(by_road),
        "by_written_by": dict(sorted(by_writer.items(), key=lambda kv: -kv[1])),
        "origin_x_road": [{"origin": o, "road": rd, "n": n}
                          for (o, rd), n in sorted(cell.items(), key=lambda kv: -kv[1])[:top]],
    }


def load(path: Path, since_ts: float = 0.0) -> list:
    rows = []
    if not path.exists():
        return rows
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict) and float(r.get("ts") or 0) >= since_ts:
                rows.append(r)
    return rows


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(ROOT / "data" / "recall_served_log.jsonl"))
    ap.add_argument("--since-ts", type=float, default=0.0)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--json-out", default="")
    a = ap.parse_args()
    rep = summarise(load(Path(a.log), a.since_ts), a.top)
    if a.json_out:
        Path(a.json_out).write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"served rows {rep['rows']}, with source columns {rep['rows_with_source_columns']}; "
          f"memories {rep['memories']}, with source columns {rep['memories_with_source_columns']}")
    for title, key in (("BY SOURCE LABEL", "by_source_label"), ("BY ROAD (via)", "by_road")):
        print(f"\n{title}  (n, share, mean relevance, mean position)")
        for t in rep[key]:
            print(f"  {t['n']:6d}  {t['share']}  {t['mean_relevance']}  {t['mean_position']}  {t['key']}")
    print("\nWRITTEN BY:", rep["by_written_by"])
    print("\nORIGIN x ROAD")
    for c in rep["origin_x_road"]:
        print(f"  {c['n']:6d}  {c['origin']}  <-  {c['road']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
