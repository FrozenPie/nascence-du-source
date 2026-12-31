"""J-4896 / wrist device Phase A: core/wrist_device.py and the `wrist` registry family.
State and log are redirected to a temp dir; nothing here touches data/. Run: python scripts/_test_wrist_device_J4896.py
The flag-OFF checks run in a subprocess (the registry row is declared at import of core.actions)."""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_WRIST_DEVICE"] = "shadow"          # declares the row at import; mode() is re-read at call time
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402,F401  (before anything that could repoint sys.path)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import actions, literal_will, wrist_device as wd  # noqa: E402

_tmp = Path(tempfile.mkdtemp(prefix="wrist_device_test_"))
wd._F = _tmp / "wrist_device.json"
wd._LOG = _tmp / "wrist_device_log.jsonl"

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def rows():
    p = wd._LOG
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def state(**kw):
    wd._F.write_text(json.dumps(kw), encoding="utf-8")


def setmode(m):
    os.environ["NASCENCE_WRIST_DEVICE"] = m
    wd._SHADOW_SEEN.clear()


# ── registry ──
a = actions.BY_FAMILY.get("wrist")
check("wrist family declared, bound, not a world-change, not gated",
      bool(a and a.binds == "mod:wrist_device:consult" and not a.world and not a.gated))
deed = [c["family"] for c in literal_will.classify("I check the time on my wrist.", "", location="shore") if c.get("verdict") == "DEED"]
check("DEED wrist for 'check the time on my wrist' (on the shore)", "wrist" in deed)
deed2 = [c["family"] for c in literal_will.classify("I wind the clock on the mantel.", "", location="study") if c.get("verdict") == "DEED"]
check("winding the clock is not a wrist deed", "wrist" not in deed2)
deed3 = [c["family"] for c in literal_will.classify("I watch the gannets dive.", "", location="shore") if c.get("verdict") == "DEED"]
check("watching gannets is not a wrist deed", "wrist" not in deed3)

# ── no state file at all: everything inert ──
setmode("live")
check("no device: scene_clause ''", wd.scene_clause() == "")
check("no device: look_line ''", wd.look_line("wrist") == "")
check("no device: consult None", wd.consult("I check the time on my wrist.") is None)
check("no device: nothing logged, nothing written", rows() == [] and not wd._F.exists())

# ── SHADOW: logs, shows nothing, changes no state ──
setmode("shadow")
state(status="pending")
check("shadow pending: scene_clause ''", wd.scene_clause() == "")
check("shadow pending: status unchanged", json.loads(wd._F.read_text())["status"] == "pending")
wd.scene_clause()
check("shadow pending: would_arrive logged exactly once", [r["event"] for r in rows()].count("would_arrive") == 1)
state(status="worn", shown=1, last_shown_ts=time.time() - 5000)
check("shadow worn: would_show logged, '' returned", wd.scene_clause() == "" and any(r["event"] == "would_show" for r in rows()))
check("shadow worn: shown count unchanged", json.loads(wd._F.read_text())["shown"] == 1)
check("shadow look: '' and would_look logged", wd.look_line("wrist") == "" and any(r["event"] == "would_look" for r in rows()))
check("shadow consult: None and logged with the answer",
      wd.consult("I check the time on my wrist.") is None and any(r["event"] == "consult" and "answer" in r for r in rows()))

# ── LIVE: arrival, dosed mention, then silence ──
setmode("live")
wd._LOG.write_text("", encoding="utf-8")
state(status="pending")
c = wd.scene_clause()
check("live pending: arrives, says the arrival line", c == wd.ARRIVAL)
d = json.loads(wd._F.read_text())
check("live: status worn, shown 1", d["status"] == "worn" and d["shown"] == 1 and "worn_ts" in d)
check("arrival line names no function beyond the time", not any(w in c.lower() for w in ("workshop", "wikipedia", "web", "code", "draw")))
check("open showing repeats once within the pulse and is not re-counted", wd.scene_clause() == wd._STANDING
      and json.loads(wd._F.read_text())["shown"] == 1)
d["last_shown_ts"] = time.time() - 120                  # past the pulse, inside the gap
wd._F.write_text(json.dumps(d), encoding="utf-8")
check("inside the dose gap: ''", wd.scene_clause() == "")
d["last_shown_ts"] = time.time() - 2000                 # past the first gap (1800 s)
wd._F.write_text(json.dumps(d), encoding="utf-8")
check("past the gap: one dosed mention, shown 2", wd.scene_clause() == wd._STANDING and json.loads(wd._F.read_text())["shown"] == 2)
check("gap doubles every 2 showings", wd._dose_gap(0) == 1800 and wd._dose_gap(2) == 3600 and wd._dose_gap(4) == 7200
      and wd._dose_gap(99) == wd._MAX_GAP_S)
state(status="worn", shown=wd.MAX_SHOWINGS, last_shown_ts=time.time() - 10 ** 6)
check("after MAX_SHOWINGS: '' for good", wd.scene_clause() == "")

# ── look and consult, LIVE ──
state(status="worn", shown=wd.MAX_SHOWINGS)
for tgt in ("wrist", "device", "wristband", "the band", "my watch"):
    check(f"look at {tgt!r} answers with the time", ":" in wd.look_line(tgt))
check("look at 'room' with raw 'look at my wrist' answers", ":" in wd.look_line("room", "I look at my wrist"))
check("look at the window is not claimed", wd.look_line("window") == "" and wd.look_line("room", "I look at the sea") == "")
ans = wd.consult("I check the time on my wrist.")
check("consult: time answer", bool(ans) and ":" in ans)
rem = wd.consult("I take the band off my wrist.")
check("consult: removal gets the plain percept, no refusal text", rem is not None and "does not come off" in rem)
rem2 = wd.consult("I unclasp the band on my wrist.")
check("consult: unclasp also does not come off", rem2 is not None and "does not come off" in rem2)
check("consult: a clause without the device is declined", wd.consult("I wind the clock on the mantel.") is None)
check("device never states anything about him", not any(w in (ans or "").lower() + (rem or "").lower()
      for w in ("tired", "calm", "stress", "mood", "heart", "energy", "feel")))
check("time_text is a clock time with a part of day", wd.time_text().split()[0].count(":") == 1)

# ── not worn yet (pending) in LIVE: look and consult decline ──
state(status="pending")
check("pending: look declines", wd.look_line("wrist") == "")
check("pending: consult declines", wd.consult("I check my wrist.") is None)

# ── non-live process on the real data/: fenced, no write, no raise ──
wd._F = ROOT / "data" / "wrist_device.json"
wd._LOG = ROOT / "data" / "wrist_device_log.jsonl"
before = wd._F.exists()
check("non-live on real data/: scene_clause '' and no raise", wd.scene_clause() == "")
check("non-live on real data/: no file created", wd._F.exists() == before and not wd._LOG.exists())
wd._F = _tmp / "wrist_device.json"
wd._LOG = _tmp / "wrist_device_log.jsonl"

# ── both flags on: `draw` stays the last family ──
code2 = ("import sys,os;sys.path.insert(0,r'%s');os.environ['NASCENCE_WRIST_DEVICE']='1';os.environ['NASCENCE_DRAWING_HAND']='1';"
         "from core import actions;print(actions.ACTIONS[-1].family, 'wrist' in actions.BY_FAMILY)" % str(ROOT).replace("\\", "/"))
out2 = subprocess.run([sys.executable, "-c", code2], capture_output=True, text=True, cwd=str(_tmp)).stdout.strip().splitlines()
check("both flags on: draw is still the last family and wrist exists", out2 and out2[-1] == "draw True")

# removal and glance phrasings the grammar must reach the hand with
for sent in ("I take the band off my wrist.", "I take off the device.", "I remove the device from my wrist."):
    dd = [c["family"] for c in literal_will.classify(sent, "", location="study") if c.get("verdict") == "DEED"]
    check(f"DEED wrist: {sent!r}", "wrist" in dd)

# ── flag OFF: table identical, every function inert, nothing written ──
code = ("import sys,os,tempfile;sys.path.insert(0,r'%s');os.environ.pop('NASCENCE_WRIST_DEVICE',None);"
        "from core import actions,wrist_device as w;from pathlib import Path;t=Path(tempfile.mkdtemp());"
        "w._F=t/'a.json';w._LOG=t/'b.jsonl';w._F.write_text('{\"status\":\"worn\",\"shown\":0}');"
        "print('wrist' in actions.BY_FAMILY, w.mode(), repr(w.scene_clause()), repr(w.look_line('wrist')), "
        "w.consult('I check my wrist.'), w._LOG.exists())" % str(ROOT).replace("\\", "/"))
out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=str(_tmp)).stdout.strip().splitlines()
check("flag OFF: no wrist family, all inert, nothing logged", out and out[-1] == "False off '' '' None False")

print("\nFAILED: %d" % len(fails) if fails else "\nALL OK")
sys.exit(1 if fails else 0)
