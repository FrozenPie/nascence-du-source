"""Read-only census of goals by origin_kind (J-6285). Joins data/goals.json to data/logs/goal_origins.jsonl on goal id.

Untagged = a goal with no origin row (every goal born before the NASCENCE_GOAL_ORIGIN_TAG flag was on). Writes nothing.
Usage: python scripts/goal_origin_census.py [--goals PATH] [--origins PATH]
"""
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_goals(path: Path) -> list:
    d = json.loads(path.read_text(encoding="utf-8"))
    return d if isinstance(d, list) else (d.get("goals") or list(d.values()))


def load_origins(path: Path) -> dict:
    out: dict = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                out.setdefault(r["goal_id"], r)          # first row per goal wins
            except Exception:
                continue
    return out


def census(goals: list, origins: dict) -> dict:
    by_kind: Counter = Counter()
    for g in goals:
        if not isinstance(g, dict):
            continue
        o = origins.get(g.get("id"))
        by_kind[(g.get("kind", "?"), (o or {}).get("origin_kind", "untagged"))] += 1
    return by_kind


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--goals", default=str(ROOT / "data" / "goals.json"))
    ap.add_argument("--origins", default=str(ROOT / "data" / "logs" / "goal_origins.jsonl"))
    a = ap.parse_args()
    goals = load_goals(Path(a.goals))
    c = census(goals, load_origins(Path(a.origins)))
    by_origin = Counter()
    for (_, ok), n in c.items():
        by_origin[ok] += n
    print(f"goals: {len(goals)}")
    for ok, n in by_origin.most_common():
        print(f"  {ok:28s} {n}")
    print("by goal kind x origin:")
    for (gk, ok), n in sorted(c.items()):
        print(f"  {gk:10s} {ok:28s} {n}")


if __name__ == "__main__":
    main()
