"""Test for nodes/idle_thought/after_thought_act_verdict.py. No model, no live store: the call and the percept are
stubbed and the log points at a temp directory."""
import asyncio
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import wandering, dispatch                                  # noqa: E402
from nodes.idle_thought import after_thought_act_verdict as av        # noqa: E402

seen, prompts = [], []
wandering.perceive = lambda text, **kw: seen.append(text)


async def fake(urls, system, user, **kw):
    prompts.append(user)
    return {"worked": "No", "sure": "fairly sure", "why": "The barrel was empty."}


async def main():
    av._LOG = Path(tempfile.mkdtemp()) / "act_verdicts.jsonl"
    long = "I will water the beds. " * 200
    row = await av.judge_one(long, "water", "The barrel is dry.", "c1", call_node_json=fake)
    assert row and row["worked"] == "no" and row["earlier_shown"] == 0
    assert long in prompts[0] and "How I judged" not in prompts[0], "thought whole, no past on the first ask"
    assert seen == ["I asked myself whether that worked. I judge that it did not work, and I am fairly sure of that. "
                    "The barrel was empty."], seen
    row2 = await av.judge_one("again", "water", "The barrel is dry.", "c2", call_node_json=fake)
    assert row2["earlier_shown"] == 1 and "How I judged this kind of act before:" in prompts[1]
    assert "I am fairly sure of that. The barrel was empty." in prompts[1]

    async def junk(*a, **k):
        return {"worked": "perhaps"}
    assert await av.judge_one("x", "water", "y", call_node_json=junk) is None and len(seen) == 2

    world = next(f for f, h in dispatch._BY_FAMILY.items() if h.world and f not in av.NOT_ASKED)
    started = []

    async def note(*a, **k):
        started.append(a[1])
    av.judge_one = note
    n = av.after_thought_act_verdict("t", [(world, "done"), ("look", "a wall"), ("intention", "I could not."),
                                          (world, "")], "c3")
    await asyncio.sleep(0)
    assert n == 1 and started == [world], (n, started)
    av.enabled = lambda: False
    assert av.after_thought_act_verdict("t", [(world, "done")]) == 0
    print("PASS act_verdict")


asyncio.run(main())
