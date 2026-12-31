"""Garden water behaves like a raised bed and roof barrel (founder, 2026-12-20). Pure: touches no store."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.garden import _CAN_WATER, _water_step


def run(m, barrel, hours, weather, temp=17.0, sun=True):
    for _ in range(int(hours * 60)):
        m, barrel = _water_step(m, barrel, 1 / 1440, weather, temp, sun)
    return m, barrel


m, _ = run(1.0, 0.0, 12, "clear")
assert m < 0.85, m                       # a soaked bed is no longer sodden half a day later
m, _ = run(0.9, 0.0, 72, "clear")
assert 0.2 < m < 0.45, m                 # three summer days: wants water
m, b = run(0.4, 0.0, 6, "steady rain")
assert b > 0.99 and 0.5 < m < 0.75, (m, b)
assert run(0.4, 0.0, 0.5, "drizzle")[1] < 0.08          # a short drizzle does not give a canful
assert run(0.7, 0.0, 48, "steady rain")[0] > 0.9        # long rain does make it sodden
assert run(0.5, 0.3, 24, "overcast")[1] == 0.3
assert _CAN_WATER < 0.25
print("PASS")
