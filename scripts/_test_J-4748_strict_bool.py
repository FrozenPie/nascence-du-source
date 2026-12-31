"""J-4748: strict boolean parse of working_memory_sufficient. Replays real recorded router outputs."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core.schema import CognitiveState  # noqa
from nodes.memory_router_node import MemoryRouterNode
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assert os.path.abspath(core.__file__).startswith(root), core.__file__
sb = MemoryRouterNode._strict_bool
for v, want in [(True, True), (False, False), ("true", True), ("True", True), (" TRUE ", True),
                ("false", False), ("False", False), ("", False), ("yes", False), (1, False),
                (None, False), ([], False), ({}, False), ("0", False)]:
    assert sb(v) is want, (v, sb(v))
# replay real recorded outputs (live training log, read-only); fall back to none if absent
path = r"C:\Nascence\data\training\memory_router.jsonl"
n = t = 0
if os.path.exists(path):
    for line in open(path, encoding="utf-8"):
        try:
            out = json.loads(line)["output"]
        except Exception:
            continue
        if "working_memory_sufficient" not in out:
            continue
        raw = out["working_memory_sufficient"]
        assert sb(raw) is (raw is True), raw
        n += 1; t += raw is True
print(f"OK strict_bool; replayed {n} real outputs ({t} true)")
