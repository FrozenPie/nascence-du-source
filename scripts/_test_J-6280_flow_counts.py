import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: F401  (before lab_env)
from core import frontier
now = time.time()
data = {"questions": [
    {"id": "a", "status": "resolved", "resolved_how": "line", "born": now - 10, "resolved_ts": now - 5},
    {"id": "b", "status": "resolved", "born": now - 9e6, "resolved_ts": now - 5},
    {"id": "c", "status": "resolved", "resolved_how": "lookup", "born": now - 9e6, "resolved_ts": now - 9e5},
    {"id": "d", "status": "open", "born": now - 10},
    {"id": "e", "status": "faded", "born": now - 10}]}
arc = {"questions": [{"id": "f", "status": "faded", "born": now - 9e6}, {"id": "e", "status": "faded", "born": now - 10}]}
r = frontier.flow_counts(data, arc, since=now - 3600)
t, w = r["total"], r["window"]
assert t == {"asked": 6, "resolved": 3, "res_lexical": 1, "res_line": 1, "res_other": 1, "faded": 2, "open": 1, "other_status": 0}, t
assert w == {"asked": 3, "resolved": 2, "res_lexical": 1, "res_line": 1, "res_other": 0, "faded": 1, "open": 1, "other_status": 0}, w
assert frontier.flow_counts({"questions": []}, {"questions": []})["window"] is None
print("OK")
