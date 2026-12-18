"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4947 (plan cut_everywhere, bucket 3/10): a long, sentence-ended text shown to a model is no longer cut mid-word at one
changed site in each of core/commitment_ledger.py, core/guidance_learning.py, core/orchestrator.py, nodes/reflection_node.py.
Offline, stubbed model calls, temp log paths; no live store is written. Run: python scripts/_test_cut_bucket3.py"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789
import asyncio
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ["NASCENCE_TRAINING_LOG"] = "0"
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402,F401  (core before lab_env)

TMP = Path(tempfile.mkdtemp(prefix="J4947_cut3_"))
# sentences of ~52 chars: any hard slice at a limit that is not a multiple of 52 lands mid-word
SENT = "The lamp stayed dark through the long evening hour. "
def long_text(n_chars): return (SENT * (n_chars // len(SENT) + 2)).strip()
fails = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok: fails.append(name)
def clean_end(s):            # ends at a sentence end plus the ellipsis, i.e. not cut inside a word
    return s.endswith(".\u2026")

# 1. core/commitment_ledger.py: _achieved_shadow's judge prompt (statement 200, deed 300)
import core.commitment_ledger as cl            # noqa: E402
import core.model_client as mc                 # noqa: E402
import core.schema as sch                      # noqa: E402
cl._ACHIEVED_SHADOW_LOG = TMP / "achieved_shadow.jsonl"
sch.SERVE_CHAINS["judge_mixtral"] = sch.SERVE_CHAINS.get("judge_mixtral") or ["http://x"]
seen = {}
async def fake_node(lane, sys_, user, **kw):
    seen["user"] = user
    return {"verdict": "unclear", "why": "t"}
mc.call_node_json = fake_node
row = {"statement": long_text(290), "deed": long_text(500), "stand_id": "S1"}
asyncio.run(cl._achieved_shadow(row))
u = seen.get("user", "")
stmt_part, deed_part = u.split("\nDEED: ")
stmt_part = stmt_part[len("COMMITMENT: "):]
check("commitment_ledger: statement clipped at a sentence end, within 200", clean_end(stmt_part) and len(stmt_part) <= 200)
check("commitment_ledger: deed clipped at a sentence end, within 300", clean_end(deed_part) and len(deed_part) <= 300)
short = "Keep the lamp lit."
seen.clear(); asyncio.run(cl._achieved_shadow({"statement": short, "deed": short, "stand_id": "S1"}))
check("commitment_ledger: short text unchanged", seen["user"] == f"COMMITMENT: {short}\nDEED: {short}")

# 2. core/guidance_learning.py: _classify prompt (400 each)
import core.guidance_learning as gl            # noqa: E402
gl._CLASSIFY_LOG = TMP / "classify.jsonl"
gl._log_classify = lambda row: None
got = {}
async def fake_json(urls, sys_, user, **kw):
    got["user"] = user
    return {"relation": "unrelated"}
asyncio.run(gl._classify(fake_json, [], long_text(450), long_text(450)))
parts = got["user"].split("\n\nNEW lesson:\n")
b = parts[0].split('BELIEF you hold:\n"')[1].rstrip('"'); n = parts[1].rstrip('"')
check("guidance_learning: belief clipped at a sentence end, within 400", clean_end(b) and len(b) <= 400)
check("guidance_learning: new lesson clipped at a sentence end, within 400", clean_end(n) and len(n) <= 400)

# 3. core/orchestrator.py: _persist_cycle stores the reply (350) via clip_sentence
import core.orchestrator as orch               # noqa: E402
from core.schema import CognitiveState, VoiceOutput   # noqa: E402
class _Stop(Exception): pass
cap = {}
def fake_store(summary, **kw):
    cap["summary"] = summary
    raise _Stop()
orch.memory_store.store_from_cycle = fake_store
o = orch.Orchestrator.__new__(orch.Orchestrator)
o.state = CognitiveState(raw_input="what is the lamp for?", spirit_name="Du", axiom="axiom text")
o.state.voice = VoiceOutput(final=long_text(500)) if hasattr(VoiceOutput, "__call__") else None
try:
    o._persist_cycle()
except _Stop:
    pass
a_line = [l for l in cap.get("summary", "").split("\n") if l.startswith("A: ")]
check("orchestrator: stored reply clipped at a sentence end, within 350", bool(a_line) and clean_end(a_line[0]) and len(a_line[0]) <= 3 + 350)

# 4. nodes/reflection_node.py: recent inner thoughts (400) in the reflection prompt
from core import buses                          # noqa: E402
import nodes.reflection_node as rn              # noqa: E402
buses.IDLE_FREIGHT_BUS = False
s = CognitiveState(raw_input="what is the lamp for?", spirit_name="Du", axiom="axiom text")
s.input_type = "human"
s.recent_inner_thoughts = [{"thought": long_text(600)}]
p = rn.ReflectionNode()._build_prompt(s)
tl = [l for l in p.split("\n") if l.startswith("  - ") and "lamp" in l]
check("reflection_node: inner thought clipped at a sentence end, within 400", bool(tl) and clean_end(tl[0]) and len(tl[0]) <= 4 + 400)

if fails:
    print("FAILED:", fails); sys.exit(1)
print("ALL OK  tmp =", TMP)
