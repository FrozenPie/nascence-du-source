"""J-6585: the --route arm drives Orchestrator's own retrieval steps. Stubbed store, trail and embedder: no model,
no embedder, no data read or written."""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import core  # noqa: E402,F401

assert Path(core.__file__).resolve().is_relative_to(ROOT)
spec = importlib.util.spec_from_file_location("stage0", ROOT / "scripts" / "lab_J-6318_stage0.py")
stage0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage0)

from core import associative_recall as ar, mood, recall_shadow_bg  # noqa: E402
from core.memory import store  # noqa: E402


def frag(i):
    return SimpleNamespace(fragment_id=i, origin="lived", content=i, relevance=0.1, abstraction_level=0)


seen: dict = {}


def fake_retrieve(episodic_keys, semantic_keys, **kw):
    seen.update(kw, episodic_keys=episodic_keys)
    return [frag("topical")]


async def no_shadows(*a, **k):
    return None


store.retrieve = fake_retrieve
store.retrieve_by_affect = lambda vec, top_k: [frag("affect"), frag("topical")]
ar.recall_memory_fragments = lambda q: [frag("trail")]
mood.embed = lambda e: [1.0]
recall_shadow_bg.run_recall_shadows = no_shadows

parts: dict = {}
run = stage0.route_recall(lambda frags: [f.fragment_id for f in frags], parts)
route = {"perception": {"event_type": "input", "context_type": "question", "entities": [], "summary": "SUMMARY"},
         "memory_keys": {"episodic_keys": ["k"], "semantic_keys": [], "time_bias": "distant",
                         "working_memory_sufficient": False},
         "emotion": {"joy": 0, "fear": 0, "anger": 0, "trust": 0, "surprise": 0, "disgust": 0, "valence": 0,
                     "arousal": 0, "primary": "trust"}}

assert run(route, "Q?", None) == ["topical", "trail", "affect"]
assert seen["query_text"] == "Q? SUMMARY" and seen["time_bias"] == "distant" and seen["episodic_keys"] == ["k"]
assert parts["last"] == {"n_topical": 2, "n_affect": 1, "skipped": 0, "time_bias": "distant"}
run(route, "Q?", "all")
assert seen["time_bias"] == "all"

route["memory_keys"]["working_memory_sufficient"] = True
route["emotion"] = None
assert run(route, "Q?", None) == [] and parts["last"]["skipped"] == 1


def boom(*a, **k):
    raise ValueError("x")


store.retrieve = boom
route["memory_keys"]["working_memory_sufficient"] = False
try:
    run(route, "Q?", None)
except RuntimeError:
    pass
else:
    raise AssertionError("a swallowed retrieval failure must not score as an empty result")
print("PASS")
