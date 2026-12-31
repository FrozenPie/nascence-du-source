"""J-6033: attention schema on no-recall-pass cycles. No model, no store writes (switch and hooks are stubbed)."""
import sys
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
assert Path(core.__file__).resolve().parent.parent == TREE, core.__file__

from core import attention_no_pass as anp, flow_switch, urgency_shadow  # noqa: E402

calls = []


class Orch:
    state = object()

    def _compute_attention(self):
        calls.append("compute")


urgency_shadow.observe_attention = lambda s: calls.append("shadow")
fails = 0


def check(cond, name):
    global fails
    fails += 0 if cond else 1
    print(("  [PASS] " if cond else "  [FAIL] ") + name)


flow_switch.on = lambda n: False
check(anp.attempt_attention_without_pass(Orch(), 0) is False and calls == [], "switch off: nothing runs")
flow_switch.on = lambda n: n == "attention_on_skip"
check(anp.attempt_attention_without_pass(Orch(), 2) is False and calls == [], "cycle with passes: nothing runs")
check(anp.attempt_attention_without_pass(Orch(), 0) is True and calls == ["compute", "shadow"], "no pass: once, then shadow")
src = (TREE / "core" / "orchestrator.py").read_text(encoding="utf-8")
check(src.count("attempt_attention_without_pass(self, max_passes)") == 1, "one call in the orchestrator")
check("attention_on_skip" in flow_switch.SWITCHES, "switch registered")
print("FAILS:", fails)
sys.exit(1 if fails else 0)
