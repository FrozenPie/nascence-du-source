"""J-6328: repair_substrate_locations on a temp data dir -- dry run writes nothing, --apply touches only location."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import repair_substrate_locations as rep

with tempfile.TemporaryDirectory() as d:
    data = Path(d)
    put = lambda name, obj: (data / name).write_text(json.dumps(obj), encoding="utf-8")
    put("garden.json", {"items": {"tin": {"id": "tin", "place": "garden"}, "pail": {"id": "pail", "place": "wood", "carried": True}}})
    put("room_state.json", {"study": {"items": {"lamp": {"id": "lamp", "place": "study"}}}})
    put("world_objects.json", {"tin": {"location": "garden"}, "pail": {"location": "wood"}, "lamp": {"location": "study"}})
    put("world_substrate.json", {"tin": {"location": "wood", "observations": [1]}, "pail": {"location": "garden"},
                                 "lamp": {"location": "study"}})
    before = (data / "world_substrate.json").read_text(encoding="utf-8")
    rep.main(["--data", d])
    assert (data / "world_substrate.json").read_text(encoding="utf-8") == before
    rep.main(["--data", d, "--apply"])
    after = json.loads((data / "world_substrate.json").read_text(encoding="utf-8"))
    assert after["tin"] == {"location": "garden", "observations": [1]}
    assert after["pail"]["location"] == "garden" and after["lamp"]["location"] == "study"
    assert len(list(data.glob("world_substrate.json.bak_J6328_*"))) == 1
    assert rep.disagreements(data) == []
print("ALL PASS")
