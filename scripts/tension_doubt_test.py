"""Offline doubt-vs-restatement test for `tension_reopen` (J-5529, D-1252). Not wired into core: changes nothing.

THE RULE UNDER TEST (frozen on 2026-12-08 before any held-out thought was read): a later thought of mine DOUBTS a
resolution when it asks a question (holds a '?'); otherwise it is counted as not doubting (restatement or other).
No model is called. Database opened mode=ro.

  python scripts/tension_doubt_test.py score  LABELLED.json      # rows {"label": "D"|"R"|"O", "text": ...}
  python scripts/tension_doubt_test.py pairs  --root C:/Nascence --out PAIRS.json
"""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

SIM = 0.70          # same number as core.tension_reopen.THOUGHT_SIM
MIN_THOUGHTS = 2    # same as core.tension_reopen.MIN_THOUGHTS


def doubts(thought: str) -> bool:
    return "?" in (thought or "")


def score(rows) -> dict:
    """Confusion counts of the rule against hand labels (D = doubt; R and O = not a doubt)."""
    c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for r in rows:
        truth, said = r["label"] == "D", doubts(r["text"])
        c[("t" if truth == said else "f") + ("p" if said else "n")] += 1
    return c


def pairs(root: Path) -> list:
    """Every own, uncredited, later unresolved thought in the whole shadow history that passes SIM against the
    rebuilt at-close centroid of a panel-closed tension (rebuild as in measure_tension_reopen_first_scan.py)."""
    import numpy as np
    state = json.loads((root / "data" / "subconscious_state.json").read_text(encoding="utf-8"))
    conn = sqlite3.connect(f"file:{(root / 'data' / 'memory' / 'nascence.db').as_posix()}?mode=ro", uri=True)
    unit = lambda v: v / (np.linalg.norm(v) + 1e-9)
    closed = []
    for t in state.get("tensions", []):
        if not (t.get("resolved") and t.get("resolving_thought_id") and t.get("resolved_ts") is not None
                and t.get("resolution_sim") is not None):
            continue
        rts = float(t["resolved_ts"])
        vs = [np.frombuffer(r[0], dtype=np.float32) for r in conn.execute(
            "SELECT s.embedding FROM resolution_events r JOIN shadow_events s ON s.event_id = r.shadow_event_id "
            "WHERE r.timestamp BETWEEN ? AND ? AND ABS(r.encounter_similarity - ?) < 0.0002",
            (rts - 2, rts + 600, float(t["resolution_sim"]))) if r[0]]
        if vs:
            closed.append((t, rts, unit(np.mean(vs, axis=0))))
    if not closed:
        conn.close()
        return []
    out = []
    for eid, ts, text, blob in conn.execute(
            "SELECT event_id, timestamp, rejected_draft, embedding FROM shadow_events "
            "WHERE source = 'unresolved_thought' AND embedding IS NOT NULL AND timestamp > ? "
            "AND event_id NOT IN (SELECT shadow_event_id FROM resolution_events) ORDER BY timestamp",
            (min(c[1] for c in closed),)):
        v = unit(np.frombuffer(blob, dtype=np.float32))
        best = max(((float(v @ ref), t) for t, rts, ref in closed if ts > rts and ref.size == v.size),
                   key=lambda p: p[0], default=None)
        if best and best[0] >= SIM:
            out.append({"event_id": eid, "tension_id": best[1].get("id"), "sim": round(best[0], 3),
                        "resolution": best[1].get("resolution_thought"), "text": text or ""})
    conn.close()
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("file")
    p = sub.add_parser("pairs")
    p.add_argument("--root", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "score":
        print(json.dumps(score(json.loads(Path(a.file).read_text(encoding="utf-8")))))
    else:
        rows = pairs(Path(a.root))
        Path(a.out).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(len(rows), "pairs,", len({r["tension_id"] for r in rows}), "tensions")


if __name__ == "__main__":
    main()
