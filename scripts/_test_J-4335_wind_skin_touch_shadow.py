"""J-4335: wind-on-skin touch shadow hook. Temp-path store only."""
import sys, json, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import thermal as T
tmp = Path(tempfile.mkdtemp()); T._TOUCH_SHADOW = tmp / "t.jsonl"; T._DATA = tmp
fails = []
def chk(n, c):
    print(("ok  " if c else "FAIL"), n); (c or fails.append(n))
chk("shipped flags: shadow on (J-5149), deliver on (J-6675)", T.WIND_SKIN_SHADOW is True and T.WIND_SKIN_DELIVER is True)
T.WIND_SKIN_SHADOW = T.WIND_SKIN_DELIVER = False
chk("off = no-op", T._wind_skin_shadow("shore", "gale", 1000.0) is None and not T._TOUCH_SHADOW.exists())
T.WIND_SKIN_SHADOW = True
T._wstate.update(grade=None, place=None, last=0.0)
chk("first sample no event", T._wind_skin_shadow("shore", "calm", 1000.0) is None)
l = T._wind_skin_shadow("shore", "strong wind", 2000.0)
chk("rising fires", bool(l))
chk("cooldown blocks", T._wind_skin_shadow("shore", "strong wind", 2100.0) is None)
l2 = T._wind_skin_shadow("shore", "calm", 4000.0)
chk("easing fires", bool(l2))
chk("indoors never", T._wind_skin_shadow("study", "gale", 9000.0) is None)
rows = [json.loads(x) for x in T._TOUCH_SHADOW.read_text().splitlines()]
chk("2 rows, undelivered, held list", len(rows) == 2 and all(r["delivered"] is False and isinstance(r["held"], list) for r in rows))
chk("directions", [r["direction"] for r in rows] == ["rising", "easing"])
# J-6675 delivery path: store and percept ledger replaced, no live store is opened
import types
kept = []
ms = types.ModuleType("core.memory.store"); ms.store_fragment = lambda **kw: kept.append(kw) or "fid1"
md = types.ModuleType("core.mood"); md.current_vec = lambda: None
sys.modules["core.memory.store"] = ms; sys.modules["core.mood"] = md
import core; core.mood = md
T._pl = lambda family, text, fid=None, **kw: kept.append((family, text, fid)) or text
chk("shadow run held nothing", T.take_touch_line() is None)
T.WIND_SKIN_DELIVER = True
from nodes.idle_thought.seed_part_touch_wind import seed_part_touch_wind
T._wstate.update(grade=None, place=None, last=0.0)
T._wind_skin_shadow("shore", "calm", 9000.0); d = T._wind_skin_shadow("shore", "gale", 20000.0)
parts, node = [], types.SimpleNamespace()
got = seed_part_touch_wind(node, parts)
chk("line delivered whole, once", got == d and parts == [d] and node._moment_source == "percept")
chk("second take empty", seed_part_touch_wind(node, parts) is None and parts == [d])
chk("kept with touch origin", kept[0]["origin"] == "touch" and kept[0]["content"] == d and kept[1] == ("touch", d, "fid1"))
chk("row delivered", json.loads(T._TOUCH_SHADOW.read_text().splitlines()[-1])["delivered"] is True)
print("ALL PASS" if not fails else f"FAILED {fails}"); sys.exit(1 if fails else 0)
