"""J-6316: the world's narrated refusals are not graded as successes. Drives the real hands over throwaway state
(no real store is read or written) and checks what core.procedures makes of each answer."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, r"C:\Users\USER\.claude\skills\job-queue")

import core  # noqa: E402  -- core BEFORE lab_env (F-2423 leak rule)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import procedures as pr, garden as g, study_life as sl, sensorium as sens  # noqa: E402
from core import world_substrate as ws  # noqa: E402
import lab_env  # noqa: E402
from lab_env import isolate  # noqa: E402

# keep the lab sandbox inside the tree under test (lab_env hardcodes C:\Nascence\data\_lab)
lab_env._ROOT = ROOT
lab_env._LAB_ROOT = ROOT / "data" / "_lab"
lab_env._ISOLATE_OUTCOMES_LOG = lab_env._LAB_ROOT / "_isolate_outcomes.jsonl"

# J-6553: the study hand registers its objects in core.world_substrate, which saves. Every path a hand can
# reach is redirected into the lab dir, so nothing under data/ is read or written (D-0179 fence stays as it is).
_iso = isolate(db="empty", also=[
    (pr, ["_F", "_LOG", "_REFUSAL_KIND_SHADOW_LOG"]),
    (ws, ["_SUBSTRATE_F", "_SUBSTRATE_LOG", "_LAST_LOOKED_F"]),
    (sl, ["_LEDGER", "_EVENTS", "_FLAGS"]),
    (g, ["_F", "_LEDGER", "_EVENTS"]),
    (sens, ["_STATE_F"]),
])
_iso.__enter__()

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
# J-6553: since J-6538 (935fef91) the plain dry/not-brought sentences are tagged "precond" in the live
# REFUSAL_KINDS (tag only); before that they fell through to "unknown". The grading checked here is unchanged.


def check(name, fam, ans, kind):
    got = pr.is_refusal(ans)
    row = pr.observe_hand(fam, ans, "study") if got else None
    ok = got and pr.refusal_kind(ans) == kind and row and row["successes"] == 0 and row["failures"] == 0 and row["rung"] == "occurred"
    if not ok:
        fails.append(name)
    print("ok  " if ok else "FAIL", name, "|", ans)


def garden_state(barrel, moisture):
    GS.clear(); GS.update(barrel=barrel, moisture=moisture, items={"watering_can": {"carried": True}})


garden_state(0.0, 0.2); check("dry barrel", "water", g.water(""), "precond")
garden_state(0.9, 0.95); check("soil already wet", "water", g.water(""), "already")
garden_state(0.0, 0.5)
SS.clear(); SS.update(items={"water_pail": {"carried": True}}, water=0.0)
check("pail at dry barrel", "water_fill", sl.fill_pail_at_barrel(), "unknown")  # "It is dry." has no live pattern yet
SS.clear(); SS.update(items={"water_pail": {}}, water=0.0)
check("pail not brought to spring", "water_fill", sl.fill_pail_at_spring(), "precond")
for name, will, state, kind in [
    ("dry lamp", "lamp_light", {"matches": 3, "lamp_oil": 0.0, "lamp_lit": False}, "precond"),
    ("dry lamp, no matches", "lamp_light", {"matches": 0, "lamp_oil": 0.0, "lamp_lit": False}, "precond"),
    ("no matches", "lamp_light", {"matches": 0, "lamp_oil": 0.5, "lamp_lit": False}, "precond"),
    ("dry lantern", "lantern_light", {"matches": 3, "lantern_oil": 0.0, "lantern_lit": False}, "precond"),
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

_iso.__exit__(None, None, None)
print("FAILED: " + ", ".join(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
