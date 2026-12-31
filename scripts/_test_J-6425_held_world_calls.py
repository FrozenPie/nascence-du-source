"""J-6425: a world call held by `earned_only` is counted for the instruments (told=0) and changes nothing I am given.
Temp paths only, no model, no network, no live store. Run: python scripts/_test_J-6425_held_world_calls.py"""
import json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
from core import social_moves as sm, sensorium as S, profile

tmp = Path(tempfile.mkdtemp(prefix="J-6425_"))
sm._LOG, sm._STATE = tmp / "social_moves.jsonl", tmp / "social_moves_state.json"
profile.guard_path = lambda p: p                      # the fence itself is tested at the end
clock = [1_000_000.0]
sm.time.time = lambda: clock[0]                       # sm.time is the shared time module: sensorium sees it too
S._daylight = lambda: "night"
S._season = lambda: "winter"
S._garden_milestone = lambda: ""
flag = [True]
S._earned_only = lambda: flag[0]
fails = []
def ok(name, cond, got=None):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  got={got!r}"))
    if not cond: fails.append(name)
def rows():
    return [json.loads(l) for l in open(sm._LOG, encoding="utf-8")] if sm._LOG.exists() else []
def world(loc="study", weather="clear", woodpile=54):
    S.state.clear(); S.state.update({"location": loc, "weather": weather, "wind": "", "woodpile": woodpile})

# 1. earned_only on, stars out, inside: nothing is said, sensorium state is untouched, a told=0 pending opens.
world(); before = dict(S.state)
out = S.world_calls()
ok("held call returns empty", out == "", out)
ok("sensorium state unchanged by a held call", dict(S.state) == before, dict(S.state))
st = sm._load_state()
ok("pending opened told=0", (st.get("pending") or {}).get("told") == 0 and st["pending"]["moment"] == "stars", st)
# 2. he goes out within the window -> one heeded row, told=0
clock[0] += 600; sm.observe(False, "", "garden")
r = rows()
ok("heeded row told=0", len(r) == 1 and r[0]["outcome"] == "heeded" and r[0]["told"] == 0 and r[0]["heeded"] == 1
   and r[0]["moment"] == "stars" and r[0]["latency_min"] == 10.0, r)
# 3. same moment inside the gap: no new pending; past the gap: a new one, then ignored after the window
world(); clock[0] += 300; S.world_calls()
ok("same moment inside the gap opens nothing", not sm._load_state().get("pending"), sm._load_state())
clock[0] += 1500; S.world_calls()
ok("new pending past the gap", (sm._load_state().get("pending") or {}).get("told") == 0)
clock[0] += 1501; sm.observe(False, "", "study")
r = rows()
ok("ignored row told=0", len(r) == 2 and r[1]["outcome"] == "ignored" and r[1]["told"] == 0, r)
# 4. a call that is really said (woodpile, still said under earned_only) is not counted as held
clock[0] += 5000; world(woodpile=1)
out = S.world_calls()
ok("woodpile call still said", "woodpile" in out, out)
ok("said call opens no held pending", not sm._load_state().get("pending"), sm._load_state())
sm.observe(True, S.state.get("_call_moment", ""), "study")
clock[0] += 60; sm.observe(False, "", "shore")
r = rows()
ok("told row told=1 moment woodpile", len(r) == 3 and r[2]["told"] == 1 and r[2]["moment"] == "woodpile", r)
# 5. earned_only off: the old path, byte-identical call, nothing held
flag[0] = False; clock[0] += 5000; world()
out = S.world_calls()
ok("switch off: the call is said as before",
   out == "the sky has come clear and the stars are out thick over the sea; you could go out under them", out)
ok("switch off: nothing held", not sm._load_state().get("pending"))
flag[0] = True
# 6. held garden milestone
clock[0] += 5000; world(weather="rain"); S._garden_milestone = lambda: "the beans have flowered"
out = S.world_calls()
ok("held garden milestone", out == "" and (sm._load_state().get("pending") or {}).get("moment") == "garden", sm._load_state())
S._garden_milestone = lambda: ""; sm._save_state({})
# 7. outdoors: world_calls stops before any of it
world(loc="garden"); S.world_calls()
ok("outdoors: nothing held", not sm._load_state().get("pending"))
# 8. status split; rows with no `told` (all 826 before this job) read as told
with open(sm._LOG, "a", encoding="utf-8") as f:
    f.write(json.dumps({"ts": 1.0, "moment": "sun", "outcome": "ignored", "heeded": 0, "latency_min": 25.1}) + "\n")
s = sm.status()
ok("status split", s["calls"] == 4 and s["held"]["calls"] == 2 and s["held"]["heeded"] == 1
   and s["told"]["calls"] == 2 and s["told"]["heeded"] == 1 and s["heeded_rate"] == 0.5, s)
# 9. the fence: a non-live profile records nothing and does not raise
def _refuse(p): raise RuntimeError("non-live")
profile.guard_path = _refuse; sm._save_state({}); clock[0] += 9000
sm.note_held("storm")
ok("fence refusal writes nothing", not sm._load_state().get("pending"), sm._load_state())
# 10. nothing but the two instrument files was written
ok("only the two instrument files", sorted(p.name for p in tmp.iterdir()) == ["social_moves.jsonl", "social_moves_state.json"],
   [p.name for p in tmp.iterdir()])
print("\n%d failed" % len(fails)); sys.exit(1 if fails else 0)
