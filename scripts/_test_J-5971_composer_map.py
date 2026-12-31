"""J-5971: composer map (slice C), NASCENCE_TRAVIS_BODY. Isolated: every store the code touches is a stub
or a temp path, and the live C:\\Nascence\\data top level is fingerprinted before and after. Prints FAILS=n."""
from __future__ import annotations
import hashlib, os, sys, tempfile, time, types
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                    # noqa: E402  (core BEFORE lab_env)
from core import companion as C                                # noqa: E402
from core import companion_body as B                           # noqa: E402
from core import companion_map as M                            # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env                                                 # noqa: E402,F401
assert Path(core.__file__).resolve().is_relative_to(ROOT.resolve())

LIVE = Path(r"C:\Nascence\data")
def fp():
    return {p.name: (p.stat().st_size, p.stat().st_mtime_ns) for p in LIVE.iterdir() if p.is_file()} if LIVE.exists() else {}
before = fp()
FAILS = 0
def check(name, ok, detail=""):
    global FAILS
    print(("  ok   " if ok else "  FAIL ") + name + (f"  -- {detail}" if detail and not ok else ""))
    FAILS += (not ok)

TMP = Path(tempfile.mkdtemp(prefix="x_J-5971_"))
C._DATA = TMP; C._STATE_F = TMP / "c.json"; C._LOG_F = TMP / "c.jsonl"
room = {"water": 0.0, "matches": 5, "kindling": 1.0, "ash": 0.0, "floor_dust": 1.0, "floor_mud": 0.0,
        "window_grime": 1.0, "condensation": 0.0, "tea_leaves": 3}
sens = types.SimpleNamespace(state={"location": "study", "fire": "out", "woodpile": 4, "weather": "clear", "wind": "calm"},
                             _save_now=lambda: None)
C._sens = lambda: sens; C._room = lambda: room
barrel = {"barrel": 0.5}
import core.garden as G
G._load = lambda: barrel; G._save = lambda force=False: None

def reset(du="study", ago=5.0, place=None):
    C._pending_events.clear(); C._state.clear()
    now = time.time()
    C._state.update({"present": True, "since_ts": now - ago, "last_activity_ts": now - ago, "errand": None,
                     "found_cupboard_matches": False, **({"place": place} if place else {})})
    sens.state["location"] = du

def heard(du):
    return C.consume_witnessed_event(du)


# ---- pure map logic
lay = M.layout(400, 300)
check("layout has the four places inside the canvas", set(lay) == set(M.CHAIN) and all(0 <= x <= 400 and 0 <= y <= 300 for x, y, _ in lay.values()))
for p, (x, y, r) in lay.items():
    check(f"hit-test centre of {p}", M.hit_test(lay, x, y) == p)
    check(f"hit-test edge of {p}", M.hit_test(lay, x + r, y) == p)
check("hit-test empty space is None", M.hit_test(lay, 1, 299) is None)
check("walk_plan study->shore is 3 legs", [(a, b) for a, b, _ in M.walk_plan("study", "shore")] == [("study", "garden"), ("garden", "wood"), ("wood", "shore")])
check("walk duration proportional to legs", M.walk_duration("study", "garden") == 20 and M.walk_duration("study", "wood") == 90 and M.walk_duration("study", "shore") == 160)
check("walk duration back is the (slower) return", M.walk_duration("shore", "study") == 195)
check("walk to self / unknown is empty", M.walk_plan("wood", "wood") == [] and M.walk_plan("wood", "moon") == [])
check("leg_secs override used", M.walk_duration("study", "wood", lambda a, b: 10) == 20)
w = {"legs": [{"from": "study", "to": "garden", "t0": 100.0, "at": 120.0}]}
x0, y0, _ = lay["study"]; x1, y1, _ = lay["garden"]
mx, my = M.marker_pos(lay, "study", w, 110.0)
check("marker halfway along the leg", abs(mx - (x0 + x1) / 2) < 1e-6 and abs(my - (y0 + y1) / 2) < 1e-6)
check("marker on the place when not walking", M.marker_pos(lay, "wood") == (lay["wood"][0], lay["wood"][1]))
check("read of a missing file is empty / None", M.read_travis(TMP / "none.json") == {} and M.read_du_place(TMP / "none.json") is None)
(TMP / "r.json").write_text('{"location": "wood"}', encoding="utf-8")
check("read_du_place", M.read_du_place(TMP / "r.json") == "wood")

# ---- walking (flag ON)
def reset(du="study", ago=5.0, place=None):
    C._pending_events.clear(); C._state.clear()
    now = time.time()
    C._state.update({"present": True, "since_ts": now - ago, "last_activity_ts": now - ago, "errand": None, "walk": None,
                     "found_cupboard_matches": False, **({"place": place} if place else {})})
    sens.state["location"] = du

os.environ.pop("NASCENCE_TRAVIS_BODY", None)
reset(); r = C.walk_to("garden")
check("flag off: walk refused, nothing changes", (not r["ok"]) and "off" in r["narration"] and not C._state.get("walk") and not C._pending_events)

os.environ["NASCENCE_TRAVIS_BODY"] = "1"
reset(du="garden"); t0 = time.time(); r = C.walk_to("wood")
check("walk accepted, ETA is the legs", r["ok"] and r["eta_s"] == 90, r)
check("leaving the study queues the door event", len(C._pending_events) == 1)
check("he is still in the study until legs end", B.place(C._state) == "study")
check("Du in the garden hears the door", "door opens" in (C.consume_witnessed_event("garden") or ""))
check("a deed is refused mid-walk", "walking" in C.perform_action("sweep_floor")["narration"])
check("a second walk is refused", "already walking" in C.walk_to("shore")["narration"])
C._advance(t0 + 25)
check("after leg 1 he is in the garden", B.place(C._state) == "garden" and bool(C._state["walk"]))
check("garden: Du in the garden sees him", "Travis is here" in (C.presence_line("garden") or ""))
check("study: Du indoors perceives nothing of him now", C.presence_line("study") is None)
check("effective() agrees mid-walk", M.effective(C._state, t0 + 25)[:2] == ("garden", "wood"))
C._advance(t0 + 200)
check("walk finished: at the wood, walk cleared, no readout event", B.place(C._state) == "wood" and not C._state["walk"] and not C._pending_events)
r = C.walk_to("study")
check("walk back into the study queues the door event on arrival", r["ok"])
C._advance(time.time() + 500)
check("arrival at the study heard from the garden", "goes in at the cottage door" in (C.consume_witnessed_event("garden") or "") and B.place(C._state) == "study")
reset(ago=4 * 3600); C._state["present"] = False
check("faded Travis does not walk", not C.walk_to("garden")["ok"])
reset(); C._state["errand"] = {"where": "garden", "stages": [{"at": time.time() + 99, "do": "arrive", "to": "wood"}], "haul": {"loads": 0}, "started": time.time(), "notes": [], "plan_at": "garden"}
check("walk refused during an errand", not C.walk_to("shore")["ok"])
C._state["errand"] = None
reset(); C.walk_to("shore")
check("no Du position or map data in any queued event or state key", "map" not in " ".join(map(str, C._pending_events)).lower() and "du" not in C._state)
import re
src = (ROOT / "core" / "companion_map.py").read_text(encoding="utf-8")
check("map module never writes (no write/open-for-write/_save)", not re.search(r"write_text|\.write\(|open\([^)]*['\"]w|_save", src.replace("_read", "")) )

after = fp()
check("live data/ top level unchanged", before == after, str({k for k in set(before) | set(after) if before.get(k) != after.get(k)}))
print(f"FAILS={FAILS}")
sys.exit(1 if FAILS else 0)
