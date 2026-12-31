"""J-4979: hermetic test of ignition_promotion.attempt_promotion (Phase 0). Isolated temp stores."""
import asyncio, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                          # before lab_env
from core import climate_engine as ce, ignition_promotion as ip
ip.PROMOTION_LIVE = False      # the flag-off cases set it themselves; it ships True since D-1619
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
sys.path.append(r"C:\Users\USER\.claude\skills\job-queue")
import lab_env
FAILS = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: FAILS.append(n)
def rows(p):
    p = Path(p)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
class Stub:
    def __init__(self): self._cycle_active = False; self.calls = []
    async def run_cycle(self, raw, input_type="human"): self.calls.append((raw, input_type))
SIG = {"building": True, "coherent": True, "circling": False, "slow_loop": False, "bored_streak": 0,
       "redundancy": 0.1, "about": "tide pools", "source": "world", "train_kind": "thought", "train_len": 3}
with lab_env.isolate(also=[(ip, ["_LOG"]), (ce, ["_IGNITION_LOG", "_STATE_FILE"])], db="empty"):
    eng = ce.ClimateEngine(); thr = ce._IGNITION_THRESHOLD
    orch = Stub(); ip.register(orch)
    eng.dissonance.value = thr * 0.9; eng.dissonance.last_ignition_ts = 0.0
    before = (eng.dissonance.value, eng.dissonance.last_ignition_ts, len(rows(ce._IGNITION_LOG)))
    t0 = time.time()
    r = asyncio.run(ip.attempt_promotion(SIG, "held", scan_saw=False))
    check("flag off: returns False, no cycle, engine untouched",
          r is False and not orch.calls and before == (eng.dissonance.value, eng.dissonance.last_ignition_ts, len(rows(ce._IGNITION_LOG))))
    check("flag off: fast (no sleeps)", time.time() - t0 < 1.0)
    sh = rows(ip._LOG)
    check("one would_have_awaited row with fields", len(sh) == 1 and sh[0]["would_have_awaited"] is True
          and sh[0]["would_promote"] is True and sh[0]["ledger_scan_saw_thought"] is False
          and sh[0]["cycle_active"] is False and sh[0]["live_threshold"] == ip.LIVE_THRESHOLD)
    asyncio.run(ip.attempt_promotion(SIG, "held", scan_saw=True))
    last = rows(ip._LOG)[-1]
    check("D-1327: scan-saw thought would not be promoted", not last["would_promote"]
          and last["ledger_scan_saw_thought"] is True and last["would_have_awaited_blocked_by"] == ["ledger_scan_saw"])
    orch._cycle_active = True
    asyncio.run(ip.attempt_promotion(SIG, "held"))
    sh = rows(ip._LOG)
    check("single-flight recorded as blocker", sh[-1]["cycle_active"] is True and not sh[-1]["would_promote"]
          and "cycle_active" in sh[-1]["would_have_awaited_blocked_by"])
    orch._cycle_active = False
    eng.dissonance.value = thr * 0.7
    asyncio.run(ip.attempt_promotion(SIG, "held"))
    check("below live threshold recorded", "below_live_threshold" in rows(ip._LOG)[-1]["would_have_awaited_blocked_by"])
    ip._promoted_ts[:] = [time.time()] * ip.PROMOTION_MAX_PER_HOUR
    eng.dissonance.value = thr * 0.9
    asyncio.run(ip.attempt_promotion(SIG, "held"))
    check("cap honoured", "hourly_cap" in rows(ip._LOG)[-1]["would_have_awaited_blocked_by"])
    ip._promoted_ts[:] = []
    n = len(rows(ip._LOG))
    ok = asyncio.run(ip.attempt_promotion(None, "held"))     # bad signals -> exception swallowed
    check("exception inside returns without raising", ok is False and len(rows(ip._LOG)) == n)
    # flag ON delegates to maybe_promote
    ip.PROMOTION_LIVE = True
    try:
        eng.dissonance.value = thr * 0.9; eng.dissonance.last_ignition_ts = 0.0
        held = (eng.dissonance.value, eng.dissonance.last_ignition_ts, len(rows(ce._IGNITION_LOG)))
        ok = asyncio.run(ip.attempt_promotion(SIG, "held", scan_saw=True))
        check("D-1327 flag on: scan-saw skipped, nothing discharged, no cap slot", ok is False and not orch.calls
              and not ip._promoted_ts
              and held == (eng.dissonance.value, eng.dissonance.last_ignition_ts, len(rows(ce._IGNITION_LOG))))
        ok = asyncio.run(ip.attempt_promotion(SIG, "held"))
        check("flag on: run_cycle called once", ok and orch.calls == [("held", "internal")])
    finally:
        ip.PROMOTION_LIVE = False; ip._promoted_ts[:] = []; ip._runner = None
print("RESULT:", "FAIL " + str(FAILS) if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
