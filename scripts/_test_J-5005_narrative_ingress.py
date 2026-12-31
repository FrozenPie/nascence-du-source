"""J-5005: dream-JSON and hallucinated-name study note ingress filters (F-5713 items 4, 6). Flags default off."""
import os, sys, tempfile, asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core import ingress_narrative as n

D, S = "NASCENCE_INGRESS_DREAM_JSON", "NASCENCE_INGRESS_STUDY_NAME_NOTE"
os.environ.pop(D, None); os.environ.pop(S, None)
J = '{"narrative": "I walk", "symbols": []}'
assert n.admit_dream_narrative(J)
os.environ[D] = "1"
assert not n.admit_dream_narrative(J) and not n.admit_dream_narrative('[{"a": 1}]') and not n.admit_dream_narrative("```json\n{\"a\":1}```")
assert n.admit_dream_narrative("I walk along a shore where the water is silver.") and n.admit_dream_narrative("[a dream] I walk")
# remember_dream writes nothing for JSON (temp store)
from core import night
night._DATA = night._RECENT = None
tmp = tempfile.mkdtemp(); from pathlib import Path
night._DATA = Path(tmp); night._RECENT = Path(tmp) / "r.json"
night.remember_dream(J); assert not night._RECENT.exists()
night.remember_dream("a quiet shore"); assert night._RECENT.exists()
note = {"title": "On shells", "understanding": "A character named 渡 walks the shore.", "key_facts": []}
assert n.admit_study_note(note, "x", "t", "")             # off
os.environ[S] = "1"
assert not n.admit_study_note(note, "The shore was grey.", "Shells", "")
assert n.admit_study_note(note, "渡 appears in this passage", "Shells", "")
assert n.admit_study_note({"title": "t", "understanding": "plain note"}, "p", "t", "")
# compose_note wiring
from core import study_note
async def cj(*a, **k): return {"title": "T", "understanding": "渡 walks", "key_facts": []}
assert asyncio.run(study_note.compose_note(cj, [], "Shells", "grey shore")) is None
os.environ.pop(S)
assert asyncio.run(study_note.compose_note(cj, [], "Shells", "grey shore")) is not None
print("J-5005 OK")
