"""J-6109 / J-6110 (F-7081): pursuit heat decay charged once per hour, and the advance sweep's live-first order.
Offline: temp store, stubbed judge, no model calls. Both switches default off.
    python scripts/_test_J-6109_6110_pursuit_decay_sweep.py
"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for _k in ("NASCENCE_FLOW_PURSUIT_DECAY_ONCE", "NASCENCE_FLOW_PURSUIT_JUDGE_LIVE_FIRST"):
    os.environ.pop(_k, None)

import core.pursuits as pu
import core.flow_switch as fs
import core.judge_panel as jp
import core.needle_triage as nt
import core.follow_line as fl
import core.pursuit_close_shadow as pcs

assert Path(pu.__file__).resolve().parents[1] == ROOT
TMP = Path(tempfile.mkdtemp(prefix="J-6109_"))
pu._DIR = TMP
pu._ACTIVE = TMP / "pursuits_active.json"
pu._SHADOW = TMP / "pursuits_shadow.jsonl"
pu._SERIES = TMP / "pursuits_series.jsonl"
pu._write_light = lambda items, stamp=None: None
pu._keep_original = lambda *a, **k: None
pu._flush_judged = lambda rows: None
fs._SWITCH_F = TMP / "flow_switches.json"
nt.read = lambda *a, **k: None
fl.board = lambda *a, **k: None


async def _no_close(items):
    return 0
pcs.sweep = _no_close

judged = []


async def fake_rule_detail(system, user, key, context="", **kw):
    thought = user.split("NEW THOUGHT: ")[1].split("\n")[0]
    judged.append(thought)
    return {"verdict": True, "how": "agreed", "why": "stub"}
jp.rule_detail = fake_rule_detail

ok_all = True


def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")


def switch(**kw):
    fs._SWITCH_F.write_text(json.dumps(kw), encoding="utf-8")
    fs._reset_cache()


def pursuit(pid, status="active", heat=pu.HEAT_BORN, pending=(), touched=0.0, standing="born"):
    return {"id": pid, "question": "what is " + pid, "status": status, "heat": heat, "advances": 1,
            "restates": 0, "last_touched": touched, "standing": standing, "thoughts": [standing],
            "established": [], "open": "", "pending": [dict(i) for i in pending]}


def hours_to_dormant(step_s):
    items, t = [pursuit("p", touched=1000.0)], 1000.0
    while items[0]["status"] == "active" and t < 1000.0 + 24 * 3600:
        t += step_s
        pu._decay_and_prune(items, t)
    return (t - 1000.0) / 3600.0, items[0]


print("[1] switch off: the compounding charge, unchanged")
switch()
h, p = hours_to_dormant(90)
check(f"newborn observed every 90 s goes dormant within 1.2 h (was {h:.2f} h)", h < 1.2)
check("no decayed_at written with the switch off", "decayed_at" not in p)

print("[2] switch on: each hour charged once")
switch(pursuit_decay_once=True)
for step in (90, 137, 3600):
    h, p = hours_to_dormant(step)
    check(f"step {step} s: dormant after about 8.75 h (was {h:.2f} h)", 8.7 <= h <= 9.8 if step == 3600 else 8.7 <= h <= 8.85)
check("last_touched unchanged", p["last_touched"] == 1000.0)
items = [pursuit("p", touched=1000.0)]
pu._decay_and_prune(items, 1000.0 + 3600)
items[0]["last_touched"] = 1000.0 + 5 * 3600          # a later match: charged from the match, not from the old stamp
pu._decay_and_prune(items, 1000.0 + 6 * 3600)
check("a match moves the charge forward (0.5 - 2 x 0.04)", abs(items[0]["heat"] - 0.42) < 1e-6)

print("[3] a revived pursuit cools from its revival")
p = pursuit("d", status="dormant", heat=0.14, touched=1000.0)
pu._apply_confirmed(p, {"thought": "a further step", "ts": 2000.0}, 1000.0 + 60 * 3600)
items = pu._decay_and_prune([p], 1000.0 + 61 * 3600)
check("still active an hour after revival (heat 0.32 - 0.04)",
      items[0]["status"] == "active" and abs(items[0]["heat"] - 0.28) < 1e-6)

print("[4] sweep order")


def register():
    def it(name, ts):
        return {"thought": name, "ts": ts, "prior_standing": "born"}
    return [pursuit("old_dormant", "dormant", 0.1, [it("d1", 10), it("d2", 20), it("d3", 900)]),
            pursuit("live_a", pending=[it("a1", 100), it("a2", 300)]),
            pursuit("live_b", pending=[it("b1", 200)])]


def sweep(n):
    judged.clear()
    out = asyncio.run(pu.judge_pending(max_items=n))
    return out, {p["id"]: p for p in json.loads(pu._ACTIVE.read_text(encoding="utf-8"))}


switch()
pu._ACTIVE.write_text(json.dumps(register()), encoding="utf-8")
out, reg = sweep(2)
check(f"off: register order {judged}", judged == ["d1", "d2"])

switch(pursuit_judge_live_first=True)
pu._ACTIVE.write_text(json.dumps(register()), encoding="utf-8")
out, reg = sweep(2)
check(f"on: the two newest live items, judged oldest first {judged}", judged == ["b1", "a2"])
check("a1 and the dormant items stay pending",
      [i["thought"] for i in reg["live_a"]["pending"]] == ["a1"]
      and [i["thought"] for i in reg["old_dormant"]["pending"]] == ["d1", "d2", "d3"])
check("cut count logged", out["judge_batch_cut"] == 4)
out, reg = sweep(2)
check(f"next sweep: the remaining live item, then the newest dormant {judged}", judged == ["a1", "d3"])
check("an older thought confirmed later keeps the newer standing", reg["live_a"]["standing"] == "a2")
check("but still counts as an advance", reg["live_a"]["advances"] == 3 and "a1" in reg["live_a"]["thoughts"])
out, reg = sweep(24)
check(f"dormant remainder drains once live ones are done {judged}", judged == ["d1", "d2"])
check("standing stays at the newest dormant thought", reg["old_dormant"]["standing"] == "d3")
check("nothing left pending", not any(p["pending"] for p in reg.values()))

print("ALL PASS" if ok_all else "FAILURES")
sys.exit(0 if ok_all else 1)
