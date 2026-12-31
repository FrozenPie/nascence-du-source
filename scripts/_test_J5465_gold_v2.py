"""J-5465: checks the v2 gold files and the pre-window marking. Reads committed files only."""
import json
import j3048_tension_gold_build as b
import j3048_tension_gold_rebuild_v2 as v2

rows = b._jl(v2.V2 / "gold_pairs.jsonl")
labs = json.loads((v2.V2 / "gold_labels.json").read_text(encoding="utf-8"))["labels"]
assert len(rows) == len(labs) == 180 and all(r["gid"] in labs for r in rows)
old = [r for r in rows if not r["tension_id_reliable"]]
assert len(old) == 60 and all(r["source"] == "refuted" and r["events"] == [] for r in old)
assert all("WHAT FORMED" not in v2.blind_text(r) for r in old)
try:
    v2.mark_pre_window({"gid": "x", "ts": 10.0}, 5.0)
    raise AssertionError("in-window pair accepted")
except ValueError:
    pass
print("OK")
