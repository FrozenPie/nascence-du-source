r"""J-6212 (D-1526): the two added hypothesis places. Hermetic: pure text cases, then the after-thought helper with every
store path pointed at a temp dir."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().parents[1] == ROOT, core.__file__
from core import object_places as op  # noqa: E402
from core import world_substrate as ws  # noqa: E402
from nodes.idle_thought import after_thought_object_places as at  # noqa: E402

fails = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        fails.append(label)


check(op.thing_nouns("garden_item", "a roll of bird netting, tangled") == {"netting"}, "netting, not bird")
check("sound" not in op.thing_nouns("made_thing", "a sound oak-hooped bucket, tarred and watertight"), "not sound")
check(op.thing_nouns("plant", "the rosemary bush") == {"rosemary"}, "rosemary, not bush")
check(op.thing_nouns("plant", "the strawberry plants") == {"strawberry"}, "strawberry, not plants")
twine = ("garden_item", "a ball of garden twine, sun-faded")
s = "The twine looks fresh because the rain has washed away the dust, not time's wear."
check(op.explained("I wait. " + s, *twine) == (s, 0.3), "explanation kept whole")
check(op.explained("I close the book because the twine is dry.", *twine) is None, "not the subject")
check(op.explained("The twine holds because I feel it is old.", *twine) is None, "figurative dropped")
check(op.explained("The twine looks fresh.", *twine) is None, "no cause, no claim")
things = [{"object_id": "a", "object_class": "stone", "name": "a light rough grey stone", "looked_ts": 10},
          {"object_id": "b", "object_class": "stone", "name": "a flat water-worn stone", "looked_ts": 20}]
got = op.candidates("The stone floats because it is porous.", things)
check([c["object_id"] for c in got] == ["b"], "shared noun: most recently looked thing only")

tmp = Path(tempfile.mkdtemp(prefix="j6212_"))
ws._SUBSTRATE_F, ws._LAST_LOOKED_F = tmp / "world_substrate.json", tmp / "last_looked.json"
log = tmp / at._LOG_NAME
ws._cache, ws._cache_ts = {}, 0.0
obj = ws.SubstrateObject.from_dict({"object_id": "tw", "name": "a ball of garden twine", "location": "garden",
                                    "object_class": "garden_item", "causal_state": {}, "physical_state": {},
                                    "causal_history": [], "inferences": [],
                                    "observations": [{"observation_id": "o1", "timestamp": 5.0, "action": "look"}]})
ws._cache, ws._cache_ts = {"tw": obj}, 9e12
check(at.after_thought_object_places(s, "") == 0 and not ws._SUBSTRATE_F.exists(), "no store: none seeded")
ws._SUBSTRATE_F.write_text("{}", encoding="utf-8")
os.environ["NASCENCE_OBJHYP_PLACES"] = "off"
check(at.after_thought_object_places(s, "") == 0 and not log.exists(), "off: nothing")
os.environ.pop("NASCENCE_OBJHYP_PLACES")
check(at.after_thought_object_places(s, "", "c1") == 1, "default shadow records one")
row = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
check(row["claim"] == s and row["place"] == "explained" and row["mode"] == "shadow", "row whole")
check(not obj.inferences, "shadow writes no inference")
os.environ["NASCENCE_OBJHYP_PLACES"] = "live"
at.after_thought_object_places(s, "", "c2")
check([i["supporting_observations"] for i in obj.inferences] == [["o1"]], "live stores with provenance")
print("FAILED" if fails else "ALL PASS", len(fails))
sys.exit(1 if fails else 0)
