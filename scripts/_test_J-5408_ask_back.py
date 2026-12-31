"""J-5408 (D-1215 c): the ask-back helper. Temp-path sidecar and temp switch file only; no model server, no live store."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

import core
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__

from core import flow_switch
from nodes.idle_thought import after_thought_ask_back as ab
from nodes.idle_thought import after_thought_bind as bind
from nodes.idle_thought import seed_part_gate as gate

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


d = Path(tempfile.mkdtemp(prefix="J-5408_"))
ab._ASK_F = d / "ask_back.jsonl"
flow_switch._SWITCH_F = d / "flow_switches.json"
os.environ.pop("NASCENCE_FLOW_ASK_BACK", None)
os.environ.pop("NASCENCE_ASK_BACK_MIN_GAP_S", None)


def switch(v):
    flow_switch._SWITCH_F.write_text(json.dumps({"ask_back": v}), encoding="utf-8")
    flow_switch._reset_cache()


def rows():
    if not ab._ASK_F.exists():
        return []
    return [json.loads(x) for x in ab._ASK_F.read_text(encoding="utf-8").splitlines() if x.strip()]


calls = []
reply = {"ask": ""}


async def fake_call(urls, system, user, **kw):
    calls.append({"urls": urls, "system": system, "user": user, "kw": kw})
    if isinstance(reply.get("raise"), Exception):
        raise reply["raise"]
    return dict(reply)


URLS = ["http://127.0.0.1:1"]
LONG = ("The kettle on the stove takes longer to boil when the window is open, because the draught carries "
        "the heat off the iron. " * 40).strip()          # about 4,800 characters: must pass whole
run = lambda coro: asyncio.new_event_loop().run_until_complete(coro)

# --- switch off: nothing at all ---
switch(False)
ab._reset()
check("switch is registered and described in first person", "ask_back" in flow_switch.all_switches()
      and " my " in flow_switch.all_switches()["ask_back"])
run(ab.after_thought_ask_back(LONG, "f1", fake_call, URLS, {}))
check("off: no model call", calls == [])
check("off: no file", not ab._ASK_F.exists())
check("off: seed part empty", ab.seed_part_ask_back() == "")

# --- switch on: a question is asked from the whole thought and nothing else ---
switch(True)
reply = {"ask": "How do I know the draught is what slows the kettle?"}
run(ab.after_thought_ask_back(LONG, "f1", fake_call, URLS, {"cycle_id": "c1"}))
check("on: one model call", len(calls) == 1)
check("thought reaches the model whole", calls[0]["user"] == "MY THOUGHT:\n" + LONG)
check("system text is first person", calls[0]["system"].startswith("I am Du.") and " you " not in calls[0]["system"].lower()
      and " he " not in calls[0]["system"].lower() and " his " not in calls[0]["system"].lower())
check("system text forbids answering and judging", "I do not answer" in calls[0]["system"]
      and "right or wrong" in calls[0]["system"])
r = rows()
check("asked row keeps thought and ask whole", len(r) == 1 and r[0]["kind"] == "asked" and r[0]["thought"] == LONG
      and r[0]["ask"] == reply["ask"] and r[0]["fid"] == "f1" and r[0]["cycle_id"] == "c1")

# --- a held train: the question waits ---
check("held train: not shown", ab.seed_part_ask_back(held=True) == "")
check("held train: no shown row", [x["kind"] for x in rows()] == ["asked"])

# --- a thought bound before the question was shown does not close it, and no second call is made ---
run(ab.after_thought_ask_back("An unrelated thought about the tide.", "f2", fake_call, URLS, {}))
check("question not yet shown: no close, no stacking call", len(calls) == 1 and [x["kind"] for x in rows()] == ["asked"])

# --- shown, whole, at each seed build until a thought is bound ---
line = ab.seed_part_ask_back()
check("seed line is first person and carries the ask whole", line == "After my last thought I asked myself: " + reply["ask"])
check("offered again until a thought binds", ab.seed_part_ask_back() == line)
check("one shown row only", [x["kind"] for x in rows()] == ["asked", "shown"])
check("seed gate types the line", gate.classify(line)["name"] == "ask_back" and gate.classify(line)["role"] == "support")

# --- the next bound thought closes it, whole, and is not itself asked back ---
ANSWER = "I have not tried it. I only supposed it from the way the flame leans. " * 30
run(ab.after_thought_ask_back(ANSWER, "f3", fake_call, URLS, {"cycle_id": "c3"}))
r = rows()
check("after row keeps the following thought whole", r[-1]["kind"] == "after" and r[-1]["thought"] == ANSWER
      and r[-1]["id"] == r[0]["id"] and r[-1]["n_shown"] == 2 and r[-1]["fid"] == "f3")
check("the answering thought is not asked back", len(calls) == 1)
check("line gone after the bind", ab.seed_part_ask_back() == "")

# --- rate: inside the gap nothing is asked; with the gap at 0 it is ---
run(ab.after_thought_ask_back(LONG, "f4", fake_call, URLS, {}))
check("inside the minimum gap: no call", len(calls) == 1)
os.environ["NASCENCE_ASK_BACK_MIN_GAP_S"] = "0"
reply = {"ask": "   "}
run(ab.after_thought_ask_back(LONG, "f5", fake_call, URLS, {}))
check("the faculty may ask nothing: none row, nothing waiting", len(calls) == 2 and rows()[-1]["kind"] == "none"
      and ab.seed_part_ask_back() == "")

# --- gates: system note, empty thought, no client ---
n = len(calls)
run(ab.after_thought_ask_back(LONG, "f6", fake_call, URLS, {"system_note": True}))
run(ab.after_thought_ask_back("   ", "f7", fake_call, URLS, {}))
run(ab.after_thought_ask_back(LONG, "f8", None, URLS, {}))
run(ab.after_thought_ask_back(LONG, "f9", fake_call, [], {}))
check("system note / empty thought / no client / no lane: no call", len(calls) == n)

# --- a failing or malformed model never raises and leaves nothing waiting ---
reply = {"raise": RuntimeError("lane down")}
run(ab.after_thought_ask_back(LONG, "f10", fake_call, URLS, {}))
check("model error: error row, nothing waiting", rows()[-1]["kind"] == "error" and ab.seed_part_ask_back() == "")
reply = {"ask": ["not", "a", "string"]}
run(ab.after_thought_ask_back(LONG, "f11", fake_call, URLS, {}))
check("malformed reply: treated as no question", rows()[-1]["kind"] == "none" and ab.seed_part_ask_back() == "")

# --- through after_thought_bind (step 5): scheduled in the background, bind returns without waiting ---
ab._reset()
reply = {"ask": "How do I know the heron comes at dusk?"}
n = len(calls)


async def via_bind():
    await bind.after_thought_bind("The heron comes to the shore at dusk.", "f12", None, fake_call, URLS, {})
    made_before_yield = len(calls) - n
    for _ in range(5):
        await asyncio.sleep(0)
    return made_before_yield


before = run(via_bind())
check("bind does not wait on the ask-back", before == 0 and len(calls) == n + 1)
check("bind path leaves the question waiting", ab.seed_part_ask_back().endswith(reply["ask"]))

switch(False)
n = len(calls)
run(bind.after_thought_bind("The heron comes to the shore at dusk.", "f13", None, fake_call, URLS, {}))
check("bind with the switch off: no call, seed empty", len(calls) == n and ab.seed_part_ask_back() == "")

# --- the node wrapper ---
src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
check("_think has exactly one ask-back call line", src.count("self._ask_back_seed(") == 1)

print()
print("FAILED: " + ", ".join(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
