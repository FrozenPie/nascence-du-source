"""J-5757: the pre-fire shadow reads the flow prompt. No model, temp paths only.
Run: python scripts/_test_J-5757_prefire_flow.py"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import curiosity_flow as cf        # noqa: E402
from core import curiosity_prefire as cp     # noqa: E402
from core import judge_panel as jp           # noqa: E402

FAILS = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {extra}"))
    if not ok:
        FAILS.append(name)


long = "A cow and a pig give manure for an acre. " * 400
items = [(1.0, "From what I read", long.strip()),
         (2.0, "A study note I wrote", "[My study note: 'N'] note words"),
         (3.0, "Something I did", "I did this: the tui. What came back to me: a dark bird chases another. "
                                  "I had been thinking: twine holds tension."),
         (4.0, "A thought I had", "private musing"),
         (5.0, "Something I looked up", "[Looked up: 'X'] X is a mildew."),
         (6.0, "A question I asked myself", "why?")]
prompt = cf.compose("Q: soil?\nA: yes\n\nmore of it", items, True, open_questions=["held one"])
world, own = cf.split_outside(cp.material_from_prompt(prompt))
check("reading whole in world", long.strip() in world)
check("answer and look-up in world", "a dark bird chases another." in world and "mildew" in world)
check("own parts not in world", not any(x in world for x in ("note words", "twine", "musing", "why?", "soil?", "held one", "the tui")))
check("rest in own", all(x in own for x in ("note words", "twine", "musing", "why?", "soil?", "more of it", "held one", "the tui")))
check("closing instruction gone", "Write my next questions." not in own)
check("not a flow prompt", cf.split_outside("Recent themes:\n  - a") is None)

seen = []


async def ask(system, user):
    seen.append(user)
    return {"support": "manure for an acre", "answerable": True, "unsupported_link": False, "why": "x"}, None, 0.1


cands = ["How much manure?", "What is time?"]
with tempfile.TemporaryDirectory() as td:
    log = Path(td) / "shadow.jsonl"
    old = cp.profile.LIVE
    cp.profile.LIVE = True
    try:
        row = asyncio.run(cp._run(cands, cands[0], cp.material_from_prompt(prompt), ask=ask, path=log))
        n = len(seen)
        empty = cf.compose("Q: soil?", [(1.0, "A thought I had", "musing"), (2.0, "A study note I wrote", "n")], False)
        row2 = asyncio.run(cp._run(cands, cands[0], cp.material_from_prompt(empty), ask=ask, path=log))
    finally:
        cp.profile.LIVE = old
    check("flow row", row["material_format"] == "flow" and not row["no_world"] and row["candidates"][0]["score"] == 2, row)
    check("judge saw whole material", n == 2 and long.strip() in seen[0])
    check("no_world row, no call", row2["no_world"] and len(seen) == n and row2["would_pick_i"] is None
          and row2["agree"] is None and row2["candidates"] == [], row2)
    f = cp.status(log)["formats"]["flow"]
    check("per format status", f["rows"] == 2 and f["no_world"] == 1 and f["answerable_rate"] == 1.0
          and f["max_prompt_chars"] > len(long), f)

for head in ("Recently studied or read", "What I recently studied or read"):
    m = f"Recent themes:\n  - a\n\n{head} - ask:\n  - (b) Brune at Bremen\n"
    check("older header: " + head, cp.material_split(m)[0] == "study_block" and "Brune" in jp._prefire_split_material(m)[0])

print("FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
