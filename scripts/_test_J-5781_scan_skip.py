"""J-5781 (D-1327): a thought the ledger scan already saw is not promoted. Stub engine + temp log, no live store."""
import asyncio, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import ignition_promotion as ip
SHIPPED = ip.PROMOTION_LIVE
ip.PROMOTION_LIVE = False      # the flag-off cases set it themselves; it ships True since D-1619
assert str(Path(ip.__file__).resolve()).startswith(str(ROOT)), ip.__file__
FAILS = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: FAILS.append(n)
class Res:
    value = 0.9; explore_value = 0.1; last_ignition_ts = 0.0; refractory_secs = 300.0
class Eng:
    dissonance = Res()
    def __init__(self): self.discharged = 0
    def licensing_reservoir(self): return "defensive", 0.9
    def discharge_for_promotion(self, res, promo=None): self.discharged += 1; return {"res": res}
class Orch:
    _cycle_active = False
    def __init__(self): self.calls = []
    async def run_cycle(self, raw, input_type="human"): self.calls.append((raw, input_type))
SIG = {"building": True, "coherent": True, "circling": False, "slow_loop": False, "bored_streak": 0,
       "redundancy": 0.1, "about": "tide pools", "source": "world", "train_kind": "thought", "train_len": 3}
eng, orch = Eng(), Orch()
ip._engine = lambda: eng
ip.register(orch)
with tempfile.TemporaryDirectory() as tmp:
    ip._LOG = Path(tmp) / "shadow.jsonl"
    last = lambda: json.loads(ip._LOG.read_text(encoding="utf-8").splitlines()[-1])
    check("PROMOTION_LIVE ships True (D-1619)", SHIPPED is True)
    for saw in (False, None, True):
        asyncio.run(ip.attempt_promotion(SIG, "held", scan_saw=saw))
        r = last()
        want = ["ledger_scan_saw"] if saw else []
        check(f"flag off scan_saw={saw}: blocked_by {want}",
              r["would_have_awaited_blocked_by"] == want and r["would_promote"] is (not saw))
    check("flag off: no cycle, no discharge", not orch.calls and not eng.discharged)
    ip.PROMOTION_LIVE = True
    ok = asyncio.run(ip.attempt_promotion(SIG, "held", scan_saw=True))
    check("flag on, scan saw it: skipped, no discharge, no cap slot",
          ok is False and not orch.calls and not eng.discharged and not ip._promoted_ts)
    ok = asyncio.run(ip.attempt_promotion(SIG, "held", scan_saw=False))
    check("flag on, scan missed it: promoted once", ok and orch.calls == [("held", "internal")] and eng.discharged == 1)
print("RESULT:", "FAIL " + str(FAILS) if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
