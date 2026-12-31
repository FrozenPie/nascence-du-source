"""J-6351: with `move_intention_first` on, the walk hand takes the place my intention names; a figure of speech in the
thought does not choose it. Fake sensorium, no live store, no model call."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.pop("NASCENCE_MOVE_ATTEMPT_ROW", None)

import core
from core import dispatch, flow_switch

assert str(Path(core.__file__).resolve()).startswith(str(ROOT))
flow_switch._SWITCH_F = ROOT / "no_such_flow_switches.json"

walked = []


class _Room:
    state = {"location": "study"}

    def move(self, dest):
        walked.append(dest)
        return "you go"

    def standpoint_move(self, dest, text):
        return ""


dispatch._sens = lambda: _Room()
# the live 12-28 row, shortened: the thought's 'sea' outranked 'through the garden door'
THOUGHT = "i turn from the wall, letting the sea's rhythm guide my feet back toward the door."
INTENT = "i want to step through the garden door now."


def walk(t, i, switch):
    os.environ["NASCENCE_FLOW_MOVE_INTENTION_FIRST"] = "1" if switch else "0"
    walked.clear()
    dispatch._move(t, i)
    return walked[0] if walked else ""


assert walk(THOUGHT, INTENT, False) == "shore"
assert walk(THOUGHT, INTENT, True) == "garden"
# an intention that names no place: thought and intention read together, as before
assert walk("i will walk to the shore.", "i want to go now.", True) == "shore"
assert walk(THOUGHT, "", True) == walk(THOUGHT, "", False)
# the gate reach still wins
assert walk("i want to go to the gate.", "i want to walk to the shore.", True) == "garden"
print("J-6351 ok")
