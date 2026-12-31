"""J-4885 hermetic test: _tk checkpoints + _note_tick_cost top-3 across ALL blocks, stubbed clock, no live data."""
import sys, os, re, logging
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import sensorium as S

clock = [100.0]
S.time.perf_counter = lambda: clock[0]   # stub (module attr of the shared time module; restored below)
real_pc = None
S._TICK_MS.clear(); S._TICK_MARK[0] = clock[0]
for name, ms in (("soundscape", 5), ("save", 180), ("life", 68), ("telemetry_kick", 40)):
    if name == "life":
        S._TICK_MS["life"] = 68.0; continue
    clock[0] += ms / 1000.0; S._tk(name)
assert abs(S._TICK_MS["save"] - 180) < 1e-6 and abs(S._TICK_MS["soundscape"] - 5) < 1e-6
msgs = []
class H(logging.Handler):
    def emit(self, r): msgs.append(r.getMessage())
lg = logging.getLogger("nascence.sensorium"); lg.setLevel(logging.INFO); lg.addHandler(H())
S._tick_slow_logged = 0.0
S._note_tick_cost(0.3)
assert msgs and "save 180" in msgs[0] and "life 68" in msgs[0] and "telemetry_kick 40" in msgs[0], msgs
n = len(msgs); S._note_tick_cost(0.3); assert len(msgs) == n          # once-a-minute limit
S._tick_slow_logged = 0.0; S._note_tick_cost(0.1); assert len(msgs) == n  # 250 ms threshold
src = open(S.__file__, encoding="utf-8").read()
assert len(re.findall(r'_tk\("', src)) >= 18
print("OK", msgs[0])
