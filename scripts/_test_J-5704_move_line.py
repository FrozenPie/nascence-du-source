"""J-5704 / P-0111: switch `lane2_coherence_move_line`. No model call, no live store write.
Off: the judge gets the production prompt. On: it gets exactly the W2 wording measured in docs/lab/J-5704_data/.
Run: python scripts/_test_J-5704_move_line.py   (exit 0 = every check passed)"""
import asyncio, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core
assert os.path.abspath(core.__file__).lower().startswith(ROOT.lower()), core.__file__
from core import flow_switch, judge_panel, lane2

SEEN, FAILS = {}, []


async def capture(system, user, key, context="", **kw):
    SEEN.update(system=system, user=user)
    return {"verdict": True, "how": "agreed", "why": "x"}


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def ask(on, factual, place, standpoint):
    flow_switch.on = lambda n: n == "lane2_coherence_move_line" and on
    SEEN.clear()
    asyncio.run(lane2._coherence_check({"notice": "I hear a kingfisher."}, {"factual": factual},
                                       {"world": {"place": place}, "standpoint": standpoint}))
    return SEEN["system"], SEEN["user"]


judge_panel.rule_detail = capture
lane2._judge_off_save = lambda *a, **k: False
F = [{"notice": "I hear a cat.", "place": "study", "standpoint": "at_the_door"}]

off_s, off_u = ask(False, F, "shore", "on_the_rocks")
check("off: production system prompt", off_s.startswith("You judge whether a NEW observation") and "walks around" not in off_s)
check("off: no move line", "SINCE THE LATEST RECORD" not in off_u)
on_s, on_u = ask(True, F, "shore", "on_the_rocks")
check("on: moved wording", on_s == lane2._COHERENCE_SYSMSG_MOVED)
line = "\n\nSINCE THE LATEST RECORD the observer has moved from [study/at_the_door] to [shore/on_the_rocks]."
check("on: move line before NEW OBSERVATION, rest unchanged",
      on_u == off_u.replace("\n\nNEW OBSERVATION: ", line + "\n\nNEW OBSERVATION: "))
_, same_u = ask(True, F, "study", "at_the_door")
check("on: not moved", "the observer has not moved: still [study/at_the_door]." in same_u)
_, unk_u = ask(True, [{"notice": "I hear a cat."}], "study", "at_the_door")
check("on: unknown previous position adds no line", "SINCE THE LATEST RECORD" not in unk_u)

# the wording in core is the wording that was measured
lab = os.path.join(ROOT, "docs", "lab", "J-5704_data", "W1_W2.json")
if os.path.exists(lab):
    check("core wording equals the measured wording",
          json.load(open(lab, encoding="utf-8"))["sys_W1"] == lane2._COHERENCE_SYSMSG_MOVED)
check("switch is registered", "lane2_coherence_move_line" in flow_switch.SWITCHES)
sys.exit(1 if FAILS else 0)
