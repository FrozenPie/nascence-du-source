"""J-5158: ms per soundscape tick before/after, on a COPY of data/ (temp dir; nothing live is written)."""
import sys, shutil, tempfile, time, json, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import sound_knowledge as SK, transport_manager as TM, homeostasis as H, soundscape as SC
D = Path(__file__).resolve().parent.parent / "data"
T = Path(tempfile.mkdtemp(prefix="j5158m_"))
for n in ("sound_knowledge.json", "room_state.json", "cat_state.json"):
    if (D / n).exists():
        shutil.copy2(D / n, T / n)
if (D / "letters").exists():
    shutil.copytree(D / "letters", T / "letters")
SK.profile.guard_path = lambda p, *a, **k: Path(p)
SK._LEDGER_F = T / "sound_knowledge.json"
TM.observe = lambda *a, **k: None
H._DATA = SC._DATA = T
ROWS = [("waves_on_shingle", "shore", 0, 0.00139), ("wind_in_eaves", "shore", 0, 0.00139), ("rain_on_roof", "shore", 0, 0.00139)]
N = 200

def ledger_ms(interval):
    SK._SAVE_EVERY_S = interval; SK._LAST_FLUSH[0] = 0.0
    ts = []
    for _ in range(N):
        t0 = time.perf_counter()
        with SK.hearing_batch():
            for r in ROWS:
                SK.note_exposures(*r)
        ts.append((time.perf_counter() - t0) * 1000)
    SK.flush_pending_hearings()
    return ts

def room_ms(reads):
    ts = []
    for _ in range(N):
        t0 = time.perf_counter()
        for _ in range(reads):
            SC._read_json("room_state.json")
        ts.append((time.perf_counter() - t0) * 1000)
    return ts

def letters_ms(cached):
    ts = []
    H._LETTERS.update(n=0, at=0.0, busy=False)
    for i in range(N):
        t0 = time.perf_counter()
        if cached:
            H._recent_letters()
        else:
            H._count_recent_letters()
        ts.append((time.perf_counter() - t0) * 1000)
        if cached and i == 0:
            time.sleep(0.5)
    return ts

def show(label, ts):
    print(f"{label:46s} mean {statistics.mean(ts):8.3f} ms   median {statistics.median(ts):8.3f}   p95 {sorted(ts)[int(len(ts)*.95)]:8.3f}")

print("ledger file bytes:", (T / "sound_knowledge.json").stat().st_size if (T / "sound_knowledge.json").exists() else 0,
      "| room_state bytes:", (T / "room_state.json").stat().st_size if (T / "room_state.json").exists() else 0,
      "| letters:", len(list((T / "letters").glob("*.md"))) if (T / "letters").exists() else 0)
show("hearing ledger per tick, save every tick (old)", ledger_ms(0.0))
show("hearing ledger per tick, save every 30 s (new)", ledger_ms(30.0))
show("room_state.json, 3 parses per tick (old)", room_ms(3))
SC._TICK_ROOM[:] = [json.loads((T / "room_state.json").read_text(encoding="utf-8"))]
show("room_state.json, 1 parse + 2 memo reads (new)", [a for a in room_ms(3)])
SC._TICK_ROOM[:] = []
show("letters listing every call (old, warm cache)", letters_ms(False))
show("letters count from cache (new)", letters_ms(True))
shutil.rmtree(T, ignore_errors=True)
