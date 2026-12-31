"""Hermetic test for goal_offer.outcome_v2 (J-4430). Pure functions only; no store is read or written."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from core import goal_offer as G   # noqa: E402
assert str(Path(G.__file__).resolve()).startswith(str(Path(__file__).resolve().parent.parent)), G.__file__
F = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: F.append(n)

picks = {"softmax": "a", "uniform": "b", "most_recent": "a", "oldest": "c"}
st = {}
o, pend = G.outcome_v2(st, [], ["a", "b", "c"], picks, 100.0)
check("first pass: nothing resolved, one pending", o["resolved"] == [] and len(pend) == 1)
st = {"pending": pend, "prev_eligible": ["a", "b", "c"]}
o, pend = G.outcome_v2(st, ["a", "zzz"], ["a", "b", "c"], picks, 200.0)
check("acted split by previous eligibility", o["acted_prev_eligible"] == ["a"] and o["acted_not_prev_eligible"] == ["zzz"])
check("hit carried, entry not yet resolved (b, c unhit)", o["resolved"] == [] and len(pend) == 2)
for i in range(G.OUTCOME_WINDOW_PASSES):
    st = {"pending": pend, "prev_eligible": ["a", "b", "c"]}
    o, pend = G.outcome_v2(st, ["b"] if i == 0 else [], ["a", "b", "c"], picks, 300.0 + i)
res = [x for r in [o] for x in r["resolved"]]
check("window expires; stays bounded", len(pend) <= 3 * G.OUTCOME_WINDOW_PASSES)
# the first entry: softmax a hit at pass1, uniform b hit at pass2, oldest c never -> expired with hit softmax/uniform/most_recent
st = {"pending": [{"ts": 1, "eligible": ["a"], "picks": picks, "passes": G.OUTCOME_WINDOW_PASSES - 1, "hit": {"softmax": True}}], "prev_eligible": ["a"]}
o, _ = G.outcome_v2(st, ["b"], [], {k: None for k in picks}, 9.0)
r = o["resolved"][0]
check("expired entry reports per-policy hits", r["hit"]["softmax"] and r["hit"]["uniform"] and not r["hit"]["oldest"])
qs = [{"importance": None, "expectancy": None, "rate_ratio": None, "lp": None, "cost": {"age_h": 5.0}},
      {"importance": 3, "expectancy": None, "rate_ratio": None, "lp": None, "cost": {"age_h": 9.0}}]
c = G._coverage(qs)
check("coverage", c["importance"] == 0.5 and c["age_h"] == 1.0 and c["expectancy"] == 0.0)
check("oldest pick", G._oldest_pick([({"id": "x"}, qs[0]), ({"id": "y"}, qs[1])]) == "y")
rows = [{"outcome_v2": {"resolved": [{"picks": picks, "hit": {"softmax": True}}]}, "coverage": {"n": 2, "softmax_degenerate": True}}]
s = G._stats_v2(rows)
check("stats_v2", s["softmax"] == 1.0 and s["oldest"] == 0.0 and s["softmax_degenerate_share"] == 1.0)
print("FAILS:", F)
sys.exit(1 if F else 0)
