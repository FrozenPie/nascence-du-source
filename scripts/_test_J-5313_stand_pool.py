"""J-5313: the shadow pick pool leaves stand goals out; the live offer's eligibility() is unchanged."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import goal_offer as G

G.GOAL_OFFER_SHADOW = True
G._judged_advances = lambda: {}
G._family_rates = lambda: {}
G._recent_progress = lambda now: {}
G._anchor_offers = lambda since, now: []

goals = [{"id": "stand:a", "kind": "stand", "state": "held", "text": "a", "born": 0, "ref": {"key": "a"}},
         {"id": "want:b", "kind": "want", "state": "held", "text": "b", "born": 0, "ref": {"key": "b"}}]
old = {"standing": "stand:a", "prev_eligible": ["stand:a"], "pending": [{"picks": {"uniform": "stand:a"}}]}
row, st = G.shadow_pass(goals, [], 100.0, old)

assert row["eligible"] == ["want:b"] and row["excluded_stands"] == ["stand:a"] and row["pool"] == G.POOL
assert row["challenger"]["standing_rule"] == "want:b" and not row["outcome_v2"]["resolved"]
assert all(p["picks"]["uniform"] == "want:b" for p in st["pending"]) and st["pool"] == G.POOL
assert G.eligibility(goals[0])[0] is True
assert G._stats_v2([{"outcome_v2": {"resolved": []}}, row])["rows_v2"] == 1
row2, _ = G.shadow_pass(goals[:1], [], 200.0, st)
assert row2["eligible"] == [] and "softmax" not in row2["policies"]
print("PASS")
