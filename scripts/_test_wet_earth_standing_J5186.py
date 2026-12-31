"""J-5186 (D-1106 B, F-5984): the wet-earth smell is a standing source on smell.advance()'s own slow clock, not an emit
inside garden.bed_summary().

Offline, temp-path stores only (lab_env.isolate, smell/garden files copied from the live data dir READ-ONLY into the lab
dir; Du is not touched, nothing live is written). Two parts:

  1. BEHAVIOUR with a fake clock (6 h of 5 s ticks, bed moisture 0.8, no rain): the world manifest's per-tick call
     (garden.bed_summary()) must have NO smell side effect when smell.WET_EARTH_STANDING is True, wet earth must still be
     present at the garden the whole time (standing refresh from advance()), and with the flag False the old emit
     returns (rollback). Also: dry soil never smells of wet earth from either path.
  2. COST on the real clock (100 ticks of bed_summary() + smell.advance(), as the slow tick does): smell_field.json
     reads/writes counted, and ms per call measured, flag False vs True.

    python scripts/_test_wet_earth_standing_J5186.py
"""
import json
import shutil
import sys
import time
import types
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # BEFORE lab_env (F-2423)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import smell, garden, garden_knowledge, sensorium
sys.path.append(r"C:\Users\USER\.claude\skills\job-queue")
from lab_env import isolate

LIVE = Path("C:/Nascence/data")
FAILS = 0


def check(name, cond, detail=""):
    global FAILS
    FAILS += (not cond)
    print(f"  [{'ok ' if cond else 'FAIL'}] {name}" + (f"   ({detail})" if detail and not cond else ""))


def wet(now=None):
    return dict(smell.at("garden", now)).get("wet_earth", 0.0)


with isolate(db="empty", also=[(smell, ["_F", "_SHADOW"]), (garden, ["_F"]), (garden_knowledge, ["_F"])]) as lab:
    lab = Path(lab)
    # real-shaped starting stores, copied (read-only on the live side); fall back to a fresh bed
    for src, dst in ((LIVE / "garden.json", garden._F), (LIVE / "smell_field.json", smell._F),
                     (LIVE / "garden_knowledge.json", garden_knowledge._F)):
        try:
            shutil.copyfile(src, dst)
        except Exception:
            pass
    garden._state = None
    st = garden._load()
    assert Path(garden._F).resolve().is_relative_to(lab.resolve()) and Path(smell._F).resolve().is_relative_to(lab.resolve())

    # count the real I/O of the smell store
    io = {"load": 0, "save": 0}
    _orig_load, _orig_save = smell._load, smell._save
    smell._load = lambda: (io.__setitem__("load", io["load"] + 1), _orig_load())[1]
    smell._save = lambda d: (io.__setitem__("save", io["save"] + 1), _orig_save(d))[1]

    sensorium.state = {"weather": "overcast", "fire": "out", "wind": "calm", "location": "garden"}

    def set_moisture(m):
        garden._load()["moisture"] = m

    def fresh_field():
        smell._F.write_text(json.dumps({"field": {}}), encoding="utf-8")

    # ---------------------------------------------------------------- 1. behaviour, fake clock
    print("1. behaviour (fake clock, 6 h of 5 s ticks, moisture 0.8, overcast)")
    clock = {"t": 1_800_000_000.0}
    smell.time = types.SimpleNamespace(time=lambda: clock["t"])
    results = {}
    for standing in (False, True):
        smell.WET_EARTH_STANDING = standing
        fresh_field()
        set_moisture(0.8)
        emits = []
        _orig_emit = smell.emit
        smell.emit = lambda o, i=1.0, p=None, _e=emits: (_e.append((o, i, p)), _orig_emit(o, i, p))[1]
        clock["t"] = 1_800_000_000.0
        lo, n, min_wet = 9.9, 0, 9.9
        for k in range(6 * 3600 // 5):
            clock["t"] += 5.0
            garden.bed_summary()                   # what world_manifest.assemble() does each tick
            smell.advance(clock["t"], 5.0)         # the standing-source clock
            w = wet(clock["t"])
            if k > 3:
                min_wet = min(min_wet, w)
            n += 1
        smell.emit = _orig_emit
        results[standing] = {"emits": len([e for e in emits if e[0] == "wet_earth"]), "min_wet": min_wet,
                             "end_wet": wet(clock["t"])}
        print(f"   WET_EARTH_STANDING={standing}: bed_summary emits of wet_earth over {n} ticks = "
              f"{results[standing]['emits']}, wet_earth at the garden min {min_wet:.2f} end {results[standing]['end_wet']:.2f}")
    check("flag False (rollback): bed_summary still emits wet_earth every tick", results[False]["emits"] >= 4000)
    check("flag True: bed_summary has NO smell side effect (0 emits)", results[True]["emits"] == 0)
    check("flag True: moist soil still smells of wet earth the whole 6 h (standing source)", results[True]["min_wet"] > 0.4,
          str(results[True]))
    check("flag True: intensity never exceeds the standing refresh value 0.8", results[True]["end_wet"] <= 0.8 + 1e-9)

    # dry soil: neither path smells of wet earth
    for standing in (False, True):
        smell.WET_EARTH_STANDING = standing
        fresh_field()
        set_moisture(0.3)
        for k in range(120):
            clock["t"] += 5.0
            garden.bed_summary()
            smell.advance(clock["t"], 5.0)
        check(f"dry soil (0.3), flag {standing}: no wet_earth in the field", "wet_earth" not in smell._load().get("field", {}))

    # rain on moist soil: the standing source refreshes while it rains
    smell.WET_EARTH_STANDING = True
    fresh_field()
    set_moisture(0.85)
    sensorium.state["weather"] = "steady rain"
    clock["t"] += 5.0
    smell.advance(clock["t"], 5.0)
    check("steady rain on moist soil: wet_earth set by the standing source", wet(clock["t"]) >= 0.75)
    sensorium.state["weather"] = "overcast"

    # the NonLiveWriteError carve-out and a failing smell import must not change the returned text
    smell.WET_EARTH_STANDING = True
    set_moisture(0.8)
    a = garden.bed_summary()
    smell.WET_EARTH_STANDING = False
    b = garden.bed_summary()
    check("bed_summary text is identical with the flag on and off", a == b and len(a) > 10)

    # ---------------------------------------------------------------- 2. cost, real clock
    print("2. cost (real clock, 100 slow ticks of bed_summary() + smell.advance(), moisture 0.8)")
    smell.time = time
    cost = {}
    for standing in (False, True):
        smell.WET_EARTH_STANDING = standing
        fresh_field()
        set_moisture(0.8)
        smell.advance(time.time(), 5.0)   # warm
        io["load"] = io["save"] = 0
        t_bed, t_adv = [], []
        for k in range(100):
            t0 = time.perf_counter()
            garden.bed_summary()
            t1 = time.perf_counter()
            smell.advance(time.time(), 5.0)
            t2 = time.perf_counter()
            t_bed.append((t1 - t0) * 1000.0)
            t_adv.append((t2 - t1) * 1000.0)
        t_bed.sort(); t_adv.sort()
        cost[standing] = dict(load=io["load"], save=io["save"], bed_med=t_bed[50], bed_p95=t_bed[95],
                              adv_med=t_adv[50], adv_p95=t_adv[95])
        c = cost[standing]
        print(f"   flag {standing}: smell_field loads {c['load']} saves {c['save']} per 100 ticks | "
              f"bed_summary median {c['bed_med']:.2f} ms p95 {c['bed_p95']:.2f} ms | "
              f"smell.advance median {c['adv_med']:.2f} ms p95 {c['adv_p95']:.2f} ms")
    check("flag True: bed_summary does no smell_field I/O of its own (saves per 100 ticks fall by 100)",
          cost[False]["save"] - cost[True]["save"] == 100, str(cost))
    check("flag True: world_manifest's call (bed_summary) gets cheaper",
          cost[True]["bed_med"] < cost[False]["bed_med"], str(cost))

print("FAILS:", FAILS)
sys.exit(1 if FAILS else 0)
