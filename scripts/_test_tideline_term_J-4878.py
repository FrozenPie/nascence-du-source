"""J-4878: thermal/light standpoint term at_the_tideline. Pure functions, no store. Run from the worktree root."""
from __future__ import annotations
import sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                   # noqa: E402  BEFORE anything else
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
from core import shore_tideline_term as T, thermal, light, sensorium  # noqa: E402
fails = []
def check(n, ok):
    print(("ok   " if ok else "FAIL ") + n)
    if not ok: fails.append(n)
now = time.time()
check("flag default OFF", T.TIDELINE_FIELD_TERM is False)
check("off: terms are 0", T.thermal_term("shore", "at_the_tideline", now) == 0.0 and T.light_term("shore", "at_the_tideline", 0.8, now) == 0.0)
args = ("shore", "on_the_shingle", "day", "clear", "summer", "out", "calm")
args2 = ("shore", "at_the_tideline") + args[2:]
off_a, off_b = thermal.field_at(*args, now=now), thermal.field_at(*args2, now=now)
check("off: tideline == shingle (thermal)", off_a == off_b)
T.TIDELINE_FIELD_TERM = True
on_b = thermal.field_at(*args2, now=now)
check("on: tideline cooler, within 0.05", off_b - 0.05 - 1e-9 <= on_b < off_b or off_b == 0.0)
check("on: shingle unchanged", thermal.field_at(*args, now=now) == off_a)
check("on: other places unchanged", T.thermal_term("garden", "at_the_tideline", now) == 0.0 and T.light_term("garden", "at_the_tideline", .8, now) == 0.0)
check("night/no sky: no glint", T.light_term("shore", "at_the_tideline", 0.0, now) == 0.0)
check("glint bounded", all(0.0 <= T.light_term("shore", "at_the_tideline", 1.0, now + h * 3600) <= 0.04 + 1e-9 for h in range(0, 26)))
check("cool bounded", all(-0.05 - 1e-9 <= T.thermal_term("shore", "at_the_tideline", now + h * 3600) < 0.0 for h in range(0, 26)))
T.TIDELINE_FIELD_TERM = False
print("FAILED:", fails) if fails else print("ALL OK")
sys.exit(1 if fails else 0)
