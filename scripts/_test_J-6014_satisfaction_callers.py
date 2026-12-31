"""J-6014 offline test: intention_formed and curiosity_fired get callers behind flow switch satisfaction_callers.
Temp stores only, no model, no network."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
from core import curiosity_prefire, flow_switch, intentions, satisfaction, world_displacement  # noqa: E402
from core.orchestrator import Orchestrator  # noqa: E402
from nodes.idle_thought import seed_part_lingering_question  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="x_J-6014_"))
satisfaction._LOG, satisfaction._STATE = TMP / "sat.jsonl", TMP / "sat_state.json"
intentions._DATA, intentions._F, intentions._LOG = TMP, TMP / "int.json", TMP / "int.jsonl"
flow_switch._SWITCH_F = TMP / "flow_switches.json"
world_displacement.choose = lambda qs, **k: qs[0]
curiosity_prefire.shadow_spawn = lambda *a, **k: False
seed_part_lingering_question.mark_cycled = lambda q: None


def rows():
    if not satisfaction._LOG.exists():
        return []
    return [(r["event"], r["kind"], r["target"]) for r in map(json.loads, satisfaction._LOG.read_text("utf-8").splitlines())]


def ignite():
    async def ok(state):
        return True

    async def run_cycle(q, input_type=""):
        ran.append(q)

    ran = []
    stub = SimpleNamespace(_cycle_active=False, nodes={"curiosity": SimpleNamespace(run=ok)}, run_cycle=run_cycle,
                           state=SimpleNamespace(background_curiosities=["why does the tide turn back"]))
    asyncio.run(Orchestrator._on_dissonance_ignition(stub, "novelty", None))
    assert ran == ["why does the tide turn back"], ran


def switch(value):
    os.environ["NASCENCE_FLOW_SATISFACTION_CALLERS"] = value
    flow_switch._reset_cache()


assert "satisfaction_callers" in flow_switch.SWITCHES
switch("0")
intentions.stage("lamp", "the lamp", "I will light it", "busy:fire")
ignite()
assert rows() == [], rows()

switch("1")
intentions.stage("book", "the book", "I will read it", "busy:fire")
intentions.stage("book", "the book", "I will read it", "busy:fire")   # renewal: no second row
ignite()
assert rows() == [("intention_formed", "wanting", "book"), ("curiosity_fired", "wanting", "novelty")], rows()
print("ALL OK")
