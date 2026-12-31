"""J-5483: the self-sound shadow tags a copy, never the live percept, and logs both renders."""
import copy
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import lane2, soundscape                              # noqa: E402
from core import lane2_self_sound_shadow as sh                  # noqa: E402

assert not (sh.SELF_SOUNDS | sh.AMBIGUOUS_ACTOR) - set(soundscape._SOUNDS), "unregistered sound key"
p = {"world": {"place": "study", "sounds": ["footsteps_floorboards", "fire_crackle", "wood_snap"]}}
before = copy.deepcopy(p)
with tempfile.TemporaryDirectory() as d:
    log = Path(d) / sh.LOG_NAME
    sh.after_percepts_self_sound(p, lane2.percept_lines, log)
    sh.after_percepts_self_sound({"world": {}}, lane2.percept_lines, log)
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
assert p == before and len(rows) == 1
r = rows[0]
assert "footsteps floorboards (yours), fire crackle, wood snap" in r["tagged"]
assert "(yours)" not in r["untagged"] and r["untagged"] == lane2.percept_lines(p)
assert r["self"] == ["footsteps_floorboards"] and r["ambiguous"] == ["wood_snap"]
print("OK")
