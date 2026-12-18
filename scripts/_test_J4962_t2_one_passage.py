"""
Proof for J-4962: the T2 world-fed synthesis prompt (nodes/subconscious_node.py _t2_synthesise, P-0053) quotes ONE whole
world passage per call (T2_ONE_PASSAGE_ON), rotating newest-first through the J-2978 `t2_world_used` state key; False
restores the six-passage prompt exactly.

No model, no Ollama, no live data/: the node is built with __new__ and an in-memory state, recent_world_material /
get_shadow_event_texts / call_node_json are stubbed. The stub returns an empty observation, so _t2_synthesise returns
before it writes data/t2_form.jsonl or the archive.

  python scripts/_test_J4962_t2_one_passage.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402,F401  (core BEFORE anything lab-ish)
from core.memory import store as store_mod  # noqa: E402
import nodes.subconscious_node as sn  # noqa: E402

ok = True


def check(name, cond, extra=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(extra)) if extra else ""))
    ok = ok and bool(cond)


# Eight world fragments, newest first, each about 2,000 chars with a distinctive head and tail marker.
NOW = time.time()
ROWS = [{"content": f"[From 'Book {i}'] HEAD{i} " + ("lorem ipsum dolor sit amet " * 75) + f" TAIL{i}",
         "origin": ("study", "reading", "research")[i % 3], "ts": NOW - i * 100} for i in range(8)]

calls: list[dict] = []
asked_limits: list[int] = []


async def fake_call(urls, system_prompt, user_prompt, **kw):
    calls.append({"system": system_prompt, "user": user_prompt})
    return {"observation": "", "pattern_label": "x"}  # empty -> _t2_synthesise returns before any write


def fake_world(limit=8, origins=()):
    asked_limits.append(limit)
    return [dict(r) for r in ROWS[:limit]]


class CS:
    spirit_name = "TestSpirit"


TENSION = {"count": 5, "first_ts": NOW - 4 * 86400, "last_ts": NOW, "label": "origin vs becoming (felt 0.9 vs real 0.4)",
           "member_event_ids": [1, 2], "resolution_attempts": []}

saved = (sn.call_node_json, sn.recent_world_material, store_mod.get_shadow_event_texts,
         sn.T2_ONE_PASSAGE_ON, sn.T2_INPUTS_V2)
sn.call_node_json = fake_call
sn.recent_world_material = fake_world
store_mod.get_shadow_event_texts = lambda ids, limit=2: [(0, 0, 0, "my own word A"), (0, 0, 0, "my own word B")][:limit]


def fresh_node():
    n = sn.SubconsciousNode.__new__(sn.SubconsciousNode)   # no state-file read
    n._state = {}
    n.base_urls = ["http://stub"]
    return n


def run_once(node):
    calls.clear()
    asyncio.run(node._t2_synthesise(dict(TENSION), CS()))
    return calls[-1]["user"] if calls else ""


def passages_in(prompt):
    return [i for i in range(8) if f"HEAD{i} " in prompt]


try:
    # [1] one passage, whole
    sn.T2_ONE_PASSAGE_ON = True
    node = fresh_node()
    p1 = run_once(node)
    got = passages_in(p1)
    check("[1a] exactly one passage in the prompt", len(got) == 1, got)
    i = got[0] if got else -1
    check("[1b] the passage is whole (head, tail and full body present)",
          i >= 0 and ROWS[i]["content"].strip() in p1, f"len={len(ROWS[i]['content']) if i >= 0 else 0}")
    check("[1c] newest passage first", got == [0], got)
    check("[1d] evidence quotes and tension label and span kept",
          "my own word A" in p1 and "my own word B" in p1 and "origin vs becoming" in p1
          and "observed 5 times over about 4 days" in p1)
    check("[1e] fetch asked for a small pool, not 6", max(asked_limits) <= 13, asked_limits)

    # [2] rotation: consecutive calls never repeat, across more calls than there are fresh passages in the first six
    seq = [got[0]]
    for _ in range(6):
        seq.append((passages_in(run_once(node)) or [-1])[0])
    check("[2a] no consecutive repeat", all(a != b for a, b in zip(seq, seq[1:])), seq)
    check("[2b] no repeat within the first 6 calls", len(set(seq[:6])) == 6, seq)
    check("[2c] rotation state keeps at most 6 keys", len(node._state["t2_world_used"]["keys"]) <= 6)
    # an hour later the window is fresh again: newest passage returns
    node._state["t2_world_used"]["ts"] = time.time() - 4000
    check("[2d] after an hour the newest passage is used again", passages_in(run_once(node)) == [0])

    # [3] wording: no promise of several passages
    low = p1.lower()
    check("[3a] prompt no longer says 'one of these'", "one of these" not in low)
    check("[3b] prompt says 'this passage'", "this passage" in low and "a passage from" in low)
    check("[3c] system prompt has no 'several'/'these passages'", "several" not in calls[-1]["system"].lower()
          and "these passages" not in calls[-1]["system"].lower())

    # [4] flag False restores six passages and the old wording
    sn.T2_ONE_PASSAGE_ON = False
    node6 = fresh_node()
    p6 = run_once(node6)
    check("[4a] flag False: six passages", passages_in(p6) == [0, 1, 2, 3, 4, 5], passages_in(p6))
    check("[4b] flag False: old wording restored",
          "Let one of these actually bear on the tension. Where does this material take the thought?" in p6
          and "What you have recently been reading and studying — think THROUGH this, do not ignore it:" in p6)
    check("[4c] flag False: V2 state key written with six keys", len(node6._state["t2_world_used"]["keys"]) == 6)

    # [5] no material -> falls back to the starved prompt, no crash
    sn.T2_ONE_PASSAGE_ON = True
    sn.recent_world_material = lambda limit=8, origins=(): []
    p0 = run_once(fresh_node())
    check("[5] no world material: starved prompt, no passage, no crash", p0 != "" and not passages_in(p0))
finally:
    (sn.call_node_json, sn.recent_world_material, store_mod.get_shadow_event_texts,
     sn.T2_ONE_PASSAGE_ON, sn.T2_INPUTS_V2) = saved

print("\nALL OK" if ok else "\nFAILED")
sys.exit(0 if ok else 1)
