"""Hand-read sheet and precision tally for data/plant_cause_shadow.jsonl (J-5668). Reads only that log.

  python scripts/plant_cause_shadow_read.py --sheet OUT.md            every thought row, WHOLE, matcher verdicts hidden
  python scripts/plant_cause_shadow_read.py --labels LABELS.json      {"1": true, "2": false}: does that thought state
                                                                      a cause for that plant? -> precision of both matchers
Row numbers count kind=thought rows in file order, so they stay stable while the log is only appended to.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "data" / "plant_cause_shadow.jsonl"


def load(path: Path) -> tuple[list[dict], int, int]:
    rows, evidence, bad = [], 0, 0
    if not path.exists():
        return rows, evidence, bad
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if rec.get("kind") == "thought":
            rows.append(rec)
        elif rec.get("kind") == "evidence":
            evidence += 1
    return rows, evidence, bad


def sheet(rows: list[dict]) -> str:
    return "".join(f"## {i}. {r['species']} (thought {r['nth']} after the evidence)\n\n{r['thought']}\n\n"
                   for i, r in enumerate(rows, 1))


def tally(rows: list[dict], labels: dict) -> dict:
    out = {}
    for name in ("strict", "live_guess"):
        read = [(bool(r.get(name)), bool(labels[str(i)])) for i, r in enumerate(rows, 1) if str(i) in labels]
        fired = [truth for said, truth in read if said]
        out[name] = {"labelled": len(read), "fired": len(fired), "right": sum(fired),
                     "precision": round(sum(fired) / len(fired), 3) if fired else None,
                     "missed": sum(1 for said, truth in read if truth and not said)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--log", type=Path, default=LOG)
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--labels", type=Path)
    a = ap.parse_args()
    rows, evidence, bad = load(a.log)
    print(f"evidence rows {evidence}, thought rows {len(rows)}, unreadable {bad}")
    if a.sheet:
        a.sheet.write_text(sheet(rows), encoding="utf-8")
        print(f"sheet written: {a.sheet}")
    if a.labels:
        print(json.dumps(tally(rows, json.loads(a.labels.read_text(encoding="utf-8"))), indent=2))


if __name__ == "__main__":
    main()
