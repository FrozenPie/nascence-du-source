"""J-5970: Travis's body (slices A and B), NASCENCE_TRAVIS_BODY. Isolated: every store the code touches is a stub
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

TMP = Path(tempfile.mkdtemp(prefix="x_J-5970_"))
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

# ---- flag OFF: unchanged behaviour
os.environ.pop("NASCENCE_TRAVIS_BODY", None)
reset(ago=5.0); C._state["present"] = False
C.note_activity("x")
check("off: arrival event still emitted", any(isinstance(e, tuple) for e in C._pending_events))
reset(ago=2 * 3600)
C.is_present()
check("off: 30 min lapse still emits leave", not C._state["present"] and any(isinstance(e, tuple) for e in C._pending_events))

# ---- flag ON
os.environ["NASCENCE_TRAVIS_BODY"] = "1"
reset(ago=2 * 3600)
check("on: 2h idle is still present (slow fade)", C.is_present())
check("on: strength fell but not gone", 0.2 < B.strength(C._state) < 0.5, B.strength(C._state))
check("on: no leave event at 2h", not C._pending_events)
check("on: presence line only where he is", "by the hearth" in (C.presence_line("study") or "") and C.presence_line("garden") is None)
reset(ago=4 * 3600)
check("on: past the fade he is simply gone, silently", (not C.is_present()) and not C._pending_events and C.presence_line("study") is None)
reset(ago=4 * 3600); C.note_activity("exchange")
check("on: activity brings him back with no arrive event", C.is_present() and not C._pending_events and B.strength(C._state) > 0.99)
reset(); r = C.set_present(False)
check("on: I'm away is silent", r["ok"] and not C.is_present() and not C._pending_events)

# fire: sight inside, smoke from the garden, nothing from the wood
reset(du="study"); sens.state["fire"] = "out"
r = C.perform_action("light_fire")
check("fire lit (body)", r["ok"] and sens.state["fire"] == "burning", r)
ev = list(C._pending_events)
def render_all(du):
    return " ".join(x for x in (C._render_event(e, du) for e in ev) if x)
check("fire: Du in study sees it", "match" in render_all("study"))
check("fire: Du in garden gets smoke only", "smoke" in render_all("garden") and "Travis kneels" not in render_all("garden"))
check("fire: Du in wood gets nothing", render_all("wood") == "")
ev[0]["s"] = 0.3
check("fire: weaker smoke when faded", "faintest" in render_all("garden"))
ev[0]["s"] = 0.05
check("fire: no smoke when nearly gone", render_all("garden") == "")

# tea waits for fire (J-5967): no kettle on a cold grate
reset(); sens.state["fire"] = "out"; room["water"] = 1.0
r = C.perform_action("brew_tea")
check("tea refused on a cold grate, no percept", (not r["ok"]) and not C._pending_events and room["water"] == 1.0, r)
sens.state["fire"] = "burning"
r = C.perform_action("brew_tea")
check("tea brewed on a burning fire; kettle heard from the garden", r["ok"] and "kettle" in " ".join(
    x for x in (C._render_event(e, "garden") for e in C._pending_events) if x))
C._pending_events.clear()

# sweep that found nothing makes no sound
reset(); room["floor_dust"] = 0.0
C.perform_action("sweep_floor")
check("sweep with nothing to sweep is silent from afar", C.consume_witnessed_event("garden") is None)
reset(); room["floor_dust"] = 1.0
C.perform_action("sweep_floor")
check("sweep heard faintly from the garden", "broom" in (C.consume_witnessed_event("garden") or ""))

# water: fetched outside, carried in; Du inside sees him at the barrel
reset(); room["water"] = 0.0
r = C.perform_action("fetch_water")
check("water starts an errand, not an instant refill", r["ok"] and r.get("errand") and room["water"] == 0.0, r)
check("leave seen from the garden", "cottage door opens" in (C.consume_witnessed_event("garden") or ""))
er = C._state["errand"]
for st in er["stages"]: st["at"] = time.time() - 1   # walk it all
C._advance()
check("water in the pail at home, errand done", room["water"] == 1.0 and not C._state["errand"] and barrel["barrel"] < 0.5)
got = C.consume_witnessed_event("study") or ""
check("Du in study saw the barrel and the return", "pail" in got, got)

# busy: a second button during the errand is refused, nothing cancelled
reset(); room["water"] = 0.0; C.perform_action("fetch_water")
r = C.perform_action("light_fire")
check("second deed reports busy, first goes on", (not r["ok"]) and r.get("errand") and bool(C._state["errand"]))

# message reach
reset(du="study", place="study"); check("message at study heard", C.message_reach()["delivered"])
reset(du="garden"); check("message at garden heard", C.message_reach()["delivered"])
reset(du="wood"); r = C.message_reach()
check("message at wood: not delivered, a call", (not r["delivered"]) and "calling his name" in r["note"])
check("call is heard as a voice from the wood only", "calling your name" in (C.consume_witnessed_event("wood") or ""))
reset(du="shore"); r = C.message_reach()
check("message at shore: not heard at all", (not r["delivered"]) and "at all" in r["note"] and C.consume_witnessed_event("shore") is None)
os.environ.pop("NASCENCE_TRAVIS_BODY")
reset(du="shore"); check("flag off: message always delivered", C.message_reach()["delivered"])

after = fp()
check("live data/ top level unchanged", before == after, str({k for k in set(before) | set(after) if before.get(k) != after.get(k)}))
print(f"FAILS={FAILS}")
sys.exit(1 if FAILS else 0)
