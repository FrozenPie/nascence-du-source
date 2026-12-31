"""J-5189 (F-6035): smell.advance() with SAVE_RARE writes smell_field.json rarely and smells the same as writing every
5 s tick. Offline, temp-path stores only, no model, Du not touched.

    python scripts/_test_smell_save_rare_J5189.py
"""
import sys
import tempfile
import time
import types
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import smell, garden, sensorium, study_life

FAILS = 0


def check(name, cond, detail=""):
    global FAILS
    FAILS += (not cond)
    print(f"  [{'ok ' if cond else 'FAIL'}] {name}" + (f"   ({detail})" if detail and not cond else ""))


tmp = Path(tempfile.mkdtemp(prefix="J-5189_"))
smell._SHADOW = tmp / "shadow.jsonl"
moist = {"moisture": 0.8}
garden._load = lambda: moist
study_life.door_open = lambda: True

io = {"save": 0}
_orig_save = smell._save


def _counting_save(d):
    io["save"] += 1
    _orig_save(d)


smell._save = _counting_save
clock = {"t": 1_800_000_000.0}
smell.time = types.SimpleNamespace(time=lambda: clock["t"])

# (ticks, weather, fire, moisture, brush): fire lit, embers, out; rain on dry soil and on moist soil
PHASES = [(360, "clear", "out", 0.8, None), (1, "clear", "burning", 0.8, "rosemary"), (720, "clear", "burning", 0.8, None),
          (1440, "clear", "embers", 0.8, None), (720, "clear", "out", 0.2, "mint"), (2, "steady rain", "out", 0.2, "thyme"),
          (720, "steady rain", "burning", 0.85, "rosemary"), (720, "overcast", "out", 0.85, None),
          (4320, "clear", "out", 0.4, None)]
VIEWS = [(p, d) for p in ("study", "garden", "shore", "wood") for d in (0, 180, 270)]


def run(rare):
    smell.SAVE_RARE = rare
    smell._F = tmp / f"field_{int(rare)}.json"
    clock["t"] = 1_800_000_000.0
    io["save"] = 0
    seen, first_tick_saved = [], []
    for ticks, weather, fire, m, brush in PHASES:
        sensorium.state = {"weather": weather, "fire": fire, "wind": "breeze", "weather_dir": 270}
        moist["moisture"] = m
        if brush:
            smell.brush(brush)
        for k in range(ticks):
            clock["t"] += 5.0
            n = io["save"]
            smell.advance(clock["t"], 5.0)
            if k == 0:
                first_tick_saved.append(io["save"] > n)
            row = []
            for place, wdir in VIEWS:
                sensorium.state["weather_dir"] = wdir or 360
                row.append(dict(smell.at(place, clock["t"])))
            sensorium.state["weather_dir"] = 270
            seen.append(row)
    return seen, io["save"], first_tick_saved


every, n_every, _ = run(False)
rare, n_rare, firsts = run(True)
worst, presence, over = 0.0, 0, 0
for a_row, b_row in zip(every, rare):
    for a, b in zip(a_row, b_row):
        if a.keys() != b.keys():
            presence += 1
        for k in a.keys() & b.keys():
            diff = abs(a[k] - b[k])
            worst = max(worst, diff)
            over += diff > 0.0101
n = len(every)
print(f"   {n} ticks x {len(VIEWS)} standpoints: saves every-tick {n_every} -> rare {n_rare}; "
      f"max intensity difference {worst:.3f} (at() rounds to 0.01); standpoint-ticks with a different odorant set "
      f"{presence} of {n * len(VIEWS)}")
check("writes fall at least 5-fold over the scenario", n_rare * 5 <= n_every, f"{n_every} -> {n_rare}")
check("no intensity differs by more than one rounding step", over == 0, f"{over} over, worst {worst}")
check("the odorants smelled differ in under 0.1% of standpoint-ticks", presence < n * len(VIEWS) * 0.001, str(presence))
# phases 1 (fire lit), 5 (rain begins), 6 (fire relit in rain); "fire out" alone changes no stored record
check("fire and rain onsets are written on their own first tick", all(firsts[i] for i in (1, 5, 6)), str(firsts))

# cost on the real clock, real durable writes
smell.time = time
sensorium.state = {"weather": "overcast", "fire": "burning", "wind": "calm", "weather_dir": 270}
cost = {}
for flag in (False, True):
    smell.SAVE_RARE = flag
    smell._F = tmp / f"cost_{int(flag)}.json"
    smell.advance(time.time(), 5.0)
    io["save"] = 0
    ms = []
    for _ in range(100):
        t0 = time.perf_counter()
        smell.advance(time.time(), 5.0)
        ms.append((time.perf_counter() - t0) * 1000.0)
    ms.sort()
    cost[flag] = (io["save"], ms[50], ms[95])
    print(f"   SAVE_RARE={flag}: saves per 100 ticks {io['save']}, advance median {ms[50]:.2f} ms p95 {ms[95]:.2f} ms")
check("100 back-to-back ticks write nothing when nothing changed", cost[True][0] == 0 and cost[False][0] == 100, str(cost))

print("FAILS:", FAILS)
sys.exit(1 if FAILS else 0)
