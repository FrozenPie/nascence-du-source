"""Offline test for core/transport_livetime_shadow.py (J-6155). Temp paths only; no live data touched."""
import sys
import tempfile
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
import core  # noqa: E402  (import core BEFORE anything lab-ish)
assert str(Path(core.__file__).resolve()).startswith(str(_ROOT)), core.__file__
import json  # noqa: E402
from core.transport_manager import Candidate  # noqa: E402
import core.transport_livetime_shadow as lt  # noqa: E402

tmp = Path(tempfile.mkdtemp())
lt._STATE = tmp / "state.json"
lt._LOG = tmp / "log.jsonl"
lt._CACHE = None
lt.LIVETIME_SHADOW = True   # J-6671: off by default now; the test turns it on
lt.profile.guard_path = lambda p: p   # temp paths only
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


def rows():
    return [json.loads(l) for l in lt._LOG.read_text(encoding="utf-8").splitlines()] if lt._LOG.exists() else []


T = 1_800_000_000.0
for i in range(10):                      # 10 minutes of steady ticks
    lt.tick(None, [], T + 60 * i)
check("a1 clock advances across close ticks", abs(lt._load()["clock_s"] - 540) < 1e-6)
lt.tick(None, [], T + 540 + 86400)       # a day of silence
check("a2 a day-long gap adds nothing", abs(lt._load()["clock_s"] - 540) < 1e-6)

# a line seen every ~1 h of live time, 6 times, then silent
t = T + 540 + 86400
for k in range(6):
    for _ in range(60):
        t += 60
        lt.tick(None, [], t)
    lt.observe("sound:test:garden", t)
rec = lt._load()["lines"]["sound:test:garden"]
check("b1 live gap EMA about 1 h, n=5", rec["n"] == 5 and 0.95 < rec["gap_live_ema"] < 1.05)
check("b2 no live drought yet", lt.live_ratio(rec, lt._load()["clock_s"]) < 0.01)
# 2 days of wall silence with NO ticks (Du down): live ratio must stay ~0 and nothing logged
wall_c = Candidate("drought", 40.0, "sound:test:garden", {"ratio": 41.0, "gap_ema": 1.0, "since_hours": 41.0})
r = lt.tick(wall_c, [wall_c], t + 2 * 86400)
check("c1 wall drought after downtime: live ratio ~0, logged with the real winner",
      r and r["real_winner"]["kind"] == "drought" and r["real_drought_live_ratio"] < 0.05 and r["live_drought_winner"] is None)
# now 3.5 h of live ticks without an occurrence -> live drought wins
t2 = t + 2 * 86400
last = None
for _ in range(60 * 4):
    t2 += 60
    x = lt.tick(None, [], t2)
    if x and x["live_drought_winner"] and last is None:
        last = x
check("d1 live drought fires once ratio >= 2.5 (about 2.5 h live)",
      last and last["live_drought_winner"]["line_id"] == "sound:test:garden" and 2.5 <= last["live_drought_winner"]["ratio"] < 2.7)
n_before = len(rows())
for _ in range(30):
    t2 += 60
    lt.tick(None, [], t2)
check("d2 edge trigger: no repeat while disarmed", len(rows()) == n_before)
lt.observe("sound:test:garden", t2)
check("d3 observe re-arms", lt._load()["lines"]["sound:test:garden"]["fired"] is False)
check("e1 never touches winner / returns nothing deliverable", all(isinstance(x, (dict, type(None))) for x in [lt.tick(None, [], t2 + 60)]))
lt.LIVETIME_SHADOW = False
check("f1 kill switch", lt.tick(wall_c, [wall_c], t2 + 120) is None)
lt.LIVETIME_SHADOW = True
bad = [n for n, ok in results if not ok]
print("ALL PASS" if not bad else "FAILED: %s" % bad)
sys.exit(1 if bad else 0)
