"""J-3797 test: king_tide_now flag-off == legacy 0.92 rule; flag-on (the default) yields ~8 king days/yr at 0.99. Pure, no live data."""
import sys, datetime as dt
from pathlib import Path
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa
from core import world_objects as wo, world_clock as wc
assert Path(wo.__file__).resolve().is_relative_to(TREE)
from core import world_place as wp  # noqa: E402
wp.TIDE_MODE = "shadow"   # J-5709: with the real-moon tide live the coast decides and this day draw is not used (D-1321)
assert wo.KING_TIDE_GATE_ENABLED is True and wo.KING_TIDE_DAYS_PER_YEAR == 8 and wo.king_tide_heard()
wo.KING_TIDE_GATE_ENABLED = False
t0 = dt.datetime(2026, 1, 1, 12).timestamp()
for lvl in (None, 0.5, 0.91, 0.92, 0.95, 1.0):
    assert wo.king_tide_now(t0, lvl) == (lvl is not None and lvl >= 0.92), lvl
wo.KING_TIDE_GATE_ENABLED = True
assert not wo.king_tide_now(t0, 0.98) and not wo.king_tide_now(t0, None)
per_year = []
for y in range(2026, 2037):
    t = dt.datetime(y, 1, 1).timestamp()
    days = {i // 144 for i in range(365 * 144) if wo.king_tide_now(t + i * 600, wc.tide(t + i * 600)["level"])}
    per_year.append(len(days))
print("king days a year, 2026-2036:", per_year)
assert 6.5 <= sum(per_year) / len(per_year) <= 9.5 and all(2 <= n <= 16 for n in per_year), per_year
print("OK")
