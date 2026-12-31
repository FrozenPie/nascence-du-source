"""J-4973: hermetic test of the sleep task-level stall attribution (core/sleep_task_probe.py).
A named task blocks the loop with a sync sleep; the probe thread must write a task_probe row naming it.
Temp-pathed logs; live night_stall_attribution.jsonl size compared before/after. Run from the tree under test."""
from __future__ import annotations
import asyncio, json, sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import sleep_phase0 as sp0

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

tmp = Path(tempfile.mkdtemp(prefix="j4973_"))
LIVE = ROOT / "data" / "night_stall_attribution.jsonl"
live_before = LIVE.stat().st_size if LIVE.exists() else None
sp0.STALL_ATTRIBUTION_LOG = tmp / "attr.jsonl"
sp0.STALL_STACK_PROBE_LOG = tmp / "stack.jsonl"
sp0.STACK_PROBE_POLL_S = 0.1
sp0.STACK_PROBE_AFTER_S = 0.3


async def inner_blocker():
    time.sleep(1.2)            # holds the loop


async def named_blocker():
    await asyncio.sleep(0.05)
    await inner_blocker()


async def run(enabled):
    sp0.STALL_TASK_PROBE = enabled
    hb = sp0.SleepHeartbeat(interval=0.05, shadow=False)
    hb.start()
    await asyncio.sleep(0.2)
    t = asyncio.get_running_loop().create_task(named_blocker(), name="J4973_blocker")
    await t
    await asyncio.sleep(0.2)
    await hb.stop()


def rows():
    p = tmp / "attr.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()
            if '"task_probe"' in l] if p.exists() else []

asyncio.run(run(True))
r = rows()
check("a task_probe row was written", len(r) >= 1)
named = [x for x in r if any(t["name"] == "J4973_blocker" for t in x.get("running_tasks", []))]
check("row names the blocking task", len(named) >= 1)
check("loop_top names inner_blocker", named and any("inner_blocker" in c for c in named[0]["loop_top"]))
check("kind/overdue keys present", r and r[0]["kind"] == "task_probe" and r[0]["overdue_s"] >= 0.3)
(tmp / "attr.jsonl").unlink(missing_ok=True)
asyncio.run(run(False))
check("kill switch: no task_probe rows", len(rows()) == 0)
live_after = LIVE.stat().st_size if LIVE.exists() else None
check("live attribution log untouched", live_before == live_after)
print("ALL PASS" if ok_all else "FAILED")
sys.exit(0 if ok_all else 1)
