"""Regression for the 2026-11-23 go-live check: the verb "watch" must not summon the wrist device.
Found by running wrist_device.consult over 6000 real idle thoughts (111 false time answers before the fix, 1 after).
Run: python scripts/_test_wrist_watch_verb.py   (temp state only; touches nothing in data/)"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["NASCENCE_WRIST_DEVICE"] = "live"
from core import profile
profile.mark_live()
from core import wrist_device as wd

tmp = Path(tempfile.mkdtemp(prefix="wrist_watch_"))
wd._F = tmp / "wrist_device.json"
wd._LOG = tmp / "wrist_device_log.jsonl"
wd._F.write_text(json.dumps({"status": "worn"}))

bad = 0


def check(name, cond):
    global bad
    print(("ok   " if cond else "FAIL ") + name)
    bad += 0 if cond else 1


for s in ("I watch the cat slip into the shrubbery, then turn back to the letterbox.",
          "The sun warms my back as I watch the tide pull away.",
          "I watch the hare freeze while I take my time."):
    check("verb 'watch' declined: " + s[:40], wd.consult(s) is None)
for s in ("I glance at my watch.", "I check the wristwatch.", "I raise my wrist and read the device."):
    a = wd.consult(s)
    check("noun use answered: " + s[:40], bool(a) and bool(re.search(r"\d{1,2}:\d{2}", a)))   # the phrasing varies; the time does not
check("removal still refused", "does not come off" in (wd.consult("I unclasp the wrist device.") or ""))
# review 2026-11-23 #1: a look at the sea must not be answered by the band
check("look 'just watch the sea' not hijacked", wd.look_line("room", "I want to go down to the shore and just watch the white, wild sea") == "")
check("look at the device still answered", bool(wd.look_line("wrist device", "")))
# review #2: _save must not fall back to truncate-and-write while a reader holds the file open
import threading
import time as _t
stop = threading.Event()
empties = []


def _reader():
    while not stop.is_set():
        if not wd._load():
            empties.append(1)
        _t.sleep(0.002)        # a real reader (a scene tick, a look) opens the file briefly, it does not spin on it


th = threading.Thread(target=_reader)
th.start()
for i in range(100):
    wd._save({"status": "worn", "n": i})
stop.set()
th.join()
check("concurrent reads never saw an empty state (%d)" % len(empties), len(empties) == 0)
print("ALL OK" if not bad else f"{bad} FAILED")
sys.exit(1 if bad else 0)
