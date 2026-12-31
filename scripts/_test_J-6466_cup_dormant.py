"""J-6466 / D-1623: the cup also reaches pursuits dormant within 24 h. Offline: temp store, no model calls.
    python scripts/_test_J-6466_cup_dormant.py
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.pop("NASCENCE_FLOW_CUP_REACH_DORMANT", None)

import core.pursuits as pu
import core.flow_switch as fs
import core.memory_service as ms
import core.memory.store as store
import core.goal_offer as go

TMP = Path(tempfile.mkdtemp(prefix="J-6466_"))
pu._DIR = TMP
pu._ACTIVE = TMP / "pursuits_active.json"
pu._SHADOW = TMP / "pursuits_shadow.jsonl"
pu._SERIES = TMP / "pursuits_series.jsonl"
pu._write_light = lambda items, stamp=None: None
pu._fill_open = lambda p, now: ""
pu._is_rested = lambda p: False
ms.ask = lambda *a, **k: []
store._embed = lambda *a, **k: None
fs._SWITCH_F = TMP / "flow_switches.json"
ok_all = True


def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")


def switch(**kw):
    fs._SWITCH_F.write_text(json.dumps(kw), encoding="utf-8")
    fs._reset_cache()


def dorm(pid, hours, key="dormant_at", advances=3):
    now = time.time()
    return {"id": pid, "question": "why does the river " + pid, "status": "dormant", "heat": 0.1,
            "advances": advances, "last_touched": now - (hours + 9) * 3600, key: now - hours * 3600,
            "standing": "It bends at the stones.", "open": "Where does it go?"}


def call(items, **kw):
    pu._save(items)
    pu._last_return = 0.0
    return pu.return_seed(**kw)


switch(pursuit_decay_once=True)
check("switch off: the cup does not reach a dormant pursuit", call([dorm("a", 2)], by_cup=True) is None)
switch(cup_reach_dormant=True, pursuit_decay_once=True)
pu._RETURN_P = 1.0
check("the wandering return never reaches a dormant pursuit", call([dorm("a", 2)]) is None)
check("dormant over 24 h is not reached", call([dorm("a", 25)], by_cup=True) is None)
check("fewer than two advances is still not eligible", call([dorm("a", 2, advances=1)], by_cup=True) is None)
check("peek names it and changes nothing", call([dorm("a", 2)], by_cup=True, peek=True) == ("", "a")
      and pu._load()[0]["status"] == "dormant")
r = call([dorm("a", 2)], by_cup=True)
p = pu._load()[0]
check("delivered: line returned", r and r[1] == "a" and "Where does it go?" in r[0])
check("delivered: revived at HEAT_BORN", p["status"] == "active" and p["heat"] == pu.HEAT_BORN)
check("revived row logged", '"revived"' in pu._SHADOW.read_text(encoding="utf-8"))
items = pu._decay_and_prune(pu._load(), time.time() + 90)
check("it stays active on the next decay pass", items[0]["status"] == "active")
switch(cup_reach_dormant=True)
items = pu._decay_and_prune(pu._load(), time.time() + 90)
check("also with pursuit_decay_once off", items[0]["status"] == "active")
check("a row dated only by decayed_at is reached", call([dorm("b", 3, key="decayed_at")], by_cup=True) is not None)
items = pu._decay_and_prune([{"id": "c", "question": "q", "status": "active", "heat": 0.1, "last_touched": 0.0}], time.time())
check("going dormant stamps dormant_at", items[0]["status"] == "dormant" and items[0].get("dormant_at"))
print("ALL PASS" if ok_all else "FAILED")
sys.exit(0 if ok_all else 1)
