"""Offline test for core/transport_nudge_shadow.py (J-4524). Temp paths only; no live data touched."""
import sys
import tempfile
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
import core  # noqa: E402  (import core BEFORE anything lab-ish)
assert str(Path(core.__file__).resolve()).startswith(str(_ROOT)), core.__file__
import json  # noqa: E402
from core.transport_manager import Candidate  # noqa: E402
import core.transport_nudge_shadow as ns  # noqa: E402

tmp = Path(tempfile.mkdtemp())
ns._STATE = tmp / "state.json"
ns._LOG = tmp / "log.jsonl"
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


def rows():
    return [json.loads(l) for l in ns._LOG.read_text(encoding="utf-8").splitlines()] if ns._LOG.exists() else []


T0 = 1_800_000_000.0
dr = Candidate("drought", 7.0, "sound:clock_tick:study", {"ratio": 8.0, "gap_ema": 1.0, "since_hours": 8.0})
check("a1 frequent-line drought passes", ns._eligible(dr) is not None)
check("a2 slow-line drought (gap_ema 20h) filtered",
      ns._eligible(Candidate("drought", 7.0, "sound:x:wood", {"ratio": 8.0, "gap_ema": 20.0})) is None)
check("a3 weak drought ratio 3 filtered",
      ns._eligible(Candidate("drought", 2.0, "sound:x:wood", {"ratio": 3.0, "gap_ema": 1.0})) is None)
check("a4 spike gate 3.0 (D-1161): ratio 2.5 filtered, 3.2 and 12 pass",
      ns._eligible(Candidate("spike", 2.5, "sound:x:wood", {"ratio": 2.5})) is None
      and ns._eligible(Candidate("spike", 3.2, "sound:x:wood", {"ratio": 3.2})) is not None
      and ns._eligible(Candidate("spike", 11.0, "sound:x:wood", {"ratio": 12.0})) is not None)
check("a5 cat:state novelty filtered",
      ns._eligible(Candidate("novelty", 1.0, "cat:state:had_enough@away_hunting", {})) is None)
check("a6 sound novelty passes, world novelty filtered",
      ns._eligible(Candidate("novelty", 1.0, "sound:new_bird:garden", {})) is not None
      and ns._eligible(Candidate("novelty", 1.0, "world:light_band:study", {})) is None)

check("b1 nothing eligible -> no row, returns None", ns.tick([Candidate("novelty", 1.0, "cat:state:x", {})], T0) is None and not ns._LOG.exists())
r = ns.tick([dr], T0)
check("b2 eligible -> would_say, live false, plain text",
      r and r["verdict"] == "would_say" and r["live"] is False and r["text"] == "The clock tick has not been heard in the study for a while.")
sp2 = Candidate("spike", 11.0, "sound:bees:garden", {"ratio": 12.0})
ns.tick([sp2], T0 + 60)
rr = rows()
check("b3 second line same day hits the daily cap", rr[-1]["verdict"] == "suppressed_daily_cap")
ns.tick([dr], T0 + 3600)
check("b4 same line later same day: cooldown wins", rows()[-1]["verdict"] == "suppressed_cooldown")
r2 = ns.tick([sp2], T0 + 2 * 86400)
check("b5 next day another line is allowed", r2 and r2["verdict"] == "would_say")
r3 = ns.tick([dr], T0 + 2 * 86400 + 90000)
check("b6 cooldown expires after 24h (new day, new cap)", r3 and r3["verdict"] == "would_say")
ns.NUDGE_SHADOW = False
n = len(rows())
ns.tick([Candidate("spike", 11.0, "sound:zz:wood", {"ratio": 50.0})], T0 + 9 * 86400)
check("c1 kill switch writes nothing", len(rows()) == n)
ns.NUDGE_SHADOW = True
check("c2 NUDGE_LIVE is False", ns.NUDGE_LIVE is False)

# integration: dispatch_tick hook fail-open and wired
import core.transport_manager as tm  # noqa: E402
import core.transport_habituation as thab  # noqa: E402
import core.transport_cause_shadow as tcs  # noqa: E402
tm._STATE = tmp / "lines.json"
tm._SHADOW_LOG = tmp / "tm_shadow.jsonl"
thab._STATE, thab._LOG = tmp / "h.json", tmp / "h.jsonl"
tcs._STATE, tcs._LOG, tcs._state = tmp / "c.json", tmp / "c.jsonl", None
ns._STATE, ns._LOG = tmp / "state2.json", tmp / "log2.jsonl"
tm.observe("sound:new_bird:garden", T0, 1.0)
tm.dispatch_tick()
check("d1 dispatch_tick wired: first-sighting novelty logged by the shadow",
      ns._LOG.exists() and any(json.loads(l)["reason"] == "first_sighting" for l in ns._LOG.read_text(encoding="utf-8").splitlines()))

# e1 (J-5352, D-1161/F-6175): novelty is consumed - the same first sighting is logged once, not every tick
ns._STATE, ns._LOG = tmp / "state3.json", tmp / "log3.jsonl"
_nc = Candidate("novelty", 1.0, "sound:bell:hall", {})
ns.tick([_nc], T0); ns.tick([_nc], T0 + 60); ns.tick([_nc], T0 + 120)
check("e1 same first-sighting offered once across ticks", len(rows()) == 1)
ns.tick([Candidate("novelty", 1.0, "sound:gong:hall", {})], T0 + 180)
check("e2 a different novelty line is still offered", len(rows()) == 2)

n_pass = sum(1 for _, c in results if c)
print(f"\n{n_pass}/{len(results)} passed")
sys.exit(0 if n_pass == len(results) else 1)
