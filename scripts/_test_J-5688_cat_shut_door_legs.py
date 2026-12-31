"""J-5688: follow, leg landing, mid-leg re-aim and the tick gate against a shut study door, cat_hole_live off.
Run from a worktree. No database, no data/ writes (cat._save and shadow rows are stubbed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import cat, cat_ears, cat_hole, sensorium, study_life   # noqa: E402

door = {"open": False}
study_life.door_open = lambda: door["open"]
cat._save = lambda: None
cat_hole.shadow_row = lambda *a, **k: False
cat_hole.cat_hole_live = lambda: False
sensorium.state.clear()
sensorium.state.update({"weather": "clear", "wind": "calm"})
fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def at(loc, **extra):
    cat.state.clear()
    cat.state.update({"location": loc, "activity": "watching", "transit": None, **extra})


def land():
    for _ in range(20):
        if not cat.state.get("transit"):
            return
        cat.state["transit"]["leg_ends"] = 0.0
        cat._advance_transit(1000.0)


# follow out of a shut house
cat._his_journey = lambda: {"from": "study", "dest": "shore"}
cat.FOLLOW_P = 1.0
at("by_the_fire")
went = cat._maybe_follow(1000.0, True, False, {"energy": 1.0}, "clear", "calm")
check("follow refused from indoors, door shut", not went and cat.state["location"] == "by_the_fire" and not cat.state["transit"])
door["open"] = True
at("by_the_fire")
went = cat._maybe_follow(1000.0, True, False, {"energy": 1.0}, "clear", "calm")
check("follow goes with the door open", went and cat.state["location"] == "in_transit")

# inbound leg landing
door["open"] = False
at("shore")
cat._depart("indoors", "watching", "", 1000.0, "clear", "calm")
land()
check("inbound leg ends at the door", cat.state["location"] == "doorstep" and cat.state["activity"] == "at the door, asking in"
      and cat.state["_was_in"] is False)
door["open"] = True
at("shore")
cat._depart("indoors", "watching", "", 1000.0, "clear", "calm")
land()
check("inbound leg lands indoors with the door open", cat.state["location"] == "indoors")

# mid-leg re-aim
door["open"] = False
at("shore")
cat._depart("wood", "watching", "", 1000.0, "clear", "calm")
done = cat_ears._begin(cat.state, 1000.0, "call", "his call", "indoors", "coming to your call", "expectant")
land()
check("re-aim indoors ends at the door", bool(done.get("re_aimed")) and cat.state["location"] == "doorstep")

# live gap still lets a leg in, out of sight
cat_hole.cat_hole_live = lambda: True
at("shore")
cat._depart("indoors", "watching", "", 1000.0, "clear", "calm")
land()
check("live gap: lands at a hidden indoor spot", cat.state["location"] in ("under_the_bed", "cupboard_top", "under_desk"))

# the tick gate must not rewrite her location while a leg is live
src = Path(cat.__file__).read_text(encoding="utf-8")
check("tick gate skips a live leg", 'if not _sl.door_open() and not state.get("transit") and _was_in' in src)

print(f"{len(fails)} failed")
sys.exit(1 if fails else 0)
