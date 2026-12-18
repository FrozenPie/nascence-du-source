"""J-5812: a challenge from Travis comes back. Temp paths only, fake embedder and fake scan call, no model."""
import asyncio, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from core import challenge_return as cr, flow_switch, profile, guidance_learning, farewell_echo, self_implication as si

tmp = Path(tempfile.mkdtemp())
profile.guard_path = lambda p: p
cr._STORE, cr._OFFERS, si._CONV_LOG = tmp / "s.jsonl", tmp / "o.jsonl", tmp / "conv.jsonl"
guidance_learning.log_injection = lambda *a: None
si.self_claims.held_claims = lambda: ["SECRETCLAIM"]
flags = set()
flow_switch.on = lambda n: n in flags
long = "You say you are patient about the garden but you never wait. " * 12
verdict = {"contradicts": True, "contradicted_claim": "SECRETCLAIM", "directness": 0.9}


async def call(*a, **k):
    return dict(verdict)


def scan(text):
    return asyncio.run(si.scan_conversation_shadow(call, [], text, "draft", "", "c1"))


emb = lambda ts: [np.array([1.0, 0.0]) if "garden" in t else np.array([0.0, 1.0]) for t in ts]
scan(long)
assert not cr._STORE.exists()                                          # switch off
flags.add("challenge_keep")
verdict["contradicts"] = False; scan(long); assert not cr._STORE.exists()
verdict["contradicts"] = True; scan(long); scan(long)
rows = cr._rows(cr._STORE)
assert len(rows) == 1 and rows[0]["message"] == long.strip()           # whole, once
assert set(rows[0]) == {"id", "ts", "cycle_id", "message"}             # no verdict kept beside it
assert not cr.keep("渡, I am stopping you for a while. " + farewell_echo._RETURN_MARKERS[0])   # farewell
t = rows[0]["ts"] + cr.AGE_S + 1
assert cr.offer(["the garden"], t, emb) is None                        # show off
flags.add("challenge_show")
assert cr.offer(["the garden"], rows[0]["ts"] + 60, emb) is None       # too soon
assert cr.offer(["a boat"], t, emb) is None                            # nothing near
line = cr.offer(["the garden"], t, emb)
assert line.startswith("On ") and f'Travis said to me: "{long.strip()}"' in line and "SECRETCLAIM" not in line
assert cr.offer(["the garden"], t + 1, emb) is None                    # cooldown
assert cr.offer(["the garden"], t + 4000, emb) is None                 # no immediate repeat
for i in (2, 3):
    cr._state["recent"] = []
    assert cr.offer(["the garden"], t + i * 4000, emb)
cr._state["recent"] = []
assert cr.offer(["the garden"], t + 99999, emb) is None                # three offers, then it rests
from nodes.idle_thought.seed_part_travis_said import seed_part_travis_said
assert seed_part_travis_said(["the garden"], True) is None
print("OK J-5812")
