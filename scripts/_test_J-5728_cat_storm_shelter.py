"""J-5728: the thunder storm-hide against a shut study door and a walk in progress.
Run from a worktree. No database, no data/ writes (cat._save and shadow rows are stubbed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import cat, cat_hole, study_life   # noqa: E402

door = {"open": False}
study_life.door_open = lambda: door["open"]
cat._save = lambda: None
cat_hole.shadow_row = lambda *a, **k: False
cat_hole.cat_hole_live = lambda: False
fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def storm(loc, transit=None):
    cat.state.clear()
    cat.state.update({"location": loc, "activity": "watching", "transit": transit})
    cat._storm_shelter("under_desk", 1000.0)


def walk():
    return {"to": "shore", "path": [], "leg_ends": 0.0, "started": 1000.0, "dest": {"location": "shore"}}


for origin in ("shore", "wood", "doorstep", "gone", "away_hunting", "in_transit"):
    storm(origin, walk() if origin == "in_transit" else None)
    check(f"shut door, from {origin}: shelters outside",
          cat.state["location"] in ("lean_to", "wood_shed") and cat.state["_was_in"] is False)

storm("in_transit", walk())
spot = cat.state["location"]
cat._advance_transit(2000.0)
check("walk is dropped: nothing moves her later", cat.state["transit"] is None and cat.state["location"] == spot)

storm("by_the_fire")
check("indoors, door shut: takes her own spot", cat.state["location"] == "under_desk" and cat.state["_was_in"] is True)

door["open"] = True
storm("in_transit", walk())
check("door open: takes her own spot, walk dropped", cat.state["location"] == "under_desk" and cat.state["transit"] is None)

door["open"] = False
cat_hole.cat_hole_live = lambda: True
cat_hole.gap_usable = lambda: True
storm("shore")
check("live gap: reaches a hidden indoor spot",
      cat.state["location"] in ("under_the_bed", "cupboard_top", "under_desk") and cat.state["_was_in"] is True)

src = Path(cat.__file__).read_text(encoding="utf-8")
check("tick's thunder branch calls the helper", "_storm_shelter({" in src)

print(f"{len(fails)} failed")
sys.exit(1 if fails else 0)
