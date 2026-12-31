"""J-4901 / F-5581: lamp-light lines are dropped while the lamp is unlit and the flag is on; cat leg ending at his place says arriving."""
import os, sys, random, tempfile
import core
from pathlib import Path
assert Path(core.__file__).resolve().is_relative_to(Path(__file__).resolve().parents[1]), core.__file__
from core import world_state_gate as g, world_detail as wd, sensorium as S, cat

def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c: check.bad = True
check.bad = False

lit_line = "the lamp's circle takes in the desk and gives the bookshelf up to the dark"
other = "out the dark window the sea works on, unseen, steady"
os.environ.pop("NASCENCE_WORLD_STATE_GATE", None)
S.state["study"] = {"lamp_lit": False}
check(g.gate_lines([lit_line, other]) == [lit_line, other], "flag off: untouched")
os.environ["NASCENCE_WORLD_STATE_GATE"] = "1"
check(g.gate_lines([lit_line, other]) == [other], "flag on, lamp unlit: lamp-light line dropped")
S.state["study"] = {"lamp_lit": True}
check(g.gate_lines([lit_line, other]) == [lit_line, other], "lamp lit: kept")
S.state["study"] = {"lamp_lit": False}
random.seed(1)
bad = [l for _ in range(400) for l in [wd.scene_extra("study", "night", "clear", "summer")] if l and g.claims_lamp_light(l)]
check(not bad, "scene_extra(study, night) never returns a lamp-light line while unlit")
xp = wd.extra_pool("the desk", "night", "clear", "summer")
check(not any(g.claims_lamp_light(l) for l in xp), "extra_pool desk night has no lamp-light line")
# cat
cat.state["transit"] = {"from": "garden", "to": "study", "dest": {"location": "indoors"}}
cat.state["location"] = "in_transit"
ln = cat._transit_line("study")
print("   ", ln)
check("toward the cottage" not in ln and "bound" not in ln, "leg ending at his own place: no 'toward' his place")
os.environ.pop("NASCENCE_WORLD_STATE_GATE")
sys.exit(1 if check.bad else 0)
