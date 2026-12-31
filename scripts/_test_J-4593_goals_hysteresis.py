"""Hermetic test for core/goals_hysteresis (J-4593). No live data."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core import goals_hysteresis as gh, goals
assert "wt_J-4593" in core.__file__
P = {"id": "pursuit:x", "kind": "pursuit", "state": "held"}
assert gh.hold_goal(P, "lapsed", 100.0, force=False) is None
h = gh.hold_goal(P, "lapsed", 100.0, force=True); assert h and h["grace_since"] == 100.0
assert gh.hold_goal(h, "lapsed", 100.0 + 3600, force=True)["grace_since"] == 100.0
assert gh.hold_goal(h, "lapsed", 100.0 + gh.GRACE_S + 1, force=True) is None
assert gh.hold_goal(P, "done", 100.0, force=True) is None
assert gh.hold_goal({"kind": "question"}, "lapsed", 1.0, force=True) is None
# through _merge: flag off ends it, flag on holds it
import os
prev = {"pursuit:x": dict(P, ref={"key": "x"}, first_seen=1.0, states=[], text="t")}
goals._how_ended = lambda old, ctx: ("lapsed", "dormant")
os.environ.pop("GOALS_HYSTERESIS", None)
out, ended, rows = goals._merge(prev, [], 50.0); assert not out and len(ended) == 1
os.environ["GOALS_HYSTERESIS"] = "1"
out, ended, rows = goals._merge(prev, [], 50.0); assert len(out) == 1 and not ended and not rows
print("OK")
