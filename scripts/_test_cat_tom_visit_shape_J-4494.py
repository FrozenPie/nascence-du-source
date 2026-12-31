"""J-4494 (D-0881 Q1): the tom's visit shape (wall -> step -> saucer), flag cat_tom_visit_shape, default OFF.
HERMETIC: state/ledger/flags redirected to a temp dir. Run: python scripts/_test_cat_tom_visit_shape_J-4494.py"""
from __future__ import annotations
import json, random, sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                   # noqa: E402  BEFORE anything else
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
from core import cat_tom as T                 # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="j4494_"))
T._STATE_F, T._LEDGER, T._FLAGS_F = tmp / "s.json", tmp / "l.jsonl", tmp / "flags.json"
T._save = lambda: None
fails = []
def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok: fails.append(name)

def setflag(v):
    T._FLAGS_F.write_text(json.dumps({"cat_tom_visit_shape": v}), encoding="utf-8")
    T._flags_cache["ts"] = 0.0

def wall_visit(since):
    T.state.clear(); T.state.update({"location": "wall", "activity": "sitting", "visit": {"since": since, "until": since + 3600, "where": "wall"}})

now = time.time()
random.seed(1)
setflag(False)
wall_visit(now - 3000)
check("flag off by default-off: no come-down", not any(T.after_visit_come_down(now, {}) for _ in range(200)) and T.state["location"] == "wall")
T._FLAGS_F.unlink(); T._flags_cache["ts"] = 0.0
check("no flag file -> off", T.visit_shape_on() is False)
setflag(True)
wall_visit(now - 60)
check("too early on the wall: stays", not any(T.after_visit_come_down(now, {}) for _ in range(200)))
wall_visit(now - 3000)
T.state["visit"]["fight"] = {"settled": False}
check("fight in hand: stays", not any(T.after_visit_come_down(now, {}) for _ in range(200)))
wall_visit(now - 3000)
check("her reaction in hand: stays", not any(T.after_visit_come_down(now, {"activity": T.HER_STANDOFF}) for _ in range(200)))
wall_visit(now - 3000)
moved = any(T.after_visit_come_down(now, {}) for _ in range(200))
check("comes down to the step", moved and T.state["location"] == "doorstep" and T.state["visit"]["stepped"] == "doorstep")
check("not again once stepped", not T.after_visit_come_down(now, {}))
wall_visit(now - 3000)
check("food in the saucer: on to the saucer at once", T.after_visit_come_down(now, {"saucer": {"has_food": True}}) and T.state["location"] == "saucer" and T.state["visit"]["eat_at"] > now)
rows = [json.loads(l) for l in T._LEDGER.read_text(encoding="utf-8").splitlines()]
check("ledger rows visit_shape", sum(r["kind"] == "visit_shape" for r in rows) == 2)
check("never names or tames him", not T.state.get("named") and not T.state.get("tamed"))
print("FAILED:", fails) if fails else print("ALL OK")
sys.exit(1 if fails else 0)
