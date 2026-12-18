"""J-5158: throttled hearing ledger saves give the same counts as save-per-call. Temp store, no model, no live writes."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import sound_knowledge as SK, transport_manager as TM

TMP = Path(tempfile.mkdtemp(prefix="j5158_"))
SK.profile.guard_path = lambda p, *a, **k: Path(p)
TM.observe = lambda *a, **k: None
saves = []
_real = SK._save
SK._save = lambda d: (saves.append(1), _real(d))
calls = [("waves_on_shingle", "shore", 0, 0.00139), ("gull_cries", "shore", 2, 0.0), ("gull_cries", "garden", 1, 0.0)] * 20
strip = lambda h: {k: {kk: vv for kk, vv in v.items() if kk not in ("first_ts", "last_ts")} for k, v in h.items()}

SK._SAVE_EVERY_S = 0.0
SK._LEDGER_F = TMP / "old.json"
for c in calls:
    SK.note_exposures(*c)
old = SK._load()["hearings"]
assert len(saves) == 60
saves.clear()

SK._SAVE_EVERY_S = 30.0
SK._LEDGER_F = TMP / "new.json"
SK._LAST_FLUSH[0] = 0.0
for c in calls:
    SK.note_exposures(*c)
assert len(saves) == 1, len(saves)            # the first one saves at once; the other 59 wait
SK.flush_pending_hearings()
assert len(saves) == 2 and not SK._PENDING
new = SK._load()["hearings"]
assert strip(old) == strip(new), (old, new)
SK.flush_pending_hearings()                    # nothing queued: no save
assert len(saves) == 2
SK.note_exposures("gull_cries", "shore", 1)    # a reader flushes first, so it is exact
SK.hearing_history_line("gull_cries")
assert SK._load()["hearings"]["gull_cries"]["count"] == old["gull_cries"]["count"] + 1
print("PASS")
