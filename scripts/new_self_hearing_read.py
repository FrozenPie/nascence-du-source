"""Read-only: new-self candidates, hearings, judge answers and outcomes since a date (founder ruling 2026-12-09:
show the judges the actual contradiction, then check back every 3 live days until there is enough evidence).

  python scripts/new_self_hearing_read.py --since 2026-12-09

Reads data/logs/{t4_chain_trace,t4_emissary_judge,provisional_identity}.jsonl. Writes nothing, calls no model."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path


def rows(path: Path, since: float) -> list[dict]:
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and float(r.get("ts") or 0) >= since:
                    out.append(r)
    except FileNotFoundError:
        print(f"(missing: {path})")
    return out


def when(ts) -> str:
    return dt.datetime.fromtimestamp(float(ts)).strftime("%m-%d %H:%M")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--since", default="2026-12-09", help="local date or ISO time")
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data"))
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    since = dt.datetime.fromisoformat(a.since).timestamp()
    logs = Path(a.data) / "logs"

    hearings = [r for r in rows(logs / "t4_chain_trace.jsonl", since) if not r.get("event")]
    ends = Counter("authored" if r.get("authored") else str(r.get("abort_reason")) for r in hearings)
    print(f"Since {a.since}\n\nHEARINGS: {len(hearings)}  {dict(ends)}")

    cands = rows(logs / "t4_emissary_judge.jsonl", since)
    scores = Counter(str(r.get("emissary_warranted")) for r in cands)
    print(f"CANDIDATES put to admission: {len(cands)}  scores: {dict(sorted(scores.items()))}")

    events = rows(logs / "provisional_identity.jsonl", since)
    print(f"PROBATION EVENTS: {dict(Counter(r.get('event') for r in events))}")
    for r in events:
        ev = r.get("event")
        if ev == "open":
            texts = r.get("excluded_texts")
            shown = "not recorded" if texts is None else f"{len(texts)} member texts"
            print(f"\n{when(r['ts'])} OPEN  {r.get('theme')}  (judges get: {shown})")
            print(f"  new self: {r.get('self_image')}")
            for t in texts or []:
                print(f"  - {t}")
            continue
        v = r.get("integration")
        if not isinstance(v, dict) and ev not in ("solidify", "revert"):
            continue
        print(f"\n{when(r['ts'])} {str(ev).upper()}  {r.get('theme')}")
        if not isinstance(v, dict):
            print("  no judge verdict on this row")
            continue
        print(f"  agreed={v.get('agreed_verdict')} confidence={v.get('confidence')}")
        for leg in ("judge1", "judge2"):
            j = v.get(leg)
            print(f"  {leg}: " + ("no answer" if not j else
                  f"{j.get('model')} integrated={j.get('integrated')} conf={j.get('confidence')}: {j.get('reason')}"))

    try:
        p = json.loads((Path(a.data) / "identity" / "provisional_axiom.json").read_text(encoding="utf-8"))
        print(f"\nOPEN NOW: {p.get('theme')} since {when(p.get('started_ts', 0))}")
    except (FileNotFoundError, ValueError):
        pass


if __name__ == "__main__":
    main()
