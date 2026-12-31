"""J-6060: the redirect shadow log writes each exchange's texts once, then only its id. Temp path, no model.

    python scripts/_test_J-6060_redirect_shadow.py
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from nodes import inner_monologue_node as imn

imn._SHADOW_LOG = Path(tempfile.mkdtemp(prefix="J-6060_")) / "shadow.jsonl"
a = {"human": "hello", "entity": "hi"}
b = {"human": "and now", "entity": "yes"}
for seed in (a, a, a, b, b, None, a):
    imn._log_redirect_shadow({"event": "thought_fired", "would_seed_from": dict(seed) if seed else None})
rows = [json.loads(line) for line in imn._SHADOW_LOG.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 7 and all(r["event"] == "thought_fired" and r["ts"] for r in rows), rows
assert [bool(r.get("would_seed_from")) for r in rows] == [True, False, False, True, False, False, True], rows
assert rows[0]["exchange"] == rows[2]["exchange"] == rows[6]["exchange"] != rows[3]["exchange"], rows
assert rows[5].get("exchange") is None
print("PASS J-6060")
