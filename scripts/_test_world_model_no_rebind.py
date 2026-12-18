"""J-5075 (F-5827): world_model.read_world() must not reload a populated sensorium state.

Hermetic: sensorium._load is replaced by a counter, so no state file is read or written.
Run from the tree under test:  python scripts/_test_world_model_no_rebind.py
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import core  # noqa: E402

assert os.path.abspath(core.__file__).startswith(ROOT), f"core loaded from {core.__file__}, not {ROOT}"

from core import sensorium as sn  # noqa: E402
from core import world_model as wm  # noqa: E402

calls = []


def _fake_load():
    calls.append(1)
    sn.state = {"weather": "from disk", "fire": "out"}


sn._load = _fake_load

# 1. Populated state: no reload, same dict object, the in-memory key survives.
live = {"weather": "rain", "fire": "lit", "asleep": True, "probe_j5075": 1}
sn.state = live
world = wm.read_world()
assert calls == [], "read_world reloaded a populated state"
assert sn.state is live, "sensorium.state was rebound"
assert sn.state.get("probe_j5075") == 1 and sn.state.get("asleep") is True
assert world and world.get("weather") == "rain" and world.get("fire") == "lit", world

# 2. Empty state: it still loads once, as before.
sn.state = {}
world = wm.read_world()
assert calls == [1], f"expected one load on empty state, got {len(calls)}"
assert world and world.get("weather") == "from disk", world

print("OK: read_world leaves a populated sensorium state alone and still loads an empty one")
