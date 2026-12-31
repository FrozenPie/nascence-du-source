"""J-5605: noted insights reader and move. Temp paths only, fake embedder, no model."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from core import commitment_ledger as cl, noted_insights as ni, flow_switch, profile

tmp = Path(tempfile.mkdtemp())
profile.guard_path = lambda p: p
cl._DIR, cl._ACTIVE, cl._LEDGER, cl._SECOND_LOOK_LOG = tmp, tmp / "a.json", tmp / "l.jsonl", tmp / "k.jsonl"
from core import guidance_learning
guidance_learning.log_injection = lambda *a: None
flags = set()
flow_switch.on = lambda n: n in flags
long = "the moon pulls the water " * 40
cl._ACTIVE.write_text(json.dumps([{"id": "i1", "statement": long, "held_since": 1.0},
                                  {"id": "d1", "statement": "I will plant", "held_since": 1.0}]), encoding="utf-8")
cl._SECOND_LOOK_LOG.write_text('{"stand_id":"i1","kind":"insight"}\n{"stand_id":"d1","kind":"deed"}\n', encoding="utf-8")
emb = lambda ts: [np.array([1.0, 0.0]) if "moon" in t else np.array([0.0, 1.0]) for t in ts]

assert ni.match(["moon"], "idle", 1e9, emb) is None and not (tmp / "noted_insights_matches.jsonl").exists()   # all off
flags |= {"noted_move"}
assert len(ni.sort_held(cl._load_active(), "c", 1.0)) == 2          # move alone does nothing
flags |= {"noted_show"}
assert len(ni.sort_held(cl._load_active(), "c", 1.0)) == 2          # reader has not run yet
flags.clear(); flags |= {"noted_match"}
assert ni.match(["moon"], "idle", 1e9, emb) is None                 # record only
row = json.loads((tmp / "noted_insights_matches.jsonl").read_text(encoding="utf-8"))
assert row["statement"] == long and row["shown"] is False
flags |= {"noted_show", "noted_move"}
ni._state["recent"] = []
got = ni.match(["moon"], "conversation", 1e9, emb)
assert got.endswith(long) and "I have not checked" in got
assert ni.match(["moon"], "conversation", 1e9 + 1, emb) is None     # cooldown
assert [c["id"] for c in ni.sort_held(cl._load_active(), "c", 2.0)] == ["d1"]
assert [c["id"] for c in cl._load_active()] == ["d1"]
(tmp / "noted_insights_keep_held.json").write_text('["i1"]', encoding="utf-8")
assert sorted(c["id"] for c in ni.sort_held(cl._load_active(), "c", 3.0)) == ["d1", "i1"]   # restored
assert json.loads((tmp / "noted_insights.json").read_text(encoding="utf-8")) == []
assert len(ni.sort_held(cl._load_active(), "c", 4.0)) == 2          # struck id stays held
print("OK J-5605")
