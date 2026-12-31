"""J-5765: meaning-only guidance match. Fake embedder and switch; no model, no store."""
import sys
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
assert Path(core.__file__).resolve().parent.parent == TREE, core.__file__

from core import flow_switch, guidance_learning as gl, guidance_meaning_match as gmm  # noqa: E402

fails = 0


def check(cond, name):
    global fails
    fails += 0 if cond else 1
    print(("  [PASS] " if cond else "  [FAIL] ") + name)


B = [{"id": "heavy", "status": "promoted", "domain": "world", "principle": "h", "corroboration_count": 50},
     {"id": "close", "status": "promoted", "domain": "world", "principle": "c", "corroboration_count": 1},
     {"id": "self", "status": "promoted", "domain": "self", "principle": "s", "corroboration_count": 1}]
COS = {"heavy": 0.45, "close": 0.60, "self": 0.90}
gl._load_beliefs = lambda: B
gl._safe_embed = lambda t: "q"
gl._belief_vec = lambda b: b["id"]
gl._safe_cosine = lambda q, v: COS[v]

flow_switch.on = lambda n: True
gmm.QUERY_FLOOR = None
check(gmm.active(None) is False, "uncalibrated floor: inert even with the switch on")
gmm.QUERY_FLOOR = 0.5
check(gmm.active("social") is False and gmm.active(None) is True, "internal cycles only")
r = gmm.attempt_meaning_match("x")
check(r is not None and r[0]["id"] == "close", "a higher-weighted belief under the floor does not hide one over it")
check(r[0]["id"] != "self", "self-domain excluded")
gmm.QUERY_FLOOR = 0.99
check(gmm.attempt_meaning_match("x") is None, "nothing over the floor: no note")
flow_switch.on = lambda n: False
gmm.QUERY_FLOOR = 0.5
check(gmm.active(None) is False, "switch off")
print("FAILS:", fails)
sys.exit(1 if fails else 0)
