"""J-5793: machine state on the slow-tick line. No model, no stores."""
import logging, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import tick_machine as M, sensorium as S

s = M.snapshot()
sum(i * i for i in range(200000))
d = M.describe(s)
assert "process cpu" in d and "ram available" in d, d
assert M.describe(None) == "" and M.describe(("bad",)) == ""
got = []
h = logging.Handler(); h.emit = lambda r: got.append(r.getMessage())
lg = logging.getLogger("nascence.sensorium"); lg.addHandler(h); lg.setLevel(logging.INFO); lg.propagate = False
S._tick_slow_logged = 0.0
S._note_tick_cost(6.0, M.snapshot())
assert got and "[tick-cost]" in got[0] and "[machine: process cpu" in got[0], got
print("PASS", got[0])
