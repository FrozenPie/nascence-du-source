"""Read data/cat_mind_shadow.jsonl: what the cat's rules chose beside what the small model would have chosen.
Read-only. Usage: python scripts/cat_mind_compare.py [ledger path]"""
import collections
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "data" / "cat_mind_shadow.jsonl"
if not path.exists():
    sys.exit(f"no ledger yet: {path}")
rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
ok = [r for r in rows if r.get("model_pick")]
print(f"{len(rows)} decisions, {len(ok)} answered, {sum('error' in r for r in rows)} errors, "
      f"{sum('error' not in r and not r.get('model_pick') for r in rows)} unreadable")
if not ok:
    sys.exit(0)
print(f"agree with rules: {sum(r['agree'] for r in ok)}/{len(ok)}")


def table(label, rs):
    a = collections.Counter(r["rules_pick"] for r in rs)
    m = collections.Counter(r["model_pick"] for r in rs)
    print(f"{label:14s} n={len(rs):4d}  rules {dict(a.most_common())}\n{'':22s}model {dict(m.most_common())}")


table("all", ok)
for label, test in (("hungry", lambda b: b["hunger"] >= 0.6), ("tired", lambda b: b["energy"] < 0.35),
                    ("full of energy", lambda b: b["energy"] > 0.7)):
    some = [r for r in ok if test(r["body"])]
    if some:
        table(label, some)
for phase in ("dawn", "day", "dusk", "night"):
    some = [r for r in ok if r["phase"] == phase]
    if some:
        table(phase, some)
