"""J-5138: cProfile of the three blocks over N ticks on the worktree data copy (same safety prelude)."""
import sys, os, time, pathlib, cProfile, pstats, io
SP = pathlib.Path(__file__).parent
os.environ["LAGH_SCRATCH"] = str(SP)
os.environ["LAGH_WT"] = "wt_life_tick_w3"
sys.path.insert(0, str(SP / "wt_life_tick_w3" / "scripts" / "lag_harness"))
import _prelude  # noqa: F401
import core
assert "wt_life_tick_w3" in str(pathlib.Path(core.__file__).resolve()).lower()
sys.stdout.reconfigure(encoding="utf-8")
from core import sensorium as S, life, soundscape as snd, world_manifest as wm
if not S.state:
    S._load()
place = S.where()
print("place", place, "active_sounds", snd.active_sounds())
N = int(sys.argv[1])
which = sys.argv[2]
# warm-up
snd.world_tick(place, 5.0); wm.tick(); life.advance(time.time(), 5.0)


def run():
    for _ in range(N):
        if which == "snd":
            snd.world_tick(place, 5.0)
        elif which == "wm":
            wm._state["cache"] = None
            wm.tick()
        elif which == "life":
            life.advance(time.time(), 5.0)
        elif which == "homeo":
            from core import homeostasis as H
            H.tick()


pr = cProfile.Profile()
t0 = time.perf_counter()
pr.enable(); run(); pr.disable()
print("wall ms per tick (under profiler)", (time.perf_counter() - t0) * 1000 / N)
s = io.StringIO()
ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
ps.print_stats(int(sys.argv[3]) if len(sys.argv) > 3 else 28)
out = s.getvalue()
for line in out.splitlines():
    print(line[:190].replace(str(SP), "<SP>"))
