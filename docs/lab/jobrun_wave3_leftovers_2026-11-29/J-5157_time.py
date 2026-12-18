"""J-5157: unwrapped timing of life.advance / life_traces.carcass_pass / soundscape.active_sounds on the worktree data copy."""
import sys, os, time, pathlib, statistics as st
SP = pathlib.Path(__file__).parent
os.environ["LAGH_SCRATCH"] = str(SP); os.environ["LAGH_WT"] = "wt_life_tick_w3"
sys.path.insert(0, str(SP / "wt_life_tick_w3" / "scripts" / "lag_harness"))
import _prelude  # noqa
import core
assert "wt_life_tick_w3" in str(pathlib.Path(core.__file__).resolve()).lower()
from core import sensorium as S, life, soundscape as snd, world_clock as wc
if not S.state: S._load()
place = S.where()
if len(sys.argv) > 2 and sys.argv[2] == "off" and hasattr(life, "CLOCK_MEMO"):
    life.CLOCK_MEMO = False
print("place", place, "phase", wc.daylight(), "memo", getattr(life, "CLOCK_MEMO", "absent"))
life.advance(time.time(), 5.0); snd.active_sounds()
def q(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))]
N = int(sys.argv[1])
ls, ss = [], []
calls = [0]; dl = [0]
_a = life.activity; _d = wc.daylight
for i in range(N):
    t0 = time.perf_counter(); life.advance(time.time(), 5.0); ls.append((time.perf_counter() - t0) * 1000)
    t0 = time.perf_counter(); snd.active_sounds(); ss.append((time.perf_counter() - t0) * 1000)
    time.sleep(0.25)
print("life.advance ms median %.1f p95 %.1f max %.1f (n=%d)" % (st.median(ls), q(ls, .95), max(ls), N))
print("soundscape.active_sounds ms median %.1f p95 %.1f max %.1f" % (st.median(ss), q(ss, .95), max(ss)))
