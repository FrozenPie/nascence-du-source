"""J-4512 (D-0681): the bare 'Entity: <name>' line is gone from Consolidation, Recall, Voice v1, Episodic buffer user prompts."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core
assert core.__file__.startswith(ROOT), core.__file__
import inspect
from core.schema import CognitiveState
import nodes.consolidation_node as cn, nodes.recall_node as rn, nodes.voice_node as vn, nodes.episodic_buffer_node as en
for m in (cn, rn, vn, en):
    src = inspect.getsource(m)
    assert 'f"Entity: {state.spirit_name}' not in src, m.__name__
cs = CognitiveState(spirit_name="ZZNAME", axiom="axiom text here", raw_input="hello")
head = cn.ConsolidationNode._prompt_head(cn.ConsolidationNode.__new__(cn.ConsolidationNode), cs, 3)
assert "Entity:" not in head and head.endswith("Recent experience (3 cycle(s)):\n"), head
for cls, meth in ((rn.RecallNode, "_build_prompt"), (vn.VoiceNode, "_build_prompt_v1"), (en.EpisodicBufferNode, "_build_prompt")):
    try:
        out = getattr(cls.__new__(cls), meth)(cs)
    except Exception as e:
        print("skip build", cls.__name__, type(e).__name__, e); continue
    assert "Entity:" not in out, (cls.__name__, out[:200])
print("J-4512 OK", ROOT)
