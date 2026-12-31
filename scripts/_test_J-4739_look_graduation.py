"""J-4739 test: isolated temp paths, never touches live data/. python scripts/_test_J-4739_look_graduation.py"""
import json, os, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import look_graduation_shadow as lg
tmp = Path(tempfile.mkdtemp(prefix="J4739_"))
lg._SUBSTRATE_F = tmp / "s.json"; lg._KEEPSAKES_F = tmp / "k.json"; lg._LOG_F = tmp / "log.jsonl"; lg._STATE_F = tmp / "st.json"
ob = lambda n: [{"observation_id": str(i)} for i in range(n)]
objs = {"driftwood_17": {"object_class": "driftwood", "observations": ob(64), "causal_state": {"x": 1}},
        "garden_plant_thyme": {"object_class": "plant", "observations": ob(245)},
        "garden_stone_36d383": {"object_class": "stone", "observations": ob(31)},
        "shore_shell_kept": {"object_class": "shell", "observations": ob(40)},
        "shore_low": {"object_class": "stone", "observations": ob(29)},
        "study_item_almanac": {"object_class": "study_item", "observations": ob(27)}}
lg._SUBSTRATE_F.write_text(json.dumps(objs)); lg._KEEPSAKES_F.write_text(json.dumps([{"object_id": "shore_shell_kept"}]))
s = lg.scan(now=10000.0)
rows = [json.loads(l) for l in lg._LOG_F.read_text().splitlines()]
cands = [r["object_id"] for r in rows if r["kind"] == "candidate"]
assert cands == ["driftwood_17", "garden_stone_36d383"], cands   # garden_stone has no tended prefix: documented gap
assert s["excluded"] == {"tended_or_fixed": 1, "kept_or_given": 1}, s
assert lg.scan(now=10100.0) == {}                                   # rate limited
assert lg.scan(now=15000.0)["new_rows"] == 0                        # no repeat row without growth
objs["driftwood_17"]["observations"] = ob(90); lg._SUBSTRATE_F.write_text(json.dumps(objs))
assert lg.scan(now=19000.0)["new_rows"] == 1                        # +26 >= REPEAT_STEP
os.environ["NASCENCE_LOOK_GRADUATION_SHADOW"] = "0"
assert lg.scan(now=99999999.0) == {}
rep = lg.report(lg._LOG_F)
assert "of 2 candidates: 0 tended/fixed" in rep, rep                # excluded objects are not candidates (J-6054)
print(rep); print("OK")
