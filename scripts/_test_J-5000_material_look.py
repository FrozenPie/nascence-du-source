"""J-5000 / F-5581: a plain look at glass must not use wood vocabulary when NASCENCE_WORLD_STATE_GATE is on."""
import os, sys, types
import core
from pathlib import Path
assert Path(core.__file__).resolve().is_relative_to(Path(__file__).resolve().parents[1]), core.__file__
from core import world_substrate as ws

def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c: check.bad = True
check.bad = False

class Obj: pass
rec = {}
def fake(cls, ps):
    o = Obj(); o.object_class = cls; o.physical_state = ps
    ws.get_object = lambda oid: o
    ws.get_generative_state = lambda oid: dict(ps, structure="unknown", wood_type="unknown")
    ws.record_du_observation = lambda oid, a, f: rec.update(f)
    ws._stamp_last_looked = lambda oid: None
glass = {"bleaching": 0.5, "surface_roughness": 0.2, "frosting": 0.5, "edge_rounding": 0.3}
os.environ.pop("NASCENCE_WORLD_STATE_GATE", None)
fake("sea_glass", glass); rec.clear()
off = ws.describe_and_observe("g1", "look"); off_rec = dict(rec)
print("   off:", off)
check("grain" in off or "bark" in off or "the wood" in off, "flag off: wood wording present (the defect)")
os.environ["NASCENCE_WORLD_STATE_GATE"] = "1"
rec.clear(); on = ws.describe_and_observe("g1", "look")
print("   on :", on)
check("the wood" not in on and "grain" not in on and "bark" not in on, "flag on: glass has no wood wording")
check("grain visibility" not in rec and "bark presence" not in rec and "bark_presence" not in rec and "grain_visibility" not in rec, "flag on: wood-only features not recorded")
fake("driftwood", dict(glass, bark_retention=0.1, surface_roughness=0.5)); rec.clear()
w = ws.describe_and_observe("d1", "look")
os.environ.pop("NASCENCE_WORLD_STATE_GATE")
rec.clear(); w_off = ws.describe_and_observe("d1", "look")
check(w == w_off, "driftwood look identical flag on/off")
sys.exit(1 if check.bad else 0)
