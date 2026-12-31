"""
_test_J6203_salience_retired.py -- J-6203 (D-0682 as amended by D-1509 b): switch `salience_retired`.

Run from a WORKTREE:  python scripts/_test_J6203_salience_retired.py

No live store, no model. The flow switch file and the shadow log are pointed at a tempdir.
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402  (import core FIRST -- live-store safety rule)
from core import flow_switch, schema as S, urgency_deterministic as UD, urgency_shadow as US  # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(TREE), f"core resolved outside tree under test: {core.__file__}"
TMP = Path(tempfile.mkdtemp(prefix="J6203_"))
flow_switch._SWITCH_F = TMP / "flow_switches.json"
US._LOG = TMP / "training" / "urgency_shadow.jsonl"
os.environ.pop("NASCENCE_FLOW_SALIENCE_RETIRED", None)
_fails = 0


def check(ok: bool, msg: str) -> None:
    global _fails
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        _fails += 1


def flip(on: bool) -> None:
    flow_switch._SWITCH_F.write_text(json.dumps({"salience_retired": on}), encoding="utf-8")
    flow_switch._reset_cache()


def mk(input_type="human", raw="hello there", cycle_id="c1"):
    st = S.CognitiveState(spirit_name="t", axiom="a")
    st.cycle_id, st.input_type, st.raw_input = cycle_id, input_type, raw
    st.perception = SimpleNamespace(entities=["river", "gate"], context_type="x", summary="y")
    return st


class Node:
    calls = 0

    async def run(self, state):
        Node.calls += 1
        state.salience = S.SalienceOutput(urgency=0.33, focus=["model"], interrupt=False, reasoning="model said")
        return True


def step(st):
    asyncio.run(UD.attempt_salience(SimpleNamespace(state=st, nodes={"salience": Node()})))
    return st


check("salience_retired" in flow_switch.SWITCHES, "switch is registered")
check(not flow_switch.on("salience_retired"), "switch is off by default")
st = step(mk())
check(Node.calls == 1 and st.salience.urgency == 0.33, "off: the node is asked, its output stands")

from nodes.executive_node import ExecutiveNode  # noqa: E402
check("Salience: urgency is" in ExecutiveNode()._build_prompt(st), "off: the Executive prompt has its Salience line")

flip(True)
Node.calls = 0
from core.error_pathway import detect_human_correction  # noqa: E402
st = step(mk())
check(Node.calls == 0, "on: the node is not asked")
check(st.salience.urgency == 0.2 and st.salience.focus == ["river", "gate"], "on: human base 0.2, focus = entities")
check(not st.salience.interrupt and not st.interrupt_requested, "on: no interrupt for a plain message")
check(step(mk("internal", "a quiet thought")).salience.urgency == 0.15, "on: internal base 0.15")
tp = step(mk("internal", "I must do this immediately"))
check(tp.salience.urgency == 0.7 and not tp.interrupt_requested, "on: time pressure 0.7, not above the interrupt line")
fix = "no, that's wrong, I never said that. Answer right now"
if detect_human_correction(fix):
    pr = step(mk("human", fix))
    check(pr.salience.urgency == 0.9 and pr.interrupt_requested and pr.interrupt_source == "salience",
          "on: time pressure + correction = 0.9 and interrupts, as the node would")
else:
    check(False, "fixture: the correction phrase was not detected")
prompt = ExecutiveNode()._build_prompt(step(mk()))
check("Salience: urgency" not in prompt and "Perception: y" in prompt, "on: the Executive prompt loses only that line")

Node.calls = 0
_real = UD.salience_from_rule
UD.salience_from_rule = lambda s: (_ for _ in ()).throw(RuntimeError("boom"))
st = step(mk())
UD.salience_from_rule = _real
check(Node.calls == 1 and st.salience.urgency == 0.33, "a failing rule falls back to the node")

# the shadow keeps the consumers' values after a flip, marked, and the reader keeps them out of the model arm
st = step(mk(cycle_id="c-flip"))
st.climate = None
US.observe_climate(st)
US.observe_somatic(st, urgency=st.salience.urgency, arousal=0.3, prev_tension=0.0)
flip(False)
st = step(mk(cycle_id="c-model"))
st.climate = None
US.observe_climate(st)
US.observe_somatic(st, urgency=st.salience.urgency, arousal=0.3, prev_tension=0.0)
rows = [json.loads(l) for l in US._LOG.read_text(encoding="utf-8").splitlines()]
check([r["model"]["retired"] for r in rows] == [True, False], "shadow rows carry model.retired")
check(rows[1]["det"]["urgency"] == 0.2, "shadow det arm uses the ruled human base")
spec = importlib.util.spec_from_file_location("usum", TREE / "scripts" / "urgency_shadow_summary.py")
usum = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usum)
s = usum.summarize(rows)
check(s["after_flip"]["human"]["n"] == 1 and s["by_type"]["human"]["n"] == 1, "reader reports after-flip rows apart")

print("FAILED" if _fails else "ALL PASS", _fails)
sys.exit(1 if _fails else 0)
