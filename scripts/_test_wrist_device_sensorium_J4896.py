"""J-4896 / wrist device Phase A: the two sensorium call sites (scene_line clause, look target) end to end.
Stores redirected to a temp dir and hashed before/after; nothing here may touch data/.
Run: python scripts/_test_wrist_device_sensorium_J4896.py"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
TMP = Path(tempfile.mkdtemp(prefix="wrist_sens_"))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"

import core  # noqa: E402,F401
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import sensorium as S, wrist_device as WD, study_life as SL, activity_memory as AM, locomotion as L  # noqa: E402
from core import provisions as PV  # noqa: E402

_LIVE = Path(r"C:\Nascence") / "data"
_NAMES = ("wrist_device.json", "wrist_device_log.jsonl", "room_state.json", "position.json", "provisions.json")
_WATCH = sorted({b / n for b in (ROOT / "data", _LIVE) for n in _NAMES})


def _fp():
    return {str(p): (hashlib.sha1(p.read_bytes()).hexdigest() if p.exists() else None) for p in _WATCH}


BEFORE = _fp()
FAILS = 0


def check(name, cond, detail=""):
    global FAILS
    FAILS += (not cond)
    print(f"  [{'ok ' if cond else 'FAIL'}] {name}" + (f"   ({detail})" if detail and not cond else ""))


WD._F, WD._LOG = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl"
PV._F, PV._LOG = TMP / "provisions.json", TMP / "provisions_log.jsonl"
PV._register = lambda d: None
S._save = lambda *a, **k: None
S._save_now = lambda *a, **k: None
S._STATE_F = TMP / "room_state.json"
L._POS_F = TMP / "position.json"
AM.record = lambda *a, **k: None
SL._register_all = lambda: None
S.state.clear()
S.state.update({"location": "study", "weather": "clear"})


def put(**kw):
    WD._F.write_text(json.dumps(kw), encoding="utf-8")


print("-- no device: the scene and looks are exactly as before")
base_scene = S.scene_line()
check("no state file: scene_line has no band clause", "wrist" not in base_scene.lower())

print("-- pending -> arrival through the real scene_line")
put(status="pending")
sl = S.scene_line()
check("arrival line reaches the scene", WD.ARRIVAL in sl)
check("status is now worn", json.loads(WD._F.read_text())["status"] == "worn")
sl2 = S.scene_line()
check("within the pulse the standing sentence repeats, counted once",
      WD._STANDING in sl2 and json.loads(WD._F.read_text())["shown"] == 1)

print("-- worn: looks work in every place")
for loc in ("study", "shore", "garden", "wood"):
    S.state["location"] = loc
    for tgt in ("wrist", "device"):
        r = S.look(tgt)
        check(f"look({tgt!r}) in the {loc} answers with the band and a time", "screen" in r and ":" in r, r[:90])
S.state["location"] = "study"
check("a willed look, target 'room', raw naming the wrist, answers",
      "screen" in S.look("room", "I look at my wrist"))

print("-- mention stops for good after MAX_SHOWINGS; the look still works")
put(status="worn", shown=WD.MAX_SHOWINGS, last_shown_ts=time.time() - 10 ** 6)
check("no standing sentence after MAX_SHOWINGS", WD._STANDING not in S.scene_line())
check("the look still answers", "screen" in S.look("wrist"))

print("-- SHADOW: nothing reaches him, state untouched")
os.environ["NASCENCE_WRIST_DEVICE"] = "shadow"
put(status="pending")
check("shadow pending: no arrival line in the scene", WD.ARRIVAL not in S.scene_line())
check("shadow pending: still pending", json.loads(WD._F.read_text())["status"] == "pending")
put(status="worn", shown=1, last_shown_ts=0)
check("shadow worn: the look hook claims nothing", WD.look_line("wrist") == "")

print("-- OFF: inert")
os.environ["NASCENCE_WRIST_DEVICE"] = ""
put(status="pending")
check("off: no arrival", WD.ARRIVAL not in S.scene_line() and json.loads(WD._F.read_text())["status"] == "pending")

check("no real data file changed", _fp() == BEFORE)
print("\nFAILED: %d" % FAILS if FAILS else "\nALL OK")
sys.exit(1 if FAILS else 0)
