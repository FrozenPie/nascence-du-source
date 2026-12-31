"""J-6128 / F-7113: a kept sprig leaves a rooted plant where it is, and a world_objects relocation keeps
world_substrate.location in step. Temp stores only; no model calls."""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().parent == ROOT / "core", core.__file__
from core import keepsakes, world_objects as wo, world_substrate as ws  # noqa: E402

fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


tmp = Path(tempfile.mkdtemp(prefix="J6128_"))
ws._SUBSTRATE_F = tmp / "world_substrate.json"
ws._SUBSTRATE_LOG = tmp / "world_substrate_events.jsonl"
wo._OBJECTS_F = tmp / "world_objects.json"
keepsakes._F = tmp / "keepsakes.json"
from core import activity_memory  # noqa: E402
activity_memory.record = lambda *a, **k: None


def add(oid, name, cls, loc):
    ws._cache[oid] = ws.SubstrateObject(object_id=oid, name=name, location=loc, object_class=cls)
    ws._save()
    wo.ensure_record(oid, loc, cls, name)


def sub(oid):
    return json.loads(ws._SUBSTRATE_F.read_text(encoding="utf-8"))[oid]["location"]


def obj(oid):
    return json.loads(wo._OBJECTS_F.read_text(encoding="utf-8"))[oid]["location"]


ws._SUBSTRATE_F.write_text("{}", encoding="utf-8")
ws._cache, ws._cache_ts = {}, 0.0
wo._objects_cache = {}
add("garden_plant_thyme", "thyme", "plant", "garden")
add("stone_1", "a flat grey stone", "stone", "shore")

n = len(ws._load())
line = keepsakes.keep("sprig of thyme", "garden")
check(bool(line), "keeping a sprig still gives the keep line")
check(sub("garden_plant_thyme") == "garden" and obj("garden_plant_thyme") == "garden", "plant stays in the garden in both stores")
check(len(ws._load()) == n, "nothing minted in the plant's place")
rec = json.loads(keepsakes._F.read_text(encoding="utf-8"))[-1]
check(rec["item"] == "sprig of thyme" and "object_id" not in rec, "keepsake recorded, not linked to the plant")
keepsakes.keep("thyme flower", "garden", object_id_hint="garden_plant_thyme")
check(sub("garden_plant_thyme") == "garden", "an explicit hint at a plant does not move it either")

keepsakes.keep("flat grey stone", "shore", object_id_hint="stone_1")
check(sub("stone_1") == "study" and obj("stone_1") == "study", "a loose thing still goes to the mantel")

# J-6136: a place module's own item stays where its module says; the keepsake stands unlinked
for oid, cls, loc, words in (("garden_item_stakes", "garden_item", "garden", "my bundle"),
                             ("study_item_kettle", "study_item", "study", "old kettle"),
                             ("wood_item_bow_saw", "tool", "wood", "bow saw")):
    add(oid, "a bundle of bamboo stakes" if "stakes" in oid else "the " + words, cls, loc)
    held, n = wo.get_object(oid)["position"], len(ws._load())
    check(bool(keepsakes.keep(words, loc, object_id_hint=oid)), oid + ": keep line given")
    check(sub(oid) == loc and obj(oid) == loc and wo.get_object(oid)["position"] == held, oid + " not moved")
    rec = json.loads(keepsakes._F.read_text(encoding="utf-8"))[-1]
    check("object_id" not in rec and len(ws._load()) == n, oid + " not linked, nothing minted")

wo.mutate_object_position("stone_1", [1.0, 1.0, 0.0], cause="t", event_description="t", new_location="garden")
check(sub("stone_1") == "garden", "relocation through world_objects alone keeps the substrate in step")

# an object added to the cache but not yet saved survives a sync made after the TTL has run out
ws._cache["pending_1"] = ws.SubstrateObject(object_id="pending_1", name="pending", location="wood", object_class="tool")
ws._cache_ts = 0.0
wo.mutate_object_position("stone_1", [2.0, 1.0, 0.0], cause="t", event_description="t", new_location="wood")
check(sub("pending_1") == "wood" and sub("stone_1") == "wood", "sync does not reload over unsaved additions")

# repair script on temp copies
spec = importlib.util.spec_from_file_location("rep", ROOT / "scripts" / "repair_J-6128_world_store_split.py")
rep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rep)
raw = json.loads(ws._SUBSTRATE_F.read_text(encoding="utf-8"))
raw["garden_plant_thyme"]["location"] = "study"
raw["stone_1"]["location"] = "study"
ws._SUBSTRATE_F.write_text(json.dumps(raw), encoding="utf-8")
held = ws._SUBSTRATE_F.read_bytes()
check(rep.main(["--data", str(tmp)]) == 0 and ws._SUBSTRATE_F.read_bytes() == held, "dry run writes nothing")
check(rep.main(["--data", str(tmp), "--apply"]) == 0, "apply verifies")
check(sub("garden_plant_thyme") == "garden" and sub("stone_1") == "study", "only the named objects are repaired")
check(len(list(tmp.glob("world_substrate.pre_J6128_*.json"))) == 1, "backup written")

print("FAILED %d" % len(fails) if fails else "ALL PASS")
sys.exit(1 if fails else 0)
