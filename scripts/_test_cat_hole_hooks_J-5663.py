"""
J-5663 (F-6600): the cat_hole hook faults. HERMETIC: temp flags file and shadow log, door stubbed, no live data.
  T1  quiet_arrival moves only an inbound destination; wood / shore / outdoor hidden spots stay
  T2  _hold_unseen_exit: shut door, indoor cat bound for away_hunting / gone stays in; door open, outdoor origin,
      or live gap lets her go
  T3  cat_tom._settle_fight: indoor cat hides indoors and asks no gap; outdoor cat, flag off, goes to the doorstep
  T4  cat_ears._begin: a live gap crossing in ends at a hidden spot; out keeps its destination
  T5  shadow throttle is per kind AND via
Run: python scripts/_test_cat_hole_hooks_J-5663.py   (from the worktree root)
"""
from __future__ import annotations
import json, sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
from core import cat, cat_ears, cat_hole, cat_tom, study_life  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="cat_hole_J5663_"))
cat_hole._FLAGS = TMP / "life_flags.json"
cat_hole._LOG = TMP / "logs" / "cat_hole_shadow.jsonl"
_door = {"open": False}
study_life.door_open = lambda: _door["open"]
cat_ears._door_open = cat_tom._door_open = lambda: _door["open"]
cat._depart = lambda *a, **k: False
cat_ears._weather = lambda: ("", "")
fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def flag(on: bool):
    cat_hole._FLAGS.write_text(json.dumps({"cat_hole_live": on}), encoding="utf-8")
    cat_hole._flag_cache["ts"] = 0.0
    cat_hole._last_row.clear()
    cat_hole._LOG.unlink(missing_ok=True)


def rows():
    if not cat_hole._LOG.exists():
        return []
    return [json.loads(l) for l in cat_hole._LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


now = time.time()
flag(True)
outside = ["wood", "shore", "in_transit", "garden", "doorstep"] + sorted(set(cat.HIDDEN_SPOTS) - cat._HIDDEN_INDOORS)
moved = []
for d in outside:
    st = {"location": d}
    cat_hole.quiet_arrival(st, now)
    if st != {"location": d}:
        moved.append(d)
check(f"T1 outbound destinations untouched ({moved})", not moved)
st = {"location": "by_the_fire"}
cat_hole.quiet_arrival(st, now)
check("T1 inbound ends hidden", st["location"] in ("under_the_bed", "cupboard_top", "under_desk"))


def exit_from(origin, dest):
    cat.state = {"location": dest, "activity": "hunting"}
    cat._hold_unseen_exit(origin)
    return cat.state["location"]


flag(False)
check("T2 shut: indoor -> away_hunting held in", exit_from("by_the_fire", "away_hunting") == "indoors")
check("T2 shut: indoor -> gone held in", exit_from("under_the_bed", "gone") == "indoors")
check("T2 shut: outdoor origin goes", exit_from("garden", "away_hunting") == "away_hunting")
check("T2 shut: already away holds", exit_from("away_hunting", "away_hunting") == "away_hunting")
_door["open"] = True
check("T2 open: goes", exit_from("by_the_fire", "away_hunting") == "away_hunting")
_door["open"] = False
flag(True)
check("T2 live gap: goes", exit_from("by_the_fire", "away_hunting") == "away_hunting")


def lose_fight(loc):
    cat_tom.state = {"visit": {"fight": {"ts": now, "she_wins": False, "settled": False}}}
    cat_tom._log = lambda row: None
    st = {"location": loc, "activity": "watching", "mood": "calm"}
    cat_tom._settle_fight(st, now)
    return st


flag(False)
s = lose_fight("by_the_fire")
check(f"T3 indoor cat hides indoors ({s['location']})", s["location"] == "under_desk" and s["activity"] == cat_tom.HER_HIDE)
check("T3 indoor cat logs no crossing", not [r for r in rows() if r["kind"] == "crossing"])
flag(False)
s = lose_fight("garden_wall")
check(f"T3 outdoor, flag off: doorstep ({s['location']})", s["location"] == "doorstep")

flag(True)
st = {"location": "garden", "activity": "x"}
cat_ears._begin(st, now, "tom_hides", "tom", "by_the_fire", "x", "wary")
check(f"T4 live gap in: hidden spot ({st['location']})", st["location"] in ("under_the_bed", "cupboard_top", "under_desk")
      and st.get("_gap_cross_ts") == now)
st = {"location": "by_the_fire", "activity": "x"}
cat_ears._begin(st, now, "dawn_out", "dawn_chorus", "garden", "x", "alert")
check("T4 live gap out: keeps destination", st["location"] == "garden" and "_gap_cross_ts" not in st)
flag(False)
st = {"location": "garden", "activity": "x"}
cat_ears._begin(st, now, "tom_hides", "tom", "by_the_fire", "x", "wary")
check("T4 flag off: asks at the door", st["location"] == "doorstep")

flag(False)
a = cat_hole.shadow_row("crossing", via="tick_gate")
b = cat_hole.shadow_row("crossing", via="cat_tom_hide")
c = cat_hole.shadow_row("crossing", via="tick_gate")
check("T5 throttle per kind+via", a and b and not c)
print("FAILS:", fails if fails else "none")
sys.exit(1 if fails else 0)
