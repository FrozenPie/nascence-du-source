"""J-4165 / F-4852: offline exercise of the J-1880 tier-3 witness breaker skip (core/competence.py
run_tier3_probe_loop). Trips the J-1832 breaker for the witness URL in-process, enqueues one tier3
item, runs the real loop for a tick or two. Cases: A open -> skipped, call_node NOT called, log line
emitted; B closed -> call_node called (control); C cool-off elapsed -> call_node called (probe).
No live data touched: telemetry emit is stubbed, call_node is stubbed, _save is never reached.
Run: python scripts/_test_J-4165_tier3_breaker_skip.py"""
import asyncio, logging, os, sys, types
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import competence, model_client  # core BEFORE anything else
assert str(Path(competence.__file__).resolve()).startswith(str(ROOT)), competence.__file__

model_client._breaker_emit = lambda *a, **k: None   # keep data/lane_breaker.jsonl untouched
competence._TIER3_INTERVAL = 0.01
competence._TIER3_IDLE_SECS = 0.0
URL = competence._TIER3_WITNESS_URL

class H(logging.Handler):
    def __init__(s): super().__init__(); s.msgs = []
    def emit(s, r): s.msgs.append(r.getMessage())

async def run_case(name, setup):
    model_client._BREAKER.clear()
    setup()
    calls = []
    async def fake_call_node(*a, **k):
        calls.append(a); raise RuntimeError("stub: no network")
    model_client.call_node = fake_call_node
    t = competence.CompetenceTracker.__new__(competence.CompetenceTracker)
    t._tier3_queue = []
    t.enqueue_tier3_probe("what is the capital of X?", ["geo"], "J-4165", answer="Y")
    h = H(); lg = logging.getLogger("nascence.competence"); lg.addHandler(h); lg.setLevel(logging.INFO)
    state = types.SimpleNamespace(last_human_ts=0.0, interrupt_requested=False)
    task = asyncio.create_task(t.run_tier3_probe_loop(state))
    await asyncio.sleep(0.3); task.cancel()
    try: await task
    except asyncio.CancelledError: pass
    lg.removeHandler(h)
    return calls, h.msgs

def trip():
    for _ in range(model_client._BREAKER_FAILS):
        model_client._breaker_failure(URL, True, 120.0, False)

def trip_expired():
    trip(); model_client._BREAKER[URL]["opened_at"] -= model_client._BREAKER_COOLOFF + 1

async def main():
    ok = True
    calls, m = await run_case("A", trip)
    a = (not calls) and any("witness lane breaker open" in x for x in m) and model_client._BREAKER[URL]["skipped"] == 1
    print("A open breaker: call_node calls=%d skipline=%s skipped=%d -> %s" % (len(calls), any("breaker open" in x for x in m), model_client._BREAKER[URL]["skipped"], "PASS" if a else "FAIL"))
    calls, m = await run_case("B", lambda: None)
    b = len(calls) == 1 and not any("breaker open" in x for x in m)
    print("B closed (control): calls=%d -> %s" % (len(calls), "PASS" if b else "FAIL"))
    calls, m = await run_case("C", trip_expired)
    c = len(calls) == 1 and not any("breaker open" in x for x in m)
    print("C cool-off elapsed: calls=%d -> %s" % (len(calls), "PASS" if c else "FAIL"))
    sys.exit(0 if (a and b and c) else 1)
asyncio.run(main())
