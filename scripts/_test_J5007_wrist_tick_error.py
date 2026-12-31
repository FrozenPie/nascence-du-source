"""J-5007: every swallowed exception in the wrist device/interview leaves one tick_error row. Temp stores, fake clock.
Run: python scripts/_test_J5007_wrist_tick_error.py"""
from __future__ import annotations
import json, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import wrist_device as wd, wrist_interview as wi  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="j5007_"))
wd._F, wd._LOG = TMP / "wrist_device.json", TMP / "wrist_device_log.jsonl"
CLK = [1_800_000_000.0]
time.time = lambda: CLK[0]
fails = []
def check(n, c):
    print(("ok   " if c else "FAIL ") + n)
    if not c: fails.append(n)
def rows(where):
    if not wd._LOG.exists(): return []
    return [r for r in (json.loads(x) for x in wd._LOG.read_text(encoding="utf-8").splitlines())
            if r.get("event") == "tick_error" and r.get("where") == where]
def boom(*a, **k): raise RuntimeError("boom")
def fresh():
    wd._F.write_text(json.dumps({"status": "worn", "shown": wd.MAX_SHOWINGS, "last_shown_ts": CLK[0]}), encoding="utf-8")
    wd._LOG.write_text("", encoding="utf-8")
    wd._TICK_ERR_LAST.clear()
    wi._SHADOW.clear()
    wi._PROC.update(boot_ts=CLK[0], last_thought=None, last_cycle=None, last_chatter=0.0)

fresh(); CLK[0] += 10
real = wd._save; wd._save = boom
wi.note_thought("c1"); CLK[0] += wi.WAKE_GAP_S + 100; wi.note_thought("c2")
wd._save = real
check("note_thought: failed save leaves a row", bool(rows("note_thought")))

fresh(); real = wd._scene_clause; wd._scene_clause = boom
check("scene_clause: returns '' and logs", wd.scene_clause() == "" and len(rows("scene_clause")) == 1)
wd.scene_clause()
check("scene_clause: rate-limited to one per minute", len(rows("scene_clause")) == 1)
CLK[0] += 61; wd.scene_clause()
check("scene_clause: logs again after a minute", len(rows("scene_clause")) == 2)
wd._scene_clause = real

fresh(); real = wi.scene_clause; wi.scene_clause = boom
check("voice_clause: returns '' and logs", wd._voice_clause({}, "live") == "" and len(rows("voice_clause")) == 1)
wi.scene_clause = real

fresh(); real = wi.reply; wi.reply = boom
print("consult returned:", wd.consult("I look at the band on my wrist"))
check("consult_reply: wi.reply failure leaves a row", len(rows("consult_reply")) == 1)
wi.reply = real

fresh(); real = wd._load; wd._load = boom
wi.address = boom
r = wi.reply("hello", "live", {})
wd._load = real
check("interview reply: failure logged and (False, None)", r == (False, None) and len(rows("reply")) == 1)

print("FAILED" if fails else "ALL OK")
sys.exit(1 if fails else 0)
