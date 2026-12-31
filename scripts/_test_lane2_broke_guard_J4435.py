"""J-4435: _judge_prior with a stubbed panel. Guard off -> broke stays; guard on -> overcall becomes unsettled, true broke stays."""
import sys, pathlib, asyncio
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import core
from core import lane2, judge_panel
assert str(pathlib.Path(core.__file__).resolve()).startswith(str(pathlib.Path(__file__).resolve().parents[1]))
async def fake(sysmsg, usr, key, **kw):
    return {"verdict": key == "contradicted", "how": "agreed", "why": "x"}
judge_panel.rule_detail = fake
P = {"world": {"sounds": ["morepork_call"], "sun_az": 17.0}}
async def run(exp):
    return (await lane2._judge_prior(exp, P))
for flag in (False, True):
    lane2.JUDGE_BROKE_GUARD = flag
    a = asyncio.run(run("I expect to hear a cricket night call in about an hour."))
    b = asyncio.run(run("Within the hour, the sun will be at 76 degrees."))
    print(flag, a["verdict"], a.get("broke_guard"), b["verdict"])
    assert a["verdict"] == ("unsettled" if flag else "broke") and b["verdict"] == "broke"
print("OK")
