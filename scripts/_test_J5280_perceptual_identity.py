"""J-5280 hermetic test: pure build_row on fake objects; temp log; no live data."""
import sys, types, tempfile, pathlib, json
sys.path.insert(0, r"C:\Nascence")
from core import perceptual_identity as pi
O = types.SimpleNamespace
def ob(i, f): return {"observation_id": i, "action": "look", "features": f}
objs = {
 "s1": O(name="shell one", object_class="shell", observations=[ob("o1", {"a": "x", "b": "1"})]),
 "s2": O(name="shell two", object_class="shell", observations=[ob("o2", {"a": "y", "b": "2"})]),
 "s3": O(name="shell three", object_class="shell", observations=[]),
 "t1": O(name="note 1", object_class="study_item", observations=[ob("p1", {"a": "z"})]),
 "t2": O(name="note 2", object_class="study_item", observations=[ob("p2", {"a": "z"})]),
}
F = []
def chk(l, c):
    print(("ok   " if c else "FAIL ") + l); (not c) and F.append(l)
r = pi.build_row("s1", {"a": "x", "b": "1"}, objs, "shore", "sensorium.state.location", {"s1": "shore"}, ts=1.0)
chk("re-encounter correct blind", r["correct_name_blind"] is True and r["name_blind"]["guess"] == "same_as:o1")
chk("same place", r["same_place_as_candidate"] is True and r["moved_since"] is False)
chk("schema", r["wrote_to_du_store"] is False and r["natural"] and r["name_blind_status"] == "scored")
r = pi.build_row("s3", {"a": "q", "b": "9"}, objs, None, "x", {}, ts=2.0)
chk("new thing guessed new", r["name_blind"]["guess"] == "new" and r["correct_name_blind"] is True and not r["truth_has_prior_look"])
chk("place missing", r["standpoint"]["place"] is None and r["standpoint"]["place_source"] == "missing")
r = pi.build_row("t1", {"a": "z"}, objs, "study", "s", {}, ts=3.0)
chk("authored twins unmeasurable", r["name_blind_status"] == "unmeasurable" and r["correct_name_blind"] is None and r["name_blind"]["guess"] == "unsure")
chk("name-aware resolves twin", r["correct_name_aware"] is True)
# shadow_look end to end with temp log and non-live guard bypass
tmp = pathlib.Path(tempfile.mkdtemp()) / "p.jsonl"
pi._LOG_F = tmp
import core.profile as prof
prof.guard_path = lambda p: p
import core.world_substrate as ws
ws._load = lambda: objs
pi.shadow_look("s2", {"a": "y", "b": "2"})
rows = [json.loads(l) for l in tmp.read_text(encoding="utf-8").splitlines()]
chk("row written", len(rows) == 1 and rows[0]["correct_name_blind"] is True)
print(pi.report(tmp))
sys.exit(1 if F else 0)
