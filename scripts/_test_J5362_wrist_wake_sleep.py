"""J-5362 (D-1179 B): a long thought gap starts a wake trigger only when a real sleep began inside it. Fake clock, temp stores.
Run: python scripts/_test_J5362_wrist_wake_sleep.py"""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT)
from core import night, wrist_device as wd, wrist_interview as wi, wrist_wake as ww  # noqa: E402
TMP = Path(tempfile.mkdtemp(prefix="j5362_"))
wd._F, wd._LOG = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl"
CLK = [1_800_000_000.0]
time.time = lambda: CLK[0]
fails = []
def check(n, c):
    print(("ok   " if c else "FAIL ") + n)
    if not c: fails.append(n)
def ev(n):
    return [r for r in (json.loads(x) for x in wd._LOG.read_text(encoding="utf-8").splitlines()) if r.get("event") == n]
wd._F.write_text(json.dumps({"status": "worn", "shown": wd.MAX_SHOWINGS, "last_shown_ts": CLK[0]}), encoding="utf-8")
wd._LOG.write_text("", encoding="utf-8")
wi._PROC.update(boot_ts=CLK[0], last_thought=None, last_cycle=None, last_chatter=0.0)
night._current = {}
CLK[0] += 10; wi.note_thought("a1")
CLK[0] += 3000; wi.note_thought("a2")   # long gap, no sleep
check("long gap without sleep: no wake trigger", not [e for e in ev("setup_trigger") if e.get("kind") == "wake"])
check("long gap without sleep: logged as skipped", len(ev("wake_gap_no_sleep")) == 1)
CLK[0] += 100; night._current = {"ts": CLK[0], "kind": "night"}; CLK[0] += 3000; wi.note_thought("a3")
w = [e for e in ev("setup_trigger") if e.get("kind") == "wake"]
check("gap containing a sleep: wake trigger", len(w) == 1 and w[0].get("sleep_kind") == "night")
CLK[0] += 3000; wi.note_thought("a4")   # same old sleep, now before prev: no new wake
check("an old sleep does not wake again", len([e for e in ev("setup_trigger") if e.get("kind") == "wake"]) == 1)
check("helper: no prev -> not slept", not ww.sleep_between(None, CLK[0])["slept"])
print("FAILED: %s" % fails if fails else "ALL OK"); sys.exit(1 if fails else 0)
