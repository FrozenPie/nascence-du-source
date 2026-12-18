"""Tests for scripts/prompt_seat_shadow.py. Temp files only, no model calls (candidate call is a fake)."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import prompt_seat_shadow as ps

tmp = tempfile.mkdtemp(prefix="seatshadow_")
log = os.path.join(tmp, "shadow.jsonl")
now = [1000.0]
r = ps.ShadowRunner(lambda p, s: '{"veto": true}', log, max_per_minute=2, clock=lambda: now[0])
inc = {"seat": "hot", "model": "qwen", "output": '{"veto": false}', "wall_s": 1.0}
assert r.run("P-0008", "a", inc, "judge_falcon3", mode="inherit") is None
assert r.run("P-0008", "a", inc, "judge_falcon3")["fixture_hash"] == ps.fixture_hash("a")
r.run("P-0008", "b", inc, "judge_falcon3")
assert r.run("P-0008", "c", inc, "judge_falcon3") is None, "rate cap"
now[0] += 61
bad = ps.ShadowRunner(lambda p, s: 1 / 0, log, clock=lambda: now[0])
row = bad.run("P-0008", "d", inc, "judge_falcon3")
assert row["candidate"]["error"].startswith("ZeroDivisionError")
rows = ps.read_rows(log)
assert len(rows) == 3

bank = {"P-0008": {"field": "veto", "gold": {ps.fixture_hash("a"): True, ps.fixture_hash("b"): False,
                                              ps.fixture_hash("d"): True}}}
res = ps.score(rows, bank)["P-0008 | judge_falcon3"]
assert res["n"] == 3 and res["cand_unparsed"] == 1 and not res["schema_holds"]
assert res["candidate_acc"] == round(1 / 3, 3) and res["incumbent_acc"] == round(1 / 3, 3)
assert res["majority_baseline"] == round(2 / 3, 3) and res["label"] == "inferred"
assert not res["gate_no_worse_no_collapse_schema"]

# constant-policy collapse: 4 'always veto' rows
rows2 = [{"prompt_id": "P-1", "fixture_hash": str(i), "incumbent": {"output": '{"veto": %s}' % str(i % 2 == 0).lower()},
          "candidate": {"seat": "s", "output": '{"veto": true}'}} for i in range(4)]
bank2 = {"P-1": {"field": "veto", "gold": {str(i): i % 2 == 0 for i in range(4)}}}
c = ps.score(rows2, bank2)["P-1 | s"]
assert c["constant_policy_collapse"] and not c["gate_no_worse_no_collapse_schema"] and c["incumbent_acc"] == 1.0
print("OK")
