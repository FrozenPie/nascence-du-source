"""J-6316: the world's narrated refusals are not graded as successes. Drives the real hands over throwaway state
(no real store is read or written) and checks what core.procedures makes of each answer."""
import sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import procedures as pr, garden as g, study_life as sl, sensorium as sens

tmp = Path(tempfile.mkdtemp())
pr._F, pr._LOG, pr._REFUSAL_KIND_SHADOW_LOG = tmp / "p.json", tmp / "p.jsonl", tmp / "k.jsonl"

GS = {}
SS = {}
g._load = lambda: GS
g._save = lambda *a, **k: None
g._log = lambda *a, **k: None
g._cross = lambda *a, **k: None
g._where = lambda: "garden"
sl._st = lambda: SS
sl._log = lambda *a, **k: None
sl._cross = lambda *a, **k: None
sens._cross = lambda *a, **k: None
sl._wills_study = lambda t, key: key == WILL[0]
sl._need_here = lambda st, key: True
WILL = [""]

fails = []


def check(name, fam, ans, kind):
    got = pr.is_refusal(ans)
    row = pr.observe_hand(fam, ans, "study") if got else None
    ok = got and pr.refusal_kind(ans) == kind and row and row["successes"] == 0 and row["failures"] == 0 and row["rung"] == "occurred"
    if not ok:
        fails.append(name)
    print("ok  " if ok else "FAIL", name, "|", ans)


def garden_state(barrel, moisture):
    GS.clear(); GS.update(barrel=barrel, moisture=moisture, items={"watering_can": {"carried": True}})


garden_state(0.0, 0.2); check("dry barrel", "water", g.water(""), "unknown")
garden_state(0.9, 0.95); check("soil already wet", "water", g.water(""), "already")
garden_state(0.0, 0.5)
SS.clear(); SS.update(items={"water_pail": {"carried": True}}, water=0.0)
check("pail at dry barrel", "water_fill", sl.fill_pail_at_barrel(), "unknown")
SS.clear(); SS.update(items={"water_pail": {}}, water=0.0)
check("pail not brought to spring", "water_fill", sl.fill_pail_at_spring(), "unknown")
for name, will, state, kind in [
    ("dry lamp", "lamp_light", {"matches": 3, "lamp_oil": 0.0, "lamp_lit": False}, "unknown"),
    ("dry lamp, no matches", "lamp_light", {"matches": 0, "lamp_oil": 0.0, "lamp_lit": False}, "precond"),
    ("no matches", "lamp_light", {"matches": 0, "lamp_oil": 0.5, "lamp_lit": False}, "precond"),
    ("dry lantern", "lantern_light", {"matches": 3, "lantern_oil": 0.0, "lantern_lit": False}, "unknown"),
    ("no lamp oil left", "lamp_fill", {"oil_tin": 0.0, "can_oil": 0.0}, "precond"),
]:
    SS.clear(); SS.update(state, items={"lantern": {"carried": True}, "oil_can": {"carried": True}}, wick=0.8)
    WILL[0] = will
    ans = sl.act("light", "lamp", family="lamp")
    if ans is None:
        fails.append(name); print("FAIL", name, "| hand returned None")
    else:
        check(name, "lamp", ans, "already" if "already" in ans else kind)

# the successes stay successes
for fine in ["You fill the can at the barrel and water the bed; the soil drinks it in.",
             "You fill the pail at the barrel, the water cold and clean, and carry it up, slopping, to the study.",
             "You strike a match and light the lamp; the glass chimney goes down over the flame and the light pools on the desk.",
             "You hold the pail under the pipe in the bank where the spring comes out, cold enough to ache, until it brims. It is heavy going back up."]:
    if pr.is_refusal(fine):
        fails.append("success read as refusal"); print("FAIL", fine)

print("FAILED: " + ", ".join(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
