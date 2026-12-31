"""J-5550: the softmax-vs-uniform gate is read only on non-degenerate passes; hermetic, no stores touched."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import goal_offer as G


def row(deg, acted=()):
    return {"outcome_v2": {"resolved": []}, "pool": G.POOL, "eligible": ["a", "b"],
            "policies": {"softmax": {"p": {"a": 0.8, "b": 0.2}}}, "coverage": {"softmax_degenerate": deg},
            "actual": {"acted_on": list(acted)}}


w = G.OUTCOME_WINDOW_PASSES
out = G._stats_nondegenerate([row(False)] + [row(True, ["a", "z"]) for _ in range(w)])
assert out["n"] == 1 and out["softmax"] == 0.8 and out["uniform"] == 0.5 and out["diff"] == 0.3
assert out["acted_outside_eligible_share"] == 0.5 and out["diff_90"] is None
assert G._stats_nondegenerate([row(True, ["a"]) for _ in range(3 * w)])["n"] == 0
many = G._stats_nondegenerate([row(False, ["a"]) for _ in range(5 * w)])
assert many["n"] == 4 * w and many["diff_90"] == [0.3, 0.3]
assert G._stats_nondegenerate([])["n"] == 0
print("PASS")
