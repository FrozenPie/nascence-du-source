"""J-5556: store_fragment saves the census row's own ts (census_ts) on world_context and fragment_context.
Temp-path DB and census log only. Exit 0 = pass."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789: no write to the tree's data/
import json, os, pathlib, sqlite3, sys, tempfile
os.environ["NASCENCE_TRAINING_LOG"] = "0"

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from core import geometry_census as gc, sound_string_shadow, watershed, loop_probe, experienced_tuple as _xt
from core.memory import store

TMP = pathlib.Path(tempfile.mkdtemp(prefix="J5556_"))
store.DB_PATH = TMP / "test.db"
gc._LOG = TMP / "geometry_tuples.jsonl"
sound_string_shadow._LOG = TMP / "strings.jsonl"
watershed._STATE, watershed._LOG = TMP / "ws.json", TMP / "ws.jsonl"
loop_probe._LOG = TMP / "lp.jsonl"
store._embed = lambda text: None
gc._place_weather = lambda: {"place": "study", "weather": "overcast"}
gc._objects = lambda: {}
for _name in ("_light_band_truth", "_smells_truth", "_warmth", "_cat_at"):
    setattr(gc, _name, lambda: None)
gc._cat_ref = lambda thought: None
_xt._light_band = lambda place: None

FAILS = []
def check(label, cond):
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond:
        FAILS.append(label)

store.init_db()
c = sqlite3.connect(str(store.DB_PATH))
c.execute("CREATE TABLE IF NOT EXISTS fragment_context (fragment_id TEXT PRIMARY KEY, tuple_ts REAL, source TEXT, "
          "place TEXT, weather TEXT, weather_dir REAL, fire TEXT, tide_level REAL, sun_az REAL, moon_illum REAL, "
          "level REAL, valence REAL, arousal REAL, sounds TEXT, standpoint TEXT, warmth REAL, cat_at TEXT)")
c.execute("INSERT INTO fragment_context (fragment_id, tuple_ts) VALUES ('old', 1.0)")
c.commit()
text = "the river bends twice before the mill, and I keep looking at it."
fid = store.store_fragment(text, origin="reading", importance=0.4)
rows = [json.loads(l) for l in open(gc._LOG, encoding="utf-8") if l.strip()]
mine = [r for r in rows if r.get("stamp") and r.get("thought") == text[:70]]
check("one stamped census row", len(mine) == 1)
for tbl in ("world_context", "fragment_context"):
    got = c.execute(f"SELECT census_ts FROM {tbl} WHERE fragment_id=?", (fid,)).fetchone()
    check(f"{tbl}.census_ts equals the census row ts", got is not None and mine and got[0] == mine[0]["ts"])
check("old row stays NULL", c.execute("SELECT census_ts FROM fragment_context WHERE fragment_id='old'").fetchone()[0] is None)
c.close()

print("PASS" if not FAILS else f"FAIL {FAILS}")
sys.exit(1 if FAILS else 0)
