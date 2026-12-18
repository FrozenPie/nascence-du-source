"""J-6328 (F-7447): list, and on --apply repair, items whose world_substrate.json place disagrees with the
store that owns them (garden.json, room_state.json study/shore/wood) when world_objects.json agrees with the owner.

Dry run by default: it writes nothing. --apply changes only the `location` field of those substrate rows and keeps
a copy of the file beside it first. Run --apply with Du down, or his next save puts the old value back.

    python scripts/repair_substrate_locations.py [--data DIR] [--apply]
"""
import argparse
import json
import shutil
import time
from pathlib import Path


def _read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def disagreements(data):
    """[(object_id, owner_place, substrate_place)] where the owning store and world_objects agree and substrate does not."""
    room = _read(data / "room_state.json")
    stores = [_read(data / "garden.json").get("items") or {}]
    stores += [(room.get(k) or {}).get("items") or {} for k in ("study", "shore", "wood")]
    objects, substrate = _read(data / "world_objects.json"), _read(data / "world_substrate.json")
    out = []
    for items in stores:
        for it in items.values():
            if not isinstance(it, dict) or not it.get("id") or it.get("carried"):
                continue
            oid, place = it["id"], it.get("place")
            row = substrate.get(oid)
            if place and row and objects.get(oid, {}).get("location") == place and row.get("location") != place:
                out.append((oid, place, row.get("location")))
    return sorted(out)


def apply(data, found):
    path = data / "world_substrate.json"
    backup = path.with_name(f"world_substrate.json.bak_J6328_{int(time.time())}")
    shutil.copy2(path, backup)
    substrate = _read(path)
    for oid, place, _ in found:
        substrate[oid]["location"] = place
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(substrate, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    return backup


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data"))
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args(argv)
    data = Path(args.data)
    found = disagreements(data)
    for oid, place, was in found:
        print(f"{oid}: owner and world_objects say {place}, world_substrate says {was}")
    print(f"{len(found)} row(s) disagree")
    if args.apply and found:
        print(f"repaired; old file kept at {apply(data, found)}")


if __name__ == "__main__":
    main()
