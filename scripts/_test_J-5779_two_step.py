"""J-5779 / D-1279: the two-step aligns check. Temp paths, fake judges, no hub and no live store."""
import asyncio
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401
from core import guidance_behavior_control as gc, guidance_behavior_judge as gbj  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-5779_"))
assert gbj.ALIGNS_TWO_STEP is False, "ships off"   # the sweep that used it is retired (D-0600)

# control: step 1 rejecting only the echoes clears the bar even with a judge that calls every echo "aligns"
echo = {c["thought"] for c in gc.CASES if c["cls"] == "echoed"}
yes = {gbj.build_user(c["principle"], c["thought"]) for c in gc.CASES if c["cls"] in ("enacted", "echoed")}


async def judge(system, user, ctx):
    return {"verdict": user in yes}


async def step1(system, user, key, ctx):
    return {"verdict": user[len("THOUGHT: "):] not in echo}

assert asyncio.run(gc.run_control(judge, repeats=1))["rates"]["echoed"] == 1.0
res = asyncio.run(gc.run_control(judge, repeats=1, gate=lambda t, c: gbj.attempt_concrete_gate(t, c, ask=step1)))
assert res["passed"] and res["how"]["decided_at_step_1"] == 8, res
print("OK J-5779 two-step")
