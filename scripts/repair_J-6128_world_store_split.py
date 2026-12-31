"""
repair_J-6128_world_store_split.py — J-6128 / F-7113: put world_substrate.location back in step with world_objects
==================================================================================================================
keepsakes.keep() once moved two rooted thyme plants to the study mantel (both stores); the garden re-rooting then
put them back in world_objects only, so world_substrate.json still says "study". world_objects.py is the position
authority, so the repair copies its `location` into world_substrate for the named objects. Nothing else changes;
world_objects.json is only read.

DRY-RUN BY DEFAULT; nothing is written.

    python scripts/repair_J-6128_world_store_split.py            # list what would change (also other split objects)
    python scripts/repair_J-6128_world_store_split.py --apply    # Du DOWN only

--apply refuses (exit 3) if the store is under a data/ root and the last line of the nascence.log beside it is not
'Nascence shutting down.'; then mark_live(), guard_path(), full backup next to the store, atomic rewrite, re-read
and verify (exit 2 on mismatch, backup left in place). Idempotent. --ids names other objects to repair.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DEFAULT_DATA = ROOT / "data"
SHUTDOWN_LINE = "Nascence shutting down."
DEFAULT_IDS = ["garden_plant_thyme", "garden_plant_thyme_50d1"]


def split_objects(substrate: dict, objects: dict) -> dict:
    """Pure: {object_id: (substrate location, world_objects location)} for every object in both that differs."""
    return {k: (substrate[k].get("location"), objects[k].get("location"))
            for k in sorted(set(substrate) & set(objects))
            if substrate[k].get("location") != objects[k].get("location")}


def du_is_down(log_path: Path) -> bool:
    try:
        with open(log_path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 4096))
            tail = f.read().decode("utf-8", errors="replace").splitlines()
        last = next((ln for ln in reversed(tail) if ln.strip()), "")
        return last.rstrip().endswith(SHUTDOWN_LINE)
    except OSError:
        return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="J-6128 world store split repair (dry-run by default)")
    ap.add_argument("--data", type=Path, default=DEFAULT_DATA, help="data directory holding the two stores")
    ap.add_argument("--ids", nargs="+", default=DEFAULT_IDS)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    store = a.data / "world_substrate.json"
    before = json.loads(store.read_text(encoding="utf-8"))
    objects = json.loads((a.data / "world_objects.json").read_text(encoding="utf-8"))
    split = split_objects(before, objects)
    plan = {k: split[k] for k in a.ids if k in split}
    for k, (was, now) in plan.items():
        print(f"repair {k}: world_substrate {was!r} -> {now!r}")
    for k, (was, now) in split.items():
        if k not in plan:
            print(f"also split, not touched: {k} (world_substrate {was!r}, world_objects {now!r})")
    print(f"{len(plan)} to repair, {len(split)} split in total")
    if not a.apply:
        print("DRY-RUN: nothing written.")
        return 0
    if not plan:
        print("nothing to repair; store untouched.")
        return 0
    from core import profile
    if profile._data_relative(store.resolve()) is not None and not du_is_down(store.resolve().parent / "nascence.log"):
        print(f"REFUSED: Du does not look down (last log line is not {SHUTDOWN_LINE!r}).")
        return 3
    profile.mark_live()
    store_w = profile.guard_path(store)
    backup = profile.guard_path(store.with_name(f"world_substrate.pre_J6128_{time.strftime('%Y%m%d_%H%M%S')}.json"))
    shutil.copy2(store_w, backup)
    print("backup:", backup)
    new = json.loads(store_w.read_text(encoding="utf-8"))
    for k, (_, now) in plan.items():
        new[k]["location"] = now
    tmp = store_w.with_suffix(".tmp")
    tmp.write_text(json.dumps(new, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(store_w)
    chk = json.loads(store_w.read_text(encoding="utf-8"))
    expect = {k: dict(v, location=plan[k][1]) if k in plan else v for k, v in before.items()}
    ok = chk == expect
    print(f"applied: {len(plan)} locations; objects {len(chk)}; verify={'OK' if ok else 'MISMATCH'}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
