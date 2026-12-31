"""J-4582: _trivial_prediction_flag covers integer-degree and bare sun-position claims,
without flagging real predictions. Pure function test, writes nothing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402  (before anything else)
from core.lane2 import _trivial_prediction_flag as f  # noqa: E402

FAILS = []


def check(name, cond):
    print(("PASS - " if cond else "FAIL - ") + name)
    if not cond:
        FAILS.append(name)


check("integer degrees flagged", f("The sun will be at 17 degrees in about two minutes."))
check("integer degrees with degree sign flagged", f("In about two minutes, the sun will be at 180°."))
check("sun position within the horizon flagged", f("The sun's position will be within the horizon."))
check("sun position at the horizon flagged", f("In about two minutes, the sun's position will be at the horizon."))
check("decimal degrees still flagged (old rule)", f("The sun will be at 302.5 degrees."))
check("clock still flagged (old rule)", f("The clock will tick."))
check("sun will reach the horizon NOT flagged (breakable)", not f("In about two minutes, the sun will reach the horizon."))
check("multi-claim with a bird call NOT flagged",
      not f("In about 6 minutes, I will hear a wave on shingle or a bird call. The sun will be at 335 degrees."))
check("empty not flagged", not f("") and not f(None))

print("FAILED: %s" % FAILS if FAILS else "all checks passed")
sys.exit(1 if FAILS else 0)
