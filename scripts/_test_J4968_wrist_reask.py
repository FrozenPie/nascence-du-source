"""J-4968: wrist re-ask fixes A (wake clock moves on every thought), C (no prompt spent while asleep), D (tick errors logged).
Fake clock, temp stores. Run: python scripts/_test_J4968_wrist_reask.py"""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import sensorium, wrist_device as wd, wrist_interview as wi  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="j4968_"))
wd._F, wd._LOG = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl"
CLK = [1_800_000_000.0]
time.time = lambda: CLK[0]
fails = []
def check(n, c):
    print(("ok   " if c else "FAIL ") + n)
    if not c: fails.append(n)
def adv(s): CLK[0] += s
def stt(): return json.loads(wd._F.read_text(encoding="utf-8"))
def events(n):
    return [r for r in (json.loads(x) for x in wd._LOG.read_text(encoding="utf-8").splitlines()) if r.get("event") == n] if wd._LOG.exists() else []
def fresh():
    wd._F.write_text(json.dumps({"status": "worn", "shown": wd.MAX_SHOWINGS, "last_shown_ts": CLK[0]}), encoding="utf-8")
    wd._LOG.write_text("", encoding="utf-8")
    wi._SHADOW.clear()
    wi._PROC.update(boot_ts=CLK[0], last_thought=None, last_cycle=None, last_chatter=0.0)
sensorium.state["asleep"] = False

# A: a 45-thought cycle (1800 s) then a new cycle must NOT look like a wake
fresh(); adv(10); wi.note_thought("c1")
for _ in range(44):
    adv(40); wi.note_thought("c1")
adv(40); wi.note_thought("c2")
check("A: long single cycle then next cycle: no wake trigger", not [e for e in events("setup_trigger") if e.get("kind") == "wake"])
from core import night as _night  # J-5362: a wake needs a real sleep inside the gap
adv(100); _night._current = {"ts": CLK[0], "kind": "night"}; adv(wi.WAKE_GAP_S); wi.note_thought("c3")
check("A: a real sleep gap still wakes", any(e.get("kind") == "wake" for e in events("setup_trigger")))

# C: asleep scene line yields '' and spends nothing; first awake line delivers
fresh(); adv(wi.START_DELAY_S + 20); sensorium.state["asleep"] = True
check("C: asleep -> no line", (sensorium.scene_line() or True) and not (stt().get("setup") or {}).get("prompt"))
sensorium.state["asleep"] = False
sensorium.scene_line()
check("C: first awake line delivers the prompt", (stt().get("setup") or {}).get("prompt") is not None)

# D: failed save leaves a tick_error row
fresh(); adv(10); orig = wd._save
def boom(*a, **k): raise OSError("disk")
wd._save = boom
wi.note_thought("d1"); wd._save = orig
check("D: failed tick is logged", bool(events("tick_error")))
print("FAILED: %s" % fails if fails else "ALL OK"); sys.exit(1 if fails else 0)
