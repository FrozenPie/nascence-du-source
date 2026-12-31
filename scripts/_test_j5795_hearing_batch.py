"""J-5795: one hearing-ledger save per tick, same counts as one-by-one. Temp store, no model, no live writes."""
import sys, tempfile, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import sound_knowledge as SK, soundscape as SC, transport_manager as TM

TMP = Path(tempfile.mkdtemp(prefix="j5795_"))
SK.profile.guard_path = lambda p, *a, **k: Path(p)
SK._SAVE_EVERY_S = 0.0     # J-5158: this test pins the save-per-call path; the throttle has its own test
TM.observe = lambda *a, **k: None
SC._bank_for_ears = lambda *a, **k: None
SC.MIX_SHADOW = False
SC._read_json = lambda *a, **k: {}
SC._population_scale = lambda k: 1.0
SC.active_sounds = lambda: ["waves_on_shingle", "gull_cries", "oystercatcher_call"]
saves = []
_real_save = SK._save
SK._save = lambda d: (saves.append(1), _real_save(d))

calls = [("waves_on_shingle", "shore", 0, 0.00139), ("gull_cries", "shore", 2, 0.0), ("gull_cries", "shore", 1, 0.0)]
SK._LEDGER_F = TMP / "one.json"
for c in calls:
    SK.note_exposures(*c)
one = SK._load()["hearings"]
assert len(saves) == 3
saves.clear()
SK._LEDGER_F = TMP / "batch.json"
with SK.hearing_batch():
    for c in calls:
        SK.note_exposures(*c)
    assert not saves
    SK._save({"sounds": {"x": {"weight": 1.0, "events": []}}, "recent": []})   # a write made mid-batch survives
    saves.clear()
bat = SK._load()
assert len(saves) == 1 and "x" in bat["sounds"]
strip = lambda h: {k: {kk: vv for kk, vv in v.items() if kk not in ("first_ts", "last_ts")} for k, v in h.items()}
assert strip(one) == strip(bat["hearings"]), (one, bat["hearings"])
saves.clear()
with SK.hearing_batch():
    pass
assert not saves
SK._LEDGER_F = TMP / "tick.json"
random.seed(1)
SC.world_tick("shore", 300.0)
assert len(saves) == 1 and SC.LAST_TICK_MS["note_calls"] >= 2, (saves, SC.LAST_TICK_MS)
assert getattr(SK._BATCH, "q", None) is None
print("PASS")
